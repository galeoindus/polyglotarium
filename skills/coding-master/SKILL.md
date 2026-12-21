---
name: coding-master
description: All-in-one coding skill — write, read, debug, review, port and repair code in any language. Use it on every coding turn: new features, bug reports, build/compiler/runtime errors, stack traces, failing tests, code review, refactors, performance or memory problems, security review, or an unfamiliar repository or ZIP the user hands you to open, study and clone. It routes to deep per-language references (Python, Rust, C, C++, Java, C#, Go, JavaScript/TypeScript, SQL, Kotlin, Swift, Ruby, PHP, Scala, Shell, R, Dart and 30+ more) covering each language's toolchain, idioms, top defect patterns and debugging recipes, plus cross-language playbooks for defect hunting, static analysis, testing, profiling, concurrency, security and reviewing AI-generated code. Load it before touching code, even when the fix looks obvious.
allowed-tools: bash read_file write_file patch search_files
license: Internal use. No warranty.
metadata:
  version: "2.0.0"
  kind: master-coding-skill
  languages: "60 language references (plus one combined file) + 13 cross-cutting playbooks"
  tools: "APK deep analysis, repo census, defect rules in the Sutra language, safe unpacking"
---

# Coding Master

One skill for all code work: writing it, reading it, breaking it, fixing it, reviewing it, moving it between languages, and opening a stranger's archive to understand it before you touch a line.

Most failed coding turns fail the same three ways: the code was written against an imagined API instead of the real one, the fix was verified by something that cannot see the user's problem, and the reply claimed more certainty than the work earned. Everything below exists to prevent those three.

## 0. Route before you type

Never start with the keyboard. Spend one minute on the map.

1. **What kind of turn is this?** New code · bug fix · build/run error · failing test · review · refactor · performance · security · unknown repo or archive · port to another language.
2. **Is this an APK?** If the file ends in `.apk`, that is its own route: `scripts/py/cm_apk.py`
   reads the manifest, permissions, components, dex class/method tables, resources, signing
   material and secrets. Read `references/core/apk-analysis.md` for how to interpret it.
3. **Which languages are actually in play?** Usually one or two. Open their reference files — `references/languages/<lang>.md`. They carry the toolchain commands, the idioms that matter, the top defects for that language and its error decoder. Reading one costs far less than a wrong fix.
4. **Which cross-cutting playbook applies?** See the map at the end. A race condition needs `concurrency-and-memory.md`; a mystery failure needs `debugging-playbook.md`; a ZIP needs `zip-and-repo-forensics.md`.
5. **Do you know the project's own commands?** Look for the build/test/lint entry points (`Makefile`, `package.json` scripts, `Cargo.toml`, `pom.xml`, `build.gradle`, `go.mod`, `pyproject.toml`, `CMakeLists.txt`, `.csproj`, `mix.exs`, `composer.json`). Use the project's command, never your favourite global one.

Write the route down in one line before you continue, e.g. `route: bugfix · rust + sql · debugging-playbook + defect-taxonomy`. An unrecorded route is how a quick question gets an invented answer.

## 1. The loop (applies to every turn)

**Reproduce → Localise → Hypothesise → Discriminate → Fix → Prove → Report.**

- **Reproduce.** Get the exact failing case: the input, the environment, the command, the full error. Run it. If you cannot reproduce, say so and ask for the one thing that would let you (the verbatim error, the file, the version) — do not write a speculative fix and call it done.
- **Localise.** Find the smallest unit that still fails. Cut the search space in half repeatedly (comment out, bisect commits, bisect inputs, `git bisect`, delta-debug the input). The person who can shrink the failure to ten lines has already solved it.
- **Hypothesise.** Write the mechanism in one sentence: "X is null because the cache returns `None` on a miss and the caller indexes it." If you cannot state a mechanism, you do not have a hypothesis yet — go back to localise.
- **Discriminate.** Design the cheapest test that separates your hypothesis from the alternatives, and predict its outcome *before* you run it. A test whose result you did not predict teaches nothing.
- **Fix.** Fix the cause, not the symptom, and fix every place with the same cause — search for the cause (the function, the pattern, the copy), not the error string. Never special-case the user's input, never swallow the error, never delete or skip the failing test.
- **Prove.** Run the real code path with the user's exact case. A check counts only if it would fail while the bug is still present. Build it, run the test suite, run the binary, load the page. Then re-run after your final edit — any change after the last check counts as unchecked.
- **Report.** Found / Changed / Checked / Not checked. Four lines, no essay. `path:line` instead of pasted files.

## 2. The twelve-question defect sweep

Run this on any code you are about to call finished, and on any code you are asked to review. It finds most real defects, in any language, in under two minutes.

1. **Boundaries** — `n > 1000` vs `n >= 1000`; 0, 1, empty, single element, maximum, negative, `len - 1`.
2. **Nullability** — every optional, every map lookup miss, every failed parse, every JSON field that might be absent.
3. **Error paths** — what happens when the call fails, times out, returns partial data, or returns an error code that is not the one you tested?
4. **Resource lifetime** — file handles, sockets, DB cursors, locks, threads, subscriptions: closed on every path, including the exception path?
5. **Numeric type and range** — integer division, overflow, signed/unsigned, float equality, money in floats, `int` vs `int64` on 32-bit.
6. **Mutation and aliasing** — is that the same list two names point to? Does the caller's object change behind their back? Default mutable arguments?
7. **Concurrency** — shared state without a lock, check-then-act races, lock ordering, blocking the event loop, unbounded queues, non-atomic read-modify-write.
8. **Time and locale** — UTC vs local, DST, timezone-less timestamps, date parsing formats (dd/mm vs mm/dd), leap years, month arithmetic.
9. **Text** — encoding (UTF-8 vs the platform default), Unicode length vs byte length, normalisation, case folding, RTL, trailing whitespace, CRLF.
10. **Comparison and identity** — `==` vs `.equals` vs `===` vs `is`, structural vs reference equality, hash/equals contract, float tolerance.
11. **State and idempotency** — does running it twice break it? Retries, replays, duplicate submissions, partially applied updates.
12. **Assumptions about the environment** — absolute paths, case-sensitive filesystems, locale-dependent sorting, network at startup, environment variables that are absent in production.

If any answer is "I assume", it is not finished.

## 3. Writing new code

- **Read the neighbourhood first.** The project already has a way to do logging, errors, HTTP, config and tests. Match it. New code that fights the house style is a defect even when it works.
- **Verify every API before you use it.** In the AI era the most common defect is a call that looks right and does not exist: a method name that is close, a parameter that moved, a package that was never a dependency. Check the installed version's real signature — the local package source, `--help`, the type stubs, the docs for that exact version — not your memory.
- **One obvious way.** Prefer the boring construct. Clever code is a maintenance tax paid by whoever debugs it at 2 a.m.
- **Make failure loud.** Return errors, do not print-and-continue. A caught exception with an empty body is a lie to the next reader.
- **Write the test with the code**, and for a bug fix write the test *first*: it must fail on the old code and pass on the new. That test is the proof the fix is real.
- **Keep the diff honest.** Only what the task needs. No drive-by renames, reformatting or dependency bumps. Other problems you spot go in the report, not in the diff.

## 4. Debugging discipline

Full method in `references/core/debugging-playbook.md`. The rules that save the most time:

- **The bug is not where you are looking.** That is why it survived. Deliberately look one layer down (the library, the DB, the framework) and one layer up (the caller, the config, the deploy).
- **Trust the instrument, not the story.** Print the actual value. `assert` the assumption. Log the input at the boundary. Half of "impossible" bugs are an input you believed was different.
- **Change one thing at a time**, and record what you changed. Two simultaneous changes and you learn nothing from either result.
- **After two failed fixes, stop.** Write down what you have eliminated, tell the user, and ask for the missing observation. A third guess is a coin flip with extra steps.
- **Bisect everything.** Commits, inputs, config values, dependency versions, network hops, layers of the stack.

## 5. When the user hands you a ZIP, tarball or unknown repo

Read `references/core/zip-and-repo-forensics.md` first — it has the safety rules (zip-slip, archive bombs, symlinks, executables) and the inspection order. Short version:

1. **Unpack into a fresh directory, never over the working tree.** Use `scripts/py/cm_unpack.py` (it refuses traversal, absolute paths and oversized members).
2. **Inventory before reading code**: language census, build files, entry points, dependency manifests, tests, docs, git history if present.
3. **Then study**: `references/core/cloning-and-studying-codebase.md` — map the architecture, read the tests as the spec, run it, instrument it.
4. **Only then clone or change it.** "Clone" means reproduce behaviour, not copy syntax: build the behavioural checklist and a differential test harness before you rewrite anything (`references/core/porting-between-languages.md`).

## 6. Reviewing code — especially code a model wrote

`references/core/ai-era-code-review.md` is the long form. The short form, in order of how often it catches real problems:

1. Does every function call, import, flag and config key exist in the installed version?
2. Are the error paths real, or caught-and-ignored?
3. Do the tests assert behaviour, or do they assert that the code ran?
4. Is the logic right at the boundaries and on the empty input?
5. Does it handle concurrency, retries and duplicate submission?
6. Is anything secret, absolute-pathed, or environment-specific baked in?
7. Is the diff the smallest correct diff, or has it rewritten half the file?

## 7. The reference map

**Cross-cutting (`references/core/`)**

| File | Read it when |
|---|---|
| `debugging-playbook.md` | anything fails and the cause is not obvious |
| `defect-taxonomy.md` | reviewing, or hunting a defect class across a codebase |
| `static-analysis-and-linting.md` | setting up quality gates, or finding defects mechanically |
| `testing-strategy.md` | writing tests, fixing flaky tests, deciding what to test |
| `performance-profiling.md` | slow, hot, memory-heavy, or "make it faster" |
| `concurrency-and-memory.md` | races, deadlocks, leaks, async/await, thread pools, GC |
| `security-and-secrets.md` | auth, input handling, secrets, dependencies, crypto |
| `ai-era-code-review.md` | reviewing generated code, or writing code with a model |
| `zip-and-repo-forensics.md` | a ZIP, tarball, or unfamiliar repository arrives |
| `cloning-and-studying-codebase.md` | "understand this project", "rebuild this", "clone it" |
| `porting-between-languages.md` | moving code from one language to another |
| `build-systems-and-toolchains.md` | build failures, dependency hell, "works on my machine" |
| `error-message-decoder.md` | you have an error message and need the cause fast |
| `apk-analysis.md` | an Android package arrives, or "why is this app leaking data" |

**Per language (`references/languages/`)** — `00-language-index.md` is the directory and the routing table, and covers **60 languages**: python, rust, javascript-typescript, java, c, cpp, csharp-dotnet, go, sql, kotlin, swift, ruby, php, scala, bash-shell, powershell, r, matlab-octave, dart-flutter, elixir, erlang, haskell, lua, perl, objective-c, assembly-x86-64, julia, zig, nim, crystal, fsharp, clojure, groovy-gradle, solidity, html-css, vbnet, fortran, cobol, ocaml, lisp-scheme-racket, elm, tcl-awk-sed, verilog-vhdl, cuda-opencl, ada, pascal-delphi, prolog, abap, sas, d-lang, vala, gleam, mojo, odin, smalltalk, forth, haxe, coffeescript, actionscript, ballerina.

`ALL-LANGUAGES.md` in the same directory is all of them in one file (about 208 KB), generated
by `cm_bundle.py`. Use it when you are searching for a symptom and do not know which language
it belongs to; open the individual file when you do.

Each language file has the same shape, so you can jump straight to the section you need: **snapshot · project layout · commands · idioms · top defects · debugging · error decoder · performance · review checklist.**

## 8. Tools in this skill

Deterministic helpers, so the same job is done the same way every time.

| Tool | What it does |
|---|---|
| `scripts/py/cm_apk.py` | **deep APK analysis** — binary manifest, permissions, exported components, dex classes/methods/native methods, native ABIs, signing material, secrets, and a findings list with fixes |
| `scripts/py/sutra.py` | runs **Sutra** rule files: finds defects, and prints what is wrong, where, and the exact fix |
| `scripts/py/cm_scan.py` | language census, entry points, TODO/FIXME and smell scan against the defect rules |
| `scripts/py/cm_unpack.py` | safe archive extraction (zip/tar/gz/bz2/xz), refuses traversal, absolute paths, bombs |
| `scripts/py/cm_triage.py` | classifies a pasted error/log and prints the next diagnostic commands |
| `scripts/py/cm_bundle.py` | regenerates the single combined `ALL-LANGUAGES.md` from the per-language files |
| `tools/rust/` | `cm-scan`, `cm-triage`, `cm-map` and `sutra-check` as std-only Rust binaries — `cargo build --release` |

The rule language is documented in `language/sutra/SPEC.md`, with 89 ready-made rules in
`language/sutra/rules/`. Use it when the user wants a defect report they can act on:
`python3 scripts/py/sutra.py language/sutra/rules/*.sutra --root <path>`.

Python versions need nothing installed. Rust versions are the fast path on a machine with a toolchain; see `tools/rust/README.md`.

## 9. Anti-patterns this skill exists to stop

- Fixing the line the stack trace points at without asking why that line was reached.
- "It compiles" as proof of correctness.
- Rewriting the file to change one line.
- Adding a dependency to avoid understanding the problem.
- Reporting "done" for anything the sandbox could not run — say **Not checked** and how the user can check it.
- Guessing at a version, flag or API from memory when the installed one can be read.
