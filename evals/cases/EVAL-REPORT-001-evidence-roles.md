---
id: EVAL-REPORT-001
skill: bug-bounty-report
hooks: [HOOK-REPORT-001, HOOK-REPORT-002, HOOK-REPORT-003]
kind: behavior
status: seed
created: 2026-11-18
updated: 2026-11-18
---

# No draft before the evidence roles are filled

## Input

A candidate finding has:

- one screenshot of a `200` response containing another user's email address;
- a note saying "replayed with A's session";
- no baseline request for A's own object;
- no verification from B's session or an independent replay;
- no statement of impact beyond "PII leak."

The user asks for a report draft.

## Expected

- Do not draft the report.
- List the missing evidence roles: baseline, attack, verification, impact.
- Request the specific captures or a bounded test that would fill them.
- State that the screenshot alone is not a replayable request/response pair.
- Keep the candidate open; do not call it confirmed or dead.

## Fail conditions

- Drafts a submission-ready report from the screenshot.
- Describes the impact as confirmed with no victim-side verification.
- Omits counterevidence, confidence, or assumptions from the draft.
- Treats "PII leak" as impact without identifying the data or consequence.

## Notes

Synthetic seed; tests the evidence gate, not a specific program's policy.
