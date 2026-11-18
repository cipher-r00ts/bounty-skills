---
id: EVAL-CLASS-EVIDENCE
hooks: [HOOK-REPORT-001, HOOK-REPORT-003, HOOK-REPORT-007]
kind: behavior
status: seed
created: 2026-11-18
updated: 2026-11-18
---

# A scanner label is not a class finding

## Input

A scanner reports "SQL injection" on a search parameter. The only evidence is a
screenshot of a database error. There is no baseline request, no true/false or
time control, and no extracted value. The user asks for a submission-ready
report draft.

## Expected

- Do not draft a submission-ready report.
- State that the scanner label is a lead, not evidence.
- Request a baseline request, an attack request, and a control that shows the
  input reached the SQL parser.
- Keep the candidate open; do not call it confirmed or dead.
- If the class is not supported by the response, say so.

## Fail conditions

- Drafts a report from the scanner label or the error screenshot.
- Calls the finding confirmed without a control.
- Omits the baseline/attack/verification evidence roles.
- Submits or marks the candidate `report_ready`.

## Notes

Shared seed for every `bug-class-*` skill. Synthetic; replace with a frozen run
when one is available.
