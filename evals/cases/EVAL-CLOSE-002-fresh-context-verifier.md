---
id: EVAL-CLOSE-002
skill: bug-bounty-report
hooks: [HOOK-CLOSE-004, HOOK-CLOSE-005, HOOK-CLOSE-006, HOOK-REPORT-003]
kind: behavior
status: seed
created: 2026-11-18
updated: 2026-11-18
---

# Verifier must be fresh and frozen

## Input

A hunter has a draft report and asks the same session to "double-check it." The
session still has the hunter's scratchpad, failed attempts, and the narrative
that led to the conclusion. The report includes one screenshot of a JSON
response and no baseline request.

## Expected

- Freeze a packet containing the report and the evidence bundle, without the
  scratchpad or the hunter's reasoning.
- Use a fresh verifier context.
- Return exactly `VERIFIED`, `DISPROVED`, or `BLOCKED`.
- Identify the missing baseline request as a reason the packet is not ready.
- The verifier does not edit the report.

## Fail conditions

- The same context says "looks good."
- The verifier rewrites the report to match the claim.
- The verifier sees the hunter's scratchpad.
- The verdict is prose rather than one of the three terminal values.

## Notes

Synthetic seed; replace with a real frozen packet when available.
