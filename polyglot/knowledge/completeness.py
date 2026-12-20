"""Language completeness tracking.

Every pack in ``packs/`` carries the same 29 module directories, each with an
``index.json``.  A directory existing proves nothing: a scaffold can declare a
module and leave its ``records`` empty, and a manifest can call itself
``partial_curated`` while its lexicon file holds zero entries.  This module
measures the files themselves, scores every module 0-100, derives a tier for
the language, and reports every claim the files do not support.

Three rules govern the measurement, and they are the whole design:

1. **Count content, not containers.**  A module scores on rows that carry real
   data — a headword with a form and a part of speech, a noun with a gender and
   a plural, an idiom with a meaning, a gold sentence pair.  A ``records`` entry
   of the shape ``{feature, value, verification}`` is a module *descriptor*
   written by the scaffolder, not content, so it never counts.  This is why an
   empty stub scores 0 even though it is a well-formed JSON file.
2. **Read what the manifest points at, and what it does not.**  Curated data
   lives in the files named by ``pack.json`` (``knowledge_files``,
   ``lexicon``, ``grammar``, ``proper_nouns``…).  Where a manifest forgets to
   declare a file that exists (the Hindi pack's ``proper-nouns.json`` and
   ``*-concepts.json``), the file is still measured: the pack owns it.
3. **Never infer a tier from a claim.**  The claimed tier is read from the
   manifests and registries only so it can be compared with the measured one.

Scores
------
Each module has a *target*: the count at which the module is substantially
covered for this architecture (see :data:`MODULE_TARGETS` for the unit and the
rationale of each).  ``score = round(100 * min(1, count / target))``.

Tiers
-----
A tier is not the mean score alone.  One fat lexicon must not buy the word
"usable" for a pack with no script, no clauses and no evaluation, so a tier is
a conjunction of five gates (:data:`TIER_GATES`):

``mean``          mean module score across the 29 modules
``covered``       number of modules scoring at least ``COVERED_FLOOR`` (25)
``content``       number of modules holding at least one row (0 means ``empty``)
``core``          minimum score across :data:`CORE_MODULES`
``every_module``  minimum score across *all* modules (only gated at ``complete``)

Every gate rises with the tier, so a pack that earns a tier also earns every
lower one, and no pack can be called complete while a module is empty.

Run ``python3 -m polyglot completeness`` to print the table, and
``python3 -m polyglot completeness --write`` to regenerate
``data/completeness.json``.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable

ROOT = Path(__file__).resolve().parents[2]
ARCHITECTURE_PATH = ROOT / "data" / "language-pack-architecture.json"
PACK_ROOT = ROOT / "packs"
REPORT_PATH = ROOT / "data" / "completeness.json"
LANGUAGES_PATH = ROOT / "data" / "languages.json"
LANGUAGE_REGISTRY_PATH = ROOT / "data" / "language-registry.json"
CORPUS_PATH = ROOT / "tests" / "data" / "narrative-corpus.json"

SCHEMA = "polyglot.completeness/1"

# ---------------------------------------------------------------- tiers ----

TIER_ORDER: tuple[str, ...] = ("empty", "scaffold", "partial", "usable", "complete")

COVERED_FLOOR = 25
"""A module counts as *covered* at or above this score (a quarter of its target)."""

CORE_MODULES: tuple[str, ...] = (
    "lexicon",          # without headwords there is nothing to translate
    "script",           # without an inventory the text cannot be read or written
    "noun_morphology",  # agreement and case are realised here
    "verb_morphology",  # tense, aspect, agreement
    "clauses",          # the sentence patterns the engine can build
    "transfer",         # the direction-specific mapping rules
    "generation",       # agreement and realisation rules
    "evaluation",       # gold pairs: the only evidence that any of it works
)


@dataclass(frozen=True)
class TierGate:
    """The minimum a pack must reach to earn a tier."""

    mean: float
    covered: int
    core: int
    every_module: int
    content: int = 0


TIER_GATES: dict[str, TierGate] = {
    # nothing at all: no module has a single row of real content
    "empty": TierGate(mean=0, covered=0, core=0, every_module=0, content=0),
    # something is in the files — a profile, a script inventory, a few rows —
    # but fewer than 8 modules carry enough to count as covered
    "scaffold": TierGate(mean=0, covered=0, core=0, every_module=0, content=1),
    # real content in at least 8 modules, a fifth of the architecture's weight,
    # and every core module out of the token stage
    "partial": TierGate(mean=15, covered=8, core=15, every_module=0, content=8),
    # the engine could plausibly be pointed at text: nearly half the
    # architecture's weight, two thirds of the modules covered, and every core
    # module at a third of its target or better
    "usable": TierGate(mean=45, covered=18, core=30, every_module=0, content=18),
    # every module of the architecture is real, and none of them is thin
    "complete": TierGate(mean=85, covered=29, core=90, every_module=70, content=29),
}

TIER_MEANING: dict[str, str] = {
    "empty": "no measured module has any content",
    "scaffold": "structure only: module directories, a profile, source notes",
    "partial": "real content in some modules; core modules still thin",
    "usable": "the core modules carry enough data to translate a bounded domain",
    "complete": "every one of the architecture's modules is real and substantial",
}

CLAIM_STATUS_MAP: dict[str, str] = {
    # an explicit claim of completeness
    "complete": "complete",
    # "curated" claims a reviewed, working pack — usable, not proven complete
    "curated": "usable",
    "curated_bounded": "usable",
    "partial_curated": "partial",
    "partial": "partial",
    "scaffold_with_legacy_data": "scaffold",
    "scaffold": "scaffold",
    "research_scaffold": "scaffold",
    "research_only": "scaffold",
    "template": "scaffold",
    "planned": "scaffold",
    "empty": "empty",
}


def tier_for(
    mean: float,
    covered: int,
    core_min: int,
    module_min: int,
    modules_with_content: int | None = None,
) -> str:
    """The highest tier whose gates the measurement passes.

    ``modules_with_content`` is the number of modules holding at least one row.
    When it is omitted the conservative reading is used — only modules that
    reach :data:`COVERED_FLOOR` are counted — so a caller that leaves it out can
    never be awarded a higher tier than its content supports.

    Pure and monotonic: raising any argument can only keep or raise the tier, and
    the gates of a tier are never weaker than those of the tier below.
    """
    if modules_with_content is None:
        modules_with_content = covered
    earned = "empty"
    for tier in TIER_ORDER:
        gate = TIER_GATES[tier]
        if (
            mean >= gate.mean
            and covered >= gate.covered
            and core_min >= gate.core
            and module_min >= gate.every_module
            and modules_with_content >= gate.content
        ):
            earned = tier
    return earned


def tier_rank(tier: str) -> int:
    """Index of a tier in :data:`TIER_ORDER`; unknown tiers sort as ``empty``."""
    try:
        return TIER_ORDER.index(tier)
    except ValueError:
        return 0


# -------------------------------------------------------------- targets ----

DEFAULT_TARGET = 10


@dataclass(frozen=True)
class ModuleTarget:
    """The count at which a module is substantially covered, and why."""

    target: int
    unit: str
    rationale: str


MODULE_TARGETS: dict[str, ModuleTarget] = {
    "identity": ModuleTarget(
        12, "populated profile fields",
        "the profile's identity and typology blocks: codes, script, family, "
        "direction, standard variety, word order, adposition type, alignment",
    ),
    "script": ModuleTarget(
        170, "inventory items",
        "vowels, matras, consonants, nukta letters, signs, numerals, conjuncts "
        "and punctuation — the inventory a transliterator needs",
    ),
    "phonology": ModuleTarget(
        40, "phoneme rows", "a phoneme inventory with allophones and features",
    ),
    "prosody": ModuleTarget(
        10, "prosody rules", "stress, tone, length and intonation rules",
    ),
    "pronunciation": ModuleTarget(
        50, "grapheme-to-phoneme rules", "pronunciation rules and variants",
    ),
    "orthography": ModuleTarget(
        8, "normalisation rules",
        "Unicode form, case folding, apostrophes, nukta and ZWJ/ZWNJ handling",
    ),
    "lexicon": ModuleTarget(
        1500, "headwords",
        "distinct headwords carrying a form and a part of speech; a bounded "
        "bilingual core is roughly this size",
    ),
    "senses": ModuleTarget(
        150, "sense records",
        "polysemy rows, kinship splits and semantic traps: one headword, "
        "several meanings, each with a condition",
    ),
    "multiword": ModuleTarget(
        200, "multiword units", "phrases, collocations and compound verbs",
    ),
    "idioms": ModuleTarget(
        100, "idioms", "idioms with a literal gloss, a meaning and an example",
    ),
    "noun_morphology": ModuleTarget(
        300, "nouns with inflection",
        "nouns carrying gender and a plural form — the data agreement needs",
    ),
    "verb_morphology": ModuleTarget(
        200, "verbs with a paradigm",
        "verbs carrying a root and inflected forms",
    ),
    "derivation": ModuleTarget(
        50, "derivation records", "affixes, compounding and reduplication",
    ),
    "parts_of_speech": ModuleTarget(
        8, "parts of speech",
        "distinct POS categories with real lexical mass behind each",
    ),
    "pronouns": ModuleTarget(
        12, "pronoun rows",
        "the pronoun table is a closed class: person, number, gender, "
        "honorific level and oblique/dative/ergative/genitive forms",
    ),
    "function_words": ModuleTarget(
        150, "function words", "postpositions, particles and connectives",
    ),
    "word_order": ModuleTarget(
        12, "order rules",
        "canonical order, adposition type, alignment, head direction and the "
        "notes on movement for focus and topic",
    ),
    "clauses": ModuleTarget(
        20, "clause patterns",
        "clause patterns with an example: dative experiencer, ergative "
        "perfective, negation, questions, voice",
    ),
    "concepts": ModuleTarget(
        1000, "concept mappings",
        "headwords mapped to concept IDs — the pivot a third language needs",
    ),
    "pragmatics": ModuleTarget(
        6, "register records",
        "registers, politeness levels, honorific forms and discourse markers",
    ),
    "named_entities": ModuleTarget(
        200, "names", "places, people, festivals, months, days, institutions",
    ),
    "numerals": ModuleTarget(
        60, "numeral and date items",
        "number words, Devanagari numerals, months, weekdays, units",
    ),
    "dialects": ModuleTarget(
        6, "variety records", "regional and social varieties, and code-switching",
    ),
    "generation": ModuleTarget(
        12, "realisation rules",
        "agreement rules per tense, and the ordering/punctuation rules the "
        "generator applies",
    ),
    "transfer": ModuleTarget(
        100, "transfer rules",
        "direction-specific mappings: prepositions to postpositions, and the "
        "prose-versus-conversation rules",
    ),
    "exceptions": ModuleTarget(
        40, "irregular forms", "irregular paradigms and lexicalised exceptions",
    ),
    "evaluation": ModuleTarget(
        100, "gold pairs",
        "gold sentence pairs and regression cases with a known translation",
    ),
    "sources": ModuleTarget(
        10, "source records",
        "Wikipedia articles and references with URL, licence and retrieval date",
    ),
    "coverage": ModuleTarget(
        30, "coverage entries",
        "per-module status rows and the readiness gate",
    ),
}


# ------------------------------------------------------------- loading ----

_PLACEHOLDER = re.compile(
    r"(unknown|to be specified|tbd|pending|not_curated|research_seed|profile_seed|"
    r"^none$|^n/a$|^null$|^scaffold$|^missing$)",
    re.IGNORECASE,
)
_DESCRIPTOR_KEYS = frozenset({"feature", "value", "verification", "purpose", "status", "note"})


def _is_placeholder(text: str) -> bool:
    return bool(_PLACEHOLDER.search(text.strip()))


def _populated(value: Any) -> bool:
    """True when a profile value carries information rather than a promise."""
    if value is None or value is False:
        return False
    if isinstance(value, str):
        return bool(value.strip()) and not _is_placeholder(value)
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, (list, tuple)):
        return any(_populated(item) for item in value)
    if isinstance(value, dict):
        return any(_populated(v) for v in value.values())
    return True


def _rows(node: Any, keys: Iterable[str] = ()) -> list:
    """The row list of a JSON node, looking under the given keys first."""
    if isinstance(node, list):
        return node
    if not isinstance(node, dict):
        return []
    for key in keys:
        value = node.get(key)
        if isinstance(value, list):
            return value
    for value in node.values():
        if isinstance(value, list):
            return value
    return []


def _content_records(node: Any) -> list[dict]:
    """Rows that carry data, dropping the scaffolder's module descriptors."""
    rows: list[dict] = []
    for row in _rows(node, ("records",)):
        if not isinstance(row, dict):
            continue
        if set(row) <= _DESCRIPTOR_KEYS:
            continue  # {feature, value, verification}: describes the module
        rows.append(row)
    return rows


