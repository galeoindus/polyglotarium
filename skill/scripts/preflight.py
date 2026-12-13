#!/usr/bin/env python3
"""Point this at a repository and it prints the run sheet: what the project is,
which module of this skill applies, and the exact commands to run next.

    python3 scripts/preflight.py /path/to/repo
    python3 scripts/preflight.py .            # the current directory

It reads, it never writes. Nothing is installed, nothing is executed — the
commands are printed for you to run, so a report can never be mistaken for a
change.

Exit codes: 0 when a stack was recognised, 1 when the path is not a project or
nothing recognisable was found.
"""

import json
import os
import re
import sys

SKIP = {".git", "node_modules", ".next", "dist", "build", "vendor", ".venv",
        "venv", "__pycache__", ".cache", "coverage", ".turbo", "target"}

LANG_BY_EXT = {
    ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".jsx": "JavaScript",
    ".py": "Python", ".go": "Go", ".rs": "Rust", ".java": "Java",
    ".rb": "Ruby", ".php": "PHP", ".cs": "C#", ".c": "C", ".h": "C",
    ".cpp": "C++", ".swift": "Swift", ".kt": "Kotlin", ".dart": "Dart",
    ".html": "HTML", ".css": "CSS", ".scss": "CSS", ".sql": "SQL",
    ".sh": "Shell", ".yml": "YAML", ".yaml": "YAML",
}

WEB_EXT = {".html", ".css", ".scss", ".jsx", ".tsx", ".vue", ".svelte"}


def walk(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP and not d.startswith(".")]
        for name in filenames:
            yield os.path.join(dirpath, name)


def read(path, limit=200_000):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read(limit)
    except OSError:
        return ""


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    root = os.path.abspath(root)
    if not os.path.isdir(root):
        print(f"not a directory: {root}")
        return 1

    files = list(walk(root))
    if not files:
        print(f"empty directory: {root}")
        return 1

    counts = {}
    for f in files:
        lang = LANG_BY_EXT.get(os.path.splitext(f)[1].lower())
        if lang:
            counts[lang] = counts.get(lang, 0) + 1

    rel = lambda p: os.path.relpath(p, root)
    names = {os.path.basename(f) for f in files}
    paths = {rel(f) for f in files}

    print(f"\nPreflight — {root}")
    print(f"  {len(files)} files, {len(counts)} kinds of source\n")

    # ---- stack -----------------------------------------------------------
    stack = sorted(counts.items(), key=lambda kv: -kv[1])[:6]
    print("Stack")
    for lang, n in stack:
        print(f"  {lang:<12} {n} file(s)")
    is_web = sum(counts.get(k, 0) for k in ("HTML", "CSS")) > 0
    print()

    # ---- entry points ----------------------------------------------------
    entries = []
    for f in files:
        if f.endswith((".html", ".py", ".go", ".rs")):
            text = read(f, 40_000)
            if re.search(r"<(script|main|body)\b", text) or "if __name__" in text:
                entries.append(rel(f))
    for f in files:
        if os.path.basename(f) in ("package.json",):
            try:
                pkg = json.loads(read(f))
            except Exception:
                continue
            for key in ("main", "module", "bin"):
                if isinstance(pkg.get(key), str):
                    entries.append(rel(f) + " → " + pkg[key])
    print("Entry points")
    for e in sorted(set(entries))[:10]:
        print(f"  {e}")
    if not entries:
        print("  none found — this may be a library")
    print()

    # ---- what the project can already prove ------------------------------
    checks = []
    pkg = {}
    if "package.json" in names:
        try:
            pkg = json.loads(read(os.path.join(root, "package.json")))
        except Exception:
            pkg = {}
    scripts = (pkg.get("scripts") or {}) if isinstance(pkg, dict) else {}

    if any(k in scripts for k in ("test", "check", "lint")):
        for key in ("test", "check", "lint", "typecheck"):
            if key in scripts:
                checks.append(f"npm run {key}  →  {scripts[key]}")
    if any(n.startswith("pytest.ini") or n == "pyproject.toml" or n == "tox.ini" for n in names):
        checks.append("python3 -m pytest")
    # A repository can ship its own gates without a package.json: a script that
    # validates something and exits non-zero is a gate whether npm knows it or not.
    for f in sorted(files):
        base = os.path.basename(f)
        if f.endswith(".py") and re.search(r"check|validate|selfcheck|lint|audit", base, re.I):
            checks.append(f"python3 {rel(f)}")
    if any(p.startswith(".github/workflows/") for p in paths):
        checks.append("CI workflows present — read them and ask what makes each one red")

    print("Existing gates")
    if checks:
        for c in checks:
            print(f"  {c}")
    else:
        print("  none — there is nothing here that can fail. That is finding one.")
    print()

    # ---- the lanes -------------------------------------------------------
    lanes = []
    if is_web:
        lanes.append(("web", "modules/web.md",
                      "screenshot at 390/768/1280, axe on every page, scrollWidth check"))
    if any(p.startswith(".github/") for p in paths) or "wrangler.toml" in names or "_headers" in names \
            or any(n in names for n in ("vercel.json", "netlify.toml", "Dockerfile")):
        lanes.append(("ship", "modules/ship.md",
                      "read the headers/CSP/cache rules and the CI triggers"))
    if len(files) > 40:
        lanes.append(("audit", "modules/audit.md",
                      "lane by lane, reachability graph first, verify every finding"))
    if any(n in names for n in ("schema.sql", "migrations")) or counts.get("SQL"):
        lanes.append(("data", "modules/data.md", "grain, joins, money types"))
    if not lanes:
        lanes.append(("coding", "modules/coding.md", "read the tests before the code"))

    print("Load")
    for lane, mod, first in lanes:
        print(f"  {lane:<7} {mod}")
        print(f"          first step: {first}")
    print()

    # ---- tooling that is missing ----------------------------------------
    missing = []
    deps = {}
    if isinstance(pkg, dict):
        for key in ("dependencies", "devDependencies"):
            deps.update(pkg.get(key) or {})
    # A browser check is not always a config file: a repository can drive
    # Chromium over raw CDP with only `ws` installed, which is how one real
    # site does it. Look at the dependencies and at what the scripts import.
    script_text = "\n".join(read(f, 60_000) for f in files
                             if f.endswith((".js", ".mjs", ".ts", ".py")))
    has_axe = any("axe" in n.lower() for n in names) or "axe-core" in deps \
        or "axe" in script_text.lower()
    has_browser = any(k in deps for k in ("puppeteer", "puppeteer-core", "playwright", "playwright-core")) \
        or any(n in names for n in ("playwright.config.js", "playwright.config.ts")) \
        or re.search(r"puppeteer|playwright|Page\.navigate|Runtime\.evaluate", script_text) is not None
    if is_web and not has_axe:
        missing.append("no accessibility audit (axe-core) — nothing checks contrast or labels")
    if is_web and not has_browser:
        missing.append("no browser check — layout and console errors are untested")
    if not checks:
        missing.append("no test or check script")
    if is_web and not any(n in names for n in ("_headers", "vercel.json", "netlify.toml")):
        missing.append("no host config — cache and security headers are whatever the host defaults to")

    print("Missing")
    for m in missing:
        print(f"  · {m}")
    if not missing:
        print("  nothing obvious")
    print()

    return 0 if (counts or entries) else 1


if __name__ == "__main__":
    sys.exit(main())
