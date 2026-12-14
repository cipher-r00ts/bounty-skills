---
name: bug-class-idor
description: >
  Load before the first target request for an IDOR/BOLA hypothesis.
  Test and report IDOR/BOLA: object-level authorization, identifier acquisition, exports, GraphQL node IDs, and cross-tenant object access. Use when one principal can reach another principal's object.
---

# IDOR / Object-Level Authorization testing

The primitive is not the bug. An object-level authorization finding is reportable only when an attacker who controls only their own account can obtain or affect another principal's object. The missing link is usually acquisition, not exploitation.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/idor.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/authorization-and-idor.md` — class technique and hooks (HOOK-AUTHZ-001..HOOK-AUTHZ-007).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when one account can reference an object belonging to another principal, or a route returns or changes an object without checking ownership.

## Class model

Owning A and B proves the authorization mechanic; it does not prove a real attacker who controls only A can obtain B's identifier. Write the prerequisite ledger before payloads. A proven mechanic with an unresolved acquisition path is a `CANDIDATE`, not a dead end.

## Where it lives

- API object IDs in paths, query strings, JSON bodies, and headers.
- GraphQL node IDs, global IDs, and nested object fields.
- Exports, invoices, attachments, shared documents, and notification payloads.
- Tenant and organization boundaries, memberships, invites, and delegated access.
- Admin and staff routes that use the same object identifiers.

## Test sequence

1. Capture A's authorized baseline request and response for A's own object.
2. Replay with A's session and B's object reference; capture the exact response difference.
3. Verify the data or state change from B's side or an independent replay.
4. Complete the prerequisite ledger: victim object ID, account, session, role, and each acquisition step.
5. If delivery is unresolved but conditional impact is at least Medium, record a `CANDIDATE` with bounded acquisition tests and a disproof stop condition.
6. Test horizontal and vertical boundaries separately; read and write paths have different evidence and severity.

## Evidence bar

- The attacker identity and starting capability (own account, role, tenant).
- The victim identity or object, with sensitive values redacted.
- Baseline, attack, and verification requests/responses bound to captured exchanges.
- The exact authorization decision that failed.
- The acquisition path for every prerequisite, or an explicit `CANDIDATE` marker.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| UI hides the button, but the API enforces the role | Client-side control, not a server-side authorization failure. |
| 403 on one route, 200 with no data on another | No access to another principal's data. |
| Same-tenant admin can view tenant data | Documented role boundary, not a broken one. |
| A can view A's own object via a different route | No cross-principal impact. |
| UUIDv4 with no leak | Acquisition is not demonstrated. |
| Rate limit missing, no successful guess | Hardening, not exploit. |

## Corpus signal

293 disclosed; 279 valid (95%); 47 paid (16%); median paid $500; top programs: U.S. Dept Of Defense, Nextcloud, HackerOne, TikTok.

Recent catalog patterns:

- `3862641` — IDOR allows user to access report details via reference.json endpoint (HackerOne, critical, $15,000)
- `3484601` — Team membership information returned on API level based on ID (Nextcloud, low, $200)
- `3511998` — Private circle can be added to another circle via API despite visibility restriction (Nextcloud, low, $150)

IDOR accepts at 95%, but the median paid report is $500. The high-value cases are the ones with a complete acquisition path and a sensitive object.

## Handoff

- `bug-bounty-access` to establish the second account and role lanes.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