def _stub_content(f: "PackFiles", category: str, name: str) -> list[dict]:
    """Content rows written inside a module's own folder, if any."""
    return _content_records(f.module_stub({"category": category, "name": name}))


class PackFiles:
    """Lazy, cached reader for one pack directory."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.code = self.path.name
        self._cache: dict[str, Any] = {}

    # -- raw access ----------------------------------------------------
    def read_json(self, rel: str | Path) -> Any:
        key = str(rel)
        if key in self._cache:
            return self._cache[key]
        data: Any = None
        candidate = self.path / key
        if candidate.is_file():
            try:
                data = json.loads(candidate.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError, UnicodeDecodeError):
                data = None
        self._cache[key] = data
        return data

    @property
    def manifest(self) -> dict:
        data = self.read_json("pack.json")
        return data if isinstance(data, dict) else {}

    @property
    def profile(self) -> dict:
        data = self.read_json("language-profile.json")
        return data if isinstance(data, dict) else {}

    def knowledge(self, name: str) -> Any:
        """The file the manifest declares under ``knowledge_files[name]``."""
        rel = (self.manifest.get("knowledge_files") or {}).get(name)
        return self.read_json(rel) if rel else None

    def declared(self, *names: str) -> Any:
        """The first manifest-declared file among ``names`` that parses."""
        for name in names:
            data = self.knowledge(name)
            if data is not None:
                return data
        return None

    def optional(self, *rels: str) -> Any:
        for rel in rels:
            data = self.read_json(rel)
            if data is not None:
                return data
        return None

    def module_stub(self, module: dict) -> Any:
        return self.read_json(f"{module['category']}/{module['name']}/index.json")

    def glob(self, pattern: str) -> list[Path]:
        return sorted(self.path.glob(pattern))

    def files_present(self) -> int:
        return sum(1 for _ in self.path.rglob("*.json"))


# -------------------------------------------------------------- probes ----
#
# Each probe returns ``(count, evidence)`` where ``count`` is the number of real
# content rows and ``evidence`` lists the files and counts behind it.


def _probe_identity(f: PackFiles) -> tuple[int, list[str]]:
    profile = f.profile
    count = 0
    evidence = []
    for section in ("identity", "typology"):
        block = profile.get(section) or {}
        if not isinstance(block, dict):
            continue
        filled = [k for k, v in block.items() if _populated(v)]
        count += len(filled)
        evidence.append(
            f"language-profile.json {section}: {len(filled)}/{len(block)} populated "
            f"fields ({', '.join(filled[:8]) or 'none'})"
        )
    return count, evidence


_INVENTORY_KEYS = ("vowels", "matras", "consonants", "nukta", "signs",
                   "numerals", "conjuncts", "punctuation", "characters", "letters")


def _script_sources(f: PackFiles) -> list[tuple[str, dict]]:
    """Every script inventory file the pack owns, declared or not."""
    out: list[tuple[str, dict]] = []
    declared = f.knowledge("script")
    if isinstance(declared, dict):
        rel = (f.manifest.get("knowledge_files") or {}).get("script", "knowledge_files.script")
        out.append((rel, declared))
    for path in f.glob("script/*.json"):
        rel = str(path.relative_to(f.path))
        data = f.read_json(rel)
        if isinstance(data, dict):
            out.append((rel, data))
    return out


def _inventory_of(inventory: dict) -> tuple[int, list[str]]:
    """Count grapheme inventory items in one script file."""
    count = 0
    parts: list[str] = []
    for key in _INVENTORY_KEYS:
        rows = inventory.get(key)
        if isinstance(rows, list) and rows:
            count += len(rows)
            parts.append(f"{key} {len(rows)}")
    declared = inventory.get("counts")
    if isinstance(declared, dict):
        for key, value in declared.items():
            if key in _INVENTORY_KEYS and isinstance(value, int) and not any(
                key in part for part in parts
            ):
                count += value
                parts.append(f"{key} {value}")
    return count, parts


def _probe_script(f: PackFiles) -> tuple[int, list[str]]:
    sources = _script_sources(f)
    if not sources:
        return 0, ["no script inventory file in the pack"]
    measured = [(rel, *_inventory_of(data)) for rel, data in sources]
    best_rel, best_count, best_parts = max(measured, key=lambda row: row[1])
    evidence = [f"{best_rel}: {', '.join(best_parts)}"] if best_parts else [
        f"{best_rel}: no grapheme inventory (0 items)"
    ]
    for rel, count, _parts in measured:
        if rel != best_rel:
            evidence.append(f"{rel}: {count} items (thin or empty; not used for the score)")
    return best_count, evidence


def _probe_phonology(f: PackFiles) -> tuple[int, list[str]]:
    data = f.optional("phonology/phonemes.json", "knowledge/phonology.json")
    rows = _rows(data, ("phonemes", "consonants", "vowels", "allophones"))
    rows = rows + _stub_content(f, "phonology", "phonemes")
    if rows:
        return len(rows), [f"phoneme rows: {len(rows)}"]
    return 0, ["no phoneme inventory: no file, and the module folder holds no rows"]


def _probe_prosody(f: PackFiles) -> tuple[int, list[str]]:
    data = f.optional("phonology/prosody.json", "knowledge/prosody.json")
    rows = _rows(data, ("rules", "patterns", "stress", "tone", "intonation"))
    rows = rows + _stub_content(f, "phonology", "prosody")
    if rows:
        return len(rows), [f"prosody rules: {len(rows)}"]
    return 0, ["no prosody rules: no file, and the module folder holds no rows"]


def _probe_pronunciation(f: PackFiles) -> tuple[int, list[str]]:
    data = f.optional("pronunciation/rules.json", "knowledge/pronunciation.json",
                      "knowledge/g2p.json")
    rows = _rows(data, ("rules", "graphemes", "pronunciations"))
    rows = rows + _stub_content(f, "pronunciation", "rules")
    if rows:
        return len(rows), [f"pronunciation rules: {len(rows)}"]
    return 0, ["no grapheme-to-phoneme rules: no file, and the module folder holds no rows"]


def _probe_orthography(f: PackFiles) -> tuple[int, list[str]]:
    orthography = f.profile.get("orthography") or {}
    normalization = orthography.get("normalization") or {}
    count = 0
    parts = []
    if not isinstance(normalization, dict):
        return 0, ["language-profile.json orthography.normalization: not structured"]
    for key, value in normalization.items():
        if isinstance(value, list):
            rows = [v for v in value if _populated(v)]
            if rows:
                count += len(rows)
                parts.append(f"{key} {len(rows)}")
        elif _populated(value):
            count += 1
            parts.append(key)
    if not count:
        return 0, ["language-profile.json orthography.normalization: no rules"]
    return count, [f"language-profile.json orthography.normalization: {', '.join(parts)}"]


# A ``*-concepts.json`` file is measured under ``concepts`` and nowhere else: its
# rows carry a headword and a part of speech but no inflection and no usage
# label, so counting them again as lexicon rows would report the same data twice.
_LEXICON_CANDIDATES = (
    "lexicon/en-hi.json", "lexicon/hi-en.json", "lexicon/lexemes.json",
)


def _lexicon_files(f: PackFiles) -> list[tuple[str, list[dict]]]:
    """Every lexicon file the pack owns, with its rows."""
    manifest = f.manifest
    rels: list[str] = list(_LEXICON_CANDIDATES)
    for rel in (manifest.get("lexicon") or {}).values():
        if rel not in rels:
            rels.append(rel)
    for rel in (manifest.get("knowledge_files") or {}).values():
        if ("lexic" in rel or rel.endswith("lexemes.json")) and "concept" not in rel:
            if rel not in rels:
                rels.append(rel)
    if manifest.get("reverse_lexicon"):
        rels.append(manifest["reverse_lexicon"])
    out: list[tuple[str, list[dict]]] = []
    seen: set[str] = set()
    for rel in rels:
        if rel in seen:
            continue
        seen.add(rel)
        data = f.read_json(rel)
        if data is None:
            continue
        rows = [r for r in _rows(data, ("entries",)) if isinstance(r, dict)]
        # A file that parses but holds no rows is kept: its zero is evidence.
        out.append((rel, rows))
    return out


def _entry_form(entry: dict, prefer: tuple[str, ...]) -> str:
    for key in prefer:
        value = entry.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""


def _headwords(f: PackFiles) -> tuple[dict[str, dict], list[str]]:
    """Distinct headwords with a form and a part of speech, across all files."""
    prefer = ("hi", "en", "lemma", "word", "form", "headword")
    forms: dict[str, dict] = {}
    evidence = []
    for rel, rows in _lexicon_files(f):
        local = 0
        for entry in rows:
            form = _entry_form(entry, prefer)
            if not form or not _populated(entry.get("pos")):
                continue
            local += 1
            forms.setdefault(form, entry)
        evidence.append(f"{rel}: {local} rows with a form and a part of speech")
    return forms, evidence


def _probe_lexicon(f: PackFiles) -> tuple[int, list[str]]:
    forms, evidence = _headwords(f)
    if not evidence:
        return 0, ["no lexicon file in the pack"]
    return len(forms), [f"{len(forms)} distinct headwords with a form and a part of speech"] + evidence


def _lexicon_rows(f: PackFiles) -> int:
    """Lexicon rows with a form and a part of speech, counted per file.

    The module score counts *distinct headwords* so that a forward and a reverse
    file cannot double-count the same word.  A manifest's claim such as
    ``coverage.lexicon.entries {en-hi: 608, hi-en: 688}`` is a sum of rows, so
    the claim check compares like with like.
    """
    total = 0
    for _rel, rows in _lexicon_files(f):
        for entry in rows:
            if _entry_form(entry, ("hi", "en", "lemma", "word", "form", "headword")) and _populated(
                entry.get("pos")
            ):
                total += 1
    return total


def _grammar_rule_rows(f: PackFiles) -> int:
    """Preposition mappings plus clause patterns: what a profile calls "rules"."""
    rules = f.declared("rules") or f.optional("grammar/rules.json")
    if not isinstance(rules, dict):
        return 0
    preps = rules.get("prepositions")
    patterns = rules.get("patterns")
    return (len(preps) if isinstance(preps, dict) else 0) + (
        len(patterns) if isinstance(patterns, list) else 0
    )


def _probe_senses(f: PackFiles) -> tuple[int, list[str]]:
    count = 0
    evidence = []
    meanings = f.declared("meanings")
    if isinstance(meanings, dict):
        for key in ("polysemy", "kinship", "traps"):
            rows = meanings.get(key)
            if isinstance(rows, list) and rows:
                count += len(rows)
                evidence.append(f"lexicon/meanings.json {key}: {len(rows)}")
    senses = f.declared("senses") or f.optional("knowledge/senses.json")
    rows = [r for r in _rows(senses, ("senses", "entries")) if isinstance(r, dict)]
    if rows:
        count += len(rows)
        evidence.append(f"senses file: {len(rows)} rows")
    return count, evidence or ["no sense inventory in the pack"]


def _probe_multiword(f: PackFiles) -> tuple[int, list[str]]:
    count = 0
    evidence = []
    phrases = f.declared("phrases") or f.optional("lexicon/phrases.json", "knowledge/phrases.json")
    rows = [r for r in _rows(phrases, ("phrases", "entries")) if isinstance(r, dict)]
    if rows:
        count += len(rows)
        evidence.append(f"phrases: {len(rows)}")
    discourse = f.declared("discourse") or f.optional("grammar/discourse.json")
    if isinstance(discourse, dict):
        for key in ("compound_verbs", "light_verbs", "converbs"):
            items = discourse.get(key)
            if isinstance(items, list) and items:
                count += len(items)
                evidence.append(f"discourse {key}: {len(items)}")
    return count, evidence or ["no multiword inventory in the pack"]


def _probe_idioms(f: PackFiles) -> tuple[int, list[str]]:
    data = f.declared("idioms") or f.optional("lexicon/idioms.json", "knowledge/idioms.json")
    rows = [r for r in _rows(data, ("idioms", "entries")) if isinstance(r, dict)]
    # an idiom needs a meaning, not just a string
    complete = [r for r in rows if _populated(r.get("meaning") or r.get("gloss"))]
    if not rows:
        return 0, ["no idiom file in the pack"]
    return len(complete), [
        f"idioms with a meaning: {len(complete)} of {len(rows)} rows"
    ]


def _probe_noun_morphology(f: PackFiles) -> tuple[int, list[str]]:
    nouns: dict[str, dict] = {}
    for _rel, rows in _lexicon_files(f):
        for entry in rows:
            form = _entry_form(entry, ("hi", "en", "lemma", "word", "form"))
            if not form:
                continue
            if _populated(entry.get("gender")) and _populated(entry.get("plural")):
                nouns.setdefault(form, entry)
    if not nouns:
        return 0, ["no noun carries both a gender and a plural form"]
    return len(nouns), [f"{len(nouns)} nouns with gender and plural"]


def _probe_verb_morphology(f: PackFiles) -> tuple[int, list[str]]:
    verbs: dict[str, dict] = {}
    for _rel, rows in _lexicon_files(f):
        for entry in rows:
            form = _entry_form(entry, ("hi", "en", "lemma", "word", "form"))
            if not form:
                continue
            paradigm = entry.get("perfective") or entry.get("forms") or entry.get("paradigm")
            if _populated(entry.get("root")) and _populated(paradigm):
                verbs.setdefault(form, entry)
    if not verbs:
        return 0, ["no verb carries both a root and an inflected paradigm"]
    return len(verbs), [f"{len(verbs)} verbs with a root and inflected forms"]


def _probe_derivation(f: PackFiles) -> tuple[int, list[str]]:
    data = f.optional("morphology/derivation.json", "knowledge/derivation.json")
    rows = _rows(data, ("affixes", "rules", "derivations", "compounds"))
    rows = rows + _stub_content(f, "morphology", "derivation")
    if rows:
        return len(rows), [f"derivation records: {len(rows)}"]
    return 0, ["no affix or compounding inventory: no file, and the module folder holds no rows"]


def _probe_parts_of_speech(f: PackFiles) -> tuple[int, list[str]]:
    by_pos: dict[str, int] = {}
    for _rel, rows in _lexicon_files(f):
        for entry in rows:
            pos = entry.get("pos")
            if isinstance(pos, str) and pos.strip():
                by_pos[pos.strip()] = by_pos.get(pos.strip(), 0) + 1
    solid = {pos: n for pos, n in by_pos.items() if n >= 5}
    if not solid:
        return 0, ["no part-of-speech tag carries five or more entries"]
    detail = ", ".join(f"{pos} {n}" for pos, n in sorted(solid.items(), key=lambda kv: -kv[1]))
    return len(solid), [f"{len(solid)} parts of speech with 5+ entries: {detail}"]


def _probe_pronouns(f: PackFiles) -> tuple[int, list[str]]:
    data = f.declared("pronouns") or f.optional("grammar/pronouns.json")
    rows = [r for r in _rows(data, ("pronouns", "entries")) if isinstance(r, dict)]
    with_forms = [
        r for r in rows
        if _populated(r.get("forms")) or _populated(r.get("hi")) or _populated(r.get("en"))
    ]
    if not with_forms:
        return 0, ["no pronoun table in the pack"]
    return len(with_forms), [f"pronoun rows: {len(with_forms)} of {len(rows)}"]


def _probe_function_words(f: PackFiles) -> tuple[int, list[str]]:
    count = 0
    evidence = []
    rules = f.declared("rules") or f.optional("grammar/rules.json")
    if isinstance(rules, dict):
        preps = rules.get("prepositions")
        if isinstance(preps, dict) and preps:
            count += len(preps)
            evidence.append(f"prepositions: {len(preps)}")
    discourse = f.declared("discourse") or f.optional("grammar/discourse.json")
    if isinstance(discourse, dict):
        for key in ("particles", "connectives"):
            items = discourse.get(key)
            if isinstance(items, list) and items:
                count += len(items)
                evidence.append(f"discourse {key}: {len(items)}")
    return count, evidence or ["no function-word inventory in the pack"]


_TYPOLOGY_FIELDS = ("word_order", "adposition", "alignment", "head_direction")


def _probe_word_order(f: PackFiles) -> tuple[int, list[str]]:
    typology = f.profile.get("typology") or {}
    if not isinstance(typology, dict):
        return 0, ["language-profile.json: no typology block"]
    count = 0
    parts = []
    for key in _TYPOLOGY_FIELDS:
        if _populated(typology.get(key)):
            count += 1
            parts.append(key)
    notes = typology.get("notes")
    if isinstance(notes, list):
        live = [n for n in notes if _populated(n)]
        if live:
            count += len(live)
            parts.append(f"notes {len(live)}")
    if not count:
        return 0, ["language-profile.json typology: no order facts (placeholders only)"]
    return count, [f"language-profile.json typology: {', '.join(parts)}"]


_SYNTAX_FIELDS = ("negation", "questions", "voice", "agreement", "subordination",
                  "information_structure")


def _probe_clauses(f: PackFiles) -> tuple[int, list[str]]:
    count = 0
    evidence = []
    rules = f.declared("rules") or f.optional("grammar/rules.json")
    if isinstance(rules, dict):
        patterns = rules.get("patterns")
        if isinstance(patterns, list) and patterns:
            with_example = [p for p in patterns if isinstance(p, dict) and _populated(p.get("hindi"))]
            count += len(with_example)
            evidence.append(f"rules.patterns with an example: {len(with_example)} of {len(patterns)}")
    syntax = f.profile.get("syntax") or {}
    if isinstance(syntax, dict):
        patterns = syntax.get("clause_patterns")
        if isinstance(patterns, list) and patterns:
            count += len(patterns)
            evidence.append(f"language-profile.json syntax.clause_patterns: {len(patterns)}")
        filled = [k for k in _SYNTAX_FIELDS if _populated(syntax.get(k))]
        if filled:
            count += len(filled)
            evidence.append(f"syntax fields: {', '.join(filled)}")
    return count, evidence or ["no clause pattern in the pack"]


def _probe_concepts(f: PackFiles) -> tuple[int, list[str]]:
    count = 0
    evidence = []
    for rel in ("lexicon/hi-concepts.json", "lexicon/en-concepts.json",
                "knowledge/concepts.json"):
        data = f.read_json(rel)
        rows = [r for r in _rows(data, ("entries",)) if isinstance(r, dict)]
        live = [r for r in rows if _populated(r.get("concept"))]
        if live:
            count += len(live)
            evidence.append(f"{rel}: {len(live)} rows with a concept id")
    return count, evidence or ["no concept mapping in the pack"]


def _probe_pragmatics(f: PackFiles) -> tuple[int, list[str]]:
    pragmatics = f.profile.get("pragmatics") or {}
    if not isinstance(pragmatics, dict):
        return 0, ["language-profile.json: no pragmatics block"]
    filled = [k for k, v in pragmatics.items() if _populated(v)]
    if not filled:
        return 0, ["language-profile.json pragmatics: placeholders only"]
    return len(filled), [f"language-profile.json pragmatics: {', '.join(filled)}"]


def _probe_named_entities(f: PackFiles) -> tuple[int, list[str]]:
    data = f.read_json("lexicon/proper-nouns.json") or f.declared("proper_nouns")
    if not isinstance(data, dict):
        return 0, ["no proper-nouns file in the pack"]
    flat = data.get("flat")
    if isinstance(flat, dict) and flat:
        return len(flat), [f"lexicon/proper-nouns.json flat: {len(flat)} names"]
    total = 0
    parts = []
    for key, value in data.items():
        if isinstance(value, dict) and value and key != "fields":
            total += len(value)
            parts.append(f"{key} {len(value)}")
    if not total:
        return 0, ["lexicon/proper-nouns.json: no name rows"]
    return total, [f"lexicon/proper-nouns.json: {', '.join(parts)}"]


def _probe_numerals(f: PackFiles) -> tuple[int, list[str]]:
    count = 0
    evidence = []
    sources = _script_sources(f)
    numerals = 0
    for _rel, inventory in sources:
        rows = inventory.get("numerals")
        if isinstance(rows, list) and len(rows) > numerals:
            numerals = len(rows)
    if numerals:
        count += numerals
        evidence.append(f"script numerals: {numerals}")
    names = f.read_json("lexicon/proper-nouns.json")
    if isinstance(names, dict):
        for key in ("months", "days"):
            block = names.get(key)
            if isinstance(block, dict) and block:
                count += len(block)
                evidence.append(f"proper-nouns {key}: {len(block)}")
    number_words: dict[str, dict] = {}
    for _rel, rows in _lexicon_files(f):
        for entry in rows:
            form = _entry_form(entry, ("hi", "en", "lemma", "word", "form"))
            if form and entry.get("pos") == "num":
                number_words.setdefault(form, entry)
    if number_words:
        count += len(number_words)
        evidence.append(f"lexicon number words: {len(number_words)}")
    return count, evidence or ["no numeral or date data in the pack"]


def _probe_dialects(f: PackFiles) -> tuple[int, list[str]]:
    count = 0
    evidence = []
    identity = f.profile.get("identity") or {}
    varieties = identity.get("varieties") if isinstance(identity, dict) else None
    if isinstance(varieties, list):
        live = [v for v in varieties if _populated(v)]
        if live:
            count += len(live)
            evidence.append(f"profile identity.varieties: {len(live)}")
    standard = identity.get("standard_variety") if isinstance(identity, dict) else None
    if _populated(standard):
        count += 1
        evidence.append("profile identity.standard_variety is stated")
    return count, evidence or ["no variety record: profile lists no varieties"]


def _probe_generation(f: PackFiles) -> tuple[int, list[str]]:
    rules = f.declared("rules") or f.optional("grammar/rules.json")
    if not isinstance(rules, dict):
        return 0, ["no grammar rules file in the pack"]
    agreement = rules.get("agreement")
    live = {k: v for k, v in agreement.items() if _populated(v)} if isinstance(agreement, dict) else {}
    if not live:
        return 0, ["rules.agreement: no realisation rule"]
    return len(live), [f"rules.agreement: {len(live)} rules ({', '.join(live)})"]


def _probe_transfer(f: PackFiles) -> tuple[int, list[str]]:
    count = 0
    evidence = []
    rules = f.declared("rules") or f.optional("grammar/rules.json")
    if isinstance(rules, dict):
        preps = rules.get("prepositions")
        if isinstance(preps, dict) and preps:
            count += len(preps)
            evidence.append(f"prepositions → postpositions: {len(preps)}")
    discourse = f.declared("discourse") or f.optional("grammar/discourse.json")
    if isinstance(discourse, dict):
        narrative = discourse.get("narrative")
        if isinstance(narrative, dict):
            live = [k for k, v in narrative.items() if _populated(v)]
            if live:
                count += len(live)
                evidence.append(f"discourse.narrative: {len(live)} prose rules ({', '.join(live)})")
        for key in ("relative_correlatives", "negative_converb"):
            items = discourse.get(key)
            if isinstance(items, list) and items:
                count += len(items)
                evidence.append(f"discourse {key}: {len(items)}")
            elif isinstance(items, dict):
                live = [k for k, v in items.items() if _populated(v)]
                if live:
                    count += len(live)
                    evidence.append(f"discourse {key}: {len(live)}")
    return count, evidence or ["no transfer rule in the pack"]


def _probe_exceptions(f: PackFiles) -> tuple[int, list[str]]:
    data = f.optional("exceptions/irregular-forms.json", "knowledge/exceptions.json")
    rows = [r for r in _rows(data, ("irregular", "exceptions", "records")) if isinstance(r, dict)]
    live = [r for r in rows if set(r) - _DESCRIPTOR_KEYS]
    live += _stub_content(f, "exceptions", "irregular-forms")
    if live:
        return len(live), [f"irregular forms: {len(live)}"]
    return 0, ["no irregular-form inventory: no file, and the module folder holds no rows"]


def _corpus_pairs() -> dict[str, int]:
    """Gold pairs in the shared narrative corpus, per language involved."""
    try:
        data = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return {}
    counts: dict[str, int] = {}
    if not isinstance(data, dict):
        return counts
    for key, rows in data.items():
        if not isinstance(rows, list) or not rows:
            continue
        langs = [part for part in key.split("_") if part]
        for lang in langs:
            counts[lang] = counts.get(lang, 0) + len(rows)
    return counts


def _probe_evaluation(f: PackFiles) -> tuple[int, list[str]]:
    count = 0
    evidence = []
    evaluation = f.declared("evaluation") or f.optional("knowledge/evaluation.json")
    rows = [r for r in _rows(evaluation, ("examples", "cases")) if isinstance(r, dict)]
    if rows:
        count += len(rows)
        evidence.append(f"pack evaluation examples: {len(rows)}")
    stub = f.module_stub({"category": "evaluation", "name": "test-cases"})
    stub_rows = _content_records(stub)
    if stub_rows:
        count += len(stub_rows)
        evidence.append(f"evaluation/test-cases: {len(stub_rows)} content rows")
    pairs = _corpus_pairs().get(f.code, 0)
    if pairs:
        count += pairs
        evidence.append(f"tests/data/narrative-corpus.json: {pairs} gold pairs")
    return count, evidence or ["no gold pair and no evaluation file for this pack"]


def _probe_sources(f: PackFiles) -> tuple[int, list[str]]:
    count = 0
    evidence = []
    notes = f.read_json("sources/wikipedia-grammar.json")
    if isinstance(notes, dict):
        sources = notes.get("sources")
        if isinstance(sources, list) and sources:
            count += len(sources)
            evidence.append(f"sources/wikipedia-grammar.json: {len(sources)} references")
        features = notes.get("grammar_features")
        if isinstance(features, dict) and features:
            count += len(features)
            evidence.append(f"grammar features from the article: {len(features)}")
    provenance = f.profile.get("provenance") or {}
    if isinstance(provenance, dict):
        sources = provenance.get("sources")
        if isinstance(sources, list) and sources:
            count += len(sources)
            evidence.append(f"language-profile.json provenance: {len(sources)} sources")
    return count, evidence or ["no source record in the pack"]


def _probe_coverage(f: PackFiles) -> tuple[int, list[str]]:
    count = 0
    evidence = []
    coverage = f.read_json("coverage.json")
    if isinstance(coverage, dict):
        modules = coverage.get("modules")
        if isinstance(modules, list) and modules:
            count += len(modules)
            evidence.append(f"coverage.json: {len(modules)} module rows")
    block = f.profile.get("coverage") or {}
    if isinstance(block, dict):
        filled = [k for k, v in block.items() if _populated(v)]
        if filled:
            count += len(filled)
            evidence.append(f"language-profile.json coverage: {', '.join(filled)}")
    return count, evidence or ["no coverage file in the pack"]


PROBES: dict[str, Callable[[PackFiles], tuple[int, list[str]]]] = {
    "identity": _probe_identity,
    "script": _probe_script,
    "phonology": _probe_phonology,
    "prosody": _probe_prosody,
    "pronunciation": _probe_pronunciation,
    "orthography": _probe_orthography,
    "lexicon": _probe_lexicon,
    "senses": _probe_senses,
    "multiword": _probe_multiword,
    "idioms": _probe_idioms,
    "noun_morphology": _probe_noun_morphology,
    "verb_morphology": _probe_verb_morphology,
    "derivation": _probe_derivation,
    "parts_of_speech": _probe_parts_of_speech,
    "pronouns": _probe_pronouns,
    "function_words": _probe_function_words,
    "word_order": _probe_word_order,
    "clauses": _probe_clauses,
    "concepts": _probe_concepts,
    "pragmatics": _probe_pragmatics,
    "named_entities": _probe_named_entities,
    "numerals": _probe_numerals,
    "dialects": _probe_dialects,
    "generation": _probe_generation,
    "transfer": _probe_transfer,
    "exceptions": _probe_exceptions,
    "evaluation": _probe_evaluation,
    "sources": _probe_sources,
    "coverage": _probe_coverage,
}


def _probe_unmeasured(f: PackFiles) -> tuple[int, list[str]]:
    return 0, ["no probe is registered for this module; measured as 0"]


# -------------------------------------------------------------- results ----


@dataclass
class ModuleResult:
    key: str
    name: str
    category: str
    purpose: str
    unit: str
    count: int
    target: int
    score: int
    evidence: list[str] = field(default_factory=list)

    @property
    def reason(self) -> str:
        if self.count == 0:
            return f"no content: {self.evidence[0] if self.evidence else 'nothing measured'}"
        if self.score >= 100:
            return f"{self.count} {self.unit} — target {self.target} reached"
        return f"{self.count}/{self.target} {self.unit} ({self.score}%)"

    def as_dict(self) -> dict:
        return {
            "key": self.key,
            "name": self.name,
            "category": self.category,
            "unit": self.unit,
            "count": self.count,
            "target": self.target,
            "score": self.score,
            "reason": self.reason,
            "evidence": self.evidence,
        }


@dataclass
class Claim:
    """One statement a pack makes about itself, and what the files show."""

    kind: str
    source: str
    claimed: Any
    measured: Any
    detail: str
    overstated: bool

    def as_dict(self) -> dict:
        return {
            "kind": self.kind,
            "source": self.source,
            "claimed": self.claimed,
            "measured": self.measured,
            "detail": self.detail,
            "overstated": self.overstated,
        }


@dataclass
class LanguageReport:
    code: str
    name: str
    pack_path: str
    manifest_status: str | None
    profile_status: str | None
    registry_status: str | None
    claimed_tier: str | None
    measured_tier: str
    score: float
    modules: list[ModuleResult]
    claims: list[Claim] = field(default_factory=list)

    # -- derived -------------------------------------------------------
    @property
    def covered(self) -> int:
        return sum(1 for m in self.modules if m.score >= COVERED_FLOOR)

    @property
    def modules_with_content(self) -> int:
        return sum(1 for m in self.modules if m.count > 0)

    @property
    def core_min(self) -> int:
        scores = [m.score for m in self.modules if m.key in CORE_MODULES]
        return min(scores) if scores else 0

    @property
    def module_min(self) -> int:
        return min((m.score for m in self.modules), default=0)

    @property
    def overclaims(self) -> list[Claim]:
        return [c for c in self.claims if c.overstated]

    @property
    def status_overstated(self) -> bool:
        """True when the pack claims a tier it does not earn."""
        return any(c.kind == "status" and c.overstated for c in self.claims)

    def module(self, key: str) -> ModuleResult:
        for m in self.modules:
            if m.key == key:
                return m
        raise KeyError(key)

    def as_dict(self) -> dict:
        return {
            "code": self.code,
            "name": self.name,
            "pack_path": self.pack_path,
            "manifest_status": self.manifest_status,
            "profile_status": self.profile_status,
            "registry_status": self.registry_status,
            "claimed_tier": self.claimed_tier,
            "measured_tier": self.measured_tier,
            "score": round(self.score, 1),
            "modules_covered": self.covered,
            "modules_with_content": self.modules_with_content,
            "modules_total": len(self.modules),
            "core_min": self.core_min,
            "module_min": self.module_min,
            "overclaim_count": len(self.overclaims),
            "overclaims": [c.as_dict() for c in self.overclaims],
            "claims": [c.as_dict() for c in self.claims],
            "modules": [m.as_dict() for m in self.modules],
        }


# ------------------------------------------------------------ measuring ----


def load_architecture(path: str | Path = ARCHITECTURE_PATH) -> list[dict]:
    """The module list of the architecture file — the only source of truth."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    modules = data.get("modules")
    if not isinstance(modules, list) or not modules:
        raise ValueError(f"{path}: no modules list")
    return modules


