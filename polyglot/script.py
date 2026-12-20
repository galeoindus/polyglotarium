"""Devanagari script mechanics: inventory, normalisation, akshara analysis.

The inventory itself is data — ``packs/<lang>/script/devanagari.json`` — so a
pack can be audited, diffed and translated without touching code. This module
only knows how to *use* an inventory.
"""

from __future__ import annotations

import json
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

VIRAMA = "\u094d"          # ्  halant
NUKTA = "\u093c"           # ़
ANUSVARA = "\u0902"        # ं
CANDRABINDU = "\u0901"     # ँ
VISARGA = "\u0903"         # ः
DANDA = "\u0964"           # ।
DOUBLE_DANDA = "\u0965"    # ॥

DEVANAGARI_START = 0x0900
DEVANAGARI_END = 0x097F
DEVANAGARI_EXT_START = 0xA8E0
DEVANAGARI_EXT_END = 0xA8FF


def is_devanagari(text: str) -> bool:
    """True when the text contains at least one Devanagari code point."""
    return any(DEVANAGARI_START <= ord(ch) <= DEVANAGARI_END for ch in text)


def devanagari_ratio(text: str) -> float:
    """Share of letter characters that are Devanagari (0.0 – 1.0)."""
    letters = [ch for ch in text if ch.isalpha()]
    if not letters:
        return 0.0
    dev = [ch for ch in letters if DEVANAGARI_START <= ord(ch) <= DEVANAGARI_END]
    return len(dev) / len(letters)


def normalize(text: str) -> str:
    """Canonical form: NFC, no zero-width joiners, nukta always explicit.

    NFC already decomposes the precomposed letters U+0958–U+095F (क़ ड़ …) into
    base + U+093C, which is what every lookup table in this project expects.
    """
    text = unicodedata.normalize("NFC", text)
    text = text.replace("\u200d", "").replace("\u200c", "")   # ZWJ / ZWNJ
    text = text.replace("\u00a0", " ")
    return text


def strip_punctuation(text: str) -> str:
    """Drop danda, double danda and Latin punctuation, keeping letters."""
    drop = set("।॥.,!?;:\"'()[]{}<>-–—/\\|")
    return "".join(ch for ch in text if ch not in drop)


@dataclass
class Inventory:
    """A loaded Devanagari inventory (see ``packs/hi/script/devanagari.json``)."""

    data: dict
    vowels: list[dict] = field(default_factory=list)
    matras: list[dict] = field(default_factory=list)
    consonants: list[dict] = field(default_factory=list)
    nukta: list[dict] = field(default_factory=list)
    signs: list[dict] = field(default_factory=list)
    numerals: list[dict] = field(default_factory=list)
    conjuncts: list[dict] = field(default_factory=list)
    punctuation: list[dict] = field(default_factory=list)

    # ---- construction -------------------------------------------------
    @classmethod
    def load(cls, path: str | Path) -> "Inventory":
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return cls(
            data=data,
            vowels=data.get("vowels", []),
            matras=data.get("matras", []),
            consonants=data.get("consonants", []),
            nukta=data.get("nukta", []),
            signs=data.get("signs", []),
            numerals=data.get("numerals", []),
            conjuncts=data.get("conjuncts", []),
            punctuation=data.get("punctuation", []),
        )

    # ---- character classes -------------------------------------------
    @property
    def vowel_chars(self) -> set[str]:
        return {v["char"] for v in self.vowels}

    @property
    def matra_chars(self) -> set[str]:
        return {m["char"] for m in self.matras}

    @property
    def consonant_chars(self) -> set[str]:
        return {c["char"] for c in self.consonants}

    @property
    def nukta_chars(self) -> set[str]:
        return {n["char"] for n in self.nukta}

    @property
    def sign_chars(self) -> set[str]:
        return {s["char"] for s in self.signs}

    @property
    def numeral_map(self) -> dict[str, int]:
        return {n["char"]: n["value"] for n in self.numerals}

    def consonant(self, char: str) -> dict | None:
        for c in self.consonants:
            if c["char"] == char:
                return c
        for n in self.nukta:
            if n["char"] == char:
                return n
        return None

    def vowel(self, char: str) -> dict | None:
        for v in self.vowels:
            if v["char"] == char:
                return v
        return None

    def matra_for(self, vowel_char: str) -> dict | None:
        """The dependent (matra) form of an independent vowel."""
        if vowel_char == "अ":
            return None                      # inherent, no mark
        for m in self.matras:
            if m.get("on_ka", "").endswith(vowel_char) or m["char"] in self._matra_index(vowel_char):
                return m
        return None

    @staticmethod
    def _matra_index(vowel_char: str) -> str:
        return ""

    # ---- tables for documentation ------------------------------------
    def vargas(self) -> dict[str, list[dict]]:
        out: dict[str, list[dict]] = {}
        for c in self.consonants:
            out.setdefault(c["varga"], []).append(c)
        return out

    def counts(self) -> dict[str, int]:
        return {
            "independent_vowels": len(self.vowels),
            "matras": len(self.matras),
            "consonants": len(self.consonants),
            "nukta_letters": len(self.nukta),
            "signs": len(self.signs),
            "numerals": len(self.numerals),
            "conjuncts": len(self.conjuncts),
        }


