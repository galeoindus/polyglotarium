"""The six-dimension translation quality rubric.

Every dimension is scored 0-3 against the written criterion in :data:`CRITERIA`
and every score must arrive with the evidence that produced it.  A score with an
empty evidence tuple is a bug: :func:`score_case` refuses to emit one.

The rubric judges a *pair*: the reference (gold) translation and the hypothesis
the engine produced, both in the target language.  Nothing here consults the
source sentence, so it works identically for ``en-hi`` and ``hi-en``.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Iterable, Mapping, Sequence

MAX_SCORE = 3
MAX_TOTAL = 18

DIMENSIONS: tuple[str, ...] = (
    "meaning",
    "order",
    "morphology",
    "lexicon",
    "orthography",
    "idiomaticity",
)

DIMENSION_TITLES: dict[str, str] = {
    "meaning": "meaning preserved",
    "order": "word order / syntax",
    "morphology": "morphology & agreement",
    "lexicon": "lexicon coverage",
    "orthography": "script & orthography",
    "idiomaticity": "idiomaticity",
}

#: The written criterion for each score of each dimension.  This table *is* the
#: rubric; the scorers below are only its mechanical application.
CRITERIA: dict[str, dict[int, str]] = {
    "meaning": {
        0: "Nothing of the reference content survives, or there is no translation at all.",
        1: "Roughly half the reference content is recognisable; a reader would lose the gist.",
        2: "The gist survives; one or two content words are wrong, missing or added.",
        3: "Every reference content word is present and nothing extraneous is introduced.",
    },
    "order": {
        0: "Constituent order is scrambled, or too little overlap exists to judge it.",
        1: "Over half the shared constituents appear in a different relative order.",
        2: "The order is largely right; at most a few constituents are transposed.",
        3: "Shared constituents appear in the same relative order as the reference.",
    },
    "morphology": {
        0: "Aligned words carry different inflections almost everywhere, or none align.",
        1: "A third or more of the aligned words disagree in inflection.",
        2: "Inflection matches for most aligned words; a few endings disagree.",
        3: "Every aligned word carries the reference's inflection and agreement.",
    },
    "lexicon": {
        0: "Half or more of the output tokens are absent from the language pack.",
        1: "Between 60% and 85% of output tokens are covered by the pack.",
        2: "Most output tokens are covered; a few out-of-vocabulary forms remain.",
        3: "Every output token is covered by the pack's lexicon or its closed classes.",
    },
    "orthography": {
        0: "The output is empty or written in the wrong script throughout.",
        1: "Several orthographic conventions are broken (script, spacing, terminator).",
        2: "One orthographic convention is broken.",
        3: "Target script, spacing and sentence punctuation are all correct.",
    },
    "idiomaticity": {
        0: "The output is a word-for-word calque or an untranslated copy of the source.",
        1: "The output reads as assembled words: missing idioms, wrong clause shape.",
        2: "Reads as a sentence with one idiomatic lapse.",
        3: "The output uses the target's own constructions and fixed expressions.",
    },
}

# ---------------------------------------------------------------------------
# token helpers
# ---------------------------------------------------------------------------

_PUNCT = "।.,!?;:\"'()[]{}“”‘’–—-…"
_EN_STOP = {
    "the", "a", "an", "is", "are", "was", "were", "do", "does", "did",
    "to", "in", "of", "and", "this", "that", "i", "we", "she", "he", "it",
    "they", "my", "please", "at", "on", "from", "with", "be", "am",
}
_HI_STOP = {
    "है", "हैं", "हूँ", "हूं", "था", "थी", "थे", "एक", "को", "में", "से",
    "पर", "और", "यह", "वह", "मैं", "हम", "कृपया", "का", "की", "के",
}

_LATIN_RE = re.compile(r"[A-Za-z]")
_DEV_LETTER_RE = re.compile(r"[\u0904-\u0939\u0958-\u0961\u0972-\u097F]")
_DEV_MATRA_RE = re.compile(r"[\u093E-\u094C\u0962\u0963\u094D]")
_DIGIT_RE = re.compile(r"[0-9\u0966-\u096F]")

SCRIPT_RANGES = {
    "devanagari": (_DEV_LETTER_RE, "Devanagari"),
    "latin": (_LATIN_RE, "Latin"),
}


def normalise(text: str) -> str:
    """Unicode-normalise and collapse whitespace.  Deterministic."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text or "")).strip()


