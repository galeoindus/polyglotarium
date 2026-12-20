"""The learning pipeline, exercised on a throwaway copy of the pack.

The tests never touch the live pack: every case works on a temporary copy, so a
failed promotion cannot pollute the repository.
"""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from polyglot.learning import Intake
from polyglot.packs import load_pack

REPO = Path(__file__).resolve().parents[1]
PROPOSAL = {"lemma": "ज़रीना", "pos": "noun", "concept": "noun:name",
            "translit": "zarīnā", "gloss_en": "a female name", "register": "neutral"}


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="polyglot-learn-"))
        shutil.copytree(REPO / "packs" / "hi", self.tmp / "packs" / "hi")
        (self.tmp / "data").mkdir()
        shutil.copy(REPO / "data" / "concepts.json", self.tmp / "data" / "concepts.json")
        self.intake = Intake(root=self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_the_pipeline_reads_the_real_pack(self):
        pack = load_pack("hi", root=self.tmp)
        self.assertGreater(len(pack.entries), 500)
        self.assertEqual(pack.script, "Devanagari")

    def test_staging_never_writes_to_the_live_lexicon(self):
        before = len(load_pack("hi", root=self.tmp).entries)
        result = self.intake.stage("hi", "word", dict(PROPOSAL), rationale="test", submitted_by="test")
        self.assertTrue(getattr(result, "ok", False), getattr(result, "issues", None))
        self.assertEqual(len(load_pack("hi", root=self.tmp).entries), before)

    def test_a_staged_proposal_is_pending(self):
        self.intake.stage("hi", "word", dict(PROPOSAL), rationale="test", submitted_by="test")
        self.assertEqual(len(self.intake.pending("hi")), 1)

    def test_a_proposal_without_a_concept_is_refused(self):
        result = self.intake.stage("hi", "word",
                                   {"lemma": "कककक", "pos": "noun", "translit": "kakaka",
                                    "gloss_en": "nothing"}, rationale="bad", submitted_by="test")
        self.assertFalse(getattr(result, "ok", True))

    def test_promotion_writes_the_word_and_keeps_the_pack_valid(self):
        self.intake.stage("hi", "word", dict(PROPOSAL), rationale="test", submitted_by="test")
        self.intake.promote(by="test")
        self.assertIsNotNone(load_pack("hi", root=self.tmp).find_entry("ज़रीना", "noun"))


if __name__ == "__main__":
    unittest.main()
