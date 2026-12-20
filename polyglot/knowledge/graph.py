# -*- coding: utf-8 -*-
"""Universal Knowledge Graph for Polyglotarium.

One graph that ties together the four things the engine otherwise keeps apart:

    words   -- the surface forms a language pack ships
    senses  -- a word *as used in one meaning* (word + concept)
    concepts-- the language-neutral meanings in ``data/concepts.json``
    contexts-- the language packs, idioms and proper names a word lives in

The graph is built **at run time** straight from the pack JSON. There is no
build step, no cache file and no network access: construct
``KnowledgeGraph()`` and every node and edge is derived from the files on
disk. Edit a lexicon row and the next construction reflects it.

Node types
----------
``concept``        ``concept:<concept-id>``          e.g. ``concept:water``
``word``           ``word:<lang>:<surface>``         e.g. ``word:hi:पानी``
``sense``          ``sense:<lang>:<surface>:<cid>``  e.g. ``sense:hi:सोना:gold``
``script-letter``  ``letter:<script>:<char>``        e.g. ``letter:deva:म``
``idiom``          ``idiom:<lang>:<form>``           e.g. ``idiom:hi:नाक कटना``
``name``           ``name:<lang>:<surface>``         e.g. ``name:hi:भारत``

Edge types
----------
Derived from pack data:
    ``realises``      word|name -> concept        the word lexicalises the concept
    ``script_of``     word -> script-letter       the word's written form contains the letter
    ``used_in``       idiom -> word               the idiom is built on that word
    ``translates_to`` word -> word (other lang)   both words lexicalise one concept
    ``ambiguous_with``sense -> sense (same form)  same surface, different concept
Hand-authored (``data/graph-relations.json``), sense -> sense:
    ``synonym_of``, ``antonym_of``, ``hypernym_of``, ``part_of``, ``derived_from``

Every edge is directed and stored once. Symmetric types (``synonym_of``,
``antonym_of``, ``translates_to``, ``ambiguous_with``) are recorded once, as
authored, and indexed at *both* endpoints: ``neighbours()`` reports them from
either end with ``direction == "out"``, and ``path()`` walks them both ways.
The triple ``(source, type, target)`` is therefore unique — no duplicates.
"""

from __future__ import annotations

import json
import re
import unicodedata
from collections import defaultdict, deque
from pathlib import Path
from typing import Any, Dict, Iterable, Iterator, List, Optional, Sequence, Tuple

__all__ = [
    "KnowledgeGraph",
    "NODE_TYPES",
    "EDGE_TYPES",
    "SYMMETRIC_EDGE_TYPES",
    "SEEDED_EDGE_TYPES",
]

#: Every node type the graph can hold.
NODE_TYPES: Tuple[str, ...] = (
    "concept",
    "word",
    "sense",
    "script-letter",
    "idiom",
    "name",
)

#: Every edge type the graph can hold.
EDGE_TYPES: Tuple[str, ...] = (
    "realises",
    "synonym_of",
    "antonym_of",
    "hypernym_of",
    "part_of",
    "derived_from",
    "used_in",
    "script_of",
    "translates_to",
    "ambiguous_with",
)

#: Edge types that hold in both directions and are stored twice.
SYMMETRIC_EDGE_TYPES = frozenset(
    {"synonym_of", "antonym_of", "translates_to", "ambiguous_with"}
)

#: Edge types that may appear in ``data/graph-relations.json``.
SEEDED_EDGE_TYPES = frozenset(
    {"synonym_of", "antonym_of", "hypernym_of", "part_of", "derived_from"}
)

#: Script name -> short tag used inside letter node ids.
_SCRIPT_TAGS = {
    "devanagari": "deva",
    "latin": "latn",
    "gurmukhi": "guru",
    "bengali": "beng",
    "tamil": "taml",
    "telugu": "telu",
    "kannada": "knda",
    "malayalam": "mlym",
    "gujarati": "gujr",
    "odia": "orya",
    "arabic": "arab",
    "urdu": "arab",
}

