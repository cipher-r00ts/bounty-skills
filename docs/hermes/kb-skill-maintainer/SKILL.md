---
name: kb-skill-maintainer
description: "Use for the knowledge-base detector, weekly proposal review, and approved skill implementation. Keeps KB knowledge, skill procedure, hooks, and evals in sync without autonomous skill churn."
version: 1.0.0
author: cipher
license: MIT
metadata:
  hermes:
    tags: [knowledge-base, skills, cron, maintenance, hooks]
---

# KB Skill Maintainer

Operator workflow for moving knowledge from `~/knowledge-base` into the skills
repository at `~/skills` without letting a daily job rewrite prompts on a whim.

The vault owns knowledge and evidence. The skills repository owns procedure,
tooling, and the `skills.map.yaml` lockfile. Hooks are the interface.

## Read order

1. `~/knowledge-base/AGENTS.md` — vault operating contract.
2. `~/knowledge-base/wiki/meta/hook-schema.md` — hook IDs, fields, lifecycle.
3. `~/knowledge-base/wiki/meta/consumption.md` and `skill-integration.md` — how skills consume pages.
4. `~/knowledge-base/proposals/_pipeline.md` — proposal lifecycle.
5. `~/skills/docs/knowledge-base.md` — cadence and promotion rule.
6. `~/skills/skills.map.yaml` — pages, hooks, evals, reviewed revision.

## Hard rules

- **Never edit `~/skills` in proposal mode.** Proposal mode writes only inside
  `~/knowledge-base/proposals/`, `index.md`, `backlog.md`, and `log.md`.
- **Never commit or push in proposal mode.** The operator reviews the proposal.
- **Apply mode handles exactly one proposal.** The target comes from
  `~/.hermes/state/kb_apply_target`; do not pick a different one.
- **Apply mode never pushes or merges.** Work on `kb/<PROP-ID>` and leave the
  branch for review.
- **No target-private material or secrets.** Do not copy `sensitivity: target`
  pages, target data, tokens, cookies, or credentials into a proposal, skill,
  eval, or output.
- **No new skill without demand and supply.** Demand means a repeated workflow
  or failure across hunts. Supply means a stable page, hooks with evidence, and
  an eval. Otherwise update a reference or leave it on the page.
- **Never reuse or redefine a hook ID.** A changed meaning gets a new ID; the old
  one is marked superseded.
- **One writer.** In apply mode, both worktrees must be clean. In proposal
  mode, uncommitted KB changes are the input; do not require the KB to be clean,
  and never touch `~/skills`. Do not overwrite user work in either mode.
- **Respect scope.** The KB is not authorization; `scope.txt` and Hackbot remain
  authoritative.

## Modes

### Detect

Read-only. Run:

```bash
python3 ~/skills/scripts/kb_tick.py --force --no-state
python3 ~/skills/scripts/kb_check.py
```

Report changed pages, affected skills/hooks, checker errors, and stale
proposals. Do not edit anything.

### Proposal

Use for the weekly review. Steps:

1. Read the changed pages and the current skill mappings.
2. Decide whether each change is:
   - no skill action (fact, target-specific, unverified),
   - an update to an existing skill section/reference,
   - a new skill candidate (demand + supply),
   - a Hackbot or docs change.
3. Create or update at most three proposals from
   `~/knowledge-base/templates/proposal.md`. One independent change per
   proposal.
4. Put the affected `HOOK-<OWNER>-<NNN>` IDs in frontmatter and in the
   `## Affected hooks` section.
5. Include evidence, exact change, expected effect, verification, risks, and
   non-goals. Quote only the section being changed; do not paste a full skill.
6. Update `proposals/backlog.md`, `index.md`, and `log.md`.
7. Stop. Do not implement.

If there are no changed pages, no checker errors, and no approved proposal
needing revision, reply with one line: `KB proposal review: no action.`

### Apply

Use only when the operator has approved a proposal and set the target. Steps:

1. Read `~/.hermes/state/kb_apply_target`. If no `PROP-<NNNN>` line exists,
   reply `No approved target.` and stop.
2. Read that proposal. Its status must be `approved`. If not, stop.
3. Confirm both repositories are clean and `~/skills` is on `main` (or already
   on `kb/<PROP-ID>`). If not, stop and report the dirty files or branch.
4. Implement exactly the proposal in `~/skills`. Do not broaden scope.
5. Create or switch to branch `kb/<PROP-ID>`.
6. Update `skills.map.yaml` (including `reviewed_against` and `reviewed_on`),
   the skill's `## Knowledge base` block if needed, and at least one eval case
   under `~/skills/evals/cases/`.
7. Run:

```bash
python3 ~/skills/scripts/kb_check.py
```

8. Commit on the branch. Do not push, merge, or tag.
9. Report the branch, commit, hooks changed, checker result, and what the
   operator must review.

## Promotion rule

Create a new skill only when both are true:

- **Demand:** the same failure or workflow appeared in 2–3 hunts, or the work
  needs its own trigger, tools, permissions, or context.
- **Supply:** a stable KB page, hooks with evidence and counterexamples, and at
  least one eval case.

Otherwise update an existing skill, add a reference, or leave the knowledge on
the page. A new skill is the last resort.

## Output contract

Keep the final message short and factual:

- mode,
- changed pages or proposal IDs,
- affected hook IDs,
- checker result,
- next action for the operator,
- explicit statement that skills were not edited (proposal mode) or that the
  branch is ready for review (apply mode).

## Stop conditions

- The checker reports structural errors.
- A cited hook or page is missing.
- Apply mode: the KB or skills worktree has user changes.
- A proposal would copy target-private material or a secret.
- The requested change would redefine a hook ID.
- The proposal is not `approved` in apply mode.
