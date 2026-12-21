# Concepts and relations

Language-specific knowledge is useful on its own. Comparing it across languages needs a shared layer, so meanings are identified independently of any one language.

## Concepts

`data/concepts.json` holds stable concept identifiers — `noun:book`, `verb:read` — each with a gloss and a domain. A pack can point a lexeme at a concept instead of at a word in another language.

## Relations

`data/graph-relations.json` defines the relation vocabulary and its directions: `is_a`, `part_of`, `causes`, `used_for`, `opposite_of`, `related_to` and their inverses. Relations are asserted between concepts, never between raw strings, so a relation survives translation of either label.

## Bridge seed

`data/concept-bridge.seed.json` is a small hand-checked set of concept-to-word links across the packs. It is a seed, not a lexicon: it exists to show the shape of the link, and it is meant to grow one reviewed entry at a time.

## Why it matters

Without a shared identifier, "the same word in two languages" is an assertion nobody can check. With one, a disagreement is a data problem with a location, and the site can show the two records side by side.
