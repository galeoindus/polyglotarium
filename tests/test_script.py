"""Script inventory and akshara analysis."""

import unittest
from pathlib import Path

from polyglot.script import (
    Inventory, aksharas, describe, devanagari_ratio, from_devanagari_digits,
    is_devanagari, normalize, script_of, syllable_count, to_devanagari_digits,
)

PACK = Path(__file__).resolve().parent.parent / "packs" / "hi"
INV = Inventory.load(PACK / "script" / "devanagari.json")


class InventoryTests(unittest.TestCase):
    def test_counts(self):
        counts = INV.counts()
        self.assertEqual(counts["independent_vowels"], 15)
        self.assertEqual(counts["consonants"], 33)
        self.assertEqual(counts["matras"], 15)
        self.assertEqual(counts["numerals"], 10)
        self.assertGreaterEqual(counts["conjuncts"], 60)

    def test_declared_counts_match_files(self):
        self.assertEqual(INV.data["counts"], INV.counts())

    def test_vargas_are_complete(self):
        vargas = INV.vargas()
        for name in ("क वर्ग", "च वर्ग", "ट वर्ग", "त वर्ग", "प वर्ग"):
            self.assertIn(name, vargas)
            self.assertEqual(len(vargas[name]), 5, name)
        self.assertEqual(len(vargas["अंत्यस्थ"]), 4)
        self.assertEqual(len(vargas["ऊष्म"]), 4)

    def test_every_letter_has_an_example(self):
        for c in INV.consonants:
            self.assertTrue(c["example"], c["char"])
            self.assertTrue(c["meaning"], c["char"])

    def test_places_are_known(self):
        places = {c["place"] for c in INV.consonants}
        self.assertIn("कंठ्य (velar)", places)
        self.assertIn("ओष्ठ्य (labial)", places)


class NormaliseTests(unittest.TestCase):
    def test_nukta_is_decomposed(self):
        composed = "\u0958"          # क़ as a single code point
        self.assertEqual(normalize(composed), "\u0915\u093c")

    def test_zero_width_joiners_removed(self):
        self.assertEqual(normalize("क्‍ष"), "क्ष")

    def test_is_devanagari(self):
        self.assertTrue(is_devanagari("हिन्दी"))
        self.assertFalse(is_devanagari("Hindi"))

    def test_script_of(self):
        self.assertEqual(script_of("हिन्दी"), "devanagari")
        self.assertEqual(script_of("Hindi"), "latin")
        self.assertEqual(script_of("Hindi हिन्दी"), "mixed")

    def test_ratio(self):
        self.assertEqual(devanagari_ratio("हिन्दी"), 1.0)
        self.assertEqual(devanagari_ratio("abc"), 0.0)


class AksharaTests(unittest.TestCase):
    def test_split(self):
        units = [str(a) for a in aksharas("हिन्दी", INV)]
        self.assertEqual(units, ["हि", "न्दी"])

    def test_syllables(self):
        self.assertEqual(syllable_count("हिन्दी", INV), 2)
        self.assertEqual(syllable_count("कमरा", INV), 3)
        self.assertEqual(syllable_count("नमस्ते", INV), 3)
        self.assertEqual(syllable_count("क्षेत्र", INV), 2)

    def test_conjunct_is_one_akshara(self):
        units = aksharas("क्षेत्र", INV)
        self.assertEqual(len(units), 2)
        self.assertEqual(units[0].cluster, ["क", "ष"])

    def test_matra_attached(self):
        unit = aksharas("का", INV)[0]
        self.assertEqual(unit.matra, "ा")
        self.assertTrue(unit.has_vowel)

    def test_virama_final_has_no_vowel(self):
        units = aksharas("राम्", INV)
        self.assertFalse(units[-1].has_vowel)

    def test_describe_rows(self):
        rows = describe("किताब", INV)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["consonant"], "ka")
        self.assertEqual(rows[1]["place"], "दंत्य (dental)")


class DigitTests(unittest.TestCase):
    def test_roundtrip(self):
        self.assertEqual(to_devanagari_digits("2026"), "२०२६")
        self.assertEqual(from_devanagari_digits("२०२६"), "2026")

    def test_numeral_map(self):
        self.assertEqual(INV.numeral_map["५"], 5)


if __name__ == "__main__":
    unittest.main()
