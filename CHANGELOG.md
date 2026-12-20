# Changelog

## 5.2.0 — 2026-12-20

Five system-wide layers, each built by a separate sub-agent and integrated here.

- **Knowledge graph** (`polyglot/knowledge/graph.py`): 3,564 nodes and 8,528 edges
  linking concepts, words, senses, script letters, idioms and names; typed
  relations (`synonym_of`, `antonym_of`, `hypernym_of`, `part_of`, `derived_from`)
  are asserted only where the packs can ground them — 49 of 179 seed relations
  survive, the other 130 are reported, not invented. `polyglot graph --stats`.
- **Cross-language alignment** (`polyglot/knowledge/alignment_graph.py`): concept,
  orthography and cognate evidence with a confidence score; no shared concept, no
  alignment.
- **Learning pipeline** (`polyglot/learning/`): stage → validate → promote, with a
  rule registry and a log; nothing reaches a live pack without validation.
  Adapter in `polyglot/packs.py` so the pipeline reads this repo's lexicon layout.
- **Quality harness** (`polyglot/evaluation/`): six-dimension rubric with evidence on
  every score, per language and per direction, baseline comparison.
- **Completeness tracking** (`polyglot/knowledge/completeness.py`): every pack
  measured from its files, tier earned not claimed. It found two overclaims:
  Hindi claims `complete`, measures `usable` (56.9); English claims `complete`,
  measures `scaffold` (25.8).
- 169 tests pass; `validate` clean; browser engine still 47/47.

## 5.1.0 — 2026-12-20

The v5 tree, integrated into a working app.

- 29 language packs in the tree; the Hindi pack is the only one with a lexicon, so
  `validate` now separates runnable packs from research scaffolds (28 skipped, by name).
- Placeholder rows removed from the Marathi scaffold; it is marked `scaffold`.
- No Cloudflare anywhere: `wrangler`, `deploy:pages` and the logo are gone.
  `npm run build` builds `index.html` + `dist/`, `npm run preview` serves it.
- `site/compare.js` back to ESM (the repo is `type: module`), 47/47 again.
- 138 tests pass; the app translates, bridges and lists languages offline.

## 5.0.0 — 2026-12-20

- Reconstructed the static frontend with a new Polyglotarium visual identity.
- Added Light, Dark, Midnight, Forest, Sunrise and System appearance options with saved preference.
- Added a 29-language selector, source/target swapping, conservative script detection, copy/paste and speech controls.
- Added a 29-language registry and 29 independent language-pack modules per language (841 module files).
- Added structured Wikipedia grammar summaries, per-language source provenance and a native-edition article audit for all 29 packs.
- Added explicit status gates: only bounded English ⇄ Hindi reference translation is enabled.
- Removed the third-party AI translation Worker/configuration and all runtime provider dependencies.
- Added Cloudflare Pages static build output in `dist/`.
- Documented language pack architecture, Wikipedia sourcing, license attribution, source quality and deployment.