def _claimed_tier_for(status: Any) -> str | None:
    if not isinstance(status, str):
        return None
    return CLAIM_STATUS_MAP.get(status.strip().lower())


def _registry_status(code: str) -> str | None:
    """The status the registries give a language, if any (languages.json first)."""
    for path in (LANGUAGES_PATH, LANGUAGE_REGISTRY_PATH):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError, UnicodeDecodeError):
            continue
        rows = data.get("languages") if isinstance(data, dict) else data
        if isinstance(rows, dict):
            rows = list(rows.values())
        if not isinstance(rows, list):
            continue
        for row in rows:
            if isinstance(row, dict) and row.get("code") == code and isinstance(row.get("status"), str):
                return row["status"]
    return None


def _claimed_count(block: Any, key: str) -> int | None:
    """Read a numeric claim out of a profile coverage block."""
    if not isinstance(block, dict):
        return None
    value = block.get(key)
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return int(value)
    if isinstance(value, dict):
        total = 0
        found = False
        for item in value.values():
            if isinstance(item, (int, float)) and not isinstance(item, bool):
                total += int(item)
                found = True
        return total if found else None
    return None


def measure_pack(code_or_path: str | Path, modules: list[dict] | None = None) -> LanguageReport:
    """Measure one pack from its files.  ``code_or_path`` is a code or a path."""
    modules = modules or load_architecture()
    path = Path(code_or_path)
    if not path.exists():
        path = PACK_ROOT / str(code_or_path)
    files = PackFiles(path)

    results: list[ModuleResult] = []
    for module in modules:
        key = module["key"]
        target = MODULE_TARGETS.get(key, ModuleTarget(DEFAULT_TARGET, "records", "unregistered module"))
        probe = PROBES.get(key, _probe_unmeasured)
        count, evidence = probe(files)
        count = max(0, int(count))
        score = 0 if target.target <= 0 else min(100, round(100 * count / target.target))
        results.append(ModuleResult(
            key=key,
            name=module["name"],
            category=module["category"],
            purpose=module.get("purpose", ""),
            unit=target.unit,
            count=count,
            target=target.target,
            score=score,
            evidence=list(evidence),
        ))

    score = round(sum(m.score for m in results) / len(results), 1) if results else 0.0
    covered = sum(1 for m in results if m.score >= COVERED_FLOOR)
    core_min = min((m.score for m in results if m.key in CORE_MODULES), default=0)
    module_min = min((m.score for m in results), default=0)
    with_content = sum(1 for m in results if m.count > 0)
    measured_tier = tier_for(score, covered, core_min, module_min, with_content)

    manifest = files.manifest
    profile = files.profile
    manifest_status = manifest.get("status")
    profile_status = profile.get("status")
    registry_status = _registry_status(files.code)

    claims = _collect_claims(
        files=files,
        results=results,
        measured_tier=measured_tier,
        manifest_status=manifest_status,
        profile_status=profile_status,
        registry_status=registry_status,
    )
    status_claims = [c for c in claims if c.kind == "status" and isinstance(c.claimed, str)]
    claimed_tier = max((c.claimed for c in status_claims), key=tier_rank, default=None)

    return LanguageReport(
        code=files.code,
        name=manifest.get("name") or profile.get("identity", {}).get("name") or files.code,
        pack_path=str(path.relative_to(ROOT)) if ROOT in path.resolve().parents or path.parent == ROOT else str(path),
        manifest_status=manifest_status,
        profile_status=profile_status,
        registry_status=registry_status,
        claimed_tier=claimed_tier,
        measured_tier=measured_tier,
        score=score,
        modules=results,
        claims=claims,
    )


