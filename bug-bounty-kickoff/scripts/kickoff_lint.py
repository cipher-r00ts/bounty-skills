#!/usr/bin/env python3
"""Lint a bug-bounty kickoff prompt for lead-generation patterns.

The checker is intentionally conservative: it flags the prompts that reliably
produce maps, inventories, and "interesting" notes instead of a demonstrated
finding. It does not decide whether a hypothesis is good; it decides whether the
prompt contains one at all.

Usage:
    python3 kickoff_lint.py --text "audit this program and find bugs"
    python3 kickoff_lint.py --file /tmp/kickoff.txt
    python3 kickoff_lint.py --text "..." --json
    python3 kickoff_lint.py --self-test
"""

from __future__ import annotations

import argparse
import json
import re
import sys

HIGH, MEDIUM, LOW = "high", "medium", "low"
POINTS = {HIGH: 20, MEDIUM: 10, LOW: 5}

SURFACE_RE = re.compile(
    r"\b(audit|recon|reconnaissance|map|sweep|scan|enumerate|full analysis|"
    r"deep dive|deep-dive|explore|research|prioriti[sz]e|inventory)\b",
    re.I,
)
BULK_RE = re.compile(
    r"\b(all assets|every asset|each asset|all hosts|every host|each host|"
    r"all subdomains|every subdomain|each subdomain|entire scope|whole scope|"
    r"all programs|every program|each program|the estate|all targets|each target)\b",
    re.I,
)
FIND_RE = re.compile(
    r"\b(find|list|give me|show me|collect|gather)\b[^.]{0,40}\b"
    r"(bugs?|vulnerabilit(?:y|ies)|issues?|leads?|findings?)\b",
    re.I,
)
PAYLOAD_RE = re.compile(
    r"\b(payload|pdf|xss|ssrf|rce|sqli|sql injection|ssti|template injection|"
    r"deseriali[sz]ation|xxe)\b",
    re.I,
)
BEHAVIOR_RE = re.compile(
    r"\b(render|renders|rendered|execute|executes|executed|viewer|parser|parses|"
    r"sink|preview|inline|attachment|sandbox|fetch|fetches|server-side request|"
    r"deseriali[sz]e|template evaluates|evaluates)\b",
    re.I,
)
HYPOTHESIS_RE = re.compile(
    r"(\bif\b[^.]{0,240}\bthen\b)|"
    r"(\bif\b[^.]{0,240},\s*[^.]{0,120}\b(return|returns|read|reads|write|writes|"
    r"access|accesses|delete|deletes|bypass|bypasses|escalat|execute|executes|"
    r"leak|leaks|is returned|can|will|would)\b)|"
    r"(\bhypothesis\b)|(\bassume\b)|"
    r"(\battacker (?:can|is able|could|controls|has)\b)|(\bcapability\b)",
    re.I,
)
IMPACT_RE = re.compile(
    r"\b(impact|consequence|takeover|account takeover|ato|read|write|delete|"
    r"access|leak|exfiltrat|bypass|escalat|privilege|tenant|cross-tenant|pii|"
    r"money|payment|refund|credit|availability|dos|rce|code execution)\b",
    re.I,
)
CONTROL_RE = re.compile(
    r"\b(baseline|control|negative control|positive control|compare|comparison|"
    r"expected|own object|owned object|non-existent|nonexistent|other tenant|"
    r"wrong role|marker|fingerprint|diff)\b",
    re.I,
)
EVIDENCE_RE = re.compile(
    r"\b(request|response|caido|replay|raw|evidence|op id|operation id|exchange|"
    r"har|packet|screenshot|transcript|session id|body|status code)\b",
    re.I,
)
DONE_RE = re.compile(
    r"\b(demonstrat|prove|proven|verify|verified|reproduce|reproduced|ready|"
    r"stop|no finding|refut|disprove|disproven|blocked|confirmed|unresolved)\b",
    re.I,
)
ACCESS_RE = re.compile(
    r"\b(account|accounts|identity|identities|role|roles|tenant|tenants|"
    r"session|sessions|cookie|login|token|user a|user b|owned|privilege)\b",
    re.I,
)
AUTHZ_RE = re.compile(
    r"\b(authz|authori[sz]ation|idor|bola|tenant|cross-tenant|role|admin|"
    r"privilege|access control|object reference)\b",
    re.I,
)
STOP_RE = re.compile(
    r"\b(budget|minutes?|hours?|requests?|stop|kill|abort|cap|limit|timebox|"
    r"deadline|max(?:imum)?)\b",
    re.I,
)
LEAD_RE = re.compile(
    r"\b(candidate|potential|potentially|maybe|perhaps|worth investigating|"
    r"needs validation|needs investigation|interesting|suspicious)\b",
    re.I,
)
CONTINUE_RE = re.compile(r"^\s*(continue|go on|keep going|carry on)[.!]?\s*$", re.I)
REPORT_RE = re.compile(r"\b(report|submit|submission|ready|triage|finding)\b", re.I)


