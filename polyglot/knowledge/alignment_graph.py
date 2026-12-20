"""Polyglotarium knowledge module: cross-language alignment graph.

The alignment graph answers one question for a pair of words in two languages:
*are these the same word, and how sure are we?* Every answer carries the
evidence that produced it, and a pair with no evidence is **refused** rather
than given a score.

Three evidence paths lead to an alignment:

``concept``
    Both lexemes declare the same concept id from ``data/concepts.json``.
    Exact, curated, and the primary path in Polyglotarium.

``orthography``
    Same script, and the two surfaces are identical once orthographic variants
    are folded (nukta, anusvara vs conjunct nasal, ZWNJ, NFC). Catches
    ``चंद्र``/``चन्द्र`` and ``पानी``/``पानी``.

``cognate``
    Same script, and the transliteration skeletons are similar enough
    (Levenshtein + bigram Dice over a Devanagari phonemic romanisation).
    Catches ``पानी``/``पाणी``, ``पाँच``/``पाच``, ``हाथ``/``हात``.

``script`` and ``frequency`` are recorded on every scored pair but can never
create an alignment on their own: sharing a script is not evidence of sharing a
word, and a frequency is a property of one language's lexicon, not of a pair.

Confidence is a noisy-OR over the supports of the substantive evidence, plus a
small script-match bonus, clipped to 0.99. See ``docs/cross-language-alignment.md``
for the formula, the thresholds, and the explicit limits.

Everything here is offline, deterministic, and stdlib-only.
"""
from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from .. import bridge

# --------------------------------------------------------------------------
# Thresholds. Changing these changes every number in data/alignment-report.json.
# --------------------------------------------------------------------------

ALIGN_MIN_SCORE = 0.55     # below this, no alignment is emitted at all
BAND_HIGH = 0.85           # high confidence
BAND_MEDIUM = 0.70         # medium confidence; 0.55-0.70 is "low"
COGNATE_MIN_SIM = 0.55     # transliteration similarity floor for cognate evidence
NEAR_MISS_SIMILARITY = 0.40  # refusals at/above this are kept in the record

# A curated concept match alone is *medium* confidence: it says the two words
# denote the same concept, not that they are the same word. Cognate or
# orthographic corroboration is what lifts a pair to *high*.
CONCEPT_SUPPORT_BASE = 0.62
CONCEPT_SUPPORT_FREQ = 0.12
CONCEPT_SUPPORT_CAP = 0.80
COGNATE_SUPPORT_BASE = 0.45
COGNATE_SUPPORT_SIM = 0.40
ORTHOGRAPHY_SUPPORT = 0.90
SCRIPT_BONUS = 0.015
SCORE_CEILING = 0.99

# Sentence alignment. Weights are relative and are renormalised over whichever
# components are actually defined for a pair: character overlap is only defined
# when both sentences are written in the same script, so an en->hi pair is scored
# on concept overlap, transliteration overlap and the length ratio alone.
# The length-ratio band was measured on the 45-pair en->hi narrative corpus
# (observed 0.650-1.139, mean 0.897) and padded by ~5% on each side; see the docs.
# The sentence floor sits in the gap between the failing cluster (<= 0.18) and
# the weakest pair in the known-aligned corpus (0.535).
SENT_WEIGHT_CONCEPT = 0.50
SENT_WEIGHT_TRANSLIT = 0.20
SENT_WEIGHT_CHAR = 0.30
SENT_WEIGHT_LENGTH = 0.15
SENT_MIN_SCORE = 0.45
LENGTH_RATIO_MIN = 0.60
LENGTH_RATIO_MAX = 1.25
SENT_TRANSLIT_MIN_TOKEN = 4   # ignore very short tokens when hunting for loans

EVIDENCE_KINDS = ("concept", "orthography", "cognate", "script", "frequency")
SUBSTANTIVE_KINDS = ("concept", "orthography", "cognate")
PHONEMISABLE_SCRIPTS = ("Devanagari", "Latin")

# --------------------------------------------------------------------------
# Orthography: normalisation, script detection, transliteration
# --------------------------------------------------------------------------

#: Nukta forms folded onto their base consonant for comparison only.
_NUKTA_FOLDS = {
    "\u0915\u093c": "\u0915",  # क़ -> क
    "\u0916\u093c": "\u0916",  # ख़ -> ख
    "\u0917\u093c": "\u0917",  # ग़ -> ग
    "\u091c\u093c": "\u091c",  # ज़ -> ज
    "\u0921\u093c": "\u0921",  # ड़ -> ड
    "\u0922\u093c": "\u0922",  # ढ़ -> ढ
    "\u092b\u093c": "\u092b",  # फ़ -> फ
    "\u092f\u093c": "\u092f",  # य़ -> य
    "\u0928\u093c": "\u0928",  # ऩ -> न
    "\u0931": "\u0930",        # ऱ -> र
}

_CONSONANTS = {
    "\u0915": "k", "\u0916": "kh", "\u0917": "g", "\u0918": "gh", "\u0919": "ng",
    "\u091a": "c", "\u091b": "ch", "\u091c": "j", "\u091d": "jh", "\u091e": "n",
    "\u091f": "t", "\u0920": "th", "\u0921": "d", "\u0922": "dh", "\u0923": "n",
    "\u0924": "t", "\u0925": "th", "\u0926": "d", "\u0927": "dh", "\u0928": "n",
    "\u092a": "p", "\u092b": "ph", "\u092c": "b", "\u092d": "bh", "\u092e": "m",
    "\u092f": "y", "\u0930": "r", "\u0932": "l", "\u0933": "l", "\u0935": "v",
    "\u0936": "sh", "\u0937": "s", "\u0938": "s", "\u0939": "h",
}

