---
name: bug-chain-financial-impact
description: >
  Chain business-logic, race, CSRF, IDOR, XSS, authentication, or access-control
  primitives into money, entitlement, credits, refunds, or value transfer. Load
  after bug-chain and before testing the next link; load the matching
  bug-class-* skill for each primitive.
---

# Financial impact chains

Financial impact is **money, entitlement, or value moved**, not a missing control.
The invariant is the bug: "refund ≤ charge", "one coupon per account", "seat
count ≤ plan", "balance cannot go negative". Business logic's top critical report
reached **$15,250**, but the median paid report is **$500**; only chains that
move material value pay well.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/techniques/business-logic.md` — assumptions, invariants, races, payment/entitlement (`HOOK-LOGIC-001`..`HOOK-LOGIC-005`).
- `$KNOWLEDGE_BASE/wiki/techniques/csrf.md` — payment/transfer state change (`HOOK-CSRF-001`..`HOOK-CSRF-003`).
- `$KNOWLEDGE_BASE/wiki/techniques/authorization-and-idor.md` — payment instrument/transaction object boundaries (`HOOK-AUTHZ-001`..`HOOK-AUTHZ-007`).
- `$KNOWLEDGE_BASE/wiki/techniques/xss.md` — execution on a payment/checkout origin (`HOOK-XSS-001`..`HOOK-XSS-007`).
- `$KNOWLEDGE_BASE/wiki/techniques/authentication.md` — identity flow to store/account control (`HOOK-AUTH-001`..`HOOK-AUTH-005`).
- `$KNOWLEDGE_BASE/wiki/techniques/access-control.md` — store/tenant control as a financial boundary (`HOOK-ACL-001`..`HOOK-ACL-004`).
- `$KNOWLEDGE_BASE/wiki/syntheses/public-report-corpus-baseline.md` — class economics (`HOOK-CORPUS-001`..`HOOK-CORPUS-003`).

Read `.opencode/skills/bug-chain/references/chain-method.md` for the shared
evidence, severity, scope, and closure gates.

## When to use

Use when a proven primitive can change a price, quantity, currency, discount,
refund, withdrawal, credit, plan, seat, entitlement, or payout; or when a flow can
be replayed, skipped, raced, or performed in the victim's session. Typical
starting gadgets: client-trusted price, coupon/refund race, CSRF on a payment
action, IDOR on a payment instrument, XSS on checkout, role/entitlement upgrade,
or an identity-flow takeover of a store.

## Terminal impact and severity

| Terminal | Typical rating | Evidence that earns it |
|---|---|---|
| Money duplicated or moved at will | Critical | Balance/ledger before and after, reproducible |
| Store/account takeover through a flow | Critical | Store control or payout change |
| Entitlement bypass with meaningful value | High | Paid capability in use without payment |
| Repeatable race with a material outcome | High | Parallel requests, timestamps, duplicated state |
| Bounded abuse requiring unusual conditions | Medium | Value moved with a named precondition |
| Logic quirk with no material loss | Low / not a finding | No value, entitlement, or identity consequence |

Price the **value moved**, not the cleverness of the flow. A free-credit loop with
a $1 impact is not critical. A one-request refund duplication with a $10,000
ledger effect is.

## Chain recipes

| Starting gadget | Pivot | Terminal evidence | Trap |
|---|---|---|---|
| Price/quantity manipulation | Send the modified value through checkout | Balance/order proves underpayment or overcredit | UI-only; server recalculates |
| Race condition | Parallel requests to duplicate or exceed the limit | Two results, timestamps, before/after balance | Single anomalous response; sequential test |
| CSRF on payment/transfer | Victim session performs the transfer/purchase | Victim balance/order change | SameSite; re-auth; no value |
| IDOR on payment instrument | Charge/refund/read another's instrument | Unauthorized transaction or balance change | Object not sensitive; no state change |
| Refund/chargeback state machine | Replay or skip a step | Ledger shows duplication | Intended workflow; reconciliation blocks |
| Entitlement bypass | Obtain the paid capability without payment | Paid capability in use | Cosmetic UI; no value |
| Identity flow → store takeover | Take over the store/admin account | Store control or payout change | Low-value account; compensating control |
| Coupon/credit stacking | Combine rules across accounts or orders | Value duplicated or discount exceeded | Intended promotion; bounded value |

## Attacker path and prerequisites

| Prerequisite | Attacker starting capability | Acquisition or delivery step | Evidence | Verdict |
|---|---|---|---|---|
| A workflow with an invariant | Registered account | Read the flow; write the invariant in one sentence | Flow diagram | Reachable |
| A value to duplicate or skip | — | Coupon, refund, credit, quota, seat, price | Before/after balance | Reachable |
| Concurrency or ordering control | — | Parallel requests, replayed steps, out-of-order transitions | Timestamps and two results | Reachable |
| A second identity | — | Only where the invariant spans accounts | Two sessions | Class-dependent |
| Victim interaction | None | CSRF/XSS/clickjacking on a payment action | Victim state change | Class-dependent |

## Test sequence

1. **Write the invariant before testing.** One sentence: "refund ≤ charge",
   "one coupon per account", "seat count ≤ plan", "balance cannot go negative".
2. **Establish the baseline.** Capture the normal flow and the expected balance,
   entitlement, or ledger state.
3. **Test transitions, not just inputs.** Skip a step, replay a step, or run two
   steps concurrently.
4. **Test numeric edges.** Negative, zero, fractional, maximum, rounding, and
   currency mismatch.
5. **Test multi-account boundaries.** Same email, same payment instrument, same
   device, same tenant.
6. **Use real concurrency for races.** Parallel requests, repeated enough to show
   reproducibility; record timestamps and the duplicated state.
7. **Confirm the outcome, not the response.** Check the balance, entitlement, or
   the second account's state.
8. **Stop at the minimum value.** Do not drain, bulk abuse, or move real money
   beyond the authorized proof.

## Evidence bar

- The invariant, stated in one sentence, and the observed violation.
- Before/after balance, ledger, order, or entitlement state.
- For races: parallel requests, timestamps, and the duplicated state; repeat the
  result.
- For payment abuse: the exact value moved and the account/order it belongs to.
- For entitlement: the paid capability in use without payment.
- Counterevidence: the server recalculates, the workflow is intended, the value is
  cosmetic, or reconciliation blocks the duplication.

A missing rate limit is not a finding. The value moved is.

## False positives and traps

| Trap | Why it is not financial impact |
|---|---|
| Missing rate limit | A control's absence is not an outcome. |
| UI-only restriction | The server may enforce the rule; test it directly. |
| Two accounts sharing an email | Frequently intended behaviour. |
| Single race observation | Needs reproducibility and a material result. |
| Business preference as policy | No stated invariant, no violation. |
| $1 free-credit loop | The value is not material. |
| Prototype pollution without a sink | The pollution is a primitive; the sink is the finding. |
| Coupon abuse within the stated rules | Intended promotion, not a bug. |
| Refund shown in the UI but not settled | Check the ledger, not the confirmation page. |

## Stop conditions

- No invariant and no material outcome.
- The value is cosmetic, bounded to the attacker, or reversed by reconciliation.
- The workflow is documented and matches the observed behaviour.
- The test would move real money, harm a real customer, or require bulk abuse.
- The program excludes financial testing or requires a safer proof.

## Handoff

- `bug-bounty-prerequisites` — resolve the value/identity/concurrency link.
- `bug-bounty-counterevidence` — challenge the business-intent explanation.
- `bug-bounty-verify` — independent reproduction from a frozen packet.
- `bug-bounty-report` — package the invariant, violation, and value moved.
- `bug-bounty-dedupe` — compare the terminal financial root cause.
