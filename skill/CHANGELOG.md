# Changelog

## 1.1.0 — 13 December 2026

The skill could answer language questions and review a diff, and nothing else.
A real week of work on a live site showed what that misses: every defect was a
browser defect, a deployment defect, or a repository-wide audit, and the skill
had no lane for any of them.

**Three modules added**
- `modules/web.md` — the browser lane: reproduce before editing, the cascade as
  the first suspect, the responsive matrix (320/390/768/1024/1280/1440), axe as
  a floor, performance in the order it matters, and the check list before
  calling a page done.
- `modules/audit.md` — the whole-repository audit: establish what the system is,
  find the entry points, run the existing gates first, read by lane, verify
  every finding before repeating it, rank by consequence, and state what was
  not covered.
- `modules/ship.md` — the deploy and config lane: the three states that drift,
  header rules that stack, a CSP built from the network panel, publishing only
  the site, secrets and error text, CI gates that can actually go red, and a
  release that can be rolled back.

**One reference added**
- `references/web-quality.md` — the numbers: contrast formula and a table of
  real failures, focus rings, target sizes, the responsive assertions, motion,
  text, and a performance budget a static site can hold.

**One script added**
- `scripts/preflight.py <repo>` — reads a repository and prints the stack, the
  entry points, the gates that already exist, which modules apply and what is
  missing. It reads and never writes, so a report is never mistaken for a
  change. Verified against two real repositories.

**Routing and evals**
- `core/gate.md` routes the three modules and gains a preflight step.
- Six new evals (web-013 … preflight-018) covering the browser lane, the
  accessibility floor, the audit procedure, a stale deploy, a published
  repository root, and an unfamiliar repository.

## 1.0.0 — 13 December 2026

First release as a skill.

**Operating layer**
- `SKILL.md`: load order, six guarantees, routing summary, quick start, stated limits.
- `core/gate.md`: routing receipt, task→module table, depth gate, five stop conditions.
- `core/SKILL.md`: ten-step operating core — understand, reproduce, pin the facts, numeric gate, design, write, check, secure, document, report.

**Modules** — seven: choose, coding, review, debug, port, data, teach. Each carries its own checklist and output shape.

**References** — twelve: language choice, numeric safety, quality laws, review checklist, security, testing, architecture, performance, tooling, AI-assisted coding, accessibility and i18n, legacy code.

**Scripts**
- `lookup.py`: search 145 languages and 12,259 terms from the command line.
- `check_kb.py`: validate the reference — pairs, section order, table columns, placeholders, counts.
- `selfcheck.py`: validate the skill — front matter, links, routing, eval schema.

**Evaluation** — `evals/agent-evals.json`, twelve behavioural cases with acceptance checks.

**Reference** — 145 profiles, 145 A-to-Z dictionaries, eight parts each: keywords 4,428 · operators 1,624 · number forms 1,240 · data types 1,301 · built-ins 1,694 · standard-library entries 1,972. Master file with the history from 1804 to 2026 and the 2026 practice playbook.

## Pre-1.0 history

The reference was built first and shipped as Markdown only. It was not a skill: it had no routing, no workflow and no reply contract. Version 1.0 adds that operating layer and keeps the reference as its data layer.
