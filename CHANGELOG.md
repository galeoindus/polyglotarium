# Changelog

## 6.0.0 — 2026-12-21

The library edition. The project stops being a translator and becomes a knowledge library.

### Removed

- The bounded English ⇄ Hindi rule-based translation engine (`polyglot/`) and its CLI.
- The browser translation port and the single-page translator interface (`site/`).
- The per-pack `translation/transfer-rules` module, in all 29 packs.
- The per-pack `evaluation/test-cases` module, which existed to score the translator.
- The bilingual transfer lexicons and phrase tables (`packs/hi/lexicon/en-hi.json`, `hi-en.json`, `phrases.json`) and the transfer rule set (`packs/hi/grammar/rules.json`).
- The `translation_enabled` / `translation_ready_languages` flags from the registry, the pack index and every manifest.
- The `translation_edges` table from the D1 migration and its seed builder.
- The engine test suite, the engine document builders and the engine-comparison CI steps.

### Added

- `tools/build_library_site.py` — a static site builder that renders the packs into a browsable library.
- A multi-page site: home, language index, one page per language, module index, one page per module, docs, skills, about.
- `skills/coding-master` — the coding skill pack, published with the data.
- Per-record rendering with verification status and provenance links on every language page.
- Client-side search index (`dist/data/library.json`), sitemap and robots.
- A defensive builder: malformed or missing pack data renders as an empty state instead of breaking the build.
- `docs/adding-a-language.md` and `docs/deployment.md`.

### Changed

- 27 modules per pack, down from 29.
- `data/language-pack-architecture.json`, every `coverage.json` and every `pack.json` rewritten to drop translation fields.
- The site is regenerated at build time rather than committed as one 492 KB `index.html`.

## 5.2.0

- Language-pack architecture with sourced research notes per language.
