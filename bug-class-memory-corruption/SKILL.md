---
name: bug-class-memory-corruption
description: >
  Load before the first target request for a memory corruption hypothesis.
  Test and report memory corruption: out-of-bounds, use-after-free, integer bugs, and info leaks in native or mobile parsers. Use when a crafted input causes a controlled memory-safety effect.
---

# Memory Corruption testing

Memory corruption is a native/mobile class. The finding is a controlled memory-safety effect or a reliable crash with a security consequence, not a generic crash.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/mem.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/memory-corruption.md` — class technique and hooks (HOOK-MEM-001..HOOK-MEM-002).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when a crafted file, packet, or input causes a memory-safety bug in a native parser, codec, browser, or mobile app.

## Class model

Distinguish a crash from a primitive. ASAN, a controlled read/write, or a reliable info leak is evidence; a single crash may be DoS or a non-security bug.

## Where it lives

- Media codecs, image parsers, and document converters.
- Browser engines and JavaScript runtimes.
- Mobile apps and native libraries.
- Network protocol parsers and IPC.
- File format and archive parsers.

## Test sequence

1. Establish a baseline with a valid input.
2. Craft the smallest input that reaches the parser.
3. Run under ASAN or a debugger where possible.
4. Confirm the crash location and whether it is controllable.
5. Demonstrate the security effect: read, write, leak, or code execution.
6. Keep the PoC minimal and document the build.

## Evidence bar

- The input and the crash/ASAN trace.
- The affected component and version.
- The controlled effect and why it is security-relevant.
- A baseline and a minimized PoC.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| Crash without control | DoS or robustness, not necessarily memory corruption. |
| DoS-only outcome | Different class and policy. |
| Non-security bug | No attacker consequence. |
| Third-party component | The program may not own the sink. |

## Corpus signal

867 disclosed; 695 valid (80%); 251 paid (29%); median paid $800; top programs: Internet Bug Bounty, curl, shopify-scripts, Valve.

Recent catalog patterns:

- `3320669` — Double fdrop on a socket through sys_netcontrol (PlayStation, high, $10,000)
- `2900606` — sys_fsc2h_ctrl kernel stack free (PlayStation, high, $10,000)
- `1707287` — CVE-2022-40604: Apache Airflow: Format String Vulnerability (Internet Bug Bounty, critical, $8,000)

867 reports, 80% valid, 29% paid, $800 median. The high paid share is concentrated in a few programs; do not read it as a general web class.

## Handoff

- `bug-bounty-prerequisites` for the delivery file or user interaction.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
