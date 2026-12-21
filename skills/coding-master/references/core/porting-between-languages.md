# Porting Between Languages

Every port carries the same risk: the code compiles in the new language and behaves differently. This file is the semantic map — what looks equivalent and is not — plus the process that catches the differences before a user does.

## The process

```text
1  Freeze the reference      the old code runs, and its tests pass
2  Build the corpus          real inputs + boundaries + hostile inputs
3  Record the golden output  exact bytes, exit codes, error messages
4  Port module by module     pure core -> data -> I/O -> orchestration
5  Diff every step           old vs new on the corpus, automatically
6  Record intended deltas    each behaviour change, written down and justified
```

Step 1 is the one people skip. If the reference does not run in your environment, you cannot distinguish "the port is wrong" from "the reference was already wrong", and you will spend the port chasing a pre-existing bug. Fix or quarantine the reference first.

Step 3 needs a decision about what "identical" means. Choose the strictest comparison the domain allows, and then note where you deliberately loosened it:

- **Byte-identical stdout** — for CLIs, codecs, report generators. `cmp` or `diff` on the raw output.
- **Semantically identical JSON** — for APIs. Compare parsed structures with sorted keys, not text.
- **Identical exit codes and error classes** — for tools that are called by scripts.
- **Identical numeric output to a stated tolerance** — for floating-point work. Say the tolerance: `1e-9 relative`.
- **Identical database rows after the run** — for pipelines. Snapshot and compare.

Do not delete the reference implementation until the differential suite is green, and keep it one release longer than feels necessary — the first production bug after a port is often a behaviour nobody thought to test.

## Choosing what to port first

Port order is a decision about risk, not about file layout.

| Order | What | Why first |
|---|---|---|
| 1 | Pure functions with no I/O | cheapest to diff, no environment, highest signal per hour |
| 2 | Data models and serialisation | every other module's contract depends on them |
| 3 | Validation and parsing of external input | where the boundary cases live, and where the port is most likely wrong |
| 4 | I/O adapters (HTTP, DB, files) | one per external system; replace the idiom wholesale |
| 5 | Orchestration and entry points | last, because it depends on everything above |
| 6 | Concurrency and background work | last, because it is a redesign rather than a translation |

Two anti-patterns in ordering: starting at the entry point (you port the shell and discover the core is wrong), and porting leaf-by-leaf across the whole tree (every file half-migrated, nothing runnable). Depth-first through the dependency graph, one module at a time, keeping the suite green at every step.

For a large codebase, port a vertical slice end to end first — one request, one command, one report — so you learn the target language's idioms on a small surface with a real differential test. The first slice is slow and the tenth is fast; that ratio is the point.

## The semantic traps (this is the part that bites)

