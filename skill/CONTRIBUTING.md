# Contributing

Three kinds of contribution matter, in this order.

## 1. A wrong fact

A keyword count, an overflow behaviour, a module name, a colour — if it is wrong, say which file and which line, and what the correct fact is with a source (the language's own reference, not a blog).

Facts live in `kb/az/<language>-az.md`:
- Part 1 keywords · Part 2 operators · Part 3 numbers · Part 4 types
- Part 5 built-ins · Part 6 source and encoding · Part 7 what the machine runs · Part 8 standard library

## 2. A missing language

A language needs two files and nothing else:

```
kb/languages/<slug>.md     profile, following the ten-section template
kb/az/<slug>-az.md         dictionary, following the eight-part template
```

Then run:

```bash
python3 scripts/check_kb.py     # structure, tables, counts
```

and update `kb/INDEX.md` and `kb/COVERAGE.md` so the numbers stay true.

## 3. A rule that would have caught a real bug

A rule belongs in `core/SKILL.md` if it applies to every coding turn, in a module if it applies to one kind of task, and in a reference if it needs a page of explanation.

Every rule needs the check that proves it. "Be careful with money" is not a rule; "money is never a binary float, and the check is a grep for float near a currency field" is.

## Style

- One idea per sentence. Short.
- A table where the content is a mapping; prose where it is a reason.
- No rule without a check; no claim without a date or a source.
- Hindi summary at the top of each `kb/` file, English in the body.
- Never a placeholder: no `TBD`, no `[Name]`, no `XXX`.

## Before you open a pull request

```bash
python3 scripts/check_kb.py     # the reference is consistent
python3 scripts/selfcheck.py    # the skill's links and routing resolve
```

Both must exit 0. Say in the description which check proves your change.
