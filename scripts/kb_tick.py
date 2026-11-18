#!/usr/bin/env python3
"""Daily knowledge-base detector for the Hermes cron jobs.

It is deliberately read-only. It runs the skill/KB checker, compares the KB
against the revisions recorded in skills.map.yaml, and prints a digest only when
the actionable state changed.

Exit codes:
    0  success, including the silent no-change case
    1  the checker reported structural errors
    2  the detector itself could not run

Usage:
    python3 scripts/kb_tick.py
    python3 scripts/kb_tick.py --force
    python3 scripts/kb_tick.py --monitor
    python3 scripts/kb_tick.py --json
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SKILLS_ROOT = Path(__file__).resolve().parents[1]
CHECKER = SKILLS_ROOT / "scripts" / "kb_check.py"
STATE_DIR = Path.home() / ".hermes" / "state"
STATE_PATH = STATE_DIR / "kb_tick.json"
LOCK_PATH = STATE_DIR / "kb_tick.lock"
TRACKED_PREFIXES = ("wiki/", "proposals/", "templates/", "raw/", "inbox/")
TRACKED_ROOT_FILES = {"AGENTS.md", "HOME.md", "SETUP.md"}


def find_kb(explicit: str | None) -> Path:
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    env = os.environ.get("KNOWLEDGE_BASE")
    if env:
        candidates.append(Path(env))
    candidates.append(Path.home() / "knowledge-base")

    for candidate in candidates:
        candidate = candidate.expanduser().resolve()
        if (candidate / "index.md").is_file() and (candidate / "AGENTS.md").is_file():
            return candidate
    tried = ", ".join(str(c) for c in candidates)
    raise SystemExit(f"error: knowledge base not found; tried: {tried}")


def find_checker_python(explicit: str | None) -> str:
    candidates: list[str] = []
    if explicit:
        candidates.append(explicit)
    candidates.extend(
        [
            "/usr/bin/python3",
            "/usr/local/bin/python3",
            shutil.which("python3") or "",
            sys.executable,
        ]
    )

    seen = set()
    for candidate in candidates:
        if not candidate or candidate in seen:
            continue
        seen.add(candidate)
        try:
            probe = subprocess.run(
                [candidate, "-c", "import yaml"],
                check=False,
                capture_output=True,
                text=True,
                timeout=10,
            )
        except (OSError, subprocess.TimeoutExpired):
            continue
        if probe.returncode == 0:
            return candidate
    return explicit or sys.executable


def git(root: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip()


def is_tracked(path: str) -> bool:
    if path in TRACKED_ROOT_FILES:
        return True
    return path.startswith(TRACKED_PREFIXES)


def changed_pages(kb: Path, reviewed_revisions: set[str]) -> list[str]:
    changed: set[str] = set()

    status = git(kb, "status", "--porcelain")
    if status:
        for line in status.splitlines():
            if len(line) > 3:
                path = line[3:].strip()
                if " -> " in path:
                    path = path.split(" -> ", 1)[1]
                changed.add(path)

    for revision in reviewed_revisions:
        if not revision or not revision[:1].isalnum():
            continue
        diff = git(kb, "diff", "--name-only", f"{revision}..HEAD")
        if diff:
            changed.update(diff.splitlines())

    return sorted(p for p in changed if is_tracked(p))


def run_checker(python: str) -> tuple[dict, str | None]:
    try:
        result = subprocess.run(
            [python, str(CHECKER), "--json"],
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError as exc:
        return {}, f"could not run checker: {exc}"

    if not result.stdout.strip():
        return {}, f"checker produced no JSON (rc={result.returncode}): {result.stderr.strip()}"

    try:
        report = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        return {}, f"checker produced invalid JSON: {exc}"

    if result.returncode not in (0, 1):
        return report, f"checker exited {result.returncode}: {result.stderr.strip()}"
    return report, None


def build_digest(kb: Path, skills_root: Path, report: dict, pages: list[str], monitor: bool) -> tuple[str, bool]:
    skills = report.get("skills") or {}
    errors = report.get("errors") or []
    warnings = report.get("warnings") or []

    affected: list[tuple[str, list[str]]] = []
    for skill_name, entry in sorted(skills.items()):
        skill_pages = set(entry.get("pages") or [])
        touched = sorted(skill_pages & set(pages))
        if touched:
            affected.append((skill_name, sorted(entry.get("hooks") or [])))

    kb_head = git(kb, "rev-parse", "--short", "HEAD") or "unknown"
    skills_head = git(skills_root, "rev-parse", "--short", "HEAD") or "unknown"

    lines: list[str] = []
    if not monitor:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        lines.append(f"KB skill review — {now}")
        lines.append(f"KB HEAD: {kb_head}   skills HEAD: {skills_head}")
        lines.append("")

    if pages:
        lines.append(f"Changed KB pages ({len(pages)}):")
        lines.extend(f"  - {p}" for p in pages)
    else:
        lines.append("Changed KB pages: none")

    if affected:
        lines.append("")
        lines.append("Affected skills/hooks:")
        for skill_name, hooks in affected:
            lines.append(f"  - {skill_name}: {', '.join(hooks) if hooks else '(no hooks)'}")

    if errors:
        lines.append("")
        lines.append(f"Checker errors ({len(errors)}):")
        lines.extend(f"  - {e}" for e in errors)
    if warnings:
        lines.append("")
        lines.append(f"Checker warnings ({len(warnings)}):")
        lines.extend(f"  - {w}" for w in warnings)

    if not monitor:
        lines.append("")
        lines.append("Read-only check. No skill files were changed.")
        lines.append("Next: review the diff and run the proposal job if action is needed.")

    actionable = bool(pages or errors or warnings)
    text = "\n".join(lines).rstrip() + "\n"
    return text, actionable


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kb", help="knowledge-base root (default: $KNOWLEDGE_BASE or ~/knowledge-base)")
    parser.add_argument("--skills", default=str(SKILLS_ROOT), help="skills repository root")
    parser.add_argument("--python", default=os.environ.get("KB_CHECK_PYTHON"), help="Python with PyYAML for the checker (auto-detected if omitted)")
    parser.add_argument("--monitor", action="store_true", help="stable output for Hermes monitor mode")
    parser.add_argument("--force", action="store_true", help="print even when the state is unchanged")
    parser.add_argument("--no-state", action="store_true", help="do not read or write the detector state file")
    parser.add_argument("--json", action="store_true", help="emit the detector result as JSON")
    args = parser.parse_args()

    kb = find_kb(args.kb)
    skills_root = Path(args.skills).expanduser().resolve()

    STATE_DIR.mkdir(parents=True, exist_ok=True)
    with LOCK_PATH.open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return 0

        checker_python = find_checker_python(args.python)
        report, checker_error = run_checker(checker_python)
        if checker_error:
            message = f"KB skill review failed: {checker_error}\n"
            if args.monitor:
                # A monitor must not churn on transient infrastructure failures.
                return 0
            sys.stderr.write(message)
            return 2

        reviewed_revisions = set()
        for entry in (report.get("skills") or {}).values():
            reviewed = entry.get("reviewed_against")
            if reviewed:
                reviewed_revisions.add(str(reviewed))

        pages = changed_pages(kb, reviewed_revisions)
        text, actionable = build_digest(kb, skills_root, report, pages, args.monitor)

        if not actionable and not args.force:
            digest = hashlib.sha256(b"clean").hexdigest()
            text = ""
        else:
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()

        previous: dict = {}
        if not args.no_state and STATE_PATH.is_file():
            try:
                previous = json.loads(STATE_PATH.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                previous = {}

        state = {
            "last_run": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "last_hash": digest,
            "kb_head": git(kb, "rev-parse", "--short", "HEAD"),
            "skills_head": git(skills_root, "rev-parse", "--short", "HEAD"),
            "changed_pages": pages,
            "errors": report.get("errors") or [],
            "warnings": report.get("warnings") or [],
            "last_output": text,
        }
        if not args.no_state:
            STATE_PATH.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")

        if args.json:
            print(json.dumps(state, indent=2, sort_keys=True))
            return 1 if report.get("errors") else 0

        if not text:
            return 0

        if not args.no_state and previous.get("last_hash") == digest and not args.force and not args.monitor:
            return 0

        sys.stdout.write(text)
        return 1 if report.get("errors") else 0


if __name__ == "__main__":
    raise SystemExit(main())
