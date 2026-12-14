# Chain method

Common gates for every `bug-chain-*` skill. The family skill supplies the
terminal recipes; this page supplies the evidence, severity, scope, and closure
discipline that every chain shares.

## The chain loop

1. **Terminal impact.** Name the outcome and the asset or principal it affects:
   account takeover, privilege escalation, data breach, code execution,
   cloud/internal access, financial loss, or shared-origin browser compromise.
   Write the severity ceiling before the path.
2. **Starting capability.** State what the attacker can already do: unauthenticated,
   own account, low-privilege role, victim interaction, or a previously proven
   gadget. The starting capability is the left edge of the chain.
3. **Inventory.** List every proven gadget with its capability, evidence,
   standalone severity, chain role, and missing step. A gadget with no chain role
   is context, not a work item.
4. **Map links.** Write each link as capability → gadget → pivot → next
   capability. The pivot is the acquisition or delivery step that converts one
   capability into the next. If the pivot is missing, the link is unproven.
5. **Discriminate.** Choose the shortest chain with the fewest unresolved links.
   Test the weakest unresolved link first; the strongest gadget does not help if
   the next link is blocked.
6. **Evidence.** Give every link its own baseline, attack, and verification. Give
   the terminal impact one end-to-end replay from the attacker's real starting
   capability.
7. **Price.** Price the terminal impact, discounted to the weakest demonstrated
   link. Do not add gadget severities or build a CVSS score across links.
8. **Close.** Record a terminal status per link. One unresolved link with a
   plausible Medium+ outcome is `CANDIDATE`; a blocked environment is
   `OPEN_PROOF_GAP`; a named control that blocks every attacker path is `DEAD`.
9. **Handoff.** Carry the link ledger, the failed links, and the next
   discriminating test into the next session.

## The link ledger

Write this before the first chain test:

```markdown
# Chain: <terminal impact>

## Starting capability
<unauthenticated / own account / low-priv role / victim interaction>

## Terminal impact and severity ceiling
<whose account, data, role, money, or execution context>

## Links
| # | Capability in | Gadget | Evidence | Pivot / acquisition | Capability out | Status |
|---|---------------|--------|----------|---------------------|----------------|--------|
| 1 | | | | | | |
| 2 | | | | | | |

## Weakest demonstrated link
<link number and why>

## End-to-end replay
<the single procedure that proves the terminal impact>

## Counterevidence
<the strongest benign explanation and why it fails>

## Open items
<unresolved link, next test, disproof stop condition>
```

The ledger is the chain's angle file. A chain without a ledger is a narrative,
not an investigation.

## Evidence gate

Apply `HOOK-REPORT-001`, `HOOK-REPORT-002`, `HOOK-REPORT-003`,
`HOOK-REPORT-005`, and `HOOK-REPORT-007`.

Each link needs:

- the exact starting capability and identity;
- the gadget request/response or captured exchange;
- the pivot request/response that produced the next capability;
- a control that shows the capability was absent before the link;
- the resulting capability, not the endpoint name.

The terminal impact needs:

- one end-to-end replay from the attacker's real starting capability, not from a
  researcher-owned shortcut;
- the victim or asset state change, or the data read, or the command output;
- the scope and policy basis for every asset touched;
- redaction of secrets and unnecessary PII.

A chain of individually proven links is still not a proven chain. The end-to-end
replay is the difference between "these bugs exist" and "this impact is
reachable".

## Severity gate

Severity is the terminal impact, discounted to the weakest demonstrated link.
Gadget severities do not add. Two Low findings do not make a High finding, and a
Critical label on one gadget does not make the chain Critical if the next link is
unproven.

Use these anchors as a starting point, not a formula:

| Terminal impact | Typical ceiling | Anchor |
|---|---|---|
| Account takeover, no interaction | Critical | Access-control critical median $7,750; authentication critical median $6,500 |
| Account takeover, click or low-priv account | High | Authentication high median $2,750 |
| Admin, billing, or cross-tenant control | Critical | Access-control critical median $7,750 |
| Cross-tenant write or bounded private data | High | Access-control high median $1,000 |
| Mass PII, credentials, or private-object API at scale | Critical / High | Private-object API disclosure reached $25,000 |
| Single low-sensitivity object | Medium / not reportable | IDOR median $500; materiality test applies |
| RCE, low-priv or unauthenticated production | Critical | Code-execution p90 $12,000; import chains $29,000–$33,510 |
| Authenticated or sandboxed RCE | High | Code-execution median $1,000 |
| Cloud credential or metadata exposure | High / Critical | One identity/token response and the named control-plane reach; do not use the credential |
| Internal admin or control-plane access | High / Critical | Misconfiguration exposed-service ceiling $12,500 |
| Money duplicated at will | Critical | Business-logic critical reached $15,250 |
| Entitlement or bounded value | High / Medium | Business-logic p90 $4,000 |
| Site-wide script on authenticated pages | High / Critical | XSS high median $1,337; severity is reach and origin privilege |

