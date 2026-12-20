"""End-to-end translation, both directions."""

import unittest

from polyglot import Translator
from polyglot.script import is_devanagari

T = Translator()


def hi(sentence: str, **kw) -> str:
    return T.translate(sentence, src="en", tgt="hi", **kw).text


def en(sentence: str, **kw) -> str:
    return T.translate(sentence, src="hi", tgt="en", **kw).text


class DetectionTests(unittest.TestCase):
    def test_detect(self):
        self.assertEqual(T.detect("यह एक किताब है।"), "hi")
        self.assertEqual(T.detect("This is a book."), "en")

    def test_auto_direction(self):
        self.assertEqual(T.translate("I am a teacher.").tgt, "hi")
        self.assertEqual(T.translate("मैं शिक्षक हूँ।").tgt, "en")


class EnglishToHindiTests(unittest.TestCase):
    def check(self, source: str, expected: str, **kw) -> None:
        self.assertEqual(hi(source, **kw), expected, source)

    def test_copula(self):
        self.check("I am a teacher.", "मैं एक शिक्षक हूँ।")
        self.check("She is a doctor.", "वह एक डॉक्टर है।")
        self.check("He is not a doctor.", "वह एक डॉक्टर नहीं है।")
        self.check("This is my house.", "यह मेरा घर है।")

    def test_present_simple(self):
        self.check("She reads a book.", "वह एक किताब पढ़ती है।")
        self.check("The boy runs quickly.", "लड़का जल्दी दौड़ता है।")
        self.check("My mother cooks food.", "मेरी माँ खाना पकाती है।")

    def test_past(self):
        self.check("They went to Delhi.", "वे दिल्ली गए।")
        self.check("I ate rice.", "मैंने चावल खाया।")
        self.check("He gave me a pen.", "उसने मुझे एक कलम दी।")
        self.check("We saw three birds.", "हमने 3 पक्षी देखे।")

    def test_future(self):
        self.check("We will go tomorrow.", "हम कल जाएँगे।")
        self.check("She will come tomorrow.", "वह कल आएगी।")

    def test_continuous(self):
        self.check("I am reading a book.", "मैं एक किताब पढ़ रहा हूँ।")
        self.check("She is reading a book.", "वह एक किताब पढ़ रही है।")

    def test_perfect(self):
        self.check("We have finished the work.", "हमने काम ख़त्म किया है।")

    def test_patterns(self):
        self.check("I like tea.", "मुझे चाय पसंद है।")
        self.check("I do not like tea.", "मुझे चाय पसंद नहीं है।")
        self.check("I want water.", "मुझे पानी चाहिए।")
        self.check("I have two brothers.", "मेरे पास 2 भाई हैं।")
        self.check("Do you have a pen?", "आपके पास एक कलम है?")

    def test_questions(self):
        self.check("Where are you?", "कहाँ आप हैं?")
        self.check("What is your name?", "आपका नाम क्या है?")

    def test_imperative(self):
        self.check("Please give me water.", "मुझे पानी दो।")

    def test_modal(self):
        self.check("I can read Hindi.", "मैं हिन्दी पढ़ सकता हूँ।")

    def test_gender_flag(self):
        self.assertEqual(hi("I am reading a book.", gender="f"),
                         "मैं एक किताब पढ़ रही हूँ।")

    def test_output_is_devanagari(self):
        for sentence in ("I am a teacher.", "She reads a book.", "They went to Delhi."):
            self.assertTrue(is_devanagari(hi(sentence)))

    def test_unknown_word_is_reported(self):
        result = T.translate("I use Kubernetes.", src="en", tgt="hi")
        self.assertIn("kubernetes", result.unknowns)
        self.assertTrue(is_devanagari(result.text))


class HindiToEnglishTests(unittest.TestCase):
    def check(self, source: str, expected: str) -> None:
        self.assertEqual(en(source), expected, source)

    def test_copula(self):
        self.check("मैं एक शिक्षक हूँ।", "I am a teacher.")
        self.check("यह मेरा घर है।", "This is my house.")

    def test_present(self):
        self.check("वह किताब पढ़ती है।", "She reads the book.")
        self.check("सूरज पूर्व में उगता है।", "The sun rises in the east.")

    def test_past(self):
        self.check("उसने मुझे एक कलम दी।", "He gave me a pen.")
        self.check("वे दिल्ली गए।", "They went to Delhi.")

    def test_future(self):
        self.check("हम कल जाएँगे।", "We will go tomorrow.")

    def test_patterns(self):
        self.check("मुझे चाय पसंद है।", "I like tea.")
        self.check("मैंने काम किया है।", "I have done the work.")

    def test_question(self):
        self.check("आप कैसे हैं?", "How are you?")

    def test_progressive(self):
        self.check("बच्चे बगीचे में खेल रहे हैं।", "Children are playing in gardens.")


class RoundTripTests(unittest.TestCase):
    def test_round_trip_keeps_the_clause(self):
        for sentence in ("I am a teacher.", "She reads a book.",
                         "They went to Delhi.", "I do not like tea."):
            hindi = hi(sentence)
            back = en(hindi)
            self.assertTrue(back.endswith("."), f"{sentence} → {hindi} → {back}")
            self.assertGreater(len(back.split()), 2)


class PhraseTests(unittest.TestCase):
    def test_phrase_memory(self):
        self.assertEqual(hi("thank you").rstrip("।"), "धन्यवाद")
        self.assertEqual(hi("how are you"), "आप कैसे हैं?")

    def test_roman_output(self):
        result = T.translate("I am a teacher.", roman=True)
        self.assertTrue(result.roman)
        self.assertIn("mai", result.roman)


if __name__ == "__main__":
    unittest.main()
