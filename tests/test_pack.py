"""Checks the skill pack and the site build.

Run with:  python3 -m unittest discover -s tests
"""

import json
import os
import re
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "coding-master")


class PackTest(unittest.TestCase):
    def test_entry_points_exist(self):
        for name in ["SKILL.md", "README.md", "manifest.json"]:
            self.assertTrue(os.path.exists(os.path.join(SKILL, name)), name)

    def test_every_language_in_the_manifest_has_a_reference(self):
        manifest = json.load(open(os.path.join(SKILL, "manifest.json"), encoding="utf-8"))
        for lang in manifest["languages"]:
            path = os.path.join(SKILL, "references", "languages", f"{lang}.md")
            self.assertTrue(os.path.exists(path), f"missing reference for {lang}")

    def test_every_reference_opens_with_a_poster(self):
        base = os.path.join(SKILL, "references", "languages")
        for name in sorted(os.listdir(base)):
            if not name.endswith(".md") or name in ("00-language-index.md", "ALL-LANGUAGES.md"):
                continue
            with open(os.path.join(base, name), encoding="utf-8") as fh:
                text = fh.read()
            heads = re.findall(r"^##\s+(.+)$", text, re.M)
            self.assertTrue(heads, f"{name} has no sections")
            self.assertEqual(heads[0].strip().lower(), "poster", f"{name} does not open with a poster")
            rows = [l for l in text.splitlines() if l.strip().startswith("|")]
            self.assertGreaterEqual(len(rows), 10, f"{name} poster table looks empty")
            self.assertGreaterEqual(len(heads), 11, f"{name} is missing sections")

    def test_playbooks_are_present(self):
        base = os.path.join(SKILL, "references", "core")
        self.assertGreaterEqual(len([f for f in os.listdir(base) if f.endswith(".md")]), 14)

    def test_sutra_rules_parse_and_every_rule_has_a_fix(self):
        base = os.path.join(SKILL, "language", "sutra", "rules")
        total = 0
        for name in sorted(os.listdir(base)):
            if not name.endswith(".sutra"):
                continue
            text = open(os.path.join(base, name), encoding="utf-8").read()
            for block in re.finditer(r"rule\s+([A-Za-z0-9_]+)\s*\{(.*?)\n\}", text, re.S):
                total += 1
                self.assertIn("fix ", block.group(2), f"{name}:{block.group(1)} has no fix")
        self.assertEqual(total, 89)

    def test_no_natural_language_packs_remain(self):
        for name in ["packs", "data", "polyglot", "migrations"]:
            self.assertFalse(os.path.exists(os.path.join(ROOT, name)), name)


class BuildTest(unittest.TestCase):
    def test_site_builds(self):
        out = subprocess.run(["python3", os.path.join(ROOT, "tools", "build_site.py")],
                             capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(out.returncode, 0, out.stderr)
        dist = os.path.join(ROOT, "dist")
        manifest = json.load(open(os.path.join(SKILL, "manifest.json"), encoding="utf-8"))
        for lang in manifest["languages"]:
            self.assertTrue(os.path.exists(os.path.join(dist, "languages", f"{lang}.html")), lang)
        for page in ["index.html", "sutra/index.html", "tools/index.html", "evals/index.html",
                     "docs/skill.html", "docs/roadmap.html", "agent-rules.html",
                     "manifest.webmanifest", "sw.js", "assets/icon-192.png",
                     "playbooks/debugging-playbook.html"]:
            self.assertTrue(os.path.exists(os.path.join(dist, page)), page)
