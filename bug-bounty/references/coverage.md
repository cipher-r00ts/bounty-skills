# Coverage ledger

Coverage answers a different question from closure:

- **Closure** is per angle: what did this test prove, and what control rules it out?
- **Coverage** is per scope cell: which surfaces did we actually examine, for which
  risk classes, and what is still untouched?

A dead angle is a result. An unvisited surface is not. Without a coverage ledger,
"we found nothing on that asset" and "we never looked at that asset" produce the
same report sentence. The ledger keeps them separate.

## The cell

One coverage cell is `surface x risk class`:

- `surface` is a concrete thing: a host, application, endpoint, parameter, object
  class, role boundary, integration, or workflow. Prefer the most specific stable
  label you can defend. `https://host/rest/files/{id}` is better than `the API`.
- `risk_area` is the class being examined: `idor`, `authz`, `authn`, `ssrf`,
  `injection`, `xss`, `csrf`, `business_logic`, `file_upload`, `race`, and so on.
  Use the class that describes the boundary, not the payload.

The latest row for a cell wins. Older rows stay as history; the summary reports
both `entries` (history) and `cells` (latest per surface x risk class).

## Outcomes

| Outcome | Meaning | Required |
|---|---|---|
| `reported` | A supported finding exists for this cell | `--hypothesis H-ID` with a supported claim |
| `no_issue_found` | The test ran and produced a controlled negative | `--evidence` for the test |
| `ruled_out` | A specific control or contradiction closes the cell | `--note` naming the control |
| `not_applicable` | The risk class cannot exist on this surface | `--note` with the reason |
| `needs_follow_up` | A concrete next test remains | `--note` with the next step |
| `not_tested` | The cell is known from the map but not examined | `--note` with where it came from |

`not_tested` and `needs_follow_up` are **open gaps**. They are not failures; they
are the frontier. They block `finish --status completed` while coverage entries
exist. Finish `partial` with a handoff if the budget ends first.

## Commands

```bash
# Coverage agent, after mapping but before testing:
bug-bounty --run RUN coverage \
  --surface 'https://host/rest/files/{id}' --risk-area idor \
  --outcome not_tested --owner coverage-agent \
  --note 'Object route found in the SPA; no execution agent has tested it'

# Execution agent, after a controlled negative:
bug-bounty --run RUN coverage \
  --surface 'https://host/rest/files/{id}' --risk-area idor \
  --outcome no_issue_found --owner execution-H-0001 --hypothesis H-0001 \
  --note 'A vs B on an owned file: 403/404 consistent across read, update and delete' \
  --evidence redacted-idor-negative.txt

# A surface that cannot carry the class:
bug-bounty --run RUN coverage \
  --surface 'https://host/static/' --risk-area idor \
  --outcome not_applicable --owner coverage-agent \
  --note 'No object identifiers or state-changing operations on this path'
```

`context` returns a `coverage` summary. `next` adds a `coverage_queue` ordered
with `follow_up` gaps first, then `map_and_test` cells without a hypothesis, then
cells already linked to a hypothesis. `check` returns `coverage_warnings` for
missing evidence or reasons.

## Map-first use

When the assignment is just a target, the first pass has no vulnerability goal:

1. Build the denominator from the recorded scope: hosts, applications, roles,
   object classes, integrations, and workflows. Do not invent assets outside the
   scope file.
2. Record every known cell as `not_tested` with where it came from. That is the
   coverage denominator, not a claim of exhaustive testing.
3. Add hypotheses only for cells where a concrete attacker capability could
   violate a boundary. `not_tested` without a hypothesis is still visible.
4. Let execution agents turn cells into `no_issue_found`, `ruled_out`,
   `not_applicable`, `needs_follow_up`, or `reported`.
5. Re-read `context` and `next`; the coverage queue is the planner's frontier.

For an object-graph target, a useful matrix is resource x operation x role:
`file`, `folder`, `share`, `comment`, `task`, `group` x `read`, `update`,
`delete`, `move`, `share` x `owner`, `member`, `admin`, `external`. Each cell is
a coverage cell; a single supported cell is a candidate, not a report.

For a host or application target, use `application x risk_area` first, then
narrow to `endpoint x risk_area` for the surfaces that matter.

## Reporting rules

- A report may say "tested" only for cells with an executed outcome that the
  ledger records. A `not_tested` cell is a gap, not a clean result.
- When the budget ends, report the open cells explicitly: "3 of 20 object/role
  cells remain `not_tested`; no claim is made about them."
- A clean result needs a control, not just absence of output. `no_issue_found`
  requires evidence. If there is no control, use `needs_follow_up` or
  `ruled_out` with the reason the cell is closed.
- Do not mark a cell `not_applicable` to make the ledger look complete. The note
  is auditable, and a reviewer will read it.

## Hooks

- `HOOK-PIPE-005` — coverage is not exhaustive testing; state what was and was
  not tested.
- `HOOK-CLOSE-001` — write the angle before testing and end with a terminal
  status and evidence path.
- `HOOK-CLOSE-007` — a controlled negative is a deliverable; keep it.
