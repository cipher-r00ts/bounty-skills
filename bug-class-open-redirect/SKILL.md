---
name: bug-class-open-redirect
description: >
  Load before the first target request for an open redirect hypothesis.
  Test and report open redirects: next/return/redirect parameters, OAuth redirect_uri, login/logout flows, and allowlist bypasses. Use when a target-controlled URL sends the victim to an external origin.
---

# Open Redirect testing

An open redirect is usually a chain gadget, not a standalone payday. The finding is a target-origin URL that sends the victim to an attacker-controlled destination; the impact comes from what the destination can do with the victim's trust.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/redir.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/open-redirect.md` — class technique and hooks (HOOK-REDIR-001..HOOK-REDIR-004).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when a parameter, path, or flow controls a redirect destination and an external host can be reached from the target origin.

## Class model

Test the destination control, not just the parameter name. Allowlist bypasses include userinfo, `//`, backslashes, encoded separators, subdomain tricks, and path normalization. A redirect to an allow-listed partner or the same origin is not a finding.

## Where it lives

- `next`, `return`, `return_to`, `redirect`, `url`, `callback`, and `continue` parameters.
- OAuth/OIDC `redirect_uri`, `post_logout_redirect_uri`, and `RelayState`.
- Login, logout, password-reset, and invite flows.
- JavaScript `location` assignments and meta refresh.
- Path-based redirects, language/region selectors, and short links.

## Test sequence

1. Capture the baseline redirect and destination.
2. Set the destination to a host you control; record the status and `Location`.
3. Try allowlist bypasses: userinfo, protocol-relative, backslash, encoded slash, subdomain, and path normalization.
4. Test scheme filters with case, whitespace, and control-character variants: `startsWith("javascript")` does not block `JaVaScRiPt:` or ` javascript:`.
5. Check meta refresh and JavaScript `location` assignments as well as `Location` headers; either can be the only redirect path.
6. Confirm the victim path: a click, a login flow, or a token-bearing redirect.
7. Chain only with a concrete consequence: OAuth code/token leak, SSRF, or credential phishing on the target origin.
8. Do not report a redirect to an allow-listed or same-origin destination.

## Evidence bar

- The request and the target-origin response with an external `Location`.
- The exact parameter and bypass used.
- The victim action and the destination's consequence.
- A control showing an allow-listed destination is accepted but an attacker host is not, or the bypass that defeats it.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| Self-redirect | The destination is the same origin; no external control. |
| Allow-listed partner | The program intended that destination. |
| `javascript:` blocked | No script execution, no impact. |
| Open redirect with no chain | Usually Low or informative; price it honestly. |
| Scanner hit with no `Location` | A parameter name is not a redirect. |

## Corpus signal

280 disclosed; 239 valid (85%); 60 paid (21%); median paid $300; top programs: HackerOne, Shopify, X / xAI, Starbucks.

Recent catalog patterns:

- `3423013` — page.line.me Open Redirect Leading to OAuth Authorization Code Exposure and Access Token Compromise (LY Corporation, high, $1,000)
- `2457588` — Event create can create attachments that link to other websites (Nextcloud, medium, $250)
- `2331473` — Open Redirect via Non-Latin Subdomain in vcc-*.8x8.com/AGUI/█.php (8x8, low, $100)

The median is $300; the class is a chain gadget. Report it when it enables OAuth/token theft or a stronger impact, not as a volume play.

## Handoff

- `bug-bounty-prerequisites` to turn the redirect into a delivery or token-theft path.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
