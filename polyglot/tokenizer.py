"""Tokenisers for English and Devanagari Hindi.

Both directions work at the sentence level: split, tokenise, expand
contractions (English) or split clitics (Hindi), then hand tokens to the
grammar layer.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .script import normalize, DANDA, DOUBLE_DANDA

# ---------------------------------------------------------------------------
# English
# ---------------------------------------------------------------------------

CONTRACTIONS = {
    "i'm": "i am", "i've": "i have", "i'll": "i will", "i'd": "i would",
    "you're": "you are", "you've": "you have", "you'll": "you will", "you'd": "you would",
    "he's": "he is", "she's": "she is", "it's": "it is", "that's": "that is",
    "there's": "there is", "what's": "what is", "who's": "who is", "where's": "where is",
    "we're": "we are", "we've": "we have", "we'll": "we will", "we'd": "we would",
    "they're": "they are", "they've": "they have", "they'll": "they will", "they'd": "they would",
    "isn't": "is not", "aren't": "are not", "wasn't": "was not", "weren't": "were not",
    "don't": "do not", "doesn't": "does not", "didn't": "did not",
    "haven't": "have not", "hasn't": "has not", "hadn't": "had not",
    "won't": "will not", "wouldn't": "would not", "can't": "can not",
    "cannot": "can not", "couldn't": "could not", "shouldn't": "should not",
    "mustn't": "must not", "let's": "let us",
}

_IRREGULAR_PLURALS = {
    "people": "person", "children": "child", "men": "man", "women": "woman",
    "feet": "foot", "teeth": "tooth", "mice": "mouse", "geese": "goose",
    "data": "datum", "criteria": "criterion", "phenomena": "phenomenon",
    "knives": "knife", "wives": "wife", "lives": "life", "leaves": "leaf",
    "halves": "half", "shelves": "shelf", "wolves": "wolf", "thieves": "thief",
}

_IRREGULAR_VERBS = {
    "was": "be", "were": "be", "been": "be", "am": "be", "is": "be", "are": "be",
    "went": "go", "gone": "go", "did": "do", "done": "do", "had": "have",
    "said": "say", "made": "make", "took": "take", "taken": "take",
    "came": "come", "saw": "see", "seen": "see", "got": "get", "gotten": "get",
    "gave": "give", "given": "give", "told": "tell", "thought": "think",
    "bought": "buy", "brought": "bring", "found": "find", "ate": "eat", "eaten": "eat",
    "drank": "drink", "drunk": "drink", "slept": "sleep", "wrote": "write", "written": "write",
    "read": "read", "ran": "run", "sat": "sit", "stood": "stand", "spoke": "speak",
    "spoken": "speak", "knew": "know", "known": "know", "met": "meet", "sent": "send",
    "kept": "keep", "left": "leave", "felt": "feel", "heard": "hear", "held": "hold",
    "lost": "lose", "paid": "pay", "put": "put", "sold": "sell", "understood": "understand",
    "wore": "wear", "worn": "wear", "won": "win", "taught": "teach", "caught": "catch",
    "fought": "fight", "flew": "fly", "flown": "fly", "drove": "drive", "driven": "drive",
    "broke": "break", "broken": "break", "chose": "choose", "chosen": "choose",
    "began": "begin", "begun": "begin", "forgot": "forget", "forgotten": "forget",
    "grew": "grow", "grown": "grow", "threw": "throw", "thrown": "throw",
    "built": "build", "burned": "burn", "learnt": "learn", "dreamt": "dream",
    "became": "become", "rose": "rise", "risen": "rise", "sang": "sing", "sung": "sing",
    "swam": "swim", "swum": "swim", "showed": "show", "shown": "show",
    "lay": "lie", "laid": "lay", "lain": "lie", "led": "lead", "fed": "feed",
    "has": "have", "does": "do", "goes": "go", "says": "say", "is": "be",
    "am": "be", "are": "be", "was": "be", "were": "be", "done": "do",
    "hid": "hide", "hidden": "hide", "rode": "ride", "ridden": "ride",
    "stole": "steal", "stolen": "steal", "sank": "sink", "sunk": "sink",
}

_WORD = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)?|\d+(?:[.,]\d+)*|[^\sA-Za-z\d]")


@dataclass
class Token:
    text: str
    lower: str
    kind: str          # word | number | punct
    start: int = 0

    def __str__(self) -> str:
        return self.text


def split_sentences(text: str) -> list[str]:
    """Split on . ! ? । ॥ and keep the terminator with its sentence."""
    parts = re.split(r"(?<=[.!?।॥])\s+", text.strip())
    return [p for p in parts if p.strip()]


def expand_contractions(text: str) -> str:
    def repl(match: re.Match) -> str:
        word = match.group(0)
        return CONTRACTIONS.get(word.lower(), word)

    return re.sub(r"[A-Za-z]+(?:['’][A-Za-z]+)?", repl, text)


def tokenize_en(text: str) -> list[Token]:
    text = expand_contractions(normalize(text))
    tokens: list[Token] = []
    for m in _WORD.finditer(text):
        raw = m.group(0)
        if raw[0].isalnum():
            kind = "number" if raw[0].isdigit() else "word"
        else:
            kind = "punct"
        tokens.append(Token(raw, raw.lower().replace("’", "'"), kind, m.start()))
    return tokens


def lemma_candidates(word: str) -> list[tuple[str, str]]:
    """Possible lemmas for an English surface form, most likely first."""
    w = word.lower()
    out: list[tuple[str, str]] = [(w, "base")]
    if w in _IRREGULAR_PLURALS:
        out.insert(0, (_IRREGULAR_PLURALS[w], "plural"))
    if w in _IRREGULAR_VERBS:
        tag = "past" if w not in ("been", "gone", "seen", "taken", "eaten", "written",
                                  "spoken", "known", "drunk", "worn", "flown", "driven",
                                  "broken", "chosen", "begun", "forgotten", "grown",
                                  "thrown", "risen", "sung", "swum", "shown", "hidden",
                                  "ridden", "stolen", "sunk", "done", "gotten") else "participle"
        if w in ("am", "is", "are", "was", "were"):
            tag = "copula"
        out.insert(0, (_IRREGULAR_VERBS[w], tag))

    def add(lemma: str, tag: str) -> None:
        if len(lemma) >= 2:
            out.append((lemma, tag))

    if w.endswith("ies") and len(w) > 4:
        add(w[:-3] + "y", "plural")
    if w.endswith("es"):
        add(w[:-2], "plural")
        add(w[:-1], "plural")
    if w.endswith("s") and not w.endswith("ss"):
        add(w[:-1], "plural")
    if w.endswith("ing") and len(w) > 4:
        base = w[:-3]
        add(base, "gerund")
        add(base + "e", "gerund")
        if len(base) > 2 and base[-1] == base[-2]:
            add(base[:-1], "gerund")
    if w.endswith("ied") and len(w) > 4:
        add(w[:-3] + "y", "past")
    if w.endswith("ed") and len(w) > 3:
        add(w[:-2], "past")
        add(w[:-1], "past")
        if len(w) > 4 and w[-3] == w[-4]:
            add(w[:-3], "past")
    if w.endswith("er") and len(w) > 4:
        add(w[:-2], "comparative")
        add(w[:-1], "comparative")
    if w.endswith("est") and len(w) > 5:
        add(w[:-3], "superlative")
        add(w[:-2], "superlative")
    return out


def lemma_en(word: str) -> tuple[str, str]:
    """Best single guess at an English lemma (kept for callers that need one)."""
    return lemma_candidates(word)[0]


# ---------------------------------------------------------------------------
# Hindi
# ---------------------------------------------------------------------------

_HI_TOKEN = re.compile(
    r"[\u0900-\u0963\u0966-\u097F\u1CD0-\u1CFF\uA8E0-\uA8FF]+(?:़)?"
    r"|[\u0964\u0965]"
    r"|\d+(?:\.\d+)?"
    r"|[^\s\u0900-\u097F\d]+"
)

# Postpositions that are written attached in fast typing but stand alone
# in the standard orthography. We split them so the parser sees a clean stem.
HI_CLITICS = ("को", "में", "से", "पर", "का", "की", "के", "ने", "तक", "ही", "भी", "वाला", "वाली", "वाले")


def tokenize_hi(text: str) -> list[Token]:
    text = normalize(text)
    tokens: list[Token] = []
    for m in _HI_TOKEN.finditer(text):
        raw = m.group(0)
        if raw in ("।", "॥"):
            kind = "punct"
        elif raw and (raw[0].isdigit() or "\u0900" <= raw[0] <= "\u097F"):
            kind = "number" if raw[0].isdigit() else "word"
        else:
            kind = "punct"
        tokens.append(Token(raw, raw, kind, m.start()))
    return tokens


def hindi_surface_stem(word: str) -> list[str]:
    """Candidate stems for a Hindi inflected word, best guess first."""
    cands = [word]
    for suffix, _ in (("ों", "o"), ("ें", "e"), ("े", "e"), ("ी", "i"), ("ा", "a"), ("ों", "o")):
        if word.endswith(suffix) and len(word) > len(suffix) + 1:
            cands.append(word[: -len(suffix)])
    return cands
