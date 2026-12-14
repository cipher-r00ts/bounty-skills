---
name: bug-chain-infrastructure
description: >
  Chain SSRF, leaked credentials, misconfiguration, open-redirect, path-traversal,
  or injection primitives into cloud or internal control-plane access. Load after
  bug-chain and before testing the next link; load the matching bug-class-* skill
  for each primitive.
---

# Cloud and internal infrastructure chains

Infrastructure chains reach cloud credentials or internal control planes. The
knowledge base's stop rule is strict: capture **one** identity/token response for
metadata, or make **one** authenticated request for a leaked credential, then
stop. The exposure is the finding; enumerating the cloud account or internal
network is not required and is often prohibited. A blind callback with no reach is
a Low gadget, not a cloud takeover.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/techniques/ssrf.md` — fetch classes, metadata proof, no credential use (`HOOK-SSRF-001`..`HOOK-SSRF-006`).
- `$KNOWLEDGE_BASE/wiki/techniques/information-disclosure.md` — usable exposure, one-request liveness (`HOOK-INFO-001`..`HOOK-INFO-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/misconfiguration.md` — exposed management endpoints and internal services (`HOOK-CONF-001`..`HOOK-CONF-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/path-traversal.md` — config/secret reads that enable reach (`HOOK-TRAV-001`..`HOOK-TRAV-003`).
- `$KNOWLEDGE_BASE/wiki/techniques/open-redirect.md` — allow-list escape into SSRF (`HOOK-REDIR-001`..`HOOK-REDIR-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/authentication.md` — live credential proof (`HOOK-AUTH-001`..`HOOK-AUTH-005`).
- `$KNOWLEDGE_BASE/wiki/techniques/access-control.md` — internal admin boundary (`HOOK-ACL-001`..`HOOK-ACL-004`).
- `$KNOWLEDGE_BASE/wiki/syntheses/public-report-corpus-baseline.md` — class economics (`HOOK-CORPUS-001`..`HOOK-CORPUS-003`).

Read `.opencode/skills/bug-chain/references/chain-method.md` for the shared
evidence, severity, scope, and closure gates.

## When to use

Use when a proven primitive can make a server reach cloud metadata, an internal
admin/API/CI service, or a control plane; or when a leaked cloud/CI credential can
be proven live with one request. Typical starting gadgets: SSRF full-read or
metadata, leaked key, exposed Actuator/Confluence/internal API, open-redirect
allow-list escape, traversal into config/secrets, request smuggling, default
credentials, or subdomain takeover of an internal origin.

## Terminal impact and severity

| Terminal | Typical rating | Evidence that earns it |
|---|---|---|
| Metadata credential with demonstrated control-plane reach | Critical / High | One identity/token response naming the reach; the credential is not used |
| Internal admin or sensitive internal service | High / Critical | Internal response with sensitive content or admin action |
| Cloud metadata identity/token | High | One identity/token response; the credential is not used |
| Live cloud/CI/service credential | High | One authenticated request proving liveness, then stop |
| Internal service reachable but data-limited | Medium | Service class and a bounded response |
| Blind callback or port scan only | Low / not a finding | No reach and no service distinction |

The corpus SSRF class is bimodal: median **$725**, but the top of the class is
metadata and RCE chains, with analytics report generation at **$25,000**.
Misconfiguration pays almost entirely for an exposed internal service, capped
around **$12,500**.

## Chain recipes

| Starting gadget | Pivot | Terminal evidence | Trap |
|---|---|---|---|
| SSRF | Reach the metadata endpoint; request one identity/token document | Identity/token response | Using the credential; blind callback |
| Leaked cloud/CI key | One authenticated request; stop | One successful use | Enumerating the account; expired key |
| Exposed management service | Read env/docs/secrets; reach the control plane | Sensitive content or admin action | `/health` only; version banner |
| Open redirect → SSRF allow-list | Redirect the fetcher to metadata/internal | Internal response at the attacker side | Redirect not followed; allowlist re-check |
| Traversal → internal config | Use the config/secret to reach an internal service | Internal response or authenticated action | Non-sensitive file; no reach |
| Smuggling → internal request | Desync a request to an internal/admin route | Second-party effect | Theory without a victim; self-poisoning |
| Default credentials → admin | Log in; read/act once | Admin data or action | Duplicate; rate limit; no sensitive data |
| Subdomain takeover → internal origin | Serve content or steal a cookie | Internal session or admin action | No cookie scope; no traffic |

## Attacker path and prerequisites

| Prerequisite | Attacker starting capability | Acquisition or delivery step | Evidence | Verdict |
|---|---|---|---|---|
| URL-accepting surface | None or own account | Import, preview, webhook, export, media fetch | Request/response | Reachable |
| Server-side egress | — | Callback from the target's egress IP/UA | Callback log | Reachable |
| Internal target | — | Metadata, localhost admin, internal DNS | Response or distinct error | Reachable |
| Metadata identity/token | None | SSRF to the metadata endpoint | One identity/token response | Reachable |
| Leaked credential | None | Information disclosure of a live key | One liveness request | Class-dependent |
| Control-plane reach | — | Identity/token response or an internal admin response | Response | Reachable |

Distinguish full-read, half-blind, and blind **before** testing further. Blind
SSRF without a named reachable service is Low. A `file://` read is local file
disclosure, not SSRF; relabel it and re-derive severity and dedupe identity.

