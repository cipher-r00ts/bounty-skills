---
name: bug-class
description: >
  Route a bug bounty hypothesis to the matching vulnerability-class skill. Load this before any target request
  when the bug class is unclear, then load the `bug-class-*` skill it names. Covers XSS, SSRF, CSRF, SQLi,
  IDOR, access control, authentication, business logic, injection, path traversal, open redirect, RCE,
  information disclosure, misconfiguration, cryptography, DoS, and memory corruption.
---

# Bug class router

## Load one now

This skill is a router, not a substitute for the class skill. Once you have
picked the class from the table below, immediately call:

`skill({ id: "bug-class-<class>" })`

Do not send a target request, write a payload, or claim a hypothesis until that
call returns. If the behavior is still ambiguous, load the two closest class
skills and state the test that discriminates them.

One class skill per corpus class. The class skill supplies the surfaces and test
sequence; `references/class-method.md` supplies the shared evidence, closure, and
corpus discipline.

## Choose by behavior, not by class list

Start from what the target does. Pick the class only after the behavior is
observed:

- Input reflected or stored in a rendered page and executed in the target origin → `bug-class-xss`.
- A server-side component fetches a URL → `bug-class-ssrf`.
- A cross-site request changes the victim's state → `bug-class-csrf`.
- User input reaches a SQL parser → `bug-class-sqli`.
- One principal reads or changes another's object → `bug-class-idor`.
- A role or function boundary fails → `bug-class-access-control`.
- A login, reset, MFA, session, OAuth, or token flow is bypassed → `bug-class-authentication`.
- The workflow can be abused without breaking a parser or boundary → `bug-class-business-logic`.
- A parser boundary is crossed (desync, SSTI, XXE, deserialization, header injection) → `bug-class-injection-smuggling`.
- A path escapes its intended root → `bug-class-path-traversal`.
- A redirect leaves the target origin → `bug-class-open-redirect`.
- Command or code execution is demonstrated → `bug-class-rce`.
- Sensitive data is exposed without an authorization break → `bug-class-information-disclosure`.
- A default or insecure configuration is exploitable → `bug-class-misconfiguration`.
- A cryptographic primitive or token is broken → `bug-class-cryptography`.
- Availability is measurably degraded → `bug-class-dos`.
- A memory-safety primitive is demonstrated → `bug-class-memory-corruption`.

## Class economics

From `$KNOWLEDGE_BASE/wiki/syntheses/public-report-corpus-baseline.md`:

| Class | Skill | Disclosed | Valid | Paid | Median paid |
|---|---|---:|---:|---:|---:|
| XSS | `bug-class-xss` | 1,896 | 95% | 17% | $500 |
| Information disclosure | `bug-class-information-disclosure` | 1,639 | 79% | 16% | $500 |
| Access control | `bug-class-access-control` | 1,266 | 91% | 21% | $500 |
| Authentication | `bug-class-authentication` | 1,142 | 76% | 17% | $500 |
| Misconfiguration | `bug-class-misconfiguration` | 1,095 | 70% | 10% | $500 |
| Memory corruption | `bug-class-memory-corruption` | 867 | 80% | 29% | $800 |
| Code execution | `bug-class-rce` | 697 | 89% | 18% | $1,000 |
| DoS | `bug-class-dos` | 583 | 85% | 24% | $800 |
| Business logic | `bug-class-business-logic` | 433 | 80% | 17% | $500 |
| CSRF | `bug-class-csrf` | 432 | 83% | 17% | $300 |
| Cryptography | `bug-class-cryptography` | 348 | 68% | 13% | $655 |
| Injection / smuggling | `bug-class-injection-smuggling` | 326 | 73% | 19% | $1,000 |
| IDOR | `bug-class-idor` | 293 | 95% | 16% | $500 |
| Open redirect | `bug-class-open-redirect` | 280 | 85% | 21% | $300 |
| Path traversal | `bug-class-path-traversal` | 264 | 90% | 13% | $1,100 |
| SSRF | `bug-class-ssrf` | 239 | 90% | 23% | $1,000 |
| SQL injection | `bug-class-sqli` | 234 | 95% | 11% | $1,750 |

Use this table to prioritise a class, not to pick a target. A high median does
not make a class present; an observed behavior does.

## Shared gates

Read `references/class-method.md` before the class skill. It carries the
evidence, closure, corpus-citation, and handoff rules that every class shares.

## Chaining

A class skill proves one primitive. When the standalone impact is below Medium,
do not inflate it. Load `bug-chain` to decide whether the primitive supplies a
required capability for a higher-severity terminal outcome. The chain family
skill then governs the composition and still requires this class skill before
each new primitive is tested. The chain layer is not a substitute for the class
gate, and a gadget with no credible chain role is not an active work item.

## Knowledge base

- `$KNOWLEDGE_BASE/wiki/syntheses/public-report-corpus-baseline.md` — class economics (`HOOK-CORPUS-001`..`003`).
- `$KNOWLEDGE_BASE/wiki/reports/_index.md` — report catalog and citation rule (`HOOK-CORPUS-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/reporting-and-evidence.md` — evidence roles (`HOOK-REPORT-*`).
- `$KNOWLEDGE_BASE/wiki/techniques/closure-and-verification.md` — closure states (`HOOK-CLOSE-*`).

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

## Stop conditions

- The class is not supported by an observed behavior or a reachable surface.
- The only evidence is a scanner label.
- The finding would test a third-party or out-of-scope asset.
- The change is destructive, persistent, or availability-affecting without
  explicit authorization.
- The report would contain target-private material, secrets, or unredacted PII.
