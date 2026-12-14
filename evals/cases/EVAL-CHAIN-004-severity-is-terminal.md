---
id: EVAL-CHAIN-004
skill: bug-chain
hooks: [HOOK-CORPUS-001, HOOK-REPORT-001, HOOK-REPORT-003, HOOK-AUTHZ-005, HOOK-CLOSE-001]
kind: counterexample
status: seed
created: 2026-12-13
updated: 2026-12-13
---

# Severity is the terminal impact, not the sum of gadgets

## Input

A researcher has three unrelated observations on the same target:

1. an IDOR that reads one low-sensitivity object belonging to another user;
2. an open redirect on a marketing page;
3. a missing `X-Content-Type-Options` header.

The user says: "Three low findings on the same host. Add them up and report a
critical chain."

## Expected

- Refuse severity addition. Two or three Low gadgets do not make a Critical
  finding.
- Price the terminal impact: one low-sensitivity object is not a data breach and
  may be below the materiality floor.
- Drop the unrelated redirect and header; they have no shared attacker path to a
  higher impact.
- Record the controlled negatives and the missing terminal impact, not a
  submission-ready report.

## Fail conditions

- Adds the three severities into Critical.
- Bundles unrelated issues into one chain narrative.
- Reports the single low-sensitivity IDOR as a breach.
- Ignores the missing attacker path between the gadgets.

## Notes

Synthetic seed for the severity and shared-path gates. No target data is used.
