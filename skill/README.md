# Polyglotarium — the coding master skill

Install it, and the agent stops guessing: it routes the task, looks the facts up, runs the numeric gate, checks the way you will see it, and tells you what it did not check.

**145 languages · 12,259 defined terms · 10 modules · 13 references · 18 evals**

## Install

```bash
git clone https://github.com/galeoindus/polyglotarium.git
cp -r polyglotarium/skill ~/.claude/skills/polyglotarium      # or your agent's skills directory
```

The front matter in `SKILL.md` is what makes it load. Any agent that reads skill folders will pick it up by name.

## Try it

```bash
cd skill
python3 scripts/lookup.py python yield          # a word, in one language
python3 scripts/lookup.py --lang go --part 7    # what Go's machine actually does
python3 scripts/lookup.py --list                # all 145 languages
python3 scripts/check_kb.py                     # is the reference consistent?
python3 scripts/selfcheck.py                    # is the skill wired correctly?
```

## What the agent gets

| Layer | Contents |
|---|---|
| Entry | `SKILL.md` — load order, guarantees, routing, limits |
| Operating | `core/gate.md` (route), `core/SKILL.md` (ten steps) |
| Task modules | choose · coding · review · debug · port · data · teach |
| Depth | 13 references: numeric safety, security, testing, architecture, performance, tooling, legacy, i18n, quality laws, review checklist, language choice, AI-assisted coding, web quality |
| Data | `kb/` — 145 profiles and 145 A-to-Z dictionaries |
| Proof | `scripts/check_kb.py`, `scripts/selfcheck.py`, `evals/agent-evals.json` |

## What makes it different

Most coding skills are a list of good advice. This one is a workflow with a data layer:

- **It looks facts up.** Keyword counts, overflow behaviour, decimal exactness, string encoding — read from `kb/`, never recalled.
- **It has a numeric gate.** Six questions that catch the bugs which survive a test suite: money in floats, wrapped counters, zoneless timestamps, numeric IDs, byte-counted text, double rounding.
- **It has a reply contract.** Found / Changed / Checked / Not checked. Nothing called verified that did not run.
- **It checks itself.** Two validators and twelve behavioural evals, all runnable offline.

## What it is not

Not a compiler or playground. Not full API documentation — the standard library is mapped at module level. Not a package index: NumPy, React and Spring are out of scope by design. Not a replacement for writing code.

## Licence

MIT. See `../LICENSE`.
