"""Transliteration between Devanagari and Latin schemes."""

import unittest
from pathlib import Path

from polyglot import transliterate
from polyglot.script import Inventory

PACK = Path(__file__).resolve().parent.parent / "packs" / "hi"
INV = Inventory.load(PACK / "script" / "devanagari.json")


class IastTests(unittest.TestCase):
    def test_words(self):
        cases = {
            "किताब": "kitāb",
            "कमरा": "kamarā",
            "हिन्दी": "hindī",
            "नमस्ते": "namaste",
            "पानी": "pānī",
            "शहर": "śahar",
            "मैं": "maiṃ",
            "क्षेत्र": "kṣetra",
            "दुःख": "duḥkh",
        }
        for deva, iast in cases.items():
            self.assertEqual(transliterate.to_iast(deva), iast, deva)

    def test_schwa_can_be_kept(self):
        self.assertEqual(transliterate.to_iast("किताब", drop_final_schwa=False), "kitāba")

    def test_roundtrip(self):
        for word in ("किताब", "हिन्दी", "नमस्ते", "पानी", "राजा", "सड़क", "फ़ोन"):
            roman = transliterate.to_iast(word)
            back = transliterate.from_iast(roman)
            self.assertEqual(back, word, f"{word} → {roman} → {back}")

    def test_itrans(self):
        self.assertEqual(transliterate.to_itrans("किताब"), "kitAb")
        self.assertEqual(transliterate.to_itrans("हिन्दी"), "hindI")

    def test_tables_match_inventory(self):
        self.assertEqual(transliterate.check_against_inventory(INV), [])

    def test_iso(self):
        self.assertEqual(transliterate.to_iso15919("कृष्ण"), "kr̥ṣṇa")


class EnglishToDevanagariTests(unittest.TestCase):
    def test_known_shapes(self):
        self.assertEqual(transliterate.english_to_devanagari("station"), "स्टेशन")
        self.assertEqual(transliterate.english_to_devanagari("phone"), "फ़ोन")

    def test_output_is_devanagari(self):
        from polyglot.script import is_devanagari
        for word in ("computer", "hospital", "internet", "mobile"):
            out = transliterate.english_to_devanagari(word)
            self.assertTrue(is_devanagari(out), word)
            self.assertGreaterEqual(len(out), 2)


if __name__ == "__main__":
    unittest.main()
