import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

class MultilingualArchitectureTests(unittest.TestCase):
    def test_registry_has_29_unique_languages(self):
        data = json.loads((ROOT / "data/language-registry.json").read_text(encoding="utf-8"))
        codes = [x["code"] for x in data["languages"]]
        self.assertEqual(len(codes), 29)
        self.assertEqual(len(set(codes)), 29)

    def test_every_pack_has_all_29_module_records(self):
        architecture = json.loads((ROOT / "data/language-pack-architecture.json").read_text(encoding="utf-8"))
        self.assertEqual(len(architecture["modules"]), 29)
        for lang in json.loads((ROOT / "data/language-registry.json").read_text(encoding="utf-8"))["languages"]:
            pack = ROOT / "packs" / lang["code"]
            self.assertTrue((pack / "language-profile.json").exists())
            self.assertTrue((pack / "pack.json").exists())
            self.assertTrue((pack / "coverage.json").exists())
            self.assertTrue((pack / "sources/wikipedia-grammar.json").exists())
            manifest = json.loads((pack / "pack.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest.get("translation_enabled"), lang["code"] in ("en", "hi"))
            for module in architecture["modules"]:
                path = pack / module["category"] / module["name"] / "index.json"
                self.assertTrue(path.exists(), f"{lang['code']} missing {path.relative_to(pack)}")

    def test_only_en_hi_translation_pair_is_enabled(self):
        data = json.loads((ROOT / "data/language-registry.json").read_text(encoding="utf-8"))
        enabled = sorted(x["code"] for x in data["languages"] if x["translationEnabled"])
        self.assertEqual(enabled, ["en", "hi"])

    def test_sources_are_traceable(self):
        data = json.loads((ROOT / "data/wikipedia-grammar-notes.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data["languages"]), 29)
        for lang in data["languages"]:
            self.assertTrue(lang["sources"], lang["code"])
            self.assertTrue(all(s.get("url", "").startswith("https://") for s in lang["sources"]))
            self.assertIn("nativeArticleAudit", lang)
            self.assertIn("status", lang["nativeArticleAudit"])

if __name__ == "__main__":
    unittest.main()