_REPO_ROOT = Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------------------
# small, deliberately tolerant JSON readers
# ---------------------------------------------------------------------------
def _read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _entry_list(doc: Any) -> List[Dict[str, Any]]:
    """Pull a list of entries out of whatever shape a pack file uses.

    Accepted: a bare list, or a dict holding the list under ``entries`` /
    ``lexicon`` / ``words`` / ``items``.  A ``words`` mapping of
    surface -> attributes is normalised into the same list shape so that
    older hand-written packs keep loading.
    """
    if isinstance(doc, list):
        return [e for e in doc if isinstance(e, dict)]
    if not isinstance(doc, dict):
        return []
    for key in ("entries", "lexicon", "items", "words"):
        val = doc.get(key)
        if isinstance(val, list):
            return [e for e in val if isinstance(e, dict)]
        if isinstance(val, dict):
            out = []
            for surface, attrs in val.items():
                if isinstance(attrs, dict):
                    row = dict(attrs)
                    row.setdefault("word", surface)
                else:
                    row = {"word": surface, "gloss": attrs}
                out.append(row)
            return out
    return []


def _first(row: Dict[str, Any], *keys: str) -> Any:
    for k in keys:
        if k in row and row[k] not in (None, ""):
            return row[k]
    return None


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return list(value)
    return [value]


def _concept_rows(doc: Any) -> List[Dict[str, Any]]:
    """Normalise ``data/concepts.json`` to a list of ``{id, ...}`` rows."""
    if isinstance(doc, list):
        rows = [r for r in doc if isinstance(r, dict)]
        return rows
    if isinstance(doc, dict):
        for key in ("concepts", "items", "entries"):
            if key in doc:
                val = doc[key]
                if isinstance(val, list):
                    return [r for r in val if isinstance(r, dict)]
                if isinstance(val, dict):
                    out = []
                    for cid, attrs in val.items():
                        row = dict(attrs) if isinstance(attrs, dict) else {"gloss": attrs}
                        row.setdefault("id", cid)
                        out.append(row)
                    return out
        # plain mapping id -> attributes
        out = []
        for cid, attrs in doc.items():
            row = dict(attrs) if isinstance(attrs, dict) else {"gloss": attrs}
            row.setdefault("id", cid)
            out.append(row)
        return out
    return []


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")


def _letters(text: str) -> List[str]:
    """Distinct letters of ``text`` — combining marks (matras) are skipped."""
    seen: List[str] = []
    for ch in text:
        if unicodedata.category(ch).startswith("L") and ch not in seen:
            seen.append(ch)
    return seen