_INDEPENDENT_VOWELS = {
    "\u0905": "a", "\u0906": "aa", "\u0907": "i", "\u0908": "ii",
    "\u0909": "u", "\u090a": "uu", "\u090b": "ri", "\u090f": "e",
    "\u0910": "ai", "\u0913": "o", "\u0914": "au", "\u0911": "o",
}

_MATRAS = {
    "\u093e": "aa", "\u093f": "i", "\u0940": "ii", "\u0941": "u",
    "\u0942": "uu", "\u0943": "ri", "\u0947": "e", "\u0948": "ai",
    "\u094b": "o", "\u094c": "au", "\u0949": "o", "\u0945": "e",
}

_VIRAMA = "\u094d"
_ANUSVARA = "\u0902"
_CANDRABINDU = "\u0901"
_VISARGA = "\u0903"
_NUKTA = "\u093c"
_IGNORABLE = {"\u200c", "\u200d", "\ufeff", "\u094d\u200c"}

#: Nasalisation is emitted as ``N`` so it can be folded out cleanly.
_NASAL_MARK = "N"

_DEVANAGARI_DIGITS = {chr(0x0966 + i): str(i) for i in range(10)}


def script_of(word: str) -> str:
    """Best-effort Unicode script name for a word ('Devanagari', 'Latin', ...)."""
    for ch in word:
        if ch.isalpha():
            try:
                name = unicodedata.name(ch)
            except ValueError:  # pragma: no cover - defensive
                continue
            head = name.split()[0]
            if head == "CJK":
                return "Han"
            return head.title()
    return "Unknown"


def _strip_ignorable(text: str) -> str:
    for ch in _IGNORABLE:
        text = text.replace(ch, "")
    return text


def _apply_nukta_folds(text: str) -> Tuple[str, Tuple[str, ...]]:
    folds: List[str] = []
    for src, dst in _NUKTA_FOLDS.items():
        if src in text:
            text = text.replace(src, dst)
            folds.append("nukta:%s->%s" % (src, dst))
    return text, tuple(sorted(folds))


