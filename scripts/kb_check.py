#!/usr/bin/env python3
"""Validate the skill -> knowledge-base mapping and report review drift.

This is a checker, not a generator. It never edits skills or the vault.

Usage:
    python3 scripts/kb_check.py
    python3 scripts/kb_check.py --kb /srv/knowledge-base
    python3 scripts/kb_check.py --json
    python3 scripts/kb_check.py --strict   # warnings are failures too
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


def _reexec_with_yaml() -> None:
    """Run the checker under a Python that has PyYAML, whatever invoked it."""
    if os.environ.get("_KB_CHECK_YAML") == "1":
        return
    try:
        import yaml  # noqa: F401
        return
    except ImportError:
        pass

    candidates: list[str] = []
    explicit = os.environ.get("KB_CHECK_PYTHON")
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
            os.environ["_KB_CHECK_YAML"] = "1"
            os.execv(candidate, [candidate, os.path.abspath(__file__), *sys.argv[1:]])

    sys.stderr.write(
        "error: PyYAML is required; no candidate Python could import yaml "
        "(set KB_CHECK_PYTHON to one that can)\n"
    )
    raise SystemExit(2)


_reexec_with_yaml()

import yaml  # noqa: E402

SKILLS_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = SKILLS_ROOT / "skills.map.yaml"
HOOK_RE = re.compile(r"\bHOOK-[A-Z0-9]+-\d{3}\b")
HOOK_DEF_RE = re.compile(r"\*\*(HOOK-[A-Z0-9]+-\d{3})\*\*")
HEX_RE = re.compile(r"^[0-9a-f]{7,40}$")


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


def read_frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    try:
        data = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError as exc:
        raise ValueError(f"{path}: invalid frontmatter: {exc}") from exc
    return data if isinstance(data, dict) else {}


def git(kb: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(kb), *args],
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip()


def changed_pages(kb: Path, reviewed: str) -> tuple[set[str], str | None]:
    """Return changed KB-relative paths and a description of the comparison."""
    head = git(kb, "rev-parse", "--short", "HEAD")
    if not head:
        return set(), "not a git checkout"

    changed: set[str] = set()
    notes = []

    if reviewed and HEX_RE.match(reviewed):
        exists = git(kb, "cat-file", "-e", f"{reviewed}^{{commit}}")
        if exists is None:
            notes.append(f"reviewed_against {reviewed} is not a commit in this checkout")
        elif head != reviewed:
            diff = git(kb, "diff", "--name-only", f"{reviewed}..HEAD")
            if diff:
                changed.update(diff.splitlines())
            notes.append(f"HEAD {head} differs from reviewed_against {reviewed}")
        else:
            notes.append(f"HEAD matches reviewed_against {reviewed}")
    elif reviewed:
        notes.append(f"reviewed_against {reviewed!r} is not a commit hash")

    status = git(kb, "status", "--porcelain")
    working_tree: set[str] = set()
    if status:
        for line in status.splitlines():
            if len(line) > 3:
                working_tree.add(line[3:].strip())
    if working_tree:
        notes.append("working tree has uncommitted changes")

    return changed | working_tree, "; ".join(notes)


def collect_evals() -> tuple[dict[str, dict], list[str]]:
    evals: dict[str, dict] = {}
    problems: list[str] = []
    cases = sorted((SKILLS_ROOT / "evals" / "cases").glob("*.md"))
    for path in cases:
        try:
            meta = read_frontmatter(path)
        except ValueError as exc:
            problems.append(str(exc))
            continue
        eval_id = meta.get("id")
        if not eval_id:
            problems.append(f"{path.name}: missing eval id")
            continue
        if eval_id in evals:
            problems.append(f"duplicate eval id {eval_id} ({path.name})")
            continue
        meta["_path"] = str(path.relative_to(SKILLS_ROOT))
        evals[eval_id] = meta
    return evals, problems


def collect_hook_definitions(kb: Path) -> dict[str, list[str]]:
    definitions: dict[str, list[str]] = {}
    for path in sorted((kb / "wiki").rglob("*.md")):
        rel = path.relative_to(kb).as_posix()
        if rel.startswith("wiki/meta/"):
            continue
        for hook_id in HOOK_DEF_RE.findall(path.read_text(encoding="utf-8")):
            definitions.setdefault(hook_id, []).append(rel)
    return definitions


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kb", help="knowledge-base root (default: $KNOWLEDGE_BASE or ~/knowledge-base)")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    parser.add_argument("--strict", action="store_true", help="treat warnings as failures")
    args = parser.parse_args()

    kb = find_kb(args.kb)
    try:
        manifest = yaml.safe_load(MANIFEST_PATH.read_text(encoding="utf-8")) or {}
    except FileNotFoundError:
        sys.stderr.write(f"error: manifest not found: {MANIFEST_PATH}\n")
        return 2
    except yaml.YAMLError as exc:
        sys.stderr.write(f"error: manifest is not valid YAML: {exc}\n")
        return 2

    errors: list[str] = []
    warnings: list[str] = []
    report: dict = {"kb": str(kb), "manifest": str(MANIFEST_PATH), "skills": {}}

    if manifest.get("schema") != 1:
        errors.append("manifest: schema must be 1")
    skills = manifest.get("skills")
    if not isinstance(skills, dict) or not skills:
        errors.append("manifest: skills must be a non-empty mapping")
        skills = {}

    evals, eval_problems = collect_evals()
    errors.extend(eval_problems)
    definitions = collect_hook_definitions(kb)
    for hook_id, pages in sorted(definitions.items()):
        if len(pages) > 1:
            errors.append(f"hook {hook_id} is defined on more than one page: {', '.join(pages)}")

    head = git(kb, "rev-parse", "--short", "HEAD")
    report["reviewed_head"] = head

    for skill_name, entry in skills.items():
        skill_dir = SKILLS_ROOT / skill_name
        skill_errors: list[str] = []
        skill_warnings: list[str] = []
        report["skills"][skill_name] = {"errors": skill_errors, "warnings": skill_warnings}

        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            skill_errors.append(f"{skill_name}: missing {skill_md}")
            continue
        skill_text = skill_md.read_text(encoding="utf-8")
        if "## Knowledge base" not in skill_text:
            skill_errors.append(f"{skill_name}: missing '## Knowledge base' section")

        pages = entry.get("pages") or []
        hooks = entry.get("hooks") or []
        eval_ids = entry.get("evals") or []
        reviewed = entry.get("reviewed_against")
        report["skills"][skill_name].update(
            {
                "pages": pages,
                "hooks": hooks,
                "evals": eval_ids,
                "reviewed_against": reviewed,
            }
        )

        if not pages:
            skill_errors.append(f"{skill_name}: no pages")
        if not hooks:
            skill_errors.append(f"{skill_name}: no hooks")
        if not reviewed:
            skill_warnings.append(f"{skill_name}: no reviewed_against revision")

        page_text = ""
        for page in pages:
            page_path = kb / page
            if not page_path.is_file():
                skill_errors.append(f"{skill_name}: missing page {page}")
                continue
            page_text += page_path.read_text(encoding="utf-8") + "\n"

        for hook_id in hooks:
            if not isinstance(hook_id, str) or not HOOK_RE.fullmatch(hook_id):
                skill_errors.append(f"{skill_name}: invalid hook id {hook_id!r}")
                continue
            if hook_id not in page_text:
                skill_errors.append(f"{skill_name}: hook {hook_id} not found in its pages")

        for eval_id in eval_ids:
            if eval_id not in evals:
                skill_errors.append(f"{skill_name}: missing eval case {eval_id}")
                continue
            case = evals[eval_id]
            case_skill = case.get("skill")
            if case_skill and case_skill != skill_name:
                skill_warnings.append(
                    f"{skill_name}: {eval_id} is tagged for {case_skill}, not {skill_name}"
                )
            for hook_id in case.get("hooks") or []:
                if hook_id not in hooks:
                    skill_warnings.append(
                        f"{skill_name}: {eval_id} cites {hook_id}, which the manifest does not map to this skill"
                    )

        if reviewed:
            changed, note = changed_pages(kb, str(reviewed))
            affected = sorted(set(pages) & changed)
            if affected:
                skill_warnings.append(
                    f"{skill_name}: review against {reviewed}; changed since: {', '.join(affected)}"
                )
            if note:
                report["skills"][skill_name]["review_note"] = note

        errors.extend(skill_errors)
        warnings.extend(skill_warnings)

    report["errors"] = errors
    report["warnings"] = warnings

    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(f"KB:       {kb}")
        print(f"Manifest: {MANIFEST_PATH}")
        print(f"Skills:   {len(skills)}   Evals: {len(evals)}   Hooks defined: {len(definitions)}")
        print(f"HEAD:     {head or 'unknown'}")
        print()
        if errors:
            print(f"ERRORS ({len(errors)})")
            for item in errors:
                print(f"  - {item}")
        if warnings:
            print(f"WARNINGS ({len(warnings)})")
            for item in warnings:
                print(f"  - {item}")
        if not errors and not warnings:
            print("OK: mapping is structurally valid and no review drift is pending.")
        elif not errors:
            print("OK: mapping is structurally valid; review the warnings before the next hunt.")

    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
