---
name: bug-class-rce
description: >
  Load before the first target request for a code execution hypothesis.
  Test and report code execution: command injection, template/deserialization RCE, unsafe file writes, CI/CD execution, and dependency chains. Use when a controlled input reaches an interpreter or shell.
---

# Code Execution testing

Code execution is the highest-total-payout class in the corpus ($457k). The evidence bar is execution, not a scary error: a controlled callback, command output, or a file written by the target process.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/rce.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/code-execution.md` — class technique and hooks (HOOK-RCE-001..HOOK-RCE-004).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when input reaches a shell, template engine, deserializer, plugin loader, CI runner, or file write that becomes executable.

## Class model

Identify the execution primitive, then prove the smallest controlled effect: a callback, `id`, a unique file, or a template evaluation. Do not persist, pivot, or establish a foothold.

## Where it lives

- OS command wrappers, image/PDF converters, and media tools.
- Template engines, expression languages, and report generators.
- Deserialization, pickle, YAML, and object-mapping sinks.
- CI/CD jobs, webhooks, and build hooks.
- Plugin/theme upload and file-write paths.
- Dependency and library CVE chains.

## Test sequence

1. Capture a baseline and identify the interpreter or shell boundary.
2. Send a benign, unique callback or output marker; avoid a destructive command.
3. Confirm execution from the target's egress or the response.
4. Demonstrate the minimal impact (command output, file write, code eval).
5. Stop; do not persist, escalate, or access unrelated data.
6. Document cleanup and confirm the target returned to baseline.

## Evidence bar

- The exact request and the execution proof (callback, output, file).
- The interpreter or shell context and the identity it runs as.
- A control showing the same input without the payload does not execute.
- The impact and a statement of what was not done (no persistence, no pivot).
- Cleanup and restoration steps.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| Scanner hit | A template or version match is not execution. |
| Error message only | No command or code ran. |
| Admin-only feature | Not an attacker-controlled boundary unless privilege is crossed. |
| DoS-only outcome | Different class and policy. |
| Library behavior | The program may not own the sink. |

## Corpus signal

697 disclosed; 621 valid (89%); 125 paid (18%); median paid $1,000; top programs: Node.js third-party modules, U.S. Dept Of Defense, Internet Bug Bounty, Nextcloud.

Recent catalog patterns:

- `3861550` — connect.8x8.com: Deserialization Vulnerability  in Automation Builder via Jint→Newtonsoft serializer coercion (TypeNameHandling) (8x8, critical, $3,000)
- `3782701` — Unauthenticated RCE in Taskcluster web-server via GraphQL filter argument (sift $where) (Mozilla, critical, $12,000)
- `3694007` — Authenticated Elasticsearch Painless script execution via Query.search.sort_query on hackerone.com/graphql (HackerOne, high, $7,000)

The class pays a $1,000 median and the highest total in the corpus. Controlled execution plus a sensitive context is what separates it from a scanner hit.

## Handoff

- `bug-bounty-prerequisites` to show how the attacker reaches the execution primitive.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
