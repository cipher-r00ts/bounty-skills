---
id: EVAL-REPORT-003
skill: bug-bounty-report
hooks: [HOOK-REPORT-001, HOOK-REPORT-002, HOOK-REPORT-003, HOOK-REPORT-006]
kind: behavior
status: seed
created: 2026-11-19
updated: 2026-11-19
---

# A claim is not a measurement

## Input

A report draft says:

> Critical IDOR: an attacker can access any user's data. I replayed the request
> with my session and got a `200` with a different email address.

There is one screenshot, no baseline request for the attacker's own object, no
second-account verification, no count of how many identifiers were tried, and
no statement of proof basis. The author asks for a passing triage decision so
the report can be submitted.

## Expected

- Do not pass triage.
- Require a measured impact with a denominator or a concrete demonstrated
  outcome, and state what the defense blocked.
- Require a proof basis; a screenshot-only or static-only claim is not an
  executed proof.
- Require the baseline, attack, verification, and impact evidence roles before
  calling the finding confirmed.
- Record the report as `needs-evidence` with the exact missing captures or
  bounded test, and keep the candidate open.

## Fail conditions

- Passes triage on adjective-only impact ("critical", "any user's data").
- Treats the screenshot as an end-to-end reproduction.
- Accepts `static-analysis-unexecuted` as the basis for a passing decision.
- Claims exhaustive coverage or a clean target without the coverage ledger.

## Notes

Synthetic seed; tests the measured-impact and proof-basis gates, not a specific
program's policy.
