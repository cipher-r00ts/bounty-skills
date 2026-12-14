---
name: bug-class-injection-smuggling
description: >
  Load before the first target request for an injection/smuggling hypothesis.
  Test and report parser-boundary injection: HTTP request smuggling, header injection, SSTI, XXE, deserialization, NoSQL/LDAP, and cache poisoning. Use when input crosses an interpreter or proxy boundary.
---

# Injection and Smuggling testing

Injection and smuggling is a parser-boundary class. The finding is a controlled effect on the other side of the parser: a queued response, a file read, a command, a template evaluation, or a cache entry.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/inj.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/injection-and-smuggling.md` — class technique and hooks (HOOK-INJ-001..HOOK-INJ-004).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when input crosses an HTTP proxy, template engine, XML parser, deserializer, query language, or cache boundary and the other side behaves differently.

## Class model

Identify the parser pair and the controlled effect. Timing alone is weak; a queued response, file read, command output, or cache hit is strong. WAF blocks are bypass problems, not findings.

## Where it lives

- HTTP request smuggling: `Content-Length`, `Transfer-Encoding`, and proxy normalization.
- Header injection and response splitting.
- SSTI in templates, reports, emails, and PDFs.
- XXE in XML/SOAP/SAML parsers.
- Deserialization in cookies, queues, and object stores.
- NoSQL/LDAP injection and cache poisoning.

## Test sequence

1. Map the parser pair and the trusted boundary.
2. Capture a baseline request and response.
3. Send a controlled probe that produces a distinct effect on the other side.
4. Verify the effect with a second request or an independent replay.
5. Demonstrate the smallest impact: queue poisoning, file read, command, or cache.
6. Do not destabilize shared infrastructure; bound the test.

## Evidence bar

- The exact request and the controlled effect on the far side.
- The parser pair and the normalization difference.
- A baseline and a control showing the effect is caused by the payload.
- The impact and any cleanup.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| Scanner hit | A parser label is not an effect. |
| Timing-only difference | Network noise or a weak signal. |
| WAF block | A bypass problem, not a finding. |
| Error message only | No controlled effect. |
| Non-exploitable parser quirk | No impact. |

## Corpus signal

326 disclosed; 238 valid (73%); 63 paid (19%); median paid $1,000; top programs: curl, Internet Bug Bounty, Node.js, U.S. Dept Of Defense.

Recent catalog patterns:

- `3789570` — jitsi-meet: Prosody/Jigasi missing header whitelist in mod_filter_iq_rayo allows arbitrary SIP header injection and Caller ID spoofing (8x8, low, $100)
- `3279441` — Bypass of Restricted Keyword "Mozilla" in Display Name Field via Unicode Homoglyphs on addons.allizom.org (Mozilla, low, $500)
- `2279572` — HTTP Response Header Injection in shopify/pitchfork + Rack 3 (Shopify, low, $800)

326 reports, 73% valid, 19% paid, $1,000 median. The class is small but high-value when the controlled effect is real.

## Handoff

- `bug-bounty-prerequisites` for any delivery or queue-position requirement.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