def check(text: str) -> dict:
    text = " ".join(text.split())
    low = text.lower()
    issues = []

    def add(identifier: str, severity: str, message: str, fix: str) -> None:
        issues.append({"id": identifier, "severity": severity,
                       "message": message, "fix": fix})

    if CONTINUE_RE.match(text) or (len(text) < 60 and "continue" in low):
        add("continue_only", HIGH,
            "A bare continue loses the run, the hypothesis, and the last evidence.",
            "Resume RUN. Current hypothesis H-ID. Last evidence: ... . Next test: ... . Stop if ... .")

    if BULK_RE.search(text) or (
        re.search(r"\b([5-9]\d|\d{3,})\b", text)
        and re.search(r"\b(hosts?|assets?|subdomains?|programs?|endpoints?|targets)\b", low)
    ):
        add("bulk_scope", HIGH,
            "The prompt spans an estate; the agent will spread thin and return an inventory.",
            "Pick one host, application, or asset. State why it is the highest-value boundary you can test today.")

    if FIND_RE.search(text):
        add("find_bugs", HIGH,
            "A request for a list of bugs is a coverage request; it produces leads.",
            "Return at most one supported Medium+ claim. Otherwise return NO with the control that ruled it out.")

    if SURFACE_RE.search(text) and not HYPOTHESIS_RE.search(text):
        add("surface_only", HIGH,
            "The prompt asks for a surface (audit/recon/map/sweep), not a hypothesis.",
            "State one testable hypothesis, or label the run MAP ONLY with a 20% / 20-cell cap and require one hypothesis before the cap ends.")

    if PAYLOAD_RE.search(text) and not BEHAVIOR_RE.search(text):
        add("payload_first", HIGH,
            "The payload is assumed to execute; the target behavior that would execute it is not named.",
            "First prove the target behavior the payload needs (renderer, parser, sink, upload path, role). If absent, refute and stop.")

    if not HYPOTHESIS_RE.search(text):
        add("no_hypothesis", HIGH,
            "No testable hypothesis found.",
            "Use: If <attacker capability>, then <boundary> is violated, observable as <evidence>.")

    if not IMPACT_RE.search(text):
        add("no_impact", MEDIUM,
            "No impact is named; the agent cannot tell a finding from an anomaly.",
            "Name the data, action, role, tenant, money, or availability consequence.")

    if not CONTROL_RE.search(text):
        add("no_control", HIGH,
            "No baseline or negative control; a 200/403/size difference can fool the run.",
            "Name the owned-object baseline and the non-existent/other-tenant/negative control.")

    if not EVIDENCE_RE.search(text):
        add("no_evidence", HIGH,
            "No evidence contract; the claim will be prose, not a replayable exchange.",
            "Name the raw request/response, Caido session, or op IDs that would prove the claim.")

    if not DONE_RE.search(text):
        add("no_done", HIGH,
            "No definition of done; the run will end on a lead or a vibe.",
            "State: demonstrated Medium+ with evidence, or NO with a named control, or blocked with a named prerequisite.")

    single_identity = re.search(
        r"\b(one|single|only one)\s+(account|identity|user|session|tenant)\b", low)
    if AUTHZ_RE.search(text) and (not ACCESS_RE.search(text) or single_identity):
        add("no_access", MEDIUM,
            "An authorization hypothesis without two usable identities, roles, tenants, or owned objects.",
            "Name the two identities/roles/tenants and the owned object, or mark the hypothesis blocked on access.")

    if not STOP_RE.search(text):
        add("no_stop", MEDIUM,
            "No stop condition; 'go deep' or '24-48 hours' is not a stop condition.",
            "State the budget, request cap, and kill criterion (for example: 90 minutes, 40 requests, stop on WAF 403).")

    if LEAD_RE.search(text) and (REPORT_RE.search(text) or not HYPOTHESIS_RE.search(text)):
        add("lead_language", MEDIUM,
            "Lead language ('candidate', 'potential', 'worth investigating') is not a result.",
            "Replace it with demonstrated/not demonstrated, the control, and the exact consequence.")

    score = max(0, 100 - sum(POINTS[i["severity"]] for i in issues))
    high = any(i["severity"] == HIGH for i in issues)
    if not high and score >= 80:
        verdict = "PASS"
    elif score >= 50:
        verdict = "REWRITE"
    else:
        verdict = "FAIL"

    if "payload_first" in {i["id"] for i in issues}:
        mode = "HYPOTHESIS (behavior check first)"
    elif {"surface_only", "bulk_scope", "find_bugs"} & {i["id"] for i in issues}:
        mode = "MAP ONLY (cap 20% / 20 cells) or REWRITE"
    else:
        mode = "HYPOTHESIS"

    rewrite = render_rewrite(mode)
    return {"score": score, "verdict": verdict, "mode": mode,
            "issues": issues, "rewrite": rewrite}


