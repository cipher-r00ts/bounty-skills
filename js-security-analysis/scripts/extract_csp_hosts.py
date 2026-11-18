#!/usr/bin/env python3
"""Extract hosts from CSP headers and CSP meta tags.

Usage:
  extract_csp_hosts.py --headers headers.txt --domain example.com
  extract_csp_hosts.py --root targets/<t>/artifacts/recon/js \
      --headers targets/<t>/artifacts/recon/hosts/<h>/headers.txt --domain example.com
  extract_csp_hosts.py --html raw/pages --domain example.com --out /tmp/csp.jsonl

Outputs, when --root is used:
  findings/csp-hosts.jsonl
  findings/csp-hosts.txt
  findings/csp-hosts-scope.txt
  findings/csp-hosts-thirdparty.txt
  logs/csp.log

The classifier is conservative: only exact-domain or subdomain matches count as
in-scope. A hostname is a lead, not authorization to test it.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

CSP_HEADER_RE = re.compile(
    r"(?im)^content-security-policy(?:-report-only)?\s*:\s*(.+?)\s*$"
)
META_TAG_RE = re.compile(r"<meta\b[^>]*>", re.I | re.S)
ATTR_RE = re.compile(r"([A-Za-z-]+)\s*=\s*(['\"])(.*?)\2", re.S)
DIRECTIVE_RE = re.compile(r"^\s*([A-Za-z-]+)\s+(.*)$", re.S)
SKIP_SOURCE = re.compile(
    r"^(?:'self'|'none'|'unsafe-inline'|'unsafe-eval'|'strict-dynamic'|"
    r"data:|blob:|filesystem:|about:|mediastream:|\*|)$",
    re.I,
)
KEYWORD_PREFIX = ("nonce-", "sha256-", "sha384-", "sha512-")


def log(root: Path, message: str) -> None:
    logs = root / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with (logs / "csp.log").open("a", encoding="utf-8") as fh:
        fh.write(f"{stamp} {message}\n")


def read_headers(path: Path) -> list[str]:
    """Return logical header values, joining folded continuation lines."""
    values: list[str] = []
    logical: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line[:1] in (" ", "\t") and logical:
            logical[-1] += " " + line.strip()
        else:
            logical.append(line)
    for line in logical:
        match = CSP_HEADER_RE.match(line)
        if match:
            values.append(match.group(1).strip())
    return values


def read_html(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    values: list[str] = []
    for tag in META_TAG_RE.findall(text):
        attrs = {m.group(1).lower(): m.group(3) for m in ATTR_RE.finditer(tag)}
        if attrs.get("http-equiv", "").lower() == "content-security-policy":
            content = attrs.get("content", "").strip()
            if content:
                values.append(content)
    return values


def normalize_host(source: str) -> tuple[str, bool] | None:
    raw = source.strip().strip(",")
    if not raw or SKIP_SOURCE.match(raw):
        return None
    lower = raw.lower()
    if lower.startswith(KEYWORD_PREFIX):
        return None

    wildcard = False
    if lower.startswith("*."):
        wildcard = True
        lower = lower[2:]

    if lower.startswith("//"):
        parsed = urlparse("https:" + lower)
        host = parsed.hostname
    elif "://" in lower:
        parsed = urlparse(lower)
        host = parsed.hostname
    else:
        host = lower.split("/", 1)[0].split(":", 1)[0]

    if not host:
        return None
    host = host.strip().strip(".").lower()
    if not host or host in {"self", "none", "*"}:
        return None
    if host.startswith("*."):
        wildcard = True
        host = host[2:]
    if "." not in host and host != "localhost":
        return None
    return host, wildcard


def classify(host: str, domain: str) -> tuple[bool, str]:
    try:
        ipaddress.ip_address(host)
        return False, "ip"
    except ValueError:
        pass
    if not domain:
        return False, "unknown"
    if host == domain or host.endswith("." + domain):
        return True, "in-scope"
    return False, "third-party"


def parse_csp(value: str) -> list[tuple[str, str]]:
    """Return (directive, source) pairs from one CSP value."""
    pairs: list[tuple[str, str]] = []
    for part in value.split(";"):
        match = DIRECTIVE_RE.match(part)
        if not match:
            continue
        directive = match.group(1).lower()
        for source in match.group(2).split():
            pairs.append((directive, source))
    return pairs


def collect_inputs(args: argparse.Namespace, root: Path | None) -> list[tuple[Path, str]]:
    inputs: list[tuple[Path, str]] = []
    headers = list(args.headers or [])
    html = list(args.html or [])

    if not headers and root is not None:
        default_headers = root / "headers.txt"
        if default_headers.is_file():
            headers.append(str(default_headers))
    if not html and root is not None:
        default_pages = root / "raw" / "pages"
        if default_pages.is_dir():
            html.append(str(default_pages))

    for item in headers:
        path = Path(item).expanduser().resolve()
        if path.is_file():
            inputs.append((path, "header"))
        else:
            raise SystemExit(f"error: header file not found: {path}")
    for item in html:
        path = Path(item).expanduser().resolve()
        if path.is_dir():
            for candidate in sorted(path.rglob("*")):
                if candidate.suffix.lower() in {".html", ".htm"}:
                    inputs.append((candidate, "html"))
        elif path.is_file():
            inputs.append((path, "html"))
        else:
            raise SystemExit(f"error: HTML path not found: {path}")
    return inputs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", help="JS analysis run root; writes findings/ and logs/")
    ap.add_argument("--headers", action="append", help="raw HTTP header file; repeatable")
    ap.add_argument("--html", action="append", help="HTML file or directory; repeatable")
    ap.add_argument("--domain", default="", help="in-scope apex domain")
    ap.add_argument("--out", help="JSONL output path (default: <root>/findings/csp-hosts.jsonl)")
    ap.add_argument("--quiet", action="store_true", help="suppress the stdout summary")
    args = ap.parse_args()

    root = Path(args.root).expanduser().resolve() if args.root else None
    domain = args.domain.lower().strip(".") if args.domain else ""
    inputs = collect_inputs(args, root)
    if not inputs:
        raise SystemExit("error: no header or HTML inputs; pass --headers or --html")

    hits: dict[str, dict] = defaultdict(
        lambda: {"directives": set(), "sources": set(), "wildcard": False}
    )
    values_seen = 0

    for path, kind in inputs:
        try:
            values = read_headers(path) if kind == "header" else read_html(path)
        except OSError as exc:
            raise SystemExit(f"error: cannot read {path}: {exc}") from exc
        if root is not None:
            try:
                label = str(path.relative_to(root))
            except ValueError:
                label = f"{path.parent.name}/{path.name}"
        else:
            label = str(path)
        for value in values:
            values_seen += 1
            for directive, source in parse_csp(value):
                normalized = normalize_host(source)
                if not normalized:
                    continue
                host, wildcard = normalized
                entry = hits[host]
                entry["directives"].add(directive)
                entry["sources"].add(label)
                entry["wildcard"] = entry["wildcard"] or wildcard

    rows = []
    for host, entry in sorted(hits.items()):
        in_scope, classification = classify(host, domain)
        rows.append(
            {
                "host": host,
                "in_scope": in_scope,
                "kind": classification,
                "wildcard": entry["wildcard"],
                "directives": sorted(entry["directives"]),
                "sources": sorted(entry["sources"])[:20],
            }
        )

    jsonl = "\n".join(json.dumps(row, ensure_ascii=False) for row in rows)
    if rows:
        jsonl += "\n"

    if root is not None:
        findings = root / "findings"
        findings.mkdir(parents=True, exist_ok=True)
        (findings / "csp-hosts.jsonl").write_text(jsonl, encoding="utf-8")
        (findings / "csp-hosts.txt").write_text(
            "\n".join(r["host"] for r in rows) + ("\n" if rows else ""), encoding="utf-8"
        )
        scope = [r["host"] for r in rows if r["in_scope"]]
        third = [r["host"] for r in rows if not r["in_scope"]]
        (findings / "csp-hosts-scope.txt").write_text(
            "\n".join(scope) + ("\n" if scope else ""), encoding="utf-8"
        )
        (findings / "csp-hosts-thirdparty.txt").write_text(
            "\n".join(third) + ("\n" if third else ""), encoding="utf-8"
        )
        log(
            root,
            f"extract_csp_hosts: {len(rows)} host(s) from {len(inputs)} file(s); "
            f"values={values_seen} in-scope={len(scope)} third-party={len(third)} "
            f"domain={domain or '-'}",
        )
    elif args.out:
        out = Path(args.out).expanduser().resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(jsonl, encoding="utf-8")
    else:
        print(jsonl, end="")
        return 0

    scope_count = sum(1 for row in rows if row["in_scope"])
    if not args.quiet:
        print(
            json.dumps(
                {
                    "hosts": len(rows),
                    "in_scope": scope_count,
                    "third_party": len(rows) - scope_count,
                    "values": values_seen,
                }
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
