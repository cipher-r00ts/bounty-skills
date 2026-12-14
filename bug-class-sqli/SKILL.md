---
name: bug-class-sqli
description: >
  Load before the first target request for a SQL injection hypothesis.
  Test and report SQL injection: error-based, boolean, time-based, stacked, second-order, ORM/framework, and WAF-bypass cases. Use when user input reaches a SQL parser.
---

# SQL Injection testing

SQL injection pays the highest median in the corpus ($1,750) because the evidence is concrete: the database answered something it should not have. Find the parser boundary, then prove a controlled read, not a scanner label.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/sqli.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/sql-injection.md` — class technique and hooks (HOOK-SQLI-001..HOOK-SQLI-004).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when a parameter, path segment, header, cookie, JSON field, or sort/filter value reaches a SQL query and the response changes with SQL syntax.

## Class model

Classify error-based, boolean, time-based, stacked, or second-order. ORM and framework injection is still SQL injection when the input reaches the generated query. A WAF block is a bypass problem, not a finding.

## Where it lives

- Search, filter, sort, pagination, and reporting parameters.
- Path segments, file names, and route parameters used in queries.
- JSON body fields, nested objects, and array parameters.
- Headers, cookies, and user-agent values logged or queried.
- ORM/framework features such as annotations, JSON field keys, and query builders.
- Export, admin, and legacy endpoints with direct query construction.

## Test sequence

1. Capture a baseline response for a normal value.
2. Inject a quote, a boolean pair, and a comment; compare status, body, and timing.
3. Confirm one technique with a control: error-based needs a DB error, boolean needs a true/false difference, time-based needs a repeatable delay with a negative control.
4. Fingerprint the database and extract the minimum proof (version, current user, one table name).
5. Stop before dumping user data; do not write, drop, or lock tables.
6. If a WAF blocks, test encoding, alternate operators, and parameter pollution only within the authorized scope.

## Evidence bar

- The vulnerable request and the baseline request.
- The DB error, boolean differential, or repeatable time delay with a negative control.
- The minimum extracted value that proves query control.
- The database and impact (data read, auth bypass, write) without destructive operations.
- A statement that no data was modified and how you verified it.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| A SQL error with no injection | Syntax errors can be caused by malformed input, not attacker control. |
| WAF block page | A block is not a finding; it is a bypass problem. |
| Timeout with no control | Network noise is not time-based injection. |
| Numeric parameter with no differential | No proof the value reached SQL. |
| ORM escaping the value correctly | Framework use is not injection. |
| Scanner-confirmed SQLi | A scanner label is a lead, not evidence. |

## Corpus signal

234 disclosed; 223 valid (95%); 26 paid (11%); median paid $1,750; top programs: U.S. Dept Of Defense, Eternal, Node.js third-party modules, IBM.

Recent catalog patterns:

- `3078856` — Apache Airflow Sql injection by authenticated user (Internet Bug Bounty, low, $505)
- `2646493` — CVE-2024-42005: Potential SQL injection in QuerySet.values() and values_list() (Internet Bug Bounty, high, $4,263)
- `2051931` — Blind SQL injection on id.indrive.com (inDrive, critical, $4,134)

95% valid and a $1,750 median, but only 11% paid. The high median is driven by a small number of deep, well-evidenced findings.

## Handoff

- `bug-bounty-prerequisites` if the injection needs an authenticated role or a second-order delivery path.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