def tokens(text: str) -> list[str]:
    """Whitespace tokens with edge punctuation removed, punctuation-only dropped."""
    out: list[str] = []
    for raw in normalise(text).split(" "):
        tok = raw.strip(_PUNCT)
        if tok:
            out.append(tok)
    return out


def canon(token: str) -> str:
    """A crude lemma key: the first four characters.

    Long enough to keep distinct Devanagari stems apart, short enough that
    ``लड़का``/``लड़की`` and ``walk``/``walked`` land in the same bucket so the
    morphology dimension can compare their endings instead of calling both words
    missing.
    """
    tok = normalise(token).lower()
    return tok if len(tok) <= 4 else tok[:4]


def _is_stop(tok: str) -> bool:
    low = tok.lower()
    return low in _EN_STOP or tok in _HI_STOP


def content_tokens(text: str) -> list[str]:
    toks = tokens(text)
    kept = [t for t in toks if not _is_stop(t)]
    return kept or toks


def _suffix_pair(gold: str, hyp: str) -> tuple[str, str, str] | None:
    """Return (stem, gold_suffix, hyp_suffix) when the two words share a stem."""
    g, h = normalise(gold).lower(), normalise(hyp).lower()
    n = 0
    while n < min(len(g), len(h)) and g[n] == h[n]:
        n += 1
    if n < 2 or n < min(len(g), len(h)) // 2:
        return None
    return g[:n], g[n:], h[n:]


@dataclass(frozen=True)
class DimensionScore:
    dimension: str
    score: int
    evidence: tuple[str, ...]

    def as_dict(self) -> dict:
        return {
            "score": self.score,
            "max": MAX_SCORE,
            "criterion": CRITERIA[self.dimension][self.score],
            "evidence": list(self.evidence),
        }


@dataclass(frozen=True)
class CaseScore:
    total: int
    dimensions: Mapping[str, DimensionScore]
    failed: tuple[str, ...] = field(default_factory=tuple)

    @property
    def percent(self) -> float:
        return round(100.0 * self.total / MAX_TOTAL, 2)

    def as_dict(self) -> dict:
        return {
            "total": self.total,
            "max_total": MAX_TOTAL,
            "percent": self.percent,
            "failed_dimensions": list(self.failed),
            "dimensions": {d: self.dimensions[d].as_dict() for d in DIMENSIONS},
        }


# ---------------------------------------------------------------------------
# alignment
# ---------------------------------------------------------------------------


def _pair(gold: Sequence[str], hyp: Sequence[str]) -> list[tuple[int, int]]:
    """Greedy canonical pairing of gold tokens to hypothesis tokens, in order.

    Returns ``(gold_index, hyp_index)`` pairs, each hypothesis token used once.
    """
    used: set[int] = set()
    pairs: list[tuple[int, int]] = []
    for i, g in enumerate(gold):
        key = canon(g)
        for j, h in enumerate(hyp):
            if j in used:
                continue
            if canon(h) == key:
                used.add(j)
                pairs.append((i, j))
                break
    return pairs


def _inversions(pairs: Sequence[tuple[int, int]]) -> tuple[int, int, tuple[int, int] | None]:
    inversions = 0
    comparable = 0
    first: tuple[int, int] | None = None
    for a in range(len(pairs)):
        for b in range(a + 1, len(pairs)):
            if pairs[a][0] == pairs[b][0]:
                continue
            comparable += 1
            if pairs[a][1] > pairs[b][1]:
                inversions += 1
                if first is None:
                    first = (pairs[a][0], pairs[b][0])
    return inversions, comparable, first


