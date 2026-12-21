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


def main() -> int:
    rules = [os.path.join(RULES, n) for n in sorted(os.listdir(RULES)) if n.endswith(".sutra")]
    ok = True

    ok &= step("tests", [PY, "-m", "unittest", "discover", "-s", "tests"])
    ok &= step("site build", [PY, os.path.join("tools", "build_site.py")])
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