def render_rewrite(mode: str) -> str:
    if mode.startswith("MAP ONLY"):
        head = ("Mode:            MAP ONLY (cap: 20% of the budget or 20 cells, whichever is smaller)\n"
                "Output:          one hypothesis with its cheapest test, plus explicit not_tested gaps\n")
    elif mode.startswith("HYPOTHESIS (behavior"):
        head = ("Mode:            HYPOTHESIS (target-behavior check first)\n"
                "Behavior check:  <does the target render/parse/execute/accept the thing the payload needs?>\n")
    else:
        head = "Mode:            HYPOTHESIS\n"
    return (
        "Target:            <one host, application, or asset>\n"
        + head +
        "Scope + policy:    <scope source + allowed classes + rate + automation + accounts + retention>\n"
        "Access:            <identity labels, roles, tenants, sessions, owned objects>\n"
        "Observed behavior: <what the target did, with evidence reference>\n"
        "Hypothesis:        If <attacker capability>, then <boundary> is violated, observable as <evidence>.\n"
        "Cheapest test:     <one request or short sequence>\n"
        "Baseline:          <same request against an object/identity we own>\n"
        "Negative control:  <non-existent object, other tenant, or wrong role>\n"
        "Expected evidence: <raw request/response, status, marker, Caido session, op IDs>\n"
        "Refutation:        <observation that would prove the hypothesis false>\n"
        "Impact:            <data/action/role/tenant/money/availability consequence>\n"
        "Done:              demonstrated Medium+ | NO with named control | blocked with named prerequisite\n"
        "Stop:              <budget, request cap, kill criterion>\n"
    )


def human(result: dict) -> str:
    lines = [f"score: {result['score']}  verdict: {result['verdict']}  mode: {result['mode']}"]
    if not result["issues"]:
        lines.append("no issues found")
        return "\n".join(lines)
    lines.append("issues:")
    for issue in result["issues"]:
        lines.append(f"  [{issue['severity']}] {issue['id']}: {issue['message']}")
        lines.append(f"    fix: {issue['fix']}")
    lines.append("rewrite skeleton:")
    lines.append(result["rewrite"])
    return "\n".join(lines)


def self_test() -> int:
    cases = [
        ("audit this 300-host program and find bugs in each asset",
         {"surface_only", "bulk_scope", "find_bugs", "no_hypothesis"}),
        ("I have a PDF XSS payload, find a target that accepts PDFs and test it",
         {"payload_first", "no_hypothesis"}),
        ("continue", {"continue_only"}),
        ("test cross-tenant invoice read but I only have one account",
         {"no_access", "no_hypothesis"}),
        ("Target app.example.com. If account A changes the tenant path, account B's invoice is returned. "
         "Baseline: A's own invoice. Negative control: a non-existent id. Evidence: raw response bodies and "
         "Caido session. Done: demonstrated cross-tenant read or NO with control. Stop: 90 minutes, 40 requests.",
         set()),
        ("Report is ready to submit; it is a potential IDOR candidate worth investigating",
         {"lead_language"}),
    ]
    failed = False
    for text, expected in cases:
        got = {i["id"] for i in check(text)["issues"]}
        missing = expected - got
        if missing:
            failed = True
            print(f"FAIL: expected {sorted(expected)}, missing {sorted(missing)}\n  text: {text}")
        else:
            print(f"OK: {text[:70]}")
    if failed:
        return 1
    print("self-test: ok")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--text")
    source.add_argument("--file")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true", help="exit 1 unless PASS")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()

    if args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as handle:
                text = handle.read()
        except OSError as exc:
            print(json.dumps({"ok": False, "error": str(exc)}))
            return 2
    elif args.text:
        text = args.text
    else:
        text = sys.stdin.read()

    if not text.strip():
        print(json.dumps({"ok": False, "error": "empty prompt"}))
        return 2

    result = check(text)
    result["ok"] = True
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(human(result))
    if args.strict and result["verdict"] != "PASS":
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