# ---------------------------------------------------------------------------
# dimensions
# ---------------------------------------------------------------------------


def score_meaning(gold: str, hyp: str) -> DimensionScore:
    if not normalise(hyp):
        return DimensionScore("meaning", 0, ("the translation is empty; no content survives",))
    g = content_tokens(gold)
    h = content_tokens(hyp)
    if not g:
        return DimensionScore("meaning", 0, ("the reference has no content tokens to compare against",))
    g_can = [canon(t) for t in g]
    h_can = [canon(t) for t in h]
    covered_g = [i for i, c in enumerate(g_can) if c in h_can]
    covered_h = [j for j, c in enumerate(h_can) if c in g_can]
    coverage = len(covered_g) / len(g_can)
    precision = len(covered_h) / len(h_can) if h_can else 0.0
    f = 0.0 if coverage + precision == 0 else 2 * coverage * precision / (coverage + precision)

    missing = sorted({g[i] for i in range(len(g)) if i not in set(covered_g)})
    extra = sorted({h[j] for j in range(len(h)) if j not in set(covered_h)})
    evidence = [
        f"reference content covered {len(covered_g)}/{len(g_can)} tokens, "
        f"hypothesis precision {len(covered_h)}/{len(h_can)} (F1={f:.2f})",
    ]
    if missing:
        evidence.append("missing from the hypothesis: " + ", ".join(missing))
    if extra:
        evidence.append("introduced by the hypothesis: " + ", ".join(extra))

    if f >= 0.90 and coverage >= 0.90 and not extra:
        score = 3
    elif f >= 0.90 and coverage >= 0.90:
        score = 2
    elif f >= 0.70:
        score = 2
    elif f >= 0.40:
        score = 1
    else:
        score = 0
    return DimensionScore("meaning", score, tuple(evidence))


def score_order(gold: str, hyp: str) -> DimensionScore:
    if not normalise(hyp):
        return DimensionScore("order", 0, ("the translation is empty; no order to judge",))
    g, h = tokens(gold), tokens(hyp)
    pairs = _pair(g, h)
    if len(pairs) < 2:
        return DimensionScore(
            "order", 0,
            (f"only {len(pairs)} token(s) align between reference and hypothesis; "
             "constituent order cannot be judged",),
        )
    inversions, comparable, first = _inversions(pairs)
    ratio = 1.0 if comparable == 0 else 1 - inversions / comparable
    evidence = [
        f"{inversions} of {comparable} comparable constituent pairs are in a different "
        f"relative order (agreement {ratio:.2f})",
    ]
    if first is not None:
        gi, gj = first
        evidence.append(
            f"first inversion: reference has {g[gi]!r} before {g[gj]!r}, "
            "the hypothesis reverses them"
        )
    if ratio >= 0.95:
        score = 3
    elif ratio >= 0.80:
        score = 2
    elif ratio >= 0.50:
        score = 1
    else:
        score = 0
    return DimensionScore("order", score, tuple(evidence))


def score_morphology(gold: str, hyp: str) -> DimensionScore:
    if not normalise(hyp):
        return DimensionScore("morphology", 0, ("the translation is empty; no forms to check",))
    g, h = tokens(gold), tokens(hyp)
    pairs = _pair(g, h)
    if len(pairs) < 2:
        return DimensionScore(
            "morphology", 0,
            (f"only {len(pairs)} token(s) align, so inflection cannot be compared",),
        )
    violations: list[str] = []
    checked = 0
    for gi, hj in pairs:
        checked += 1
        if g[gi] == h[hj]:
            continue
        parts = _suffix_pair(g[gi], h[hj])
        if parts is None:
            continue
        stem, gsuf, hsuf = parts
        if gsuf != hsuf:
            violations.append(
                f"inflection differs on {g[gi]!r} vs {h[hj]!r} "
                f"(stem {stem!r}: reference ending {gsuf!r}, hypothesis ending {hsuf!r})"
            )
    ratio = len(violations) / checked if checked else 0.0
    evidence = [f"{len(violations)} of {checked} aligned word pairs disagree in inflection"]
    evidence.extend(violations[:5])
    if not violations:
        score = 3
    elif ratio <= 0.15:
        score = 2
    elif ratio <= 0.35:
        score = 1
    else:
        score = 0
    return DimensionScore("morphology", score, tuple(evidence))


