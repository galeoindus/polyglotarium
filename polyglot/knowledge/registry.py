"""Load and validate independent language packs without coupling them to one grammar."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

DEFAULT_PACK_ROOT = Path(__file__).resolve().parents[2] / "packs"
_REQUIRED_PROFILE_SECTIONS = (
    "identity", "orthography", "typology", "morphology", "syntax",
    "grammar_categories", "pragmatics", "tokenization", "coverage", "provenance",
)


@dataclass(frozen=True)
class PackRecord:
    code: str
    name: str
    native_name: str
    status: str
    manifest: dict[str, Any]
    profile: dict[str, Any]
    path: Path

    @property
    def is_curated(self) -> bool:
        return self.status == "curated"

    @property
    def coverage(self) -> dict[str, Any]:
        return self.profile.get("coverage", {})


class LanguagePackRegistry:
    """Filesystem-backed registry for packs with explicit completeness metadata.

    A language being registered does not make its pack translation-ready. This registry
    only lists languages with a pack manifest and language-profile.json.
    """

    def __init__(self, root: str | Path = DEFAULT_PACK_ROOT):
        self.root = Path(root)

    @staticmethod
    def _read_json(path: Path) -> dict[str, Any]:
        with path.open("r", encoding="utf-8") as stream:
            data = json.load(stream)
        if not isinstance(data, dict):
            raise ValueError(f"Expected a JSON object in {path}")
        return data

    def load(self, code: str) -> PackRecord:
        normalized = self.normalize_code(code)
        path = self.root / normalized
        manifest_path = path / "pack.json"
        profile_path = path / "language-profile.json"
        if not manifest_path.is_file():
            raise FileNotFoundError(f"No language pack for {normalized}")
        if not profile_path.is_file():
            raise FileNotFoundError(f"Pack {normalized} has no language-profile.json")
        manifest = self._read_json(manifest_path)
        profile = self._read_json(profile_path)
        if manifest.get("code") != normalized:
            raise ValueError(f"Pack folder/code mismatch for {normalized}")
        return PackRecord(
            code=normalized,
            name=manifest.get("name", normalized),
            native_name=manifest.get("native_name", manifest.get("name", normalized)),
            status=profile.get("status", manifest.get("status", "scaffold")),
            manifest=manifest,
            profile=profile,
            path=path,
        )

    def list(self) -> list[PackRecord]:
        records: list[PackRecord] = []
        if not self.root.exists():
            return records
        for child in sorted(self.root.iterdir()):
            if child.is_dir() and not child.name.startswith("_") and (child / "pack.json").is_file():
                try:
                    records.append(self.load(child.name))
                except (ValueError, OSError, json.JSONDecodeError):
                    # A corrupt pack is omitted from user-facing availability;
                    # validation tooling should report the precise error.
                    continue
        return records

    def validate(self, code: str) -> list[str]:
        problems: list[str] = []
        try:
            record = self.load(code)
        except Exception as exc:
            return [str(exc)]
        profile = record.profile
        for section in _REQUIRED_PROFILE_SECTIONS:
            if section not in profile:
                problems.append(f"language-profile: missing section '{section}'")
        identity = profile.get("identity", {})
        if identity.get("language_code") != record.code:
            problems.append("identity.language_code must match pack code")
        if profile.get("schema") != "polyglot.language-profile/1":
            problems.append("language-profile schema must be polyglot.language-profile/1")
        for section, fields in {
            "orthography": ("scripts", "direction", "normalization"),
            "typology": ("word_order", "adposition"),
            "morphology": ("profile", "features"),
            "syntax": ("clause_patterns", "negation", "questions"),
            "grammar_categories": ("gender", "number", "case", "tense", "aspect", "mood", "voice"),
            "pragmatics": ("registers", "politeness"),
            "tokenization": ("word_boundary", "sentence_boundary"),
            "coverage": ("lexicon", "grammar", "script", "evaluation"),
            "provenance": ("sources", "licensing_notes"),
        }.items():
            obj = profile.get(section, {})
            for field in fields:
                if field not in obj:
                    problems.append(f"{section}: missing '{field}'")
        for rel in record.manifest.get("knowledge_files", {}).values():
            candidate = (record.path / rel).resolve()
            if record.path.resolve() not in candidate.parents:
                problems.append(f"knowledge file path escapes pack directory: {rel}")
            elif not candidate.is_file():
                problems.append(f"knowledge file not found: {rel}")
        return problems

    @staticmethod
    def normalize_code(code: str) -> str:
        value = str(code or "").strip().lower().replace("_", "-")
        if not re.fullmatch(r"[a-z]{2,3}(?:-[a-z0-9]{2,8})*", value):
            raise ValueError(f"Invalid language code: {code!r}")
        return value.split("-")[0]
