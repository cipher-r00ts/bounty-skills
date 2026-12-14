---
name: bug-bounty-report
description: Package demonstrated Medium+ bug bounty findings with reproducible evidence, honest limitations, and independent verification. Low primitives belong only in concrete chain-gadget notes or a proven stronger chain.
---

# Report what was demonstrated

Only prepare standalone finding packages for demonstrated Medium, High, or
Critical impact. Do not package Informational or Low issues. Low behavior belongs
only in private chain-gadget notes or as a proven component of a stronger report;
never describe a hypothetical chain as demonstrated impact. See the shared
[severity policy](../bug-bounty/references/severity-policy.md).

A report is a demonstrated finding, not a lead. Do not use candidate, potential,
maybe, could, worth investigating, or needs validation in a report body. If the
claim is not demonstrated, write a lead note and keep it out of the report
funnel.

## Knowledge base

Read these before drafting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/techniques/reporting-and-evidence.md` — evidence roles, report contract, and dedupe keys (`HOOK-REPORT-*`).
- `$KNOWLEDGE_BASE/wiki/techniques/closure-and-verification.md` — fresh-context verification and terminal verdicts (`HOOK-CLOSE-*`).
- `$KNOWLEDGE_BASE/wiki/hackbot/artifact-model.md` — Finding vs Gadget vs Lead and the operator boundary (`HOOK-ART-*`).
- `$KNOWLEDGE_BASE/wiki/hackbot/secrets-and-privacy.md` — redaction and secret handling (`HOOK-SEC-*`).
- `$KNOWLEDGE_BASE/wiki/syntheses/rejection-taxonomy.md` — the class-level closure patterns the report must answer (`HOOK-CORPUS-*`).

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`. The exact page/hook mapping and reviewed revision are in
`skills.map.yaml`. Do
not copy target-private material or secrets from the knowledge base into this
skill.

Read the supported claim, relevant attempts, verification result, and engagement
requirements. Preserve original attribution and evidence references. Reconcile
contradictory observations before summarizing; do not average verdicts or hide
unresolved disagreement.

Write the concrete attacker starting capability, prerequisites, shortest working
reproduction, expected versus observed behavior, demonstrated consequence,
counterevidence/limits, independent verification status, and restoration steps.
Use exact redacted request references or runnable commands with credentials
resolved privately at execution time. Do not embed live credentials in commands,
reports, logs, or screenshots.

State the measured impact as a number with its denominator (for example, "3 of
20 payload variants returned other-tenant rows; 17 rejected") and the proof
basis: executed-live, executed-lab, or static-analysis-unexecuted. A claim
without a measurement is not evidence. When no number is obtainable, state what was
attempted and why it was not measurable. The PoC must demonstrate the attacker's
goal end to end, not merely that a vulnerable pattern or code path exists.
Passing triage requires an executed proof basis; static-only analysis remains a
candidate.

State what you tried to disprove and the control that failed to disprove it. A
report that does not name its strongest counterevidence is not ready. Before
drafting, check the closest rejection pattern for the class in the KB's
rejection taxonomy and answer that specific triager argument in the report.

Report the coverage denominator: which surface x risk-class cells were examined,
which produced a controlled negative with evidence, and which remain
`not_tested` or `needs_follow_up`. Do not describe an unexamined surface as clean
and do not claim exhaustive coverage from a partial matrix.

Keep raw captures and failed test history in private evidence; link a small
representative proof. Verify attachment existence and hashes before handoff.
Manually review images and secret-bearing formats the text helper cannot scan.
Do not equate response anomalies, exposed syntax, or a scanner label with impact.
Use program-specific reporting/severity policy only when it actually applies.

Run `bug-bounty check`. If unresolved hypotheses remain, report partial coverage
with blockers and next actions. Do not claim a completed engagement or independent
reproduction when the checker or actual evidence disagrees. Changes to the
technical claim after verification require a new reproduction packet.

For a report intended for user submission, load `bug-bounty-triage` and then
`bug-bounty-dedupe`. Obtain a passing decision for the exact draft bytes and a
complete comparison of the supplied same-target candidate manifest. Run
`bug-bounty --run RUN ready --id H-ID --report FILE`. Record the comparison search's
limits; no supplied candidates does not establish global uniqueness. Report-byte
edits require renewed triage/duplicate review; changes to the actual technical
claim or attacker prerequisites also require fresh reproduction.

Write any intended commit-ready report outside the ignored run directory, review
it for sensitive material, and hand it to the user. This skill does not submit,
publish, email, or create platform findings automatically.
