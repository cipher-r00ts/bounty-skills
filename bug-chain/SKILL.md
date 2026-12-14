---
name: bug-chain
description: >
  Route a proven or partial exploit chain to a higher-severity terminal impact.
  Load after a bug-class-* skill when a Low/Medium gadget may combine with
  another class into account takeover, privilege escalation, data breach, RCE,
  cloud or internal access, financial loss, or site-wide browser compromise.
  Maintains the capability → gadget → pivot → impact ledger and the chain
  evidence bar.
---

# Chain router and severity engine

A chain is a sequence of **capability transfers**, not a count of bugs. The
terminal impact is the finding; each gadget is only a step. Load this skill when
you have a proven primitive and the current conclusion is below the impact the
primitive might reach.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/syntheses/public-report-corpus-baseline.md` — class economics, and which classes are worth more as chain gadgets (`HOOK-CORPUS-001`..`HOOK-CORPUS-003`).
- `$KNOWLEDGE_BASE/wiki/techniques/reporting-and-evidence.md` — evidence roles, counterevidence, severity-change conditions, dedupe (`HOOK-REPORT-001`..`HOOK-REPORT-007`).
- `$KNOWLEDGE_BASE/wiki/techniques/closure-and-verification.md` — angle ledger, terminal status, open items (`HOOK-CLOSE-001`..`HOOK-CLOSE-007`).
- `$KNOWLEDGE_BASE/wiki/techniques/authorization-and-idor.md` — owned-account trap and prerequisite ledger (`HOOK-AUTHZ-001`..`HOOK-AUTHZ-007`).
- `$KNOWLEDGE_BASE/wiki/techniques/authentication.md` — token binding and liveness proof (`HOOK-AUTH-003`).
- `$KNOWLEDGE_BASE/wiki/techniques/open-redirect.md` — OAuth chain pricing and destination control (`HOOK-REDIR-001`, `HOOK-REDIR-002`).
- `$KNOWLEDGE_BASE/wiki/techniques/ssrf.md` — metadata proof and the credential stop (`HOOK-SSRF-005`).
- `$KNOWLEDGE_BASE/wiki/techniques/information-disclosure.md` — one-request credential liveness (`HOOK-INFO-002`).
- `$KNOWLEDGE_BASE/wiki/hackbot/artifact-model.md` — Gadget vs Finding, and the open-prerequisite rule (`HOOK-ART-001`..`HOOK-ART-006`).

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`. The exact page/hook mapping and reviewed revision are in
`skills.map.yaml`. Do not copy target-private material or secrets from the
knowledge base into this skill.

## Load order

1. This skill — choose the terminal impact and write the link ledger.
2. The matching `bug-chain-*` family skill — terminal evidence bar and recipes.
3. The matching `bug-class-*` skill — before the first request for each new
   primitive. A chain skill never substitutes for the class gate.

If the next primitive's class is unclear, load `bug-class` first and then the
class it names. Record the class skill ID on the hypothesis and at the start of
the attempt procedure.

## Terminal impact router

| If the chain ends in... | Load |
|---|---|
| Another principal's account, session, email, password, or MFA | `bug-chain-account-takeover` |
| A role, tenant, admin, billing, or control-plane capability | `bug-chain-privilege-escalation` |
| Sensitive or mass data the attacker should not read | `bug-chain-data-exfiltration` |
| Command or code execution on a server | `bug-chain-code-execution` |
| Cloud credentials, metadata, or an internal service | `bug-chain-infrastructure` |
| Money, entitlement, credits, refunds, or value transfer | `bug-chain-financial-impact` |
| Script execution or data access on a shared browser origin | `bug-chain-browser-takeover` |

If the terminal impact is still unclear, the chain is a lead, not a hypothesis.
Do not collect more gadgets until you can name the outcome and the victim or
asset it affects.

## Starting-class router

