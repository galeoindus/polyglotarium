"""The concept bridge: translate between any two packs that share concept ids.

Each pack's lexicon points at a concept id (`noun:book`, `verb:go`). Two
languages are therefore never compared word-to-word; they meet in the middle, at
the concept. That is what keeps the English pack and the Hindi pack from
disagreeing about what a word means, and it is what lets a third language join
without a new pairwise table.

What the bridge does and does not claim:

* it maps **words and short phrases** through concepts, with the source
  language's inflections stripped where the pack records them;
* it does **not** reorder syntax. For English ⇄ Hindi the sentence engines do
  that; for a pair with no syntax module the bridge returns a gloss and says so.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
PACKS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs")


@dataclass
class BridgeResult:
    text: str
    src: str
    tgt: str
    coverage: float
    unknown: list[str] = field(default_factory=list)
    note: str = ""

    def as_dict(self) -> dict:
        return {"text": self.text, "from": self.src, "to": self.tgt,
                "coverage": round(self.coverage, 3), "unknown": self.unknown,
                "note": self.note}


class ConceptBridge:
    """Word-level translation through the shared concept layer."""

    def __init__(self, data_dir: str = DATA, packs_dir: str = PACKS):
        self.concepts = {}
        concepts_path = os.path.join(data_dir, "concepts.json")
        if os.path.exists(concepts_path):
            for row in json.load(open(concepts_path, encoding="utf-8"))["concepts"]:
                self.concepts[row["id"]] = row
        self.by_concept: dict[str, dict[str, list[dict]]] = {}
        self.by_word: dict[str, dict[str, list[dict]]] = {}
        self.languages: list[dict] = []
        languages_path = os.path.join(data_dir, "languages.json")
        if os.path.exists(languages_path):
            self.languages = json.load(open(languages_path, encoding="utf-8"))["languages"]
        for row in self.languages:
            self._load_pack(row)

    # ---- loading -------------------------------------------------------
    def _load_pack(self, row: dict) -> None:
        code = row["code"]
        for rel in (f"{code}/lexicon/{code}-concepts.json",
                    f"{code}/lexicon/en-concepts.json" if code == "en" else None):
            if rel is None:
                continue
            path = os.path.join(PACKS, rel)
            if not os.path.exists(path):
                continue
            for entry in json.load(open(path, encoding="utf-8"))["entries"]:
                word = entry.get("hi") if code == "hi" else entry.get("en")
                if not word:
                    continue
                self.by_word.setdefault(code, {}).setdefault(word, []).append(entry)
                self.by_concept.setdefault(entry["concept"], {}).setdefault(code, []).append(entry)

    def available(self) -> dict[str, int]:
        """How many words each loaded pack contributes."""
        return {code: len(words) for code, words in self.by_word.items()}

    # ---- translation ---------------------------------------------------
    def translate(self, text: str, src: str, tgt: str) -> BridgeResult:
        if src == tgt:
            return BridgeResult(text, src, tgt, 1.0)
        words = [w for w in re.split(r"\s+", text.strip()) if w]
        out, unknown = [], []
        for word in words:
            hit = self._lookup(word, src, tgt)
            if hit is None:
                unknown.append(word)
                out.append(word)
            else:
                out.append(hit)
        covered = len(words) - len(unknown)
        note = ("word-level concept transfer; syntax is not reordered for this pair"
                if not self._has_syntax(src, tgt) else "word-level check")
        return BridgeResult(" ".join(out), src, tgt,
                            covered / max(len(words), 1), unknown, note)

    def _has_syntax(self, src: str, tgt: str) -> bool:
        return {src, tgt} == {"en", "hi"}

    def _lookup(self, word: str, src: str, tgt: str) -> str | None:
        clean = re.sub(r"[^\w\u0900-\u097F\u0600-\u06FF-]", "", word).lower()
        for candidate in self._candidates(clean):
            entries = self.by_word.get(src, {}).get(candidate)
            if not entries:
                continue
            for entry in entries:
                targets = self.by_concept.get(entry["concept"], {}).get(tgt)
                if targets:
                    return targets[0].get("hi") or targets[0].get("en")
        return None

    def _candidates(self, word: str) -> list[str]:
        """The word, then the stems a pack records inflections for."""
        out = [word]
        for suffix in ("ों", "ें", "े", "ी", "ा", "ियाँ", "s", "es", "ed", "ing"):
            if word.endswith(suffix) and len(word) > len(suffix) + 1:
                out.append(word[: -len(suffix)])
                out.append(word[: -len(suffix)] + "ा")
        return out

    # ---- lookup for the interface --------------------------------------
    def entry(self, word: str, language: str) -> dict | None:
        rows = self.by_word.get(language, {}).get(word.lower())
        return rows[0] if rows else None

    def concept(self, cid: str) -> dict | None:
        return self.concepts.get(cid)

    def languages_with_pack(self) -> list[dict]:
        return [row for row in self.languages if row.get("pack")]

    def status(self) -> dict:
        return {
            "languages": len(self.languages),
            "with_pack": len(self.languages_with_pack()),
            "concepts": len(self.concepts),
            "words": self.available(),
        }
