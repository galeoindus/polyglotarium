# Polyglotarium v6

**A multilingual knowledge library.** Every language is an independent pack of sourced research — script, phonology, pronunciation, orthography, lexicon, morphology, grammar, syntax, semantics, pragmatics, named entities, numerals, dialects, sources and a completeness ledger — held as plain JSON in this repository.

The site is generated from those packs and is fully static: no runtime engine, no API key, no network call in the browser.

## What is in this repository

- **29 language packs** under `packs/<language-code>/`, each built from the same **27 modules**.
- **Per-module records** with a purpose, a status, a verification note and the sources behind them.
- **Sourced research notes** paraphrased from Wikipedia, with the article URL, retrieval date, source-quality caveat and a native-article audit.
- **A concept layer** (`data/concepts.json`, `data/graph-relations.json`) that links meanings across languages by stable identifiers.
- **A skill library** under `skills/` — reusable agent skills that live with the data. It starts with `coding-master`.
- **A static site** built from all of the above, in `dist/`.

## What this is not

There is **no translation engine** in this project. The earlier bounded English ⇄ Hindi rule-based translator, its browser port, its transfer rule sets, its bilingual lexicons and its evaluation fixtures have been removed. What remains is knowledge: grammar descriptions, module records and sourced notes, which other tools can build on.

## Build the site

Requires Python 3.10+. No third-party packages.

```bash
python3 tools/build_library_site.py     # writes dist/
python3 -m unittest discover -s tests   # data + build checks
python3 -m http.server 8000 --directory dist
```

Then open `http://localhost:8000`.

The builder is defensive: a missing or malformed pack file renders as an empty state on that page instead of failing the build, so editing one language can never take the site down.

## Deploy

The live site is the Cloudflare Pages project **polyglotarium** (`https://polyglotarium.pages.dev`).

- Build command: `python3 tools/build_library_site.py`
- Output directory: `dist`
- No environment variables, no bindings, no secrets.

Or publish the built folder directly:

```bash
npx wrangler pages deploy dist --project-name polyglotarium
```

## Layout

```text
polyglotarium/
├── data/                    # registry, pack index, module architecture, concepts, relations
├── packs/<language-code>/   # one independent pack per language
│   ├── language-profile.json
│   ├── pack.json
│   ├── coverage.json
│   ├── sources/wikipedia-grammar.json
│   └── <module folders>/index.json
├── docs/                    # architecture, pack spec, sourcing, adding a language
├── skills/                  # reusable agent skills (SKILL.md + references)
├── scripts/                 # pack generation and import helpers
├── tools/build_library_site.py
├── tests/
└── dist/                    # generated static site (do not edit by hand)
```

## Adding a language

See `docs/adding-a-language.md`. In short: create the pack folder, fill `pack.json`, `language-profile.json`, `coverage.json` and the module `index.json` files, add the language to `data/language-registry.json`, then rebuild.

## Content and licensing

Language descriptions are paraphrased summaries of cited public sources, not copies. Every record carries a verification status; nothing in this repository should be treated as a complete grammar of any language. See `LICENSE`.
