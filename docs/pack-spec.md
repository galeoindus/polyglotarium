# Pack specification

One folder per language, `packs/<code>/`, where `<code>` is the registry code (`hi`, `ar`, `zh`, …).

## Files

| File | Purpose |
| --- | --- |
| `pack.json` | Manifest: code, names, script, direction, ISO codes, capabilities, limits, sources, external links, knowledge file pointers. |
| `language-profile.json` | Identity, orthography, variety and standardisation notes. |
| `coverage.json` | The completeness ledger: `modules_total` and one `{key, path, status}` row per module, plus `limits`. |
| `sources/wikipedia-grammar.json` | Paraphrased research notes, grammar features, retrieval date, source status, source list, native-article audit. |
| `<category>/<module>/index.json` | One module record. |

## Module record

```json
{
  "schema": "polyglot.language-module/1",
  "language": "hi",
  "module": "pronouns",
  "status": "research_seeded",
  "purpose": "Personal, demonstrative, interrogative, relative, reflexive and honorific pronouns.",
  "records": [
    { "feature": "pronoun_system", "value": "person, number, politeness and oblique forms",
      "verification": "full paradigm and examples pending" }
  ],
  "review_required": true,
  "provenance": ["https://en.wikipedia.org/wiki/Hindustani_grammar"]
}
```

## Status vocabulary

`curated` · `partial_curated` · `research_seeded` · `profile_seeded` · `not_curated` · `scaffold`

A record is never promoted on the strength of a single article. `review_required` stays `true` until a grammar reference and, where possible, a native speaker have checked it.

## Modules

The module list lives in `data/language-pack-architecture.json` and is the single source of truth for both the folder layout and the site. Adding a module there and creating the matching folder in each pack is all that is needed for it to appear on every page.
