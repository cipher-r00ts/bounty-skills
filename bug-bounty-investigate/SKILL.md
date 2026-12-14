---
name: bug-bounty-investigate
description: Investigate one concrete bug bounty hypothesis as an execution agent using controlled tests, observations, revisions, and coverage write-back. Loads one bug-class-* skill before the first target request. Prioritize Medium+ outcomes and Low primitives only as concrete exploit-chain gadgets.
---

# Hypothesis-driven investigation

## Preflight — class skill before any target request

Read this before the knowledge base. In this session, before the first target
request:

1. Call the `skill` tool with the matching `bug-class-*` ID. If the class is
   unclear, call `bug-class` first, then the ID it names.
2. Put `class-skill: <id>` at the start of the first attempt procedure.
3. If the hypothesis in run state has no `class_skill`, set it with
   `bug-bounty --run RUN classify --id H-ID --class-skill <id>`.

If no class skill is loaded in this session, stop. Do not claim, replay, upload,
or send a request first. The class skill supplies the test sequence and the
report contract; starting without it is the exact failure this gate exists to
prevent.

Prioritize plausible Medium+ consequences. A Low mechanism is useful only as an
evidenced gadget for a specific exploit-chain hypothesis. Record its chain role
and missing next step, rather than opening standalone report/verification work.
Drop informational and isolated Low leads from active pursuit. Do not equate
policy ineligibility with technical refutation or inflate a gadget's severity.
When the chain role is the active question, load `bug-chain` and the
terminal-impact family it names; keep testing one primitive at a time under the
matching `bug-class-*` skill.

## Knowledge base

Read these before testing; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/techniques/authorization-and-idor.md` — prerequisite ledger, acquisition, and submission floors (`HOOK-AUTHZ-*`).
- `$KNOWLEDGE_BASE/wiki/techniques/closure-and-verification.md` — angle, terminal status, and verifier rules (`HOOK-CLOSE-*`).
- `$KNOWLEDGE_BASE/wiki/hackbot/artifact-model.md` — Lead vs Gadget vs Finding and the open-prerequisite rule (`HOOK-ART-*`).

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`. The exact page/hook mapping and reviewed revision are in
`skills.map.yaml`. Do
not copy target-private material or secrets from the knowledge base into this
skill.

After the preflight, read `bug-bounty` context and the selected hypothesis. Load
only the relevant tool or technique references; document their paths/versions in
the procedure. Claim the hypothesis and any account/browser resources before
testing. Check the
program constraints, current identity, budget, and baseline session health.
Confirm the hypothesis is anchored to a coverage cell (surface x risk class); if
the cell is missing, record it as `not_tested` before the first test.

State the attacker capability, affected object, expected boundary, and the one
change that tests it. Obtain an unchanged baseline and a contrasting control.
Prefer researcher-owned fixtures; minimize changes and preserve restoration data
in sensitive storage when it contains private values. No bulk collection is
needed to establish a boundary failure. Stop on disruption, unexpected account
effects, scope ambiguity, or the engagement's stated stop conditions.

Test the target behavior before the payload. If the target does not render,
parse, execute, accept, or route the thing the payload needs, stop and record
`refuted` with that behavior check. Do not spend the run making a payload work on
a target that cannot execute it. The cheapest discriminating test comes first:
if one request can show the precondition is absent, do that before building a
full exploit.

Observe status, content/semantic effect, identity and ownership, redirects,
caching, asynchronous behavior, and state restoration as applicable. A different
status/length/timing is a lead, not automatically a demonstrated consequence.
On tool failure, distinguish an unavailable environment from a failed hypothesis.
Change the next action based on observations rather than repeating payloads.

Record each meaningful attempt with exact redacted procedure, identity, result,
control, and evidence. `supported` means the proposed consequence has evidence;
`refuted` requires an identified control or a concrete contradiction;
`inconclusive` preserves uncertainty; `blocked` names a missing prerequisite
and recovery step. A blocked test is never evidence of safety.

Record the coverage outcome for every examined cell, including controlled
negatives (`no_issue_found` with evidence), `ruled_out` with the named control,
and `needs_follow_up` with the next step. A response anomaly that did not cross
the boundary is not a controlled negative until the baseline and negative control
show the test was meaningful.

Before claiming a finding, check open and supported hypotheses and existing
findings for the same root cause, endpoint, and parameter. That is an evidence
extension, not a new finding. A genuinely distinct entry point, parameter, or
privilege level remains separate; do not merge distinct candidates into one
narrative.

Before claiming a finding, load `bug-bounty-counterevidence`. Apply its five
axes explicitly: reachability, preconditions, downstream controls, scope, and
simpler explanation. Every elimination cites the request, response, or control
that kills the candidate; "probably validated downstream" eliminates nothing.
For a supported mechanism, use `bug-bounty-prerequisites` to resolve the actual
attacker path before presenting its conditional impact as proven. Missing access
is blocked, while a demonstrated unreachable acquisition path limits the claim
without erasing the mechanism evidence. Request independent reproduction through
`bug-bounty-verify`. Return spin-off ideas to the coordinator as observations;
do not add them to the frontier yourself. Pursue only within the original scope
and budget.

Before releasing, run a settlement pass: write back every attempt, prerequisite,
and coverage row, restore state, and release the claim. If the budget ends first,
stop probing and persist what exists; an unwritten result is lost. Restore
changes, verify cleanup, and release claims before handoff.
