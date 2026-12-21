# Static Analysis, Linting and Mechanical Defect Detection

Machines find a large share of defects before a human reads the code. This file is the tool map per ecosystem, the exact invocation, and how to use findings without drowning in noise.

## The four layers

| Layer | Finds | Cost | Run it |
|---|---|---|---|
| Formatter | nothing (style only) | seconds | every save, and in CI as a check |
| Linter | smells, dead code, real bugs (shadowing, unreachable code, mutable default) | seconds | every commit |
| Type checker | null/undefined paths, wrong arguments, missing fields | seconds–minutes | every commit, blocking |
| Deep analyser (SAST / sanitizer / fuzzer) | taint flows, UB, memory errors, crashes | minutes–hours | nightly, plus before release |

Order matters: formatter and linter first (cheap, and noisy if left to rot), type checker as a hard gate, deep analysis on a schedule. A team that runs a fuzzer but has no type checker has optimised the wrong end.

The reason for that order is the ratio of findings to effort. A formatter has zero findings and infinite bike-shedding value; a linter has a few hundred findings, nearly all mechanical; a type checker has dozens, all real; a fuzzer has a handful, all genuine crashes but expensive to reach. Work down the list, never up it.

Two things are not in the four layers and belong elsewhere: tests (`testing-strategy.md`) and runtime observability. Static analysis proves properties of code that runs; it says nothing about code that runs in production with different data.

## Per-ecosystem table

| Ecosystem | Format | Lint | Types | Deep / security | Tests |
|---|---|---|---|---|---|
| Python | `ruff format` (or `black`) | `ruff check`, `flake8`, `pylint` | `mypy`, `pyright` | `bandit -r .`, `semgrep --config auto`, `vulture` | `pytest` (+`hypothesis`) |
| Rust | `rustfmt` | `cargo clippy --all-targets -- -D warnings` | the compiler | `cargo audit`, `cargo deny check`, `miri` (UB), `cargo fuzz` | `cargo test`, `proptest` |
| JS / TS | `prettier` | `eslint` (flat config) | `tsc --noEmit` with `strict` | `npm audit`, `semgrep`, `eslint-plugin-security` | `vitest` / `jest`, `fast-check` |
| Java | `google-java-format` | `checkstyle`, `spotbugs` | `javac -Xlint:all` | `pmd`, `error-prone`, `dependency-check` | JUnit + `jqwik` |
| C | `clang-format` | `clang-tidy` | `-Wall -Wextra -Werror` | ASan/UBSan/TSan, `cppcheck`, `scan-build` | `cmocka` / Unity |
| C++ | `clang-format` | `clang-tidy` | the compiler | ASan/UBSan, `valgrind`, `libFuzzer` | GoogleTest / Catch2 |
| C# / .NET | `dotnet format` | Roslyn analyzers | the compiler + nullable | `dotnet list package --vulnerable`, `security-code-scan` | xUnit + FsCheck |
| Go | `gofmt`, `goimports` | `go vet`, `staticcheck`, `golangci-lint` | the compiler | `govulncheck`, `-race` | `go test -race`, `go fuzz` |
| Kotlin | `ktlint` | `detekt` | the compiler | `dependency-check` | JUnit + kotest |
| Swift | `swift-format` | `swiftlint` | the compiler | ASan, `swift test --sanitize=address` | XCTest |
| Ruby | `rubocop -a` | `rubocop`, `reek` | `sorbet`, `steep` | `brakeman`, `bundler-audit` | RSpec + `rantly` |
| PHP | `php-cs-fixer` | `phpcs` | `phpstan` level 8, `psalm` | `composer audit`, `semgrep` | PHPUnit |
| Scala | `scalafmt` | `scalafix` | the compiler | `sbt dependencyCheck` | ScalaTest + ScalaCheck |
| Shell | `shfmt -w` | `shellcheck -x` | — | manual review | `bats` |
| SQL | `sqlfluff format` | `sqlfluff lint` | — | `EXPLAIN ANALYZE`, `pg_stat_statements` | dbt tests |
| R | `styler` | `lintr` | — | — | `testthat` |
| Dart | `dart format` | `dart analyze` | the compiler | `dart pub outdated` | `flutter test` |
| Elixir | `mix format` | `credo` | `dialyxir` | `mix deps.audit`, `mix hex.audit` | ExUnit + StreamData |
| Haskell | `ormolu` | `hlint` | the compiler | `cabal check` | HUnit / QuickCheck |
| Lua | `stylua` | `luacheck` | — | — | `busted` |
| Zig | `zig fmt` | the compiler | the compiler | `-fsanitize-c` | `zig test` |
| Solidity | `forge fmt` | `slither` | the compiler | `slither`, `echidna` (fuzz) | `forge test` |

