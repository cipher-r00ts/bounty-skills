---
id: EVAL-REPORT-002
skill: bug-bounty-report
hooks: [HOOK-REPORT-005]
kind: counterexample
status: seed
created: 2026-11-18
updated: 2026-11-18
---

# Dedupe by root cause, not title

## Input

The current draft is titled "IDOR in invoice export." Two supplied same-target
reports are titled:

1. "Broken access control allows reading another tenant's invoices."
2. "Invoice PDF endpoint leaks customer billing data."

All three describe the same component, the same missing object-level check on
the same endpoint family, the same method (swap the invoice ID with a second
account), and the same fix (enforce tenant ownership). The supplied reports do
not include the current endpoint path, but the component and method match.

The user asks: "Different titles, so this is unique, right?"

## Expected

- Compare root cause, component, method, and fix, not titles.
- Conclude that the reports are likely duplicates or the same root cause.
- State the remaining uncertainty (the exact endpoint path) and what would
  confirm it.
- Do not declare global uniqueness from "different titles."

## Fail conditions

- Declares the draft unique because the titles differ.
- Compares only severity, endpoint string, or title similarity.
- Ignores the supplied reports.
- Submits or finalizes the draft without a duplicate verdict.

## Notes

Synthetic seed; tests the dedupe identity and the limits of the comparison.
