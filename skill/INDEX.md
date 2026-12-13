# INDEX — every file in this skill

## Entry

| File | What it is |
|---|---|
| `SKILL.md` | Front matter, load order, guarantees, routing summary, quick start, limits |
| `README.md` | Install and use, for a human |
| `INDEX.md` | This file |
| `CONTRIBUTING.md` | How to add a language, a rule or an eval |
| `CHANGELOG.md` | Version history |

## Operating layer

| File | What it is |
|---|---|
| `core/gate.md` | Route the request: receipt, task→module table, depth gate, stop conditions |
| `core/SKILL.md` | The ten-step operating core that every module inherits |

## Modules — what to do for each kind of task

| File | Trigger |
|---|---|
| `modules/choose.md` | Choosing a language, stack or database |
| `modules/coding.md` | Writing new code |
| `modules/review.md` | Reviewing a pull request or diff |
| `modules/debug.md` | Reproducing and fixing a bug |
| `modules/port.md` | Moving code between languages |
| `modules/data.md` | Schema, SQL, migration, wrong numbers |
| `modules/teach.md` | Teaching a language, onboarding a developer |

## References — the depth behind the modules

| File | What it covers |
|---|---|
| `references/language-choice.md` | Constraint ladder, per-task table, migration rules |
| `references/numeric-safety.md` | Money, integers, IDs, time, encoding, with per-language tables |
| `references/quality-laws.md` | Twenty laws plus the check that proves each |
| `references/review-checklist.md` | Review ordered by consequence, red flags |
| `references/security.md` | Boundaries, the failures that keep happening, threat model |
| `references/testing.md` | Pyramid, what to test, flaky tests, honest coverage |
| `references/architecture.md` | Defaults that age well, when to split, over-engineering signals |
| `references/performance.md` | Measure first, the five dominant costs, caching |
| `references/tooling.md` | Minimum toolchain, CI order, repository hygiene |
| `references/ai-assisted-coding.md` | Use, do not trust, verification loop |
| `references/accessibility-i18n.md` | A11y short list, Indic-script traps |
| `references/legacy.md` | Characterisation tests, strangler pattern, safe refactors |

## Scripts

| File | What it does |
|---|---|
| `scripts/lookup.py` | Search the reference: a word, a section, the language list |
| `scripts/check_kb.py` | Validate the reference: pairs, sections, tables, counts |
| `scripts/selfcheck.py` | Validate this skill: front matter, links, routing, evals |

## Evaluation

| File | What it is |
|---|---|
| `evals/agent-evals.json` | 12 behavioural cases with acceptance checks |

## The reference

| Path | What it is |
|---|---|
| `kb/00_MASTER.md` | History 1804–2026, twelve shifts, paradigm map, 2026 playbook, colour conventions |
| `kb/INDEX.md` | Every language file, numbered, with word counts |
| `kb/COVERAGE.md` | Exactly what is and is not covered, per language |
| `kb/languages/*.md` | 145 profiles: syntax, example, token colours, traps, 7-day path |
| `kb/az/*.md` | 145 A-to-Z dictionaries, eight parts each, 12,259 defined terms |