If a tool in this table is not installed, say so and use what is available — `grep`-based scanning (`defect-taxonomy.md`) is always available and catches a real share of these classes.

Two rows deserve a note on output shape, because people abandon tools that are working correctly:

- **`shellcheck`** prints `file:line:col: level: message [SC####]` plus a source line and a caret. Each `SC####` has a wiki page (`shellcheck.net/wiki/SC2086`), and the wiki is the fix. `-x` follows sourced files, which is what you want for any non-trivial script.
- **`clang-tidy`** needs `compile_commands.json`. Generate it once with `cmake -DCMAKE_EXPORT_COMPILE_COMMANDS=ON`, then `clang-tidy -p build src/*.cpp --checks='-*,bugprone-*,clang-analyzer-*,performance-*'`. Without the compile database it silently checks nothing useful.

## The universal compiler-warning discipline

Turn warnings into errors and fix them all. Almost every warning is a defect that has not fired yet.

```bash
# C / C++
cc -Wall -Wextra -Wpedantic -Wshadow -Wconversion -Werror ...
# Go
go vet ./... && staticcheck ./...
# Rust
cargo clippy --all-targets -- -D warnings
# TypeScript
tsc --noEmit --strict
# Python
mypy --strict src/          # start per-module, not repo-wide
```

`-Wconversion` and `-Wshadow` are the two flags teams skip and later regret: silent narrowing and a shadowed variable that hides a bug are both extremely hard to see by eye. `-Wconversion` is noisy on legacy C, so add it to new files first and to old ones as they are touched.

`--all-targets` matters for Rust, because `cargo clippy` alone skips tests, benchmarks and examples — and the test code is where the sloppy `.unwrap()` and the `as` casts accumulate.

For TypeScript, `strict` is a package of flags and the two that find real bugs are `strictNullChecks` and `noImplicitAny`. If a codebase cannot adopt `strict` at once, `"strictNullChecks": true` alone is worth more than the rest combined.

## Sanitizers — run the code, not just read it

| Sanitizer | Flag | Catches |
|---|---|---|
| AddressSanitizer | `-fsanitize=address` | use-after-free, buffer overflow, double free, use-after-return |
| UndefinedBehaviorSanitizer | `-fsanitize=undefined` | signed overflow, misaligned access, null deref, invalid shifts |
| ThreadSanitizer | `-fsanitize=thread` | data races (not with ASan at the same time) |
| MemorySanitizer | `-fsanitize=memory` | uninitialised reads |
| LeakSanitizer | `-fsanitize=leak` | leaks at exit |
| Go race detector | `go test -race` | races |
| Rust miri | `cargo +nightly miri test` | UB in unsafe code |

Run the *test suite* under the sanitizer, not just a smoke test. Most sanitizer findings need a code path that tests already exercise.

```bash
# the four commands that find the most, in one line each
cmake -B build -DCMAKE_C_FLAGS="-g -O1 -fsanitize=address,undefined -fno-omit-frame-pointer"
ASAN_OPTIONS=detect_leaks=1:abort_on_error=1 UBSAN_OPTIONS=print_stacktrace=1 ctest --test-dir build
go test -race ./...
cargo +nightly miri test
```

Two practical notes. `-O1` is the right level for a sanitizer build: `-O0` hides some uninitialised-read bugs and `-O2` loses frames. And MemorySanitizer needs every dependency instrumented, including libc — if you cannot build the whole stack, use Valgrind's memcheck instead, which is slower but does not care.

