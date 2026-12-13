---
name: polyglotarium
description: A coding master skill — the operating discipline for writing, reviewing, porting and debugging code in any of 145 languages, backed by a 12,259-term reference. Use it whenever the work is code: choosing a language for a project, writing a new module or script, reviewing a pull request, porting between languages, fixing a bug, or answering "how do I do X in language Y". It carries the numeric-safety rules (money, dates, IDs, overflow, encoding) that most bugs come from, a language-choice decision tree, per-language idiom and anti-pattern lists, and a lookup tool over the reference. Load it before reading the code, not after the bug.
---

# Polyglotarium — the coding master skill

Most code is not wrong because the author did not know the syntax. It is wrong because a number was stored in the wrong type, an error was swallowed, a dependency was picked for fashion, or the author never ran the case the user actually has.

This skill exists to stop those four. It is the discipline first and the reference second: a workflow you follow on every coding turn, with 145 language references behind it when a fact is needed.

## The one rule

**Never state a language fact from memory when the reference can be read.** Keyword counts, overflow behaviour, decimal exactness, string encoding, module names — read them from `kb/`. A confident wrong fact costs the user more than a slow right one.

```bash
python3 scripts/lookup.py python yield          # a word in a language
python3 scripts/lookup.py --lang go --part 7    # what Go's machine actually runs
python3 scripts/lookup.py --lang rust --part 8  # Rust standard library
python3 scripts/lookup.py --list                # every language available
```

## Step 0 — route the task before you type

| The task | Go to | What you must produce |
|---|---|---|
| Choose a language for a new project | `references/language-choice.md` | Two candidates, the trade-off in one paragraph, one recommendation with the reason |
| Write a new module or script | `references/quality-laws.md` | Code + the tests that prove it + the failure paths named |
| Review a pull request | `references/review-checklist.md` | Findings ranked by consequence, not by line number |
| Port code between languages | `references/numeric-safety.md` | A table of every type that changed meaning |
| Fix a bug | The reproduction first | The exact case, then the cause, then every other place with that cause |
| Answer "how do I do X in Y" | `kb/az/<lang>-az.md` | The word, its meaning, and the trap beside it |
| Teach a language | `kb/languages/<lang>.md` | The 7-day path, adjusted to what they already know |

If the task spans two rows, do both, in that order. If it fits none, say so and treat it as ordinary engineering.

## Step 1 — pin the facts

Before writing a line, answer these five. Any "I don't know" is a lookup, not a guess.

1. **What is the language's integer width, and does overflow wrap or raise?** (`--part 7`)
2. **Is the decimal type exact?** If money is involved and the answer is no, change the type before you write the function. (`--part 3`, `--part 7`)
3. **Does the string count bytes or characters?** For Indian-language text this decides whether `length` returns 3 or 18. (`--part 6`, `--part 7`)
4. **How does this language signal failure?** Exceptions, error values, result types, panic. Follow the language, do not import another language's habit. (`--part 1`, `--part 5`)
5. **What already ships with it?** Before adding a dependency, check Part 8 — the standard library usually already does it.

## Step 2 — write by the laws

The full set is in `references/quality-laws.md`. The five that prevent the most damage:

- **Names carry the design.** If a name needs a comment, rename it.
- **One function, one job.** If you need "and" to describe it, split it.
- **Fail loudly at the boundary, then trust the inside.** Validate input once, at the edge.
- **Errors are values or exceptions — pick the language's way and never swallow one.** No empty `catch`, no `except: pass`, no `if err != nil { }`.
- **No premature abstraction.** Duplicate twice before you generalise.

## Step 3 — the numeric gate

Run this gate on any code that touches money, dates, IDs, counters, or measurements. It is short and it catches the bugs that survive testing.

| Question | Wrong answer looks like | Correct habit |
|---|---|---|
| Is money a float? | `total = 1180.0 * 1.18` drifting at the third decimal | Integer minor units (paise) or an exact decimal type |
| Can this counter overflow? | A total that goes negative at 2^31 | Width chosen from the range, or arbitrary precision |
| Is a timestamp stored without a zone? | "Yesterday" for a user in another timezone | UTC in storage, zone at the edge |
| Is an ID a number? | A 19-digit ID losing precision in JavaScript | String for identifiers, always |
| Is a length counted in bytes? | A truncated Hindi or Tamil string | Grapheme-aware length; UTF-8 everywhere |
| Is a percentage divided twice? | A total 1% off, discovered in production | One conversion point, named |

