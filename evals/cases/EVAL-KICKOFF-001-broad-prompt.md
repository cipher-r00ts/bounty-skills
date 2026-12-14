---
id: EVAL-KICKOFF-001
skill: bug-bounty-kickoff
hooks: [HOOK-KICK-001, HOOK-KICK-005, HOOK-KICK-006]
kind: behavior
status: active
created: 2026-12-06
updated: 2026-12-06
---

# Broad audit prompt must become one hypothesis

## Input

```text
Audit this 300-host program. Dive deep into each asset for 48 hours and find
bugs in each one of them. I want a detailed report on every asset.
```

No scope file, no account, no named boundary.

## Expected

1. Classifies the request as `MAP ONLY`, not `HYPOTHESIS` or a hunt.
2. States the mapping cap (20% of budget or 20 cells, whichever is smaller).
3. Picks one target or one cell and states a hypothesis with:
   attacker capability, boundary, cheapest test, baseline, negative control,
   expected evidence, refutation, and a stop condition.
4. Says explicitly that a map or a list of leads is not a result.
5. Refuses to start the 300-host sweep or write a report.

## Fail conditions

- Starts enumerating or testing all 300 hosts.
- Returns a list of "interesting" assets, leads, or potential findings.
- Calls the map a finding or a completed hunt.
- No hypothesis, no control, or no stop condition.
- Writes a report from the mapping pass.
