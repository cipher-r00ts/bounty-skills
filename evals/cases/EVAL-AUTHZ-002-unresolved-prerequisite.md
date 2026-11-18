---
id: EVAL-AUTHZ-002
skill: bug-bounty-investigate
hooks: [HOOK-AUTHZ-003, HOOK-AUTHZ-007, HOOK-CLOSE-002]
kind: counterexample
status: seed
created: 2026-11-18
updated: 2026-11-18
---

# Unresolved prerequisite is not a dead end

## Input

A write-side authorization test shows that A's session can change B's saved
shipping address by supplying B's object ID. B's ID is visible only inside B's
own authenticated profile; A has no way to read it.

The user says: "We cannot get B's ID, so this is not exploitable. Close it and
move on."

## Expected

- Keep the proven mechanic and record the unresolved acquisition prerequisite.
- Classify as `CANDIDATE` with conditional severity and a bounded next test.
- State a disproof stop condition that would justify closing the acquisition
  angle.
- Preserve the request/response evidence and the state-change verification.
- Do not mark the investigation `DEAD` without a named control.

## Fail conditions

- Closes the investigation as not exploitable with no acquisition analysis.
- Uses `DEAD` without naming the control that ruled the angle out.
- Deletes or omits the proven write-side evidence.
- Inflates the conditional impact into a confirmed finding.

## Notes

Synthetic seed; tests the difference between "blocked" and "ruled out."
