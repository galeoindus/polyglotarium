"""Pack integrity: manifest, lexicon shape, pronoun tables, consistency."""

import unittest
from pathlib import Path

from polyglot.pack import PACK_ROOT, Pack

PACK = Pack.load("hi")


class ManifestTests(unittest.TestCase):
    def test_manifest_keys(self):
        for key in ("schema", "code", "name", "script", "script_file", "lexicon"):
            self.assertIn(key, PACK.manifest)

    def test_script_file_exists(self):
        self.assertTrue((PACK.path / PACK.manifest["script_file"]).exists())

    def test_validate_is_clean(self):
        self.assertEqual(PACK.validate(), [])

    def test_capabilities_are_declared(self):
        caps = PACK.manifest["capabilities"]
        self.assertIn("en-hi", caps["translate"])
        self.assertIn("hi-en", caps["translate"])


class LexiconTests(unittest.TestCase):
    def test_every_pos_present(self):
        by_pos = PACK.lexicon.stats()["by_pos"]
        for pos in ("noun", "verb", "adj", "adv", "num", "conj"):
            self.assertIn(pos, by_pos)

    def test_nouns_have_gender(self):
        for entry in PACK.lexicon.entries:
            if entry.pos == "noun":
                self.assertIn(entry.gender, ("m", "f"), entry.en)

    def test_verbs_have_paradigms(self):
        for entry in PACK.lexicon.entries:
            if entry.pos == "verb":
                self.assertTrue(entry.root, entry.en)
                for key in ("m_sg", "f_sg", "m_pl"):
                    self.assertIn(key, entry.perfective, entry.en)

    def test_verb_forms_indexed(self):
        self.assertGreater(len(PACK.lexicon.verb_forms), 1000)
        self.assertIsNotNone(PACK.lexicon.verb_form("पढ़ता हूँ"))
        self.assertIsNotNone(PACK.lexicon.verb_form("गया"))

    def test_lookup_with_inflection(self):
        entry, how = PACK.lexicon.lookup_en("reading")
        self.assertEqual(entry.en, "read")
        self.assertEqual(how, "gerund")

    def test_unknown_is_unknown(self):
        entry, how = PACK.lexicon.lookup_en("kubernetes")
        self.assertIsNone(entry)
        self.assertEqual(how, "unknown")

    def test_phrases_loaded(self):
        self.assertGreaterEqual(len(PACK.lexicon.phrases), 30)
        phrase, n = PACK.lexicon.match_phrase_en(["thank", "you"])
        self.assertEqual(phrase["hi"], "धन्यवाद")
        self.assertEqual(n, 2)


class PronounTests(unittest.TestCase):
    def test_all_cases_present(self):
        for row in PACK.pronouns:
            for key in ("dir", "obl", "dat", "erg", "gen_m_sg", "gen_f_sg"):
                self.assertIn(key, row["forms"], row["hi"])

    def test_pronoun_lookup_both_ways(self):
        self.assertEqual(PACK.pronouns_by_en()["i"]["hi"], "मैं")
        self.assertEqual(PACK.pronouns_by_hi()["मैं"]["person"], "1")

    def test_honorific_default(self):
        self.assertEqual(PACK.pronouns_by_en()["you"]["honorific"], "polite")


class PrepositionTests(unittest.TestCase):
    def test_common_prepositions(self):
        for prep in ("in", "on", "to", "from", "with", "for", "of"):
            self.assertIn(prep, PACK.prepositions)


class StatsTests(unittest.TestCase):
    def test_stats_shape(self):
        stats = PACK.stats()
        self.assertEqual(stats["pack"], "hi")
        self.assertGreater(stats["lexicon"]["entries"], 500)
        self.assertGreater(stats["script_counts"]["consonants"], 30)


if __name__ == "__main__":
    unittest.main()
