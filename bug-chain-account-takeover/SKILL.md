---
name: bug-chain-account-takeover
description: >
  Chain XSS, CSRF, IDOR, authentication, open redirect/OAuth, information
  disclosure, JSONP/CORS, clickjacking, or business-logic primitives into
  another principal's account takeover. Load after bug-chain and before testing
  the next link; load the matching bug-class-* skill for each primitive.
---

# Account takeover chains

Account takeover is the highest-value terminal in the access-control and
authentication families: the corpus critical medians are **$7,750** and
**$6,500** respectively. The chain is not the XSS or the CSRF; it is the
demonstrated ability to log in as, or change the credentials of, another
principal. Price the terminal by interaction (none vs click), victim role, and
whether MFA or re-authentication blocks the final step.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/techniques/access-control.md` — five families, account takeover critical median, boundary proof (`HOOK-ACL-001`..`HOOK-ACL-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/authentication.md` — token binding, reset/OTP/SSO flows, liveness proof (`HOOK-AUTH-001`..`HOOK-AUTH-005`).
- `$KNOWLEDGE_BASE/wiki/techniques/authorization-and-idor.md` — owned-test-account trap and prerequisite ledger (`HOOK-AUTHZ-001`..`HOOK-AUTHZ-007`).
- `$KNOWLEDGE_BASE/wiki/techniques/xss.md` — execution proof, reach, session/token theft (`HOOK-XSS-001`..`HOOK-XSS-007`).
- `$KNOWLEDGE_BASE/wiki/techniques/csrf.md` — defence testing and chain-gadget rule (`HOOK-CSRF-001`..`HOOK-CSRF-003`).
- `$KNOWLEDGE_BASE/wiki/techniques/open-redirect.md` — OAuth `redirect_uri` and scheme filters (`HOOK-REDIR-001`..`HOOK-REDIR-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/information-disclosure.md` — leaked credential liveness (`HOOK-INFO-001`..`HOOK-INFO-004`).
- `$KNOWLEDGE_BASE/wiki/syntheses/public-report-corpus-baseline.md` — class economics (`HOOK-CORPUS-001`..`HOOK-CORPUS-003`).

Read `.opencode/skills/bug-chain/references/chain-method.md` for the shared
evidence, severity, scope, and closure gates. If the vault is at another path,
use the `KNOWLEDGE_BASE` variable; otherwise `~/knowledge-base`.

## When to use

Use when a proven primitive can read or forge a token, change an email or
password, or perform an authenticated action as another principal. Typical
starting gadgets: XSS on an authenticated origin, CSRF on a credential action, an
IDOR on a reset/email token, an OAuth redirect, a leaked session or JWT, a
JSONP/CORS read, a claimable cookie-scoped host, or a clickjacking/SOME action.

## Terminal impact and severity

| Terminal | Typical rating | Evidence that earns it |
|---|---|---|
| Login as the victim, no interaction | Critical | Victim session or a confirmed session token used by the attacker |
| Victim password/email/MFA changed, no interaction | Critical | Victim account state change verified from the victim side |
| Takeover requiring a click or a low-privilege account | High | Victim action plus the resulting session/state change |
| One factor bypassed with a compensating control | Medium | The factor is bypassed but the account is not taken over |
| Session swap with no victim consequence | Not reportable | No account or data effect |

The chain's confidence is the weakest demonstrated link. A leaked cookie that is
never used is a credential-exposure lead, not an ATO. A reset token that is
bound to the victim's session is not an ATO until the binding is defeated.

## Chain recipes

| Starting gadget | Pivot | Terminal evidence | Trap |
|---|---|---|---|
| Stored/reflected XSS | Read a non-HttpOnly session, bearer token, or CSRF token; use it in the victim's session | Victim account state change or one victim-session action | HttpOnly, CSP, token binding, self-XSS |
| XSS + credential change form | Read the CSRF token or call the action directly | Login as the victim or confirmed email/password change | Re-auth prompt, MFA |
| CSRF on email/password change | Victim session performs the change; attacker completes login/reset | Victim state change | SameSite, token, Origin check |
| Open redirect + OAuth | Code/token lands at attacker; exchange or replay it | Token at attacker plus a working login | Exact redirect matching, PKCE, client binding |
| IDOR reset/email token | Consume the token for the victim account | Victim password changed or session obtained | Token bound to session/email; victim ID acquisition |
| Auth-flow flaw | Unbound reset token, OTP step order, SSO identity confusion | Victim session or account state change | MFA, compensating control, intended behaviour |
| Leaked session/JWT or account-capable credential | One authenticated request proves liveness; use once if needed | One successful victim-session action | Expired/decoy token; third-party owner |
| JSONP/CORS authenticated read | Read token/session material or a sensitive profile | Browser-console read with the victim session | SameSite, bearer-only, ORB |
| Subdomain takeover | Serve JS or set a cookie from the claimable origin | Victim session/token captured | Host-only cookie, no script include, no traffic |
| Clickjacking/SOME | Victim performs the one-click change or OAuth consent | Victim account state change | Re-auth, typed confirmation, no actionable element |

## Attacker path and prerequisites

| Prerequisite | Attacker starting capability | Acquisition or delivery step | Evidence | Verdict |
|---|---|---|---|---|
| Victim identifier | None | Known email/username, public profile, list/search, JS | Victim identifier | Reachable |
| Token or session material | None | XSS read, JSONP/CORS read, leaked credential, reset token | Usable token | Class-dependent |
| Credential change action | Own account | Email/password/MFA endpoint that accepts the victim's session | Baseline/attack/verification | Reachable |
| Victim interaction | None | Crafted link, stored payload, clickjacking frame, OAuth consent | Victim-side state change | Class-dependent |
| Final login or state change | — | Complete the flow as the victim | Victim session or account change | Reachable |

Complete the ledger for the final link. An owned account pair proves the
mechanic; it does not prove that a real attacker can obtain the victim's
identifier, token, or click.

## Test sequence

1. **Define the takeover proof.** Login as the victim, change the victim's
   password/email, disable MFA, or use the victim's session once. Write it before
   testing.
2. **Map the final step first.** What does the victim account accept as proof of
   identity? Then work backwards to the gadget that supplies it.
3. **Prove the gadget alone.** XSS execution in the target origin, CSRF defence
   failure, OAuth code at the attacker, IDOR read of the token. Use the matching
   `bug-class-*` skill.
4. **Prove the pivot.** Show the token/action/identifier crossing from the
   attacker to the victim's account. A token that looks reusable is not a pivot.
5. **Replace the owned-account shortcut.** If the pivot used B's own session or
   identifier, record what a real attacker still needs. If unresolved, mark the
   chain `CANDIDATE`.
6. **Verify from the victim side.** Confirm the state change or session from a
   second context. For a write, verify the consequence, not the 200.
7. **Stop at the proof.** One victim state change is enough. Do not persist, lock
   out the victim, or read unrelated data.

## Evidence bar

- The attacker identity and starting capability.
- The gadget evidence: XSS execution in the target origin, CSRF request without
  the defence, OAuth code/token at the attacker, IDOR token read, or leaked
  credential.
- The pivot: the exact request/response that converted the gadget into the
  victim's account capability.
- The terminal: a victim session or a verified victim account state change.
- Counterevidence: HttpOnly, SameSite, CSP, token binding, MFA, re-auth, scope.
- Confidence and the one missing link, if any.

A screenshot of a token is not an ATO. A request/response pair that uses the token
or changes the account is.

## False positives and traps

| Trap | Why it is not an ATO |
|---|---|
| Self-XSS | The victim supplies the payload; no attacker boundary is crossed. |
| HttpOnly cookie with no other token | Script cannot read it; the chain needs a different pivot. |
| CSRF on logout, cart, or preference | No account consequence. |
| OAuth code bound to client/PKCE | The code cannot be exchanged or replayed by the attacker. |
| Reset token bound to the session/email | The victim context is required; test the binding before claiming. |
| Leaked token that is expired or a decoy | No liveness; one request is the proof. |
| Subdomain takeover without cookie scope | The cookie is host-only; no session theft. |
| Clickjacking with re-auth or typed confirmation | The one-click premise fails. |
| Two owned accounts | Proves the mechanic, not attacker acquisition or delivery. |
| Session swap with no consequence | Not reportable without a victim effect. |

## Stop conditions

- No victim account state change or usable victim session.
- MFA or re-authentication blocks the final step and no bypass is proven.
- The chain needs an out-of-scope asset, a third-party identity, or a real user's
  account beyond the authorized test.
- The only evidence is a token that looks reusable.
- The test would lock out, persist on, or disrupt the victim account.

## Handoff

- `bug-bounty-prerequisites` — resolve the missing acquisition/delivery link.
- `bug-bounty-counterevidence` — challenge the takeover claim.
- `bug-bounty-verify` — independent reproduction from a frozen packet.
- `bug-bounty-report` — package the victim state change and the chain.
- `bug-bounty-dedupe` — compare the terminal account-takeover root cause.
