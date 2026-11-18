# Hermes cron for the knowledge base

Three Hermes cron jobs implement the daily-detect / weekly-propose / manual-apply
loop. The scheduler runs under the Hermes gateway.

| Job | ID | Schedule | Mode | Output |
|---|---|---|---|---|
| `kb-daily-watch` | `5eb1bbd814b3` | daily 00:00 IST | no-agent script | local |
| `kb-proposal-review` | `a865fc5e8220` | Monday 00:00 IST | agent, `kb-skill-maintainer` skill | local |
| `kb-apply-approved` | `4aef183d661b` | paused/manual | agent, `kb-skill-maintainer` skill | local |

Both recurring jobs use `Asia/Kolkata`; `hermes cron list` shows the next run
with a `+05:30` offset.

## Approval gates

There are two human gates; neither is automatic.

1. **Proposal approval.** The weekly job creates proposals with
   `status: draft`. The operator reviews the proposal in Obsidian and changes it
   to `status: approved`. Nothing is applied while it is draft.
2. **Merge approval.** The apply job implements an approved proposal on
   `kb/<PROP-ID>`, runs the checker, and commits. It never pushes or merges. The
   operator reviews the branch diff and merges it.

All three use `--workdir /home/cipher/knowledge-base` where relevant, so the
vault's `AGENTS.md` is loaded. Only the apply job writes to `~/skills`, and only
on a review branch. The two recurring jobs use a 1440-minute catch-up window so
a missed run still happens once when the machine returns.

## Daily detector

`kb-daily-watch` runs `~/.hermes/scripts/kb_tick.py`, a thin wrapper around
`~/skills/scripts/kb_tick.py`. The detector:

1. Runs `kb_check.py` and reads its JSON.
2. Compares the KB against the `reviewed_against` revisions in
   `skills.map.yaml`, including uncommitted changes and new files in `inbox/`,
   `raw/`, `wiki/`, `proposals/`, and `templates/`.
3. Prints changed pages, affected skills/hooks, and checker problems.
4. Stores its last hash in `~/.hermes/state/kb_tick.json` and stays silent when
   nothing actionable has changed.

Useful commands:

```bash
python3 ~/skills/scripts/kb_tick.py --force            # print and update state
python3 ~/skills/scripts/kb_tick.py --force --no-state # read-only digest
python3 ~/skills/scripts/kb_tick.py --json --no-state  # detector state as JSON
hermes cron runs 5eb1bbd814b3
ls -lt ~/.hermes/cron/output/5eb1bbd814b3/ | head
```

Use `--no-state` from an agent or proposal review so a manual look does not
suppress the next daily report.

The detector is read-only. It never edits the KB or the skills.

## Weekly proposal review

`kb-proposal-review` runs every Monday at 09:00 UTC with the
`kb-skill-maintainer` skill in proposal mode. It:

- reads the KB contract, hook schema, proposal pipeline, and skills manifest;
- reviews changed pages and checker output;
- creates or updates at most three proposals in `~/knowledge-base/proposals/`;
- updates `proposals/backlog.md`, `index.md`, and `log.md`;
- never edits `~/skills`, commits, or pushes.

If there are no changed pages and no checker errors, it replies with
`KB proposal review: no action.`

```bash
hermes cron pause a865fc5e8220
hermes cron resume a865fc5e8220
hermes cron run a865fc5e8220
hermes cron runs a865fc5e8220
ls -lt ~/.hermes/cron/output/a865fc5e8220/ | head
```

## Manual apply

`kb-apply-approved` is paused by design. It picks exactly one proposal from
`~/.hermes/state/kb_apply_target`, requires the proposal to be `approved` and
both worktrees to be clean, requires `~/skills` to be on `main` (or already on
`kb/<PROP-ID>`), then implements it on a branch.

1. Set the proposal status to `approved` in the KB.
2. Put its ID on its own line in `~/.hermes/state/kb_apply_target`:

   ```text
   PROP-0001
   ```

3. Resume, run, and pause again:

   ```bash
   hermes cron resume 4aef183d661b
   hermes cron run 4aef183d661b
   hermes cron pause 4aef183d661b
   ```

4. Review the branch named `kb/<PROP-ID>` in `~/skills`. The job commits but
   never pushes or merges.

If the target file has no `PROP-` line, the job replies `No approved target.`

## Adjusting

The subcommands take the job ID, not the display name:

```bash
hermes cron edit 5eb1bbd814b3 --deliver telegram   # if you accept the privacy tradeoff
hermes cron edit a865fc5e8220 --schedule "0 0 * * *"  # daily proposals if desired
hermes cron list
```

## Safety boundaries

- The daily and weekly jobs never edit `~/skills`.
- The apply job edits exactly one approved proposal on a branch.
- No job pushes, merges, or tags.
- Output is delivered locally; the KB may contain private or target-marked
  material, so it is not sent to Telegram by default.
- The detector and checker are read-only; the apply job refuses dirty
  worktrees.
- The Hermes `curator` manages `~/.hermes/skills`, not `~/skills`. The
  `kb-skill-maintainer` skill is a symlink under `~/.hermes/skills/security/`
  and should be pinned if the curator is ever enabled for it.

## Environment note

Hermes' own Python may not have PyYAML. `kb_check.py` detects this and re-execs
under a Python that does, using `KB_CHECK_PYTHON` first, then `/usr/bin/python3`.
`kb_tick.py` does the same detection for the checker invocation.
