# Polyglotarium — the coding master skill

A skill package, not a reference book. The reference is the data layer; this is the operating layer an agent loads before it touches code.

## What it does

- Routes any coding task to the right workflow: choose a language, write a module, review a PR, port between languages, fix a bug, answer "how do I do X in Y".
- Enforces the numeric gate that catches money, time, ID and encoding bugs before they ship.
- Carries a reply contract: Found / Changed / Checked / Not checked — nothing claimed as verified that did not run.
- Looks facts up instead of recalling them: 145 languages, 12,259 defined terms.

## Layout

```
SKILL.md                 the skill: routing, five steps, decision trees, failure modes
references/
  language-choice.md     constraint ladder, per-task table, migration rules
  numeric-safety.md      money, integers, IDs, time, encoding — with the per-language table
  quality-laws.md        twenty laws plus the check that proves each one
  review-checklist.md    review by consequence, with red flags
scripts/
  lookup.py              search the reference from the command line
  check_kb.py            validate the reference (pairs, sections, tables, counts)
kb/                      the reference itself: master, index, coverage, 145 profiles, 145 dictionaries
```

## Use it

```bash
python3 scripts/lookup.py python yield
python3 scripts/lookup.py --lang go --part 7
python3 scripts/lookup.py --lang rust --toc
python3 scripts/lookup.py --list
python3 scripts/check_kb.py
```

## Install as a skill

Copy this folder into your skills directory as `polyglotarium`. The front matter in `SKILL.md` is what makes it load: it names the skill and describes when to trigger it — any task that writes, reviews, ports or debugs code.

## What it is not

Not a compiler, not a playground, not full API documentation, not a package index. It is the discipline plus the words, and it says so where it matters.
