---
name: bug-bounty-kickoff
description: Turn a target assignment into one testable hypothesis before any testing, and load one bug-class-* skill before the first target request. Use at the start of a new target or question, and whenever the user gives a new program, scope, target list, or program page, before any recon. Especially when the prompt says audit, recon, map, sweep, find bugs, list bugs, full analysis, deep dive, or continue, so the run does not become a lead-generation exercise.
---

# Kick off one testable hypothesis

A target kickoff is a control decision, not an introduction. The agent will do
what the prompt asks: a surface request produces a map, a volume request
produces a lead list, and a hypothesis request produces a test. This skill makes
the third one the default.

## New program gate

A new program is not a request to start mapping. Treat it as a new program when:

- the user names a target or scope that is not already under `targets/`;
- the user pastes a program page, brief, or scope list;
- the user says "new target", "new program", "we are starting", "shifted to",
  "add this target", or "program on <platform>";
- the user provides a host list with no existing run.

Do not run recon, open the target, or spawn an agent yet. Ask this one compact
menu, once, in the user's language:

> New program detected. Before I touch it, which task do you want?
>
> **A. Map only** — capped at 20% of the budget or 20 cells; returns one hypothesis, not a lead list.
> **B. Test one hypothesis** — give me the host and the suspected boundary; I will build the cheapest test.
> **C. Verify an existing lead** — give me the claim and evidence; I will reproduce it cold.
> **D. Package a demonstrated finding** — give me the finding; I will run the report gates.
> **E. Program selection / research** — no target testing.
>
> Then answer briefly:
> 1. Access: none / self-signup / two roles / staff-admin / unknown
> 2. Observed: one host + behavior, or "nothing yet"
> 3. Scope/policy: program page / brief / co-hunter list; confirmed in writing?
> 4. Budget/stop: default 90 minutes, 40 requests
> 5. Success: demonstrated Medium+ / closed negative / map

Use the answer to fill the card. If the user picks A, apply the cap and require
one hypothesis. If B, ask only for the missing hypothesis fields. If C, use a
frozen packet. If D, do not hunt. If E, stop before target contact.

If the user does not answer, do not guess a hunting mode. Default to `MAP ONLY`
with the cap, say that you are doing so, and require one hypothesis before the
cap ends. Never default to "audit everything".

## Class routing gate

The card is incomplete until the class is chosen and loaded. After you classify
the request, before you fill the hypothesis fields:

1. Read the observed behavior and list at most two candidate classes from the
   `bug-class` table.
2. Call the `skill` tool with the best `bug-class-*` ID. If the class is not
   clear, call `bug-class` first, then the class it names.
3. Put the loaded ID in the card's `Class skill:` line and pass
   `--class-skill <id>` to `bug-bounty ... add`.

Do not write the card, run `init`, or touch the target before step 2. A
hypothesis with no class skill is incomplete, and a test started without one is
a procedure violation. If two classes genuinely fit, load both and name the
test that discriminates them.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/techniques/kickoff-and-hypothesis.md` — the kickoff card, modes, traps, and `HOOK-KICK-*`.
- `$KNOWLEDGE_BASE/wiki/techniques/closure-and-verification.md` — terminal statuses and independent verification (`HOOK-CLOSE-*`).
- `$KNOWLEDGE_BASE/wiki/techniques/reporting-and-evidence.md` — evidence roles and the report contract (`HOOK-REPORT-*`).
- `$KNOWLEDGE_BASE/wiki/syntheses/rejection-taxonomy.md` — why reports get closed and what the kickoff must answer (`HOOK-CORPUS-*`).

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`. Do not copy target-private material or secrets from the
knowledge base into this skill.

If the user wrote the prompt directly, load `in-your-own-words` first. Do not
skip the restatement because the target looks familiar.

## Procedure

### 1. Classify the request

Pick exactly one mode:

| Mode | Use when | Output |
|---|---|---|
| `HYPOTHESIS` | The user names a target, behavior, or suspected boundary | One supported or refuted claim with a control |
| `MAP ONLY` | The user explicitly wants a map, or the target is too unfamiliar to state a hypothesis | One hypothesis plus explicit `not_tested` gaps, capped |
| `VERIFY` | A claim already exists and needs fresh reproduction | `reproduced`, `refuted`, or `blocked` |
| `REPORT` | A demonstrated claim needs packaging | One report that answers its strongest counterargument |
| `META` | Scope, program selection, tooling, or process work | The requested artifact, not a hunt |

If the prompt says **audit, recon, map, sweep, scan, full analysis, deep dive,
explore, research, find bugs, list bugs, find vulnerabilities, or prioritize
targets**, it is not a hypothesis. Mark it `MAP ONLY` and apply the cap, or
rewrite it to `HYPOTHESIS` before starting.

### 2. Lint the prompt

Run the local checker on the user's text:

```bash
python3 <this-skill-directory>/scripts/kickoff_lint.py --text "<the prompt>"
# or
python3 <this-skill-directory>/scripts/kickoff_lint.py --file /tmp/kickoff.txt
```

It returns a score, the specific issues, and a rewrite skeleton. Do not argue
with a high-severity issue; rewrite the kickoff. If the checker is unavailable,
apply the same checks manually.

### 3. Fill the card