A proven primitive can usually reach more than one terminal. Use this table to
generate the shortlist, then pick by target evidence and program value.

| Proven primitive | Plausible terminals | Family skills |
|---|---|---|
| XSS, DOM XSS, CSTI, JSONP callback | ATO, privilege, browser takeover, data | `bug-chain-account-takeover`, `bug-chain-privilege-escalation`, `bug-chain-browser-takeover`, `bug-chain-data-exfiltration` |
| CSRF, clickjacking, SOME | ATO, privilege, financial | `bug-chain-account-takeover`, `bug-chain-privilege-escalation`, `bug-chain-financial-impact` |
| IDOR, access-control gap | ATO, privilege, data | `bug-chain-account-takeover`, `bug-chain-privilege-escalation`, `bug-chain-data-exfiltration` |
| Authentication / reset / OTP / SSO | ATO, privilege | `bug-chain-account-takeover`, `bug-chain-privilege-escalation` |
| Open redirect | ATO (OAuth), infrastructure (SSRF allow-list) | `bug-chain-account-takeover`, `bug-chain-infrastructure` |
| Information disclosure | ATO (session/key), infrastructure, data | `bug-chain-account-takeover`, `bug-chain-infrastructure`, `bug-chain-data-exfiltration` |
| SSRF | Infrastructure, RCE, data | `bug-chain-infrastructure`, `bug-chain-code-execution`, `bug-chain-data-exfiltration` |
| SQL injection | Data, RCE, privilege | `bug-chain-data-exfiltration`, `bug-chain-code-execution`, `bug-chain-privilege-escalation` |
| Path traversal | Data, RCE, infrastructure | `bug-chain-data-exfiltration`, `bug-chain-code-execution`, `bug-chain-infrastructure` |
| Injection, smuggling, deserialization | RCE, infrastructure, browser takeover (cache) | `bug-chain-code-execution`, `bug-chain-infrastructure`, `bug-chain-browser-takeover` |
| Business logic, race | Financial, ATO, privilege | `bug-chain-financial-impact`, `bug-chain-account-takeover`, `bug-chain-privilege-escalation` |
| Misconfiguration | Infrastructure, data, privilege | `bug-chain-infrastructure`, `bug-chain-data-exfiltration`, `bug-chain-privilege-escalation` |
| Supply chain, subdomain takeover | Browser takeover, ATO | `bug-chain-browser-takeover`, `bug-chain-account-takeover` |

The table is a shortlist, not a menu of findings. Each candidate still needs a
proven starting gadget, a named terminal, and a link ledger.

## Chain grammar

```text
starting capability
  → gadget (proven primitive)
  → pivot (acquisition or delivery step)
  → next capability
  → ...
  → terminal impact (data / state / control / money)
```

Each link must answer four questions:

| Field | Question |
|---|---|
| Capability in | What can the attacker already do? |
| Gadget | What primitive is proven, with what evidence? |
| Pivot | How does the gadget produce the next capability? |
| Capability out | What can the attacker do that they could not before? |

The terminal link adds the impact: whose data, which account, what role, how
much money, or what execution context. A gadget that does not change capability
is not a link.

## Gates

Read `references/chain-method.md` before the family skill. It carries the
evidence, severity, scope, and closure rules that every chain shares.
`references/chain-catalog.md` lists common patterns; it is a finding aid, not a
checklist.

The hard gates:

- **Terminal first.** Name the outcome before the exploit path.
- **One link at a time.** Test the weakest unresolved link first.
- **Evidence per link.** A proven gadget does not prove the next link.
- **No severity addition.** Price the terminal impact, discounted to the weakest
  demonstrated link.
- **Scope stays fixed.** A chain does not create authorization for a new asset.
- **Stop at proof.** A metadata token is captured as evidence and not used; a
  leaked credential gets one liveness request, then stop.

