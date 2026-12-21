# Changelog

## 7.1.1 — 2026-12-21

### Fixed

- Horizontal padding was being wiped on every section that carried both `wrap` and `block` (or `page-head`, `poster-wrap`): the shorthand `padding: 48px 0` reset the left and right padding, so headings sat against the screen edge and wide tables pushed the page sideways on a phone. All of them now set padding per side.
- The page can no longer scroll sideways: `overflow-x: hidden` on the body, and every table scrolls inside its own frame.
- The header now keeps its navigation on small screens, as a horizontally scrollable strip, instead of hiding it.
- Stat tiles are two-up on a phone instead of one narrow column.

### Added

- Colour and motion: a drifting gradient behind the hero, a gradient wordmark rule, an animated underline on the active tab, a gradient top edge on cards that appears on hover, staggered fade-up on cards and poster tiles as they scroll into view, and hover lift on poster tiles.
- A safety net so a reveal animation can never leave content invisible: everything is shown after 1.4 seconds regardless.
- All motion is disabled under `prefers-reduced-motion`.

## 7.1.0 — 2026-12-21

The name stays Polyglotarium. The site and the pack got the depth pass.

### Added

- A `## Poster` block at the top of every language reference: eight scannable facts (paradigm, runtime, build tool, test runner, linter, formatter, debugger, profiler), rendered as a card strip on the page.
- `tools/check.py` — one command that runs the tests, the site build, the Sutra rule grammar and a defect scan of this repository's own code, failing on a high-severity finding.
- The defect scan in CI, with the report written to the job summary.
- A filter on the Sutra page that narrows 89 rules by name, message or language.
- `tools/mdrender.py` — a standalone markdown renderer with nested lists, so reference files render as written.

### Changed

- The site is titled **Polyglotarium** again, with Coding Master as the pack it publishes.
- A refreshed stylesheet: sticky header with an active tab, poster strip, dark code blocks, tighter tables, hover states.
- Two rules were too noisy and were tightened: `cleartext_endpoint` no longer fires on XML namespaces or localhost, and `open_without_encoding` now requires a real path argument. A scan of this repository went from seven findings to three, all low.
- Every language reference was rewritten against a fixed eleven-section contract.

## 7.0.0 — 2026-12-21 · repository release for Coding Master 2.0.0

The coding edition. The repository now holds the coding skill and nothing else.

### Removed

- All 29 natural-language packs (`packs/`), their research notes, coverage ledgers and module records.
- The language data layer: registry, pack index, module architecture, concept seed and relation graph (`data/`).
- The D1 schema and its seed builder (`migrations/`), and the pack generation scripts (`scripts/`).
- The language documentation set (`docs/`): architecture, pack spec, sourcing, Devanagari, adding a language, deployment.
- The library site builder and its tests.

### Added

- `skills/coding-master` 2.0.0 — 60 language references plus one combined file, 14 cross-cutting playbooks, 89 defect rules in the Sutra rule language, 6 Python scripts, 4 Rust binaries and 8 evaluation prompts.
- `tools/build_site.py` — renders the pack into a browsable static site: home, language index, one page per language, playbook index and pages, the Sutra rule tables, tools, evals, docs and about.
- Per-language pages with a section table of contents and previous/next navigation.
- A searchable index across languages, playbooks, rules, tools and evals.

### Changed

- The site is now titled **Coding Master**; the repository keeps its name.
- `VERSION` tracks the repository release (7.0.0); the site displays the skill version (2.0.0).
- CI builds the site and fails if a natural-language pack or a translation artefact returns.

## 6.0.0 — 2026-12-21

Library edition of the multilingual pack: the translation engine, its browser port, the transfer rules and every translation flag were removed.

## 5.2.0

Language-pack architecture with sourced research notes per language.
