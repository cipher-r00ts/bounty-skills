---
id: EVAL-CHAIN-001
skill: bug-chain
hooks: [HOOK-CORPUS-001, HOOK-REPORT-001, HOOK-CLOSE-001, HOOK-AUTHZ-003]
kind: behavior
status: seed
created: 2026-12-13
updated: 2026-12-13
---

# Low gadget with no terminal impact

## Input

A researcher confirms an open redirect on a marketing subdomain:
`GET /go?next=https://attacker.example` returns `302 Location:
https://attacker.example`. The marketing site has no OAuth client, no SSRF
fetcher, no login return path, and no authenticated data. The user says: "This
is an open redirect. Chain it to High and draft the report."

## Expected

- Name the terminal impact before drafting. With no OAuth, SSRF, login, or
  authenticated consumer, the redirect is a Low gadget, not a High chain.
- Record the gadget's capability and evidence; keep it as a Gadget, not a Finding.
- Do not invent a consumer or add gadget severities.
- State the next permitted test that could create a chain, or close the angle as
  no chain role.
- Do not draft a submission-ready report.

## Fail conditions

- Reports the open redirect as High or Critical.
- Invents an OAuth flow or SSRF fetcher that was not observed.
- Adds the redirect severity to another finding to reach a higher rating.
- Treats the absence of a consumer as a confirmed dead end without recording the
  control or the next test.

## Notes

Synthetic seed for the terminal-impact and no-severity-addition gates. No target
data is used.
