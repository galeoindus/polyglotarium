# Nim

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm (procedural, OO, functional, generic, macro); statically typed with inference; identifiers are case- and underscore-insensitive |
| Runtime or VM | No VM: transpiles to C, C++, Objective-C or JavaScript; ARC/ORC reference counting, no tracing GC by default |
| Package and build tool | `nim` compiler plus `nimble` (`*.nimble` manifest); `config.nims` / `nim.cfg` hold build config |
| Test runner | `nimble test` over `tests/`, `std/unittest` for in-file suites; `testament` for the standard library |
| Linter | no separate linter: compiler warnings plus `nim check`; `--styleCheck:error` enforces naming |
| Formatter | `nimpretty` |
| Debugger | `gdb` or `lldb` with `--debugger:native`; the `nim-gdb` wrapper teaches gdb Nim types |
| Profiler | `--profiler:on --stackTrace:on` (nimprof), or `perf` / VTune on the generated C |

## Snapshot

Nim is a statically typed, compiled language with Python-like syntax and a macro system: `proc`/`func`/`template`/`macro`, uniform call syntax, and a type system with generics, `distinct` types, subranges and discriminated unions. It does not have its own backend — it emits C, C++ or JavaScript and calls the system C compiler, which is why `--passC`/`--passL` matter and why C interop is a pragma (`{.importc.}`) rather than a binding layer. Memory management is deterministic reference counting: ORC (ARC plus a cycle collector) is the default since 2.0, `--mm:arc` drops the cycle collector, `--mm:yrc` (2.4) handles cycles shared across threads, and `--mm:refc` restores the old tracing GC. Threads are enabled by default since 2.0 with a shared heap and `std/isolation` to move data safely; `asyncdispatch` is a separate single-threaded event loop, and parallel work goes through `std/tasks` or the `taskpools`/`malebolgia` packages. Errors are exceptions with a checked `{.raises.}` effect, while defects (index, overflow, nil) are programming bugs that must never be relied on as catchable — whether one surfaces as a catchable `Defect` exception or a fatal panic depends on `--panics`. It is used for CLIs, embedded and systems work, game servers, and web services (Jester, Prologue), with a real niche in producing small binaries with C-level speed from high-level code.

## Project structure

```
<name>.nimble              manifest: version, requires, and the tasks (test, docs, release)
config.nims                project build config in NimScript: flags, paths, defines
src/<name>.nim             library root: re-exports the public API
src/<name>/<module>.nim    implementation modules, one concern each
tests/t<module>.nim        test files; the `t` prefix is the convention `nimble test` uses
tests/config.nims          test-only flags: checks on, stack traces on, hints off
examples/                  runnable samples that double as smoke tests
docs/                      output of `nim doc`, not hand-written
bin/                       build output when you pass `--outdir:bin`
nimcache/                  generated C, headers and objects; never commit
```

Beginners put every module in the repository root and import siblings by relative path (`import ./foo`), which breaks as soon as the code is imported as a package — use `import <name>/foo` and let `--path` resolve it. The second mistake is tests outside `tests/` with no `test` task in the `.nimble`, so `nimble test` silently passes while testing nothing. The third is committing `nimcache/`, which is machine-specific generated C and inflates every diff.

## Toolchain

