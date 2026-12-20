"""The built page and the pack scaffolder."""

import json
import re
import shutil
import unittest
from pathlib import Path

from polyglot.pack import PACK_ROOT, Pack

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
BUNDLE = ROOT / "site" / "bundle.json"


class BuiltSiteTests(unittest.TestCase):
    def test_index_exists(self):
        self.assertTrue(INDEX.exists(), "index.html must exist at the repository root — "
                                        "that is what a Pages deployment serves")

    def test_no_placeholders_left(self):
        html = INDEX.read_text(encoding="utf-8")
        self.assertNotIn("/*__", html)

    def test_data_is_inlined(self):
        html = INDEX.read_text(encoding="utf-8")
        self.assertIn("window.PACK_DATA", html)
        self.assertIn("Polyglot.Translator", html)
        self.assertNotIn('src="http', html)
        self.assertNotIn("fetch(", html)

    def test_inlined_data_parses_and_matches_the_pack(self):
        html = INDEX.read_text(encoding="utf-8")
        match = re.search(r"window\.PACK_DATA\s*=\s*(\{.*?\});</script>", html, re.S)
        self.assertIsNotNone(match)
        data = json.loads(match.group(1).replace("<\\/", "</"))
        self.assertEqual(len(data["enHi"]["entries"]), len(Pack.load("hi").lexicon.entries))
        self.assertEqual(len(data["idioms"]["idioms"]), 80)
        self.assertGreaterEqual(len(data["devanagari"]["consonants"]), 33)

    def test_bundle_matches_index(self):
        self.assertTrue(BUNDLE.exists())
        bundle = json.loads(BUNDLE.read_text(encoding="utf-8"))
        self.assertIn("devanagari", bundle)
        self.assertIn("enHi", bundle)


class ScaffoldTests(unittest.TestCase):
    CODE = "zz"

    def tearDown(self):
        target = PACK_ROOT / self.CODE
        if target.exists():
            shutil.rmtree(target)

    def test_scaffold_creates_the_structure(self):
        target = Pack.scaffold(self.CODE, "Testish", "टेस्टिश")
        self.assertTrue((target / "pack.json").exists())
        for rel in ("script/devanagari.json", f"lexicon/en-{self.CODE}.json",
                    f"lexicon/{self.CODE}-en.json", "lexicon/phrases.json",
                    "lexicon/proper-nouns.json", "lexicon/idioms.json",
                    "lexicon/meanings.json", "grammar/pronouns.json", "grammar/rules.json"):
            self.assertTrue((target / rel).exists(), rel)

    def test_scaffold_reuses_the_script_inventory(self):
        target = Pack.scaffold(self.CODE, "Testish", "टेस्टिश")
        inventory = json.loads((target / "script" / "devanagari.json").read_text(encoding="utf-8"))
        self.assertEqual(len(inventory["consonants"]), 33)

    def test_scaffolded_pack_loads_and_is_a_template(self):
        Pack.scaffold(self.CODE, "Testish", "टेस्टिश")
        pack = Pack.load(self.CODE)
        self.assertTrue(pack.is_template)
        self.assertEqual(pack.manifest["code"], self.CODE)

    def test_scaffold_refuses_to_overwrite(self):
        Pack.scaffold(self.CODE, "Testish", "टेस्टिश")
        with self.assertRaises(FileExistsError):
            Pack.scaffold(self.CODE, "Testish", "टेस्टिश")


if __name__ == "__main__":
    unittest.main()
