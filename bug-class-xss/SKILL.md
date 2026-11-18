---
name: bug-class-xss
description: >
  Test and report cross-site scripting: stored, reflected, and DOM execution in a trusted rendering context. Use for markdown, wiki, chat, diagram, profile, admin, and SVG/HTML surfaces.
---

# Cross-site Scripting testing

XSS is a reach-and-origin problem, not a payload problem. The money is stored execution inside a trusted renderer where the payload reaches other users at a privileged origin; a reflection you can only fire at yourself is not a finding.

## Knowledge base

Read these before acting; apply the cited hook IDs, not just the prose:

- `$KNOWLEDGE_BASE/wiki/reports/by-class/xss.md` — class catalog, measured stats, and report ids.
- `$KNOWLEDGE_BASE/wiki/techniques/xss.md` — class technique and hooks (HOOK-XSS-001..HOOK-XSS-005).
- `.opencode/skills/bug-class/references/class-method.md` — shared evidence, closure, and corpus gates.

The vault is mounted at `$KNOWLEDGE_BASE`; if that variable is unset, use
`~/knowledge-base`.

KB status: Technique page and measured catalog.

## When to use

Use when user-controlled content is rendered as HTML, an attribute, JavaScript, a URL, or a markup subset, and execution may reach another user or a privileged origin.

## Class model

Classify stored, reflected, or DOM before payload work. The class fixes the victim path, the severity ceiling, and the evidence: stored needs a second viewer, reflected needs a crafted link, DOM needs a navigation path to the sink. Prove execution in the target origin, not in a sandbox or `data:` URL.

## Where it lives

- Markdown, wiki, chat, and comment renderers that allow a trusted subset of HTML.
- Diagram, document, PDF, and image renderers that process attacker content server-side.
- Profile, display-name, bio, and support-ticket fields reflected into other users' pages.
- Admin panels and staff-facing queues where execution reaches a higher privilege.
- OAuth, SSO, login, and error pages that reflect state into a login origin.
- Uploaded SVG, HTML, and office documents served from the target origin.

## Test sequence

1. Classify stored, reflected, or DOM and write the victim path in the angle file.
2. Map the exact context: HTML body, attribute, JS string, URL, CSS, or markup subset.
3. Establish a baseline request and a unique marker; prove execution with a captured DOM or console showing the target's `document.domain`.
4. Establish reach: a second account for stored, a clean session for reflected, a navigation path for DOM.
5. Escalate only with evidence: session theft, admin action, or a CSP bypass. Price the finding on reach and origin privilege.
6. When a sanitizer blocks the obvious payload, switch to parser differentials (unicode, mXSS, SVG/MathML, attribute context) rather than adding payloads to a blocklist.

## Evidence bar

- Payload, reflection point, and execution proof in the target origin (rendered DOM or console).
- The victim path: who loads it, with what session, and what they can do that the attacker cannot.
- For stored: a second account or viewer role that demonstrates cross-user reach.
- For CSP-relevant findings: the exact directive that failed to stop execution.
- Baseline request/response plus the attack request; without both the report is not replayable.

## False positives and traps

| Trap | Why it is not a finding |
|---|---|
| Self-XSS | The victim must paste or execute the payload themselves; no boundary is crossed. |
| HTML injection with no execution | Different class, lower severity, different dedupe identity. |
| XSS in a third-party library the program only consumes | Unless the program owns the sink, it is the dependency's bug. |
| WAF bypass with no execution | A filter bypass is a step, not an impact. |
| Content spoofing or open redirect dressed as XSS | No script execution, no XSS. |
| Alert in a sandboxed iframe | `document.domain` is not the target's; no cookie or origin access. |

## Corpus signal

1,896 disclosed; 1,794 valid (95%); 329 paid (17%); median paid $500; top programs: U.S. Dept Of Defense, Shopify, Automattic, GitLab.

Recent catalog patterns:

- `3972558` — Burp Suite OpenAPI Event Log HTML injection triggers Windows SMB authentication (PortSwigger Web Security, medium, $1,000)
- `3988961` — Stored XSS on the public Pontoon dashboards: the latest-activity tooltip re-parses a contributor's account address as HTML (Mozilla, high, $3,000)
- `3581911` — Stored XSS on Trix Editor version latest (2.1.16) - Sanitizer Bypass (Basecamp, low, $337)

Stored execution in a trusted renderer is the class's short head. Do not generalize the $500 median to a privileged-origin stored bug.

## Handoff

- `bug-bounty-walk` for browser-led discovery and session-owned flows.
- `bug-bounty-counterevidence`, `bug-bounty-prerequisites`, `bug-bounty-verify`, `bug-bounty-report`, and `bug-bounty-dedupe` as needed.

## Stop conditions

- No baseline, no independent verification, or no named impact.
- The only signal is a scanner label, a version banner, or an error message.
- The test would be destructive, persistent, or availability-affecting without explicit authorization.
- A third-party or out-of-scope asset would receive traffic.
- Target-private material, secrets, or unredacted PII would enter the artifact.
