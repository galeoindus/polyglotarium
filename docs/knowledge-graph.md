# The Universal Knowledge Graph

One graph over the whole workspace that ties together the four things the
engine otherwise keeps apart: **words**, the **senses** those words carry, the
language-neutral **concepts** behind them, and the **contexts** they live in
(language packs, idioms, proper names).

```
   idiom ──used_in──▶ word ──script_of──▶ script-letter
                      │
                   realises
                      ▼
                    sense ──synonym_of / antonym_of / hypernym_of
                      │        / part_of / derived_from ──▶ sense
                   realises
                      ▼
                   concept ◀──realises── word (another language)
                      ▲
            word ──translates_to──▶ word
```

Source: `polyglot/knowledge/graph.py`. Data: `packs/*/lexicon.json`,
`data/concepts.json`, `data/graph-relations.json`.

---

## 1. The model

### Node types

| type | id shape | example | what it is |
|---|---|---|---|
| `concept` | `concept:<id>` | `concept:water` | a language-neutral meaning from `data/concepts.json` |
| `word` | `word:<lang>:<surface>` | `word:hi:पानी` | a surface form as one language pack ships it |
| `sense` | `sense:<lang>:<surface>:<concept>` | `sense:hi:सोना:gold` | **a word as used in one meaning** |
| `script-letter` | `letter:<script>:<char>` | `letter:deva:म` | a letter of a script the packs use |
| `idiom` | `idiom:<lang>:<form>` | `idiom:hi:नाक कटना` | a multi-word expression with a non-compositional gloss |
| `name` | `name:<lang>:<surface>` | `name:hi:भारत` | a proper name |

The sense node is the load-bearing one. A word node is a *string in a
language*; a sense node is that string **in one reading**. `सोना` therefore has
one word node and two sense nodes (`gold`, `sleep`), which is what lets the
graph be honest about homonymy instead of pretending every surface has one
meaning.

### Edge types

Ten typed edges, all directed, each stored exactly once.

Derived from the packs:

| edge | from → to | meaning |
|---|---|---|
| `realises` | word / name / sense → concept | this form lexicalises that concept |
| `script_of` | word → script-letter | the word's written form contains this letter (matras and other combining marks are not letters, so they get no node) |
| `used_in` | idiom → word | the idiom is built on that word |
| `translates_to` | word → word (different language) | both words lexicalise one concept; **derived**, never hand-written |
| `ambiguous_with` | sense → sense (same language, same surface) | one form, different concepts |

Hand-authored in `data/graph-relations.json`, sense → sense:

| edge | direction | meaning |
|---|---|---|
| `synonym_of` | symmetric | two senses of the same or a near-identical meaning |
| `antonym_of` | symmetric | opposite meanings |
| `hypernym_of` | hyponym → hypernym | `कुत्ता → जानवर` (dog → animal) |
| `part_of` | part → whole | `पहिया → गाड़ी` (wheel → vehicle) |
| `derived_from` | derived → base | `मिठाई → मीठा` (sweetmeat → sweet) |

**Why the seed relations sit on senses, not concepts.** Synonymy, antonymy and
derivation hold between *lexicalised meanings*, not between bare strings and
not between abstractions. `माँ` and `माता` are two words for one concept, so a
concept-level synonym edge would be a self-loop; at sense level it is exactly
the claim being made — "these two word-senses mean the same thing". Each seed
row therefore names a word **and** the concept it is being used in, and the
builder refuses the row if that sense does not exist.

**Symmetric edges are stored once.** `synonym_of`, `antonym_of`,
`translates_to` and `ambiguous_with` are recorded as authored, then indexed at
both endpoints: `neighbours()` reports them from either end with
`direction == "out"` (neither end is the source), and `path()` walks them both
ways. So `(source, type, target)` is unique and `neighbours(x, "synonym_of")`
never lists the same partner twice.

---

## 2. How it is built

`KnowledgeGraph()` does everything at construction time. There is no build
step, no generated cache, no network call, and no state that can drift from the
files.

1. **Concepts** — `data/concepts.json` becomes one `concept` node per row.
2. **Packs** — every `packs/<code>/lexicon.json` is read. For each entry the
   builder makes a `word` node, one `sense` + `realises` pair per concept the
   entry lists, `script_of` edges for each distinct letter of the surface, an
   `idiom` node plus `used_in` edges for `pos: idiom`, and a `name` node for
   `pos: name` / `proper-noun`.
