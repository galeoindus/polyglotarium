# Changelog

All notable changes to this repository. Versions are git tags: `git tag -l`.

## 3.1.0 — 2026-12-20

Rebuilt around one idea: the packs meet at a concept, not at each other's words.

- **Cloud layer removed.** No Worker, no Workers AI, no `wrangler.toml`, no API key.
  The offline engine is the only engine.
- **Concept layer** (`data/concepts.json`): 614 ids, one per meaning, generated from
  the Hindi pack and shared by every pack.
- **English pack** (`packs/en/`): Latin script inventory and `en-concepts.json`, built
  on the same basis as the Hindi pack — the two cannot disagree about meaning.
- **Hindi concept map** (`packs/hi/lexicon/hi-concepts.json`): Hindi words with gender
  and plural, pointing at the same ids.
- **Bridge** (`polyglot/bridge.py`): word and short-phrase transfer between any two
  packs that share concepts, with per-sentence coverage and an unknown list.
- **Language registry** (`data/languages.json`): 29 languages with script, family,
  native-speaker figures (Ethnologue 2026 as tabulated on Wikipedia) and pack status.
- **CLI**: `bridge`, `languages`, `concepts`.
- **Site rebuilt**: new layout, no logo, no cloud panel; new Concepts and Languages
  tabs; 520 KB, still one file, still no network.
- Removed `assets/logo.svg` — the mark will be designed by the owner.

## 3.0.0 — 2026-12-20

The hybrid release: the offline engine stays the explainable reference path, and a
Cloudflare Workers AI layer adds neural translation for other language pairs.

- **Cloudflare Worker API** (`worker/index.js`): `/api/health`, `/api/languages`,
  `/api/translate`; `@cf/meta/m2m100-1.2b` through the `AI` binding; 6 tests.
- **Cloud translation panel** on the site (`site/cloud-translate.js`), with the
  language list from Wikimedia SiteMatrix and an explicit marker for the codes the
  model actually supports.
- **Deployment files**: `wrangler.toml`, `package.json` (`npm run dev` / `deploy`),
  `docs/cloudflare-deployment.md`, `assets/logo.svg`.
- **Discourse layer** for narrative prose: `polyglot/discourse.py` and
  `packs/hi/grammar/discourse.json` — 15 connectives, 5 converb rules, 11 light
  verbs, 36 compound verbs, particles, relative-correlative pairs, negative converb.
- **Engine**: clause chaining both directions, compound-verb recognition with English
  nuance, reported speech with backshift, habitual past ("used to"), subject
  carry-over, `कल` disambiguated by tense, wh-words only question-marked when the
  sentence is a question.
- **Measurement**: `tools/eval_corpus.py` scores the engine against a 90-pair gold
  narrative corpus (`tests/data/narrative-corpus.json`). Baseline: 0/90 exact,
  27.4% token overlap.
- `site/compare.js` converted to ESM (the repo is `"type": "module"` now).
- 114 Python tests, 6 Worker tests, browser engine matches Python 47/47.

## 2.1.0 — 2026-12-20

- Complete bilingual set: explicit Hindi→English lexicon (688 rows), 161 names,
  80 idioms with अनर्थ, 75 meaning entries, discourse data.
- `polyglot new-pack` scaffolder and `packs/mr` template.
- Site shipped at the repository root (`index.html`), so a Pages deployment works
  with no build step.

## 2.0.0 — 2026-12-20

- Repository converted from a programming-language reference into a translation
  engine: script inventory, lexicon, morphology, transfer modules, CLI, 81 tests.

## 1.1.0 — 2026-12-13

- The previous life of this repository: a 145-language coding reference with an
  A-to-Z dictionary per language and a skill for auditing code. Preserved in git
  history.
