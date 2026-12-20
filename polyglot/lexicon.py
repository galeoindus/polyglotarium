"""Lexicon loading and lookup for both directions.

A pack ships one lexicon file per direction pair. This module turns them into
lookup tables, generates every inflected verb form so the Hindi → English side
can recognise them, and exposes phrase matching for multi-word units.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from . import morphology as morph
from .tokenizer import lemma_candidates, lemma_en

POS_TAGS = {
    "noun", "verb", "adj", "adv", "pron", "postp", "conj", "det", "num",
    "interj", "modal", "neg", "wh", "phrase", "aux",
}


@dataclass
class Entry:
    en: str
    hi: str
    pos: str
    gender: str = "m"
    number: str = "sg"
    plural_hi: str = ""
    root: str = ""
    perfective: dict = field(default_factory=dict)
    transitivity: str = "transitive"
    person: str = "3"
    honorific: str = "neutral"
    declinable: bool = False
    tags: list[str] = field(default_factory=list)
    note: str = ""

    @classmethod
    def from_json(cls, row: dict) -> "Entry":
        return cls(
            en=row["en"],
            hi=row["hi"],
            pos=row.get("pos", "noun"),
            gender=row.get("gender", "m"),
            number=row.get("number", "sg"),
            plural_hi=row.get("plural", ""),
            root=row.get("root", ""),
            perfective=row.get("perfective", {}) or {},
            transitivity=row.get("transitivity", "transitive"),
            person=str(row.get("person", "3")),
            honorific=row.get("honorific", "neutral"),
            declinable=row.get("declinable", False),
            tags=row.get("tags", []),
            note=row.get("note", ""),
        )

    def as_noun(self) -> dict:
        return {
            "hi": self.hi,
            "gender": self.gender,
            "plural": self.plural_hi,
        }

    def as_verb(self) -> dict:
        return {
            "hi": self.hi,
            "root": self.root or self.hi,
            "perfective": self.perfective,
            "transitivity": self.transitivity,
            "en": self.en,
            "imperative_polite": self.tags[0] if self.tags and self.tags[0].startswith("imp:") else "",
        }

    def as_adj(self) -> dict:
        return {"hi": self.hi, "declinable": self.declinable or self.hi.endswith("ा")}


class Lexicon:
    def __init__(self, entries: list[Entry], phrases: list[dict] | None = None,
                 reverse: list[Entry] | None = None,
                 idioms: list[dict] | None = None):
        self.entries = entries
        self.phrases = phrases or []
        self.reverse_entries = reverse or []
        self.idioms = idioms or []
        self.by_en: dict[str, list[Entry]] = {}
        self.by_hi: dict[str, list[Entry]] = {}
        self.by_hi_explicit: dict[str, Entry] = {}
        self.verb_forms: dict[str, list[dict]] = {}
        self.by_root: dict[str, Entry] = {}
        for e in entries:
            self.by_en.setdefault(e.en.lower(), []).append(e)
            self.by_hi.setdefault(e.hi, []).append(e)
            if e.pos == "verb" and e.root:
                self.by_root.setdefault(e.root, e)
        for e in self.reverse_entries:
            self.by_hi_explicit.setdefault(e.hi, e)
        self._index_verbs()
        self._index_phrase_tables()

    # ---- construction --------------------------------------------------
    @classmethod
    def load(cls, pack_dir: str | Path, files: list[str], phrase_file: str | None = None,
             reverse_file: str | None = None, idiom_file: str | None = None) -> "Lexicon":
        pack_dir = Path(pack_dir)
        rows: list[dict] = []
        for rel in files:
            with open(pack_dir / rel, encoding="utf-8") as fh:
                data = json.load(fh)
            rows.extend(data.get("entries", []))
        phrases: list[dict] = []
        if phrase_file:
            path = pack_dir / phrase_file
            if path.exists():
                with open(path, encoding="utf-8") as fh:
                    phrases = json.load(fh).get("phrases", [])
        reverse: list[Entry] = []
        if reverse_file:
            path = pack_dir / reverse_file
            if path.exists():
                with open(path, encoding="utf-8") as fh:
                    reverse = [Entry.from_json(r) for r in json.load(fh).get("entries", [])]
        idioms: list[dict] = []
        if idiom_file:
            path = pack_dir / idiom_file
            if path.exists():
                with open(path, encoding="utf-8") as fh:
                    idioms = json.load(fh).get("idioms", [])
        return cls([Entry.from_json(r) for r in rows], phrases, reverse, idioms)

    def _index_verbs(self) -> None:
        for e in self.entries:
            if e.pos != "verb":
                continue
            verb = e.as_verb()
            for tense in morph.TENSES:
                if tense == "imperative":
                    # only the polite form is indexed: a bare root is too ambiguous
                    # to recognise on the way in (पढ़ is also a root, a stem and a word)
                    form = morph.conjugate(verb, tense, honorific="polite")
                    self._add_form(form, e, tense, "polite", "m", "sg")
                    continue
                for gender in morph.GENDERS:
                    for number in morph.NUMBERS:
                        for person in ("1", "2", "3"):
                            form = morph.conjugate(
                                verb, tense, person=person, gender=gender, number=number,
                                honorific="neutral",
                            )
                            self._add_form(form, e, tense, "", gender, number, person)

    def _add_form(self, form: str, entry: Entry, tense: str, level: str,
                  gender: str, number: str, person: str = "3") -> None:
        bucket = self.verb_forms.setdefault(form, [])
        row = {
            "entry": entry, "tense": tense, "level": level,
            "gender": gender, "number": number, "person": person,
        }
        if not any(b["entry"] is entry and b["tense"] == tense and b["gender"] == gender
                   and b["number"] == number and b["person"] == person and b["level"] == level
                   for b in bucket):
            bucket.append(row)

    def _index_phrase_tables(self) -> None:
        self.phrase_en: dict[tuple[str, ...], dict] = {}
        self.phrase_hi: dict[tuple[str, ...], dict] = {}
        for p in self.phrases:
            src = p.get("en", "")
            tgt = p.get("hi", "")
            if src:
                self.phrase_en[tuple(src.lower().split())] = p
            if tgt:
                self.phrase_hi[tuple(tgt.split())] = p

    # ---- lookup --------------------------------------------------------
    def lookup_en(self, word: str) -> tuple[Entry | None, str]:
        """Return the best English entry and how it was found."""
        w = word.lower()
        if w in self.by_en:
            return self._pick(self.by_en[w]), "exact"
        for lemma, tag in lemma_candidates(w):
            if lemma != w and lemma in self.by_en:
                return self._pick(self.by_en[lemma]), tag
        if w.endswith("ly") and w[:-2] in self.by_en:
            return self._pick(self.by_en[w[:-2]]), "adv"
        return None, "unknown"

    def verb_en(self, word: str) -> tuple[Entry | None, str]:
        """The verb reading of a word, even when a noun reading exists too."""
        w = word.lower()
        for e in self.by_en.get(w, []):
            if e.pos == "verb":
                return e, "exact"
        for lemma, tag in lemma_candidates(w):
            if lemma == w or tag in ("comparative", "superlative"):
                continue
            for e in self.by_en.get(lemma, []):
                if e.pos == "verb":
                    return e, tag
        return None, "unknown"

    def lookup_hi(self, word: str) -> tuple[Entry | None, str]:
        if word in self.by_hi_explicit:
            return self.by_hi_explicit[word], "reverse-lexicon"
        if word in self.by_hi:
            return self._pick(self.by_hi[word]), "exact"
        for cand in self._hi_candidates(word):
            if cand in self.by_hi:
                return self._pick(self.by_hi[cand]), "inflected"
        return None, "unknown"

    @staticmethod
    def _hi_candidates(word: str) -> list[str]:
        cands: list[str] = []
        for suffix in ("ियों", "ियाँ", "ों", "ें", "े", "ी", "ा", "ाएँ"):
            if word.endswith(suffix) and len(word) > len(suffix) + 1:
                cands.append(word[: -len(suffix)] + ("ा" if suffix in ("े", "ों") else ""))
                cands.append(word[: -len(suffix)])
        return cands

    def verb_form(self, form: str) -> dict | None:
        rows = self.verb_forms.get(form)
        return rows[0] if rows else None

    def verb_by_hi(self, infinitive: str) -> Entry | None:
        for e in self.by_hi.get(infinitive, []):
            if e.pos == "verb":
                return e
        return None

    def noun_by_hi(self, word: str) -> Entry | None:
        for e in self.by_hi.get(word, []):
            if e.pos == "noun":
                return e
        return None

    @staticmethod
    def _pick(options: list[Entry]) -> Entry:
        order = {"noun": 0, "verb": 1, "adj": 2, "adv": 3, "pron": 4}
        return sorted(options, key=lambda e: order.get(e.pos, 9))[0]

    # ---- phrase matching ----------------------------------------------
    def match_phrase_en(self, words: list[str]) -> tuple[dict | None, int]:
        for n in (5, 4, 3, 2):
            if len(words) >= n:
                key = tuple(w.lower() for w in words[:n])
                if key in self.phrase_en:
                    return self.phrase_en[key], n
        return None, 0

    def match_phrase_hi(self, words: list[str]) -> tuple[dict | None, int]:
        for n in (5, 4, 3, 2):
            if len(words) >= n:
                key = tuple(words[:n])
                if key in self.phrase_hi:
                    return self.phrase_hi[key], n
        return None, 0

    # ---- stats ---------------------------------------------------------
    def match_idiom(self, words: list[str], direction: str = "hi") -> tuple[dict | None, int]:
        """Longest idiom whose words open the sentence, in either direction."""
        key = "hi" if direction == "hi" else "english"
        for n in (9, 8, 7, 6, 5, 4, 3, 2):
            if len(words) < n:
                continue
            head = [w.lower().strip(",.!?।॥") for w in words[:n]]
            for idiom in self.idioms:
                if idiom.get(key, "").lower().split() == head:
                    return idiom, n
        return None, 0

    def stats(self) -> dict:
        by_pos: dict[str, int] = {}
        for e in self.entries:
            by_pos[e.pos] = by_pos.get(e.pos, 0) + 1
        return {
            "entries": len(self.entries),
            "reverse_entries": len(self.reverse_entries),
            "idioms": len(self.idioms),
            "by_pos": dict(sorted(by_pos.items(), key=lambda kv: -kv[1])),
            "phrases": len(self.phrases),
            "verb_forms": len(self.verb_forms),
            "unique_hindi": len(self.by_hi),
        }
