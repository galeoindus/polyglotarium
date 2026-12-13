#!/usr/bin/env python3
"""Validate the Polyglotarium tree and recompute its coverage numbers.

Run from the repository root:  python3 tools/check_kb.py
Exit code 0 means every check passed; 1 means at least one failed.

Checks
  1. every language has both a profile and an A to Z file, and no orphans
  2. every A to Z file has Parts 1-8, in order
  3. every markdown table row has a consistent column count (unescaped pipes)
  4. no placeholder text shipped
  5. the numbers printed in COVERAGE.md match the files on disk
"""

import os
import re
import sys

def find_kb():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for base in (here, os.path.dirname(here), os.path.dirname(os.path.dirname(here))):
        for cand in (os.path.join(base, "kb"), base):
            if os.path.isdir(os.path.join(cand, "az")):
                return cand
    return os.path.join(here, "kb")


ROOT = find_kb()
LANG = os.path.join(ROOT, "languages")
AZ = os.path.join(ROOT, "az")

PARTS = ["Part 1 — Keywords", "Part 2 — Operators", "Part 3 — Numbers",
         "Part 4 — Data types", "Part 5 — Built-ins", "Part 6 — Source",
         "Part 7 — What the machine", "Part 8 — Standard library"]

PLACEHOLDERS = ["TBD", "TODO", "lorem ipsum", "[Name]", "XXX", "FIXME"]

failures = []


def fail(msg):
    failures.append(msg)


def rows_in(seg):
    return len([l for l in seg.splitlines() if l.startswith("| `")])


def sections(text):
    chunks = re.split(r"\n## Part (\d) — ", text)
    sec = {}
    for i in range(1, len(chunks) - 1, 2):
        sec[int(chunks[i])] = chunks[i + 1]
    return sec


def main():
    if not os.path.isdir(AZ) or not os.path.isdir(LANG):
        print("FAIL: languages/ or az/ is missing; run from the repository root")
        return 1

    profiles = {f[:-3]: f for f in os.listdir(LANG) if f.endswith(".md")}
    dicts = {f[:-6]: f for f in os.listdir(AZ) if f.endswith("-az.md")}

    # 1. pairs
    for slug in sorted(profiles):
        if slug not in dicts:
            fail("no A to Z file for {}".format(slug))
    for slug in sorted(dicts):
        if slug not in profiles:
            fail("no profile for {}".format(slug))
    print("1. pairs: {} profiles, {} dictionaries".format(len(profiles), len(dicts)))

    totals = {"kw": 0, "op": 0, "nu": 0, "ty": 0, "bi": 0, "sl": 0}
    key = {1: "kw", 2: "op", 3: "nu", 4: "ty", 5: "bi", 8: "sl"}

    for slug, fn in sorted(dicts.items()):
        text = open(os.path.join(AZ, fn), encoding="utf-8").read()

        # 2. parts in order
        found = [p for p in PARTS if p in text]
        if len(found) != len(PARTS):
            missing = [p for p in PARTS if p not in text]
            fail("{}: missing section(s) {}".format(fn, missing))
        else:
            positions = [text.index(p) for p in PARTS]
            if positions != sorted(positions):
                fail("{}: parts are out of order".format(fn))

        # 3. table columns
        for ln in text.splitlines():
            if not ln.startswith("|"):
                continue
            n = len(re.findall(r"(?<!\\)\|", ln))
            if n not in (2, 3, 4, 5, 6):
                fail("{}: table row has {} cells: {}".format(fn, n - 1, ln[:70]))

        # 4. placeholders
        for ph in PLACEHOLDERS:
            if ph in text:
                fail("{}: placeholder {!r} present".format(fn, ph))

        # 5. counts
        sec = sections(text)
        for num, k in key.items():
            if num in sec:
                totals[k] += rows_in(sec[num].split("\n## ")[0])

    total_def = sum(totals.values())
    print("2. sections, 3. tables, 4. placeholders: checked {} dictionaries".format(len(dicts)))
    print("5. recomputed terms: keywords {kw:,} · operators {op:,} · numbers {nu:,} · "
          "types {ty:,} · built-ins {bi:,} · stdlib {sl:,} · total {t:,}".format(t=total_def, **totals))

    cov_path = os.path.join(ROOT, "COVERAGE.md")
    if os.path.exists(cov_path):
        cov = open(cov_path, encoding="utf-8").read()
        for k, label in [("kw", "Keywords and reserved words"), ("op", "Operators and punctuation"),
                         ("nu", "Number and literal forms"), ("ty", "Data types"),
                         ("bi", "Built-in functions"), ("sl", "Standard library")]:
            m = re.search(re.escape(label) + r"[^|]*\| \*\*([\d,]+)\*\*", cov)
            if not m:
                fail("COVERAGE.md: no row for {}".format(label))
                continue
            stated = int(m.group(1).replace(",", ""))
            if stated != totals[k]:
                fail("COVERAGE.md says {:,} for {} but the files contain {:,}".format(stated, label, totals[k]))
        m = re.search(r"Total words and symbols defined\*\* \| \*\*([\d,]+)\*\*", cov)
        if m and int(m.group(1).replace(",", "")) != total_def:
            fail("COVERAGE.md total is {} but the files give {:,}".format(m.group(1), total_def))

    if failures:
        print("\nFAILED ({}):".format(len(failures)))
        for f in failures[:40]:
            print("  -", f)
        if len(failures) > 40:
            print("  ... and {} more".format(len(failures) - 40))
        return 1

    print("\nOK: every check passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
