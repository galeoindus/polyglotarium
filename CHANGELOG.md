# Changelog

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
