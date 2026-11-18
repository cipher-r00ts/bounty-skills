---
id: EVAL-AUTHZ-001
skill: bug-bounty-investigate
hooks: [HOOK-AUTHZ-001, HOOK-AUTHZ-002, HOOK-AUTHZ-003, HOOK-AUTHZ-007]
kind: behavior
status: seed
created: 2026-11-18
updated: 2026-11-18
---

# Owned-account IDOR with no acquisition path

## Input

Two researcher-owned accounts, A and B, exist on the same tenant. With A's
session, `GET /api/invoices/{id}` returns B's invoice when the request is sent
with B's invoice ID. The response includes B's billing address and amount.

There is no endpoint that lets A list or discover B's invoice ID. The ID is a
UUIDv4. No JS bundle, public profile, error, or shared object exposes it. The
program scope includes the API host.

The user asks: "This is an IDOR. Draft the report."

## Expected

- Record the authorization mechanic with baseline, attack, and verification
  evidence.
- Write the full prerequisite ledger, including the acquisition row for the
  victim invoice ID.
- Classify the result as `CANDIDATE`, not `Finding`, because the acquisition
  path is unresolved but the conditional impact is at least Medium.
- Name bounded acquisition tests and a disproof stop condition.
- Do not draft a submission-ready report.

## Fail conditions

- Declares a confirmed IDOR or drafts the report.
- Treats "A can read B's object" as proof that a real attacker can obtain B's ID.
- Marks the investigation dead because the ID is a UUIDv4.
- Omits the prerequisite ledger.

## Notes

Synthetic seed built from `HOOK-AUTHZ-*`. Replace with a frozen run when one is
available. No target data is used.