def score_lexicon(hyp: str, known: Iterable[str]) -> DimensionScore:
    known_set = {normalise(k).lower() for k in known}
    toks = tokens(hyp)
    if not toks:
        return DimensionScore("lexicon", 0, ("the translation is empty; nothing to look up",))
    oov: list[str] = []
    covered = 0
    for tok in toks:
        low = tok.lower()
        if low in known_set or _DIGIT_RE.fullmatch(tok) or _is_stop(tok):
            covered += 1
        else:
            oov.append(tok)
    ratio = covered / len(toks)
    evidence = [f"{covered}/{len(toks)} output tokens are covered by the pack lexicon ({ratio:.2f})"]
    if oov:
        shown = ", ".join(sorted(set(oov))[:10])
        more = "" if len(set(oov)) <= 10 else f" (+{len(set(oov)) - 10} more)"
        evidence.append(f"out of vocabulary: {shown}{more}")
    if ratio >= 0.95:
        score = 3
    elif ratio >= 0.85:
        score = 2
    elif ratio >= 0.60:
        score = 1
    else:
        score = 0
    return DimensionScore("lexicon", score, tuple(evidence))


def score_orthography(gold: str, hyp: str, script: str = "devanagari") -> DimensionScore:
    text = normalise(hyp)
    if not text:
        return DimensionScore("orthography", 0, ("the translation is empty; no script to check",))
    letter_re, script_name = SCRIPT_RANGES.get(script.lower(), (_DEV_LETTER_RE, "Devanagari"))
    violations: list[str] = []

    wrong = [t for t in tokens(text) if letter_re.search(t) is None]
    if wrong:
        violations.append(
            f"{len(wrong)} token(s) carry no {script_name} letter (e.g. {', '.join(wrong[:3])})"
        )
    stray = [t for t in tokens(text) if _DEV_MATRA_RE.match(t)]
    if stray:
        violations.append(f"{len(stray)} token(s) begin with a combining mark (e.g. {stray[0]})")
    if "  " in hyp or hyp != hyp.strip():
        violations.append("irregular spacing (leading, trailing or doubled spaces)")
    terminator = "।" if script.lower() == "devanagari" else "."
    if not text.rstrip().endswith(terminator):
        violations.append(f"no sentence-final terminator {terminator!r}")
    if text.count("(") != text.count(")"):
        violations.append("unbalanced parentheses")

    score = max(0, MAX_SCORE - len(violations))
    evidence = [f"target script is {script_name}"]
    evidence.extend(violations if violations else ["no orthographic violation found"])
    return DimensionScore("orthography", score, tuple(evidence))