@dataclass
class Akshara:
    """One written syllable: an optional consonant cluster plus one vowel."""

    base: str                       # first consonant, or the independent vowel
    cluster: list[str]              # all consonants in the cluster
    matra: str | None = None
    signs: list[str] = field(default_factory=list)
    independent: bool = False
    pending_virama: bool = False

    @property
    def has_vowel(self) -> bool:
        """Inherent अ counts; a virama-final consonant does not carry a vowel."""
        if self.independent:
            return True
        if self.matra:
            return True
        return not self.pending_virama

    def __str__(self) -> str:
        if self.independent:
            text = self.base
        else:
            text = VIRAMA.join(self.cluster)
            if self.pending_virama:
                text += VIRAMA
        if self.matra:
            text += self.matra
        return text + "".join(self.signs)


def aksharas(word: str, inv: Inventory) -> list[Akshara]:
    """Split a Devanagari word into aksharas (written syllables)."""
    consonants = inv.consonant_chars | inv.nukta_chars
    matras = inv.matra_chars
    vowels = inv.vowel_chars
    signs = inv.sign_chars

    out: list[Akshara] = []
    cur: Akshara | None = None
    for ch in normalize(word):
        if ch in consonants:
            if cur is not None and cur.pending_virama:
                cur.cluster.append(ch)
                cur.pending_virama = False
            else:
                cur = Akshara(base=ch, cluster=[ch])
                out.append(cur)
        elif ch == NUKTA and cur is not None:
            cur.base += ch
            cur.cluster[-1] = cur.cluster[-1] + ch
        elif ch == VIRAMA and cur is not None:
            cur.pending_virama = True
        elif ch in matras and cur is not None:
            cur.matra = ch
        elif ch in signs and cur is not None:
            cur.signs.append(ch)
        elif ch in vowels:
            cur = Akshara(base=ch, cluster=[ch], independent=True)
            out.append(cur)
        else:
            cur = None
    return out


def syllable_count(word: str, inv: Inventory) -> int:
    return sum(1 for a in aksharas(word, inv) if a.has_vowel)


def syllables_of(text: str, inv: Inventory) -> list[str]:
    out: list[str] = []
    for token in text.split():
        out.extend(str(a) for a in aksharas(token, inv) if a.has_vowel)
    return out


def to_devanagari_digits(text: str) -> str:
    table = str.maketrans("0123456789", "०१२३४५६७८९")
    return text.translate(table)


def from_devanagari_digits(text: str) -> str:
    table = str.maketrans("०१२३४५६७८९", "0123456789")
    return text.translate(table)


def script_of(text: str) -> str:
    """A coarse script label for a string: devanagari, latin, mixed, other."""
    dev = is_devanagari(text)
    latin = any("a" <= ch.lower() <= "z" for ch in text)
    if dev and latin:
        return "mixed"
    if dev:
        return "devanagari"
    if latin:
        return "latin"
    return "other"


def describe(text: str, inv: Inventory) -> list[dict]:
    """A per-akshara breakdown, for the CLI and for tests."""
    rows = []
    for a in aksharas(text, inv):
        cons = inv.consonant(a.cluster[0]) if not a.independent else None
        vow = inv.vowel(a.base) if a.independent else None
        rows.append(
            {
                "akshara": str(a),
                "base": a.base,
                "cluster": a.cluster,
                "matra": a.matra,
                "signs": a.signs,
                "vowel": (vow or {}).get("iast", "" if not a.independent else ""),
                "consonant": (cons or {}).get("iast", ""),
                "place": (cons or {}).get("place", ""),
                "syllable": a.has_vowel,
            }
        )
    return rows
