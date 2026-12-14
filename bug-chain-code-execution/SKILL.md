---
name: bug-chain-code-execution
description: >
  Chain SSRF, SQLi, path-traversal, import/upload, deserialization, SSTI,
  dependency, or exposed-service primitives into remote code execution. Load
  after bug-chain and before testing the next link; load the matching
  bug-class-* skill for each primitive.
---

# Code execution chains

Code execution has the **highest declared value per tracked report** in the
corpus, but it is also full of category errors. The evidence bar is simple and
non-negotiable: show the command's output or a controlled callback, name the
component that executed it, and state the execution identity. Import features,
deserialization, and dependency misconfiguration are where the paid reports are.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/techniques/code-execution.md` — interpreter, execution proof, severity (`HOOK-RCE-001`..`HOOK-RCE-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/ssrf.md` — internal reach and the metadata stop (`HOOK-SSRF-001`..`HOOK-SSRF-006`).
- `$KNOWLEDGE_BASE/wiki/techniques/sql-injection.md` — file write, stacked queries, extraction (`HOOK-SQLI-001`..`HOOK-SQLI-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/path-traversal.md` — read/write outside the root, archive import (`HOOK-TRAV-001`..`HOOK-TRAV-003`).
- `$KNOWLEDGE_BASE/wiki/techniques/injection-and-smuggling.md` — parser ownership, SSTI/deserialization/XXE (`HOOK-INJ-001`..`HOOK-INJ-004`).
- `$KNOWLEDGE_BASE/wiki/techniques/misconfiguration.md` — exposed orchestration/admin services (`HOOK-CONF-001`..`HOOK-CONF-004`).
- `$KNOWLEDGE_BASE/wiki/syntheses/public-report-corpus-baseline.md` — class economics (`HOOK-CORPUS-001`..`HOOK-CORPUS-003`).

Read `.opencode/skills/bug-chain/references/chain-method.md` for the shared
evidence, severity, scope, and closure gates.

## When to use

Use when a proven primitive can reach an interpreter: an internal service with
command injection or upload, SQL file write, a traversal write, an import/archive
handler, an upload parser, a deserialization sink, a template engine, a package
resolver, or an orchestration API.

## Terminal impact and severity

| Terminal | Typical rating | Evidence that earns it |
|---|---|---|
| Unauthenticated or low-priv RCE on production | Critical | Command output or callback with execution identity |
| Import chain reaching a worker filesystem | Critical | Worker execution and the extracted/written path |
| Authenticated RCE, or sandbox with a credible escape | High | Execution plus the sandbox boundary |
| Execution requiring admin or a strong precondition | Medium | Execution with the privileged precondition named |
| Primitive needing an unproven second step | Low | Not a standalone finding; keep as a gadget |

The corpus p90 is **$12,000** against a **$1,000** median: the gap is what you
can show. A shell as `www-data` in a container is a different finding from root
on a shared host.

## Chain recipes

| Starting gadget | Pivot | Terminal evidence | Trap |
|---|---|---|---|
| SSRF to an internal service | Reach a command-injection or upload endpoint | Command output or callback | Blind SSRF; read-only internal service |
| SQLi file write/UDF | Write a file or execute a database command | File written or command output | Read-only DB user; WAF |
| SQLi credentials → admin | Log in to an admin/control plane with an execution feature | Admin session plus execution | Credential not live; no execution feature |
| Traversal read → secrets | Use a config/key against an admin or CI/CD service | Authenticated admin action or execution | Secret expired; out-of-scope service |
| Traversal write/archive import | Write a webshell, cron, template, or config | Execution of the written artifact | Write primitive only; no execution |
| Upload → execution | Reach the uploaded file through an interpreter | Command output or callback | Stored but never executed |
| Deserialization | Use a gadget chain to a command sink | Command output or callback | "Possible" without a gadget |
| SSTI | Reach an engine primitive that executes | Command output or callback | Client-side template injection |
| Dependency/registry | Publish/resolve the package; trigger install | Resolver request plus execution | Name unclaimed only; no call path |
| Exposed orchestration | Submit a job or exec into a workload | Command output or callback | Read-only API; admin-only by design |

## Attacker path and prerequisites

| Prerequisite | Attacker starting capability | Acquisition or delivery step | Evidence | Verdict |
|---|---|---|---|---|
| Input reaching an interpreter | None or low-priv account | Upload, import, parameter, serialized object, package | Trigger request | Reachable |
| Execution context | — | Command, template, deserializer, archive handler | Command output/callback | Reachable |
| Execution identity | — | `id`, `whoami`, `hostname`, container/host marker | Output | Reachable |
| Persistence/pivot | — | Only if needed to prove impact | Second command | Optional |
| Victim action | — | Client-side chains (CSV, RFD) | Victim opens the file | Class-dependent |

Test the import and extraction path, not only the upload form. Workers usually
run with more access than the web tier. A file that is accepted but never parsed
is storage, not execution.

## Test sequence

1. **Identify the interpreter.** Shell, template engine, deserializer, archive
   handler, package resolver, or orchestration API. The payload grammar follows.
2. **Prove execution.** `id` plus `hostname`, a unique file, or a DNS/HTTP
   callback with a unique token. One proof is enough.
3. **Establish the identity and boundary.** User, container, host, and whether the
   execution is sandboxed. This sets severity.
4. **For import/upload, follow the data.** Test the extraction path; check the
   worker's filesystem and parser, not just the upload response.
5. **For dependencies, prove resolution and installation.** Show the resolver
   request and the installed package, not just an unclaimed name.
6. **For SQLi/traversal, prove the write or read reached the interpreter.** A file
   write with no execution path is a lower class.
7. **Stop at proof.** Do not persist, escalate privileges, or move laterally
   unless the program explicitly authorizes it.

## Evidence bar

- Command output (`id`, `hostname`, a unique file) or a controlled callback with a
  unique token.
- The exact request that triggered execution and the component that executed it.
- Execution identity and sandbox/host boundary.
- For deserialization: the gadget chain and the resulting command, not a stack
  trace.
- For dependencies: the resolver request, the installed package, and execution.
- For import chains: the crafted archive/URL, the extraction location, and the
  worker execution.
- Counterevidence: the input was only stored, the parser sanitised it, or the
  execution was a client-side spreadsheet action.

A payload that "should" execute is not evidence. A 500 error is not execution.

## False positives and traps

| Trap | Why it is not server RCE |
|---|---|
| CSV/formula injection | Executes in the victim's spreadsheet, not the server. |
| Reflected file download | A download, not execution. |
| Upload accepted but never executed | Storage is not execution. |
| Deserialization "possible" without a gadget | Unproven primitive. |
| Admin-only command feature | The role already has execution authority. |
| Third-party module bug | Scope question first. |
| SSTI in a client-side template | Browser evaluation, not server execution. |
| SQLi read-only | No file write or command capability. |
| Command injection in a webhook name | Reclassify to RCE only after proving the command ran. |

## Stop conditions

- No command output or callback.
- The primitive only stores the file or returns an error.
- Execution is client-side (CSV, RFD, document macros).
- The component is a third-party library the program does not own.
- The next step would persist, escalate, or move laterally without authorization.
- The evidence would contain live credentials or target-private data.

## Handoff

- `bug-bounty-prerequisites` — resolve the internal reach or write-path link.
- `bug-bounty-counterevidence` — challenge the execution claim.
- `bug-bounty-verify` — independent reproduction from a frozen packet.
- `bug-bounty-report` — package the execution proof, identity, and chain.
- `bug-bounty-dedupe` — compare the terminal RCE root cause.
