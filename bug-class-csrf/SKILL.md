---
name: bug-class-csrf
description: >
  Load before the first target request for a CSRF hypothesis.
  Test and report CSRF: state-changing cross-site requests, token validation bypasses, SameSite gaps, login CSRF, and account-takeover chains. Use when a victim's ambient credentials can perform an action.
---

# Cross-Site Request Forgery testing

CSRF is about a state change the victim did not intend, made with the victim's ambient credentials. The finding is the action and its consequence, not the missing token alone.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/csrf.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/csrf.md` — class technique and hooks (HOOK-CSRF-001..HOOK-CSRF-003).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when a state-changing request can be replayed cross-site with the victim's session, or a token, Origin, Referer, or SameSite control can be bypassed.

## Class model

Map the state-changing request first: profile, email, password, MFA, OAuth, admin, billing, delete, transfer, or invite. Then test whether the server accepts it without a valid token or origin check. Login CSRF, logout CSRF, and self-CSRF need a consequence beyond the action itself.

## Where it lives

- Profile, email, password, MFA, and security-question changes.
- OAuth/OIDC account linking, consent, and login flows.
- Admin actions, role changes, and tenant settings.
- Billing, subscription, refund, transfer, and delete actions.
- JSON endpoints that omit preflight or accept form-encoded bodies.
- State-changing GET requests and multi-step forms with weak token binding.

## Test sequence

1. Capture the state-changing request and its baseline response.
2. Remove or alter the CSRF token, Origin, Referer, and SameSite-relevant cookies one at a time.
3. Replay the request from a cross-site HTML form or fetch in a controlled browser.
4. Verify the victim's state changed and record the before/after values.
5. Check whether the token is tied to the session and user, not just present.
6. Build the chain only if the action leads to account takeover, privilege change, or data change.

## Evidence bar

- The cross-site HTML or JavaScript proof and the target request it sends.
- The victim session and the before/after account state.
- The token, Origin, Referer, or SameSite control that was absent or bypassed.
- The consequence of the action (ATO, privilege, data, billing).
- A clean control showing the same action with a valid token is rejected cross-site.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| Logout CSRF | No meaningful state or victim consequence. |
| Missing token on a read-only request | No state change, no CSRF. |
| JSON endpoint with a required preflight | The browser blocks the cross-site request. |
| Self-CSRF | The attacker causes their own state change; no victim. |
| Token present but not validated | Only a finding if the request succeeds without it. |
| GET request with no sensitive action | A click is not a state change. |

## Corpus signal

432 disclosed; 358 valid (83%); 75 paid (17%); median paid $300; top programs: U.S. Dept Of Defense, HackerOne, VK.com, Shopify.

Recent catalog patterns:

- `2513333` — csrftoken not unique to session or specific user and csrfmiddlewaretoken  can be altered (Mozilla, low, $500)
- `1466765` — monitoring.prow-canary.k8s.io is vulnerable to CVE-2022-21703 (Grafana 0-day) (Kubernetes, low, $100)
- `2326194` — Argo CD CSRF leads to Kubernetes cluster compromise (Internet Bug Bounty, high, $4,660)

The class median is $300 and it is worth more as a chain gadget than a standalone target. Account-takeover chains are the exception.

## Handoff

- `bug-bounty-access` for the victim account and session lanes.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