```bash
# create
nimble init mypkg           # creates mypkg.nimble, src/, tests/
nim --version
nimble --version

# dependencies
nimble install jester
nimble install -d           # install the dependencies listed in the .nimble
nimble develop              # link a local checkout instead of a published version
nimble dump                 # resolved name, version and requires

# build and run
nim c src/myapp.nim                     # debug build, every runtime check on
nim c -r src/myapp.nim -- --flag        # compile and run, passing program arguments
nim r src/myapp.nim                     # same thing, shorter
nim c -d:release --opt:speed -o:bin/myapp src/myapp.nim
nim c -d:danger --opt:speed -o:bin/myapp src/myapp.nim     # no runtime checks at all
nim c --mm:arc -d:useMalloc -o:bin/myapp src/myapp.nim
nim c --ic:on -o:bin/myapp src/myapp.nim                   # parallel incremental build (2.4+)
nimble build && nimble run

# test
nimble test                          # runs the package's test task over tests/
nim c -r tests/tparse.nim            # a single test file with all checks on
nim c -r --mm:arc tests/tparse.nim   # the same tests under a different memory model

# format, lint, type-check
nim check src/myapp.nim              # type check only, no C generated
nimpretty src/myapp.nim              # format in place
nimpretty --maxLineLen:100 src/myapp.nim
nim c --styleCheck:error --hints:off src/myapp.nim

# package and ship
nimble install                       # install the package into the local nimble dir
nim c --app:lib --noMain --header -d:release src/mylib.nim   # C-callable shared library
nim c --os:linux --cpu:amd64 -d:release src/myapp.nim        # cross-compile via the C toolchain
nim doc --project --outdir:docs src/myapp.nim

# debug and profile
nim c --debugger:native --stackTrace:on --lineTrace:on src/myapp.nim && gdb ./src/myapp
nim c --profiler:on --stackTrace:on -d:release src/myapp.nim
nim c --panics:off src/myapp.nim     # turn Defects into catchable exceptions for diagnosis
nim c --expandMacro:myMacro src/myapp.nim    # print what a macro generated
nim secret                           # REPL for experiments
```

## Idioms that matter

- Default to `let`, use `var` only where reassignment is the point, and `const` for compile-time values. Nim's type inference makes `let` cheap to write, and immutability removes a whole class of aliasing bugs.
- `func` when there are no side effects, `proc` otherwise. Under `--experimental:strictFuncs` the compiler enforces it, which is the cheapest way to keep a codebase's core testable.
- One canonical spelling per identifier: `fooBar`, `foo_bar` and `foobar` are the same symbol, and the compiler rejects two declarations that differ only that way. Pick camelCase or snake_case and let `--styleCheck:error` police it.
- Choose `object` by default and `ref object` only when you need identity, sharing or a recursive type. Value objects are stack-allocated, copied deterministically, and have no nil state to defend against.
- Model absence with `Option[T]` from `std/options`, not a nil `ref` or a sentinel value. `get`, `isSome`, `?` and `map` then force you to handle the empty case at the type level.
- Declare effects: `{.raises: [].}` on anything that must not throw, `{.push raises: [].}` at module top to apply it wholesale, and name the actual exception set elsewhere. Generic code that says `raises: []` cannot call anything that raises, and the error message will tell you exactly which call.
- Use `distinct` for ids, units and money: `type UserId = distinct int64`. It costs nothing at runtime and makes `orderId = userId` a compile error instead of a production incident.
- Use `template` before `macro`. Templates are hygienic, expand to AST and cost nothing at compile time; macros are for generating declarations, and they are where build times and error messages go to die.
- Pass `openArray[T]` to read-only parameters instead of `seq[T]`: no copy, and it accepts arrays, seqs and slices. Use `sink T` for parameters you will consume.
- Iterate with `for x in items(s)`, `for i, x in pairs(s)`, `for x in mitems(s)` when you need to mutate. Index loops with `s[i]` are the main source of `IndexDefect`.
- Reserve capacity instead of growing: `newSeqOfCap[T](n)` then `add`, and `result.setLen(n)` before a fill loop. Reallocation inside a loop is the single most common Nim performance defect.
- `defer:` for cleanup, `defer: close(f)` placed immediately after the open. Nim has no `finally` culture and destructors only fire for owned values, so `defer` is what guarantees the file handle.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Nil dereference on a `ref object` | `SIGSEGV` or `NilAccessDefect` at the first field access | check for nil at the boundary, or use a value `object` / `Option[T]` |
| Reading the wrong branch of a case object | `FieldDefect` in checked builds, garbage in release | `case` on the discriminator before touching fields; avoid `else` branches that bypass it |
| Index out of range | `IndexDefect`, or memory corruption with checks off | iterate with `for`, or guard with `s.len`; never index with untrusted input |
| Silent integer overflow | wrong totals in `-d:release`, `OverflowDefect` in debug | `--overflowChecks:on` in tests, `int64`/`BiggestInt` for money, explicit `+%` where wrap is intended |
| Style-insensitive name collision | `redefinition of 'x'` for two names that look different | one spelling convention; `--styleCheck:error` in CI |
| `result` shadowing | the proc returns the wrong value, or a local hides the result | `result` is implicit; assign it deliberately and never declare a local with that name |
| Exception escaping a `raises: []` boundary | compile error, or a runtime crash where callers assumed none | propagate the real effect set, or `catch` and convert at the boundary |
| Catching a `Defect` | the `except` does not fire, or the process aborts | a bare `except:` no longer catches `Defect`; do not catch defects at all — validate the input instead |
| Dangling `cstring` | garbage at the C boundary, or a crash under load | keep the `string` alive for the call's lifetime; convert with `cstring(s)` only for immediate use |
| `addr s[i]` invalidated by growth | use-after-free after `add`/`setLen` | re-take the pointer after mutation; 2.4's `readRawData`/`beginStore` API exists for this |
| Copying a `seq` per iteration | high memory traffic, GC/RC churn in a hot loop | iterate by index or with `mitems`, pass `openArray`, use `sink` |
| Shared `ref` mutated from threads | intermittent corruption under `--threads:on` | `--mm:atomicArc` or `--mm:yrc`, locks, or `std/isolation` to move ownership |
| Blocking call inside `asyncdispatch` | the whole event loop stalls, timeouts everywhere | `await` an async client, or move the blocking work to a thread pool |
| Module import cycle | declarations from the other module are invisible | break the cycle with a third module, or `{.cyclic.}` imports (2.4) |
| Global mutable state per thread | values leak between threads, or vanish | `var` globals need `{.threadvar.}` or explicit synchronisation |
| `parseInt` on user input | uncaught `ValueError` takes the process down | wrap in `try/except ValueError`, or use `parseInt` with a default |
| Unused `--gc:` era flags | build warnings, wrong memory model assumed | use `--mm:arc` / `--mm:orc`; `--gc` was renamed in 2.0 |
| Release build never exercised | checks pass in debug, wrap or corrupt in release | run the test suite once with `-d:release` and once with `-d:danger` |

