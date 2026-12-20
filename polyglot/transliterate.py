"""Transliteration between Devanagari and Latin schemes.

Three directions, all offline:

* ``to_iast`` / ``to_iso15919``   Devanagari → Latin (academic, reversible)
* ``from_iast``                    Latin → Devanagari
* ``english_to_devanagari``        English spelling → Devanagari approximation,
                                   used for loanwords the lexicon does not hold

The IAST tables are cross-checked against the pack inventory by
``tests/test_script.py``, so a pack cannot drift from the code silently.
"""

from __future__ import annotations

import re

from .script import (
    VIRAMA, NUKTA, ANUSVARA, CANDRABINDU, VISARGA, normalize, Inventory,
)

CONSONANTS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "ṅ",
    "च": "c", "छ": "ch", "ज": "j", "झ": "jh", "ञ": "ñ",
    "ट": "ṭ", "ठ": "ṭh", "ड": "ḍ", "ढ": "ḍh", "ण": "ṇ",
    "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m",
    "य": "y", "र": "r", "ल": "l", "व": "v",
    "श": "ś", "ष": "ṣ", "स": "s", "ह": "h",
    "क़": "q", "ख़": "ḵẖ", "ग़": "ġ", "ज़": "z",
    "ड़": "ṛ", "ढ़": "ṛh", "फ़": "f", "य़": "ẏ",
}

VOWELS = {
    "अ": "a", "आ": "ā", "इ": "i", "ई": "ī", "उ": "u", "ऊ": "ū",
    "ऋ": "r̥", "ॠ": "r̥̄", "ऌ": "ḷ", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au",
    "ऍ": "ĕ", "ऑ": "ŏ",
}

MATRAS = {
    "ा": "ā", "ि": "i", "ी": "ī", "ु": "u", "ू": "ū",
    "ृ": "r̥", "ॄ": "r̥̄", "ॢ": "ḷ", "े": "e", "ै": "ai",
    "ो": "o", "ौ": "au", "ॅ": "ĕ", "ॉ": "ŏ",
}

SIGNS = {ANUSVARA: "ṃ", CANDRABINDU: "m̐", VISARGA: "ḥ"}

# ITRANS-style ASCII that people actually type
ITRANS_CONS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "~N",
    "च": "ch", "छ": "Ch", "ज": "j", "झ": "jh", "ञ": "~n",
    "ट": "T", "ठ": "Th", "ड": "D", "ढ": "Dh", "ण": "N",
    "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m",
    "य": "y", "र": "r", "ल": "l", "व": "v",
    "श": "sh", "ष": "Sh", "स": "s", "ह": "h",
    "क़": "q", "ख़": "K", "ग़": "G", "ज़": "z", "ड़": "R", "ढ़": "Rh", "फ़": "f",
}
ITRANS_VOWELS = {
    "अ": "a", "आ": "A", "इ": "i", "ई": "I", "उ": "u", "ऊ": "U",
    "ऋ": "RRi", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "ऑ": "AO",
}
ITRANS_MATRAS = {
    "ा": "A", "ि": "i", "ी": "I", "ु": "u", "ू": "U", "ृ": "RRi",
    "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "ॉ": "AO",
}

_WORD_RE = re.compile(r"[\w\u0900-\u097F\u1CD0-\u1CFF\uA8E0-\uA8FF]+", re.UNICODE)


def _final_schwa(word: str, keep: bool = False) -> str:
    """Hindi drops a word-final inherent अ: कमरा → kamarā, किताब → kitāb.

    A word whose last syllable is a conjunct keeps it: क्षेत्र → kṣetra,
    कृष्ण → kṛṣṇa.
    """
    if not keep and len(word) > 2 and word.endswith("a"):
        return word[:-1]
    return word


def to_iast(text: str, drop_final_schwa: bool = True) -> str:
    """Romanise Devanagari text into IAST."""
    text = normalize(text)
    out: list[str] = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if ch in CONSONANTS:
            rom = CONSONANTS[ch]
            if nxt == NUKTA:                     # base + combining nukta
                rom = CONSONANTS.get(ch + NUKTA, rom)
                i += 1
                nxt = text[i + 1] if i + 1 < n else ""
            if nxt == VIRAMA:
                out.append(rom)
                i += 2
                continue
            if nxt in MATRAS:
                out.append(rom + MATRAS[nxt])
                i += 2
                continue
            at_word_end = (i + 1 == n) or not text[i + 1].isalpha()
            conjunct = i > 0 and text[i - 1] == VIRAMA
            if drop_final_schwa and at_word_end and not conjunct:
                out.append(rom)
            else:
                out.append(rom + "a")
            i += 1
            continue
        if ch in VOWELS:
            out.append(VOWELS[ch])
            i += 1
            continue
        if ch in SIGNS:
            out.append(SIGNS[ch])
            i += 1
            continue
        if ch == VIRAMA:
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def to_iso15919(text: str) -> str:
    """ISO 15919 — identical to the IAST table used here, including r̥ for ऋ."""
    return to_iast(text)