| Concept | Looks the same, is not | What to do |
|---|---|---|
| **Integer division** | Python `7//2=3`, `-7//2=-4` (floor); C/Java/Go `-7/2=-3` (trunc); JS `/` is float | port floor vs trunc deliberately; name the helper `floor_div` |
| **Modulo with negatives** | Python `-7%3=2`, C/Java `-7%3=-1` | `rem_euclid` (Rust), `Math.floorMod` (Java), `((a%b)+b)%b` |
| **Integer width** | C `int` is 32-bit, Go `int` is 64 on amd64 and 32 on 386/arm, Java `int` is always 32, JS number is a float64 (exact to 2^53) | choose widths explicitly (`int32`, `int64`, `i64`) |
| **Overflow** | Python big-int never overflows; C is UB; Rust debug panics and release wraps; Java wraps silently | decide: wrap, saturate, or error — and write the test for it |
| **Signedness** | mixing `size_t` and `int` in C converts silently to unsigned, and `-1 > 0` becomes true | cast explicitly; compile with `-Wsign-compare` |
| **Float formatting** | `str(1.0)` is `1.0` in Python, `1` in JS, `1.000000` with `%f`; Python 3.1+ picks the shortest round-trip repr | format explicitly with a fixed representation |
| **Float comparison** | identical source, different rounding from a different libm, or from fused multiply-add | compare with an epsilon, or use exact decimal types for money |
| **Float determinism** | `-ffast-math`, x87 80-bit intermediates, and vectorised reductions all change results | pin the flags; never compare float output byte-for-byte across builds |
| **String length** | bytes (Go `len`), UTF-16 units (JS, Java, C#), code points (Python 3, Rust `chars`), grapheme clusters (Swift, and the only one users see) | use the grapheme-aware API for user-visible text |
| **String indexing** | `s[0]` is a char in C, a byte in Go, a UTF-16 unit in JS/Java, a 1-char string in Python; Rust `&s[..1]` panics on multibyte | iterate characters; never index bytes for text |
| **String immutability** | Python/Java/JS/C#/Go/Rust immutable; C mutable buffers; Ruby/PHP mutable | use a builder for loops |
| **Truthiness** | `0`, `""`, `[]`, `{}` are falsy in Python/JS/PHP/Ruby but not in Go/Java/Rust | make the condition explicit: `if x is not None`, `if len(x) > 0` |
| **Equality** | `==` is structural in Python/Rust-derive/C#-string; identity in Java objects; coercing in JS `==` | use strict or structural comparison deliberately |
| **Null vs absent vs undefined** | Java `null`, JS `undefined` + `null`, Python `None`, Rust `Option`, Go zero value + `nil` | model absence in the type; never use a zero value as "missing" |
| **Map iteration order** | insertion (Python 3.7+, JS `Map`), arbitrary (Go, Java `HashMap`), sorted (`BTreeMap`, `TreeMap`) | sort explicitly if order is observable in output |
| **Hash collision order** | two runs of the same Go program can print a map in different orders | never snapshot output that contains a map dump |
| **Default arguments** | evaluated once at definition (Python) vs per call (Ruby, JS) vs not allowed (Java, Rust) | no mutable defaults anywhere |
| **Closure capture** | by reference (Python late binding, JS `var`, Go before 1.22) vs per-iteration (JS `let`, Go 1.22+) | bind per iteration explicitly |
| **Evaluation order** | left-to-right in most; unspecified for C function arguments | do not depend on it |
| **Scoping** | block scope (C, Java, JS `let`), function scope (JS `var`, Python), hoisting | declare at first use |
| **Exceptions vs errors** | exceptions (Python, Java, C#, JS, Ruby), values (Go, Rust), both (C++), neither (C) | translate the *policy*: which failures are recoverable |
| **Checked exceptions** | Java requires declaring; nothing else does | do not port a Java `throws` habit into a language without it |
| **Finally / defer / Drop** | `finally` runs on normal exit and unwind; Go `defer` runs at function return, LIFO; Rust `Drop` runs on unwind unless aborted | check what runs when the process is killed — nothing does |
| **Generics / templates** | monomorphised (C++, Rust), erased (Java, C#), duck-typed (Python, JS) | re-derive the constraint in the target's idiom |
| **Struct copying** | C/C++/Rust copy by value; Java/Python/C#/Go reference types share | know whether you handed out a copy |
| **Ownership / GC** | Rust moves, C is manual, everything else collects | re-derive lifetimes; do not transliterate `free` |
| **Concurrency** | threads (Java/C++/C), goroutines (Go), async tasks (Python/JS/Rust), actors (Erlang/Elixir), a GIL (CPython) | redesign, do not transliterate |
| **Regex dialect** | backreferences, lookbehind, named groups, and whether `\d` is Unicode-aware all differ | test every pattern against the new engine |
| **Regex performance** | backtracking engines (Python `re`, Java, JS) can go exponential; RE2 (Go, Rust `regex`) cannot | a pattern that was fine in Go can hang in Python |
| **Date/time** | month is 0-based in JS `Date`, 1-based in Java `Calendar`; the default zone is the host's | use a modern date library and ISO 8601 at boundaries |
| **Timezones** | `datetime.now()` is local; `utcnow()` is UTC but naive | store UTC, render local, never store local |
| **Text encoding defaults** | Python `open()` uses locale, Go strings are UTF-8 bytes, Java `FileReader` uses the platform charset | always specify UTF-8 |
| **Sorting stability** | Python and Java `List.sort` stable; `Array.prototype.sort` stable since ES2019; C `qsort` not stable | specify stability if it matters |
| **Sort comparison** | a comparator that returns a bool (Python 2 style) vs an int; JS `sort` coerces to string by default | always pass an explicit numeric comparator in JS |
| **Number parsing** | `"1,5"`, `"1_000"`, `" 42 "`, `"0x10"`, `"+1"` accepted by different parsers | parse with a strict, explicit format |
| **Rounding** | banker's rounding in Python `round()` and C# `Math.Round`; half-up in Java `Math.round` and JS `toFixed` | specify the rule for money, and use integer minor units |
| **Integer parsing overflow** | `int("999999999999999999999")` works in Python, throws in Java, is `NaN`-ish in JS | validate the range before converting |
| **Short-circuit and side effects** | `a() and b()` skips `b()`; the same shape in a language without short-circuit evaluates both | do not put side effects in conditions |
| **Iteration invalidation** | mutating a Python dict while iterating raises; Java throws `ConcurrentModificationException`; JS `Map` tolerates it with surprising order | iterate a copy |

## Concurrency and async: a redesign, not a translation

This deserves its own section because it is the trap that survives every other check. A single-threaded Python script ported to Go by "adding goroutines" is not a port; it is a new concurrent program with the old one's tests.

| Source model | Target model | What breaks |
|---|---|---|
| Python threads under the GIL | Go goroutines | every assumption about atomicity of a multi-step update |
| Python `asyncio` | Go goroutines | back-pressure: an `await` yields, a goroutine does not |
| Go goroutines | Python `asyncio` | any blocking call blocks the whole loop |
| Go goroutines | Java threads | a goroutine is ~2 KB, a platform thread is ~1 MB; 100k of them is not fine |
| Java threads | JS `async` | there are no threads; CPU work must be chunked or moved to a worker |
| Erlang actors | anything | supervision and mailbox semantics have no direct equivalent |
| Callbacks | `async`/`await` | error propagation changes from a callback argument to a rejection |

Rules that hold across all of them:

1. **Write the concurrency contract first.** Which operations are atomic, what the ordering guarantees are, what happens on cancellation and on partial failure. If the source did not state this, you are inventing behaviour — say so in the report.
2. **Port single-threaded, then add concurrency.** A correct single-threaded port plus a concurrency layer is debuggable. A port that arrives concurrent is not.
3. **Never share mutable state across the new primitive without a plan.** Go's race detector (`go test -race`), Rust's `Send`/`Sync`, and TSan for C/C++ will find some of it; nothing finds the logical races.
4. **Check the cancellation model.** Go's `context.Context`, Python's `CancelledError`, Rust's drop-on-cancel, JS's `AbortSignal`. A port that ignores cancellation leaves work running after the client disconnects.
5. **Do not port a lock you do not understand.** A `synchronized` block in Java translated to a mutex in Go is often a channel in disguise, and the channel version is the one that does not deadlock.

## Idiom translation, not syntax translation

A port that keeps the source language's shape is a bad port. Translate the *intent*:

| Source idiom | Port it as |
|---|---|
| Python list comprehension | the target's map/filter/loop — whichever reads best there |
| Java getter/setter class | a record/struct/dataclass, not a class with 20 methods |
| Go `if err != nil` chain | the target's error mechanism (`Result`, exceptions with context) |
| Rust `?` | the target's early return or exception |
| JS callback pyramid | the target's async primitive |
| C macro | a generic function, a const, or nothing |
| Python duck typing | an interface/trait/protocol, declared explicitly |
| Java interface with one implementation | a concrete type, until a second implementation exists |
| Python module-level singleton | the target's dependency injection, or an explicit `Once`/`lazy_static` |
| C `goto cleanup` | `defer`/`finally`/RAII, in that language's form |
| Ruby monkeypatch | a subclass, a wrapper, or a configuration flag |
| PHP array used as a struct and a list | two distinct types |
| Shell pipeline | a function chain, or keep it as a shell script |

Rules: no `get_`/`set_` prefixes in a language with properties; no exceptions-as-control-flow in Go; no `unwrap()` everywhere in Rust because the Python version did not handle errors either; no one-file-per-class in Python; no `Manager`/`Factory`/`Impl` suffixes inherited from a Java hierarchy that does not exist in the target.

The test for a good port: a reviewer fluent in the *target* language should not be able to tell what language it was ported from. If they can, the port is a transliteration and will read as foreign for its whole life.

## Conformance testing across languages

The differential harness is the deliverable, not an afterthought. Build it before the port and keep it afterwards.

```bash
# one corpus, two binaries, exact byte comparison
mkdir -p corpus cases out-old out-new
for f in corpus/*.in; do
  b=$(basename "$f" .in)
  ./old/bin < "$f" > "out-old/$b.out" 2>"out-old/$b.err"; echo $? > "out-old/$b.code"
  ./new/bin < "$f" > "out-new/$b.out" 2>"out-new/$b.err"; echo $? > "out-new/$b.code"
done
diff -r out-old out-new && echo "identical"
```

Where output is not stable (timings, ids, paths, ordering), normalise before diffing rather than loosening the comparison:

```bash
sed -E 's/[0-9a-f]{8}-[0-9a-f-]{27}/UUID/g; s/[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]+Z/TS/g' \
  out-new/case1.out > out-new/case1.norm
```

Build the corpus from four sources, and make the fourth the largest:

1. **Real inputs** from logs, fixtures, or the reference's own test data.
2. **Boundaries**: empty, one element, maximum length, zero, negative, min/max integer, leap day, DST transition, year 2038.
3. **Hostile inputs**: invalid UTF-8, embedded NUL, 10 MB single line, deeply nested JSON, a zip bomb, a date of `0000-00-00`.
4. **Generated inputs** from a property test or fuzzer, run against both implementations. This is where the ports break, because the generator finds the shapes no human wrote down.

For numeric code, compare with a stated tolerance and report the maximum observed deviation. For anything involving money, compare exactly, in minor units, and treat a one-paise difference as a failure.

If the target has a conformance suite of its own (a JSON parser, a regex engine, a date library), run it. Porting to Rust and running the `regex` crate's test corpus against your wrapper is a free, enormous differential test.

## A worked example

A 4,000-line Python data-cleanup CLI, ported to Go for a 30× throughput requirement. Six days, and the deltas are the interesting part.

```text
Day 1  reference frozen: pytest green, 61 tests. Corpus built: 380 real files,
       40 boundary files, 12 hostile files, 5,000 generated by hypothesis.
       Golden output recorded: stdout, stderr, exit code, plus the output CSV.
Day 2  ported the pure core (normalise, validate, dedupe). 31/31 core cases
       identical. One delta found: Python's str.strip() strips Unicode
       whitespace including U+00A0; Go's strings.TrimSpace strips a different
       set. Fixed by using a shared explicit set of characters.
Day 3  ported CSV I/O. Delta: Python's csv module quotes a field containing a
       newline; Go's encoding/csv does too, but Python quotes an empty last
       field differently. Noted, not fixed — the downstream consumer parses
       both. Recorded as an intended delta.
Day 4  ported date parsing. Two deltas: %d/%m/%Y in Python's strptime accepts
       a single-digit day; Go's time.Parse with "02/01/2006" does not. And
       Python's datetime allows year 1, Go's zero time is year 1 but JSON
       marshals it as "0001-01-01T00:00:00Z". Both fixed explicitly.
Day 5  ported the CLI and the exit codes. Found the reference returned 0 on a
       file it skipped with a warning — cloned deliberately for compatibility,
       flagged in the report.
Day 6  full differential run: 5,432 cases, 5,429 identical, 3 intended deltas.
       Throughput 31x on the 2 GB benchmark. Kept the Python version for one
       release as a fallback behind a flag.
```

The three-day lesson: no delta was a syntax problem. All three were semantic — whitespace sets, CSV quoting, date leniency — and all three would have shipped silently without the corpus.

## Things that must be re-verified, never assumed

Ten properties that differ between implementations even when the language looks the same, in the order they cause trouble. Each one gets a test in the corpus; none of them gets an assumption.

1. **Sort order** — collation differs. `sorted()` in Python compares code points; `locale.strxfrm` and Java's `Collator` do not. "A" vs "a" vs "á" vs "Ä" order differently, and non-Latin scripts are worse.
2. **Regex behaviour** — engine differences are real. Go's RE2 has no backreferences or lookbehind; Python's `re` has both; JS `\d` is ASCII-only unless the `u` flag is set with `\p{...}`.
3. **Number formatting and parsing** — grouping separators, decimal commas, negatives in parentheses, trailing zeros, exponent notation, and whether `1.0` prints as `1`.
4. **Date arithmetic** — month ends (`Jan 31 + 1 month`), DST transitions (a day is not always 86,400 seconds), leap years, leap seconds, and the year 2038 for 32-bit time.
5. **Unicode handling** — length, case folding (`"ß".upper()` is `SS` in Python and Java, `ß` in Go's `ToUpper`), normalisation (NFC vs NFD: the same text in two byte sequences), and truncation that splits a surrogate pair or a grapheme cluster.
6. **Float output** — the shortest round-trip representation differs between languages, and even between versions of one language. Python 3.1+ uses the shortest repr; `%.17g` is the portable escape hatch.
7. **Hash and map order** — do not rely on it, and do not snapshot output that contains it.
8. **Error messages** — if anything parses them (a log alert, a test assertion, a client's regex), port the exact text, punctuation included.
9. **Concurrency semantics** — a redesign, not a translation. See the section above.
10. **Performance characteristics** — an O(n) port can be 100× slower if the target's collection has worse constants, or if `s += x` is a copy in the target and a rope in the source. Benchmark the hot path, not the whole program.

## Report shape for a port

```text
Ported       parsing + validation + pricing (3 modules, 1,240 lines)
Verified     412/412 corpus cases identical (stdout, exit code)
Deltas       3 intended: float output now 2dp (was repr), map order sorted,
             error text now includes the field name
Not verified concurrency (single-threaded port), timezone paths (no tz db here)
Open         the old code's off-by-one in pagination was cloned deliberately;
             flagging it rather than silently fixing compatibility
```

Fill every line, and be specific in "Not verified". That line is a promise about what you did not check, and it is what stops the next person assuming coverage that does not exist.

## When to stop porting

A port is not always the right answer, and a port that should not have happened is expensive in a way that is hard to see afterwards.

Stop and reconsider when:

- **The requirement is throughput and the bottleneck is I/O.** Thirty times faster on CPU does nothing if the process waits on a database. Profile the source first.
- **The port is being done to fix a bug.** Fix the bug in the source language, with a test, then port the fixed version. A port that also changes behaviour has two variables and no attribution.
- **The target language's ecosystem lacks the library the source depends on.** You are now porting the library too, and that is a different project with a different estimate.
- **The source has no tests and no corpus.** You cannot verify a port without a reference oracle. Write the characterisation tests first, in the source language, or the port is a rewrite from memory.
- **The delta count is climbing after the first third.** Each delta is a behaviour decision. Twenty deltas means you are designing a new program, and it should be scoped as one.

When the port does proceed, keep the reference runnable for at least one release. The cheapest rollback in a port is a flag that selects the old binary, and the most expensive incident is discovering at 2 a.m. that the new one differs on an input nobody tested.