def _expand_anusvara(text: str) -> str:
    """Script-level fold: anusvara/candrabindu before a consonant -> dental nasal.

    ``चंद्र`` and ``चन्द्र`` are two spellings of one phonological form; this makes
    them comparable without going through transliteration.
    """
    out: List[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in (_ANUSVARA, _CANDRABINDU):
            nxt = text[i + 1] if i + 1 < n else ""
            if nxt in _CONSONANTS:
                out.append("\u0928\u094d")  # न्
            else:
                out.append(ch)
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


@lru_cache(maxsize=8192)
def normalise(word: str) -> "NormalisedWord":
    """NFC-normalise a word and derive its comparison forms.

    Three levels, kept deliberately separate so that evidence stays honest:

    ``ortho``        surface spelling after NFC, ZWNJ/ZWJ removal and nukta folds.
    ``ortho_folded`` ``ortho`` with anusvara/candrabindu expanded to a conjunct
                     nasal, so ``चंद्र``/``चन्द्र`` compare equal.
    ``phonemic``     Devanagari transliteration (or a Latin skeleton); ``folded``
                     drops nasalisation. Only these two feed cognate scoring.
    """
    raw = word
    text = _strip_ignorable(unicodedata.normalize("NFC", word)).strip()
    folds: List[str] = []
    nfc = text

    text, nukta_folds = _apply_nukta_folds(text)
    folds.extend(nukta_folds)

    script = script_of(nfc)
    ortho = text
    ortho_folded = _expand_anusvara(text) if script == "Devanagari" else text
    if ortho_folded != ortho:
        folds.append("anusvara_expand")

    if script == "Devanagari":
        phonemic = _devanagari_to_phonemic(text)
    elif script == "Latin":
        phonemic = _latin_to_skeleton(text)
    else:
        phonemic = _latin_to_skeleton(text) if script == "Unknown" else text.lower()

    # The folded form drops nasalisation: गाँव / गाव, पाँच / पाच.
    folded = phonemic.replace(_NASAL_MARK, "")
    if folded != phonemic:
        folds.append("nasal_fold")

    return NormalisedWord(
        raw=raw, nfc=nfc, script=script, ortho=ortho, ortho_folded=ortho_folded,
        phonemic=phonemic, folded=folded, folds=tuple(folds),
    )


def _devanagari_to_phonemic(text: str) -> str:
    out: List[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in _CONSONANTS:
            out.append(_CONSONANTS[ch])
            nxt = text[i + 1] if i + 1 < n else ""
            if nxt in _MATRAS:
                out.append(_MATRAS[nxt])
                i += 2
                continue
            if nxt == _VIRAMA:
                i += 2
                continue
            out.append("a")  # inherent vowel
            i += 1
            continue
        if ch in _INDEPENDENT_VOWELS:
            out.append(_INDEPENDENT_VOWELS[ch])
            i += 1
            continue
        if ch in _MATRAS:  # stray matra (e.g. after a fold); keep the vowel
            out.append(_MATRAS[ch])
            i += 1
            continue
        if ch in (_ANUSVARA, _CANDRABINDU):
            out.append(_NASAL_MARK)
            i += 1
            continue
        if ch == _VISARGA:
            out.append("h")
            i += 1
            continue
        if ch == _NUKTA or ch == _VIRAMA:
            i += 1
            continue
        if ch in _DEVANAGARI_DIGITS:
            out.append(_DEVANAGARI_DIGITS[ch])
            i += 1
            continue
        if ch.isspace():
            i += 1
            continue
        if ch.isalnum() and ord(ch) < 0x0900:
            out.append(ch.lower())
        i += 1
    return "".join(out)


def _latin_to_skeleton(text: str) -> str:
    out = []
    for ch in text.lower():
        if ch.isalnum():
            out.append(ch)
    return "".join(out)


# --------------------------------------------------------------------------
# Similarity
# --------------------------------------------------------------------------

def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def _bigrams(s: str) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    if len(s) < 2:
        counts[s] = 1
        return counts
    for i in range(len(s) - 1):
        bg = s[i:i + 2]
        counts[bg] = counts.get(bg, 0) + 1
    return counts


def bigram_dice(a: str, b: str) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    ba, bb = _bigrams(a), _bigrams(b)
    overlap = sum(min(ba[k], bb[k]) for k in ba if k in bb)
    total = sum(ba.values()) + sum(bb.values())
    return 0.0 if total == 0 else (2.0 * overlap) / total


def transliteration_similarity(na: "NormalisedWord", nb: "NormalisedWord") -> Tuple[float, Dict[str, float]]:
    """Similarity of two normalised words: 0.55 * Levenshtein-sim + 0.45 * bigram Dice.

    Evaluated on both the phonemic form and the nasal-folded form; the better
    of the two wins, so गाँव/गाव scores as a match while गाँव/गाय still does not.
    """
    def pair(pa: str, pb: str) -> Tuple[float, float]:
        if not pa and not pb:
            return 1.0, 1.0
        denom = max(len(pa), len(pb), 1)
        lev_sim = 1.0 - (levenshtein(pa, pb) / denom)
        return lev_sim, bigram_dice(pa, pb)

    lev_p, dice_p = pair(na.phonemic, nb.phonemic)
    lev_f, dice_f = pair(na.folded, nb.folded)
    sim_p = 0.55 * lev_p + 0.45 * dice_p
    sim_f = 0.55 * lev_f + 0.45 * dice_f
    if sim_f >= sim_p:
        return sim_f, {"levenshtein_similarity": round(lev_f, 4),
                       "bigram_dice": round(dice_f, 4),
                       "form": "nasal_folded"}
    return sim_p, {"levenshtein_similarity": round(lev_p, 4),
                   "bigram_dice": round(dice_p, 4),
                   "form": "phonemic"}


def cognate_score(word_a: str, word_b: str) -> Optional[Dict[str, object]]:
    """Transliteration similarity for two surfaces, or None if incomparable.

    Returns ``{"similarity", "scores", "script", "a", "b"}``. ``None`` means the
    scripts are not comparable by this method -- we do not claim cognates across
    Latin and Devanagari, because the romanisation would be our own invention.
    """
    na, nb = normalise(word_a), normalise(word_b)
    if na.script != nb.script:
        return None
    if na.script not in PHONEMISABLE_SCRIPTS:
        return None
    sim, detail = transliteration_similarity(na, nb)
    return {"similarity": round(sim, 4), "scores": detail,
            "script": na.script, "a": na, "b": nb}


# --------------------------------------------------------------------------
# Result types
# --------------------------------------------------------------------------

@dataclass(frozen=True)
class NormalisedWord:
    raw: str
    nfc: str
    script: str
    ortho: str
    ortho_folded: str
    phonemic: str
    folded: str
    folds: Tuple[str, ...] = ()

    def to_dict(self) -> Dict[str, object]:
        return {
            "raw": self.raw,
            "nfc": self.nfc,
            "script": self.script,
            "ortho": self.ortho,
            "ortho_folded": self.ortho_folded,
            "phonemic": self.phonemic,
            "folded": self.folded,
            "folds": list(self.folds),
        }


@dataclass(frozen=True)
class Evidence:
    kind: str
    support: float
    detail: str
    data: Dict[str, object] = field(default_factory=dict, compare=False)

    def to_dict(self) -> Dict[str, object]:
        out = {"kind": self.kind, "support": round(self.support, 4), "detail": self.detail}
        if self.data:
            out["data"] = self.data
        return out


@dataclass(frozen=True)
class WordAlignment:
    source_word: str
    target_word: str
    source_lang: str
    target_lang: str
    concept: Optional[str]
    score: float
    band: str
    evidence: Tuple[Evidence, ...]

    @property
    def kinds(self) -> Tuple[str, ...]:
        return tuple(e.kind for e in self.evidence)

    def to_dict(self) -> Dict[str, object]:
        return {
            "source": {"language": self.source_lang, "word": self.source_word},
            "target": {"language": self.target_lang, "word": self.target_word},
            "concept": self.concept,
            "score": round(self.score, 4),
            "band": self.band,
            "evidence": [e.to_dict() for e in self.evidence],
        }


@dataclass(frozen=True)
class Refusal:
    """A pair that was considered and deliberately *not* scored."""

    source_word: str
    target_word: Optional[str]
    source_lang: str
    target_lang: str
    reasons: Tuple[str, ...]
    similarity: Optional[float] = None

    def to_dict(self) -> Dict[str, object]:
        out = {
            "source": {"language": self.source_lang, "word": self.source_word},
            "target": {"language": self.target_lang, "word": self.target_word},
            "refused": True,
            "reasons": list(self.reasons),
        }
        if self.similarity is not None:
            out["closest_cognate_similarity"] = round(self.similarity, 4)
        return out


def band_for(score: float) -> str:
    if score >= BAND_HIGH:
        return "high"
    if score >= BAND_MEDIUM:
        return "medium"
    if score >= ALIGN_MIN_SCORE:
        return "low"
    return "refused"


def sentence_band(score: float, min_score: float = SENT_MIN_SCORE) -> str:
    """Band for a sentence pair: the sentence floor is not the word floor."""
    if score < min_score:
        return "refused"
    if score >= BAND_HIGH:
        return "high"
    if score >= BAND_MEDIUM:
        return "medium"
    return "low"


def _noisy_or(supports: Sequence[float]) -> float:
    remaining = 1.0
    for s in supports:
        remaining *= (1.0 - max(0.0, min(1.0, s)))
    return 1.0 - remaining


# --------------------------------------------------------------------------
# Word alignment
# --------------------------------------------------------------------------

def score_word_pair(
    word_a: str,
    word_b: str,
    lang_a: str,
    lang_b: str,
    concept_a: Optional[str] = None,
    concept_b: Optional[str] = None,
    freq_a: float = 0.0,
    freq_b: float = 0.0,
    min_score: float = ALIGN_MIN_SCORE,
):
    """Score one candidate word pair, returning ``WordAlignment`` or ``Refusal``.

    The returned object always carries the evidence list. A pair with no shared
    concept id is always refused: the cognate and orthography channels can raise
    or lower confidence in a concept-anchored alignment, but they never create
    one by themselves. A pair with no substantive evidence (or a score under
    ``min_score``) is likewise refused.
    """
    na, nb = normalise(word_a), normalise(word_b)
    evidence: List[Evidence] = []
    reasons: List[str] = []
    best_similarity: Optional[float] = None

    concept = None
    if concept_a is not None and concept_b is not None:
        if concept_a == concept_b:
            concept = concept_a
            mean_freq = (float(freq_a) + float(freq_b)) / 2.0
            support = min(CONCEPT_SUPPORT_CAP,
                          CONCEPT_SUPPORT_BASE + CONCEPT_SUPPORT_FREQ * mean_freq)
            evidence.append(Evidence(
                "concept", support,
                "both lexemes declare concept %r" % concept_a,
                {"concept": concept_a, "mean_frequency": round(mean_freq, 4)},
            ))
        else:
            reasons.append(
                "concept_mismatch: %s=%r, %s=%r" % (lang_a, concept_a, lang_b, concept_b)
            )
    else:
        reasons.append("concept_unknown: at least one lexeme has no concept id")

    # -- orthography: same script, same spelling after surface folding only
    if na.script == nb.script and na.ortho:
        if na.nfc == nb.nfc:
            detail = "identical surface form in the same script (%s)" % na.script
            evidence.append(Evidence(
                "orthography", ORTHOGRAPHY_SUPPORT, detail,
                {"ortho": na.ortho, "level": "surface"},
            ))
        elif na.ortho_folded == nb.ortho_folded:
            detail = "same spelling after %s" % (
                ", ".join(sorted(set(na.folds) | set(nb.folds))) or "NFC"
            )
            evidence.append(Evidence(
                "orthography", ORTHOGRAPHY_SUPPORT, detail,
                {"ortho_folded": na.ortho_folded, "a_nfc": na.nfc, "b_nfc": nb.nfc,
                 "level": "surface_folded"},
            ))

    # -- cognate: same script, transliteration similarity
    if na.script != nb.script:
        reasons.append(
            "scripts_not_comparable: %s vs %s (no cross-script cognate claim is made)"
            % (na.script, nb.script)
        )
    elif na.script not in PHONEMISABLE_SCRIPTS:
        reasons.append("script_not_phonemisable: %s" % na.script)
    elif (na.folded and nb.folded
          and na.folded[0] != nb.folded[0]):
        # Conservative gate: a shared initial phoneme is required, so that
        # anagrams and reversals (माँ / आमा) are not read as cognates.
        reasons.append(
            "cognate_initial_phoneme_mismatch: %r vs %r"
            % (na.folded[0], nb.folded[0])
        )
    else:
        sim, sim_detail = transliteration_similarity(na, nb)
        best_similarity = sim
        if sim >= COGNATE_MIN_SIM:
            support = min(0.92, COGNATE_SUPPORT_BASE + COGNATE_SUPPORT_SIM * sim)
            evidence.append(Evidence(
                "cognate", support,
                "transliteration similarity %.3f (lev %.3f, dice %.3f, %s)"
                % (sim, sim_detail["levenshtein_similarity"], sim_detail["bigram_dice"],
                   sim_detail["form"]),
                {"similarity": round(sim, 4),
                 "phonemic_a": na.phonemic, "phonemic_b": nb.phonemic,
                 "folded_a": na.folded, "folded_b": nb.folded,
                 **sim_detail},
            ))
        else:
            reasons.append(
                "cognate_similarity_below_threshold: %.3f < %.2f" % (sim, COGNATE_MIN_SIM)
            )

    # -- supporting evidence, never sufficient on its own
    script_match = na.script == nb.script
    evidence.append(Evidence(
        "script", 0.0,
        "same script: %s" % na.script if script_match else
        "different scripts: %s vs %s" % (na.script, nb.script),
        {"a": na.script, "b": nb.script},
    ))
    evidence.append(Evidence(
        "frequency", 0.0,
        "lexicon frequency %s=%s, %s=%s" % (lang_a, freq_a, lang_b, freq_b),
        {"source": freq_a, "target": freq_b, "source_language": lang_a,
         "target_language": lang_b},
    ))

    # Form similarity is corroboration, never a claim of equivalence on its own:
    # राजा/रात and नाम/नमक are near-identical spellings with unrelated meanings.
    if concept is None:
        sim_note = ("" if best_similarity is None
                    else " (closest form similarity %.3f)" % best_similarity)
        reasons.append(
            "form_only_no_concept_anchor: no shared concept id, so spelling "
            "similarity alone is not enough to align%s" % sim_note
        )
        return Refusal(word_a, word_b, lang_a, lang_b,
                       tuple(sorted(set(reasons))), best_similarity)

    substantive = [e for e in evidence if e.kind in SUBSTANTIVE_KINDS]
    if not substantive:
        if not reasons:
            reasons.append("no_substantive_evidence")
        return Refusal(word_a, word_b, lang_a, lang_b,
                       tuple(sorted(set(reasons))), best_similarity)

    score = _noisy_or([e.support for e in substantive])
    if script_match:
        score = min(SCORE_CEILING, score + SCRIPT_BONUS)
    score = round(min(SCORE_CEILING, score), 4)

    if score < min_score:
        reasons.append("score_below_threshold: %.4f < %.2f" % (score, min_score))
        return Refusal(word_a, word_b, lang_a, lang_b,
                       tuple(sorted(set(reasons))), best_similarity)

    evidence.sort(key=lambda e: (EVIDENCE_KINDS.index(e.kind), -e.support))
    return WordAlignment(
        source_word=word_a, target_word=word_b,
        source_lang=lang_a, target_lang=lang_b,
        concept=concept, score=score, band=band_for(score),
        evidence=tuple(evidence),
    )


@dataclass(frozen=True)
class PairAlignment:
    """All word alignments (and refusals) found between two language packs."""

    source_lang: str
    target_lang: str
    source_script: str
    target_script: str
    alignments: Tuple[WordAlignment, ...]
    refusals: Tuple[Refusal, ...]
    unaligned_source: Tuple[str, ...]
    unaligned_target: Tuple[str, ...]
    concept_pairs: int
    suppressed_refusals: int = 0
    cross_concept_matches: int = 0

    def to_dict(self) -> Dict[str, object]:
        return {
            "source_lang": self.source_lang,
            "target_lang": self.target_lang,
            "source_script": self.source_script,
            "target_script": self.target_script,
            "concept_pairs": self.concept_pairs,
            "alignments": [a.to_dict() for a in self.alignments],
            "refusals": [r.to_dict() for r in self.refusals],
            "unaligned_source": list(self.unaligned_source),
            "unaligned_target": list(self.unaligned_target),
            "suppressed_refusals": self.suppressed_refusals,
            "cross_concept_matches_not_claimed": self.cross_concept_matches,
        }


def align_packs(
    pack_a: bridge.Pack,
    pack_b: bridge.Pack,
    min_score: float = ALIGN_MIN_SCORE,
    scan_cognate_only: bool = False,
) -> PairAlignment:
    """Align two packs word by word.

    Only pairs that share a concept id are scored into ``alignments``. A pair
    whose concepts differ is *never* promoted to an alignment on the strength of
    spelling, however similar it looks: ``राजा``/``रात`` and ``नाम``/``नमक`` are
    near-identical Devanagari forms with unrelated meanings, and claiming them
    would be a fabricated cognate. Form-only matches are reported separately by
    :func:`cognate_candidates`, labelled unverified.

    ``scan_cognate_only=True`` scores cross-concept pairs as well; the results go
    into ``refusals``/``alignments`` for inspection only and are not used by the
    report.
    """
    lex_a = sorted(pack_a.lexicon, key=lambda lx: (lx.word, lx.concept))
    lex_b = sorted(pack_b.lexicon, key=lambda lx: (lx.word, lx.concept))
    by_concept_b: Dict[str, List[bridge.Lexeme]] = {}
    for lx in lex_b:
        by_concept_b.setdefault(lx.concept, []).append(lx)

    alignments: List[WordAlignment] = []
    refusals: List[Refusal] = []
    aligned_a: Dict[str, int] = {}
    aligned_b: Dict[str, int] = {}
    suppressed = 0
    concept_pairs = 0
    scanned = 0

    for la in lex_a:
        candidates = list(by_concept_b.get(la.concept, []))
        if scan_cognate_only:
            for lb in lex_b:
                if lb.concept != la.concept:
                    candidates.append(lb)
        if not candidates:
            refusals.append(Refusal(
                la.word, None, pack_a.code, pack_b.code,
                ("no_concept_match: concept %r absent from pack %r" % (la.concept, pack_b.code),),
            ))
            continue
        for lb in candidates:
            if lb.concept == la.concept:
                concept_pairs += 1
            result = score_word_pair(
                la.word, lb.word, pack_a.code, pack_b.code,
                concept_a=la.concept, concept_b=lb.concept,
                freq_a=la.frequency, freq_b=lb.frequency,
                min_score=min_score,
            )
            if isinstance(result, WordAlignment):
                if lb.concept == la.concept:
                    alignments.append(result)
                    aligned_a[la.word] = aligned_a.get(la.word, 0) + 1
                    aligned_b[lb.word] = aligned_b.get(lb.word, 0) + 1
                else:
                    scanned += 1
            else:
                keep = (
                    lb.concept == la.concept
                    or (result.similarity is not None
                        and result.similarity >= NEAR_MISS_SIMILARITY)
                )
                if keep:
                    refusals.append(result)
                else:
                    suppressed += 1

    alignments.sort(key=lambda a: (-a.score, a.source_word, a.target_word))
    refusals.sort(key=lambda r: (r.source_word, r.target_word or ""))
    unaligned_source = tuple(sorted(la.word for la in lex_a if la.word not in aligned_a))
    unaligned_target = tuple(sorted(lb.word for lb in lex_b if lb.word not in aligned_b))

    return PairAlignment(
        source_lang=pack_a.code, target_lang=pack_b.code,
        source_script=pack_a.script, target_script=pack_b.script,
        alignments=tuple(alignments), refusals=tuple(refusals),
        unaligned_source=unaligned_source, unaligned_target=unaligned_target,
        concept_pairs=concept_pairs, suppressed_refusals=suppressed,
        cross_concept_matches=scanned,
    )


#: Form-only matches are reported as candidates for review above this bar. They
#: are never alignments: identical spelling does not imply identical meaning.
COGNATE_CANDIDATE_SIM = 0.90


def cognate_candidates(
    pack_a: bridge.Pack,
    pack_b: bridge.Pack,
    min_similarity: float = COGNATE_CANDIDATE_SIM,
) -> List[Dict[str, object]]:
    """Form-similar word pairs across two packs, offered for human review.

    This is the "transliteration similarity" channel used as a *finder*, not as
    a judge. Nothing here is called an alignment; every row says so, carries the
    measured similarity and says whether the concept table already agrees.
    """
    if pack_a.script != pack_b.script or pack_a.script not in PHONEMISABLE_SCRIPTS:
        return []
    out: List[Dict[str, object]] = []
    for la in sorted(pack_a.lexicon, key=lambda lx: (lx.word, lx.concept)):
        for lb in sorted(pack_b.lexicon, key=lambda lx: (lx.word, lx.concept)):
            if lb.concept == la.concept:
                continue
            scored = cognate_score(la.word, lb.word)
            if scored is None or scored["similarity"] < min_similarity:
                continue
            out.append({
                "source": {"language": pack_a.code, "word": la.word, "concept": la.concept},
                "target": {"language": pack_b.code, "word": lb.word, "concept": lb.concept},
                "similarity": scored["similarity"],
                "relation": "form_only_unverified",
                "note": "spelling similarity across different concepts; not an alignment",
            })
    out.sort(key=lambda r: (-r["similarity"], r["source"]["word"], r["target"]["word"]))
    return out


# --------------------------------------------------------------------------
# Sentence alignment
# --------------------------------------------------------------------------

@dataclass(frozen=True)
class SentenceAlignment:
    pair_id: int
    source: str
    target: str
    score: float
    band: str
    length_ratio: float
    in_length_band: bool
    evidence: Tuple[Evidence, ...]

    def to_dict(self) -> Dict[str, object]:
        return {
            "id": self.pair_id,
            "score": round(self.score, 4),
            "band": self.band,
            "length_ratio": round(self.length_ratio, 4),
            "in_length_band": self.in_length_band,
            "evidence": [e.to_dict() for e in self.evidence],
        }


def _keep_char(ch: str) -> bool:
    """Keep letters, digits and combining marks (Devanagari matras are marks)."""
    return ch.isalnum() or unicodedata.category(ch).startswith("M")


def _sentence_tokens(text: str) -> List[str]:
    cleaned = unicodedata.normalize("NFC", text)
    out = []
    for raw in cleaned.replace("\u0964", " ").replace("\u0965", " ").split():
        tok = "".join(ch for ch in raw if _keep_char(ch))
        if tok:
            out.append(tok)
    return out


def _char_trigrams(text: str) -> Dict[str, int]:
    s = "".join(ch for ch in unicodedata.normalize("NFC", text).lower() if _keep_char(ch))
    counts: Dict[str, int] = {}
    for i in range(max(1, len(s) - 2)):
        tri = s[i:i + 3]
        counts[tri] = counts.get(tri, 0) + 1
    return counts


def _dice_counts(a: Dict[str, int], b: Dict[str, int]) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    overlap = sum(min(a[k], b[k]) for k in a if k in b)
    total = sum(a.values()) + sum(b.values())
    return 0.0 if total == 0 else (2.0 * overlap) / total


def _concept_set(tokens: Iterable[str], lexicon: Dict[str, str]) -> set:
    out = set()
    for tok in tokens:
        cid = lexicon.get(tok)
        if cid:
            out.add(cid)
    return out


def _romanised_tokens(text: str) -> List[str]:
    """Per-token phonemic skeleton, with a trailing inherent vowel trimmed.

    Trimming approximates schwa deletion, so ``अर्जुन`` (arjuna) and ``Arjun``
    (arjun) compare equal. Tokens are kept separate: matching across a word
    boundary produced false hits (…पाठ था… contains the letters of "that").
    """
    out: List[str] = []
    for tok in _sentence_tokens(text):
        sk = normalise(tok).folded
        if len(sk) > 3 and sk.endswith("a"):
            sk = sk[:-1]
        if sk:
            out.append(sk)
    return out


def _transliteration_overlap(source: str, target: str) -> Tuple[float, List[str]]:
    """Fraction of content tokens that re-surface in the other sentence.

    Catches names and loans shared across a script boundary (Arjun / अर्जुन).
    Compared as whole romanised tokens, both directions, better one wins.
    """
    src_all = _romanised_tokens(source)
    tgt_all = _romanised_tokens(target)
    src = [t for t in src_all if len(t) >= SENT_TRANSLIT_MIN_TOKEN]
    tgt = [t for t in tgt_all if len(t) >= SENT_TRANSLIT_MIN_TOKEN]
    tgt_set = set(tgt_all)
    src_set = set(src_all)
    fwd = sorted({t for t in src if t in tgt_set})
    bwd = sorted({t for t in tgt if t in src_set})
    fwd_score = len(fwd) / len(src) if src else 0.0
    bwd_score = len(bwd) / len(tgt) if tgt else 0.0
    if bwd_score > fwd_score:
        return round(bwd_score, 4), bwd
    return round(fwd_score, 4), fwd


def align_sentence(
    source: str,
    target: str,
    source_lexicon: Optional[Dict[str, str]] = None,
    target_lexicon: Optional[Dict[str, str]] = None,
    pair_id: int = 0,
    min_score: float = SENT_MIN_SCORE,
) -> SentenceAlignment:
    """Score one sentence pair on concept overlap, transliteration overlap,
    character overlap (same script only) and a length-ratio check.

    ``*_lexicon`` maps a surface token to a concept id; it lets the overlap be
    measured on *meaning* where the packs cover the word, instead of on spelling.
    Every component is reported in ``evidence`` whether or not it helped.
    """
    src_tokens = _sentence_tokens(source)
    tgt_tokens = _sentence_tokens(target)
    src_script = script_of("".join(src_tokens))
    tgt_script = script_of("".join(tgt_tokens))

    cs = _concept_set(src_tokens, source_lexicon or {})
    ct = _concept_set(tgt_tokens, target_lexicon or {})
    shared = sorted(cs & ct)
    concept_overlap = (len(shared) / min(len(cs), len(ct))) if (cs and ct) else 0.0

    translit_overlap, translit_hits = _transliteration_overlap(source, target)

    same_script = src_script == tgt_script
    char_dice: Optional[float]
    if same_script:
        char_dice = _dice_counts(_char_trigrams(source), _char_trigrams(target))
    else:
        char_dice = None

    src_chars = max(1, len("".join(ch for ch in source if _keep_char(ch))))
    tgt_chars = max(1, len("".join(ch for ch in target if _keep_char(ch))))
    length_ratio = tgt_chars / src_chars
    in_band = LENGTH_RATIO_MIN <= length_ratio <= LENGTH_RATIO_MAX
    if in_band:
        length_score = 1.0
    else:
        band_width = LENGTH_RATIO_MAX - LENGTH_RATIO_MIN
        excess = (LENGTH_RATIO_MIN - length_ratio) if length_ratio < LENGTH_RATIO_MIN \
            else (length_ratio - LENGTH_RATIO_MAX)
        length_score = max(0.0, 1.0 - excess / band_width)

    components: List[Tuple[str, float, float]] = [
        ("concept_overlap", concept_overlap, SENT_WEIGHT_CONCEPT),
        ("transliteration_overlap", translit_overlap, SENT_WEIGHT_TRANSLIT),
        ("length_ratio", length_score, SENT_WEIGHT_LENGTH),
    ]
    if char_dice is not None:
        components.append(("char_overlap", char_dice, SENT_WEIGHT_CHAR))
    total_weight = sum(w for _, _, w in components)
    score = round(sum(v * w for _, v, w in components) / total_weight, 4)

    evidence: List[Evidence] = [
        Evidence(
            "concept_overlap", round(concept_overlap, 4),
            "concept overlap %d shared id(s); %d/%d tokens covered by the packs"
            % (len(shared), len(cs), len(ct)),
            {"shared_concepts": shared, "source_concepts": len(cs),
             "target_concepts": len(ct), "weight": SENT_WEIGHT_CONCEPT},
        ),
        Evidence(
            "transliteration_overlap", translit_overlap,
            "%d token(s) re-surface in the other sentence's romanisation"
            % len(translit_hits),
            {"hits": translit_hits, "weight": SENT_WEIGHT_TRANSLIT},
        ),
        Evidence(
            "char_overlap", round(char_dice, 4) if char_dice is not None else 0.0,
            ("character-trigram Dice %.3f" % char_dice) if char_dice is not None
            else "not defined: %s vs %s" % (src_script, tgt_script),
            {"char_dice": round(char_dice, 4) if char_dice is not None else None,
             "defined": char_dice is not None, "weight": SENT_WEIGHT_CHAR},
        ),
        Evidence(
            "length_ratio", round(length_score, 4),
            "length ratio %.3f (%s band %.2f-%.2f)"
            % (length_ratio, "inside" if in_band else "outside",
               LENGTH_RATIO_MIN, LENGTH_RATIO_MAX),
            {"length_ratio": round(length_ratio, 4), "in_band": in_band,
             "source_chars": src_chars, "target_chars": tgt_chars,
             "weight": SENT_WEIGHT_LENGTH},
        ),
    ]

    return SentenceAlignment(
        pair_id=pair_id, source=source, target=target, score=score,
        band=sentence_band(score, min_score), length_ratio=round(length_ratio, 4),
        in_length_band=in_band, evidence=tuple(evidence),
    )


def align_corpus(
    pairs: Sequence[Dict[str, object]],
    pack_source: bridge.Pack,
    pack_target: bridge.Pack,
) -> List[SentenceAlignment]:
    src_lex = {lx.word: lx.concept for lx in pack_source.lexicon}
    tgt_lex = {lx.word: lx.concept for lx in pack_target.lexicon}
    out = []
    for row in pairs:
        out.append(align_sentence(
            str(row["source"]), str(row["target"]),
            src_lex, tgt_lex, pair_id=int(row.get("id", 0)),
        ))
    return out


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------

#: Pairs the shipped data can support, and why the others are not attempted.
SUPPORTED_PAIRS = (
    ("en", "hi"),   # concept path only: Latin vs Devanagari gives no cognate claim
    ("hi", "mr"),
    ("hi", "ne"),
    ("hi", "sa"),
    ("hi", "bho"),
)


def _pair_word_block(pair: PairAlignment) -> Dict[str, object]:
    by_evidence: Dict[str, int] = {k: 0 for k in EVIDENCE_KINDS}
    by_band: Dict[str, int] = {"high": 0, "medium": 0, "low": 0}
    concept_matched = 0
    cognate_corroborated = 0
    orthography_confirmed = 0
    score_sum = 0.0
    for a in pair.alignments:
        for kind in a.kinds:
            by_evidence[kind] = by_evidence.get(kind, 0) + 1
        by_band[a.band] = by_band.get(a.band, 0) + 1
        score_sum += a.score
        if "concept" in a.kinds:
            concept_matched += 1
        if "cognate" in a.kinds:
            cognate_corroborated += 1
        if "orthography" in a.kinds:
            orthography_confirmed += 1
    n = len(pair.alignments)
    failures = [r.to_dict() for r in pair.refusals
                if r.source_word in pair.unaligned_source]
    return {
        "source_lexicon": None,  # filled by caller
        "aligned": n,
        "concept_matched": concept_matched,
        "cognate_corroborated": cognate_corroborated,
        "orthography_confirmed": orthography_confirmed,
        "by_evidence": by_evidence,
        "by_band": by_band,
        "mean_score": round(score_sum / n, 4) if n else 0.0,
        "unaligned_source": list(pair.unaligned_source),
        "unaligned_target": list(pair.unaligned_target),
        "failures": failures[:12],
        "suppressed_refusals": pair.suppressed_refusals,
    }


def build_report(
    packs: Optional[Dict[str, bridge.Pack]] = None,
    corpus: Optional[Sequence[Dict[str, object]]] = None,
    pairs: Sequence[Tuple[str, str]] = SUPPORTED_PAIRS,
) -> Dict[str, object]:
    """Build the alignment report as a JSON-serialisable dict. Deterministic."""
    packs = packs if packs is not None else bridge.load_packs()
    corpus = corpus if corpus is not None else bridge.load_corpus()
    concepts = bridge.load_concepts()

    language_pairs: List[Dict[str, object]] = []
    unsupported: List[Dict[str, object]] = []
    total_alignments = 0
    total_refusals = 0

    for src, tgt in sorted(pairs):
        if src not in packs or tgt not in packs:
            unsupported.append({"source": src, "target": tgt,
                                "reason": "missing_pack"})
            continue
        pa, pb = packs[src], packs[tgt]
        if not pa.lexicon or not pb.lexicon:
            unsupported.append({"source": src, "target": tgt,
                                "reason": "empty_lexicon_in_at_least_one_pack"})
            continue
        result = align_packs(pa, pb)
        block = _pair_word_block(result)
        block["source_lexicon"] = len(pa.lexicon)
        block["target_lexicon"] = len(pb.lexicon)
        block["concept_pairs"] = result.concept_pairs
        block["scripts"] = [pa.script, pb.script]
        cognate_eligible = pa.script == pb.script and pa.script in PHONEMISABLE_SCRIPTS
        candidates = cognate_candidates(pa, pb)
        language_pairs.append({
            "source": src, "target": tgt,
            "scripts": [pa.script, pb.script],
            "cognate_eligible": cognate_eligible,
            "words": block,
            "cognate_candidates": {
                "similarity_floor": COGNATE_CANDIDATE_SIM,
                "count": len(candidates),
                "note": ("form-similar pairs across different concepts; offered for "
                         "review, never counted as alignments"),
                "examples": [
                    {"source_word": c["source"]["word"],
                     "target_word": c["target"]["word"],
                     "source_concept": c["source"]["concept"],
                     "target_concept": c["target"]["concept"],
                     "similarity": c["similarity"]}
                    for c in candidates[:5]
                ],
            },
            "sentences": None,
        })
        total_alignments += len(result.alignments)
        total_refusals += len(result.refusals)

    # Pairs the data cannot support, recorded with the reason rather than guessed.
    all_codes = sorted(packs)
    for src, tgt in [("hi", "ta"), ("hi", "fr"), ("en", "mr"), ("mr", "ne")]:
        if src in packs and tgt in packs:
            unsupported.append({
                "source": src, "target": tgt,
                "reason": ("no_shared_concept_ids: one pack has an empty lexicon, so "
                           "nothing can be aligned"
                           if not (packs[src].lexicon and packs[tgt].lexicon)
                           else "outside_supported_pair_set: this build reports en<->hi "
                                "and hi<->{mr,ne,sa,bho}; no claim is made either way"),
            })

    sentences_block: Optional[Dict[str, object]] = None
    if corpus:
        sent_pairs = align_corpus(corpus, packs["en"], packs["hi"])
        bands = {"high": 0, "medium": 0, "low": 0}
        in_band = 0
        ratios = []
        for sp in sent_pairs:
            bands[sp.band] = bands.get(sp.band, 0) + 1
            in_band += 1 if sp.in_length_band else 0
            ratios.append(sp.length_ratio)
        mean = sum(s.score for s in sent_pairs) / len(sent_pairs)
        sentences_block = {
            "source": "en", "target": "hi",
            "corpus": "tests/data/narrative-corpus.json",
            "pairs": len(sent_pairs),
            "by_band": bands,
            "mean_score": round(mean, 4),
            "min_score": round(min(s.score for s in sent_pairs), 4),
            "max_score": round(max(s.score for s in sent_pairs), 4),
            "in_length_band": in_band,
            "length_ratio_range": [round(min(ratios), 4), round(max(ratios), 4)],
            "per_pair": [s.to_dict() for s in sent_pairs],
        }
        for lp in language_pairs:
            if lp["source"] == "en" and lp["target"] == "hi":
                lp["sentences"] = {
                    "pairs": sentences_block["pairs"],
                    "mean_score": sentences_block["mean_score"],
                    "by_band": sentences_block["by_band"],
                    "in_length_band": sentences_block["in_length_band"],
                }

    return {
        "schema": "polyglot-alignment-report/1",
        "generator": "python3 -m polyglot align --report",
        "engine_version": "5.1.0",
        "thresholds": {
            "align_min_score": ALIGN_MIN_SCORE,
            "band_high": BAND_HIGH,
            "band_medium": BAND_MEDIUM,
            "cognate_min_similarity": COGNATE_MIN_SIM,
            "length_ratio_band": [LENGTH_RATIO_MIN, LENGTH_RATIO_MAX],
            "sentence_min_score": SENT_MIN_SCORE,
            "sentence_weights": {"concept_overlap": SENT_WEIGHT_CONCEPT,
                                 "transliteration_overlap": SENT_WEIGHT_TRANSLIT,
                                 "char_overlap": SENT_WEIGHT_CHAR,
                                 "length_ratio": SENT_WEIGHT_LENGTH},
        },
        "inputs": {
            "concepts": len(concepts),
            "packs": {code: len(packs[code].lexicon) for code in sorted(packs)},
            "corpus_pairs": len(corpus),
        },
        "summary": {
            "language_pairs_reported": len(language_pairs),
            "word_alignments": total_alignments,
            "word_refusals": total_refusals,
            "unsupported_pairs": len(unsupported),
            "sentence_pairs": len(corpus),
        },
        "language_pairs": language_pairs,
        "unsupported_pairs": unsupported,
        "sentences": sentences_block,
    }
