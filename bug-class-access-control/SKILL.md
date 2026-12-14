---
name: bug-class-access-control
description: >
  Load before the first target request for an access control hypothesis.
  Test and report broken access control: role, function, tenant, and field-level authorization, admin routes, and mass assignment. Use when a principal can perform an action outside their role.
---

# Access Control / BAC testing

Access control is the best generalist class in the corpus: top-3 by volume, second by total payout, and 91% accepted. The finding is a missing server-side decision at a function, role, tenant, or field boundary.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/acl.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/access-control.md` — class technique and hooks (HOOK-ACL-001..HOOK-ACL-004).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when a lower-privileged principal can invoke a higher-privileged function, cross a tenant boundary, or set a field they should not control.

## Class model

Separate horizontal (same role, different principal), vertical (different role), and tenant boundaries. Object-level IDOR is a sibling skill; this skill covers function-level, role-level, tenant-level, and mass-assignment cases.

## Where it lives

- Admin and staff endpoints reachable with a normal account.
- Role changes, permission grants, and invite flows.
- Tenant/organization boundaries and shared resources.
- GraphQL mutations and field-level authorization.
- Mass assignment on user, role, tenant, and billing objects.
- Subdomain takeover candidates and dangling DNS records (an ACL family).
- UI-hidden routes that the API still accepts.

## Test sequence

1. Establish two identities with different roles or tenants.
2. Capture the authorized baseline for the higher-privileged identity.
3. Replay with the lower-privileged identity and record the exact difference.
4. Verify the state change or data access from the affected principal.
5. Test field-level mass assignment separately from route-level access.
6. Complete the prerequisite ledger for any identifier or role the attacker must obtain.

## Evidence bar

- Both identities, their roles/tenants, and the starting capability.
- Baseline and attack requests/responses or state changes.
- The exact server-side decision that was missing.
- The impact: data, action, role, or tenant consequence.
- The acquisition path for any required identifier or role.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| UI hides the button | The API may still enforce the role. |
| Same-tenant admin can view tenant data | Documented role boundary, not a broken one. |
| 403 on one route, 200 with no data on another | No access to another principal's data. |
| Self-role change | No privilege crossed. |
| Documented delegation | The program intended the access. |

## Corpus signal

1,266 disclosed; 1,155 valid (91%); 266 paid (21%); median paid $500; top programs: Nextcloud, Shopify, U.S. Dept Of Defense, HackerOne.

Recent catalog patterns:

- `3852102` — Revoked deployment collaborator regains access to private comments after active collaborator interaction (Vercel, medium, $1,026)
- `3620539` — Public shares remain accessible via alternate endpoints after owner account is disabled (Nextcloud, medium, $270)
- `3625932` — Unauthorised access with hidden public link creation when sharing to a Team External Member (Nextcloud, low, $100)

The class is a strong generalist bet: 1,266 reports, 91% valid, 21% paid, $420k total. It chains into IDOR, auth, and business logic.

## Handoff

- `bug-bounty-access` for the role and tenant lanes.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
