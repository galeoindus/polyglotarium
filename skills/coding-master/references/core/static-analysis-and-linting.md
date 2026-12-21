# Static Analysis, Linting and Mechanical Defect Detection

Machines find a large share of defects before a human reads the code. This file is the tool map per ecosystem, what to turn on, and how to use findings without drowning in noise.

## The four layers

| Layer | Finds | Cost | Run it |
|---|---|---|---|
| Formatter | nothing (style only) | seconds | every save, and in CI as a check |
| Linter | smells, dead code, real bugs (shadowing, unreachable, mutable default) | seconds | every commit |
| Type checker | null/undefined paths, wrong arguments, missing fields | seconds–minutes | every commit, blocking |
| Deep analyser (SAST / sanitizer / fuzzer) | taint flows, UB, memory errors, crashes | minutes–hours | nightly, plus before release |

Order matters: formatter and linter first (cheap, noisy if left to rot), type checker as a hard gate, deep analysis on a schedule. A team that runs a fuzzer but has no type checker has optimised the wrong end.

## Per-ecosystem table

| Ecosystem | Format | Lint | Types | Deep / security | Tests |
|---|---|---|---|---|---|
| Python | `black`/`ruff format` | `ruff`, `flake8`, `pylint` | `mypy`, `pyright` | `bandit`, `semgrep`, `py-spy` for runtime | `pytest` (+`hypothesis`) |
| Rust | `rustfmt` | `clippy -D warnings` | compiler | `cargo audit`, `cargo deny`, `miri` (UB), `cargo fuzz` | `cargo test`, `proptest` |
| JS/TS | `prettier` | `eslint` | `tsc --noEmit` (with `strict`) | `npm audit`, `semgrep`, `eslint-plugin-security` | `vitest`/`jest`, `fast-check` |
| Java | `google-java-format` | `checkstyle`, `spotbugs` | javac `-Xlint:all` | `pmd`, `error-prone`, `dependency-check` | JUnit + `jqwik` |
| C | `clang-format` | `clang-tidy` | compiler warnings (`-Wall -Wextra -Werror`) | ASan/UBSan/TSan, `cppcheck`, `scan-build` | `cmocka`/Unity |
| C++ | `clang-format` | `clang-tidy` | compiler | ASan/UBSan, `valgrind`, `libFuzzer` | GoogleTest/Catch2 |
| C#/.NET | `dotnet format` | Roslyn analyzers | compiler + nullable | `dotnet list package --vulnerable`, `security-code-scan` | xUnit + FsCheck |
| Go | `gofmt` | `go vet`, `staticcheck`, `golangci-lint` | compiler | `govulncheck`, `-race` | `go test -race`, `go fuzz` |
| Kotlin | `ktlint` | `detekt` | compiler | `dependency-check` | JUnit + kotest |
| Swift | `swift-format` | `swiftlint` | compiler | ASan, `swift test --sanitize=address` | XCTest |
| Ruby | `rubocop -a` | `rubocop`, `reek` | `sorbet`, `steep` | `brakeman`, `bundler-audit` | RSpec + `rantly` |
| PHP | `php-cs-fixer` | `phpcs`, `phpstan`/`psalm` | `phpstan` level 8 | `composer audit`, `semgrep` | PHPUnit |
| Scala | `scalafmt` | `scalafix` | compiler | `sbt dependencyCheck` | ScalaTest + ScalaCheck |
| Shell | `shfmt` | `shellcheck` | — | manual review | `bats` |
| SQL | `sqlfluff format` | `sqlfluff lint` | — | `EXPLAIN ANALYZE`, `pg_stat_statements` | dbt tests |
| R | `styler` | `lintr` | — | — | `testthat` |
| Dart | `dart format` | `dart analyze` | compiler | `dart pub outdated` | `flutter test` |
| Elixir | `mix format` | `credo` | `dialyxir` | `mix deps.audit`, `mix hex.audit` | ExUnit + StreamData |
| Haskell | `ormolu` | `hlint` | compiler | `cabal check` | HUnit/QuickCheck |
| Lua | `stylua` | `luacheck` | — | — | `busted` |
| Zig | `zig fmt` | compiler | compiler | `-fsanitize-c` | `zig test` |
| Solidity | `forge fmt` | `slither` | compiler | `slither`, `echidna` (fuzz) | `forge test` |

If a tool in this table is not installed, say so and use what is available — `grep`-based scanning (`defect-taxonomy.md`) is always available and catches a real share of these classes.

## The universal compiler-warning discipline

Turn warnings into errors and fix them all. Almost every warning is a defect that has not fired yet.

```bash
# C / C++
cc -Wall -Wextra -Wpedantic -Wshadow -Wconversion -Werror ...
# Go
go vet ./... && staticcheck ./...
# Rust
RUSTFLAGS="-D warnings" cargo clippy --all-targets
# TypeScript
tsc --noEmit --strict
# Python
mypy --strict src/  (start per-module, not repo-wide)
```

`-Wconversion` and `-Wshadow` are the two flags teams skip and later regret: silent narrowing and a shadowed variable that hides a bug are both extremely hard to see by eye.

## Sanitizers — run the code, not just read it

| Sanitizer | Flag | Catches |
|---|---|---|
| AddressSanitizer | `-fsanitize=address` | use-after-free, buffer overflow, double free |
| UndefinedBehaviorSanitizer | `-fsanitize=undefined` | signed overflow, misaligned access, null deref |
| ThreadSanitizer | `-fsanitize=thread` | data races (not with ASan at the same time) |
| MemorySanitizer | `-fsanitize=memory` | uninitialised reads |
| LeakSanitizer | `-fsanitize=leak` | leaks at exit |
| Go race detector | `go test -race` | races |
| Rust miri | `cargo +nightly miri test` | UB in unsafe code |

Run the *test suite* under the sanitizer, not just a smoke test. Most sanitizer findings need a code path that tests already exercise.

## Fuzzing — the highest-yield tool nobody runs

Feed random input to a parser, a decoder, a protocol handler or an input validator and let the sanitizer catch the crash. Ten minutes of fuzzing on a hand-written parser finds more than a day of reading.

```bash
# C/C++: libFuzzer
clang -g -O1 -fsanitize=fuzzer,address fuzz_target.c -o fuzz && ./fuzz corpus/
# Rust
cargo fuzz run target_name
# Go
go test -fuzz=FuzzParse -fuzztime=60s
# Python
hypothesis: @given(st.text()) on the parse function
```

Fuzz the boundary: the thing that reads bytes from outside your program. Then keep the crashing input as a regression test.

## Using findings without drowning

- **Fix the class, not the instance.** Ten `-Wconversion` hits in one file usually mean one wrong type choice at the top.
- **Never blanket-suppress.** Every suppression gets a reason on the same line: `//nolint:errcheck // closing a read-only file cannot fail meaningfully`.
- **Baseline, then ratchet.** On an old codebase, snapshot current findings and fail CI only on new ones. Nothing gets fixed otherwise.
- **Triage by reachability.** A SAST finding on dead code is noise; the same finding on a request handler is urgent.
- **One source of truth for config.** Linter config committed, versioned, and identical in CI and in the editor. The "works in my editor" linter is worse than none.
- **Don't let the formatter fight the linter.** Configure once; a repo where format and lint disagree produces pure churn diffs.

## What static analysis cannot see

It cannot see: wrong business logic, a misnamed field that is still valid, a race that needs three specific threads, a contract mismatch with a remote service, a migration that drops a column, a timezone assumption, or a test that asserts nothing. Those need the reading in `defect-taxonomy.md` and the runtime work in `debugging-playbook.md`.