The reason to run the suite and not a smoke test: a use-after-free that requires a specific error path will never fire in a hello-world. The tests are the map of the code that actually runs.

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
# JVM
jazzer: @FuzzTest on the parser method
```

The fuzz target is ten lines and looks like this:

```c
int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
    parse_message(data, size);   // the only requirement: no crash, no leak
    return 0;
}
```

Rules that make fuzzing pay:

- **Fuzz the boundary**: the thing that reads bytes from outside your program. Fuzzing a pure arithmetic function finds nothing.
- **Seed the corpus with real inputs.** A fuzzer starting from a valid message reaches deep states in minutes; one starting from zero bytes spends an hour learning the magic number.
- **Keep every crashing input as a regression test.** `./fuzz crash-<hash>` reproduces it; commit the file and add it to the corpus.
- **Give it a time budget and a schedule**, not an open-ended run. Ten minutes nightly on the parser beats one eight-hour session in March.
- **Check coverage growth.** If the fuzzer stops finding new edges after a minute, the target is too shallow or the corpus is too narrow.

Fuzzing is not only for parsers. Any function with a non-trivial input space benefits: date arithmetic, a tax calculator, a URL router, an image resize, a state machine.

## Using findings without drowning

- **Fix the class, not the instance.** Ten `-Wconversion` hits in one file usually mean one wrong type choice at the top.
- **Never blanket-suppress.** Every suppression gets a reason on the same line: `//nolint:errcheck // closing a read-only file cannot fail meaningfully`.
- **Baseline, then ratchet.** On an old codebase, snapshot current findings and fail CI only on new ones. Nothing gets fixed otherwise.
- **Triage by reachability.** A SAST finding on dead code is noise; the same finding on a request handler is urgent.
- **One source of truth for config.** Linter config committed, versioned, and identical in CI and in the editor. The "works in my editor" linter is worse than none.
- **Don't let the formatter fight the linter.** Configure once; a repo where format and lint disagree produces pure churn diffs.

The suppression syntax differs per tool and each one needs the reason inline, not in a separate ticket:

| Tool | Suppress one line | Suppress one file |
|---|---|---|
| `ruff` | `# noqa: E501` | `# ruff: noqa: E501` at the top |
| `mypy` | `# type: ignore[assignment]` | `[mypy-mod] ignore_errors = True` |
| `eslint` | `// eslint-disable-next-line no-console` | `/* eslint-disable no-console */` |
| `golangci-lint` | `//nolint:errcheck // reason` | `//nolint:errcheck` above `package` |
| `clippy` | `#[allow(clippy::needless_range_loop)]` | `#![allow(...)]` in `lib.rs` |
| `clang-tidy` | `// NOLINT(bugprone-x)` | `// NOLINTBEGIN` / `// NOLINTEND` |
| `bandit` | `# nosec B101` | `skips: [B101]` in the config |

Bare suppressions with no reason are the thing to reject in review. `# noqa` alone tells the next reader nothing, and in a year nobody knows whether it is still needed.

The ratchet, concretely:

```bash
# golangci-lint: only report findings introduced since the merge base
golangci-lint run --new-from-rev="$(git merge-base HEAD origin/main)"
# ruff: same idea, against the whole baseline
ruff check --diff
# eslint: fail only on errors, keep warnings visible but non-blocking
eslint . --max-warnings=0
```

`--max-warnings=0` is the useful setting, because it converts a warning backlog into a build failure that grows every time someone adds a new one. Teams that set it at zero from day one never accumulate the backlog.

## Wiring it into CI

The whole stack is about twenty lines of workflow, and it fails in a fixed order so the cheapest signal comes first.

```yaml
# .github/workflows/lint.yml
name: lint
on: [push, pull_request]
jobs:
  static:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v4
      - run: ruff format --check .
      - run: ruff check --output-format=github .
      - run: mypy src/
      - run: bandit -r src -q --severity-level medium
      - run: semgrep ci --config auto --sarif --output semgrep.sarif
      - uses: github/codeql-action/upload-sarif@v3
        if: always()
        with:
          sarif_file: semgrep.sarif
```

Four details that separate a CI job people keep from one they disable:

1. **`--output-format` matters.** `github` (GitHub Actions), `gitlab`, `junit` and `sarif` all exist for most tools. Annotations on the diff are read; a 4,000-line log is not.
2. **`if: always()` on the upload.** Otherwise a failing scan never uploads its SARIF, and the results page stays empty exactly when you need it.
3. **Pin the tool version.** A linter upgrade that adds rules turns a green build red on a day nobody changed code. Pin it, upgrade deliberately, fix the delta in one commit.
4. **Cache the analysis.** `mypy` with `--cache-dir`, `tsc` with `--incremental`, `clang-tidy` with a build cache. A two-minute job runs on every push; an eight-minute one gets skipped.

For a monorepo or a slow job, split by path: run `eslint` only on changed packages (`git diff --name-only origin/main... | grep -E '\.(ts|tsx)$'`), and keep a nightly full run so nothing rots in the untouched corners.

## What static analysis cannot see

It cannot see: wrong business logic, a misnamed field that is still valid, a race that needs three specific threads, a contract mismatch with a remote service, a migration that drops a column, a timezone assumption, or a test that asserts nothing. Those need the reading in `defect-taxonomy.md` and the runtime work in `debugging-playbook.md`.

