"""Repository-level validation: every pack, plus anything staged but not promoted.

``python3 -m polyglot validate`` checks one pack's internals. This module is the
wider sweep used by the learning pipeline and the test suite: it walks every
pack, checks the lexicon rows the engine actually reads, and catches a staged
proposal that has gone stale — one whose lemma is now already live.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_ROW_FIELDS = ("en", "hi", "pos")


@dataclass
class Issue:
    severity: str          # "error" | "warning"
    code: str              # e.g. "lexicon.E_MISSING_FIELD"
    message: str
    pack: str = ""
    path: str = ""

    def as_dict(self) -> dict[str, str]:
        return {"severity": self.severity, "code": self.code, "message": self.message,
                "pack": self.pack, "path": self.path}


def _read(path: Path) -> Any:
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        return None


def _pack_dirs(base: Path) -> list[Path]:
    packs = base / "packs"
    if not packs.is_dir():
        return []
    return sorted(p for p in packs.iterdir() if p.is_dir() and (p / "pack.json").exists())


def _lexicon_files(pack_dir: Path) -> list[Path]:
    lex = pack_dir / "lexicon"
    if not lex.is_dir():
        return []
    skip = {"idioms.json", "proper-nouns.json", "hi-concepts.json", "en-concepts.json",
            "phrases.json", "meanings.json"}
    return sorted(p for p in lex.glob("*.json") if p.name not in skip)


def _live_lemmas(pack_dir: Path) -> set[tuple[str, str]]:
    rows: set[tuple[str, str]] = set()
    for path in _lexicon_files(pack_dir):
        doc = _read(path) or {}
        for row in doc.get("entries", []):
            if not isinstance(row, dict):
                continue
            lemma = row.get("hi") or row.get("word") or row.get("en") or ""
            pos = row.get("pos", "")
            if lemma:
                rows.add((str(lemma), str(pos)))
    return rows


def _staged_records(pack_dir: Path) -> list[tuple[Path, dict]]:
    out: list[tuple[Path, dict]] = []
    for path in sorted((pack_dir / "staging").rglob("*.json")) if (pack_dir / "staging").is_dir() else []:
        doc = _read(path)
        if isinstance(doc, dict):
            out.append((path, doc))
        elif isinstance(doc, list):
            for row in doc:
                if isinstance(row, dict):
                    out.append((path, row))
    return out


def _proposal_payload(record: dict) -> dict:
    for key in ("payload", "proposal", "entry", "data"):
        value = record.get(key)
        if isinstance(value, dict):
            inner = _proposal_payload(value)
            if inner:
                return inner
    return record


def validate_all(root: str | Path | None = None) -> tuple[list[Issue], int]:
    """Return ``(issues, pack_count)`` for the repository at ``root``."""
    base = Path(root) if root else ROOT
    issues: list[Issue] = []
    packs = _pack_dirs(base)

    concepts = set()
    concepts_doc = _read(base / "data" / "concepts.json") or {}
    for row in concepts_doc.get("concepts", []) if isinstance(concepts_doc, dict) else []:
        if isinstance(row, dict) and row.get("id"):
            concepts.add(row["id"])

    for pack_dir in packs:
        code = pack_dir.name
        manifest = _read(pack_dir / "pack.json") or {}
        status = manifest.get("status", "")

        for path in _lexicon_files(pack_dir):
            doc = _read(path)
            if doc is None:
                issues.append(Issue("error", "lexicon.E_UNREADABLE",
                                    f"{path.name} is not valid JSON", code, str(path)))
                continue
            for row in doc.get("entries", []):
                if not isinstance(row, dict):
                    issues.append(Issue("error", "lexicon.E_NOT_AN_OBJECT",
                                        "a lexicon row is not an object", code, str(path)))
                    continue
                for field in REQUIRED_ROW_FIELDS:
                    if not row.get(field):
                        issues.append(Issue("error", "lexicon.E_MISSING_FIELD",
                                            f"row {row.get('en') or row.get('hi')!r} has no {field!r}",
                                            code, str(path)))
                concept = row.get("concept")
                if concept and concepts and concept not in concepts:
                    issues.append(Issue("warning", "lexicon.W_UNKNOWN_CONCEPT",
                                        f"{concept!r} is not in data/concepts.json", code, str(path)))

        live = _live_lemmas(pack_dir)
        for path, record in _staged_records(pack_dir):
            payload = _proposal_payload(record)
            lemma = str(payload.get("lemma") or payload.get("word") or "")
            pos = str(payload.get("pos") or "")
            if lemma and (lemma, pos) in live:
                issues.append(Issue("error", "staging.E_DUPLICATE_LIVE",
                                    f"staged {lemma!r} ({pos}) is already in the live lexicon",
                                    code, str(path)))
            if status == "scaffold" and lemma:
                issues.append(Issue("warning", "staging.W_SCAFFOLD_PACK",
                                    f"staged {lemma!r} targets a scaffold pack", code, str(path)))

    return issues, len(packs)
