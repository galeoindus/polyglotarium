"""Checks that the repository is coherent: registry, packs, modules and the site build.

Run with:  python3 -m unittest discover -s tests
"""

import json
import os
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return json.load(fh)


class RegistryTest(unittest.TestCase):
    def setUp(self):
        self.registry = load("data", "language-registry.json")
        self.arch = load("data", "language-pack-architecture.json")

    def test_every_registered_language_has_a_pack(self):
        for lang in self.registry["languages"]:
            pack = os.path.join(ROOT, "packs", lang["code"], "pack.json")
            self.assertTrue(os.path.exists(pack), f"missing pack for {lang['code']}")

    def test_every_pack_is_registered(self):
        codes = {l["code"] for l in self.registry["languages"]}
        for name in os.listdir(os.path.join(ROOT, "packs")):
            if name.startswith("_") or not os.path.isdir(os.path.join(ROOT, "packs", name)):
                continue
            self.assertIn(name, codes, f"pack {name} is not in the registry")

    def test_coverage_ledgers_match_the_architecture(self):
        keys = {m["key"] for m in self.arch["modules"]}
        for lang in self.registry["languages"]:
            cov = load("packs", lang["code"], "coverage.json")
            listed = {m["key"] for m in cov["modules"]}
            self.assertEqual(listed, keys, f"{lang['code']}: coverage ledger disagrees with the module architecture")
            self.assertEqual(cov["modules_total"], len(cov["modules"]))

    def test_module_records_exist_for_every_module(self):
        for lang in self.registry["languages"]:
            for mod in self.arch["modules"]:
                path = os.path.join(ROOT, "packs", lang["code"], mod["category"], mod["name"], "index.json")
                self.assertTrue(os.path.exists(path), f"missing {mod['key']} for {lang['code']}")

    def test_no_translation_artefacts_remain(self):
        self.assertFalse(os.path.exists(os.path.join(ROOT, "polyglot")))
        self.assertFalse(os.path.exists(os.path.join(ROOT, "packs", "hi", "translation")))
        for lang in self.registry["languages"]:
            pack = load("packs", lang["code"], "pack.json")
            self.assertNotIn("translation_enabled", pack)
            cov = load("packs", lang["code"], "coverage.json")
            self.assertNotIn("translation_enabled", cov)
        self.assertNotIn("translation_ready_languages", load("data", "language-packs.index.json"))


class BuildTest(unittest.TestCase):
    def test_site_builds(self):
        out = subprocess.run(["python3", os.path.join(ROOT, "tools", "build_library_site.py")],
                             capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(out.returncode, 0, out.stderr)
        dist = os.path.join(ROOT, "dist")
        self.assertTrue(os.path.exists(os.path.join(dist, "index.html")))
        registry = load("data", "language-registry.json")
        for lang in registry["languages"]:
            self.assertTrue(os.path.exists(os.path.join(dist, "languages", f"{lang['code']}.html")))
        arch = load("data", "language-pack-architecture.json")
        self.assertEqual(len(os.listdir(os.path.join(dist, "modules"))) - 1, len(arch["modules"]))


if __name__ == "__main__":
    unittest.main()