3. **`translates_to`** — for every concept, every pair of words from *different*
   languages gets an edge in both directions. This is pure derivation: no
   translation is asserted anywhere by hand.
4. **`ambiguous_with`** — for every surface form carrying two or more concepts
   in one language, all sense pairs are linked.
5. **Seed relations** — `data/graph-relations.json` is resolved endpoint by
   endpoint to sense nodes.
6. **Validation** — every edge endpoint must exist, every node type and edge
   type must be in the vocabulary, otherwise construction raises.

Because step 2 reads the lexicon each time, the graph is a *view* of the packs,
not a copy of them: change a gloss, add a word, or add a concept and the next
`KnowledgeGraph()` reflects it. `tests/test_graph.py` proves this by editing a
copy of the packs in a temp directory and rebuilding.

### The loader is deliberately tolerant

`_entry_list()` accepts a bare list, or a list under `entries` / `lexicon` /
`items` / `words`, or a `words` mapping of surface → attributes;
`_concept_rows()` accepts a list, a list under `concepts`, or a plain
`id → attributes` mapping; entry fields may be `word` / `form` / `surface` /
`headword` / `lemma` and `concept` / `concept_id` / `concepts` / `sense`. The
aim is that the graph drops onto a pack written before this module existed
without a data migration.

### Failure is loud, not silent

The builder raises rather than shipping a graph that quietly disagrees with the
data:

- an edge pointing at a missing node → `ValueError`;
- an unknown node or edge type → `ValueError`;
- a seed relation naming a word+concept pair the packs do not contain →
  `ValueError` with the offending sense id;
- a missing `packs/` or `data/` directory → `FileNotFoundError`.

Two things are recorded but *not* invented: a lexicon row pointing at a concept
the inventory lacks (the concept node is created with an empty gloss and the
row is listed in `graph.skipped`), and an idiom component the packs do not
carry as a word (no `used_in` edge is made; it is listed in
`graph.unlinked_components`). `python3 -m polyglot validate` reports both.

---

## 3. Query API

```python
from polyglot.knowledge.graph import KnowledgeGraph

g = KnowledgeGraph()                      # or KnowledgeGraph(packs_dir, data_dir)

g.neighbours("word:hi:पानी")               # -> [{"node", "edge_type", "direction"}, ...]
g.neighbours("word:hi:पानी", "translates_to")
g.path("sense:hi:माँ:mother", "sense:hi:माता:mother")   # -> ["sense:hi:माँ:mother", "sense:hi:माता:mother"]
g.path("word:hi:गाय", "word:en:cow", max_depth=3)      # -> ["word:hi:गाय", "word:en:cow"]
g.sense_inventory("सोना")                  # -> two readings, gold and sleep
g.ambiguous_words()                        # -> every form with more than one concept
g.stats()                                  # -> counts that must add up
```

| method | returns |
|---|---|
| `neighbours(node_id, edge_type=None)` | list of `{node, edge_type, direction}`, sorted by edge type then node id; `[]` for an unknown node |
| `path(a, b, max_depth=3)` | shortest node-id chain from `a` to `b` ignoring direction, `[]` if none within `max_depth`; `path(x, x) == [x]` |
| `sense_inventory(word, lang=None)` | one dict per sense (`sense`, `word`, `lang`, `concept`, `concept_id`, `gloss`, `pos`, `concept_gloss`); accepts a bare surface, a word id or a sense id |
| `ambiguous_words()` | one row per ambiguous form (`lang`, `word`, `surface`, `concepts`, `senses`, `glosses`) |
| `stats()` | node counts by type, edge counts by type, totals, languages, ambiguity count, seeded-relation count |

Plus the smaller accessors the CLI and tests use: `node(id)`, `nodes(type)`,
`edges(type)`, `resolve(text)`, `packs`, `skipped`, `unlinked_components`,
`len(graph)`, `id in graph`.

`resolve()` is the convenience bridge from human input to a node id, in this
order: an exact node id → a word in any language (`hi` first) → a concept id →
a case-insensitive concept id → an idiom/name surface. A surface form wins over
a concept id when both exist, because `gold` is far more often typed as the
English word than as a concept.

## 4. CLI

