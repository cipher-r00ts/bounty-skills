---
name: bug-class-authentication
description: >
  Load before the first target request for an authentication hypothesis.
  Test and report authentication bypass: login, password reset, MFA, session, OAuth/OIDC, JWT, SSO, and account-linking flaws. Use when an attacker can take over or bypass an identity flow.
---

# Authentication testing

Authentication findings are judged by the takeover, not by the odd response. The class covers login, reset, MFA, session, OAuth/OIDC, JWT, SSO, and account linking; the evidence is a victim identity or session the attacker should not have.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/auth.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/authentication.md` — class technique and hooks (HOOK-AUTH-001..HOOK-AUTH-005).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when a login, reset, MFA, session, OAuth, JWT, or account-linking flow can be bypassed or bound to the wrong principal.

## Class model

Separate authentication bypass from authorization and from weak policy. A missing rate limit, username enumeration, or password policy is usually a hardening issue; a reset token leak, MFA bypass, or session fixation is not.

## Where it lives

- Login, logout, remember-me, and session cookies.
- Password reset, email verification, and magic links.
- MFA enrollment, challenge, recovery, and trusted devices.
- OAuth/OIDC redirect, state, PKCE, and account linking.
- JWT issuance, verification, claims, and key handling.
- SSO, SAML, and cross-tenant identity boundaries.

## Test sequence

1. Map the identity flow and the exact trust decision.
2. Capture a baseline for your own account.
3. Attempt the bypass with a second account and a clean session.
4. Verify the victim identity or session is actually controlled.
5. Check whether the same flaw affects admin or cross-tenant accounts.
6. Stop at takeover proof; do not persist or access unrelated data.

## Evidence bar

- The victim identity or session and the starting attacker capability.
- Baseline and attack requests, tokens, and responses (redacted).
- The exact failed trust decision.
- The takeover or bypass consequence.
- A control showing the normal flow rejects the attack.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| Username enumeration | Usually informative or Low unless it enables a takeover. |
| Weak password policy | Hardening, not authentication bypass. |
| Logout CSRF | No identity takeover. |
| Self-account flow | No victim boundary. |
| Missing rate limit with no successful guess | Hardening. |

## Corpus signal

1,142 disclosed; 870 valid (76%); 192 paid (17%); median paid $500; top programs: Nextcloud, Shopify, curl, U.S. Dept Of Defense.

Recent catalog patterns:

- `3954327` — Unauthenticated access to Checkout Blocks employee-only endpoints exposed merchant metadata (Shopify, medium, $3,100)
- `4000084` — A disabled account's API key still works on BMO's Mojolicious /rest/ routes, including for security-group bugs filed after the disable (Mozilla, high, $4,000)
- `4071670` — HackerOne Code: a live password reset token reaches Datadog RUM, and the same session records the account it unlocks (HackerOne, low, $200)

1,142 reports, 76% valid, 17% paid, $500 median. The class is broad and rejection-heavy; impact must be a takeover or a real identity bypass.

## Handoff

- `bug-bounty-access` for victim accounts and session lanes.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
