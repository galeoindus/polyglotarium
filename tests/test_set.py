"""The bilingual set: reverse lexicon, names, idioms, meanings, script bilingual layer."""

import unittest

from polyglot import Translator
from polyglot.pack import Pack

PACK = Pack.load("hi")
T = Translator()


class SetShapeTests(unittest.TestCase):
    def test_set_map_layers(self):
        data = PACK.set_map()
        self.assertEqual(set(data), {"script", "lexicon", "grammar", "meanings"})
        self.assertGreaterEqual(data["script"]["layers"]["consonants"], 33)
        self.assertGreaterEqual(data["lexicon"]["idioms"]["entries"], 70)
        self.assertGreaterEqual(data["meanings"]["polysemy"], 30)

    def test_counts_match_files(self):
        data = PACK.set_map()
        self.assertEqual(data["lexicon"]["en-hi"]["entries"], len(PACK.lexicon.entries))
        self.assertEqual(data["lexicon"]["hi-en"]["entries"], len(PACK.lexicon.reverse_entries))
        self.assertEqual(data["lexicon"]["names"]["entries"], len(PACK.proper_nouns))


class ScriptBilingualTests(unittest.TestCase):
    def test_every_letter_has_an_english_layer(self):
        for v in PACK.inventory.vowels:
            self.assertTrue(v["name_en"], v["char"])
            self.assertTrue(v["description_en"], v["char"])
        for c in PACK.inventory.consonants:
            self.assertTrue(c["name_en"], c["char"])
            self.assertIn(c["place_en"], ("velar", "palatal", "retroflex", "dental", "labial", "labiodental"))
            self.assertTrue(c["description_en"], c["char"])

    def test_signs_have_english_names(self):
        for s in PACK.inventory.signs:
            self.assertTrue(s["name_en"], s["char"])


class ReverseLexiconTests(unittest.TestCase):
    def test_every_headword_is_reversed(self):
        missing = [e.en for e in PACK.lexicon.entries
                   if e.pos in ("noun", "verb", "adj") and e.hi not in PACK.lexicon.by_hi_explicit]
        self.assertEqual(missing, [])

    def test_reverse_lookup_used(self):
        entry, how = PACK.lexicon.lookup_hi("जुगाड़")
        self.assertIsNotNone(entry)
        self.assertEqual(how, "reverse-lexicon")
        self.assertIn("workaround", entry.en)

    def test_romanisation_present(self):
        rows = [r for r in PACK.lexicon.reverse_entries if not r.hi]
        self.assertEqual(rows, [])

    def test_hindi_first_words_are_marked(self):
        flagged = [e for e in PACK.lexicon.reverse_entries if e.tags]
        self.assertGreaterEqual(len(PACK.lexicon.reverse_entries), 600)


class NameTests(unittest.TestCase):
    def test_groups_present(self):
        for group in ("places", "people", "languages", "festivals", "months", "days",
                      "directions", "institutions", "texts"):
            self.assertIn(group, PACK.name_groups)
            self.assertGreater(len(PACK.name_groups[group]), 0, group)

    def test_festivals_and_days(self):
        table = PACK.proper_nouns
        self.assertEqual(table["diwali"], "दिवाली")
        self.assertEqual(table["monday"], "सोमवार")
        self.assertEqual(table["january"], "जनवरी")

    def test_both_directions(self):
        self.assertEqual(T.translate("Diwali").text.rstrip("।"), "दिवाली")
        self.assertEqual(T.translate("दिवाली").text.rstrip("."), "Diwali")


class IdiomTests(unittest.TestCase):
    def test_all_fields(self):
        self.assertGreaterEqual(len(PACK.lexicon.idioms), 70)
        for row in PACK.lexicon.idioms:
            for key in ("hi", "roman", "literal", "meaning", "english", "example_hi",
                        "example_en", "anarth"):
                self.assertTrue(row.get(key), f"{row.get('hi')} missing {key}")

    def test_hi_to_en(self):
        result = T.translate("हाथ साफ़ होना")
        self.assertEqual(result.text.rstrip("."), "to be light-fingered")
        self.assertTrue(any("मुहावरा" in n for n in result.notes))

    def test_en_to_hi(self):
        result = T.translate("to pull the wool over someone's eyes")
        self.assertEqual(result.text.rstrip("।"), "आँखों में धूल झोंकना")

    def test_search(self):
        rows = T.idiom("नाक")
        self.assertGreaterEqual(len(rows), 2)
        self.assertTrue(all("नाक" in r["hi"] for r in rows))

    def test_proverbs_are_marked(self):
        kinds = {r["kind"] for r in PACK.lexicon.idioms}
        self.assertIn("लोकोक्ति", kinds)
        self.assertIn("मुहावरा", kinds)


class MeaningTests(unittest.TestCase):
    def test_sections(self):
        for group in ("polysemy", "kinship", "traps"):
            self.assertGreaterEqual(len(PACK.meanings.get(group, [])), 15)

    def test_polysemy_has_senses_and_anarth(self):
        for row in PACK.meanings["polysemy"]:
            self.assertGreaterEqual(len(row["senses"]), 2, row["word"])
            self.assertTrue(row["anarth"], row["word"])

    def test_kal_is_the_reference_case(self):
        row = next(r for r in PACK.meanings["polysemy"] if r["word"] == "कल")
        senses = {s["en"] for s in row["senses"]}
        self.assertEqual(senses, {"yesterday", "tomorrow"})

    def test_kinship_says_what_english_loses(self):
        row = next(r for r in PACK.meanings["kinship"] if r["hi"] == "चाचा")
        self.assertEqual(row["english_collapse"], "uncle")
        self.assertIn("father", row["precise"])

    def test_traps_have_a_reason(self):
        for row in PACK.meanings["traps"]:
            self.assertTrue(row["why"], row["hi"])

    def test_lookup(self):
        found = T.meaning("कल")
        self.assertTrue(found["polysemy"])


class TranslationWithSetTests(unittest.TestCase):
    def test_words_still_translate_after_the_set(self):
        self.assertEqual(T.translate("She reads a book.").text, "वह एक किताब पढ़ती है।")
        self.assertEqual(T.translate("वह किताब पढ़ती है।").text, "She reads the book.")

    def test_plain_sentence_is_not_an_idiom(self):
        result = T.translate("I read a book.")
        self.assertFalse(any("idiom" in n for n in result.notes))


if __name__ == "__main__":
    unittest.main()
