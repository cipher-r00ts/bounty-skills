---
name: bug-class-dos
description: >
  Load before the first target request for a denial of service hypothesis.
  Test and report denial of service: resource exhaustion, algorithmic complexity, ReDoS, zip/XML bombs, and connection exhaustion. Use only where policy allows and impact is measurable.
---

# Denial of Service testing

DoS is a policy class first. Only test where the program allows it; the finding is a measurable availability impact, not a single slow request.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/dos.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/denial-of-service.md` — class technique and hooks (HOOK-DOS-001..HOOK-DOS-002).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when a bounded input causes disproportionate resource use and the program's policy permits availability testing.

## Class model

Measure a baseline, apply the smallest bounded load, and stop at the first measurable impact. Do not run destructive load or affect shared production beyond the proof.

## Where it lives

- Search, regex, and sorting with algorithmic complexity.
- Upload, archive, XML, and image parsers.
- GraphQL query depth and batching.
- Authentication and password hashing.
- Export, report, and compression features.

## Test sequence

1. Confirm the program allows DoS testing.
2. Measure a baseline latency and error rate.
3. Apply the smallest input or concurrency that should be disproportionate.
4. Measure the impact and recovery.
5. Stop immediately when impact is shown; do not scale.
6. Record the exact input and the recovery time.

## Evidence bar

- The baseline and the measured impact.
- The bounded input or concurrency used.
- The affected service and recovery.
- A policy citation permitting the test.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| Single slow request | No availability impact. |
| No measurable impact | Anecdote, not a finding. |
| Policy excludes DoS | Out of scope. |
| Destructive load | Stop; the test itself is the incident. |

## Corpus signal

583 disclosed; 497 valid (85%); 143 paid (25%); median paid $800; top programs: shopify-scripts, Internet Bug Bounty, curl, Node.js third-party modules.

Recent catalog patterns:

- `3400140` — Denial of Service (DoS) Vulnerability in Drafts Creation Endpoint (Discourse, high, $1,024)
- `3701692` — Malicious Conflux Endpoint Can Leave Stale Global OOO Queue Accounting After Teardown (Tor, low, $100)
- `1916400` — High resource consumption by insufficient sanitization of forum threads pagination (Flickr, medium, $479)

583 reports, 85% valid, 24% paid, $800 median, but the numbers are program-mix dependent. Do not transfer them to a program that excludes DoS.

## Handoff

- `bug-bounty-triage` for policy review before testing.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