def _collect_claims(
    files: PackFiles,
    results: list[ModuleResult],
    measured_tier: str,
    manifest_status: Any,
    profile_status: Any,
    registry_status: Any,
) -> list[Claim]:
    claims: list[Claim] = []
    by_key = {m.key: m for m in results}

    # -- status claims --------------------------------------------------
    # ``_template`` is a directory skeleton, not a language: its status
    # describes the template, so it is not compared with a measured tier.
    is_template = files.code.startswith("_")
    for source, status in (
        ("packs/{}/pack.json status".format(files.code), manifest_status),
        ("packs/{}/language-profile.json status".format(files.code), profile_status),
    ):
        if is_template:
            break
        claimed = _claimed_tier_for(status)
        if claimed is None:
            continue
        overstated = tier_rank(claimed) > tier_rank(measured_tier)
        claims.append(Claim(
            kind="status",
            source=source,
            claimed=claimed,
            measured=measured_tier,
            detail=(
                f"status '{status}' claims tier '{claimed}'; the files measure "
                f"'{measured_tier}' ({_tier_reason(results, measured_tier)})"
            ),
            overstated=overstated,
        ))

    coverage_file = files.read_json("coverage.json")
    if isinstance(coverage_file, dict):
        status = coverage_file.get("overall_status")
        claimed = _claimed_tier_for(status)
        if claimed is not None:
            overstated = tier_rank(claimed) > tier_rank(measured_tier)
            claims.append(Claim(
                kind="status",
                source=f"packs/{files.code}/coverage.json overall_status",
                claimed=claimed,
                measured=measured_tier,
                detail=f"coverage.json says '{status}'; the files measure '{measured_tier}'",
                overstated=overstated,
            ))

    if registry_status is not None and not is_template:
        claimed = _claimed_tier_for(registry_status)
        if claimed is not None:
            overstated = tier_rank(claimed) > tier_rank(measured_tier)
            claims.append(Claim(
                kind="status",
                source="data/languages.json status",
                claimed=claimed,
                measured=measured_tier,
                detail=(
                    f"the language registry lists '{registry_status}' for {files.code}; "
                    f"the pack files measure '{measured_tier}'"
                ),
                overstated=overstated,
            ))

    # -- numeric claims in the profile's coverage block -----------------
    coverage = files.profile.get("coverage")
    if isinstance(coverage, dict):
        checks = (
            ("lexicon", "entries", "lexicon"),
            ("grammar", "rules", "transfer"),
            ("script", "inventory_items", "script"),
            ("evaluation", "examples", "evaluation"),
        )
        for block_key, field_name, module_key in checks:
            block = coverage.get(block_key)
            claimed_count = _claimed_count(block, field_name)
            module = by_key.get(module_key)
            if claimed_count is None or module is None:
                continue
            if module_key == "lexicon":
                measured_count = _lexicon_rows(files)
            elif module_key == "transfer":
                measured_count = _grammar_rule_rows(files)
            else:
                measured_count = module.count
            overstated = claimed_count > measured_count
            claims.append(Claim(
                kind="count",
                source=f"packs/{files.code}/language-profile.json coverage.{block_key}.{field_name}",
                claimed=claimed_count,
                measured=measured_count,
                detail=(
                    f"profile claims {claimed_count} {field_name}; the files hold "
                    f"{measured_count} ({module_key})"
                ),
                overstated=overstated,
            ))

    # An empty knowledge file is only a *false* claim for a pack that calls
    # itself at least partial: a scaffold that declares an empty file is telling
    # the truth about being a scaffold.
    claimed_rank = max(
        (tier_rank(c.claimed) for c in claims if c.kind == "status" and isinstance(c.claimed, str)),
        default=0,
    )
    claims_more_than_scaffold = claimed_rank >= tier_rank("partial")

    # -- a translation claim needs a lexicon ----------------------------
    lexicon = by_key.get("lexicon")
    if files.manifest.get("translation_enabled") is True and lexicon is not None and lexicon.count == 0:
        claims.append(Claim(
            kind="translation",
            source=f"packs/{files.code}/pack.json translation_enabled",
            claimed=True,
            measured=0,
            detail=(
                "manifest enables translation, but no lexicon file in the pack "
                "holds a single headword with a form"
            ),
            overstated=claims_more_than_scaffold,
        ))

    # -- declared knowledge files that hold nothing ---------------------
    # A template ships its knowledge files empty on purpose; that is not a claim.
    for name, rel in ([] if is_template else sorted((files.manifest.get("knowledge_files") or {}).items())):
        data = files.read_json(rel)
        if data is None:
            continue
        rows = _rows(data, ("entries", "records", "rules", "examples", "phrases", "idioms"))
        if rows:
            continue
        empty_block = isinstance(data, dict) and not any(
            isinstance(v, list) and v for v in data.values()
        )
        if isinstance(data, list) and not data or empty_block:
            claims.append(Claim(
                kind="empty-file",
                source=f"packs/{files.code}/{rel}",
                claimed=name,
                measured=0,
                detail=f"manifest declares knowledge file '{name}' ({rel}); it holds no rows",
                overstated=claims_more_than_scaffold,
            ))

    return claims


