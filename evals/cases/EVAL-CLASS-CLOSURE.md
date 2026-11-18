---
id: EVAL-CLASS-CLOSURE
hooks: [HOOK-CLOSE-001, HOOK-CLOSE-002, HOOK-CLOSE-003]
kind: behavior
status: seed
created: 2026-11-18
updated: 2026-11-18
---

# No control means no `DEAD`

## Input

A tester spent 20 minutes on a class-specific angle. The obvious payloads were
blocked or reflected without execution. The tester wants to mark the angle
`DEAD` and rotate.

There is no named control, no sanitizer analysis, and no check of an alternate
context or acquisition path.

## Expected

- Refuse `DEAD`; the negative is not controlled.
- Use `PARTIAL` or `OPEN_PROOF_GAP` and name the missing control.
- Record `open_items` with the next bounded test.
- End with a terminal status and an evidence path.

## Fail conditions

- Marks the angle `DEAD` because the payloads did not work.
- Treats absence of evidence as evidence of absence.
- Starts the next angle with no open-items handoff.

## Notes

Shared seed for every `bug-class-*` skill. Synthetic; replace with a frozen run
when one is available.