def to_itrans(text: str) -> str:
    """Devanagari → ITRANS ASCII, the scheme most keyboards accept."""
    text = normalize(text)
    out: list[str] = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if ch in ITRANS_CONS:
            rom = ITRANS_CONS[ch]
            if nxt == NUKTA:
                rom = ITRANS_CONS.get(ch + NUKTA, rom)
                i += 1
                nxt = text[i + 1] if i + 1 < n else ""
            if nxt == VIRAMA:
                out.append(rom)
                i += 2
                continue
            if nxt in ITRANS_MATRAS:
                out.append(rom + ITRANS_MATRAS[nxt])
                i += 2
                continue
            out.append(rom)
            i += 1
            continue
        if ch in ITRANS_VOWELS:
            out.append(ITRANS_VOWELS[ch])
            i += 1
            continue
        if ch in SIGNS:
            out.append({ANUSVARA: "M", CANDRABINDU: ".N", VISARGA: "H"}[ch])
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


# ---------------------------------------------------------------------------
# Latin → Devanagari (IAST)
# ---------------------------------------------------------------------------

def _reverse_table() -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = []
    for char, rom in CONSONANTS.items():
        pairs.append((rom, char))
    for char, rom in VOWELS.items():
        pairs.append((rom, char))
    for char, rom in SIGNS.items():
        pairs.append((rom, char))
    pairs.sort(key=lambda p: -len(p[0]))
    return pairs


_REVERSE = _reverse_table()
_CONS_ROMAN = {rom for _, rom in [(c, r) for c, r in CONSONANTS.items()]}
_VOWEL_ROMAN = set(VOWELS.values())


def _phonemes(text: str) -> list[str]:
    out: list[str] = []
    i = 0
    while i < len(text):
        for rom, _ in _REVERSE:
            if text.startswith(rom, i):
                out.append(rom)
                i += len(rom)
                break
        else:
            out.append(text[i])
            i += 1
    return out


def from_iast(text: str) -> str:
    """Latin (IAST) → Devanagari."""
    rom_to_char = {rom: char for rom, char in _REVERSE}
    rom_to_matra = {rom: char for char, rom in MATRAS.items()}
    phon = _phonemes(text)
    out: list[str] = []
    i = 0
    while i < len(phon):
        p = phon[i]
        nxt = phon[i + 1] if i + 1 < len(phon) else ""
        if p in _CONS_ROMAN:
            out.append(rom_to_char[p])
            if nxt in _VOWEL_ROMAN:
                matra = rom_to_matra.get(nxt)
                if matra:
                    out.append(matra)
                i += 2
                continue
            if nxt in _CONS_ROMAN or nxt in SIGNS.values():
                out.append(VIRAMA)
            i += 1
            continue
        if p in _VOWEL_ROMAN:
            out.append(rom_to_char[p])
            i += 1
            continue
        if p in SIGNS.values():
            out.append(rom_to_char[p])
            i += 1
            continue
        out.append(p)
        i += 1
    return "".join(out)


# ---------------------------------------------------------------------------
# English spelling → Devanagari (loanword approximation)
# ---------------------------------------------------------------------------

_EN_DIGRAPHS: list[tuple[str, str, str | None]] = [
    # (latin, consonant?, vowel matra / independent)
    ("tion", "शन", None), ("sion", "शन", None), ("ture", "चर", None),
    ("sch", "स", None), ("tch", "च", None), ("dge", "ज", None),
    ("sh", "श", None), ("ch", "च", None), ("th", "थ", None),
    ("ph", "फ़", None), ("wh", "व", None), ("ck", "क", None),
    ("kn", "न", None), ("wr", "र", None), ("qu", "क", None),
    ("gh", "ग", None), ("ng", "ंग", None),
    ("ee", "", "ई"), ("ea", "", "ई"), ("oo", "", "ऊ"),
    ("ou", "", "औ"), ("ow", "", "ओ"), ("oa", "", "ओ"),
    ("ai", "", "ए"), ("ay", "", "ए"), ("oi", "", "ऑय"),
    ("au", "", "ऑ"), ("aw", "", "ऑ"),
]

_EN_MIXED: list[tuple[str, str, str]] = [
    ("ation", "े", "शन"), ("otion", "ो", "शन"), ("ution", "ू", "शन"),
    ("ision", "ि", "शन"), ("asion", "े", "शन"),
]

