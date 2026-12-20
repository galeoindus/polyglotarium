# Polyglotarium v5

**An offline multilingual language workspace with source-traceable language-pack architecture and a bounded English ⇄ Hindi reference translator.**

This release restructures the existing Polyglotarium project around 29 independent language packs. Each pack has the same detailed module architecture for script, phonology, pronunciation, orthography, lexicon, senses, morphology, grammar, syntax, semantics, pragmatics, named entities, numerals, dialects, sentence generation, transfer rules, exceptions, evaluation, references and coverage.

## What is included

- **29 registered language packs** matching the current public Polyglotarium language registry.
- **29 structural modules per pack** (841 module records across the 29 packs).
- Per-language profile, pack manifest, coverage ledger and Wikipedia research notes.
- Paraphrased Wikipedia grammar research summaries with source URLs and source-quality caveats.
- A distinct responsive translator interface with Light, Dark, Midnight, Forest, Sunrise and System themes.
- Language search, source/target selectors, swap, conservative script-based auto-detection, copy, paste, speech output and Hindi gender selection.
- Existing Devanagari reference inventory, English ⇄ Hindi dictionary, idioms, polysemy, names and a small concept-bridge seed.
- Static single-page deployment: the browser does not call a translation API or AI model.

## Important translation scope

The only enabled translation path in this release is the existing bounded, local **English ⇄ Hindi** rule-based reference engine. The other 27 packs are structured research/scaffold packs: their grammar notes are starting points, not complete grammar descriptions, full dictionaries or functioning translators. Wikipedia coverage is uneven; some language-specific articles are missing, redirected, empty or carry citation/quality notices. Those gaps are recorded and must be filled using reliable grammar references, corpora and native-speaker review before translation is enabled for a language.

No Google Translate service, third-party translation API, cloud translation model or external AI inference is used as a runtime fallback. The Google Translate interface was used only as a general usability reference; Polyglotarium uses its own visual identity and color system.

## Build locally

Requires Python 3.10+.

```bash
python3 scripts/rebuild_language_architecture.py
python3 tools/build_site.py
python3 -m unittest discover -s tests
```

The build writes `index.html` at the project root and a deploy-ready static directory at `dist/`.

For a local preview:

```bash
python3 -m http.server 8000
```

Open `http://localhost:8000`.

## Deploy to Cloudflare Pages

The repository is private and access is limited to its maintainers. In the Cloudflare Pages dashboard, use:

- Build command: `python3 tools/build_site.py`
- Build output directory: `dist`
- Environment: Python 3.10+

Or publish the already-built `dist` directory with Wrangler Pages:

```bash
npx wrangler pages deploy dist --project-name polyglotarium
```

The site is static and self-contained except for the local `assets/logo.svg` file. No Workers AI, D1, R2 or secrets are required for the website to run.

## Project layout

```text
polyglotarium/
├── data/                     # 29-language registry, architecture, concept seeds, source notes
├── packs/<language-code>/    # independent language packs
│   ├── language-profile.json
│   ├── pack.json
│   ├── coverage.json
│   ├── sources/wikipedia-grammar.json
│   └── <29 detailed module folders>/index.json
├── polyglot/                 # existing Python rule-based reference engine
├── site/                     # self-contained UI, browser engine, build template
├── scripts/                  # language architecture generation
├── tools/                    # static site builder and data utilities
├── docs/                     # architecture, sourcing and deployment notes
├── assets/logo.svg           # independent textless brand mark
└── dist/                     # deploy-ready static output (generated)
```

## Content and licensing

Wikipedia is used as a discovery and reference source. The project stores concise paraphrases, source URLs, access dates and limitations—not copied full articles. See [docs/wikipedia-sourcing.md](docs/wikipedia-sourcing.md) for attribution and the research workflow. Review article footers for exact licensing and preserve attribution when incorporating adapted text. Grammar rules and examples need independent verification before release as operational language data.

## Version

`5.0.0` — architecture expansion, sourced 29-language research scaffolds, distinctive interface redesign, selectable appearance themes, and static no-provider runtime.
