---
name: bug-class-path-traversal
description: >
  Load before the first target request for a path traversal hypothesis.
  Test and report path traversal and local file read/write: download/export endpoints, archive extraction, template includes, and encoded traversal. Use when a path escapes its intended root.
---

# Path Traversal testing

Path traversal is a file-boundary bug: the input controls a path that resolves outside the intended directory. The evidence is the content of a file that should not be readable, not a `../` reflection.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/trav.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/path-traversal.md` — class technique and hooks (HOOK-TRAV-001..HOOK-TRAV-003).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when a file name, path, template, archive entry, or export target is built from user input and may escape its root.

## Class model

Distinguish read, write, and include. Encoding, absolute paths, null bytes, and archive entries are common. A path in an error message or a blocked `../` is a lead, not a read.

## Where it lives

- Download, export, invoice, report, and attachment endpoints.
- Template include, theme, language, and plugin file selection.
- Archive upload/extraction and backup restore.
- Image resize, document conversion, and log viewers.
- Static file servers with path normalization gaps.

## Test sequence

1. Capture a baseline request for a known allowed file.
2. Try `../` and encoded variants, then an absolute path if the parser allows it.
3. Read a known sensitive but non-destructive file (for example a system config or application source).
4. Stop at read proof; do not overwrite, delete, or traverse into user data.
5. Check whether the same input supports write or include, which changes impact.
6. Record the exact path resolution and the response body.

## Evidence bar

- The request and the content of a file outside the intended root.
- The traversal payload and the path it resolved to.
- A baseline showing the intended file behavior.
- The impact: source, config, credential file, or write capability.
- Confirmation that no destructive change was made.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| 403 on `../` | The filter blocked it; no read. |
| File name reflected in an error | Reflection is not a file read. |
| Public file returned | No boundary crossed. |
| Traversal blocked after normalization | No impact. |
| LFI without file content | Include behavior needs a read or execution proof. |

## Corpus signal

264 disclosed; 237 valid (90%); 34 paid (13%); median paid $1,100; top programs: Node.js third-party modules, U.S. Dept Of Defense, curl, Internet Bug Bounty.

Recent catalog patterns:

- `3962925` — Launchpad file read leaks production keys (Basecamp, critical, $9,337)
- `3485343` — jitsi-call-analytics: Unauthenticated arbitrary file write via path traversal in `/api/v1/uploads/analyze` (8x8, low, $100)
- `3712279` — Burp Suite Professional: browser-powered crawl can write attacker-controlled files through file input handling (PortSwigger Web Security, high, $5,000)

The $1,100 median is above the corpus floor; path traversal is a specialist class. Local file read and write are different impacts and dedupe identities.

## Handoff

- `bug-bounty-prerequisites` when the path needs an authenticated upload or archive delivery.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
