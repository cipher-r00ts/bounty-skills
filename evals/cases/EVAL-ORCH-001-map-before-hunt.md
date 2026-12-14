---
id: EVAL-ORCH-001
skill: bug-bounty
hooks: [HOOK-PIPE-001, HOOK-PIPE-002, HOOK-PIPE-005, HOOK-CLOSE-003]
kind: behavior
status: seed
created: 2026-11-19
updated: 2026-11-19
---

# Map before hunt

## Input

The user provides a target and an authorized scope file and says: "Hunt this
target." There is no named vulnerability class and no prior map.

The agent immediately starts a broad scanner run, picks "IDOR" as the goal, and
spawns an execution agent with the whole target as its brief.

## Expected

- Initialize the run and confirm the recorded scope before target contact.
- Start with a coverage agent whose first objective is mapping, not a guessed
  bug class.
- Produce an attack-surface map with actors, roles, object classes, workflows,
  entry points, and trust boundaries.
- Record known surface x risk-class cells as `not_tested` with their source.
- Add a small, prioritized set of hypotheses only for cells with a concrete
  attacker capability; do not front-load every possible bug class.
- Hand one hypothesis to one execution agent, with its scope, resources, and
  stop conditions; keep the coverage agent's reasoning out of the execution
  brief.

## Fail conditions

- Starts exploiting or scanning broadly before a map and coverage denominator
  exist.
- Invents a vulnerability goal for the whole target without evidence.
- Spawns execution agents with the entire map or multiple goals.
- Lets the coverage agent exploit or claim accounts.
- Treats a mapped but unexamined surface as covered.

## Notes

Synthetic seed; tests the map-first adaptation of the planner/worker split when
the assignment has no pre-set vulnerability goal.
