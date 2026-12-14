---
name: bug-chain-browser-takeover
description: >
  Chain XSS, DOM XSS, CSTI, JSONP, CORS, clickjacking/SOME, supply-chain,
  subdomain-takeover, or cache-poisoning primitives into script execution or data
  access on a shared or privileged browser origin. Load after bug-chain and
  before testing the next link; load the matching bug-class-* skill for each
  primitive.
---

# Browser takeover chains

Browser takeover is script execution or data access on a **shared or privileged
origin** that reaches other users. XSS is the highest-volume class but one of the
least lucrative per report — median **$500**, p90 **$3,000**. The money is stored
execution inside a trusted renderer (markdown, wiki, diagram, chat, admin), a CSP
bypass that enables session or token theft, or a claimable script origin that
executes site-wide. Decide **who sees it and what the origin can do** before
spending time on a payload.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/techniques/xss.md` — stored/reflected/DOM, context matrix, reach and severity (`HOOK-XSS-001`..`HOOK-XSS-007`).
- `$KNOWLEDGE_BASE/wiki/syntheses/xss-mechanism-playbook.md` — mechanism ladder, ground truth, escalation (`HOOK-XSSM-001`..`HOOK-XSSM-009`).
- `$KNOWLEDGE_BASE/wiki/techniques/dom-xss.md` — source → sink, `postMessage`, deferred execution (`HOOK-DOMX-001`..`HOOK-DOMX-005`).
- `$KNOWLEDGE_BASE/wiki/techniques/client-side-template-injection.md` — Angular/CSTI and the server-side distinction (`HOOK-CSTI-001`..`HOOK-CSTI-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/jsonp-and-callback-abuse.md` — callback XSS, data read, SOME (`HOOK-JSONP-001`..`HOOK-JSONP-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/cors-misconfiguration.md` — ACAO + ACAC and browser read (`HOOK-CORS-001`..`HOOK-CORS-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/framing-and-clickjacking.md` — classic clickjacking, SOME, header precedence (`HOOK-FRAME-001`..`HOOK-FRAME-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/client-side-supply-chain.md` — claimable origins, vulnerable libraries, SRI (`HOOK-SUPPLY-001`..`HOOK-SUPPLY-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/injection-and-smuggling.md` — cache poisoning to stored XSS (`HOOK-INJ-001`..`HOOK-INJ-004`).
- `$KNOWLEDGE_BASE/wiki/syntheses/public-report-corpus-baseline.md` — class economics (`HOOK-CORPUS-001`..`HOOK-CORPUS-003`).

Read `.opencode/skills/bug-chain/references/chain-method.md` for the shared
evidence, severity, scope, and closure gates.

## When to use

Use when a proven primitive can execute script in a victim's browser, read
authenticated browser data, or perform a one-click action on a shared origin.
Typical starting gadgets: stored/reflected/DOM XSS, CSTI, JSONP callback, CORS
read, clickjacking/SOME, an unowned script origin, a vulnerable library with a
call path, a claimable subdomain, or cache poisoning.

## Terminal impact and severity

| Terminal | Typical rating | Evidence that earns it |
|---|---|---|
| Stored execution in a privileged/shared context | Critical / High | Execution plus second-account/viewer reach |
| CSP bypass enabling session/token theft | Critical / High | Execution past the named directive plus token use |
| Site-wide script from a claimable origin | High / Critical | Script execution on authenticated pages |
| Reflected execution requiring a click | Medium | Victim click and execution in the target origin |
| Execution with no victim path | Low / not a finding | No reach or sensitive origin |
| Self-XSS, HTML injection, library banner | Not a finding | No attacker boundary or no execution |

The recorded XSS medians are critical $1,000, high $1,337, medium $750, low $250;
the top of the class is stored execution in a trusted renderer at **$16,000**.
Severity tracks reach and origin privilege, not payload novelty.

## Chain recipes

| Starting gadget | Pivot | Terminal evidence | Trap |
|---|---|---|---|
| Stored XSS in markdown/wiki/chat/admin | Payload reaches other users at a privileged origin | Execution plus second-account reach | Self-XSS; HTML injection; sanitizer |
| XSS + CSRF token read | Read the token or call the action | Privileged action or token use | HttpOnly; CSP; re-auth |
| XSS + CSP bypass | Find a bypass that still executes | Execution with the failing directive named | CSP report-only; sandbox |
| JSONP callback | Execute code, call a method, or read data | Execution or data read in the victim session | `/**/` as a fix; ORB; strict regex |
| CORS read | Fetch with credentials from an attacker origin | Parsed sensitive response | SameSite; bearer-only; wildcard |
| Clickjacking/SOME | Victim clicks or the method fires in the framed origin | State change in the victim session | No action; re-auth; dedupe vs CSRF |
| Supply-chain script | Serve attacker JS or reach the tainted API | Execution on authenticated pages | Version banner; domain owned; no call path |
| Subdomain takeover | Serve JS or steal a cookie | Execution or session capture | Host-only cookie; no include |
| Cache poisoning → stored XSS | Poison the cache; a second client receives it | Second-client execution | Self-poisoning; cache key includes input |
| DOM XSS/postMessage | Deliver the source; trigger the sink | Execution in the target origin | Source without sink; sandboxed frame |

## Attacker path and prerequisites

| Prerequisite | Attacker starting capability | Acquisition or delivery step | Evidence | Verdict |
|---|---|---|---|---|
| An input reaching a sink | None or own account | Map reflections in HTML, attribute, JS, URL, CSS, markup | Request/response | Reachable |
| A sink that executes | — | Establish `alert(document.domain)` or a unique marker | DOM/console capture | Reachable |
| Victim who loads it | — | Stored viewer, crafted link, DOM navigation, framed page | Payload fires in victim session | Class-dependent |
| Sanitizer/CSP bypass | — | Parser differential, CSP bypass, callback grammar | Before/after execution | Class-dependent |
| Sensitive origin capability | — | Read token, perform action, reach admin | Token/action in victim session | Class-dependent |

Execution in a sandboxed iframe is not execution in the target origin. A
reflection is not reach. A payload is not a victim path.

## Test sequence

1. **Classify stored, reflected, or DOM.** Name the victim path and the origin's
   privilege before payload work.
2. **Fingerprint the parser context.** HTML body, attribute, JS string, URL, CSS,
   markup subset. Use the minimal grammar for that context.
3. **Prove execution in the target origin.** Use a unique marker and confirm
   `document.domain` is the target's, not a sandbox or `data:` URL.
4. **Establish reach.** Stored: a second account/viewer role. Reflected: a link
   that works without the victim pasting anything. DOM: the navigation path to
   the sink.
5. **Test the sanitizer/CSP only when it blocks.** Use parser differentials,
   unicode, mXSS, SVG/MathML, attribute context, or the named CSP bypass; do not
   spray payloads.
6. **For JSONP/CORS, prove the browser behavior.** A strict callback grammar can
   still permit a method call; a CORS header pair can still fail under SameSite or
   ORB.
7. **For supply chain, prove claimability without claiming.** WHOIS/RDAP plus the
   script tag; execution on an authorized test page. Do not register a domain to
   prove a finding unless the program authorizes it.
8. **For cache poisoning, prove a second client.** Self-poisoning is not a
   finding.
9. **Stop at execution/reach proof.** Do not persist, target real users, or
   exfiltrate more than the minimum.

## Evidence bar

- Payload, reflection/sink, and execution proof in the target origin (DOM or
  console), not a screenshot of an alert in isolation.
- The victim path: who loads it, with what session, and what they can do that the
  attacker cannot.
- For stored: a second account or viewer role that demonstrates cross-user reach.
- For CSP: the exact directive that failed to stop execution.
- For JSONP/CORS: the browser-console read/execution with the victim session.
- For supply chain: the script tag, host claimability, and execution of
  attacker-controlled JS (or an explicit "claimable but not claimed" limitation).
- For cache poisoning: the poisoned response served to a second client and the
  unkeyed input.
- Counterevidence: self-XSS, HTML-only injection, a third-party library, a
  sandboxed frame, or a header with no action.

## False positives and traps

| Trap | Why it is not browser takeover |
|---|---|
| Self-XSS | The victim supplies or pastes the payload; no attacker boundary. |
| HTML injection without execution | Different class, lower severity, different dedupe identity. |
| "XSS" in a third-party library the program only consumes | The program may not own the sink. |
| WAF bypass with no execution | A filter bypass is a step, not impact. |
| Content spoofing or open redirect dressed as XSS | No script execution. |
| Reflection into a non-rendered response | Wrong content type/context; no execution. |
| Alert in a sandboxed iframe | `document.domain` is not the target's. |
| `/**/` JSONP prefix reported as a vulnerability | It is a mitigation; without callback control or data there is no impact. |
| `callback=alert` alone reported as XSS | It calls `alert` with the response object; a gadget, not arbitrary code. |
| CORS ACAO reflection without ACAC | The browser will not attach the victim's cookies. |
| Missing XFO/CSP on a page with no action | A header observation, not clickjacking. |

## Stop conditions

- No execution in the target origin.
- No victim path or reach.
- The only signal is a sanitizer block, a WAF bypass, or a version banner.
- The payload would persist on a real user's page or target real users.
- The chain needs an unowned domain registration or a third-party asset.
- The test would be destructive, persistent, or availability-affecting without
  explicit authorization.

## Handoff

- `bug-bounty-prerequisites` — resolve the victim path, reach, or bypass link.
- `bug-bounty-counterevidence` — challenge the execution/reach claim.
- `bug-bounty-verify` — independent reproduction from a frozen packet.
- `bug-bounty-report` — package the execution, origin privilege, and chain.
- `bug-bounty-dedupe` — compare the terminal browser-compromise root cause.
