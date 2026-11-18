# Bug bounty skills for OpenCode

A set of OpenCode skills for web application and bug bounty recon: subdomain
enumeration, HTTP triage, host and domain recon, portal testing, JavaScript
acquisition and analysis, historical JS diffing, account registration, Caido
workflows, hypothesis-driven hunting with evidence and verification, and
completion discipline.

Extracted from a private hunting setup so other hunters can use the same
pipeline. Each skill is a directory with a `SKILL.md` frontmatter file plus its
`scripts/`, `references/`, or `templates/` folders.

## Install

OpenCode loads skills from `.opencode/skills/` in a project and from
`~/.config/opencode/skills/` globally.

Clone the repo once, then symlink it into projects instead of copying it, so
there is only one working copy to maintain:

```bash
git clone <this-repo> ~/skills
mkdir -p your-project/.opencode/skills
cd your-project/.opencode/skills
for src in "$HOME"/skills/*/; do
  [ -f "$src/SKILL.md" ] || continue
  ln -sfn "$src" "$(basename "$src")"
done
```

On this machine `~/BugBounty/.opencode/skills` already contains those symlinks.

Global install (symlink as well):

```bash
mkdir -p ~/.config/opencode/skills
cd ~/.config/opencode/skills
for src in "$HOME"/skills/*/; do
  [ -f "$src/SKILL.md" ] || continue
  ln -sfn "$src" "$(basename "$src")"
done
```

When installed globally, the `.opencode/skills/<name>/...` paths in the skill
docs do not exist in the current project. Substitute
`~/.config/opencode/skills/<name>/...` for them.

Restart OpenCode after installing so it rescans skill directories.

## Skills

| Skill | Purpose |
|---|---|
| `bug-bounty` | Coordinator: hypothesis memory, evidence, resume packets, independent reproduction |
| `bug-class` | Router from an observed behavior to the matching class skill |
| `bug-bounty-map` | Map actors, workflows, trust boundaries, and observed behavior into hypotheses |
| `bug-bounty-walk` | Discover hypotheses through real browser workflows and captured traffic |
| `bug-bounty-investigate` | Controlled tests for one concrete hypothesis; Medium+ focus |
| `bug-bounty-access` | Establish researcher-owned accounts, roles, sessions, and objects |
| `bug-bounty-prerequisites` | Resolve the attacker prerequisites separating a mechanism from a usable chain |
| `bug-bounty-counterevidence` | Challenge a candidate and justify technical closure or preserve the gap |
| `bug-bounty-triage` | Assess demonstrated Medium+ impact, prerequisites, and report readiness |
| `bug-bounty-dedupe` | Compare with same-target reports for shared root cause and new evidence |
| `bug-bounty-report` | Package demonstrated findings with reproducible evidence and limitations |
| `bug-bounty-verify` | Independently reproduce a frozen packet with fresh evidence and controls |
| `recon` | Dispatcher: runs recon for a hackbot target from recorded scope, writes reports |
| `recon-wildcard` | Subdomain enumeration for wildcard/apex scope, per-source diffs, CSP expansion, httpx |
| `recon-single-host` | Host-level recon for one exact host: DNS, TLS, headers, CSP/JS asset discovery, well-known |
| `recon-single-domain` | Full post-triage workflow for one domain, composes the other skills |
| `httpx-triage` | Prioritize httpx output, registration-open and portal queues |
| `recon-portal` | Bounded, non-destructive testing of admin/portal panels |
| `registration` | Register and verify multiple test accounts, roles, and peers via Gmail alias and OTP |
| `js-acquire` | Collect JS: browser, inline, lazy bundles, sourcemaps, Wayback URLs |
| `js-security-analysis` | Analyze a JS corpus: gadgets, routes, APIs, secrets, hosts, CSP/JS-derived assets |
| `js-wayback-diff` | Historical JS timeline and diffs against current bundles |
| `caido-mode` | Caido SDK CLI: HTTPQL history search, proxied curl, replay, collections |
| `unlazy` | Completion discipline: acceptance gates, Depth Tree, evidence checks |

### Bug class skills

One skill per corpus class, each wired to its KB technique page, class catalog,
and the shared class method:

| Skill | Class |
|---|---|
| `bug-class-xss` | Cross-site scripting |
| `bug-class-ssrf` | Server-side request forgery |
| `bug-class-idor` | IDOR / object-level authorization |
| `bug-class-csrf` | Cross-site request forgery |
| `bug-class-sqli` | SQL injection |
| `bug-class-open-redirect` | Open redirect |
| `bug-class-path-traversal` | Path traversal / local file read |
| `bug-class-rce` | Code execution |
| `bug-class-information-disclosure` | Information disclosure |
| `bug-class-access-control` | Access control / BAC |
| `bug-class-authentication` | Authentication |
| `bug-class-business-logic` | Business logic |
| `bug-class-misconfiguration` | Misconfiguration |
| `bug-class-cryptography` | Cryptography |
| `bug-class-injection-smuggling` | Injection and smuggling |
| `bug-class-dos` | Denial of service |
| `bug-class-memory-corruption` | Memory corruption |