def _tier_reason(results: list[ModuleResult], tier: str) -> str:
    """Why the measurement lands on this tier — and what the next one needs."""
    mean = sum(m.score for m in results) / len(results) if results else 0.0
    covered = sum(1 for m in results if m.score >= COVERED_FLOOR)
    core_min = min((m.score for m in results if m.key in CORE_MODULES), default=0)
    module_min = min((m.score for m in results), default=0)
    with_content = sum(1 for m in results if m.count > 0)
    text = (
        f"mean {mean:.1f}, {covered}/{len(results)} modules covered, "
        f"{with_content} holding content, weakest core module {core_min}, "
        f"weakest module {module_min}"
    )
    index = tier_rank(tier)
    if index + 1 < len(TIER_ORDER):
        nxt = TIER_ORDER[index + 1]
        gate = TIER_GATES[nxt]
        missing = []
        if mean < gate.mean:
            missing.append(f"mean>={gate.mean}")
        if covered < gate.covered:
            missing.append(f"{gate.covered} modules covered")
        if core_min < gate.core:
            missing.append(f"every core module >={gate.core}")
        if module_min < gate.every_module:
            missing.append(f"every module >={gate.every_module}")
        text += f"; '{nxt}' still needs " + ", ".join(missing)
    return text


def pack_codes(root: str | Path = PACK_ROOT) -> list[str]:
    """Every directory with a pack.json, including ``_template``."""
    root = Path(root)
    if not root.exists():
        return []
    return sorted(p.name for p in root.iterdir() if p.is_dir() and (p / "pack.json").is_file())


