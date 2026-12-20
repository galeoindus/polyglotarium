"""The translating engine: direction detection, sentence loop, phrase memory.

``Translator`` is the only class an application needs. It loads a pack once and
answers with a ``Translation`` that carries the output, the romanisation, the
rules that fired and every word it did not know.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from . import transliterate
from .grammar_en_hi import EnglishToHindi
from .grammar_hi_en import HindiToEnglish
from .pack import Pack
from .script import DANDA, devanagari_ratio, is_devanagari, normalize, to_devanagari_digits
from .tokenizer import split_sentences, tokenize_en, tokenize_hi

DEFAULT_PACK = "hi"


@dataclass
class Translation:
    source_text: str
    text: str
    src: str
    tgt: str
    roman: str = ""
    notes: list[str] = field(default_factory=list)
    unknowns: list[str] = field(default_factory=list)
    segments: list[dict] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "source": self.source_text,
            "translation": self.text,
            "from": self.src,
            "to": self.tgt,
            "roman": self.roman,
            "notes": self.notes,
            "unknowns": self.unknowns,
        }

    def __str__(self) -> str:
        return self.text


class Translator:
    def __init__(self, pack: str = DEFAULT_PACK):
        self.pack = Pack.load(pack)
        self.en_hi = EnglishToHindi(
            self.pack.lexicon, self.pack.pronouns_by_en(), self.pack.prepositions,
            proper_nouns=self.pack.proper_nouns,
        )
        self.hi_en = HindiToEnglish(
            self.pack.lexicon, self.pack.pronouns_by_hi(), self.pack.proper_nouns
        )

    # ------------------------------------------------------------------
    def detect(self, text: str) -> str:
        if devanagari_ratio(text) >= 0.4:
            return "hi"
        return "en"

    def translate(
        self,
        text: str,
        src: str | None = None,
        tgt: str | None = None,
        gender: str = "m",
        honorific: str = "neutral",
        roman: bool = False,
        devanagari_digits: bool = False,
    ) -> Translation:
        text = normalize(text).strip()
        src = src or self.detect(text)
        tgt = tgt or ("hi" if src == "en" else "en")
        if src == tgt:
            return Translation(text, text, src, tgt, notes=["source and target are the same"])

        out_parts: list[str] = []
        bare_names = 0
        notes: list[str] = []
        unknowns: list[str] = []
        segments: list[dict] = []

        for sentence in split_sentences(text):
            name_out = self._bare_name(sentence, src)
            if name_out is not None:
                segments.append({"source": sentence, "target": name_out})
                out_parts.append(name_out)
                bare_names += 1
                continue
            idiom_out = self._idiom(sentence, src)
            if idiom_out is not None:
                hindi_or_english, idiom_note = idiom_out
                segments.append({"source": sentence, "target": hindi_or_english})
                notes.append(idiom_note)
                out_parts.append(hindi_or_english)
                continue
            if src == "en":
                hindi, sent_notes = self._en_to_hi(sentence, gender, honorific)
                sent_notes = sent_notes
                sentence_out = hindi
                if sentence.rstrip().endswith("?") and not sentence_out.endswith("?"):
                    sentence_out = sentence_out.rstrip("।. ") + "?"
                missing = self._unknown_en(sentence)
            else:
                english, sent_notes = self.hi_en.translate(sentence, gender)
                sentence_out = english
                missing = self._unknown_hi(sentence)
            unknowns.extend(missing)
            notes.extend(sent_notes)
            segments.append({"source": sentence, "target": sentence_out})
            out_parts.append(sentence_out)

        if src == "en":
            joined = " ".join(out_parts)
            if not (bare_names and bare_names == len(out_parts)):
                joined = self._punctuate_hindi(joined)
            if devanagari_digits:
                joined = to_devanagari_digits(joined)
        else:
            joined = " ".join(out_parts)

        romanised = transliterate.to_iast(joined) if (roman and is_devanagari(joined)) else ""
        return Translation(
            source_text=text,
            text=joined,
            src=src,
            tgt=tgt,
            roman=romanised,
            notes=_dedupe(notes),
            unknowns=_dedupe(unknowns),
            segments=segments,
        )

    # ------------------------------------------------------------------
    def _bare_name(self, sentence: str, src: str) -> str | None:
        """A single name is translated as a name, not turned into a clause."""
        stripped = sentence.strip(" .!?।॥,")
        words = stripped.split()
        if len(words) > 3:
            return None
        key = stripped.lower()
        if src == "en" and key in self.pack.proper_nouns:
            return self.pack.proper_nouns[key]
        if src == "hi":
            for english, hindi in self.pack.proper_nouns.items():
                if hindi == stripped:
                    return english.title()
        return None

    def _idiom(self, sentence: str, src: str) -> tuple[str, str] | None:
        """A whole sentence that is an idiom is translated as one unit."""
        if src == "en":
            words = [t.lower for t in tokenize_en(sentence) if t.kind == "word"]
            idiom, n = self.pack.lexicon.match_idiom(words, "en")
            if idiom and n >= len(words):
                return idiom["hi"], (f"idiom: '{idiom['english']}' → {idiom['meaning']} "
                                     f"(शब्दार्थ: {idiom['literal']})")
            return None
        words = [t.text for t in tokenize_hi(sentence) if t.kind == "word"]
        idiom, n = self.pack.lexicon.match_idiom(words, "hi")
        if idiom and n >= len(words):
            return idiom["english"], (f"मुहावरा: {idiom['literal']} → {idiom['meaning']}")
        return None

    def _en_to_hi(self, sentence: str, gender: str, honorific: str) -> tuple[str, list[str]]:
        words = [t.lower for t in tokenize_en(sentence) if t.kind == "word"]
        phrase, _ = self.pack.lexicon.match_phrase_en(words)
        if phrase and len(phrase["en"].split()) >= len(words) - 1:
            return phrase["hi"], ["phrase memory hit"]
        hindi, notes = self.en_hi.translate(sentence, gender, honorific)
        if not hindi:
            return "", ["could not parse the clause"]
        # unknown words survive as transliterations
        for word in self._unknown_en(sentence):
            deva = transliterate.english_to_devanagari(word)
            notes.append(f"unknown word '{word}' transliterated as {deva}")
            hindi = _replace_word(hindi, word, deva)
        return hindi, notes

    def _unknown_en(self, sentence: str) -> list[str]:
        out: list[str] = []
        for token in tokenize_en(sentence):
            if token.kind != "word":
                continue
            w = token.lower
            entry, tag = self.pack.lexicon.lookup_en(w)
            if entry is not None:
                continue
            if w in self.pack.pronouns_by_en() or w in self.pack.prepositions:
                continue
            if w in ("a", "an", "the", "and", "or", "but", "not", "to", "of", "is", "am",
                     "are", "was", "were", "will", "be", "have", "has", "had", "do",
                     "does", "did", "can", "could", "should", "would", "must", "may",
                     "might", "please", "there", "here"):
                continue
            out.append(w)
        return out

    def _unknown_hi(self, sentence: str) -> list[str]:
        out: list[str] = []
        for token in tokenize_hi(sentence):
            if token.kind != "word":
                continue
            w = token.text
            entry, tag = self.pack.lexicon.lookup_hi(w)
            if entry is not None:
                continue
            if w in self.pack.pronouns_by_hi():
                continue
            if w in ("है", "हैं", "हूँ", "हो", "था", "थी", "थे", "नहीं", "और", "क्या", "में", "को",
                     "से", "पर", "का", "की", "के", "ने", "रहा", "रही", "रहे", "एक", "यह", "वह",
                     "वे", "ये", "इस", "उस", "बहुत", "भी", "ही", "तो", "कि"):
                continue
            out.append(w)
        return out

    @staticmethod
    def _punctuate_hindi(text: str) -> str:
        text = text.strip()
        text = text.replace("?", "?").replace("!", "!")
        if not text:
            return text
        if text[-1] in ".!?":
            text = text[:-1].rstrip() + ("?" if text[-1] == "?" else "!" if text[-1] == "!" else DANDA)
        elif text[-1] not in (DANDA, "?", "!"):
            text += DANDA
        return text

    # ------------------------------------------------------------------
    def script_info(self) -> dict:
        return {
            "script": self.pack.manifest["script"],
            "counts": self.pack.inventory.counts(),
            "vargas": {k: [c["char"] for c in v] for k, v in self.pack.inventory.vargas().items()},
        }

    def stats(self) -> dict:
        return self.pack.stats()

    def set_map(self) -> dict:
        return self.pack.set_map()

    def idiom(self, query: str | None = None) -> list[dict]:
        rows = self.pack.lexicon.idioms
        if not query:
            return rows
        q = query.lower()
        return [r for r in rows
                if q in r["hi"].lower() or q in r["english"].lower()
                or q in r["meaning"].lower() or q in r.get("roman", "").lower()]

    def meaning(self, query: str) -> dict:
        q = query.strip()
        out = {"polysemy": [], "kinship": [], "traps": []}
        for group, rows in self.pack.meanings.items():
            if not isinstance(rows, list):
                continue
            for row in rows:
                haystack = " ".join(str(v) for v in row.values()).lower()
                if q.lower() in haystack:
                    out.setdefault(group, []).append(row)
        return out

    def names(self, query: str | None = None) -> dict[str, str]:
        table = self.pack.proper_nouns
        if not query:
            return table
        q = query.lower()
        return {k: v for k, v in table.items() if q in k.lower() or q in v}


def _replace_word(text: str, english: str, devanagari: str) -> str:
    """Swap a Latin word for its Devanagari approximation, case-insensitively."""
    import re

    return re.sub(rf"(?<![\w\u0900-\u097F]){re.escape(english)}(?![\w\u0900-\u097F])",
                  devanagari, text, flags=re.IGNORECASE)


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out