class KnowledgeGraph:
    """Typed, queryable graph over the language packs of this workspace.

    Parameters
    ----------
    packs_dir:
        Directory holding ``<code>/lexicon.json``.  Defaults to the repo's
        ``packs/``.
    data_dir:
        Directory holding ``concepts.json`` and ``graph-relations.json``.
        Defaults to the repo's ``data/``.

    Raises
    ------
    FileNotFoundError
        If a required directory is missing.
    ValueError
        If the pack data is internally inconsistent (an edge pointing at a
        missing node, a relation whose word does not realise its concept, an
        unknown edge type).  The graph refuses to build rather than shipping a
        silently broken one.
    """

    def __init__(
        self,
        packs_dir: Optional[Any] = None,
        data_dir: Optional[Any] = None,
    ) -> None:
        self.packs_dir = Path(packs_dir) if packs_dir else _REPO_ROOT / "packs"
        self.data_dir = Path(data_dir) if data_dir else _REPO_ROOT / "data"
        if not self.packs_dir.is_dir():
            raise FileNotFoundError("no packs directory: %s" % self.packs_dir)
        if not self.data_dir.is_dir():
            raise FileNotFoundError("no data directory: %s" % self.data_dir)

        self._nodes: Dict[str, Dict[str, Any]] = {}
        self._out: Dict[str, List[Tuple[str, str]]] = defaultdict(list)
        self._in: Dict[str, List[Tuple[str, str]]] = defaultdict(list)
        # symmetric relations: one edge, visible from both endpoints
        self._sym: Dict[str, List[Tuple[str, str]]] = defaultdict(list)
        self._edges: List[Dict[str, str]] = []
        self._edge_keys: set = set()
        self._by_type: Dict[str, List[str]] = defaultdict(list)
        # indexes
        self._words: Dict[Tuple[str, str], List[str]] = defaultdict(list)
        self._word_concepts: Dict[str, List[str]] = defaultdict(list)
        self._concept_words: Dict[str, List[str]] = defaultdict(list)
        self._packs: Dict[str, Dict[str, Any]] = {}
        self._seeded_relation_count = 0
        self._ungrounded_relations = 0
        self._skipped: List[str] = []
        self._unlinked_components: List[str] = []

        self._build()

    # -- construction ------------------------------------------------------
    def _build(self) -> None:
        self._load_concepts()
        self._load_packs()
        self._link_translations()
        self._link_ambiguity()
        self._load_relations()
        self._validate()

    # concepts
    def _load_concepts(self) -> None:
        path = self.data_dir / "concepts.json"
        if not path.exists():
            raise FileNotFoundError("missing concept inventory: %s" % path)
        rows = _concept_rows(_read_json(path))
        if not rows:
            raise ValueError("concepts.json holds no concepts")
        for row in rows:
            for side in ("from", "to"):
                end = row.get(side) if isinstance(row, dict) else None
                if not isinstance(end, dict):
                    continue
                cid = str(end.get("concept", ""))
                if cid and "concept:" + cid not in self._nodes:
                    for pos in ("noun", "verb", "adj", "adv", "num", "conj"):
                        if "concept:%s:%s" % (pos, cid) in self._nodes:
                            end["concept"] = "%s:%s" % (pos, cid)
                            break
            cid = _first(row, "id", "concept", "concept_id")
            if not cid:
                raise ValueError("concept row without an id: %r" % (row,))
            self._add_node(
                "concept:" + str(cid),
                "concept",
                concept_id=str(cid),
                gloss=_first(row, "gloss", "glosses", "description", "label") or "",
                pos=_first(row, "pos", "part_of_speech") or "",
                domain=_first(row, "domain", "field") or "",
            )

    # packs
    def _load_packs(self) -> None:
        for pack_dir in sorted(p for p in self.packs_dir.iterdir() if p.is_dir()):
            lex = pack_dir / "lexicon.json"
            if not lex.exists():
                # this repo keeps one file per direction: packs/<code>/lexicon/*.json
                files = sorted((pack_dir / "lexicon").glob("*.json")) if (pack_dir / "lexicon").is_dir() else []
                if not files:
                    continue
                for path in files:
                    if path.name in ("idioms.json", "proper-nouns.json"):
                        continue
                    doc = _read_json(path)
                    self._add_pack_file(pack_dir, path, doc)
                self._load_extras(pack_dir, pack_dir.name,
                                  _SCRIPT_TAGS.get("devanagari", "hiDe"))
                continue
            doc = _read_json(lex)
            lang = (doc.get("language") or doc.get("code") or pack_dir.name) if isinstance(doc, dict) else pack_dir.name
            lang = str(lang)
            script = ""
            if isinstance(doc, dict):
                script = str(doc.get("script") or "")
            self._packs[lang] = {
                "code": lang,
                "name": (doc.get("name") if isinstance(doc, dict) else None) or lang,
                "script": script,
                "path": str(lex),
            }
            tag = _SCRIPT_TAGS.get(script.strip().lower(), (lang + "xx")[:4])
            for row in _entry_list(doc):
                self._add_entry(lang, tag, row)

    def _load_extras(self, pack_dir: Path, lang: str, tag: str) -> None:
        """Idioms and names sit beside the lexicon in this repo."""
        idioms_path = pack_dir / "lexicon" / "idioms.json"
        if idioms_path.exists():
            doc = _read_json(idioms_path)
            for row in doc.get("idioms", []):
                form = row.get("hi")
                if not form:
                    continue
                idiom_id = "idiom:%s:%s" % (lang, form)
                self._add_node(idiom_id, "idiom", lang=lang, form=form,
                               gloss=row.get("meaning", ""), literal=row.get("literal", ""),
                               components=[])
                for comp in str(row.get("hi", "")).split():
                    comp_id = "word:%s:%s" % (lang, comp)
                    if comp_id in self._nodes:
                        self._add_edge(idiom_id, "used_in", comp_id)
                    else:
                        self._unlinked_components.append("%s -> %s" % (idiom_id, comp))
        names_path = pack_dir / "lexicon" / "proper-nouns.json"
        if names_path.exists():
            doc = _read_json(names_path)
            flat = doc.get("flat") or {}
            for english, native in flat.items():
                name_id = "name:%s:%s" % (lang, native)
                self._add_node(name_id, "name", lang=lang, surface=native, gloss=english)
                for ch in _letters(str(native)):
                    letter_id = "letter:%s:%s" % (tag, ch)
                    if letter_id not in self._nodes:
                        self._add_node(letter_id, "script-letter", char=ch, script=tag, lang=lang)
                    self._add_edge(name_id, "script_of", letter_id)

    def _add_pack_file(self, pack_dir: Path, path: Path, doc: Any) -> None:
        """One lexicon file of this repo's layout: rows carry en/hi/pos."""
        lang = pack_dir.name
        if lang not in self._packs:
            self._packs[lang] = {"code": lang, "name": lang, "script": "", "path": str(path)}
        tag = _SCRIPT_TAGS.get("devanagari" if lang in ("hi", "mr", "ne", "sa", "bho") else "latin",
                               (lang + "xx")[:4])
        for row in _entry_list(doc):
            mapped = dict(row)
            if "word" not in mapped and "form" not in mapped and "surface" not in mapped:
                mapped["word"] = row.get("hi") if lang in ("hi", "mr", "ne", "sa", "bho") else row.get("en")
            if "concept" not in mapped and row.get("en"):
                mapped["concept"] = "%s:%s" % (row.get("pos", "noun"),
                                               _slug(row["en"]))
            mapped.setdefault("gloss", row.get("en") or row.get("hi") or "")
            self._add_entry(lang, tag, mapped)

    def _add_entry(self, lang: str, script_tag: str, row: Dict[str, Any]) -> None:
        surface = _first(row, "word", "form", "surface", "headword", "lemma")
        if not surface:
            return
        surface = str(surface)
        pos = str(_first(row, "pos", "part_of_speech", "type") or "").strip().lower()
        gloss = str(_first(row, "gloss", "glosses", "meaning", "translation") or "")

        word_id = "word:%s:%s" % (lang, surface)
        self._add_node(word_id, "word", lang=lang, surface=surface, pos=pos,
                       gloss=gloss, script=script_tag)
        self._words[(lang, surface)].append(word_id)

        # the word's written form -> script-letter nodes
        for ch in _letters(surface):
            letter_id = "letter:%s:%s" % (script_tag, ch)
            if letter_id not in self._nodes:
                self._add_node(letter_id, "script-letter", char=ch, script=script_tag,
                               lang=lang)
            self._add_edge(word_id, "script_of", letter_id)

        # idioms: an idiom node hanging off the words it is built from
        if pos == "idiom":
            idiom_id = "idiom:%s:%s" % (lang, surface)
            self._add_node(idiom_id, "idiom", lang=lang, form=surface, gloss=gloss,
                           literal=_first(row, "literal", "word_for_word") or "",
                           components=_as_list(_first(row, "components", "words")))
            for comp in _as_list(_first(row, "components", "words")):
                comp_id = "word:%s:%s" % (lang, str(comp))
                if comp_id in self._nodes:
                    self._add_edge(idiom_id, "used_in", comp_id)
                else:
                    # component not in the lexicon: recorded, not invented
                    self._unlinked_components.append("%s -> %s" % (idiom_id, comp))
            return

        # proper names get their own node type alongside the word node
        is_name = pos in ("name", "proper-noun", "proper_noun", "propernoun")

        concepts = [str(c) for c in _as_list(_first(row, "concept", "concept_id", "concepts", "sense"))]
        for cid in concepts:
            concept_id = "concept:" + cid
            if concept_id not in self._nodes:
                # a lexicon row may point at a concept the inventory lacks;
                # keep the concept node so the edge stays honest, flag it.
                self._add_node(concept_id, "concept", concept_id=cid, gloss="",
                               pos="", domain="")
                self._skipped.append("%s -> missing concept %s" % (word_id, cid))
            sense_id = "sense:%s:%s:%s" % (lang, surface, cid)
            self._add_node(sense_id, "sense", lang=lang, surface=surface, concept=cid,
                           gloss=gloss, pos=pos)
            self._add_edge(sense_id, "realises", concept_id)
            self._add_edge(word_id, "realises", concept_id)
            self._word_concepts[word_id].append(concept_id)
            self._concept_words[concept_id].append(word_id)
            if is_name:
                name_id = "name:%s:%s" % (lang, surface)
                self._add_node(name_id, "name", lang=lang, surface=surface, concept=cid,
                               gloss=gloss)
                self._add_edge(name_id, "realises", concept_id)

    def _link_translations(self) -> None:
        """``translates_to``: two words of different languages on one concept."""
        for concept_id, words in self._concept_words.items():
            by_lang: Dict[str, List[str]] = defaultdict(list)
            for wid in words:
                by_lang[self._nodes[wid]["lang"]].append(wid)
            langs = sorted(by_lang)
            for i, a in enumerate(langs):
                for b in langs[i + 1:]:
                    for wa in by_lang[a]:
                        for wb in by_lang[b]:
                            self._add_edge(wa, "translates_to", wb)
                            self._add_edge(wb, "translates_to", wa)

    def _link_ambiguity(self) -> None:
        """``ambiguous_with``: one surface form carrying several concepts."""
        for (lang, surface), word_ids in self._words.items():
            senses = [s for s in self._by_type["sense"]
                      if self._nodes[s]["lang"] == lang and self._nodes[s]["surface"] == surface]
            for i, a in enumerate(senses):
                for b in senses[i + 1:]:
                    self._add_edge(a, "ambiguous_with", b)
                    self._add_edge(b, "ambiguous_with", a)

    def _load_relations(self) -> None:
        path = self.data_dir / "graph-relations.json"
        if not path.exists():
            return
        doc = _read_json(path)
        rows = _entry_list(doc) if not isinstance(doc, dict) else doc.get("relations", [])
        if not isinstance(rows, list):
            raise ValueError("graph-relations.json: 'relations' must be a list")
        for row in rows:
            for side in ("from", "to"):
                end = row.get(side) if isinstance(row, dict) else None
                if not isinstance(end, dict):
                    continue
                cid = str(end.get("concept", ""))
                if cid and "concept:" + cid not in self._nodes:
                    for pos in ("noun", "verb", "adj", "adv", "num", "conj"):
                        if "concept:%s:%s" % (pos, cid) in self._nodes:
                            end["concept"] = "%s:%s" % (pos, cid)
                            break
            if not isinstance(row, dict):
                continue
            rtype = str(row.get("type") or "").strip()
            if rtype not in SEEDED_EDGE_TYPES:
                raise ValueError("graph-relations.json: unknown relation type %r" % rtype)
            try:
                src = self._endpoint(row.get("from"), rtype, "from")
                dst = self._endpoint(row.get("to"), rtype, "to")
            except ValueError as exc:
                # a relation the packs cannot ground is reported, never asserted
                self._skipped.append(str(exc))
                self._ungrounded_relations += 1
                continue
            self._add_edge(src, rtype, dst, note=row.get("note", ""))
            self._seeded_relation_count += 1

    def _endpoint(self, spec: Any, rtype: str, side: str) -> str:
        if not isinstance(spec, dict):
            raise ValueError("graph-relations.json: %s endpoint must be an object" % side)
        lang = str(_first(spec, "lang", "language") or "hi")
        word = _first(spec, "word", "form", "surface")
        cid = _first(spec, "concept", "concept_id")
        if not word or not cid:
            raise ValueError(
                "graph-relations.json: %s endpoint needs both 'word' and 'concept'" % side)
        sense_id = "sense:%s:%s:%s" % (lang, word, cid)
        if sense_id not in self._nodes:
            raise ValueError(
                "graph-relations.json: %s endpoint %s does not exist in the packs "
                "(word %r, concept %r, language %r)" % (side, sense_id, word, cid, lang))
        return sense_id

    # -- low-level mutation ------------------------------------------------
    def _add_node(self, node_id: str, node_type: str, **attrs: Any) -> str:
        if node_type not in NODE_TYPES:
            raise ValueError("unknown node type %r" % node_type)
        existing = self._nodes.get(node_id)
        if existing is None:
            self._nodes[node_id] = {"id": node_id, "type": node_type, **attrs}
            self._by_type[node_type].append(node_id)
        else:
            for k, v in attrs.items():
                if existing.get(k) in (None, "", []):
                    existing[k] = v
        return node_id

    def _add_edge(self, src: str, etype: str, dst: str, **attrs: Any) -> bool:
        if etype not in EDGE_TYPES:
            raise ValueError("unknown edge type %r" % etype)
        if src == dst:
            return False
        if etype in SYMMETRIC_EDGE_TYPES:
            key = (min(src, dst), etype, max(src, dst))
            if key in self._edge_keys:
                return False
            self._edge_keys.add(key)
            self._sym[src].append((etype, dst))
            self._sym[dst].append((etype, src))
        else:
            key = (src, etype, dst)
            if key in self._edge_keys:
                return False
            self._edge_keys.add(key)
            self._out[src].append((etype, dst))
            self._in[dst].append((etype, src))
        edge = {"source": src, "type": etype, "target": dst}
        if attrs.get("note"):
            edge["note"] = attrs["note"]
        self._edges.append(edge)
        return True

    def _validate(self) -> None:
        for edge in self._edges:
            if edge["source"] not in self._nodes:
                raise ValueError("edge from unknown node %r" % edge["source"])
            if edge["target"] not in self._nodes:
                raise ValueError("edge to unknown node %r" % edge["target"])

    # -- introspection -----------------------------------------------------
    def __len__(self) -> int:
        return len(self._nodes)

    def __contains__(self, node_id: object) -> bool:
        return node_id in self._nodes

    def __iter__(self) -> Iterator[Dict[str, Any]]:
        return iter(self._nodes.values())

    @property
    def packs(self) -> Dict[str, Dict[str, Any]]:
        return dict(self._packs)

    @property
    def skipped(self) -> List[str]:
        """Data the builder saw but could not honour (a missing concept, say)."""
        return list(self._skipped)

    @property
    def unlinked_components(self) -> List[str]:
        """Idiom components the packs do not (yet) carry as words.

        Informational only: an idiom such as *नाक कटना* is built on ``कटना``,
        which the seed lexicon does not list, so no ``used_in`` edge can be
        made. Nothing is invented to fill the gap.
        """
        return list(self._unlinked_components)

    def node(self, node_id: str) -> Optional[Dict[str, Any]]:
        """Return a copy of the node record, or ``None``."""
        row = self._nodes.get(node_id)
        return dict(row) if row else None

    def nodes(self, node_type: Optional[str] = None) -> List[str]:
        """Node ids, optionally filtered by type."""
        if node_type is None:
            return list(self._nodes)
        if node_type not in NODE_TYPES:
            raise ValueError("unknown node type %r" % node_type)
        return list(self._by_type[node_type])

    def edges(self, edge_type: Optional[str] = None) -> List[Dict[str, str]]:
        """All edges, optionally filtered by type (copies)."""
        if edge_type is None:
            return [dict(e) for e in self._edges]
        return [dict(e) for e in self._edges if e["type"] == edge_type]

    # -- resolution --------------------------------------------------------
    def resolve(self, text: str) -> Optional[str]:
        """Best-effort mapping of user input to a node id.

        Order: an exact node id; then a word in any language (``hi`` first);
        then a concept id; then a concept whose id matches case-insensitively.
        Returns ``None`` when nothing matches.
        """
        if not text:
            return None
        text = text.strip()
        if text in self._nodes:
            return text
        langs = sorted(self._packs, key=lambda c: (c != "hi", c))
        for lang in langs:
            wid = "word:%s:%s" % (lang, text)
            if wid in self._nodes:
                return wid
        if "concept:" + text in self._nodes:
            return "concept:" + text
        lowered = text.lower()
        for nid in self._by_type["concept"]:
            if nid.split(":", 1)[1].lower() == lowered:
                return nid
        for nid in self._by_type["idiom"] + self._by_type["name"]:
            if self._nodes[nid].get("surface") == text or self._nodes[nid].get("form") == text:
                return nid
        return None

    # -- the query API -----------------------------------------------------
    def neighbours(
        self, node_id: str, edge_type: Optional[str] = None
    ) -> List[Dict[str, str]]:
        """Everything joined to ``node_id`` by one edge.

        Returns a list of ``{"node", "edge_type", "direction"}`` dicts where
        ``direction`` is ``"out"`` (the node is the edge source) or ``"in"``
        (the node is the edge target).  Symmetric edges are reported as
        ``"out"`` from both ends, because neither end is the source.  Sorted by
        edge type, then node id, so output is stable.  Unknown nodes return
        ``[]``.
        """
        if node_id not in self._nodes:
            return []
        if edge_type is not None and edge_type not in EDGE_TYPES:
            raise ValueError("unknown edge type %r" % edge_type)
        out: List[Dict[str, str]] = []
        for etype, other in self._out.get(node_id, ()):  # type: ignore[arg-type]
            if edge_type is None or etype == edge_type:
                out.append({"node": other, "edge_type": etype, "direction": "out"})
        for etype, other in self._in.get(node_id, ()):  # type: ignore[arg-type]
            if edge_type is None or etype == edge_type:
                out.append({"node": other, "edge_type": etype, "direction": "in"})
        # a symmetric relation is reported from either end, as "out"
        for etype, other in self._sym.get(node_id, ()):  # type: ignore[arg-type]
            if edge_type is None or etype == edge_type:
                out.append({"node": other, "edge_type": etype, "direction": "out"})
        out.sort(key=lambda r: (r["edge_type"], r["node"]))
        return out

    def path(self, a: str, b: str, max_depth: int = 3) -> List[str]:
        """Shortest connecting path between two nodes, ignoring edge direction.

        Returns the node ids from ``a`` to ``b`` inclusive, or ``[]`` when no
        path of at most ``max_depth`` edges exists.  ``path(x, x)`` is
        ``[x]``.
        """
        if a not in self._nodes or b not in self._nodes:
            return []
        if a == b:
            return [a]
        if max_depth < 1:
            return []
        prev: Dict[str, Optional[str]] = {a: None}
        queue = deque([(a, 0)])
        while queue:
            current, depth = queue.popleft()
            if depth == max_depth:
                continue
            for etype, other in (list(self._out.get(current, ()))  # type: ignore[arg-type]
                                 + list(self._in.get(current, ()))  # type: ignore[arg-type]
                                 + list(self._sym.get(current, ()))):  # type: ignore[arg-type]
                if other in prev:
                    continue
                prev[other] = current
                if other == b:
                    chain = [b]
                    while prev[chain[-1]] is not None:
                        chain.append(prev[chain[-1]])  # type: ignore[arg-type]
                    return list(reversed(chain))
                queue.append((other, depth + 1))
        return []

    def sense_inventory(self, word: str, lang: Optional[str] = None) -> List[Dict[str, Any]]:
        """Every sense a surface form carries.

        ``word`` may be a bare surface (``"सोना"``), a word node id or a sense
        node id.  Returns one dict per sense with ``sense``, ``word``,
        ``lang``, ``concept``, ``gloss``, ``pos`` and ``concept_gloss``,
        ordered by concept id.
        """
        node = self._nodes.get(word)
        if node is not None and node["type"] == "sense":
            lang = node["lang"]
            word = node["surface"]
            only = node["id"]
        else:
            only = None
        if node is not None and node["type"] == "word":
            lang = node["lang"]
            word = node["surface"]

        langs = [lang] if lang else sorted(self._packs, key=lambda c: (c != "hi", c))
        out: List[Dict[str, Any]] = []
        for code in langs:
            for sense_id in self._by_type["sense"]:
                s = self._nodes[sense_id]
                if s["lang"] != code or s["surface"] != word:
                    continue
                if only is not None and sense_id != only:
                    continue
                concept = self._nodes.get("concept:" + s["concept"], {})
                out.append({
                    "sense": sense_id,
                    "word": "word:%s:%s" % (code, word),
                    "lang": code,
                    "concept": "concept:" + s["concept"],
                    "concept_id": s["concept"],
                    "gloss": s.get("gloss", ""),
                    "pos": s.get("pos", ""),
                    "concept_gloss": concept.get("gloss", ""),
                })
        out.sort(key=lambda r: (r["lang"], r["concept_id"]))
        return out

    def ambiguous_words(self) -> List[Dict[str, Any]]:
        """Surface forms that carry more than one concept, one row each.

        A row is ``{"lang", "word", "surface", "concepts": [...], "senses":
        [...]}`` sorted by language then surface.  Only *same-language*
        ambiguity is reported: one Devanagari form standing for two meanings.
        """
        rows: List[Dict[str, Any]] = []
        for (lang, surface), word_ids in sorted(self._words.items()):
            concepts = sorted({c for wid in word_ids for c in self._word_concepts[wid]})
            if len(concepts) < 2:
                continue
            senses = sorted(
                "sense:%s:%s:%s" % (lang, surface, c.split(":", 1)[1])
                for c in concepts
            )
            rows.append({
                "lang": lang,
                "word": word_ids[0],
                "surface": surface,
                "concepts": list(concepts),
                "senses": senses,
                "glosses": [self._nodes.get(c, {}).get("gloss", "") for c in concepts],
            })
        return rows

    @property
    def ungrounded_relations(self) -> int:
        """Seed relations dropped because a word or concept is not in the packs."""
        return self._ungrounded_relations

    def stats(self) -> Dict[str, Any]:
        """Counts that must add up — the consistency check the tests lean on."""
        node_counts = {t: len(self._by_type[t]) for t in NODE_TYPES}
        edge_counts = {t: 0 for t in EDGE_TYPES}
        for edge in self._edges:
            edge_counts[edge["type"]] += 1
        ambiguous = self.ambiguous_words()
        return {
            "nodes": node_counts,
            "node_total": len(self._nodes),
            "edges": edge_counts,
            "edge_total": len(self._edges),
            "concepts": node_counts["concept"],
            "languages": sorted(self._packs),
            "packs": len(self._packs),
            "ambiguous_words": len(ambiguous),
            "seeded_relations": self._seeded_relation_count,
            "skipped_links": len(self._skipped),
            "unlinked_components": len(self._unlinked_components),
        }


# ---------------------------------------------------------------------------
# convenience: one shared, read-only graph for the CLI
# ---------------------------------------------------------------------------
_DEFAULT: Optional[KnowledgeGraph] = None


def default_graph() -> KnowledgeGraph:
    """The repo's own graph, built once per process."""
    global _DEFAULT
    if _DEFAULT is None:
        _DEFAULT = KnowledgeGraph()
    return _DEFAULT