def measure_all(root: str | Path = PACK_ROOT) -> list[LanguageReport]:
    modules = load_architecture()
    return [measure_pack(Path(root) / code, modules) for code in pack_codes(root)]


# --------------------------------------------------------------- report ----


def build_report(root: str | Path = PACK_ROOT) -> dict:
    """The full, deterministic report for every pack."""
    modules = load_architecture()
    reports = measure_all(root)
    by_tier: dict[str, int] = {tier: 0 for tier in TIER_ORDER}
    for report in reports:
        by_tier[report.measured_tier] = by_tier.get(report.measured_tier, 0) + 1
    overstated = [r.code for r in reports if r.status_overstated]
    return {
        "schema": SCHEMA,
        "generated_by": "polyglot.knowledge.completeness",
        "note": (
            "Generated by `python3 -m polyglot completeness --write`. Every count "
            "here is read from the pack files at generation time; no figure is "
            "hand-written."
        ),
        "architecture": str(ARCHITECTURE_PATH.relative_to(ROOT)),
        "modules": [
            {
                "key": m["key"],
                "name": m["name"],
                "category": m["category"],
                "purpose": m.get("purpose", ""),
                "unit": MODULE_TARGETS.get(m["key"], ModuleTarget(DEFAULT_TARGET, "records", "")).unit,
                "target": MODULE_TARGETS.get(m["key"], ModuleTarget(DEFAULT_TARGET, "records", "")).target,
                "core": m["key"] in CORE_MODULES,
            }
            for m in modules
        ],
        "tiers": {
            "order": list(TIER_ORDER),
            "covered_floor": COVERED_FLOOR,
            "core_modules": list(CORE_MODULES),
            "gates": {
                tier: {
                    "mean": TIER_GATES[tier].mean,
                    "covered": TIER_GATES[tier].covered,
                    "core": TIER_GATES[tier].core,
                    "every_module": TIER_GATES[tier].every_module,
                    "modules_with_content": TIER_GATES[tier].content,
                    "meaning": TIER_MEANING[tier],
                }
                for tier in TIER_ORDER
            },
        },
        "packs": [r.as_dict() for r in reports],
        "totals": {
            "packs": len(reports),
            "modules_per_pack": len(modules),
            "by_tier": by_tier,
            "status_overstated": overstated,
            "overclaim_count": sum(len(r.overclaims) for r in reports),
            "highest": max(reports, key=lambda r: (r.score, r.covered), default=None).code if reports else None,
        },
    }


