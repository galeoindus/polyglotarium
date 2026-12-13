# About Polyglotarium

**A coding reference you can read in one sitting per language, and check against the files.**

Polyglotarium is a Markdown knowledge base about programming languages. For each of 145 languages it holds two documents: a **profile** that explains the language and how to work in it, and an **A-to-Z dictionary** that lists every word the language gives you — keywords, operators, number formats, data types, built-ins and the standard library — each with what it does and the colour an editor gives it.

It is a **static, plain-text repository**. There is no build step to read it, no server, no runtime, no dependency to install. Every file is Markdown; open it in any editor, or upload it to a knowledge base and let an agent cite it.

**Version 1.1 · 13 December 2026**

---

## What it is

**A reference, structured the way a coder's memory is.** When you write code you do not recall a manual; you recall *words*. `def`, `yield`, `:=`, `0b1010`, `uint64`, `os.path.join`. Polyglotarium is organised around that: the A-to-Z dictionary takes each language apart word by word, under A, B, C … Z, so a half-remembered word is one letter away from its meaning.

**Two documents per language, one template for all 145.**

| Document | Contents |
|---|---|
| `languages/<lang>.md` | History, syntax, a working code sample, token colours, strengths, traps, common mistakes, best practices, tooling, and a seven-day learning path |
| `az/<lang>-az.md` | Eight parts: keywords A–Z · operators · numbers and literals · data types · built-ins A–Z · source and encoding facts · what the machine actually runs · the standard library |

**An honest account of its own coverage.** `COVERAGE.md` states, per language, how many keywords, operators, number forms, types, built-ins and standard-library modules are listed — and what is deliberately left out. `tools/check_kb.py` recomputes those numbers from the files and fails if the document and the files disagree.

**A record of how coding changed.** `00_MASTER.md` traces 1804 to 2026: Jacquard's cards, Ada Lovelace, FORTRAN, ALGOL, the software crisis, object orientation, the web, memory safety, and AI-assisted coding. It names the twelve shifts that changed how code is written, and gives a playbook for how coding should be done now.

**Dated facts, not timeless claims.** Popularity comes from the TIOBE Index of December 2026; adoption from the Stack Overflow Developer Survey 2026. Every figure carries the date it was true.

---

## What it is not

- **Not a tutorial.** It does not teach you to program. It assumes you are already writing code and need the exact word, the exact number format, or the exact trap.
- **Not API documentation.** The standard-library part maps modules and says what each provides; it does not list every function inside every module. Python's `os` alone has over 200 functions, and a full dump would bury the words you actually need.
- **Not a compiler, interpreter or playground.** Nothing here executes. It describes languages; it does not run them.
- **Not a package index.** Third-party libraries — NumPy, React, Spring, Django — are out of scope by design. They change faster than any static reference.
- **Not exhaustive across all languages ever written.** 145 languages are covered: every language in serious use plus the historically important ones. The wider universe is around 700, and the long tail is summarised in the master file's paradigm map rather than given a file each.
- **Not neutral about arithmetic.** It takes a position: money in a floating-point number is a bug. Part 7 of every A-to-Z file exists to tell you which languages make that mistake easy.
- **Not a substitute for writing code.** Reading a reference has never made anyone a programmer. Use this to get oriented, then build something small.

---

## What it is related to

**The references it draws on.** The language facts follow the official specifications and documentation — the Python language reference, the Java Language Specification, the C and C++ standards, the Rust Reference, MDN for JavaScript and the web platform, the Go specification, and each language's own standard-library index. Where a specification was ambiguous, the implemented behaviour of the current release wins, and the file says which release.

**The measurements it cites.** TIOBE Index (December 2026) for language popularity, with the caveat TIOBE itself gives — it measures attention, not quality. The Stack Overflow Developer Survey 2026 for adoption of AI tools and editors.

**The ideas it borrows.** The A-to-Z shape comes from the way programmers actually learn a language: alphabetically, by word. The "what the machine actually runs" part comes from the debugging habit of asking what the bytes are. The honesty about limits comes from the other side of that habit — saying what was not checked.

**The work it sits beside.** Polyglotarium is one of the knowledge tools published under `galeoindus`, alongside Veridellindo (a sourced Wikimedia research site) and Netraindio (an agentic workbench). They share a house style: static files, no build step to read them, limits stated in the document rather than discovered later.

---

## How it is checked

The repository ships its own validator, and every claim in `COVERAGE.md` is reproducible:

```
python3 tools/check_kb.py
```

It checks five things and exits non-zero if any fails:

1. Every language has both a profile and an A-to-Z file, with no orphans in either direction.
2. Every A-to-Z file contains Parts 1 to 8, in order.
3. Every Markdown table row has a consistent column count, so escaped pipes cannot break a table silently.
4. No placeholder text (`TBD`, `TODO`, `[Name]`, `XXX`) shipped.
5. The counts printed in `COVERAGE.md` match the rows actually present in the files.

Current run: **145 profiles · 145 dictionaries · 12,259 defined terms · every check passing.**

---

## The one sentence version

Polyglotarium is the reference a programmer keeps open in a second window: 145 languages, 12,259 words and symbols defined, each with its meaning and its colour, plus the one thing most references skip — what the machine does with the number afterwards.
