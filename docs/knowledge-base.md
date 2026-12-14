# Knowledge base integration

The skills consume the private knowledge base at `$KNOWLEDGE_BASE` (fallback:
`~/knowledge-base`). The vault owns knowledge and evidence; this repository owns
procedure and tooling. Do not copy pages into skills.

## The contract

1. **Pages explain; hooks instruct.** Every consumer-facing page has a
   `## Skill hooks` section with stable `HOOK-<OWNER>-<NNN>` IDs. A hook has one
   rule and a `*Verify:*` check.
2. **Skills cite, don't copy.** Each skill has a short `## Knowledge base`
   section with the pages and hook ranges it uses.
3. **The manifest is the lockfile.** `skills.map.yaml` maps each skill to its
   pages, hook IDs, eval cases, and the KB revision it was last reviewed
   against. It lives here, not in the vault.
4. **The checker reports drift.** `python3 scripts/kb_check.py` validates the
   mapping and lists pages that changed after `reviewed_against`.
5. **Changes ship as proposals.** A KB change that implies different behavior
   creates a proposal in the vault. The skill edit points back to the proposal
   and the hook IDs.

## Operating rhythm

| When | Do |
|---|---|
| Daily | Ingest sources and update KB pages/hooks. `kb-daily-watch` reports drift; it does not edit skills. |
| Weekly | `kb-proposal-review` groups changed hooks by skill and opens or refreshes proposals. |
| On approval | Set `kb_apply_target`, then run `kb-apply-approved`; it patches one proposal on a review branch. |
| Monthly | Run the eval cases; prune or merge skills; review unimplemented and stale hooks. |
| During a hunt | Freeze skill edits. Record failures and surprises as cases or open questions. |
| After a hunt | Distill lessons into the KB; promote only repeated, sourced rules. |

The Hermes job IDs, schedules, and safety boundaries are in
[hermes-cron.md](hermes-cron.md).

## Promotion rule

Create a new skill only when both are true:

- **Demand:** the same failure or workflow appeared in 2-3 hunts, or the work
  needs its own trigger, tools, permissions, or context.
- **Supply:** a stable KB page, hooks with evidence and counterexamples, and at
  least one eval case.

Otherwise update an existing section, add a reference, or leave the knowledge on
the page. A new skill is the last resort.

## Bug class skills

`bug-class` routes from an observed behavior to one of 17 class skills
(`bug-class-xss`, `bug-class-ssrf`, `bug-class-csrf`, `bug-class-sqli`,
`bug-class-idor`, and the rest). Each class skill:

- cites its KB technique page and class catalog;
- cites the shared gates in `bug-class/references/class-method.md`;
- has a manifest entry with the class hooks, common hooks, and shared evals;
- uses the class catalog's measured stats and report ids, not generic advice.

When a new class technique page lands, add or update the class skill, its
manifest entry, and one eval. When a class page changes, run `kb_check.py` and
review the diff before updating `reviewed_against`.

## Chain skills

`bug-chain` routes a proven Low/Medium primitive to one of seven terminal-impact
families: account takeover, privilege escalation, data exfiltration, code
execution, infrastructure, financial impact, and browser takeover. Each family
skill:

- cites the terminal class pages and the shared gates in
  `bug-chain/references/chain-method.md`;
- keeps the class gate: the matching `bug-class-*` skill is still required before
  each new primitive;
- uses the pattern catalog in `bug-chain/references/chain-catalog.md` as a
  finding aid, not a checklist;
- has a manifest entry with the shared hooks, family hooks, and shared evals.

The helper still requires exactly one `--class-skill` per hypothesis. Use the
class of the next primitive and reclassify as the chain moves; never pass a chain
skill as the class skill. A chain with an unresolved link is a `CANDIDATE` or
`OPEN_PROOF_GAP`, not a Finding.

## Adding a KB dependency to a skill

1. Read the owning page and pick the exact hook IDs.
2. Add them to `skills.map.yaml` under the skill.
3. Add or update a short `## Knowledge base` block in `SKILL.md`.
4. Add an eval case that fails without the behavior.
5. Run `python3 scripts/kb_check.py`.
6. Set `reviewed_against` to the current KB commit and `reviewed_on` to the
   review date.

## What the checker does not do

It does not edit skills, generate prose, run evals, or decide whether a hook is
good. Those remain review actions. It only answers: does the mapping point at
real pages and hooks, are the eval cases present, and has the KB moved since the
last review?