These are disclosed, HackerOne-only, 2013–2026, program-mixed figures
(`HOOK-CORPUS-002`). They order expectations; they do not predict a program's
payout. The program's taxonomy wins when it is stricter.

Record the severity-change condition: the one piece of evidence that would raise
or lower the terminal rating. Example: "If the export includes other tenants'
attachments, this becomes High." Do not inflate the chain to fit a template.

## Acquisition and delivery gate

Every link has two possible failure points:

- **Acquisition:** how the attacker obtains the value, token, identifier, role, or
  state the gadget needs.
- **Delivery:** how the attacker gets the victim, server, browser, or downstream
  component to consume the gadget's output.

Owning accounts A and B can prove the mechanic. It does not prove that an
attacker who controls only A can obtain B's identifier or make B act. Complete
the prerequisite ledger for every link (`HOOK-AUTHZ-001`..`HOOK-AUTHZ-004`). An
unresolved acquisition or delivery step is a `CANDIDATE`, not a Finding.

## Scope gate

A chain does not expand authorization. Every asset, redirector, callback host,
account, and third-party service in the chain must be inside the recorded scope
and permitted by the program. If a link needs an out-of-scope asset, stop and
record the blocker; do not test it to "complete the chain".

Do not use a found credential, another user's session, or a third-party dataset
merely because it would resolve a prerequisite. The engagement's authorization
controls execution.

## Proof-stop gate

Some chain terminals are valuable precisely because the next step would be
harmful or out of scope:

- **Metadata identity/token:** capture one identity/token response as proof and
  stop. Do not authenticate with it.
- **Leaked credential:** make one authenticated request to prove liveness, then
  stop. The exposure is the finding; enumerating the account is not required and
  is often prohibited (`HOOK-SSRF-005`, `HOOK-INFO-002`).
- **Captured session:** use it once to prove victim access, then stop. Do not
  read unrelated data or change account state beyond the proof.
- **RCE:** show the command's output or a controlled callback; do not persist,
  escalate, or move laterally unless the program explicitly authorizes it.
- **Mass data:** read the minimum rows or objects that prove the boundary and
  volume; do not bulk collect.

A chain that requires crossing one of these stops to become "High" is priced at
the last permitted proof, or reported as a conditional impact with the stop
stated.

## Closure gate

Apply `HOOK-CLOSE-001`, `HOOK-CLOSE-002`, `HOOK-CLOSE-003`, and
`HOOK-CLOSE-007`.

- Each link gets a status: `CONFIRMED-<SEVERITY>`, `PARTIAL`, `DEAD`, `SKIPPED`,
  or `OPEN_PROOF_GAP`.
- `DEAD` needs the specific control that blocks every attacker path for that
  link; otherwise use `PARTIAL` or `OPEN_PROOF_GAP`.
- A negative link is a deliverable. Keep the control and the contrast.
- The chain's status is the status of its weakest link, not its strongest.
- Carry `open_items` across sessions and subagent handoffs.

Do not mark a chain `DEAD` because one payload failed. Do not mark it `CONFIRMED`
because one gadget worked.

## Common chain failures

| Failure | Why it does not reach the terminal impact |
|---|---|
| Severity addition | Low + Low is not High; only the terminal consequence is priced. |
| Owned-account shortcut | A and B prove the mechanic, not attacker acquisition or delivery. |
| "XSS can steal cookies" | HttpOnly, CSP, token binding, or a non-usable session breaks the link. |
| "SSRF can reach metadata" | Without a returned identity/token, the cloud link is unproven. |
| "Open redirect + OAuth" | The code/token must land at the attacker and be usable; exact redirect matching and PKCE can break it. |
| "IDOR can change email" | The attacker must own the target account's identifier and the change must be verified. |
| "CSRF" | SameSite, token, Origin, and re-auth are the control; test them before claiming. |
| "RCE" | Upload accepted, deserialization "possible", or a 500 error is not execution. |
| "Admin" | The starting role may already own the capability; a hidden button is not a boundary. |
| "Mass data" | One object, public data, or path disclosure is not a breach. |
| "Cloud takeover" | Using the captured credential beyond proof is the stop condition, not the next step. |

## Handoff

- `bug-bounty-prerequisites` — resolve the specific missing link.
- `bug-bounty-counterevidence` — challenge the terminal claim and the weakest link.
- `bug-bounty-verify` — independent reproduction from a frozen packet.
- `bug-bounty-report` — package the terminal impact, the link ledger, and the
  evidence.
- `bug-bounty-dedupe` — compare root cause, component, method, and fix for the
  terminal impact, not the gadget title.

## Stop conditions

- No terminal impact, no chain.
- No evidence for a link, no promotion of the chain.
- A link needs an out-of-scope or third-party asset.
- The chain would require destructive, persistent, or availability-affecting
  action without explicit authorization.
- The chain would require using a real user's account, data, or credential beyond
  the permitted proof.
- The only evidence is a scanner label, a version banner, or an error message.
