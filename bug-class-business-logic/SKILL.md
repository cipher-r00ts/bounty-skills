---
name: bug-class-business-logic
description: >
  Load before the first target request for a business logic hypothesis.
  Test and report business logic flaws: price/quantity abuse, coupons, refunds, approvals, quotas, trials, and workflow bypasses. Use when the application's intended rules can be abused for value or privilege.
---

# Business Logic testing

Business logic is an intent class. There is no parser to break; the finding is that the application's own rules allow an outcome the business did not intend, with a measurable value or privilege consequence.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/logic.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/business-logic.md` — class technique and hooks (HOOK-LOGIC-001..HOOK-LOGIC-004).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when a workflow, price, quota, refund, coupon, approval, trial, or state transition can be abused without a parser or access-control bypass.

## Class model

Learn the intended flow first, including policy and sibling controls. Then test edge values, repeated transitions, concurrency, partial failures, and cross-step state. A UI-only difference is not a finding.

## Where it lives

- Checkout, price, quantity, discount, coupon, and tax.
- Refunds, chargebacks, credits, and transfers.
- Trials, quotas, rate plans, and feature entitlements.
- Approvals, invitations, roles, and multi-step workflows.
- Partial failure, retries, and concurrent state transitions.

## Test sequence

1. Document the intended flow, policy, and expected invariants.
2. Capture a baseline successful transaction or state transition.
3. Change one value or step: negative quantity, repeated coupon, skipped approval, replayed request.
4. Verify the resulting state from the affected account or backend.
5. Quantify the value or privilege impact.
6. Test concurrency only with bounded, non-destructive requests.

## Evidence bar

- The intended rule and where it is documented or observable.
- The baseline and the abused sequence with exact requests.
- The resulting state and the measurable consequence.
- A control showing the normal flow does not allow the outcome.
- Confirmation that no real funds or third-party data were affected.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| Intended behavior | The program's policy or docs allow it. |
| UI-only difference | No server-side consequence. |
| Policy choice | A product decision, not a security bug. |
| Self-only outcome | No victim or business impact. |

## Corpus signal

433 disclosed; 347 valid (80%); 73 paid (17%); median paid $500; top programs: curl, HackerOne, Nextcloud, Node.js third-party modules.

Recent catalog patterns:

- `3610332` — Approval app's file-freshness check can be bypassed by omitting the etag parameter, allowing approval of unreviewed file changes (Nextcloud, medium, $150)
- `3858504` — connect.8x8.com: Automation Builder - Input Validation Issue in Workflow Step Outputs (8x8, high, $1,337)
- `3183520` — Non-premium user can disable Ads in japanese version of dic.pixiv.net (pixiv, high, $3,000)

433 reports, 80% valid, 17% paid, $500 median. The class rewards judgment and policy research, not payload volume.

## Handoff

- `bug-bounty-triage` for intended-behavior review.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