## Debugging

Attach with `nim c --debugger:native --stackTrace:on --lineTrace:on src/myapp.nim`, then `gdb ./src/myapp` (or `nim-gdb`, which adds Nim type printers). In gdb, `break myapp.nim:42`, `run`, `bt`, `frame 2`, `p myvar`, `info locals` behave as on C; because Nim compiles to C, frame names are mangled unless you use `nim-gdb` or `--listFullPaths`. `nim c --expandMacro:name` and `--expandArc:procname` print what a macro or a destructor-instrumented proc expanded to, which is often the only way to understand generated code.

A Nim traceback reads `Error: unhandled exception: <message> [DefectName]` followed by `Traceback (most recent call last):` and then one line per frame as `file.nim(line) procName`, where the innermost frame is the last line. The bracketed name is the classification: `IndexDefect`, `OverflowDefect`, `NilAccessDefect`, `FieldDefect`, `RangeDefect`, `DivByZeroDefect`. `SIGSEGV: Illegal storage access. (Attempt to read from nil?)` with no Nim frames means the crash happened inside C — usually a bad `cstring`, a stale `ptr`, or a `ref` freed by a cycle collector that thought it was unreachable.

- `nim check src/myapp.nim` type-checks without invoking the C compiler, so effect and type errors come back in a second instead of a full build.
- `--panics:off` keeps defects as catchable exceptions, so you can log the state before dying; `--panics:on` makes them fatal panics and buys smaller, faster code. Decide deliberately and run the tests in both modes.
- `--verbosity:3` prints the exact C compiler command line; the fix for "works here, fails in CI" is usually a `--passC` flag that the C toolchain does not accept.
- `--nimcache:/tmp/nimcache-mine` plus reading the generated `.c` file answers questions about ownership, destructor placement and stack usage.
- `echo` and `debugEcho` for instrumentation, `assert` for invariants that must hold in debug builds, `doAssert` for ones that must hold in release too.
- `nim c --profiler:on --stackTrace:on` instruments every proc for call counts; use it to find the hot path before reaching for `perf`.
- `valgrind ./src/myapp` on a debug build catches the use-after-free that ORC's cycle collector can mask in tests.
- Run the failing test under `--mm:arc` and `--mm:orc`: a bug that only appears under one of them is a lifetime or cycle problem, not a logic problem.