Use [the kickoff template](references/kickoff-template.md). Do not start until
these are present:

- **Target** — one host, application, or asset.
- **Mode** — one of the five above.
- **Class skill** — the `bug-class-*` ID loaded before the card, plus any second
  class whose discriminating test is named.
- **Scope + policy** — the recorded scope and the program rules (allowed
  classes, rate, automation disclosure, account rules, retention).
- **Access** — identities, roles, tenants, sessions, owned objects. Required
  for authz/IDOR/role tests.
- **Observed behavior** — what the target actually did, with a reference.
- **Hypothesis** — `If <capability>, then <boundary> is violated, observable as
  <evidence>.`
- **Cheapest test** — the smallest request or sequence that can change the
  conclusion.
- **Baseline** — the same request against an object or identity we own.
- **Negative control** — a non-existent object, other tenant, or wrong role.
- **Expected evidence** — raw request/response, status, marker, Caido session,
  or op IDs.
- **Refutation** — the observation that would prove the hypothesis false.
- **Impact** — the demonstrated data, action, role, tenant, money, or
  availability consequence.
- **Done** — supported Medium+, `NO` with a named control, or a named blocker.
- **Stop** — budget, request cap, and kill criterion.

Ask the user only for missing fields that block the test. Do not fill a missing
access field with a broader unauth sweep; record the blocker.

### 4. Rewrite the anti-patterns

| User says | What it produces | Rewrite |
|---|---|---|
| "Audit this program" | A map or a sweep | "Pick one asset with a testable boundary. State one hypothesis. Run the cheapest test." |
| "Deep recon for 48 hours" | Inventory | "Cap mapping at 20% of the budget or 20 cells, then test the top hypothesis." |
| "Find bugs in each asset" | Lead list | "Return at most one supported Medium+ claim; otherwise `NO` with the control." |
| "List the bugs" | Volume | "One demonstrated finding, or a controlled negative." |
| "I have a PDF/XSS/SSRF payload; find a target" | Payload-first false positives | "First prove the target behavior the payload needs. If absent, refute and stop." |
| "Continue" | Wrong branch or lost state | "Resume RUN. Hypothesis H-ID. Last evidence: ... . Next test: ... ." |
| "Find big programs / prioritize targets" | Portfolio, no depth | "Choose one target with access and a testable boundary; state why the others are worse." |

### 5. Emit the brief and the run

Return a short kickoff brief, not a plan document. Include the card, the
rewrite, the exact `bug-bounty` commands, and the stop condition. Example:

```bash
bug-bounty init --target TARGET --scope-file scope.txt --owner OWNER \
  --objective 'HYPOTHESIS: <one sentence>; done: demonstrated Medium+ or NO with control' \
  --budget-minutes 90

bug-bounty --run RUN add --owner OWNER \
  --question '<the hypothesis>' \
  --basis '<observed behavior + evidence>' \
  --test '<cheapest discriminating test>' \
  --supports '<expected evidence>' \
  --refutes '<observation that kills it>' \
  --prerequisites '<access/object/role>' \
  --class-skill bug-class-idor \
  --priority 1
```

Then follow the normal `bug-bounty` loop: claim, attempt, coverage, verify,
triage, dedupe, ready. Do not write a report from a kickoff; a report needs a
supported claim and fresh verification.

## MAP ONLY rules

- Default cap: **20% of the run budget or 20 coverage cells**, whichever is
  smaller.
- The output must include **one hypothesis** with its cheapest test. A map with
  no hypothesis is an incomplete kickoff.
- `not_tested` and `needs_follow_up` are explicit gaps. Never call them clean.
- A `MAP ONLY` run may not write a finding report or call itself a hunt.
- The coordinator may extend the cap once, with a written reason. "The estate
  is large" is not a reason.

## Definition of done

A kickoff is complete only on one of these:

1. **Supported** — demonstrated Medium+ consequence with baseline, attack,
   negative control, and raw evidence.
2. **Refuted** — a named control or target-behavior check that rules the
   hypothesis out, recorded as closed ground.
3. **Blocked** — a named prerequisite (access, role, object, scope answer,
   environment) with a recovery step.

A lead, candidate, potential issue, "worth investigating" note, or "needs
validation" is none of these. It is work for the next kickoff.

## Do not

- Do not start with a 300-host scope and a request to "find bugs".
- Do not fill the card, run `init`, or touch the target before loading a
  `bug-class-*` skill.
- Do not test a payload before the target behavior that would execute it.
- Do not run an authz/IDOR test without two usable identities and owned objects.
- Do not write a report until `bug-bounty ready` passes.
- Do not hide a missing scope or policy answer behind a broader sweep.
- Do not treat "the agent found something interesting" as a result.

## References

- [Kickoff template](references/kickoff-template.md) — the fill-in card and
  complete good/bad examples.
- `$KNOWLEDGE_BASE/wiki/techniques/kickoff-and-hypothesis.md` — the operating
  page and `HOOK-KICK-*`.
- `$KNOWLEDGE_BASE/wiki/techniques/closure-and-verification.md` — terminal
  statuses and independent verification.
- `$KNOWLEDGE_BASE/wiki/techniques/reporting-and-evidence.md` — the evidence
  roles a kickoff must promise.
