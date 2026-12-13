# Polyglotarium

**A complete coding reference: 145 programming languages, each with a profile and an A-to-Z dictionary of every keyword, operator, number format, data type and built-in it has — plus a skill that covers the browser, the deploy and the audit, where real defects actually live.**

![languages](https://img.shields.io/badge/languages-145-blue)
![words](https://img.shields.io/badge/words%20defined-12%2C259-brightgreen)
![files](https://img.shields.io/badge/files-294-informational)
![format](https://img.shields.io/badge/format-Markdown-lightgrey)
![licence](https://img.shields.io/badge/licence-MIT-green)

[About this project](ABOUT.md) · [Coverage](COVERAGE.md) · [Index](INDEX.md) · [Validate](tools/check_kb.py) · **[The skill](skill/SKILL.md)**

---

## Two things live here

**The reference** — 145 languages, 12,259 words and symbols, the part you read.

**The skill** — `skill/`, the coding master skill: a loadable package that turns the reference into an operating discipline. Install it and an agent routes the task, looks the facts up, runs the numeric gate, checks the way the user sees it, and reports Found / Changed / Checked / Not checked.

```
skill/
├── SKILL.md              entry: load order, guarantees, routing, limits
├── core/gate.md          route the request to one module
├── core/SKILL.md         the ten-step operating core
├── modules/              choose · coding · review · debug · port · data · teach
│                         web · audit · ship
├── references/           13 depth files: numeric safety, security, testing,
│                         architecture, performance, tooling, legacy, i18n,
│                         quality laws, review checklist, language choice, AI,
│                         web quality (contrast, focus, layout, motion)
├── scripts/              lookup.py · check_kb.py · selfcheck.py · preflight.py
├── evals/                18 behavioural cases with acceptance checks
└── kb/                   the reference, resolved from the repository root
```

```bash
python3 skill/scripts/lookup.py --lang go --part 7   # what Go's machine actually does
python3 skill/scripts/check_kb.py                    # is the reference consistent?
python3 skill/scripts/selfcheck.py                   # is the skill wired correctly?
python3 skill/scripts/preflight.py /path/to/repo     # what a repository is, and what to run
```

Start at [`skill/SKILL.md`](skill/SKILL.md) or [`skill/README.md`](skill/README.md).

---

## What this is

Most language references fall into two camps: a two-page cheat sheet that leaves you guessing, or a 900-page manual you never finish. Polyglotarium sits in the middle. For every language it gives you **two files**:

| File | What it is |
|---|---|
| `languages/<lang>.md` | A profile: history, syntax, a working code sample, token colours, strengths, traps, common mistakes, best practices, tooling, and a 7-day learning path |
| `az/<lang>-az.md` | An A-to-Z dictionary: every keyword, operator, number format, data type and built-in, each with its meaning and its editor colour |

Plus `00_MASTER.md`, which is the part no cheat sheet gives you: the whole history of programming from 1804 to 2026, the twelve shifts that changed how code is written, and a full playbook for how coding should be done today.

---

## By the numbers

| | |
|---|---|
| Languages covered | **145** |
| Keywords and reserved words defined | **4,428** |
| Operators and punctuation marks | **1,624** |
| Number and literal forms | **1,240** |
| Data types | **1,301** |
| Built-in functions and library names | **1,694** |
| Standard library modules, packages and headers | **1,972** |
| **Total words and symbols defined** | **12,259** |
| Total words written | **~363,000** |
| Files | 296 Markdown files |

Exact per-language counts are in **[COVERAGE.md](COVERAGE.md)**, including what is deliberately not exhaustive.

---

## The anatomy of an A-to-Z file

Every `az/` file has the same seven parts, so you can move between languages without relearning the layout.

| Part | Contents |
|---|---|
| **1 — Keywords A to Z** | Every keyword, grouped under A, B, C … Z. Each row: the word, its category (keyword, control, literal, type, modifier, operator), what it does, and the colour the editor gives it |
| **2 — Operators and punctuation** | Every operator and bracket, including the ones that silently change meaning: `<=` versus `=` in Verilog, `*.` versus `*` in Gleam, `+.` versus `+` in OCaml |
| **3 — Numbers, literals and escapes** | How that language writes a number: binary `0b`, octal, hex, digit separators, floats, exact decimals, big integers, complex numbers, strings, escape sequences, and the null value |
| **4 — Data types** | Every primitive and common composite type, with what it holds and how wide it is |
| **5 — Built-ins A to Z** | The standard functions you actually use, also alphabetised |
| **6 — Source, comments and encoding** | File extensions, source encoding, comment syntax, entry point, build tooling |
| **7 — What the machine actually runs** | The compilation path, and the numeric truth: whether integers wrap or raise, whether decimals are exact or IEEE-754, and whether strings count bytes or characters |

### Why Part 7 matters more than it looks

Every language eventually stores a number in binary, and the differences decide whether your totals are right.

| Question | Why it matters | Example |
|---|---|---|
| Does integer overflow wrap or raise? | A wrapped total is a silent wrong answer | Go wraps; Rust panics in debug; Zig raises in safe builds |
| Are decimals exact or floats? | Money in a float drifts | Java `BigDecimal` is exact; `double` is not |
| Bytes or characters? | `"नमस्ते"` is 3 characters and 18 bytes | Go `len()` counts bytes; Swift `count` counts graphemes |

Read Part 7 before you write anything that touches money, dates or large numbers.

---

## Sample row

From `az/python-az.md`, Part 1:

| Word | Category | What it does | Colour |
|---|---|---|---|
| `def` | Keyword | Define a function or method | #569CD6 blue / #C678DD purple |
| `yield` | Control keyword | Produce a value from a generator | #C586C0 mauve / #C678DD purple |
| `is` | Operator | Identity test, not equality | #D4D4D4 grey / #56B6C2 cyan |

---

## Repository structure

```
.
├── 00_MASTER.md              # history, paradigm map, 2026 playbook, colour conventions
├── INDEX.md                  # every file, numbered, with word counts
├── COVERAGE.md               # exact counts per language, and what is left out
├── CODING_KB_ALL_IN_ONE.md   # everything in a single file (~303,000 words)
├── README.md
├── LICENSE
├── languages/                # 145 profiles
│   ├── python.md
│   ├── rust.md
│   └── ...
└── az/                       # 145 A-to-Z dictionaries
    ├── python-az.md
    ├── rust-az.md
    └── ...
```

---

## How to use it

**Looking up a word.** Open `az/<language>-az.md`, find the first letter, read the row. Category, meaning and colour, one line.

**Learning a language.** Read `languages/<language>.md` for the shape of it, then keep `az/<language>-az.md` open beside you while you write.

**Choosing a language.** `00_MASTER.md` section 7 maps tasks to languages, and section 4 gives the December 2026 popularity table with the caveat that popularity is not quality.

**Before writing money, dates or large numbers.** Part 7 of the A-to-Z file. This is where bugs that survive testing come from.

**As an AI knowledge base.** Upload the `.md` files (PDF, DOCX, DOC, CSV/TSV, TXT and MD are the usual supported formats). Upload `00_MASTER.md` and `INDEX.md` first, then the language files you care about most — a focused knowledge base retrieves better than one giant pile. `CODING_KB_ALL_IN_ONE.md` is the single-file version for a one-shot upload.

---

## Features

- **Complete keyword coverage** for every mainstream language, including soft, contextual and reserved-but-unused words: Python 39, Java 71, C# 90, C++ 83, Rust 60, Swift 68, Kotlin 66, TypeScript 66, PHP 68, Dart 63.
- **Colour mapping in every file.** Two most-used themes (VS Code Dark+, One Dark), so you can read unfamiliar code at a glance and know why `def` is blue and `return` is mauve.
- **Numeric semantics, stated plainly.** Overflow behaviour, decimal exactness and string length are documented per language, because that is where quiet bugs live.
- **Historical context.** The master file traces 1804 to 2026: Jacquard cards, Ada Lovelace, FORTRAN, ALGOL, the software crisis, OOP, the web, memory safety, and AI-assisted coding.
- **One consistent template.** 145 languages, same seven parts, so nothing has to be relearned.
- **Hindi summary, English detail.** Every file opens with a two-line Hindi summary; the technical body stays in English where the terms are exact.
- **No placeholders, no invented facts.** Every figure is dated; popularity comes from the TIOBE index of December 2026 and adoption from the Stack Overflow Developer Survey 2026.

---

## Languages covered

Profiles and dictionaries exist for every language in serious use, plus the historically important ones.

**Systems and performance** — C, C++, Rust, Zig, Odin, Ada, Assembly, D, Carbon, Chapel, Mojo, OpenCL, CUDA-adjacent shaders (GLSL, HLSL)

**Application and enterprise** — Java, C#, Kotlin, Swift, Go, Python, Ruby, PHP, TypeScript, JavaScript, Dart, Scala, F#, Visual Basic, Delphi/Object Pascal, Groovy, ABAP, Apex, COBOL, RPG, PL/I

**Functional** — Haskell, OCaml, F#, Clojure, Elixir, Erlang, Elm, PureScript, Gleam, Roc, Idris, Agda, Coq, Lean, Standard ML, Scheme, Racket, Common Lisp, Emacs Lisp

**Data, statistics and science** — SQL, PL/SQL, T-SQL, R, Julia, MATLAB, SAS, Stata, Fortran, Wolfram Language, Datalog

**Web, markup and configuration** — HTML, CSS, GraphQL, Liquid, XSLT, XQuery, HCL (Terraform), Bicep, Nix, Dhall, Starlark, JSON-adjacent DSLs

**Blockchain and hardware** — Solidity, Vyper-adjacent Cairo, Move, Motoko, Verilog, SystemVerilog, Ladder Logic

**Scripting and shells** — Bash, Zsh, Fish, PowerShell, Batch, AWK, Perl, Lua, Tcl, Rexx, AppleScript, AutoHotkey, Vimscript, VBScript

**Teaching and esoteric** — Scratch, Logo, BASIC, Pascal, ALGOL, Simula, Smalltalk, Self, APL, J, K, Q, Forth, Befunge, Brainfuck, SNOBOL

The full list with word counts is in [INDEX.md](INDEX.md).

---

## Honest limits

- **Standard-library APIs are curated, not exhaustive.** Each file lists the built-ins you use daily. Python's standard library has over 200 modules; the file lists 35 core built-ins. A complete API dump belongs in documentation, not a reference you read.
- **Third-party packages are out of scope.** NumPy, React and Spring change faster than any static reference.
- **Dead and esoteric languages have short lists** because those languages are small: Befunge has 8 commands, Brainfuck 8. That is the complete set, not a sample.
- **Figures are dated.** Popularity and version numbers were correct on 13 December 2026.
- **No reference replaces writing code.** Use this to get oriented, then build something small.

---

## Contributing

Corrections are welcome, especially:

1. A keyword that is missing or wrongly categorised in a language you use daily.
2. A numeric-semantics claim in Part 7 that is wrong for your platform.
3. A language that deserves a file and does not have one.

Please keep the template: seven parts, same headings, one row per word, meaning in eight words or fewer. A pull request that adds a missing keyword to an existing file is more useful than one that rewrites a file.

---

## Licence

MIT. See [LICENSE](LICENSE).

---

**Built:** 13 December 2026 · **Maintained by:** [@galeoindus](https://github.com/galeoindus)
