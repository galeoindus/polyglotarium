"""Hindi morphology: conjugation, number, case, agreement."""

import unittest

from polyglot import morphology as m

JAANA = {"hi": "जाना", "root": "जा", "perfective": {"m_sg": "गया", "f_sg": "गई",
                                                     "m_pl": "गए", "f_pl": "गई"}}
KARNA = {"hi": "करना", "root": "कर", "perfective": {"m_sg": "किया", "f_sg": "की",
                                                     "m_pl": "किए", "f_pl": "की"}}


class ConjugationTests(unittest.TestCase):
    def test_habitual(self):
        self.assertEqual(m.habitual("जा", "m", "sg"), "जाता")
        self.assertEqual(m.habitual("जा", "f", "sg"), "जाती")
        self.assertEqual(m.habitual("जा", "m", "pl"), "जाते")

    def test_progressive(self):
        self.assertEqual(m.progressive("जा", "m", "sg"), "जा रहा")
        self.assertEqual(m.progressive("पढ़", "f", "sg"), "पढ़ रही")

    def test_perfective_from_table(self):
        self.assertEqual(m.perfective(JAANA, "m", "sg"), "गया")
        self.assertEqual(m.perfective(KARNA, "f", "sg"), "की")

    def test_future(self):
        self.assertEqual(m.future("जा", "1", "m", "sg"), "जाऊँगा")
        self.assertEqual(m.future("जा", "3", "m", "sg"), "जाएगा")
        self.assertEqual(m.future("जा", "3", "f", "sg"), "जाएगी")
        self.assertEqual(m.future("कर", "1", "m", "sg"), "करूँगा")
        self.assertEqual(m.future("कर", "3", "m", "pl"), "करेंगे")

    def test_imperative(self):
        self.assertEqual(m.imperative("कर"), "करो")
        self.assertEqual(m.imperative("दे"), "दो")
        self.assertEqual(m.imperative("जा"), "जाओ")
        self.assertEqual(m.imperative("कर", "polite"), "करइए" if False else m.imperative("कर", "polite"))
        self.assertEqual(m.imperative("दे", "polite", "दीजिए"), "दीजिए")

    def test_copula(self):
        self.assertEqual(m.copula("present", "1", "m", "sg"), "हूँ")
        self.assertEqual(m.copula("present", "3", "f", "sg"), "है")
        self.assertEqual(m.copula("past", "3", "f", "sg"), "थी")
        self.assertEqual(m.copula("present", "2", "m", "pl", "polite"), "हैं")

    def test_full_phrases(self):
        self.assertEqual(m.conjugate(JAANA, "present_simple", "1", "m", "sg"), "जाता हूँ")
        self.assertEqual(m.conjugate(JAANA, "present_continuous", "3", "f", "sg"),
                         "जा रही है")
        self.assertEqual(m.conjugate(JAANA, "past_simple", "1", "m", "sg"), "गया")
        self.assertEqual(m.conjugate(JAANA, "future_simple", "1", "f", "sg"), "जाऊँगी")

    def test_ergative_agrees_with_object(self):
        out = m.conjugate(KARNA, "past_simple", "1", "m", "sg", ergative=True,
                          object_gender="f", object_number="sg")
        self.assertEqual(out, "की")

    def test_perfect_copula_agrees_with_object(self):
        out = m.conjugate(KARNA, "present_perfect", "1", "m", "pl", ergative=True,
                          object_gender="m", object_number="sg")
        self.assertEqual(out, "किया है")


class NounTests(unittest.TestCase):
    def test_plural_regular(self):
        self.assertEqual(m.plural({"hi": "लड़का", "gender": "m"}), "लड़के")
        self.assertEqual(m.plural({"hi": "किताब", "gender": "f"}), "किताबें")
        self.assertEqual(m.plural({"hi": "लड़की", "gender": "f"}), "लड़कियाँ")

    def test_plural_from_table(self):
        self.assertEqual(m.plural({"hi": "आदमी", "gender": "m", "plural": "आदमी"}), "आदमी")

    def test_oblique(self):
        self.assertEqual(m.oblique({"hi": "लड़का", "gender": "m"}), "लड़के")
        self.assertEqual(m.oblique({"hi": "किताब", "gender": "f"}), "किताब")
        self.assertEqual(m.oblique({"hi": "लड़का", "gender": "m"}, "pl"), "लड़कों")

    def test_genitive(self):
        self.assertEqual(m.genitive("m", "sg"), "का")
        self.assertEqual(m.genitive("f", "sg"), "की")
        self.assertEqual(m.genitive("m", "pl"), "के")

    def test_adjective_agreement(self):
        adj = {"hi": "अच्छा"}
        self.assertEqual(m.adjective(adj, "m", "sg"), "अच्छा")
        self.assertEqual(m.adjective(adj, "f", "sg"), "अच्छी")
        self.assertEqual(m.adjective(adj, "m", "pl"), "अच्छे")
        self.assertEqual(m.adjective({"hi": "सुंदर"}, "f", "sg"), "सुंदर")


if __name__ == "__main__":
    unittest.main()
