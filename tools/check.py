#!/usr/bin/env python3
"""One command that checks the whole repository.

    python3 tools/check.py

Runs, in order:
  1. the test suite (pack integrity + site build)
  2. the site build
  3. the Sutra rule grammar
  4. a defect scan of this repository's own code, failing on a high-severity finding

Exit code 0 means every gate passed. The scan report is written to the GitHub job
summary when GITHUB_STEP_SUMMARY is set, and printed either way.
"""

from __future__ import annotations

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "coding-master")
RULES = os.path.join(SKILL, "language", "sutra", "rules")
PY = sys.executable or "python3"

SCAN_TARGETS = ["tools", "polyglotarium", ".github", "skills/coding-master/scripts"]


def run(args, capture=True):
    return subprocess.run(args, cwd=ROOT, capture_output=capture, text=True)


def step(name, args):
    print(f"\n== {name} ==")
    res = run(args)
    out = (res.stdout or "") + (res.stderr or "")
    print(out.rstrip()[:4000])
    print(f"-- {name}: {'ok' if res.returncode == 0 else 'FAILED'}")
    return res.returncode == 0


KEY_PATTERNS = [
    (r"AIza[0-9A-Za-z_\-]{30,}", "a Google API key"),
    (r"AKIA[0-9A-Z]{16}", "an AWS access key id"),
    (r"sk_live_[0-9A-Za-z]{16,}", "a Stripe live key"),
    (r"ghp_[0-9A-Za-z]{30,}", "a GitHub token"),
    (r"xox[baprs]-[0-9A-Za-z\-]{10,}", "a Slack token"),
    (r"-{5}BEGIN [A-Z ]*PRIVATE KEY-{5}", "a private key"),
]
KEY_EXTENSIONS = {".py", ".js", ".mjs", ".ts", ".sh", ".yml", ".yaml", ".json", ".toml", ".rb", ".go"}
KEY_SKIP_DIRS = {".git", "dist", "node_modules", "target", "__pycache__", ".poly"}


def check_key_literals() -> bool:
    """No provider-shaped key may sit in this tree.

    A public repository is scanned by GitHub, and a scanner cannot tell a test
    fixture from a real leak. Build such a value from parts instead.
    """
    import re as _re

    hits = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in KEY_SKIP_DIRS]
        for name in filenames:
            if os.path.splitext(name)[1] not in KEY_EXTENSIONS:
                continue
            path = os.path.join(dirpath, name)
            try:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
            except OSError:
                continue
            for pattern, label in KEY_PATTERNS:
                if _re.search(pattern, text):
                    hits.append(f"{os.path.relpath(path, ROOT)} looks like {label}")
    print("\n== key-shaped literals ==")
    if hits:
        for hit in hits:
            print(f"  {hit}")
        print("  split the value into parts so no scanner matches it")
        print("-- key-shaped literals: FAILED")
        return False
    print("-- key-shaped literals: ok")
    return True


def main() -> int:
    rules = [os.path.join(RULES, n) for n in sorted(os.listdir(RULES)) if n.endswith(".sutra")]
    ok = True

    ok &= check_key_literals()
    ok &= step("tests", [PY, "-m", "unittest", "discover", "-s", "tests"])
    ok &= step("language reference audit", [PY, os.path.join("tools", "audit_language_refs.py")])
    ok &= step("language bundle freshness", [PY, os.path.join(SKILL, "scripts", "py", "cm_bundle.py"), "--check"])
    ok &= step("site build", [PY, os.path.join("tools", "build_site.py")])
    ok &= step("static site QA", [PY, os.path.join("tools", "qa_site.py")])
    ok &= step("rule grammar", [PY, os.path.join(SKILL, "scripts", "py", "sutra.py"), *rules, "--check"])
    ok &= step("rule cases", [PY, os.path.join(SKILL, "scripts", "py", "sutra.py"), *rules,
                              "--test", os.path.join(SKILL, "language", "sutra", "tests", "cases.json")])

    import shutil as _shutil
    if _shutil.which("node"):
        ok &= step("browser engine", ["node", os.path.join("tools", "test-sutra.js")])

    print("\n== defect scan ==")
    scan_args = [PY, os.path.join(SKILL, "scripts", "py", "sutra.py"), *rules,
                 "--root", SCAN_TARGETS[0], "--fail-on", "high"]
    scan = run(scan_args)
    report = scan.stdout or ""
    print(report.rstrip()[:6000])
    if scan.stderr.strip():
        print(scan.stderr.strip()[:1000])
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        try:
            with open(summary, "a", encoding="utf-8") as fh:
                fh.write("## Defect scan\n\n" + (report or "_no findings_") + "\n")
        except OSError:
            pass
    high = "high=" in report and "high=0" not in report
    print(f"-- defect scan: {'FAILED (high severity findings)' if scan.returncode else 'ok'}")
    ok &= scan.returncode == 0

    print("\n" + ("all checks passed" if ok else "CHECKS FAILED"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
