#!/usr/bin/env python3
"""cm_scan.py — repository census, entry points and defect-smell scan.

The Python twin of tools/rust/src/bin/cm_scan.rs: same output, no toolchain
required. Reads the shared rule file tools/rust/rules/defects.tsv.

Usage
  python3 cm_scan.py <path>                 # markdown report
  python3 cm_scan.py <path> --format json   # machine-readable
  python3 cm_scan.py <path> --format sarif  # GitHub code scanning
  python3 cm_scan.py <path> --top 25
  python3 cm_scan.py <path> --rules my.tsv  --severity high

Exit codes: 0 ok, 2 usage/IO error.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

SKIP_DIRS = {
    ".git", "node_modules", "target", "dist", "build", ".venv", "venv",
    "__pycache__", ".idea", ".gradle", "vendor", ".next", ".tox", ".mypy_cache",
    ".pytest_cache", "coverage", "site-packages",
}

EXT_LANG = {
    "rs": "Rust", "py": "Python", "pyi": "Python", "js": "JavaScript",
    "mjs": "JavaScript", "cjs": "JavaScript", "jsx": "JavaScript",
    "ts": "TypeScript", "tsx": "TypeScript", "java": "Java", "kt": "Kotlin",
    "kts": "Kotlin", "scala": "Scala", "groovy": "Groovy", "c": "C", "h": "C",
    "cc": "C++", "cpp": "C++", "cxx": "C++", "hpp": "C++", "hh": "C++",
    "hxx": "C++", "cs": "C#", "fs": "F#", "vb": "VB.NET", "go": "Go",
    "swift": "Swift", "m": "Objective-C", "mm": "Objective-C", "rb": "Ruby",
    "php": "PHP", "pl": "Perl", "pm": "Perl", "lua": "Lua", "sh": "Shell",
    "bash": "Shell", "zsh": "Shell", "ps1": "PowerShell", "psm1": "PowerShell",
    "sql": "SQL", "r": "R", "jl": "Julia", "mlx": "MATLAB", "dart": "Dart",
    "ex": "Elixir", "exs": "Elixir", "erl": "Erlang", "hrl": "Erlang",
    "hs": "Haskell", "ml": "OCaml", "mli": "OCaml", "clj": "Clojure",
    "cljs": "Clojure", "lisp": "Lisp", "el": "Lisp", "scm": "Lisp",
    "rkt": "Lisp", "elm": "Elm", "zig": "Zig", "nim": "Nim", "cr": "Crystal",
    "f": "Fortran", "f90": "Fortran", "f95": "Fortran", "f03": "Fortran",
    "cob": "COBOL", "cbl": "COBOL", "sol": "Solidity", "v": "HDL",
    "sv": "HDL", "vhd": "HDL", "vhdl": "HDL", "cu": "CUDA/OpenCL",
    "cl": "CUDA/OpenCL", "s": "Assembly", "asm": "Assembly", "tcl": "Tcl",
    "awk": "AWK", "html": "HTML", "htm": "HTML", "css": "CSS", "scss": "CSS",
    "sass": "CSS", "json": "Config", "yaml": "Config", "yml": "Config",
    "toml": "Config", "ini": "Config", "md": "Docs", "rst": "Docs",
}

ENTRY_NAMES = {
    "main.rs", "lib.rs", "main.py", "__main__.py", "app.py", "manage.py",
    "main.go", "main.c", "main.cpp", "main.cc", "main.java", "Main.java",
    "index.js", "index.ts", "server.js", "server.ts", "app.js", "app.ts",
    "Program.cs", "Startup.cs", "main.kt", "App.swift", "main.swift",
    "index.php", "main.rb", "config.ru", "mix.exs", "main.dart", "main.zig",
    "main.nim", "main.ex", "main.exs",
}

MANIFESTS = {
    "package.json", "Cargo.toml", "pom.xml", "build.gradle", "build.gradle.kts",
    "go.mod", "pyproject.toml", "requirements.txt", "setup.py", "composer.json",
    "Gemfile", "mix.exs", "pubspec.yaml", "Package.swift", "CMakeLists.txt",
    "Makefile", "build.zig", "build.sbt", "deno.json", "docker-compose.yml",
    "Dockerfile", "go.sum", "Cargo.lock", "package-lock.json", "uv.lock",
    "poetry.lock", "pnpm-lock.yaml", "yarn.lock", "renv.lock",
}

MARKERS = ("TODO", "FIXME", "HACK", "XXX", "BUG")


def default_rules_path() -> Path:
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        candidate = parent / "tools" / "rust" / "rules" / "defects.tsv"
        if candidate.is_file():
            return candidate
        candidate = parent / "rules" / "defects.tsv"
        if candidate.is_file():
            return candidate
    return Path("rules/defects.tsv")


def load_rules(path: Path) -> list[dict]:
    rules: list[dict] = []
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"cm_scan: cannot read rules {path}: {exc}", file=sys.stderr)
        return rules
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 4 or not parts[2].strip():
            continue
        rules.append({
            "lang": parts[0].strip(),
            "severity": parts[1].strip(),
            "pattern": parts[2],
            "hint": parts[3].strip(),
        })
    return rules


def walk(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            yield Path(dirpath) / name



LEVEL = {"high": "error", "med": "warning", "low": "note"}


def sarif_report(root, rules, findings) -> dict:
    """SARIF 2.1.0, so findings appear as annotations on a pull request."""
    rule_ids = {}
    sarif_rules = []
    for r in rules:
        rid = "cm-" + r["lang"] + "-" + hashlib.sha1(r["pattern"].encode("utf-8")).hexdigest()[:8]
        if rid in rule_ids.values():
            continue
        rule_ids[(r["lang"], r["pattern"])] = rid
        sarif_rules.append({
            "id": rid,
            "name": re.sub(r"[^A-Za-z0-9]+", "_", r["hint"])[:60].strip("_") or rid,
            "shortDescription": {"text": r["hint"]},
            "defaultConfiguration": {"level": LEVEL.get(r["severity"], "warning")},
            "properties": {"language": r["lang"], "pattern": r["pattern"], "severity": r["severity"]},
        })
    results = []
    for f in findings:
        results.append({
            "ruleId": rule_ids.get((f.get("rule_lang", f["lang"]), f["pattern"]), "cm-unknown"),
            "level": LEVEL.get(f["severity"], "warning"),
            "message": {"text": f["hint"] + " — " + f["text"]},
            "locations": [{
                "physicalLocation": {
                    "artifactLocation": {"uri": f["file"], "uriBaseId": "%SRCROOT%"},
                    "region": {"startLine": f["line"]},
                }
            }],
            "partialFingerprints": {"lineHash": hashlib.sha1((f["file"] + f["text"]).encode("utf-8")).hexdigest()[:16]},
        })
    try:
        base_uri = root.resolve().as_uri().rstrip("/") + "/"
    except (ValueError, OSError):
        base_uri = "file:///"
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {"driver": {
                "name": "cm-scan",
                "informationUri": "https://polyglotarium.pages.dev",
                "rules": sarif_rules,
            }},
            "originalUriBaseIds": {"%SRCROOT%": {"uri": base_uri}},
            "results": results,
        }],
    }



def changed_lines(ref: str) -> dict[str, set[int]] | None:
    """Lines added or changed since `ref`, from `git diff --unified=0`.

    Returns None when git cannot answer (not a repo, unknown ref, no git), so the
    caller can fall back to scanning everything instead of silently reporting zero.
    """
    import subprocess

    def parse(spec: str) -> dict[str, set[int]] | None:
        try:
            proc = subprocess.run(
                ["git", "diff", "--unified=0", "--no-color", spec],
                capture_output=True, text=True, timeout=60,
            )
        except (OSError, subprocess.SubprocessError):
            return None
        if proc.returncode != 0:
            return None
        return _parse_diff(proc.stdout)

    for spec in (f"{ref}...HEAD", ref):
        found = parse(spec)
        if found:
            return found
    return parse(f"{ref}...HEAD")


def _parse_diff(text: str) -> dict[str, set[int]]:
    changed: dict[str, set[int]] = {}
    current = None
    for line in text.splitlines():
        if line.startswith("+++ "):
            path = line[4:].strip()
            current = None if path == "/dev/null" else path[2:] if path.startswith("b/") else path
            if current:
                changed.setdefault(current, set())
        elif line.startswith("@@") and current:
            m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
            if not m:
                continue
            start = int(m.group(1))
            count = int(m.group(2) or 1)
            for n in range(start, start + max(count, 1)):
                changed[current].add(n)
    return changed


def main() -> int:
    ap = argparse.ArgumentParser(description="Repository census and defect-smell scan.")
    ap.add_argument("path")
    ap.add_argument("--format", choices=["md", "json", "sarif"], default="md")
    ap.add_argument("--rules", default=None)
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--severity", choices=["high", "med", "low"], default=None,
                    help="only report findings at this severity")
    ap.add_argument("--max-findings", type=int, default=2000)
    ap.add_argument("--diff", metavar="REF", default=None,
                    help="only report findings on lines changed since REF (e.g. origin/main)")
    args = ap.parse_args()

    root = Path(args.path)
    if not root.exists():
        print(f"cm_scan: no such path: {root}", file=sys.stderr)
        return 2

    rules = load_rules(Path(args.rules) if args.rules else default_rules_path())
    if not rules:
        print("cm_scan: no rules loaded — census only", file=sys.stderr)

    lang_files: Counter = Counter()
    lang_lines: Counter = Counter()
    entry_points: list[str] = []
    manifests: list[str] = []
    markers: Counter = Counter()
    findings: list[dict] = []
    total_files = 0
    total_lines = 0

    for path in walk(root):
        rel = path.relative_to(root).as_posix()
        name = path.name
        total_files += 1
        if name in MANIFESTS or name.endswith((".csproj", ".sln")):
            manifests.append(rel)
        if name in ENTRY_NAMES:
            entry_points.append(rel)

        lang = EXT_LANG.get(path.suffix.lower().lstrip("."))
        if not lang:
            continue
        try:
            data = path.read_bytes()
        except OSError:
            continue
        if b"\x00" in data[:2048]:
            continue
        text = data.decode("utf-8", errors="replace")
        lang_files[lang] += 1
        for lineno, line in enumerate(text.splitlines(), 1):
            total_lines += 1
            for marker in MARKERS:
                if marker in line:
                    markers[marker] += 1
            for rule in rules:
                if rule["lang"] not in ("*", lang):
                    continue
                if args.severity and rule["severity"] != args.severity:
                    continue
                if rule["pattern"] in line:
                    if len(findings) < args.max_findings:
                        findings.append({
                            "file": rel,
                            "line": lineno,
                            "severity": rule["severity"],
                            "lang": lang,
                            "rule_lang": rule["lang"],
                            "pattern": rule["pattern"],
                            "hint": rule["hint"],
                            "text": line.strip()[:140],
                        })
        lang_lines[lang] += len(text.splitlines())

    if args.diff:
        changed = changed_lines(args.diff)
        if changed is None:
            print(f"cm_scan: could not diff against {args.diff!r}; scanning everything", file=sys.stderr)
        else:
            before = len(findings)

            def on_changed_line(f: dict) -> bool:
                rel = f["file"]
                if rel in changed:
                    return f["line"] in changed[rel]
                for key, lines in changed.items():
                    if key.endswith("/" + rel) or rel.endswith("/" + key):
                        if f["line"] in lines:
                            return True
                return False

            findings = [f for f in findings if on_changed_line(f)]
            print(f"cm_scan: {len(findings)} of {before} findings are on lines changed since {args.diff}", file=sys.stderr)

    langs = sorted(
        ({"language": k, "files": lang_files[k], "lines": v} for k, v in lang_lines.items()),
        key=lambda d: d["lines"],
        reverse=True,
    )

    if args.format == "sarif":
        print(json.dumps(sarif_report(root, rules, findings), indent=2))
        return 0

    if args.format == "json":
        print(json.dumps({
            "root": str(root),
            "total_files": total_files,
            "total_text_lines": total_lines,
            "languages": langs,
            "entry_points": entry_points,
            "manifests": manifests,
            "markers": dict(markers),
            "findings": findings,
        }, indent=2))
        return 0

    print(f"# Repository scan: {root}")
    print()
    print(f"{total_files} files, {total_lines} text lines scanned.")
    print()
    print("## Languages")
    print()
    print("| Language | Files | Lines |")
    print("|---|---|---|")
    for row in langs[: args.top]:
        print(f"| {row['language']} | {row['files']} | {row['lines']} |")
    print()
    print("## Entry points")
    print()
    if entry_points:
        for ep in entry_points[: args.top]:
            print(f"- {ep}")
    else:
        print("_none matched by filename — look for a router, `func main`, or a Dockerfile CMD_")
    print()
    print("## Build manifests")
    print()
    if manifests:
        for m in manifests[: args.top]:
            print(f"- {m}")
    else:
        print("_none found — read the README and any Dockerfile before guessing how to build_")
    print()
    print("## Markers")
    print()
    if markers:
        for k, v in markers.most_common():
            print(f"- {k}: {v}")
    else:
        print("_no TODO/FIXME markers_")
    print()
    print(f"## Smell findings ({len(findings)} total)")
    print()
    if not findings:
        print("_nothing matched the rule set_")
    else:
        by_sev = Counter(f["severity"] for f in findings)
        print("By severity: " + ", ".join(f"{k}={v}" for k, v in by_sev.most_common()))
        print()
        print("| Severity | Location | Hint |")
        print("|---|---|---|")
        for f in findings[: args.top * 3]:
            print(f"| {f['severity']} | {f['file']}:{f['line']} | {f['hint']} |")
        if len(findings) > args.top * 3:
            print()
            print(f"_{len(findings) - args.top * 3} more not shown; use --format json for all_")
    print()
    print("_Every hit is a question, not a verdict. Read references/core/defect-taxonomy.md._")
    return 0


if __name__ == "__main__":
    sys.exit(main())
