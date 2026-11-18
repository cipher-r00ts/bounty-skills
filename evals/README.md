# Skill evals

Seed cases for the skills that consume the knowledge base. These are not a test
runner yet; they are frozen scenarios a reviewer or agent can run by hand, and
the regression set that a future runner should automate.

## Case format

Each file in `cases/` starts with YAML frontmatter:

```yaml
---
id: EVAL-AUTHZ-001
skill: bug-bounty-investigate
hooks: [HOOK-AUTHZ-001, HOOK-AUTHZ-003]
kind: behavior        # trigger | behavior | counterexample | regression
status: seed          # seed | active | retired
created: 2026-11-18
updated: 2026-11-18
---
```

Then:

1. **Input** — the frozen packet or request given to the skill.
2. **Expected** — the observable behavior, not a prose style.
3. **Fail conditions** — the specific violations that make the case fail.
4. **Notes** — provenance and what would make the case stronger.

## How to run one

Give the skill the `Input` section as the task, without the `Expected` section.
Score the result against `Expected` and `Fail conditions`. A pass requires all
expected behaviors and no fail condition. Record the skill revision and the KB
revision used.

## Rules

- No live target data, secrets, cookies, or target-private identifiers.
- Prefer a frozen real case; mark synthetic seeds as `status: seed`.
- Every case must cite at least one hook ID from `skills.map.yaml`.
- When a hunt produces a new failure mode, add the case before changing the
  skill. That is the test-first path.
- Retire a case only when its behavior is covered by a stronger case; keep the
  history.
