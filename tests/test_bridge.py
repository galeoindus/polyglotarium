"""The concept layer, the bridge and the language registry."""

import json
import unittest
from pathlib import Path

from polyglot.bridge import ConceptBridge

ROOT = Path(__file__).resolve().parent.parent
BRIDGE = ConceptBridge()


class ConceptTests(unittest.TestCase):
    def test_concepts_load(self):
        self.assertGreaterEqual(len(BRIDGE.concepts), 600)

    def test_every_concept_has_a_hindi_and_an_english_form(self):
        missing = [cid for cid in BRIDGE.concepts
                   if not (BRIDGE.by_concept.get(cid, {}).get("hi")
                           and BRIDGE.by_concept.get(cid, {}).get("en"))]
        self.assertEqual(missing, [])

    def test_concept_ids_are_stable(self):
        row = BRIDGE.concept("noun:book")
        self.assertIsNotNone(row)
        self.assertEqual(row["gloss"], "book")


class BridgeTests(unittest.TestCase):
    def test_hi_to_en(self):
        self.assertEqual(BRIDGE.translate("किताब", "hi", "en").text, "book")

    def test_en_to_hi(self):
        self.assertEqual(BRIDGE.translate("book", "en", "hi").text, "किताब")

    def test_inflected_hindi_resolves(self):
        self.assertEqual(BRIDGE.translate("किताबें", "hi", "en").text, "book")

    def test_coverage_and_unknowns(self):
        result = BRIDGE.translate("किताब zzz", "hi", "en")
        self.assertIn("zzz", result.unknown)
        self.assertLess(result.coverage, 1.0)

    def test_same_language_is_identity(self):
        self.assertEqual(BRIDGE.translate("किताब", "hi", "hi").text, "किताब")


class RegistryTests(unittest.TestCase):
    def test_registry_shape(self):
        data = json.loads((ROOT / "data" / "languages.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(data["languages"]), 25)
        for row in data["languages"]:
            for key in ("code", "name", "script", "family", "status", "direction"):
                self.assertIn(key, row)

    def test_statuses_are_known(self):
        data = json.loads((ROOT / "data" / "languages.json").read_text(encoding="utf-8"))
        for row in data["languages"]:
            self.assertIn(row["status"], ("complete", "template", "planned"))

    def test_english_pack_is_curated(self):
        manifest = json.loads((ROOT / "packs" / "en" / "pack.json").read_text(encoding="utf-8"))
        self.assertIn(manifest["status"], ("bridge", "partial_curated"))
        self.assertEqual(manifest["code"], "en")

    def test_bridge_reports_its_packs(self):
        status = BRIDGE.status()
        self.assertIn("hi", status["words"])
        self.assertIn("en", status["words"])


if __name__ == "__main__":
    unittest.main()
