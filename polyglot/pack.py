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
    meanings: dict = field(default_factory=dict)
    name_groups: dict = field(default_factory=dict)
    discourse: dict = field(default_factory=dict)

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
            manifest.get("reverse_lexicon"),
            manifest.get("idioms"),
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
        groups: dict = {}
        if manifest.get("proper_nouns"):
            with open(path / manifest["proper_nouns"], encoding="utf-8") as fh:
                data = json.load(fh)
            groups = {k: v for k, v in data.items() if isinstance(v, dict) and k != "flat"}
            proper = data.get("flat") or {
                k.lower(): v
                for group in data.values() if isinstance(group, dict)
                for k, v in group.items()
            }

        discourse: dict = {}
        if grammar.get("discourse"):
            with open(path / grammar["discourse"], encoding="utf-8") as fh:
                discourse = json.load(fh)

        meanings: dict = {}
        if manifest.get("meanings"):
            with open(path / manifest["meanings"], encoding="utf-8") as fh:
                meanings = json.load(fh)

        return cls(path, manifest, inventory, lexicon, pronouns, prepositions, proper,
                   meanings, groups, discourse)

    # ---- views ---------------------------------------------------------
    @property
    def is_template(self) -> bool:
        return self.manifest.get("status") == "template"

    @property
    def code(self) -> str:
        return self.manifest["code"]

    @property
    def name(self) -> str:
        return self.manifest["name"]

    def pronouns_by_en(self) -> dict[str, dict]:
        table: dict[str, dict] = {}
        for row in self.lexicon.idioms:
            for key in ("hi", "roman", "literal", "meaning", "english", "anarth"):
                if not row.get(key):
                    problems.append(f"idiom '{row.get('hi')}': missing '{key}'")

        required = {"polysemy": ("word", "anarth"), "kinship": ("hi", "precise", "anarth"),
                    "traps": ("hi", "right", "why")}
        for group, keys in required.items():
            for row in self.meanings.get(group, []):
                for key in keys:
                    if not row.get(key):
                        problems.append(f"meanings/{group}: entry without '{key}'")

        missing_reverse = [e.en for e in self.lexicon.entries
                           if e.pos in ("noun", "verb", "adj")
                           and e.hi not in self.lexicon.by_hi_explicit]
        if missing_reverse:
            problems.append(f"reverse lexicon: {len(missing_reverse)} headword(s) missing, "
                            f"e.g. {missing_reverse[:3]}")

        for row in self.pronouns:
            for form in row.get("en", []):
                table[form] = row
        return table

    def pronouns_by_hi(self) -> dict[str, dict]:
        table: dict[str, dict] = {}
        for row in self.lexicon.idioms:
            for key in ("hi", "roman", "literal", "meaning", "english", "anarth"):
                if not row.get(key):
                    problems.append(f"idiom '{row.get('hi')}': missing '{key}'")

        required = {"polysemy": ("word", "anarth"), "kinship": ("hi", "precise", "anarth"),
                    "traps": ("hi", "right", "why")}
        for group, keys in required.items():
            for row in self.meanings.get(group, []):
                for key in keys:
                    if not row.get(key):
                        problems.append(f"meanings/{group}: entry without '{key}'")

        missing_reverse = [e.en for e in self.lexicon.entries
                           if e.pos in ("noun", "verb", "adj")
                           and e.hi not in self.lexicon.by_hi_explicit]
        if missing_reverse:
            problems.append(f"reverse lexicon: {len(missing_reverse)} headword(s) missing, "
                            f"e.g. {missing_reverse[:3]}")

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
            "names": len(self.proper_nouns),
            "idioms": len(self.lexicon.idioms),
            "meanings": {
                key: len(value) for key, value in self.meanings.items()
                if isinstance(value, list)
            },
        }

    # ---- the complete set ---------------------------------------------
    def set_map(self) -> dict:
        """Every layer of the bilingual set, with counts and file paths."""
        m = self.manifest
        inv = self.inventory
        return {
            "script": {
                "file": m["script_file"],
                "layers": {
                    "vowels": len(inv.vowels),
                    "matras": len(inv.matras),
                    "consonants": len(inv.consonants),
                    "nukta_letters": len(inv.nukta),
                    "signs": len(inv.signs),
                    "conjuncts": len(inv.conjuncts),
                    "numerals": len(inv.numerals),
                    "punctuation": len(inv.punctuation),
                },
            },
            "lexicon": {
                "en-hi": {"file": m["lexicon"]["en-hi"], "entries": len(self.lexicon.entries)},
                "hi-en": {"file": m.get("reverse_lexicon"), "entries": len(self.lexicon.reverse_entries)},
                "phrases": {"file": m.get("phrases"), "entries": len(self.lexicon.phrases)},
                "idioms": {"file": m.get("idioms"), "entries": len(self.lexicon.idioms)},
                "names": {"file": m.get("proper_nouns"), "entries": len(self.proper_nouns)},
            },
            "grammar": {
                "pronouns": {"file": m.get("grammar", {}).get("pronouns"), "entries": len(self.pronouns)},
                "prepositions": {"file": m.get("grammar", {}).get("rules"), "entries": len(self.prepositions)},
            },
            "meanings": {
                "file": m.get("meanings"),
                "polysemy": len(self.meanings.get("polysemy", [])),
                "kinship": len(self.meanings.get("kinship", [])),
                "traps": len(self.meanings.get("traps", [])),
            },
        }

    # ---- validation ----------------------------------------------------
    def validate(self) -> list[str]:
        problems: list[str] = []
        for key in REQUIRED_MANIFEST_KEYS:
            if key not in self.manifest:
                problems.append(f"manifest: missing '{key}'")
        if self.manifest.get("schema") not in ("polyglot.pack/1", "polyglot.pack/2", "polyglot.pack/3"):
            problems.append("manifest: schema must be polyglot.pack/1, /2 or /3")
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

        for row in self.lexicon.idioms:
            for key in ("hi", "roman", "literal", "meaning", "english", "anarth"):
                if not row.get(key):
                    problems.append(f"idiom '{row.get('hi')}': missing '{key}'")

        required = {"polysemy": ("word", "anarth"), "kinship": ("hi", "precise", "anarth"),
                    "traps": ("hi", "right", "why")}
        for group, keys in required.items():
            for row in self.meanings.get(group, []):
                for key in keys:
                    if not row.get(key):
                        problems.append(f"meanings/{group}: entry without '{key}'")

        missing_reverse = [e.en for e in self.lexicon.entries
                           if e.pos in ("noun", "verb", "adj")
                           and e.hi not in self.lexicon.by_hi_explicit]
        if missing_reverse:
            problems.append(f"reverse lexicon: {len(missing_reverse)} headword(s) missing, "
                            f"e.g. {missing_reverse[:3]}")

        for row in self.pronouns:
            for key in ("dir", "obl", "dat", "erg", "gen_m_sg", "gen_f_sg"):
                if key not in row.get("forms", {}):
                    problems.append(f"pronoun '{row.get('hi')}': missing form '{key}'")
        return problems

    # ---- scaffolding ---------------------------------------------------
    @staticmethod
    def scaffold(code: str, name: str, native_name: str, script: str = "Devanagari",
                 script_source: str = "hi") -> Path:
        """Create packs/<code>/ on the same pattern as the Hindi pack.

        The script inventory is copied from an existing pack when the language
        uses the same script, so a new Devanagari language starts from a
        complete letter table rather than an empty one.
        """
        target = PACK_ROOT / code
        if (target / "pack.json").exists():
            raise FileExistsError(f"pack already exists: {target}")

        for sub in ("script", "lexicon", "grammar"):
            (target / sub).mkdir(parents=True, exist_ok=True)

        source = PACK_ROOT / script_source
        script_file = "script/devanagari.json"
        src_script = source / script_file
        if src_script.exists():
            (target / script_file).write_text(src_script.read_text(encoding="utf-8"), encoding="utf-8")
        else:
            (target / script_file).write_text(
                json.dumps({"schema": "polyglot.script/1", "script": script,
                            "type": "abugida", "counts": {}, "vowels": [], "matras": [],
                            "consonants": [], "nukta": [], "signs": [], "numerals": [],
                            "conjuncts": [], "punctuation": []},
                           ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

        manifest = {
            "schema": "polyglot.pack/1",
            "code": code,
            "name": name,
            "native_name": native_name,
            "script": script,
            "direction": "ltr",
            "script_file": script_file,
            "lexicon": {"en-" + code: f"lexicon/en-{code}.json"},
            "reverse_lexicon": f"lexicon/{code}-en.json",
            "phrases": "lexicon/phrases.json",
            "proper_nouns": "lexicon/proper-nouns.json",
            "idioms": "lexicon/idioms.json",
            "meanings": "lexicon/meanings.json",
            "grammar": {"pronouns": "grammar/pronouns.json", "rules": "grammar/rules.json"},
            "capabilities": {"translate": [f"en-{code}", f"{code}-en"], "tenses": ["present_simple"]},
            "status": "template",
            "limits": [
                "Scaffolded pack: the lexicon and grammar tables are empty. Fill them before use.",
                f"The transfer modules in polyglot/grammar_en_hi.py and grammar_hi_en.py implement Hindi syntax; {name} needs its own if the syntax differs.",
            ],
            "sources": [],
        }
        (target / "pack.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

        def write(rel, payload):
            (target / rel).write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

        write(f"lexicon/en-{code}.json", {
            "schema": "polyglot.lexicon/1", "source": "en", "target": code,
            "note": "One row per English lemma. Copy the shape from packs/hi/lexicon/en-hi.json.",
            "entries": [
                {"en": "water", "pos": "noun", "hi": "", "gender": "m"},
                {"en": "go", "pos": "verb", "hi": "", "root": "",
                 "perfective": {"m_sg": "", "f_sg": "", "m_pl": ""}, "transitivity": "intransitive"},
            ]})
        write(f"lexicon/{code}-en.json", {
            "schema": "polyglot.lexicon/1", "source": code, "target": "en",
            "note": "Generated by tools/gen_reverse_lexicon.py once the forward lexicon is filled.",
            "entries": []})
        write("lexicon/phrases.json", {"schema": "polyglot.phrases/1", "phrases": []})
        write("lexicon/proper-nouns.json", {"schema": "polyglot.proper-nouns/1",
                                            "note": "Names in both scripts.", "places": {},
                                            "people": {}, "languages": {}, "flat": {}})
        write("lexicon/idioms.json", {"schema": "polyglot.idioms/1", "idioms": []})
        write("lexicon/meanings.json", {"schema": "polyglot.meanings/1",
                                        "polysemy": [], "kinship": [], "traps": []})
        write("grammar/pronouns.json", {"schema": "polyglot.pronouns/1", "pronouns": []})
        write("grammar/rules.json", {"schema": "polyglot.rules/1", "prepositions": {},
                                     "patterns": [], "agreement": {}})
        return target

    def to_dict(self) -> dict:
        return {
            "manifest": self.manifest,
            "stats": self.stats(),
        }
