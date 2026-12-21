# Porting Between Languages

Every port carries the same risk: the code compiles in the new language and behaves differently. This file is the semantic map — what looks equivalent and is not — plus the porting process that catches the differences.

## The process

```
1  Freeze the reference      the old code runs, and its tests pass
2  Build the corpus          real inputs + boundaries + hostile inputs
3  Record the golden output  exact bytes, exit codes, error messages
4  Port module by module     pure core → data → I/O → orchestration
5  Diff every step           old vs new on the corpus, automatically
6  Record intended deltas    each behaviour change, written down and justified
```

Do not delete the reference implementation until the differential suite is green. Details in `cloning-and-studying-codebase.md`.

## The semantic traps (this is the part that bites)

| Concept | Looks the same, is not | What to do |
|---|---|---|
| **Integer division** | Python `7//2=3`, `-7//2=-4` (floor); C/Java/Go `-7/2=-3` (trunc); JS `/` is float | port floor vs trunc deliberately |
| **Modulo with negatives** | Python `-7%3=2`, C/Java `-7%3=-1` | use `rem_euclid`/`Math.floorMod`/`((a%b)+b)%b` |
| **Integer width** | C `int` is 32-bit, Go `int` is 64 on amd64/32 on 386, Java `int` is always 32, JS number is a float64 (safe to 2^53) | choose widths explicitly (`int32`, `int64`, `i64`) |
| **Overflow** | Python big-int never overflows; C/Rust-debug panic; Java wraps silently | decide: wrap, saturate, or error |
| **Signedness** | mixing `size_t` and `int` in C converts silently to unsigned | cast explicitly, compile with `-Wsign-compare` |
| **Float formatting** | `str(1.0)` is `1.0` in Python, `1` in JS, `1.000000` with `%f` | format explicitly with a fixed representation |
| **Float comparison** | identical code, different rounding from different libm | compare with an epsilon |
| **String length** | bytes (Go `len`), UTF-16 units (JS, Java, C#), code points (Python 3, Rust `chars`), grapheme clusters (Swift) | use the grapheme-aware API for user-visible text |
| **String indexing** | `s[0]` is a char in C, a byte in Go, a code unit in JS/Java, a 1-char string in Python/Rust `&s[..1]` panics on multibyte | iterate characters, never index bytes for text |
| **String immutability** | Python/Java/JS/C#/Go/Rust immutable; C mutable buffers; Ruby/PHP mutable | use a builder for loops |
| **Truthiness** | `0`, `""`, `[]`, `{}` are falsy in Python/JS/PHP/Ruby but not in Go/Java/Rust | make the condition explicit: `if x is not None`, `if len(x) > 0` |
| **Equality** | `==` is structural in Python/Rust-derive/C#-string; identity in Java objects; coercing in JS `==` | use strict/structural comparison deliberately |
| **Null vs absent vs undefined** | Java `null`, JS `undefined` + `null`, Python `None`, Rust `Option`, Go zero value + `nil` | model absence in the type; never use a zero value as "missing" |
| **Map iteration order** | insertion (Python 3.7+, JS Map), arbitrary (Go, Java HashMap, Ruby <1.9), sorted (BTreeMap, Java TreeMap) | sort explicitly if order is observable |
| **Default arguments** | evaluated once (Python) vs per call (Ruby, JS) vs not allowed (Java, Rust) | no mutable defaults anywhere |
| **Closure capture** | by reference (Python late binding, JS `var`, Go pre-1.22 loop var) vs by value (`let`, Go 1.22+) | bind per iteration explicitly |
| **Evaluation order** | left-to-right in most, unspecified in C for function arguments | do not depend on it |
| **Scoping** | block scope (C, Java, JS `let`), function scope (JS `var`, Python), hoisting | declare at first use |
| **Exceptions vs errors** | exceptions (Python, Java, C#, JS, Ruby), values (Go, Rust), both (C++/C) | translate the *policy*: which failures are recoverable |
| **Checked exceptions** | Java requires declaring; nothing else does | do not port a Java `throws` habit into a language without it |
| **Generics / templates** | monomorphised (C++, Rust), erased (Java, C#), duck-typed (Python, JS) | re-derive the constraint in the target's idiom |
| **Struct copying** | C/C++/Rust copy by value; Java/Python/C#/Go(reference types) share | know whether you handed out a copy |
| **Ownership / GC** | Rust moves, C manual, everything else GC | re-derive lifetimes; do not transliterate `free` |
| **Concurrency** | threads (Java/C++/C), goroutines (Go), async tasks (Python/JS/Rust), actors (Erlang/Elixir), GIL (Python) | redesign, do not transliterate; the target's model is different |
| **Regex dialect** | backreferences, lookbehind, named groups, `\d` unicode-ness differ | test every pattern against the new engine |
| **Date/time** | month is 0-based in JS `Date`, 1-based in Java `Calendar`, and the default zone is the host's | use a modern date library and ISO 8601 at boundaries |
| **Text encoding defaults** | Python `open()` uses locale, Go strings are UTF-8 bytes, Java `FileReader` uses the platform charset | always specify UTF-8 |
| **Sorting stability** | Python/Java(Objects.sort) stable, `Array.prototype.sort` stable in modern JS, C `qsort` not stable | specify stability if it matters |
| **Number parsing** | `"1,5"`, `"1_000"`, `" 42 "`, `"0x10"` accepted by different parsers | parse with a strict, explicit format |
| **Rounding** | banker's rounding in Python `round()` and C# `Math.Round`, half-up elsewhere | specify the rule for money |

## Idiom translation, not syntax translation

A port that keeps the source language's shape is a bad port. Translate the *intent*:

| Source idiom | Port it as |
|---|---|
| Python list comprehension | the target's map/filter/loop — whichever reads best there |
| Java getter/setter class | a record/struct/dataclass, not a class with 20 methods |
| Go `if err != nil` chain | the target's error mechanism (`Result`, exceptions with context) |
| Rust `?` | the target's early-return or exception |
| JS callback pyramid | the target's async primitive |
| C macro | a generic function, a const, or nothing |
| Python duck typing | an interface/trait/protocol, explicitly |
| Java interface with one implementation | a concrete type, until a second implementation exists |

Rules: no `get_`/`set_` prefixes in a language with properties; no exceptions-as-control-flow in Go; no `unwrap()` everywhere in Rust because the Python version did not handle errors either; no one-file-per-class in Python.

## Things that must be re-verified, never assumed

1. **Sort order** — collation and stability differ.
2. **Regex behaviour** — engine differences are real.
3. **Number formatting and parsing** — grouping, decimals, negatives in parentheses.
4. **Date arithmetic** — month ends, DST, leap years.
5. **Unicode handling** — length, case folding, normalisation, truncation.
6. **Float output** — the shortest round-trip representation differs.
7. **Hash and map order** — do not rely on it.
8. **Error messages** — if anything parses them, port the exact text.
9. **Concurrency semantics** — a redesign, not a translation.
10. **Performance characteristics** — an O(n) port can be 100× slower if the target's collection is different.

## Report shape for a port

```
Ported      parsing + validation + pricing (3 modules, 1,240 lines)
Verified    412/412 corpus cases identical (stdout, exit code)
Deltas      3 intended: float output now 2dp (was repr), map order sorted,
            error text now includes the field name
Not verified  concurrency (single-threaded port), timezone paths (no tz db here)
Open         the old code's off-by-one in pagination was cloned deliberately;
            flagging it rather than silently fixing compatibility
```
