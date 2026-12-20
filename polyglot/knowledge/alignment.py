"""Concept-based interlingua: language packs meet through shared senses, not word order."""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

DEFAULT_SEED = Path(__file__).resolve().parents[2] / "data" / "concept-bridge.seed.json"


def normalize_lemma(value: str) -> str:
    return " ".join(str(value).casefold().strip().split())


class ConceptGraph:
    """In-memory index of language-specific lexicalizations linked to concepts.

    Concept IDs are project-stable. Wikidata QIDs / Wikidata Lexeme IDs are
    optional external anchors, never assumed to be interchangeable with a word.
    """

    def __init__(self, rows: list[dict[str, Any]] | None = None):
        self.by_concept: dict[str, list[dict[str, Any]]] = defaultdict(list)
        self.by_language_lemma: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for row in rows or []:
            self.add(row)

    @classmethod
    def from_json(cls, path: str | Path = DEFAULT_SEED) -> "ConceptGraph":
        with Path(path).open("r", encoding="utf-8") as stream:
            payload = json.load(stream)
        return cls(payload.get("lexicalizations", []))

    def add(self, row: dict[str, Any]) -> None:
        required = ("concept_id", "language", "lemma", "pos")
        missing = [key for key in required if not row.get(key)]
        if missing:
            raise ValueError(f"Lexicalization missing fields: {', '.join(missing)}")
        item = dict(row)
        item["language"] = str(item["language"]).lower().split("-")[0]
        item["lemma_norm"] = normalize_lemma(item["lemma"])
        item.setdefault("confidence", 1.0)
        item.setdefault("evidence", "project_seed")
        self.by_concept[item["concept_id"]].append(item)
        self.by_language_lemma[(item["language"], item["lemma_norm"])].append(item)

    def lookup(self, language: str, lemma: str) -> list[dict[str, Any]]:
        return list(self.by_language_lemma.get((language.lower().split("-")[0], normalize_lemma(lemma)), []))

    def translate_term(self, source: str, target: str, lemma: str) -> list[dict[str, Any]]:
        """Return target lexicalizations for every candidate sense of a source lemma."""
        candidates = self.lookup(source, lemma)
        results: list[dict[str, Any]] = []
        seen: set[tuple[str, str]] = set()
        for candidate in candidates:
            for target_item in self.by_concept.get(candidate["concept_id"], []):
                if target_item["language"] != target.lower().split("-")[0]:
                    continue
                key = (target_item["lemma_norm"], candidate["concept_id"])
                if key in seen:
                    continue
                seen.add(key)
                results.append({
                    "source": candidate,
                    "target": target_item,
                    "concept_id": candidate["concept_id"],
                    "confidence": min(float(candidate.get("confidence", 1)), float(target_item.get("confidence", 1))),
                })
        return sorted(results, key=lambda row: row["confidence"], reverse=True)

    def languages_for_concept(self, concept_id: str) -> list[str]:
        return sorted({row["language"] for row in self.by_concept.get(concept_id, [])})

    def concept_count(self) -> int:
        return len(self.by_concept)

    def lexicalization_count(self) -> int:
        return sum(len(items) for items in self.by_concept.values())
