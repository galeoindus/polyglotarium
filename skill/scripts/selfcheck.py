#!/usr/bin/env python3
"""Validate this skill's own structure and links.

  python3 scripts/selfcheck.py

Checks
  1. SKILL.md exists and has name + description front matter
  2. every file named in SKILL.md, core/ and modules/ exists
  3. every reference and module is reachable from the gate table
  4. every kb/ path mentioned in the skill resolves
  5. evals/agent-evals.json parses and every case has the required keys

Exit 0 when everything resolves, 1 otherwise.
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
problems = []


def fail(msg):
    problems.append(msg)


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def main():
    # 1. front matter
    skill = read("SKILL.md")
    if not skill.startswith("---"):
        fail("SKILL.md has no front matter")
    else:
        front = skill.split("---")[1]
        for key in ("name:", "description:"):
            if key not in front:
                fail("SKILL.md front matter missing {}".format(key))

    # 2 and 3. every linked file exists, and every module is routed
    corpus = skill + read("core/gate.md") + read("core/SKILL.md")
    for mod in sorted(os.listdir(os.path.join(ROOT, "modules"))):
        if mod.endswith(".md"):
            corpus += read("modules/" + mod)

    refs = set(re.findall(r"(?:references|modules|core|scripts|evals)/[A-Za-z0-9._-]+\.(?:md|py|json)", corpus))
    for rel in sorted(refs):
        if not os.path.exists(os.path.join(ROOT, rel)):
            fail("linked file missing: {}".format(rel))

    gate = read("core/gate.md")
    for mod in sorted(os.listdir(os.path.join(ROOT, "modules"))):
        if mod.endswith(".md") and mod not in gate:
            fail("module not routed in core/gate.md: {}".format(mod))

    # 4. kb paths
    for rel in sorted(set(re.findall(r"kb/[A-Za-z0-9._/-]+", corpus))):
        target = rel.rstrip("/")
        if "*" in target or "<" in target:
            continue
        here = os.path.join(ROOT, target)
        parent = os.path.join(os.path.dirname(ROOT), target[3:]) if target.startswith("kb/") else here
        if not (os.path.exists(here) or os.path.exists(parent)):
            fail("kb path missing: {}".format(target))

    # 5. evals
    try:
        ev = json.loads(read("evals/agent-evals.json"))
        for case in ev.get("cases", []):
            for key in ("id", "category", "risk", "user_input", "expected_behavior",
                        "prohibited_behavior", "acceptance_check"):
                if key not in case:
                    fail("eval {} missing {}".format(case.get("id", "?"), key))
        n = len(ev.get("cases", []))
    except Exception as e:
        fail("evals/agent-evals.json did not parse: {}".format(e))
        n = 0

    print("skill files: {} · references: {} · modules: {} · evals: {}".format(
        sum(len(f) for _, _, f in os.walk(ROOT)) ,
        len([f for f in os.listdir(os.path.join(ROOT, "references")) if f.endswith(".md")]),
        len([f for f in os.listdir(os.path.join(ROOT, "modules")) if f.endswith(".md")]),
        n))

    if problems:
        print("\nFAILED ({}):".format(len(problems)))
        for p in problems[:30]:
            print("  -", p)
        return 1
    print("\nOK: skill structure and links resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
