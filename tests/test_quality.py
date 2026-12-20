"""The quality harness, run against this repository's real corpus."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from polyglot.evaluation.rubric import DIMENSIONS, score_case

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "data" / "evaluation"


class RubricTests(unittest.TestCase):
    def test_six_dimensions(self):
        self.assertEqual(len(DIMENSIONS), 6)

    def test_a_perfect_pair_scores_top(self):
        # a Hindi target must be Devanagari, so the perfect pair is a Hindi one
        known = ["वह", "एक", "किताब", "पढ़ती", "है"]
        row = score_case(source="She reads a book.", expected="वह एक किताब पढ़ती है।",
                         hypothesis="वह एक किताब पढ़ती है।", known_tokens=known,
                         script="devanagari")
        self.assertEqual(row.failed, ())
        self.assertEqual(row.percent, 100.0)

    def test_an_empty_output_scores_bottom(self):
        row = score_case(source="She reads a book.", expected="She reads a book.",
                         hypothesis="")
        self.assertLessEqual(row.total, 6)

    def test_a_missing_hypothesis_is_a_failure_not_a_crash(self):
        row = score_case(source="She reads a book.", expected="She reads a book.",
                         hypothesis=None)
        self.assertEqual(row.total, 0)

    def test_every_score_carries_evidence(self):
        row = score_case(source="She reads a book.", expected="वह एक किताब पढ़ती है।",
                         hypothesis="वह एक किताब पढ़ती है।",
                         known_tokens=["वह", "एक", "किताब", "पढ़ती", "है"])
        self.assertEqual(len(row.dimensions), 6)
        for name, dim in row.dimensions.items():
            self.assertTrue(dim.evidence, name)


class HarnessTests(unittest.TestCase):
    def test_the_corpus_is_where_the_harness_looks(self):
        corpus = json.loads((ROOT / "tests" / "data" / "narrative-corpus.json").read_text(encoding="utf-8"))
        self.assertEqual(len(corpus["en_hi"]), 45)
        self.assertEqual(len(corpus["hi_en"]), 45)

    def test_results_directory_is_creatable(self):
        RESULTS.mkdir(parents=True, exist_ok=True)
        self.assertTrue(RESULTS.is_dir())


if __name__ == "__main__":
    unittest.main()
