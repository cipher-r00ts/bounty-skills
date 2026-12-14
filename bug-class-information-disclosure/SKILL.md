---
name: bug-class-information-disclosure
description: >
  Load before the first target request for an information disclosure hypothesis.
  Test and report information disclosure: sensitive data in responses, errors, debug pages, source maps, backups, logs, and storage. Use when data is exposed without an authorization break.
---

# Information Disclosure testing

Information disclosure is a materiality class. The question is not whether a file or error is visible; it is whether the data is sensitive, non-public, and useful to an attacker.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/info.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/information-disclosure.md` — class technique and hooks (HOOK-INFO-001..HOOK-INFO-004).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when a response, file, error, or storage object exposes data that should require authorization or should not exist.

## Class model

Classify the data: credentials, tokens, PII, source, internal docs, infrastructure, or public metadata. A version banner or a stack trace alone is usually informative; a credential, private key, or customer record is not.

## Where it lives

- Verbose errors, stack traces, and debug endpoints.
- Source maps, backups, `.git`, `.env`, and editor artifacts.
- API responses with excessive fields or other users' data.
- Directory listing, log viewers, and export files.
- Cloud storage, metadata, and internal documentation.

## Test sequence

1. Identify the exact data and who owns it.
2. Confirm it is not public and not already authorized to your account.
3. Capture the minimum request/response and redact the sensitive values.
4. Determine the materiality: credential, PII, source, internal control, or public metadata.
5. Stop at the minimum proof; do not enumerate other users' data.
6. Check whether the same exposure supports a stronger chain (auth bypass, SSRF, takeover).

## Evidence bar

- The exact request and the redacted data proving the exposure.
- The data classification and why it is sensitive.
- A control showing the same data is not available to an unauthorized identity.
- The potential impact and any chain.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| Version banner | Public metadata, not a finding by itself. |
| Public information | No confidentiality boundary. |
| 403 or directory listing with no files | No data exposed. |
| Non-sensitive stack trace | Informative unless it reveals secrets or paths that enable a chain. |
| Your own data | No cross-user or unauthorized access. |

## Corpus signal

1,639 disclosed; 1,298 valid (79%); 263 paid (16%); median paid $500; top programs: HackerOne, U.S. Dept Of Defense, Nextcloud, curl.

Recent catalog patterns:

- `3513471` — Unauthenticated testing endpoint of notify_push expose internal IP (Nextcloud, medium, $150)
- `3507273` — Email Enumeration via Password-Protected Share Identity Verification (Nextcloud, low, $100)
- `3617729` — Mail contact autocomplete bypasses administrator-configured user enumeration restrictions and expose member information outside the intended scope (Nextcloud, medium, $250)

The class is high-volume but only 79% valid and pays a $500 median. Materiality is the rejection filter.

## Handoff

- `bug-bounty-prerequisites` when the data enables a stronger chain.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
