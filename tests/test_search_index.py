import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import search_index


class SearchIndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = search_index.build_index(ROOT)

    def test_records_have_contract_fields(self):
        self.assertTrue(self.records)
        required = {"id", "t", "d", "href", "k", "x", "h", "s", "tags"}
        for record in self.records:
            self.assertTrue(required.issubset(record))
            self.assertTrue(record["t"].strip())
            self.assertTrue(record["href"].startswith("/"))
            self.assertTrue(record["x"].strip())
        ids = [record["id"] for record in self.records]
        self.assertEqual(len(ids), len(set(ids)))

    def test_language_full_text_is_indexed(self):
        hits = [r for r in self.records if r["k"] == "lang" and "ownership" in r["x"].lower() and "rust" in r["t"].lower()]
        self.assertTrue(hits)
        self.assertTrue(any(r["href"].startswith("/languages/rust.html#") for r in hits))

    def test_playbook_full_text_is_indexed(self):
        hits = [r for r in self.records if r["k"] == "pb" and "rotate first" in r["x"].lower()]
        self.assertTrue(hits)

    def test_sutra_rules_are_individual_records(self):
        rules = [r for r in self.records if r["k"] == "rule"]
        self.assertGreaterEqual(len(rules), 90)
        self.assertTrue(all("#" in r["href"] for r in rules))

    def test_ids_are_stable_by_content_and_sort_order(self):
        again = search_index.build_index(ROOT)
        self.assertEqual(self.records, again)
        pairs = [(r["k"], r["t"], r["href"]) for r in self.records]
        self.assertEqual(pairs, sorted(pairs, key=lambda x: (x[0], x[1].casefold(), x[2])))

    def test_technical_identifiers_are_preserved(self):
        self.assertIn("api_key", search_index.plain_text("Use `api_key` from `Vec<T>`, not a magic value."))
        self.assertIn("Vec<T>", search_index.plain_text("Use `api_key` from `Vec<T>`, not a magic value."))

    def test_no_generated_output_is_indexed(self):
        self.assertFalse(any(r["s"].startswith("dist/") for r in self.records))


if __name__ == "__main__":
    unittest.main()
