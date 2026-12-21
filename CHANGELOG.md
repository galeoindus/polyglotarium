# Changelog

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
