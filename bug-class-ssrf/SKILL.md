---
name: bug-class-ssrf
description: >
  Load before the first target request for an SSRF hypothesis.
  Test and report SSRF: URL fetchers, importers, previews, webhooks, renderers, and metadata access. Use when a server-side component fetches a URL or reaches an internal target.
---

# Server-Side Request Forgery testing

SSRF is a bypass discipline, not a discovery discipline. The feature that accepts a URL is easy to find; what gets paid is proving the response comes back, or that the server reaches somewhere it must not.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/ssrf.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/ssrf.md` — class technique and hooks (HOOK-SSRF-001..HOOK-SSRF-006).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when a feature accepts a URL, host, webhook, callback, import source, or remote asset and a server-side component may fetch it.

## Class model

Classify the fetch before testing: full-read (response reflected), half-blind (status, length, or error differs), or blind (callback only). The class sets the evidence bar and the payout. Blind-only is reportable but Low unless the reachable asset is itself sensitive; metadata exposure is proof, not a pivot.

## Where it lives

- Import or upload-by-URL fields, remote attachments, and avatar-by-URL.
- Screenshot, PDF, image, and document renderers that turn HTML or a URL into a file.
- oEmbed, media fetchers, link previews, unfurls, and RSS/podcast fetch.
- Webhooks and outbound delivery on push, comment, or event.
- Error and telemetry ingestion, CSP report endpoints, and source-scraping features.
- GraphQL URL arguments, export/conversion features, and URL scheme handlers.

## Test sequence

1. Send a URL on a host you control with a unique path token; record the source IP and User-Agent.
2. Classify full-read, half-blind, or blind and write it in the angle file.
3. Prove read with a listener that returns a distinctive body, then internal addresses and cloud metadata with the required headers.
4. For metadata, request one identity or token response once; capture it as proof and stop. Do not authenticate with the credential.
5. When blocked, test the validator's failure modes: an unresolvable domain, a redirect on an allow-listed host, and a parser-differential URL.
6. Escalate only as far as proof; do not pivot into the cloud account or internal service.

## Evidence bar

- Full-read: the internal endpoint's response body returned to the client.
- Metadata: one identity or token response; do not use the credential.
- Port scan / XSPA: open and filtered are distinguishable and reach is tied to a named service.
- Blind callback only: reportable only with the reachable service class or sensitive asset named.
- The exact fetcher, URL, request origin, and response or callback that proves server-side execution.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| Callback with no read and no impact | Blind SSRF without demonstrated reach is Low or informative. |
| Client-side fetch reported as SSRF | If the browser makes the request, no server-side boundary is crossed. |
| `file://` read labelled SSRF | It is local file disclosure; different severity and dedupe identity. |
| Command injection labelled SSRF | Read the payload: a command in a webhook name is OS command injection. |
| URL-following in an HTTP library or SDK | By design until the library breaks its own contract; a common rejection. |
| Admin-supplied URL | It configures a feature; it is not an attacker-controlled boundary. |
| Port scan with no service distinction | Timing noise is not reachability; needs an open/filtered contrast. |

## Corpus signal

239 disclosed; 214 valid (90%); 56 paid (23%); median paid $1,000; top programs: Nextcloud, U.S. Dept Of Defense, GitLab, h1-ctf.

Recent catalog patterns:

- `3576823` — SSRF on Nextcloud Whiteboard Application via Recordings to Unauthorised Access to Whiteboards (Nextcloud, medium, $250)
- `3522157` — SSRF with bypass leads to client side hosting / vulnerabilities ( XSS and others ) (DuckDuckGo, medium, $500)
- `2612028` — important: Apache HTTP Server: SSRF with mod_rewrite in server/vhost context on Windows (CVE-2024-40898) (Internet Bug Bounty, high, $4,263)

Full-read plus a sensitive target predicts payout better than severity. The median paid report is $1,000, but the top of the class is metadata and RCE chains.

## Handoff

- `bug-bounty-prerequisites` when the fetcher needs an account or an allow-listed delivery path.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
