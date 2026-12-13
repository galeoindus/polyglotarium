---
name: polyglotarium
description: The coding master skill — a complete operating system for writing, reviewing, debugging, porting, teaching and shipping code in any of 145 programming languages, backed by a 12,259-term reference you can search. Use it for every coding task: choosing a language or stack, writing a new module or script, reviewing a pull request, reproducing and fixing a bug, migrating code between languages, designing a schema, hardening for security, writing tests, reviewing performance, teaching a language, or answering "how do I do X in language Y". It carries the numeric-safety rules that most production bugs come from (money, dates, IDs, overflow, encoding), a language-choice decision tree, per-language idioms and anti-patterns, a review checklist ordered by consequence, a browser lane for markup, CSS, layout, accessibility and pages that freeze, a whole-repository audit procedure, a deploy-and-config lane for headers, CSP, caching, CI and rollback, and command-line tools to look facts up instead of recalling them — including preflight.py, which reads a repository and prints what it is and what to run.
---

# Polyglotarium

A coding skill, not a reference book. The reference is the data layer; this is the part that decides what to do, in what order, and what counts as done.

**Load order, every coding turn:**

1. `core/gate.md` — route the request to one module.
2. `core/SKILL.md` — the ten-step operating core.
3. The module it named in `modules/`.
4. Only the references that module asks for.
5. `kb/` when a fact is needed — by lookup, never by memory.

## What this skill guarantees

| Guarantee | How it is kept |
|---|---|
| Facts come from the reference, not recall | `scripts/lookup.py` over 145 languages, 12,259 terms |
| Money, time and IDs do not silently break | The numeric gate in `core/SKILL.md`, step 4 |
| A bug is reproduced before it is fixed | `modules/debug.md` |
| A fix is checked the way the user sees it | Step 7 and the module's check list |
| Nothing is called verified that did not run | The reply contract, step 10 |
| The work is maintainable by someone else | `references/quality-laws.md` and the review checklist |

## Route in one line

| The task | Module |
|---|---|
| Choose a language, stack or database | `modules/choose.md` |
| Write new code | `modules/coding.md` |
| Review a pull request | `modules/review.md` |
| Reproduce and fix a bug | `modules/debug.md` |
| Move code between languages | `modules/port.md` |
| Data, SQL, schema, migration | `modules/data.md` |
| Teach a language or onboard a developer | `modules/teach.md` |
| A page, a layout, CSS, a screenshot, a browser bug | `modules/web.md` |
| Audit a repository you did not write | `modules/audit.md` |
| Deploy, headers, CSP, CI, release, rollback | `modules/ship.md` |

Anything that fits none of these is ordinary engineering: use `core/SKILL.md` alone and say so.

## Quick start

```bash
python3 scripts/lookup.py --list                # the 145 languages
python3 scripts/lookup.py python yield          # one word, one language
python3 scripts/lookup.py --lang go --part 7    # what Go's machine actually does
python3 scripts/lookup.py --lang rust --part 8  # the standard library
python3 scripts/check_kb.py                     # validate the reference
python3 scripts/selfcheck.py                    # validate this skill's own links
python3 scripts/preflight.py /path/to/repo      # what this project is, and what to run
```

## The reference underneath

`kb/` holds 145 language profiles and 145 A-to-Z dictionaries, eight parts each: keywords · operators · numbers and literals · data types · built-ins · source and encoding · what the machine runs · standard library. `kb/00_MASTER.md` adds the history of programming and a 2026 practice playbook; `kb/COVERAGE.md` states exactly what is and is not covered.

## Limits, stated up front

- The reference maps modules, not every function signature. For an exact API, check the official documentation for that version.
- Third-party packages are out of scope. Advice about NumPy, React or Spring is ordinary knowledge, not `kb/`.
- Every figure is dated 13 December 2026. If the user runs a different version, say so.
- This skill cannot run the user's machine. Platform-specific results go under **Not checked**, with the steps to test them.