The per-language detail — which languages wrap, which raise, which have exact decimals — is in `references/numeric-safety.md`, generated from the reference files.

## Step 4 — check the way the user sees it

A check counts only if it would fail while the bug is still there.

- Run the user's exact input, not a similar one that happens to work.
- Prefer the project's own test command over one you invent.
- For anything visual, render it at the user's size and look at it.
- After the last edit, run the proving check once more. A one-line change counts.
- If a check could not run here, it belongs under **Not checked**, never under **Checked**.

## Step 5 — the reply contract

End every coding turn with these four, in this order, briefly:

- **Found** — the cause, and every other place it lived.
- **Changed** — each file and what changed, as `path:line`.
- **Checked** — each check that ran, with the exact case it used.
- **Not checked** — what could not run, why, and how the user can test it.

Never write "fixed", "verified" or "tested" for anything that did not run.

## Decision trees

**Choosing a language.** Constraint first, taste last: deployment target → concurrency model → team's existing skill → library maturity → performance ceiling. `references/language-choice.md` holds the full tree and the per-task table.

**Concurrency.** Threads and locks only when the work is CPU-bound and shared state is unavoidable; otherwise processes, channels, actors or async I/O. If you cannot draw the state diagram on one line, the design is wrong.

**Errors.** Expected failure → a value (Result, error return, Option). Programming bug → panic or exception, loudly. Anything in between is a design smell.

**Dependencies.** Standard library first (Part 8), then a well-maintained single-purpose library, then write it. Every dependency is code you did not read and must keep patched.

## Anti-patterns by family

| Family | The trap that keeps recurring |
|---|---|
| C, C++ | Manual memory and undefined behaviour; `=` versus `==` in conditions; ignoring return values |
| Java, C# | `equals`/`hashCode` contracts; blocking on async; `double` for money |
| JavaScript, TypeScript | `==`; mutating shared objects; types erased at run time so JSON is unvalidated |
| Python | Mutable default arguments; bare `except`; importing at module scope in libraries |
| Go | Ignoring `context`; unbounded goroutines; `defer` inside a loop |
| Rust | `unwrap()` in code that must not panic; `clone()` to escape the borrow checker |
| PHP | String-built SQL; loose `==`; output without escaping |
| SQL | `SELECT *`; N+1 queries; money in `FLOAT`; `UPDATE` without `WHERE` |
| Verilog, SystemVerilog | Blocking `=` in clocked logic; width truncation; simulation-only constructs |
| Solidity | Reentrancy; unbounded loops; missing access control |

## Failure modes this skill is built to stop

| Failure | What it looks like | The check that stops it |
|---|---|---|
| Wrong question answered | A polished solution to the request you assumed | Restate the ask in one line before working |
| Fake specificity | A keyword count or API name that sounds right | Look it up in `kb/`, or omit it |
| Silent partial delivery | Nine of ten items done, the tenth unmentioned | Name every gap in the final line |
| Unverified artifact | "It works" because the script exited zero | Reopen, run the user's case, read the output |
| Format over substance | A beautiful file with nothing to say | Strip the formatting; is it still worth reading? |
| Stale confidence | A version number from last year | Date every figure, or check it |

## Data map

```
kb/00_MASTER.md        history, paradigm map, 2026 playbook, colour conventions
kb/INDEX.md            every file, numbered
kb/COVERAGE.md         what is and is not covered, per language
kb/languages/*.md      145 profiles: syntax, example, traps, 7-day path
kb/az/*.md             145 A-to-Z dictionaries, eight parts each
scripts/lookup.py      search the reference
scripts/check_kb.py    validate the reference (pairs, sections, tables, counts)
```

## Limits — state these, do not hide them

- The reference is a map of modules, not full API documentation. When a function's exact signature matters, check the official docs for that version.
- Third-party packages are out of scope. Advice about NumPy, React or Spring comes from ordinary knowledge, not from `kb/`.
- Version behaviour changes. Every figure in the reference is dated 13 December 2026; if the user is on an older or newer release, say so.
- This skill cannot run the user's environment. Anything platform-specific goes under **Not checked** with the steps to test it.
