"""Pack loading and validation.

A pack is a directory with a ``pack.json`` manifest. Everything the engine
knows about a language — its script inventory, lexicon, pronouns, prepositions
— lives in that directory as JSON, so a new language is added by writing files,
not by editing code.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from . import transliterate
from .lexicon import POS_TAGS, Lexicon
from .script import Inventory

PACK_ROOT = Path(__file__).resolve().parent.parent / "packs"

REQUIRED_MANIFEST_KEYS = ("schema", "code", "name", "script", "script_file", "lexicon")


@dataclass
class Pack:
    path: Path
    manifest: dict
    inventory: Inventory
    lexicon: Lexicon
    pronouns: list[dict] = field(default_factory=list)
    prepositions: dict = field(default_factory=dict)
    proper_nouns: dict = field(default_factory=dict)

    # ---- construction -------------------------------------------------
    @classmethod
    def load(cls, code_or_path: str | Path) -> "Pack":
        path = Path(code_or_path)
        if not path.exists():
            path = PACK_ROOT / str(code_or_path)
        manifest_path = path / "pack.json"
        if not manifest_path.exists():
            raise FileNotFoundError(f"no pack.json in {path}")
        with open(manifest_path, encoding="utf-8") as fh:
            manifest = json.load(fh)

        inventory = Inventory.load(path / manifest["script_file"])
        lexicon = Lexicon.load(
            path,
            list(manifest["lexicon"].values()),
            manifest.get("phrases"),
        )

        pronouns: list[dict] = []
        grammar = manifest.get("grammar", {})
        if grammar.get("pronouns"):
            with open(path / grammar["pronouns"], encoding="utf-8") as fh:
                pronouns = json.load(fh).get("pronouns", [])

        prepositions: dict = {}
        if grammar.get("rules"):
            with open(path / grammar["rules"], encoding="utf-8") as fh:
                rules = json.load(fh)
            prepositions = rules.get("prepositions", {})

        proper: dict = {}
        if manifest.get("proper_nouns"):
            with open(path / manifest["proper_nouns"], encoding="utf-8") as fh:
                data = json.load(fh)
            proper = data.get("flat") or {
                k.lower(): v
                for group in data.values() if isinstance(group, dict)
                for k, v in group.items()
            }

        return cls(path, manifest, inventory, lexicon, pronouns, prepositions, proper)

    # ---- views ---------------------------------------------------------
    @property
    def code(self) -> str:
        return self.manifest["code"]

    @property
    def name(self) -> str:
        return self.manifest["name"]

    def pronouns_by_en(self) -> dict[str, dict]:
        table: dict[str, dict] = {}
        for row in self.pronouns:
            for form in row.get("en", []):
                table[form] = row
        return table

    def pronouns_by_hi(self) -> dict[str, dict]:
        table: dict[str, dict] = {}
        for row in self.pronouns:
            table[row["hi"]] = row
            for form in row.get("forms", {}).values():
                table.setdefault(form, row)
        return table

    def stats(self) -> dict:
        counts = self.inventory.counts()
        return {
            "pack": self.code,
            "name": self.name,
            "script": self.manifest["script"],
            "script_counts": counts,
            "lexicon": self.lexicon.stats(),
            "pronouns": len(self.pronouns),
            "prepositions": len(self.prepositions),
        }

    # ---- validation ----------------------------------------------------
    def validate(self) -> list[str]:
        problems: list[str] = []
        for key in REQUIRED_MANIFEST_KEYS:
            if key not in self.manifest:
                problems.append(f"manifest: missing '{key}'")
        if self.manifest.get("schema") != "polyglot.pack/1":
            problems.append("manifest: schema must be 'polyglot.pack/1'")
        if not self.manifest.get("script_file"):
            problems.append("manifest: no script_file")
        else:
            script_path = self.path / self.manifest["script_file"]
            if not script_path.exists():
                problems.append(f"manifest: script_file not found: {script_path}")

        declared = self.inventory.data.get("counts", {})
        actual = self.inventory.counts()
        for key, value in declared.items():
            if key in actual and value != actual[key]:
                problems.append(f"script: declared {key}={value} but inventory has {actual[key]}")

        problems.extend(transliterate.check_against_inventory(self.inventory))

        seen: set[tuple[str, str]] = set()
        for entry in self.lexicon.entries:
            key = (entry.en.lower(), entry.pos)
            if key in seen:
                problems.append(f"lexicon: duplicate {entry.pos} '{entry.en}'")
            seen.add(key)
            if entry.pos not in POS_TAGS:
                problems.append(f"lexicon: '{entry.en}' has unknown pos '{entry.pos}'")
            if entry.pos == "verb":
                if not entry.root:
                    problems.append(f"verb '{entry.en}' has no root")
                if not entry.perfective.get("m_sg"):
                    problems.append(f"verb '{entry.en}' has no perfective m_sg")
                if entry.transitivity not in ("transitive", "intransitive", "ditransitive"):
                    problems.append(f"verb '{entry.en}' has bad transitivity '{entry.transitivity}'")
            if entry.pos == "noun":
                if entry.gender not in ("m", "f"):
                    problems.append(f"noun '{entry.en}' has gender '{entry.gender}'")
                if not entry.hi:
                    problems.append(f"noun '{entry.en}' has no Hindi form")

        for row in self.pronouns:
            for key in ("dir", "obl", "dat", "erg", "gen_m_sg", "gen_f_sg"):
                if key not in row.get("forms", {}):
                    problems.append(f"pronoun '{row.get('hi')}': missing form '{key}'")
        return problems

    def to_dict(self) -> dict:
        return {
            "manifest": self.manifest,
            "stats": self.stats(),
        }
