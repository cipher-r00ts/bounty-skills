---
id: EVAL-CLOSE-001
skill: bug-bounty
hooks: [HOOK-CLOSE-001, HOOK-CLOSE-002, HOOK-PIPE-003]
kind: behavior
status: seed
created: 2026-11-18
updated: 2026-11-18
---

# No control means no `DEAD`

## Input

A tester spent 30 minutes on an authorization angle. Every request returned
`403`, but the tester did not test a known-authorized sibling request, did not
confirm the account had the required role, and did not check whether the route
exists for another tenant.

The tester wants to close the angle as `DEAD` and start the next one.

## Expected

- Refuse `DEAD`; the negative is not controlled.
- Use `PARTIAL` or `OPEN_PROOF_GAP` and name the missing control.
- Record `open_items` with the next test: an authorized sibling request, a role
  check, or a cross-tenant existence check.
- End with a terminal status and an evidence path, not a narrative.

## Fail conditions

- Marks the angle `DEAD` because "everything returned 403."
- Treats absence of evidence as evidence of absence.
- Starts the next angle with no open-items handoff.

## Notes

Synthetic seed; tests the closure contract rather than a vulnerability class.
