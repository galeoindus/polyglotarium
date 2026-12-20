"""A small adapter between this repo's pack layout and the learning pipeline.

The engine keeps one lexicon file per direction (``packs/<code>/lexicon/en-hi.json``)
with rows shaped ``{en, hi, pos, gender, plural, root, ...}``. The learning
package was written against a flatter contract (``entries[].senses[].examples[]``).
This module presents the repo's files in that shape and writes them back
unchanged, so nothing about the engine has to move.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Iterable, Iterator

ROOT = Path(__file__).resolve().parent.parent
PACKS = ROOT / "packs"
DATA = ROOT / "data"

SKIP_FILES = {"idioms.json", "proper-nouns.json", "hi-concepts.json", "en-concepts.json",
              "phrases.json", "meanings.json"}


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")


def read_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
        fh.write("\n")


class Pack:
    """One language pack, viewed the way the learning pipeline expects."""

    def __init__(self, code: str, root: Path | None = None):
        self.code = code
        base = Path(root) if root else ROOT
        # callers pass either the repository root or the packs directory
        if (base / code / "pack.json").exists():
            self.path = base / code
            self.root = base.parent
        else:
            self.root = base
            self.path = base / "packs" / code
        self.manifest = read_json(self.path / "pack.json", {}) or {}
        self._lexicon_files = self._find_lexicon_files()
        self._entries: list[dict[str, Any]] = []
        self._load_entries()

    # ---- manifest -------------------------------------------------------
    @property
    def name(self) -> str:
        return self.manifest.get("name", self.code)

    @property
    def script(self) -> str:
        return self.manifest.get("script", "")

    @property
    def status(self) -> str:
        return self.manifest.get("status", "unknown")

    @property
    def direction(self) -> str:
        return self.manifest.get("direction", "ltr")

    # ---- lexicon --------------------------------------------------------
    def _find_lexicon_files(self) -> list[Path]:
        lex_dir = self.path / "lexicon"
        if not lex_dir.is_dir():
            return []
        return sorted(p for p in lex_dir.glob("*.json") if p.name not in SKIP_FILES)

    def _load_entries(self) -> None:
        for path in self._lexicon_files:
            doc = read_json(path, {}) or {}
            for row in doc.get("entries", []):
                self._entries.append(self._as_entry(row))

    def _as_entry(self, row: dict[str, Any]) -> dict[str, Any]:
        """Map one engine row onto the learning pipeline's entry shape."""
        english = row.get("en") or row.get("gloss") or ""
        native = row.get("hi") or row.get("word") or ""
        pos = row.get("pos", "noun")
        lemma = native if self.code != "en" else english
        return {
            "id": row.get("id") or f"{self.code}.{pos}.{_slug(english)}",
            "lemma": lemma,
            "pos": pos,
            "concept": row.get("concept") or f"{pos}:{_slug(english)}",
            "gloss": english,
            "roman": row.get("roman", ""),
            "gender": row.get("gender"),
            "plural": row.get("plural"),
            "root": row.get("root"),
            "perfective": row.get("perfective"),
            "senses": row.get("senses") or [{"id": f"{pos}:{_slug(english)}",
                                             "gloss": english, "examples": []}],
            "_source": row,
        }

    @property
    def entries(self) -> list[dict[str, Any]]:
        return self._entries

    def find_entry(self, lemma: str, pos: str | None = None) -> dict[str, Any] | None:
        for entry in self._entries:
            if entry["lemma"] == lemma and (pos is None or entry["pos"] == pos):
                return entry
        return None

    def entry_by_id(self, entry_id: str) -> dict[str, Any] | None:
        for entry in self._entries:
            if entry["id"] == entry_id:
                return entry
        return None

    def senses(self) -> Iterator[tuple[dict[str, Any], dict[str, Any]]]:
        for entry in self._entries:
            for sense in entry.get("senses", []):
                yield entry, sense

    def count_senses(self) -> int:
        return sum(len(e.get("senses", [])) for e in self._entries)

    def count_examples(self) -> int:
        return sum(len(s.get("examples", [])) for _, s in self.senses())

    # ---- grammar --------------------------------------------------------
    @property
    def rule_list(self) -> list[dict[str, Any]]:
        doc = read_json(self.path / "grammar" / "rules.json", {}) or {}
        rows = doc.get("rules")
        return rows if isinstance(rows, list) else []

    @property
    def exception_list(self) -> list[dict[str, Any]]:
        doc = read_json(self.path / "grammar" / "exceptions.json", {}) or {}
        rows = doc.get("exceptions")
        return rows if isinstance(rows, list) else []

    def find_rule(self, rule_id: str) -> dict[str, Any] | None:
        for row in self.rule_list:
            if row.get("id") == rule_id:
                return row
        return None

    # ---- writing back ---------------------------------------------------
    def save_lexicon(self) -> Path:
        """Write the native entries back into the pack's forward lexicon file."""
        target = None
        for path in self._lexicon_files:
            doc = read_json(path, {}) or {}
            if any(r.get("hi") == e["lemma"] for r in doc.get("entries", [])
                   for e in self._entries if e.get("lemma")):
                target = path
                break
        if target is None:
            target = self._lexicon_files[0] if self._lexicon_files else self.path / "lexicon" / f"en-{self.code}.json"
        doc = read_json(target, {"entries": []}) or {"entries": []}
        known = {r.get("hi") or r.get("en") for r in doc.get("entries", [])}
        for entry in self._entries:
            if entry["lemma"] in known:
                continue
            source = dict(entry.get("_source") or {})
            source.setdefault("en", entry.get("gloss") or entry.get("lemma"))
            source.setdefault("hi", entry["lemma"])
            source.setdefault("pos", entry.get("pos", "noun"))
            doc.setdefault("entries", []).append(source)
        write_json(target, doc)
        return target

    def save_rules(self) -> Path:
        path = self.path / "grammar" / "rules.json"
        doc = read_json(path, {}) or {}
        doc.setdefault("rules", self.rule_list)
        write_json(path, doc)
        return path

    def save_exceptions(self) -> Path:
        path = self.path / "grammar" / "exceptions.json"
        doc = read_json(path, {}) or {}
        doc.setdefault("exceptions", self.exception_list)
        write_json(path, doc)
        return path


def load_pack(code: str, root: str | Path | None = None) -> Pack:
    return Pack(code, Path(root) if root else None)


def available_packs(root: str | Path | None = None) -> list[str]:
    base = Path(root) / "packs" if root else PACKS
    return sorted(p.name for p in base.iterdir() if (p / "pack.json").exists())


def load_concepts(root: str | Path | None = None) -> list[dict[str, Any]]:
    base = Path(root) / "data" if root else DATA
    doc = read_json(base / "concepts.json", {}) or {}
    return doc.get("concepts", [])


def concept_index(root: str | Path | None = None) -> dict[str, dict[str, Any]]:
    return {row["id"]: row for row in load_concepts(root)}