The group's severity policy applies: a standalone Low or Informational issue is
not a report candidate, and a Low gadget is retained only when it supplies a
capability for a concrete Medium+ chain
(`.opencode/skills/bug-bounty/references/severity-policy.md`).

## Gadget intake

Record each gadget before deciding to chain it:

| Field | Required |
|---|---|
| Capability | What the attacker can do with it, in one sentence |
| Evidence | Request/response or file path that proves it |
| Standalone severity | The class severity, not the chain severity |
| Chain role | The next capability it could supply |
| Missing step | The exact pivot that is not yet proven |

A gadget with no chain role and no permitted next test is dropped. Keep it in the
target map as context, not as an active work item. A reused primitive is a
Gadget artifact, not a Finding (`HOOK-ART-001`, `HOOK-ART-003`). If the installed
Hackbot build exposes a Gadget artifact, link it to the chain hypothesis rather
than duplicating its evidence. If it does not, record the gadget's capability and
evidence in the chain hypothesis and its prerequisite records; do not promote it
to a Finding.

## Chain selection

Prefer the chain with:

1. the highest terminal impact that is plausible on this target;
2. the fewest unresolved links;
3. the fewest new attacker prerequisites;
4. the shortest permitted test per link;
5. no new scope and no third-party asset.

Do not choose a chain because the first gadget is already proven. The proof you
have is only useful if it shortens the path to the terminal impact.

## Recording in hackbot

One chain is one hypothesis. Do not create a hypothesis per gadget unless the
gadget is genuinely a separate line of inquiry.

```bash
bug-bounty --run RUN add --owner WORKER --priority 4 \
  --class-skill bug-class-idor \
  --question 'Can <starting capability> reach <terminal impact> on <asset>?' \
  --basis 'Observed <gadget> with <evidence>' \
  --prerequisites '<link 1>; <link 2>; <terminal evidence>' \
  --test 'Test the weakest unresolved link with <one discriminating request>' \
  --supports '<terminal outcome and the evidence that would prove it>' \
  --refutes '<the control that would block the terminal step>'
```

The example uses IDOR; substitute the class of the **next primitive you will
test**. Reclassify as the chain moves. Never use a chain skill as the class
skill.

Record each link as a prerequisite and each tested link as an attempt. Claim the
hypothesis first; the helper requires an owned claim for these records:

```bash
bug-bounty --run RUN claim --id H-ID --owner WORKER \
  --resource <account-or-session> --ttl-minutes 20
```

```bash
bug-bounty --run RUN prerequisite --id H-ID --name 'link-1-<slug>' \
  --state reachable --attacker-path '<pivot>' --note '<evidence and limits>' \
  --owner WORKER --evidence link-1.txt

bug-bounty --run RUN attempt --id H-ID --owner WORKER \
  --identity '<attacker identity>' --procedure '<redacted steps>' \
  --observation '<what changed>' --control '<baseline/negative>' \
  --outcome supported --next '<next link>' --evidence link-2.txt
```

Record coverage for every surface × risk area the chain touches. A chain with an
unresolved link is `CANDIDATE` or `OPEN_PROOF_GAP`, not a Finding. If the run is
closed with an open chain, hand off the link ledger and the exact missing test.

## Stop conditions

- The terminal impact cannot be named.
- The next link needs an out-of-scope or third-party asset.
- The chain requires using a real user's account, data, or credential beyond the
  authorized proof.
- The only evidence is a gadget that "should" chain.
- The chain is a bundle of unrelated issues with no shared attacker path.
- The test would be destructive, persistent, or availability-affecting without
  explicit authorization.

## Handoff

- `bug-bounty-prerequisites` — resolve the specific missing link.
- `bug-bounty-counterevidence` — challenge the terminal claim.
- `bug-bounty-verify` — independent reproduction from a frozen packet.
- `bug-bounty-report` — package the terminal impact and the chain.
- `bug-bounty-dedupe` — compare the terminal root cause, not the gadget title.
