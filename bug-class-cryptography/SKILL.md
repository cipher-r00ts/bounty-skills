---
name: bug-class-cryptography
description: >
  Load before the first target request for a cryptography hypothesis.
  Test and report cryptographic flaws: weak tokens, padding oracles, ECB, weak randomness, JWT key handling, TLS, and password-reset token construction. Use when a primitive can be decrypted or forged.
---

# Cryptography testing

Cryptography findings need a broken primitive, not a weak-looking algorithm. The evidence is a plaintext, a forged token, a recovered key, or a controlled oracle response.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/crypto.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/cryptography.md` — class technique and hooks (HOOK-CRYPTO-001..HOOK-CRYPTO-003).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when a token, cookie, reset link, encrypted parameter, JWT, TLS endpoint, or random value can be forged, decrypted, or predicted.

## Class model

Distinguish design weakness from exploit. ECB, weak randomness, and padding oracles become findings when you demonstrate the plaintext, forgery, or oracle. A cipher suite or TLS version alone is usually hardening.

## Where it lives

- Password-reset, invite, and verification tokens.
- Encrypted cookies, parameters, and state values.
- JWT signing, key selection, and claim trust.
- Password storage and hashing schemes.
- TLS configuration and certificate validation.
- Random values used for IDs, nonces, and secrets.

## Test sequence

1. Identify the primitive and the secret it protects.
2. Capture known plaintext/ciphertext pairs or a token sample.
3. Test for a controlled oracle, reuse, predictability, or key confusion.
4. Forge or decrypt the minimum value that proves control.
5. Demonstrate the impact: account takeover, data read, or auth bypass.
6. Do not brute-force beyond a bounded proof.

## Evidence bar

- The primitive, the input, and the output that proves the break.
- A plaintext, forged token, key, or oracle response.
- The impact and the affected identity or data.
- A control showing the normal value is rejected or unreadable.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| Weak cipher with no exploit | A design note, not a finding. |
| TLS configuration | Usually hardening unless it enables interception. |
| Self-signed certificate | No attacker impact by itself. |
| Best-practice hashing | No break demonstrated. |
| Scanner crypto hit | A version or algorithm label is not a primitive break. |

## Corpus signal

348 disclosed; 237 valid (68%); 44 paid (13%); median paid $655; top programs: curl, Internet Bug Bounty, Node.js, Nextcloud.

Recent catalog patterns:

- `3800870` — connect.8x8.com/api/v1: JWT Algorithm Confusion Vulnerability (8x8, high, $1,337)
- `3385434` — Predictable proposal participant tokens enable unauthorized access and vote submission (Nextcloud, low, $100)
- `1387366` — elections.k8s.io uses weak session secret key, may place elections at risk (Kubernetes, high, $250)

348 reports, 68% valid, 13% paid, $655 median. The class is rejection-heavy; only a demonstrated break counts.

## Handoff

- `bug-bounty-prerequisites` when the token or key needs a delivery path.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
