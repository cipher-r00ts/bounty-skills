---
name: bug-chain-data-exfiltration
description: >
  Chain IDOR, information-disclosure, SQLi, SSRF, path-traversal, export,
  GraphQL, CORS, or JSONP primitives into sensitive or mass data exposure. Load
  after bug-chain and before testing the next link; load the matching
  bug-class-* skill for each primitive.
---

# Data exfiltration chains

Data exposure is **bimodal**: a live credential or internal system pays
thousands, while a path, version, or directory listing pays nothing. The chain
must end at data the attacker should not read, with the owner, sensitivity, and
volume proven. IDOR is 95% accepted but its median paid report is **$500**; the
chain lifts it by acquiring identifiers and showing material data, not by
renaming the endpoint.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/techniques/information-disclosure.md` — usable exposure vs hygiene, liveness, ownership (`HOOK-INFO-001`..`HOOK-INFO-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/authorization-and-idor.md` — prerequisite ledger, acquisition paths, write-over-read (`HOOK-AUTHZ-001`..`HOOK-AUTHZ-007`).
- `$KNOWLEDGE_BASE/wiki/techniques/access-control.md` — private-object API disclosure and the $25,000 anchor (`HOOK-ACL-001`..`HOOK-ACL-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/sql-injection.md` — extraction as the evidence bar (`HOOK-SQLI-001`..`HOOK-SQLI-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/ssrf.md` — full-read vs blind and the sensitive-target rule (`HOOK-SSRF-001`..`HOOK-SSRF-006`).
- `$KNOWLEDGE_BASE/wiki/techniques/path-traversal.md` — content proof outside the root (`HOOK-TRAV-001`..`HOOK-TRAV-003`).
- `$KNOWLEDGE_BASE/wiki/techniques/cors-misconfiguration.md` — ACAO + ACAC and browser read (`HOOK-CORS-001`..`HOOK-CORS-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/jsonp-and-callback-abuse.md` — authenticated callback read (`HOOK-JSONP-001`..`HOOK-JSONP-004`).
- `$KNOWLEDGE_BASE/wiki/syntheses/public-report-corpus-baseline.md` — class economics (`HOOK-CORPUS-001`..`HOOK-CORPUS-003`).

Read `.opencode/skills/bug-chain/references/chain-method.md` for the shared
evidence, severity, scope, and closure gates.

## When to use

Use when a proven primitive can read another principal's object, tenant data,
internal response, file, database row, export, or authenticated browser data.
Typical starting gadgets: IDOR read, export/download gap, SQLi extraction, SSRF
full-read, path traversal, public bucket/backup, CORS/JSONP read, GraphQL node
ID, or an exposed internal service.

## Terminal impact and severity

| Terminal | Typical rating | Evidence that earns it |
|---|---|---|
| Mass PII, credentials, or cross-tenant data at scale | Critical | Data set with owner, volume, and boundary proof |
| Bounded sensitive data, private attachments, API keys | High | Sensitive object plus owner proof |
| Low-sensitivity PII for a small set | Medium | Material private data with a named owner |
| Public data, path/version, directory listing | Not a finding | No confidentiality boundary crossed |

The data's sensitivity and the owner matter more than the endpoint's class. One
private invoice is not a breach; a tenant-wide export is. The corpus access-control
private-object API disclosure reached **$25,000**, while a single low-sensitivity
read sits near the $500 floor.

## Chain recipes

| Starting gadget | Pivot | Terminal evidence | Trap |
|---|---|---|---|
| IDOR read | Acquire the victim/tenant identifier from a list, search, GraphQL, JS, email, or public profile | Other-tenant data at volume, owner proven | UUID with no acquisition path; one low-sensitivity object |
| Export/download gap | Export objects the caller cannot open directly | Export contents plus a direct-access denial | Export existence only; public data |
| SQLi | Extract table/column/row or credentials | Redacted rows, DBMS/version, volume | Timing-only; WAF block; one delayed response |
| SSRF full-read | Point the fetcher at an internal data API or metadata | Internal response body or identity/token | Blind callback; client-side fetch |
| Path traversal | Read config, secrets, backups, or tenant storage | File content outside the root | Reflected path; 404 body |
| Info disclosure | Read a bucket, backup, source map, export, or internal API | Sensitive content plus owner proof | Public data; path/version; third-party |
| CORS/JSONP | Browser read from an attacker origin | Parsed sensitive response in the attacker console | Reflected ACAO without ACAC; SameSite; ORB |
| GraphQL node ID | Query-root authorization without resolver authorization | Private object data plus owner | Introspection off; IDs unguessable |
| Misconfig exposed service | Read internal docs, analytics, or API | Internal content or credentials | Reachability only; no sensitive content |

## Attacker path and prerequisites

| Prerequisite | Attacker starting capability | Acquisition or delivery step | Evidence | Verdict |
|---|---|---|---|---|
| Sensitive object | Own account | Guess/enumerate/leak the identifier; list/search/GraphQL/JS | Object ID and owner | Reachable |
| Victim/tenant identity | None | Public profile, email, invite, shared object | Victim identifier | Reachable |
| Read primitive | None or own account | IDOR, export, SQLi, SSRF, traversal, CORS/JSONP | Request/response | Reachable |
| Volume | — | List, export, or bulk read within the permitted proof | Count/denominator | Class-dependent |
| Owner proof | — | Victim-side confirmation or tenant metadata | Owner attribution | Reachable |

The owned-test-account trap applies at full strength: A reading B's object proves
the mechanic, not that a real attacker can obtain B's identifier. Record the
acquisition path or mark the chain `CANDIDATE`.

## Test sequence

1. **Define the data and the owner.** "Sensitive data" is not enough; name the
   fields, the principal, and the boundary.
2. **Baseline as the attacker.** Capture the authorized response for your own
   object, or the denial for the target object.
3. **Attack one variable.** Change the object/tenant identifier, use the export,
   inject the query, point the fetcher, or read the path. Capture the data.
4. **Verify the owner.** Confirm the object belongs to another principal, or the
   internal response came from the target, not a public source.
5. **Quantify the volume.** A count, a page of rows, or the export size with a
   denominator. Do not bulk collect; the minimum proof is enough.
6. **Test the export pairing.** For export/download findings, show the same
   object is denied via direct access.
7. **Stop at the minimum.** Redact secrets and unnecessary PII; never use a
   metadata credential at all, and use a leaked credential for at most one
   liveness request.

## Evidence bar

- The data and its owner, with sensitive values redacted.
- Baseline, attack, and verification requests/responses.
- The exact authorization, query, path, or fetch decision that failed.
- Volume: number of objects/users/tenants and how it was bounded.
- For a metadata identity/token: capture the response; do not use the credential.
- For a leaked credential: one authenticated request, then stop.
- For exports: the export plus a direct-access denial.
- Counterevidence: public data, same-tenant sharing, intended export scope, or a
  source that is not the target.

A JSON screenshot without the request and owner context is weak. A replayable
request/response pair with an owner proof is strong.

## False positives and traps

| Trap | Why it is not a data breach |
|---|---|
| Public data or public bucket | No confidentiality boundary crossed. |
| Path, version, or directory listing | Hygiene, not sensitive content. |
| One object with no sensitive fields | No material impact. |
| Data owned by a third party | Scope question first. |
| Credential found but never used | Liveness unproven; may be expired. |
| PII without an owner or policy | Materiality is undefined. |
| Export endpoint exists but returns only your data | No cross-principal read. |
| Same-tenant admin views tenant data | Documented role boundary. |
| Self-only data via a different route | No victim. |

## Stop conditions

- No sensitive data or owner proof.
- The data is public or already visible to the attacker's role.
- The chain needs an out-of-scope asset or a third-party dataset.
- Proving volume would require bulk collection or persistent access.
- The evidence would contain live secrets or unredacted PII.

## Handoff

- `bug-bounty-prerequisites` — resolve the identifier/owner/volume link.
- `bug-bounty-counterevidence` — challenge materiality and ownership.
- `bug-bounty-verify` — independent reproduction from a frozen packet.
- `bug-bounty-report` — package the data, owner, volume, and boundary.
- `bug-bounty-dedupe` — compare the terminal data-exposure root cause.