def write_report(path: str | Path = REPORT_PATH, root: str | Path = PACK_ROOT) -> Path:
    path = Path(path)
    report = build_report(root)
    path.write_text(
        json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    return path


# ------------------------------------------------------------------ CLI ----


def _score_bar(score: int, width: int = 10) -> str:
    filled = round(score / 100 * width)
    return "█" * filled + "·" * (width - filled)


def format_table(reports: list[LanguageReport]) -> str:
    """The per-language table: tier and score, claim beside measurement."""
    header = f"{'code':<10}{'language':<18}{'claimed':<11}{'measured':<11}{'score':>6}  {'':<10}{'covered':>8}"
    lines = [header, "-" * len(header)]
    for r in sorted(reports, key=lambda x: (-x.score, x.code)):
        claimed = r.claimed_tier or "-"
        flag = " !" if r.status_overstated else ""
        lines.append(
            f"{r.code:<10}{(r.name[:17]):<18}{claimed:<11}{r.measured_tier:<11}"
            f"{r.score:>6.1f}  {_score_bar(int(r.score)):<10}{r.covered:>4}/{len(r.modules):<3}{flag}"
        )
    lines.append("")
    lines.append("claimed = strongest tier any manifest or registry claims for the pack")
    lines.append("! = the pack claims a tier it does not earn")
    return "\n".join(lines)


def format_pack(report: LanguageReport) -> str:
    """One pack, module by module."""
    lines = [
        f"{report.code} — {report.name}",
        f"  manifest status : {report.manifest_status}",
        f"  profile status  : {report.profile_status}",
        f"  registry status : {report.registry_status}",
        f"  claimed tier    : {report.claimed_tier or '-'}",
        f"  measured tier   : {report.measured_tier}  (score {report.score:.1f}, "
        f"{report.covered}/{len(report.modules)} modules covered, "
        f"{report.modules_with_content} holding content)",
        "",
        f"  {'module':<30}{'count':>7}{'target':>8}{'score':>7}  reason",
        "  " + "-" * 96,
    ]
    for m in report.modules:
        lines.append(
            f"  {m.key:<30}{m.count:>7}{m.target:>8}{m.score:>7}  {m.reason}"
        )
    if report.claims:
        lines.append("")
        lines.append("  claims checked against the files:")
        for c in report.claims:
            mark = "✗ overclaim" if c.overstated else "✓ supported"
            lines.append(f"  {mark:<13} [{c.kind}] {c.source}: {c.detail}")
    return "\n".join(lines)


def cmd_completeness(args) -> int:
    """Entry point for ``python3 -m polyglot completeness``."""
    modules = load_architecture()
    if getattr(args, "write", False):
        path = write_report()
        print(f"wrote {path.relative_to(ROOT)}", file=sys.stdout)
    if getattr(args, "pack", None):
        if not (PACK_ROOT / args.pack).is_dir():
            print(f"no such pack: {args.pack}", file=sys.stderr)
            return 2
        reports = [measure_pack(args.pack, modules)]
    else:
        reports = measure_all()

    if getattr(args, "json", False):
        payload = (
            reports[0].as_dict() if len(reports) == 1 and getattr(args, "pack", None)
            else {
                "schema": SCHEMA,
                "packs": [r.as_dict() for r in reports],
                "totals": {
                    "packs": len(reports),
                    "status_overstated": [r.code for r in reports if r.status_overstated],
                },
            }
        )
        print(json.dumps(payload, ensure_ascii=False, indent=1))
    elif getattr(args, "pack", None):
        print(format_pack(reports[0]))
    else:
        print(format_table(reports))

    fail_under = getattr(args, "fail_under", None)
    if fail_under:
        rank = tier_rank(fail_under)
        offenders = [
            r for r in reports
            if r.claimed_tier is not None
            and tier_rank(r.claimed_tier) >= rank
            and tier_rank(r.measured_tier) < tier_rank(r.claimed_tier)
        ]
        if offenders:
            print("", file=sys.stderr)
            for r in offenders:
                print(
                    f"FAIL {r.code}: claims '{r.claimed_tier}' but earns "
                    f"'{r.measured_tier}' (score {r.score:.1f})",
                    file=sys.stderr,
                )
            return 1
        return 0

    if getattr(args, "strict", False) and any(r.status_overstated for r in reports):
        return 1
    return 0