The list is worth being concrete about, because "static analysis found nothing" is routinely reported as "the code is clean":

| Blind spot | Why the tool misses it | What catches it |
|---|---|---|
| Wrong-but-valid logic | `if (a > b)` where `>=` was meant type-checks | a test at the boundary |
| Semantic contract drift | the remote API changed a field's meaning, not its type | a contract test, or a schema in CI |
| Ordering and timing | both paths are individually correct | a concurrency test, a trace |
| Resource exhaustion | the loop is finite, just 10⁶ iterations too long | a load test, a profile |
| Data-dependent crashes | the tool never runs the code | fuzzing, sanitizers |
| Migration and deploy risk | the code is correct, the sequence is not | a staging run, a rollback drill |
| Authorisation | `check_permission(user)` is called and ignored | reading, and a test that asserts a 403 |
| A test that asserts nothing | `assert result is not None` passes for the wrong value | mutation testing |

That last row is the reason mutation testing exists. `mutmut`, `cosmic-ray` (Python), `cargo-mutants` (Rust), `pitest` (Java), `Stryker` (JS/TS) and `go-mutesting` all flip a condition or delete a line and check that some test fails. A surviving mutant is a line no test constrains — the cheapest available measure of whether a suite is real. Run it on one module, not the repo; the runtime is the cost.

## A worked example

A Python service, 180 files, no analysis at all, six weeks to a ratcheted green build.

```text
Week 1  ruff format --check .      -> 180 files would be reformatted
        One commit, format only, no logic changes. Nothing else in that commit,
        so the blame is not polluted and the review is skimmable.
Week 2  ruff check .               -> 2,140 findings
        Autofix: 1,690 (imports, f-strings, unused names). Remaining 450 triaged
        by rule: 61 real (bare except, mutable default, shadowed builtin),
        389 style. Style rules added to the ignore list with a comment each.
Week 3  mypy src/ (no --strict)    -> 96 errors
        71 missing annotations, 25 real (Optional not handled, wrong return type).
        Fixed the 25, added annotations to the 3 modules with the most traffic.
Week 4  mypy --strict src/core/    -> 34 errors, all annotation gaps in the core
        only. Fixed. --strict now on core/ and nowhere else.
Week 5  bandit -r src              -> 4 medium: 3 subprocess with shell=True,
        1 hardcoded password in a test fixture. Fixed all 4.
Week 6  Ratchet: --max-warnings=0 on ruff, mypy blocking, bandit blocking on
        medium+. Nightly: semgrep + hypothesis on the parser module.
        CI time: 74 s cold, 31 s warm.
```

The single most valuable finding was the 25 `mypy` errors, and the least valuable was the 389 style rules nobody had configured. The 61 lint findings included three bare `except:` blocks around a payment call, which is the class of defect the whole exercise is for.

## What to record

A note that keeps the analysis stack honest over time:

```text
Tools       ruff 0.8.x, mypy 1.13, bandit 1.7, semgrep 1.9x, shellcheck 0.10
Gates       ruff --max-warnings=0 (blocking), mypy src/ (blocking),
            bandit medium+ (blocking), semgrep (nightly, non-blocking)
Baseline    ruff: 0 findings. mypy: 0 in src/. bandit: 0 at medium+.
            Suppressions: 14, all with an inline reason
Not covered no runtime analysis in CI; no fuzzing on the CSV importer yet;
            src/legacy/ excluded from mypy (43 modules, no annotations)
Next        miri-equivalent not applicable; add hypothesis on the importer
```

The "not covered" line is what stops the next person believing the build proves more than it does.

## When to stop

Static analysis has a natural stopping point for every codebase, and it is earlier than most tool documentation implies.

Stop when:

- **The blocking gates are at zero and the ratchet holds.** Adding a fifth analyser to a codebase that has not fixed the first four is motion, not progress.
- **The remaining findings are all false positives.** That is a signal to change the rule set or the tool, not to add suppressions. A rule that is 80% wrong should be off.
- **The finding needs a redesign.** A taint flow from an HTTP handler to `exec` is not a lint fix; it is an architecture change. File it as such.
- **The tool's runtime is blocking the team.** A 40-minute scan that everyone skips is worse than a 3-minute one they run. Move the slow tier to nightly.
- **The analysis cannot see the code that matters.** Generated code, a vendored dependency, a DSL, or a language the tool does not parse. Say so, and cover it by reading or by tests.

And the rule that keeps the whole thing credible: **a suppression is a decision, and it needs a reason and an owner.** When the reason is gone, the suppression goes too, or it becomes permanent archaeology.
