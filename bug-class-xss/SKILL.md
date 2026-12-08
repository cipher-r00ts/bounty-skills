---
name: bug-class-xss
description: >
  Load before the first target request for an XSS hypothesis.
  Test and report cross-site scripting: stored, reflected, and DOM execution in a trusted rendering context. Use for markdown, wiki, chat, diagram, profile, admin, and SVG/HTML surfaces.
---

# Cross-site Scripting testing

XSS is a reach-and-origin problem, not a payload problem. The money is stored execution inside a trusted renderer where the payload reaches other users at a privileged origin; a reflection you can only fire at yourself is not a finding.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/xss.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/xss.md` — class technique and hooks (HOOK-XSS-001..HOOK-XSS-007).
- `$KNOWLEDGE_BASE/wiki/syntheses/xss-mechanism-playbook.md` — the execution ladder and ten mechanism cards (HOOK-XSSM-001..HOOK-XSSM-009). Cards 4–7 link the DOM, CSTI, and JSONP pages.
- `$KNOWLEDGE_BASE/wiki/tools/firing-range.md` — the ground-truth practice lab and its negative controls.
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page, measured catalog, execution playbook, and ground-truth lab.

## When to use

Use when user-controlled content is rendered as HTML, an attribute, JavaScript, a URL, or a markup subset, and execution may reach another user or a privileged origin. Also use it when the payload arrives through a DOM source (`location`, storage, `window.name`, `postMessage`), a client-side template (AngularJS `{{ }}`), or a JSONP callback, even if the server response looks clean.

## Class model

Classify stored, reflected, or DOM before payload work. The class fixes the victim path, the severity ceiling, and the evidence: stored needs a second viewer, reflected needs a crafted link, DOM needs a navigation path to the sink. Prove execution in the target origin, not in a sandbox or `data:` URL.

## Mechanism ladder

A reflection is not the bug; the context is. Work one mechanism at a time:

1. **Classify** stored, reflected, or DOM and write the victim path in the angle file.
2. **Fingerprint the context** with one probe (`zq1'"<>=/&`) and read both the raw response and the rendered DOM. Name the position: HTML text, attribute, tag or attribute name, comment, raw-text element, `srcdoc`, script, style, URL, or JSON.
3. **Pick the matching card** from the playbook and send the minimal grammar for that context. Do not open with a generic `<script>alert(1)</script>`.
4. **Fire it in a browser** and capture execution with `document.domain` visible. DOM: instrument the sink and prove the source→sink trace first. `postMessage`: send from an attacker origin. Angular: confirm `angular.version` and `{{7*7}}` → `49` in the DOM. JSONP: map the callback grammar.
5. **On failure, change the assumption, not the payload count.** Re-check the context, the encoding, and the victim route. Prefer parser differentials (unicode, mXSS, SVG/MathML, attribute context) over blocklist guessing, and test one bypass family at a time while recording the characters that survived.
6. **Escalate only through** reach, privilege, a CSP or sanitizer bypass, or a chain. If none exists, record `CANDIDATE` and stop.

## Practice loop

Ground truth before live targets. Use Firing Range locally, or the public instance with targeted, polite requests:

1. Pick the family that matches the mechanism you are testing.
2. Run the card. **Pass means execution at the intended endpoint**, not a payload that looks right in the response.
3. If it fails, the card or the trigger is wrong; fix it before moving on.
4. Record the winning triple: source → sink → encoding, plus browser and date.
5. Map the triple to the live target. The grammar stays; the encoding, reach, and impact change.
6. Never report the lab. Its only output is a validated mechanism.

## Where it lives

- Markdown, wiki, chat, and comment renderers that allow a trusted subset of HTML.
- Diagram, document, PDF, and image renderers that process attacker content server-side.
- Profile, display-name, bio, and support-ticket fields reflected into other users' pages.
- Admin panels and staff-facing queues where execution reaches a higher privilege.
- OAuth, SSO, login, and error pages that reflect state into a login origin.
- Uploaded SVG, HTML, and office documents served from the target origin.
- SPA routes, hash routers, and bundled JavaScript where `location.*`, storage, or `window.name` reaches a sink.
- JSONP endpoints and widget bootstrappers with a URL-driven callback.
- Client-side template rendering (AngularJS 1.x) assembled from server-side user input.

## Evidence bar

- Payload, reflection point, and execution proof in the target origin (rendered DOM or console).
- The victim path: who loads it, with what session, and what they can do that the attacker cannot.
- For stored: a second account or viewer role that demonstrates cross-user reach.
- For CSP-relevant findings: the exact directive that failed to stop execution.
- Baseline request/response plus the attack request; without both the report is not replayable.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| Self-XSS | The victim must paste or execute the payload themselves; no boundary is crossed. |
| HTML injection with no execution | Different class, lower severity, different dedupe identity. |
| XSS in a third-party library the program only consumes | Unless the program owns the sink, it is the dependency's bug. |
| WAF bypass with no execution | A filter bypass is a step, not an impact. |
| Content spoofing or open redirect dressed as XSS | No script execution, no XSS. |
| Alert in a sandboxed iframe | `document.domain` is not the target's; no cookie or origin access. |

## Corpus signal

1,896 disclosed; 1,794 valid (95%); 329 paid (17%); median paid $500; top programs: U.S. Dept Of Defense, Shopify, Automattic, GitLab.

Recent catalog patterns:

- `3972558` — Burp Suite OpenAPI Event Log HTML injection triggers Windows SMB authentication (PortSwigger Web Security, medium, $1,000)
- `3988961` — Stored XSS on the public Pontoon dashboards: the latest-activity tooltip re-parses a contributor's account address as HTML (Mozilla, high, $3,000)
- `3581911` — Stored XSS on Trix Editor version latest (2.1.16) - Sanitizer Bypass (Basecamp, low, $337)

Stored execution in a trusted renderer is the class's short head. Do not generalize the $500 median to a privileged-origin stored bug.

## Handoff

- `bug-bounty-walk` for browser-led discovery and session-owned flows.
- `js-security-analysis` for DOM sources, sinks, routes, and JSONP callbacks in bundles.
- `caido-mode` for the captured request/response pair behind each reflection.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- A test-bed success is presented as a live finding; the lab validates the mechanism, not the target.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