```
python3 -m polyglot graph सोना            # one node's neighbourhood, grouped by edge type
python3 -m polyglot graph --stats         # node and edge counts
python3 -m polyglot graph --ambiguous     # surface forms with more than one concept
python3 -m polyglot validate              # integrity check; exit 0 when clean
```

`graph` accepts a node id, a word in any pack, or a concept id. Symmetric
relations are shown once, with `<>` instead of `->`.

---

## 5. The seed: `data/graph-relations.json`

179 hand-authored relations over the Hindi seed lexicon, in the 150–250 range
the module was scoped to:

| type | count |
|---|---|
| `synonym_of` | 61 |
| `hypernym_of` | 66 |
| `antonym_of` | 21 |
| `part_of` | 21 |
| `derived_from` | 10 |
| **total** | **179** |

Each row is `{type, from: {lang, word, concept}, to: {lang, word, concept},
note}`; the `note` records the evidence — usually the register difference
(`माँ` everyday vs `माता` formal), the suffix (`दूध` → `दूधवाला`), or the plain
sense relation (`कुत्ता` is a kind of `जानवर`). Every row is checkable against
an ordinary Hindi dictionary; nothing is inferred by algorithm.

Deliberate exclusions, because a small correct set beats a large wrong one:

- **No `translates_to` in the file.** Cross-language links are derived from
  shared concepts, so hand-writing them would only create a second source of
  truth.
- **No "similar to" or "related to" edges.** They would let almost any pair be
  connected, which makes `path()` useless.
- **No etymology.** `derived_from` records transparent, productive word
  formation (`-वाला`, `-पन`, `-आई`, `-आर`), not historical borrowing. Sanskrit
  doublets such as `नेत्र`/`आँख` are recorded as synonyms, not as derivations,
  because the graph cannot support a claim about which came first.
- **No hypernym above the level the lexicon can support.** `जानवर` and `पौधा`
  are the tops of their ladders here; the seed does not pretend to a full
  ontology.
- **Nothing from the 28 scaffold packs.** Only `hi` and `en` carry lexicon
  entries in this build, so only they have word nodes.

---

## 6. What it does not claim

- **It is not a dictionary.** A `realises` edge says a pack lists this word
  under this concept. It does not say the gloss is complete, or that the
  translation is correct in context.
- **Synonymy is near-synonymy.** `दुख`/`शोक` and `ख़ुशी`/`आनंद` overlap without
  being interchangeable; the `note` says so. Treat `synonym_of` as "same or
  closely overlapping meaning, same register class not guaranteed".
- **`translates_to` is a consequence, not a translation.** It means "these two
  words sit on one concept", which is exactly as good as the concept inventory
  is. A concept with one Hindi word and two English words produces two edges,
  and the graph does not rank them.
- **Ambiguity detection is surface equality.** `ambiguous_with` fires when one
  language pack lists one written form under two concepts. It will miss
  homographs the lexicon does not list, and it does not do word-sense
  disambiguation — it only shows that a choice exists.
- **`script_of` is orthographic, not phonetic.** It records which letters appear
  in a written form. It says nothing about pronunciation, and the
  transliteration layer is a separate module.
- **`hypernym_of` is not transitive-by-construction.** Edges are the ones
  authored; `path()` will find the transitive route if you ask, but no edge is
  inferred from transitivity.
- **No temporal, probabilistic or frequency information.** No weights, no
  confidence scores, no corpus statistics — there is no corpus here.
- **Idiom coverage is a stub.** Eight idioms, with `used_in` edges only to
  components the lexicon actually lists; the rest are reported, not invented.
- **The seed is Hindi-centric.** All 179 relations are between Hindi senses.
  English words participate only through concepts, so the English side of the
  graph is thinner by design.

### Scope of this build

The seed packs shipped with this module (`packs/hi`, `packs/en`,
`data/concepts.json`) are a **hand-authored subset**: 220 concepts and 294
Hindi / 220 English lexicon rows covering kinship, the body, animals, plants,
nature, food, everyday objects, colours, qualities, common verbs and a handful
of names and idioms. The wider repository describes 30 language packs and a
614-concept inventory; this build carries only the part the graph needs to be
demonstrably correct. The loader was written to take the larger inventory
without changes — it reads whatever ids `concepts.json` and the packs contain.
