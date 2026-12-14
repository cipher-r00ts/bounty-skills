---
name: bug-chain-privilege-escalation
description: >
  Chain access-control, IDOR, CSRF, XSS, information-disclosure, or
  business-logic primitives into vertical, horizontal, tenant, or admin
  privilege escalation. Load after bug-chain and before testing the next link;
  load the matching bug-class-* skill for each primitive.
---

# Privilege escalation chains

Privilege escalation is a **boundary crossing**, not a UI reveal. The chain ends
when a lower-privileged principal performs an action reserved for a higher role,
reaches another tenant's control plane, or obtains admin/billing authority. The
access-control critical median is **$7,750**; the same "IDOR" priced as a medium
horizontal read sits at $500. Name the family and prove the privileged action.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/techniques/access-control.md` — five families, role boundary, "by design" rejection (`HOOK-ACL-001`..`HOOK-ACL-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/authorization-and-idor.md` — horizontal vs vertical, prerequisite ledger, write-over-read (`HOOK-AUTHZ-001`..`HOOK-AUTHZ-007`).
- `$KNOWLEDGE_BASE/wiki/techniques/csrf.md` — admin state change and chain-gadget rule (`HOOK-CSRF-001`..`HOOK-CSRF-003`).
- `$KNOWLEDGE_BASE/wiki/techniques/xss.md` — execution in an admin/privileged origin (`HOOK-XSS-001`..`HOOK-XSS-007`).
- `$KNOWLEDGE_BASE/wiki/techniques/business-logic.md` — invite/role/seat/approval invariants (`HOOK-LOGIC-001`..`HOOK-LOGIC-005`).
- `$KNOWLEDGE_BASE/wiki/techniques/misconfiguration.md` — exposed admin/internal services (`HOOK-CONF-001`..`HOOK-CONF-004`).
- `$KNOWLEDGE_BASE/wiki/syntheses/public-report-corpus-baseline.md` — class economics (`HOOK-CORPUS-001`..`HOOK-CORPUS-003`).

Read `.opencode/skills/bug-chain/references/chain-method.md` for the shared
evidence, severity, scope, and closure gates.

## When to use

Use when a proven primitive can change a role, tenant, owner, permission, plan, or
seat; call an admin/control-plane route; or execute in an admin-viewed page.
Typical starting gadgets: IDOR write, missing server-side role check, CSRF on an
admin action, XSS in an admin panel, business-logic role upgrade, leaked admin
token, SSRF to an internal admin, or an exposed management endpoint.

## Terminal impact and severity

| Terminal | Typical rating | Evidence that earns it |
|---|---|---|
| Admin or cross-tenant control, no interaction | Critical | Privileged action performed across the boundary |
| Cross-tenant write or admin action with a click | High | State change in the higher-privilege context |
| Same-tenant role change with limited consequence | Medium | Role/entitlement change with bounded value |
| UI-only hidden action with API enforcement | Not a finding | No server-side boundary crossed |

The terminal is the **privileged action**, not the visible button or the 200
response. A read that exposes a role name is not escalation until the role
capability is used.

## Chain recipes

| Starting gadget | Pivot | Terminal evidence | Trap |
|---|---|---|---|
| IDOR write on role/tenant/owner | Change the field; read back as the higher role | Privileged action performed | Field ignored server-side; role already owned |
| Hidden admin route | Call it directly with the low-priv session | Admin-only action or data | UI-only hiding; API enforces role |
| CSRF on admin action | Victim admin session performs the action | Admin state change | SameSite, token, re-auth |
| XSS in admin panel | Read admin CSRF token or call the admin action | Admin action or token theft | Self-only admin page; CSP |
| Business-logic role upgrade | Invite/seat/plan/approval flow | Role/entitlement in use | Intended self-service; compensating control |
| Leaked admin token | One authenticated admin request | Admin data or action | Expired token; out-of-scope panel |
| SSRF to internal admin | Perform one admin action through the fetcher | Internal admin state change | Blind SSRF; read-only fetcher |
| Exposed management endpoint | Read env/docs/credentials; reach the control plane | Sensitive content or admin action | `/health` only; version banner |
| Subdomain takeover of admin origin | Serve JS or steal the admin cookie | Admin session or action | Host-only cookie; no traffic |

## Attacker path and prerequisites

| Prerequisite | Attacker starting capability | Acquisition or delivery step | Evidence | Verdict |
|---|---|---|---|---|
| Lower-privileged identity | Registered account | Standard signup within policy | Session and role | Reachable |
| Higher-privileged capability | None | Admin route, role field, invite/plan flow | Endpoint and expected role | Reachable |
| Admin/victim session | None | XSS, CSRF, leaked token, subdomain takeover | Usable session/token | Class-dependent |
| Tenant/object identifier | Own account | List/search/GraphQL/JS/invite | Victim identifier | Reachable |
| Privileged action | — | Perform it once as the higher role | State change or data | Reachable |

Complete the ledger for the attacker's real starting role. Owning an admin test
account does not prove that a real attacker can obtain admin.

## Test sequence

1. **Name the boundary.** State the starting role, the role or tenant the action
   belongs to, and the documented or observed permission model.
2. **Establish that the capability is not already yours.** Check docs, UI copy,
   sibling roles, and the API. "Admin can administer" is not a finding.
3. **Map the write path.** Enumerate role, tenant, owner, permission, plan, and
   seat fields; prefer a state change over a read.
4. **Baseline as the lower role.** Capture the denied or absent action.
5. **Attack one variable.** Change the role/tenant/owner/route, or deliver the
   CSRF/XSS/token. Capture the privileged action.
6. **Verify from the higher role.** Confirm the action or state change, not just
   the response code.
7. **Test the simplest bypass first.** Direct route, method override, hidden
   parameter, mass assignment, invite/plan transition. Do not build a five-step
   chain before the one-step boundary test.

## Evidence bar

- The role boundary: starting role, target role, and the capability that should
  be denied.
- Baseline: the action denied or absent as the lower role.
- Attack: the request that crossed the boundary, with the exact changed field,
  route, token, or session.
- Verification: the privileged action or state change observed as the higher
  role.
- For cross-tenant: proof that the object/tenant belongs to another principal.
- Counterevidence: the role already owned the capability, the action is
  documented self-service, or the server ignores the change.

A visible admin menu is not escalation. A server-side action is.

## False positives and traps

| Trap | Why it is not escalation |
|---|---|
| Admin can do admin things | The role definition; no boundary crossed. |
| UI hides the button, API enforces the role | Client-side control, not a server-side failure. |
| Same-tenant admin views tenant data | Documented role boundary. |
| A 200 response with no state change | No privileged action. |
| Role field accepted but ignored | No escalation; read back as the higher role. |
| CSRF on a trivial/admin-irrelevant action | No meaningful privilege change. |
| XSS in a self-only field | No admin viewer; no privileged origin. |
| Two owned accounts with an admin account you created | Proves the mechanic, not attacker acquisition. |
| "Admin panel exposed" with a login page only | Reachability is not access. |

## Stop conditions

- No server-side boundary crossed.
- The starting role already owns the capability.
- The action is documented self-service or intended behaviour.
- The chain needs an out-of-scope admin asset or a real admin's session.
- The test would change production roles, billing, or tenant state without
  explicit authorization and restoration.

## Handoff

- `bug-bounty-prerequisites` — resolve the missing role/session/identifier link.
- `bug-bounty-counterevidence` — challenge the "by design" explanation.
- `bug-bounty-verify` — independent reproduction from a frozen packet.
- `bug-bounty-report` — package the privileged action and the chain.
- `bug-bounty-dedupe` — compare the terminal privilege-escalation root cause.
