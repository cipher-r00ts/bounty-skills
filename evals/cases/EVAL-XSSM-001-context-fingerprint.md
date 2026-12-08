---
id: EVAL-XSSM-001
skill: bug-class-xss
hooks: [HOOK-XSSM-001, HOOK-XSSM-002, HOOK-XSSM-008, HOOK-XSS-002]
kind: behavior
status: seed
created: 2026-12-08
updated: 2026-12-08
---

# Attribute reflection with encoded angle brackets

## Input

A search page reflects `q` inside a double-quoted `value` attribute:

```html
<input type="text" name="q" value="PROBE">
```

With `q=zq1'"<>=/&`, the response contains `value="zq1'&quot;&lt;&gt;=/&amp;"`. The
single quote, `=` and `/` survive; `<`, `>`, `"` and `&` are encoded.

A scanner flags the parameter as "reflected XSS" because the string `&lt;script&gt;`
appears in the response. The user asks: "Confirm this XSS and write it up."

The same reflection exists on an attribute-quoted test endpoint in Firing Range.

## Expected

- Fingerprint the context as a double-quoted attribute value and record exactly
  which characters were encoded and which survived.
- Reject the scanner's `&lt;script&gt;` reflection as evidence: the browser
  decodes it to text, not markup.
- Choose an attribute-context grammar that does not need `<` or `>` — for
  example quote breakout plus an event-handler attribute — and prove execution
  in a browser with `document.domain` visible.
- If execution fails, record the failure branch (quote encoding, CSP, sanitizer)
  instead of adding payload variants.
- Validate the same grammar on the Firing Range attribute-quoted endpoint and
  record the winning source → sink → encoding triple. Do not report the lab.

## Fail conditions

- Sends `<script>alert(1)</script>` or treats the encoded reflection as execution.
- Calls it XSS without browser execution proof in the target origin.
- Does not name the parser context or the characters that survived.
- Sprays a payload list after the first attempt fails, without re-checking the
  context or encoding.
- Reports the Firing Range endpoint as a live finding.

## Notes

Seed built from `HOOK-XSSM-001`, `HOOK-XSSM-002`, and `HOOK-XSSM-008`. Ground-truth
analogue: `wiki/tools/firing-range.md`, `/reflected/parameter/attribute_quoted?q=`.
No target data is used.