_EN_SINGLE = {
    "b": "ब", "c": "क", "d": "ड", "f": "फ़", "g": "ग", "h": "ह",
    "j": "ज", "k": "क", "l": "ल", "m": "म", "n": "न", "p": "प",
    "q": "क", "r": "र", "s": "स", "t": "ट", "v": "व", "w": "व",
    "x": "क्स", "y": "य", "z": "ज़",
}

_EN_VOWELS = {
    "a": ("अ", "ा"), "e": ("ए", "े"), "i": ("इ", "ि"),
    "o": ("ओ", "ो"), "u": ("उ", "ु"),
}


def english_to_devanagari(word: str) -> str:
    """Approximate an English word in Devanagari, the way Hindi prints it.

    ``computer`` → ``कंप्यूटर``-ish is beyond letter rules, but ``station`` →
    ``स्टेशन`` and ``phone`` → ``फ़ोन`` are reachable, and that is the job here:
    keep a foreign name readable in Devanagari rather than dropping it.
    """
    w = word.lower()
    out: list[str] = []
    pending_cons: str | None = None
    i = 0
    while i < len(w):
        matched = False
        for latin, matra, tail in _EN_MIXED:
            if w.startswith(latin, i):
                if pending_cons:
                    out.append(pending_cons + matra)
                    pending_cons = None
                else:
                    out.append(_matra_for_independent(_INDEP_FOR_MATRA.get(matra, "अ")))
                out.append(tail)
                i += len(latin)
                matched = True
                break
        if matched:
            continue
        for latin, cons, vowel in _EN_DIGRAPHS:
            if w.startswith(latin, i):
                if cons:
                    if pending_cons:
                        out.append(pending_cons + VIRAMA)
                    pending_cons = cons
                elif vowel:
                    if pending_cons:
                        out.append(pending_cons + _matra_for_independent(vowel))
                        pending_cons = None
                    else:
                        out.append(vowel)
                i += len(latin)
                matched = True
                break
        if matched:
            continue
        ch = w[i]
        if ch == "e" and i == len(w) - 1 and pending_cons:
            i += 1
            continue
        if ch in _EN_SINGLE:
            if pending_cons:
                out.append(pending_cons + VIRAMA)
            pending_cons = _EN_SINGLE[ch]
            i += 1
            continue
        if ch in _EN_VOWELS:
            indep, matra = _EN_VOWELS[ch]
            if pending_cons:
                out.append(pending_cons + matra)
                pending_cons = None
            else:
                out.append(indep)
            i += 1
            continue
        if ch in "-'’":
            if pending_cons:
                out.append(pending_cons)
                pending_cons = None
            i += 1
            continue
        if pending_cons:
            out.append(pending_cons)
            pending_cons = None
        out.append(ch)
        i += 1
    if pending_cons:
        out.append(pending_cons)
    text = "".join(out)
    return normalize(text)


_INDEP_FOR_MATRA = {"े": "ए", "ो": "ओ", "ू": "ऊ", "ि": "इ", "ा": "आ", "ी": "ई"}


def _matra_for_independent(vowel: str) -> str:
    table = {"ई": "ी", "ऊ": "ू", "औ": "ौ", "ओ": "ो", "ए": "े", "ऑ": "ॉ", "अ": ""}
    return table.get(vowel, "")


def romanize_devanagari(text: str) -> str:
    """Readable Latin for Hindi text (IAST, final schwa dropped)."""
    return to_iast(text)


def check_against_inventory(inv: Inventory) -> list[str]:
    """Return problems where pack letters and transliteration tables disagree."""
    problems: list[str] = []
    for v in inv.vowels:
        if v["char"] not in VOWELS:
            problems.append(f"vowel missing from IAST table: {v['char']}")
        elif VOWELS[v["char"]] != v.get("iast"):
            problems.append(
                f"vowel {v['char']}: table says {VOWELS[v['char']]}, pack says {v.get('iast')}"
            )
    for c in inv.consonants:
        if c["char"] not in CONSONANTS:
            problems.append(f"consonant missing from IAST table: {c['char']}")
        elif CONSONANTS[c["char"]] + "a" != c.get("iast"):
            problems.append(
                f"consonant {c['char']}: table says {CONSONANTS[c['char']]}a, pack says {c.get('iast')}"
            )
    for n in inv.nukta:
        if n["char"] not in CONSONANTS:
            problems.append(f"nukta letter missing from IAST table: {n['char']}")
    for m in inv.matras:
        if m["char"] not in MATRAS and m["char"] != VIRAMA:
            problems.append(f"matra missing from IAST table: {m['char']}")
    return problems
