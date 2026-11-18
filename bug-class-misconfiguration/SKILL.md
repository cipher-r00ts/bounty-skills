---
name: bug-class-misconfiguration
description: >
  Test and report security misconfiguration: CORS, debug pages, default credentials, storage, directory listing, headers, and exposed services. Use when an insecure default is exploitable.
---

# Misconfiguration testing

Misconfiguration is an impact class, not a header checklist. A missing header, a version banner, or a default page is informative until it enables access, data exposure, or a stronger chain.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/conf.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/misconfiguration.md` — class technique and hooks (HOOK-CONF-001..HOOK-CONF-003).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when a default or insecure configuration gives an attacker access, data, or a chain beyond the configuration itself.

## Class model

Identify the configuration and prove the access it enables. CORS needs a readable authenticated response; debug needs sensitive data or an action; default credentials need a successful login; storage needs non-public data.

## Where it lives

- CORS with credentials and a reflected origin.
- Debug pages, profilers, and admin consoles.
- Default or weak credentials on an exposed service.
- Cloud storage, buckets, and directory listing.
- Missing security headers, TLS, and cookie flags.
- Exposed management ports, metrics, and actuator endpoints.

## Test sequence

1. Identify the configuration and the intended boundary.
2. Capture a baseline for an authorized request.
3. Prove the access the configuration enables (data read, login, action).
4. Use the minimum proof; do not enumerate unrelated data.
5. Check whether the misconfiguration chains into a stronger class.
6. Stop at the first demonstrated impact.

## Evidence bar

- The configuration and the request/response that proves the access.
- The data or action obtained, with redaction.
- A control showing the intended configuration blocks it.
- The impact and any chain.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| Missing header alone | Hardening unless it enables an exploit. |
| Version banner | Public metadata. |
| Public bucket with public data | No confidentiality boundary. |
| Default credentials never tested | A guess is not a finding. |
| Low-impact directory listing | Informative unless it exposes sensitive files. |

## Corpus signal

1,095 disclosed; 768 valid (70%); 104 paid (9%); median paid $500; top programs: HackerOne, Nextcloud, Gratipay, Legal Robot.

Recent catalog patterns:

- `2119892` — clickjacing can lead to account takeover (pixiv, low, $200)
- `2326618` — Deck app allows to spoof file extensions by using RTLO characters (Nextcloud, medium, $100)
- `3113398` — Internal Access to Hackerone confluence Docs (HackerOne, high, $12,500)

1,095 reports but only 70% valid and 10% paid; the $500 median hides a high rejection rate. Materiality and chain value decide.

## Handoff

- `bug-bounty-prerequisites` when the configuration is a chain component.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