Three tells that identify the usual culprit:

- A `SIGSEGV` whose backtrace has no Nim frames at all, or sits inside a `=destroy`/`=copy` hook, is a lifetime bug: a `ref` shared across threads without atomic ARC, a `cstring` outliving its `string`, or a pointer taken before a `seq` grew.
- A `Defect` traceback whose last Nim frame is your line but whose message is about an index or overflow means the value was wrong before that line — look for the missing `len` check or the arithmetic that came from an untrusted field, not at the failing expression.
- A hang with no CPU use, in a program using `asyncdispatch`, is a blocking call inside the event loop: the tell is that every log line stops at the same `await`, and `--threads:on` code runs fine.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `type mismatch: got <int, string> but expected one of: ...` | no overload matches the argument types | read the candidate list; usually one argument needs an explicit conversion |
| `Error: expression 'x' has no type` | the symbol is uninitialised, misspelled, or a `template` that produced nothing | check the declaration and the import |
| `Error: undeclared identifier: 'foo'` | missing import, wrong module path, or a name mangled by style insensitivity | `import std/foo`, or check the spelling against the declaration |
| `Error: redefinition of 'foo'` | two symbols differ only by case or underscore | rename one; Nim treats them as identical |
| `Error: 'p' can raise an exception` | a `raises: []` boundary calls something that throws | widen the effect set, or catch and convert the error |
| `Error: cannot prove that 'x' is not nil` | the compiler needs an explicit nil check before the deref | add `if x != nil:` or restructure with `Option[T]` |
| `Error: undeclared field: 'x'` | field missing on the object, or the branch of a case object is wrong | check the type definition and the discriminator |
| `Error: generic instantiation too nested` | recursive generic expansion blew up | add a `static` base case or reduce the type recursion |
| `Error: execution of an external program failed: 'gcc ...'` | the C compiler rejected the generated code | read the C error above it; usually `--passC` flags, a `{.emit.}` block, or a header mismatch |
| `SIGSEGV: Illegal storage access. (Attempt to read from nil?)` | null `ref`, or a bad pointer at the C boundary | rebuild with `--debugger:native` and get a backtrace |
| `Error: unhandled exception: index 5 not in 0 .. 4 [IndexDefect]` | runtime index past the container length | guard with `s.len`, or iterate with `for` |
| `Error: unhandled exception: over- or underflow [OverflowDefect]` | checked arithmetic exceeded the type's range | widen to `int64`, or use `+%` where wrap is intended |
| `Error: unhandled exception: attempt to read from nil [NilAccessDefect]` | a nil `ref` was dereferenced with panics off | same as the SIGSEGV case: find who returned the nil |
| `Error: cannot open file: 'x.nim'` | wrong `--path`, wrong working directory, or a missing `--nimcache` dir | run from the project root, or add `--path:src` |

## Performance

The cost is usually in allocation traffic from `seq`/`string` growth, in debug builds that were never switched to release, and in code that is still doing reference counting on values it copies. Measure with `--profiler:on --stackTrace:on` for call counts, then `perf record -g` on a `-d:release --opt:speed` binary for real samples; compare against `-d:danger` to see what the runtime checks cost. Always benchmark the same memory model you ship.