`bug-class` chooses between them from observed behavior. The class method lives
at `bug-class/references/class-method.md`; it carries the shared evidence,
closure, and corpus gates.

## Using the bug-bounty group

The `bug-bounty*` skills are a coordinated set, not independent prompts.
`bug-bounty` is the entry point and routes work to the focused skills, which in
turn call the recon, JavaScript, Caido, and registration skills for execution.
The `bug-class*` skills are the class layer used by `bug-bounty-investigate`;
keep them installed with the group. Install the whole repo rather than a single
`bug-bounty` folder, and keep the group together when copying it into another
project.

`bug-bounty/scripts/install.py` can symlink the group into OpenCode, Codex, and
`~/.local/bin`:

```bash
python3 bug-bounty/scripts/install.py
```

`registration` deliberately creates multiple accounts, roles, and same-type
peers per target. Cross-user and role-based authorization tests need distinct
identities, so this is expected behavior rather than account farming. The
prohibition on creating accounts to evade rate limits still applies, and any
program-specific signup restrictions still take precedence.

## Knowledge base integration

The three core hunting skills (`bug-bounty`, `bug-bounty-investigate`,
`bug-bounty-report`) read a private knowledge base at `$KNOWLEDGE_BASE`
(fallback: `~/knowledge-base`). The integration is deliberately thin:

- The vault owns knowledge and evidence. Skills cite pages and stable
  `HOOK-<OWNER>-<NNN>` IDs; they do not copy page content.
- `skills.map.yaml` is the lockfile: skill -> pages -> hook IDs -> reviewed KB
  revision -> eval cases.
- Each wired skill has a short `## Knowledge base` section.
- `evals/cases/` holds frozen seed scenarios, not a runner.
- `scripts/kb_check.py` validates the mapping and reports pages that changed
  after the last review.

```bash
python3 scripts/kb_check.py
python3 scripts/kb_check.py --json
```

See [docs/knowledge-base.md](docs/knowledge-base.md) for the operating rhythm
and the rule for creating a new skill. The scheduled Hermes jobs are documented
in [docs/hermes-cron.md](docs/hermes-cron.md). The vault must not name or store
skills; the manifest lives here.

## Notes on this copy

This repo is the canonical working copy. The private hunting project keeps its
`.opencode/skills/` entries as symlinks into this directory, so there is only
one set of skill files to maintain. A few files intentionally differ from older
copies of the skills:

- The `registration` skill supports multiple accounts and roles per target for
  authorization testing; older copies limited this to one account per domain.
- `caido-mode` is written for a generic install. Point `CAIDO_URL` at your
  instance and run `bin/caido setup` with your own PAT; the documented
  `127.0.0.1:8081` default is just the author's local setup.
- `unlazy`'s upstream CI workflow is omitted so this repo's Actions stay quiet.
- `bug-bounty*` adapt mdpsec's Bug Bounty Hunting Prompts (MIT); provenance and
  license text are in `bug-bounty/references/upstream.md`.
- Examples and script headers use hosts from past engagements (see
  [Target-specific examples](#target-specific-examples) below); replace them
  with your own in-scope targets.

## Requirements

The recon pipeline expects these on `PATH`:

- `bash`, `curl`, `jq`, `python3`
- `subfinder`, `httpx`, `ffuf`, `katana`, `nuclei`, `dnsx`, `tlsx`
- optional: `assetfinder`, `gau`, `waybackurls`, `arjun`
- the private `hackbot` CLI used to store targets and scope (the `recon`
  scripts call `hackbot target show`; replace with your own target store if you
  do not have it)

Skill-specific dependencies:

- `caido-mode`: Node.js with `npm`, a running Caido instance, and a Caido
  Personal Access Token. Run `npm install` in `caido-mode/` after cloning.
- `registration`: a Gmail account with an app password or OAuth setup, plus
  Composio for the mailbox helper.

## Target-specific examples

Script headers and docs use real hosts from a previous engagement
(`three.com.hk`, `simworld.net`) as examples. They are illustrative only — no
credentials, tokens, or harvested data are included. Replace them with your own
in-scope hosts.

## Layout and sync

This repo is the single working copy of the skills. The private hunting
project's `.opencode/skills/` directory is one symlink per skill pointing back
here:

```bash
ls -l ~/BugBounty/.opencode/skills
```

Editing a skill through either path changes the same files. Commit and push the
change here once; there is nothing to copy into the project.

`caido-mode/node_modules/` is ignored by git; reinstall with `npm install` in
that folder.

## Credits and license

- `unlazy` is MIT licensed, copyright (c) 2026 Leonxlnx, upstream:
  https://github.com/Leonxlnx/unlazy. Its upstream CI workflow was removed from
  this copy so this repo's Actions stay quiet; restore it from upstream if you
  want the test matrix.
- The `bug-bounty*` skills adapt mdpsec's Bug Bounty Hunting Prompts (MIT),
  reviewed at commit `5ed4158`. Full provenance and license notice are in
  `bug-bounty/references/upstream.md`.
- `caido-mode` is built on the official `@caido/sdk-client`.
- The remaining skills were written for this pipeline. Add a root `LICENSE`
  before distributing publicly if you want to grant explicit reuse terms.