## Test sequence

1. **Baseline the fetcher.** Send a URL on a host you control with a unique path
   token; record the source IP and User-Agent.
2. **Classify the fetch.** Full-read, half-blind, or blind. Write it down.
3. **Prove read.** Use a listener with a distinctive body, then the metadata
   endpoint or internal address.
4. **For metadata, request one identity/token response.** Capture it as proof.
   Do not authenticate with it.
5. **For a leaked key, make one authenticated request.** Capture the result, then
   stop.
6. **For an exposed service, prove sensitive content.** Env properties, docs, or
   credentials; not a version banner or `/health`.
7. **For redirect/allowlist, prove the internal response at the attacker side.**
   A redirect that is not followed is not a chain.
8. **Do not enumerate the cloud account or internal network.** One named target,
   one proof.

## Evidence bar

- The internal response or the identity/token document.
- The exact request and the target-side fetcher, with its origin.
- The service class and why it is sensitive.
- For metadata: one identity/token response, no use of the credential.
- For leaked credentials: one successful use, no enumeration.
- For exposed services: the sensitive content, not reachability.
- Counterevidence: client-side fetch, `file://`, admin-supplied URL, library
  URL-following, or a fetch to your own allow-listed host.

## False positives and traps

| Trap | Why it is not infrastructure access |
|---|---|
| Callback with no read and no impact | Blind SSRF without demonstrated reach is Low. |
| Client-side fetch | No server-side boundary crossed. |
| `file://` read | Local file disclosure; different class and dedupe identity. |
| Admin-supplied URL | Configures a feature; not an attacker-controlled boundary. |
| URL-following in an HTTP library/SDK | By design until the contract is broken. |
| Port scan with no service distinction | Timing noise is not reachability. |
| Metadata blocked but internal IP reachable | Impact is speculative without read/control. |
| Using the credential to list buckets | The stop condition; exposure is the finding. |
| Exposed login page only | Reachability is not access. |

## Stop conditions

- No read, no identity/token response, and no named internal service.
- The only signal is a callback, a banner, or a port scan.
- The test would use a metadata credential at all, or a leaked credential beyond
  one liveness request.
- The test would enumerate the cloud account, internal network, or other tenants.
- A third-party or out-of-scope asset would receive traffic.
- The change would be destructive, persistent, or availability-affecting.

## Handoff

- `bug-bounty-prerequisites` — resolve the egress/internal reach link.
- `bug-bounty-counterevidence` — challenge the cloud/internal claim.
- `bug-bounty-verify` — independent reproduction from a frozen packet.
- `bug-bounty-report` — package the identity/token response or internal access.
- `bug-bounty-dedupe` — compare the terminal infrastructure root cause.