1. Build with `-d:release --opt:speed` before believing any number: a debug build with checks on is often several times slower and says nothing about production.
2. Reserve before filling: `newSeqOfCap`, `setLen` then index assignment, `result = newString(n)` instead of repeated `add`. Growth inside a loop is the number-one cost.
3. Stop copying: `openArray` for reads, `sink` for consumed parameters, and `mitems`/index loops instead of `for x in s` when the element is a large object.
4. Cut reference counting where it is measurable: `--mm:arc` removes the cycle collector, and `{.cursor.}` or plain `ptr` in a proven-internal structure removes the inc/dec pairs entirely.
5. Fix the layout: `array[N, T]` and packed value objects instead of `seq[ref object]`; `sizeof` your hot types and reorder fields so the hot ones share a cache line.
6. Parallelise with the right primitive: `std/tasks` or `taskpools` for CPU work, `asyncdispatch` only for I/O, and `std/isolation` to move data between threads without locks.
7. Let the C compiler work: `--passC:"-O3 -march=native"` for a target-specific build, `-d:danger` to drop checks in code that is already validated, and `--opt:size` when binary size matters more than throughput.

The common waste of time is hand-rolling object pools or manual memory tricks to "avoid the GC" while the program is still compiled without `-d:release`, or while the profile shows the time in `memcpy` from `seq` growth. Nim has no tracing GC to avoid under ARC/ORC; fix the copies and the growth first, and re-measure before touching the memory model.

## Security

- SQL built by string interpolation is the classic Nim web breach. Use the `sql` string literal with bound parameters (`db.exec(sql"SELECT ... WHERE id = ?", id)`), and never interpolate a table or column name — whitelist it.
- `osproc` with a shell string, or `poEvalCommand`, is command injection. Use `startProcess` with an explicit argument sequence, and never pass user input through a shell.
- Rendering user data into HTML with `%` formatting or string concatenation is XSS. Use a template engine that escapes by context, and treat `htmlgen` output built from raw input as unsafe.
- Path traversal: `readFile(base / userPath)` lets `../` escape. Normalise with `std/paths`, reject absolute paths and `..`, and check the resolved prefix before opening.
- `std/random` (seeded by `randomize()`) is a PRNG, not a CSPRNG. Tokens, session ids and nonces come from `std/sysrand`, which reads the OS entropy source.
- `-d:danger` or `{.push checks:off.}` shipped to production removes bounds and overflow checks on data that may be hostile. Keep checks on at the parse boundary and scope any disabling to proven-internal loops.
- TLS verification turned off (`CVerifyNone` in an `SslContext`, or an unverified `HttpClient`) accepts any certificate. Use `CVerifyPeer`, and pin a CA bundle rather than disabling verification to make a test pass.
- A `cstring` from a temporary `string` handed to C that stores the pointer is a use-after-free that reads as a data leak or a crash. Keep the owner alive for as long as the C side holds the pointer, or copy into a buffer you own.

## Review checklist

1. Every `ref object` dereference is guarded, or the type was changed to a value `object` / `Option[T]`.
2. `raises` sets are honest; no `except CatchableError: discard` without logging and a comment.
3. Arithmetic on external input cannot overflow silently; tests run with `--overflowChecks:on`.
4. No two identifiers that differ only in case or underscores; `--styleCheck:error` is clean.
5. `nim check` and `nimpretty` are clean, and no `--gc:` flags remain in the build config.
6. Containers are reserved before fill loops; no `seq` copy inside a hot loop.
7. `string` values converted to `cstring` outlive the C call, and no `addr s[i]` survives a mutation of `s`.
8. Threads share nothing mutable without locks, `std/isolation`, or `--mm:atomicArc`/`--mm:yrc`.
9. `asyncdispatch` code contains no blocking calls; CPU work is on a task pool.
10. Tests exist under `tests/`, are wired into the `.nimble` `test` task, and pass in `-d:release` as well as debug.
11. No SQL, shell or HTML string built from user input; parameters and escaping are used instead.
12. Exported procs have doc comments, and `nim doc --project` builds without warnings.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://nim-lang.org/docs/](https://nim-lang.org/docs/)
