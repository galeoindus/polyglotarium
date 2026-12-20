"""Test-case loading for the translation quality harness.

A *suite* is every case available for one ``(language, direction)`` pair.  Cases
come from two places, in this order:

1. ``tests/data/narrative-corpus.json`` — the shipped gold corpus, filtered to
   the language and projected onto the direction.
2. ``packs/<code>/evaluation/cases.json`` — per-pack cases, if the pack ships
   them.

Each case carries the *construction* it exercises.  When the source data already
tags a case (``tags``/``features``/``construction``) that tag is reused verbatim;
only untagged data falls back to :func:`infer_construction`.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

CORPUS_PATH = Path("tests/data") / "narrative-corpus.json"
PACK_CASES = Path("evaluation") / "cases.json"

#: Script of the language a direction lands in, where the pack cannot tell us
#: (a pack describes its own language, and half of every pair lands elsewhere).
LANGUAGE_SCRIPTS: dict[str, str] = {"en": "latin", "hi": "devanagari", "mr": "devanagari"}


def target_script(pack: "Pack", direction: str) -> str:
    """The script the *output* of ``direction`` is written in."""
    target_lang = direction.split("-")[-1]
    if target_lang == pack.code:
        return pack.script
    return LANGUAGE_SCRIPTS.get(target_lang, pack.script)

#: The feature vocabulary shared with the engine's packs.  Used only to name the
#: construction of cases that arrive without a tag.
CONSTRUCTIONS: tuple[str, ...] = (
    "negation",
    "imperative",
    "honorific",
    "dative",
    "locative",
    "compound-verb",
    "light-verb",
    "copula",
    "gender-agreement",
    "verb-final",
    "postposition",
)


class PackError(Exception):
    """Raised when a language pack is missing or unreadable."""


def _read_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def infer_construction(source: str, expected: str, direction: str) -> str:
    """Name the construction a case exercises, from its surface strings."""
    src = (source or "").lower()
    tgt = expected or ""
    checks: list[tuple[str, bool]] = [
        ("negation", " not " in f" {src} " or "नहीं" in tgt),
        ("imperative", src.strip().startswith("please") or tgt.endswith(("िए।", "ओ।"))),
        ("honorific", tgt.endswith(("िए।", "ीजिए।"))),
        ("dative", " to the " in src or "को" in tgt),
        ("locative", " in the " in src or "में" in tgt),
        ("compound-verb", "रही" in tgt or "रहा" in tgt),
        ("light-verb", "करता" in tgt or "करती" in tgt or "करना" in tgt),
        ("copula", " is " in f" {src} " or " are " in f" {src} " or "है।" in tgt),
        ("gender-agreement", "लड़क" in tgt or "गाती" in tgt or "लिखती" in tgt),
        ("postposition", "की" in tgt or "के" in tgt),
        ("verb-final", direction.endswith("-hi")),
    ]
    for tag, hit in checks:
        if hit:
            return tag
    return "unclassified"


@dataclass(frozen=True)
class Case:
    """One sentence pair, in the direction under test."""

    id: str
    language: str
    direction: str
    source: str
    expected: str
    construction: str
    constructions: tuple[str, ...]
    provenance: str
    note: str = ""

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "language": self.language,
            "direction": self.direction,
            "construction": self.construction,
            "constructions": list(self.constructions),
            "source": self.source,
            "expected": self.expected,
            "provenance": self.provenance,
            "note": self.note,
        }


@dataclass
class Pack:
    """The parts of a language pack the harness needs."""

    code: str
    name: str
    script: str
    directions: tuple[str, ...]
    lexicon: dict[str, dict[str, str]] = field(default_factory=dict)
    features: tuple[str, ...] = ()
    idioms: tuple[dict[str, str], ...] = ()
    path: Path | None = None

    def known_tokens(self, direction: str) -> set[str]:
        """Target-side vocabulary of the pack for ``direction``."""
        known: set[str] = set()
        for value in (self.lexicon.get(direction) or {}).values():
            for piece in str(value).split():
                known.add(piece.lower())
        return known

    def verb_forms(self, direction: str) -> set[str]:
        return {t for t in self.known_tokens(direction) if len(t) > 2}


def load_pack(root: Path | str, code: str) -> Pack:
    """Load ``packs/<code>/pack.json``; raise :class:`PackError` if absent."""
    root = Path(root)
    path = root / "packs" / code / "pack.json"
    if not path.exists():
        raise PackError(f"no language pack at {path}")
    try:
        raw = _read_json(path)
    except (OSError, ValueError) as exc:  # pragma: no cover - defensive
        raise PackError(f"unreadable language pack {path}: {exc}") from exc
    directions = tuple(raw.get("directions") or (f"en-{code}", f"{code}-en"))
    return Pack(
        code=str(raw.get("code", code)),
        name=str(raw.get("name", code)),
        script=str(raw.get("script", "devanagari")),
        directions=directions,
        lexicon={k: dict(v) for k, v in (raw.get("lexicon") or {}).items()},
        features=tuple(raw.get("features") or ()),
        idioms=tuple(raw.get("idioms") or ()),
        path=path,
    )


def list_packs(root: Path | str) -> list[str]:
    packs_dir = Path(root) / "packs"
    if not packs_dir.is_dir():
        return []
    return sorted(p.name for p in packs_dir.iterdir() if (p / "pack.json").exists())


def _items(payload: Any) -> list[dict]:
    if isinstance(payload, list):
        return [x for x in payload if isinstance(x, dict)]
    if isinstance(payload, dict):
        for key in ("pairs", "cases", "items", "examples", "data"):
            if isinstance(payload.get(key), list):
                return [x for x in payload[key] if isinstance(x, dict)]
        if "source" in payload or "en" in payload:
            return [payload]
    return []


def _text_for(item: dict, code: str, side: str) -> str:
    """Pick the source/target string out of a corpus item, tolerantly."""
    if side == "source":
        for key in (f"{code}_source", "source", "src", "text", "input"):
            if isinstance(item.get(key), str):
                return item[key]
        return ""
    for key in (f"{code}_target", "target", "expected", "tgt", "reference", "output"):
        if isinstance(item.get(key), str):
            return item[key]
    return ""


def _project(item: dict, code: str, direction: str) -> tuple[str, str] | None:
    """Return (source, expected) for ``direction`` or None if the item does not fit."""
    if "-" not in direction:
        return None
    src_lang, tgt_lang = direction.split("-", 1)
    if tgt_lang == code:
        # into this language: source is the other side, target is this pack's text
        source = item.get(src_lang)
        target = item.get(code)
    elif src_lang == code:
        source = item.get(code)
        target = item.get(tgt_lang)
    else:
        return None
    if isinstance(source, str) and isinstance(target, str) and source and target:
        return source, target
    return None


def load_cases(root: Path | str, language: str, direction: str) -> list[Case]:
    """Every case for one (language, direction), deduplicated and ordered by id."""
    root = Path(root)
    cases: list[Case] = []
    seen: set[tuple[str, str]] = set()

    corpus = root / CORPUS_PATH
    if corpus.exists():
        payload = _read_json(corpus)
        for index, item in enumerate(_items(payload)):
            projected = _project(item, language, direction)
            if projected is None:
                continue
            source, expected = projected
            if (source, expected) in seen:
                continue
            seen.add((source, expected))
            tags = tuple(
                str(t) for t in (item.get("tags") or item.get("features") or ())
            )
            explicit = item.get("construction")
            if explicit:
                tags = (str(explicit),) + tuple(t for t in tags if t != explicit)
            construction = tags[0] if tags else infer_construction(source, expected, direction)
            cid = item.get("id")
            case_id = f"{cid}" if isinstance(cid, str) and cid.startswith(direction) else f"{direction}-c{index + 1:02d}"
            cases.append(
                Case(
                    id=case_id,
                    language=language,
                    direction=direction,
                    source=source,
                    expected=expected,
                    construction=construction,
                    constructions=tags or (construction,),
                    provenance=f"{CORPUS_PATH.as_posix()}#{index}",
                    note=str(item.get("note", "")),
                )
            )

    pack_cases = root / "packs" / language / PACK_CASES
    if pack_cases.exists():
        payload = _read_json(pack_cases)
        for index, item in enumerate(_items(payload)):
            item_direction = item.get("direction")
            if item_direction and item_direction != direction:
                continue
            projected = _project(item, language, direction)
            if projected is None:
                continue
            source, expected = projected
            if (source, expected) in seen:
                continue
            seen.add((source, expected))
            tags = tuple(str(t) for t in (item.get("constructions") or item.get("tags") or ()))
            explicit = item.get("construction")
            if explicit:
                tags = (str(explicit),) + tuple(t for t in tags if t != explicit)
            construction = tags[0] if tags else infer_construction(source, expected, direction)
            cases.append(
                Case(
                    id=str(item.get("id") or f"{direction}-p{index + 1:02d}"),
                    language=language,
                    direction=direction,
                    source=source,
                    expected=expected,
                    construction=construction,
                    constructions=tags or (construction,),
                    provenance=f"packs/{language}/{PACK_CASES.as_posix()}#{index}",
                    note=str(item.get("note", "")),
                )
            )

    cases.sort(key=lambda c: c.id)
    return cases


def available_directions(root: Path | str, language: str) -> list[str]:
    pack = load_pack(root, language)
    return list(pack.directions)


@dataclass
class Suite:
    language: str
    direction: str
    pack: Pack
    cases: list[Case]

    def __len__(self) -> int:
        return len(self.cases)

    @property
    def constructions(self) -> list[str]:
        return sorted({c.construction for c in self.cases})

    def as_dict(self) -> dict:
        return {
            "language": self.language,
            "direction": self.direction,
            "pack": self.pack.code,
            "script": self.pack.script,
            "cases": len(self.cases),
            "constructions": self.constructions,
        }


def load_suite(root: Path | str, language: str, direction: str) -> Suite:
    """Load the pack and every case for one (language, direction)."""
    pack = load_pack(root, language)
    if direction not in pack.directions:
        raise PackError(
            f"pack {language!r} does not declare direction {direction!r} "
            f"(declared: {', '.join(pack.directions)})"
        )
    return Suite(language, direction, pack, load_cases(root, language, direction))


def all_directions(root: Path | str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for code in list_packs(root):
        try:
            pack = load_pack(root, code)
        except PackError:
            continue
        for direction in pack.directions:
            out.append((code, direction))
    return out


def iter_cases(root: Path | str, language: str, direction: str) -> Iterable[Case]:
    yield from load_cases(root, language, direction)
