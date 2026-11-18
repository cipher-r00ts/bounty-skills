# Bug-class method

Common gates for every `bug-class-*` skill. The class skill supplies the
surfaces and test sequence; this page supplies the evidence, closure, and
corpus discipline.

## The loop

1. **Baseline.** Capture the normal, authorized behavior with your own identity.
2. **Attack.** Change one variable that should cross the class boundary.
3. **Verify.** Reproduce the changed result independently, ideally from the
   victim's side or a fresh context.
4. **Impact.** Name the data, state, privilege, or availability consequence.
   A different status code is a lead, not impact.
5. **Deliverability.** Show how a real attacker reaches the primitive from
   their actual starting capability. Owning two test accounts is not delivery.
6. **Close.** Record a terminal status, the control that ruled the angle out,
   or the exact unresolved prerequisite.

## Evidence gate

Apply `HOOK-REPORT-001`, `HOOK-REPORT-002`, `HOOK-REPORT-003`,
`HOOK-REPORT-005`, and `HOOK-REPORT-007`:

- Fill baseline, attack, verification, and impact before drafting.
- Include counterevidence, confidence with rationale, severity-change
  conditions, assumptions, and provenance.
- Bind HTTP evidence to captured exchanges or file paths; prose alone is not a
  replayable pair.
- Run dedupe before submission and after any material revision.
- Stop at `report_ready`; the operator submits.

## Closure gate

Apply `HOOK-CLOSE-001`, `HOOK-CLOSE-002`, `HOOK-CLOSE-003`, and
`HOOK-CLOSE-007`:

- Write the angle and hypothesis before testing.
- A `DEAD` needs the control that rules out every attacker path; otherwise use
  `PARTIAL` or `OPEN_PROOF_GAP`.
- Carry `open_items` across sessions and subagent handoffs.
- A controlled negative is a deliverable; keep it.

## Corpus gate

Apply `HOOK-CORPUS-001` through `HOOK-CORPUS-004`:

- Rank classes by median paid and acceptance rate, not report count.
- Qualify every statistic as disclosed, HackerOne-only, 2013–2026, and
  program-mixed.
- Treat `informative` and `N/A` as program decisions, not technical
  refutations.
- Cite a report by its `reports/<id>` note and original HackerOne URL together.

## Sampling the class catalog

When a class skill says **catalog-backed** (a new class with no technique page
yet), the KB has measured report metadata but no compiled technique page. All 17
current class skills have technique pages; this is the fallback path. Before
encoding a class rule:

1. Open `wiki/reports/by-class/<class>.md`.
2. Pick three recent `Valid` reports, preferring paid ones and write-ups with
   payloads.
3. Read `raw/writeups/hexbrain/reports/<id>.md` for each.
4. Extract the surface, precondition, payload shape, evidence, and any closure
   reason.
5. Put the pattern in the investigation record with the report id. Do not
   promote a single report into a universal rule.

## Handoff

- `bug-bounty-counterevidence` — challenge the candidate before reporting.
- `bug-bounty-prerequisites` — resolve the attacker acquisition or delivery
  path.
- `bug-bounty-verify` — independent reproduction from a frozen packet.
- `bug-bounty-report` — package the supported result.
- `bug-bounty-dedupe` — compare root cause, component, method, and fix.
- `bug-bounty-triage` — assess report readiness and intended behavior.

## Stop conditions

- No baseline or no independent verification.
- The primitive is self-only, admin-configured, or a third-party library
  behaving as designed.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without
  explicit authorization.
- Target-private material, secrets, or unredacted PII would enter the skill,
  report, or chat.