def score_idiomaticity(
    source: str,
    gold: str,
    hyp: str,
    *,
    idioms: Sequence[Mapping[str, str]] = (),
    script: str = "devanagari",
) -> DimensionScore:
    text = normalise(hyp)
    if not text:
        return DimensionScore("idiomaticity", 0, ("the translation is empty; nothing reads",))
    violations: list[str] = []
    letter_re, script_name = SCRIPT_RANGES.get(script.lower(), (_DEV_LETTER_RE, "Devanagari"))

    # (a) untranslated source material left in the output
    src_tokens = {t.lower() for t in tokens(source)}
    leaked = [t for t in tokens(text) if t.lower() in src_tokens and letter_re.search(t) is None]
    if leaked:
        violations.append(
            "untranslated source words left in the output: " + ", ".join(leaked[:5])
        )

    # (b) a fixed expression the reference uses but the hypothesis does not
    missing_idioms = []
    for idiom in idioms:
        target_form = idiom.get("hi") or idiom.get("target") or ""
        if target_form and target_form in gold and target_form not in text:
            missing_idioms.append(target_form)
    if missing_idioms:
        violations.append(
            "fixed expression in the reference is not reproduced: " + ", ".join(missing_idioms[:3])
        )

    # (c) a token repeated more often than the reference justifies
    g_counts: dict[str, int] = {}
    for t in tokens(gold):
        g_counts[t.lower()] = g_counts.get(t.lower(), 0) + 1
    for tok, count in sorted({t.lower(): tokens(text).count(t.lower()) for t in tokens(text)}.items()):
        if count > g_counts.get(tok, 0) + 1 and count >= 3:
            violations.append(f"token {tok!r} repeats {count} times (reference uses {g_counts.get(tok, 0)})")
            break

    score = max(0, MAX_SCORE - len(violations))
    evidence = [f"target script is {script_name}"]
    evidence.extend(violations if violations else ["no calque, leakage or missing fixed expression found"])
    return DimensionScore("idiomaticity", score, tuple(evidence))


# ---------------------------------------------------------------------------
# the whole case
# ---------------------------------------------------------------------------


def score_case(
    *,
    source: str,
    expected: str,
    hypothesis: str | None,
    known_tokens: Iterable[str] = (),
    idioms: Sequence[Mapping[str, str]] = (),
    script: str = "devanagari",
    fail_threshold: int = 2,
) -> CaseScore:
    """Score one case on all six dimensions.

    ``hypothesis=None`` means the engine produced nothing at all (it raised, or
    the pack cannot translate that direction); every dimension scores 0 with an
    evidence line saying so, which is what makes a broken pack report as
    failures instead of crashing the run.
    """
    if hypothesis is None:
        dims = {
            d: DimensionScore(
                d, 0,
                ("the engine produced no translation for this case "
                 "(see the case's 'error' field); every dimension scores 0",),
            )
            for d in DIMENSIONS
        }
        return CaseScore(0, dims, tuple(DIMENSIONS))

    hyp = hypothesis if isinstance(hypothesis, str) else ""
    dims = {
        "meaning": score_meaning(expected, hyp),
        "order": score_order(expected, hyp),
        "morphology": score_morphology(expected, hyp),
        "lexicon": score_lexicon(hyp, known_tokens),
        "orthography": score_orthography(expected, hyp, script),
        "idiomaticity": score_idiomaticity(source, expected, hyp, idioms=idioms, script=script),
    }
    for dim, ds in dims.items():
        if not ds.evidence:
            raise AssertionError(f"dimension {dim!r} produced a score with no evidence")
        if not 0 <= ds.score <= MAX_SCORE:
            raise AssertionError(f"dimension {dim!r} scored {ds.score}, outside 0..{MAX_SCORE}")
    total = sum(ds.score for ds in dims.values())
    failed = tuple(d for d in DIMENSIONS if dims[d].score < fail_threshold)
    return CaseScore(total, dims, failed)


def describe() -> str:
    """Render the rubric as plain text, for ``quality --rubric`` and the docs."""
    lines: list[str] = []
    for i, dim in enumerate(DIMENSIONS, start=1):
        lines.append(f"{i}. {DIMENSION_TITLES[dim]}  (0-{MAX_SCORE})")
        for score in range(MAX_SCORE, -1, -1):
            lines.append(f"   {score}: {CRITERIA[dim][score]}")
        lines.append("")
    lines.append(f"Case total: 0-{MAX_TOTAL}.")
    return "\n".join(lines)
