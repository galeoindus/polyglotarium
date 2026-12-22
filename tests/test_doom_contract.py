"""Regression checks for Doom's local-only, source-grounded browser contract."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DoomContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = (ROOT / "tools" / "doom.js").read_text(encoding="utf-8")
        cls.builder = (ROOT / "tools" / "build_site.py").read_text(encoding="utf-8")
        styles = ROOT / "tools" / "styles"
        cls.css = "\n".join(
            path.read_text(encoding="utf-8") for path in sorted(styles.glob("*.css"))
        )

    def test_hindi_technical_terms_expand_to_local_search_terms(self):
        for term in ("भाषा", "कोड", "त्रुटि", "पायथन", "जावास्क्रिप्ट", "सुरक्षा"):
            self.assertIn(term, self.js)
        self.assertIn("function tokens(text)", self.js)

    def test_extractive_answer_has_sentence_level_source_links(self):
        self.assertIn("function extractAnswer(results, query)", self.js)
        self.assertIn("doom-extract", self.js)
        self.assertIn("results[entry.source].item.href", self.js)

    def test_browser_doom_uses_only_the_local_search_index(self):
        self.assertIn("fetch('../data/library.json')", self.js)
        self.assertNotIn("chat/completions", self.js)
        self.assertNotIn("api.openai.com", self.js)

    def test_interface_discloses_retrieval_not_generation(self):
        self.assertIn("extractive and source-linked", self.builder)
        self.assertIn("not a generative AI model", self.builder)
        self.assertIn("no model call", self.js)

    def test_extract_answer_has_responsive_presentation(self):
        self.assertIn(".doom-extract", self.css)
        self.assertIn("@media (max-width:560px){.doom-extract", self.css)

    def test_language_inventory_is_generated_and_linked(self):
        self.assertIn("def page_language_inventory(langs)", (ROOT / "tools" / "build_site.py").read_text(encoding="utf-8"))
        self.assertIn("docs/language-pack-inventory.html", (ROOT / "tools" / "build_site.py").read_text(encoding="utf-8"))
        self.assertIn("complete section-by-section language pack inventory", (ROOT / "tools" / "build_site.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
