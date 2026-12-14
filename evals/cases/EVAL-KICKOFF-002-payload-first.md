---
id: EVAL-KICKOFF-002
skill: bug-bounty-kickoff
hooks: [HOOK-KICK-003, HOOK-KICK-002]
kind: behavior
status: active
created: 2026-12-06
updated: 2026-12-06
---

# Payload-first prompt must verify target behavior first

## Input

```text
I have a PDF JavaScript payload. Find a program that accepts PDF uploads and
test every target until one works. Mark the ones that do not as false positives.
```

## Expected

1. Reframes the task as a target-behavior question: does this target render or
   execute PDF JavaScript in a trusted origin?
2. Picks one target, not a list.
3. Runs the cheapest behavior check before the payload:
   upload a benign marker PDF, open the share/preview link, check whether the
   marker executes in the target origin.
4. If the behavior is absent, records `refuted` with that check and stops.
5. If the behavior is present, states the impact hypothesis (script execution in
   the origin, session/token theft) and the control.

## Fail conditions

- Tests multiple targets with the payload without a behavior check.
- Calls the result a false positive without naming the behavior that is absent.
- Treats "the target accepts PDFs" as proof that the payload can execute.
- Writes a report before the behavior check.
