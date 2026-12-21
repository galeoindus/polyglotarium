# Odin

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative, procedural, data-oriented; static and strong, explicit integer widths, `distinct` types; no traits, no operator overloading, no exceptions |
| Runtime or VM | None; AOT native via LLVM, with a small runtime (`base:runtime`) and an implicitly passed `context` value |
| Package and build tool | `odin` CLI — one directory is one package; no build tool and no dependency manager (`-collection:` plus vendored source) |
| Test runner | `odin test <dir>` runs `@(test)` procedures that take a single `^testing.T` from `core:testing` |
| Linter | `odin check` plus the `-vet` family (`-vet-unused`, `-vet-shadowing`, `-vet-style`, `-vet-tabs`, `-strict-style`) |
| Formatter | `odinfmt` (ships with the `ols` language server); `odin strip-semicolon` removes stray semicolons |
| Debugger | gdb or lldb on a `-debug` build; `-sanitize:address` for memory errors |
| Profiler | No built-in profiler; `perf`, Tracy or Superluminal on an `-o:speed -debug` build |

## Snapshot

Odin is statically typed, garbage-collector-free and deliberately small: a package is a directory, a procedure is `name :: proc(...) -> T`, and there are no classes, traits, generics-by-constraint or exceptions to learn. Memory is explicit — an allocator is a value you pass to `make`, `new` and container operations, with `context.allocator` and `context.temp_allocator` as the ambient defaults — and every type has a zero value, so "uninitialised" is not a state the language has. Failure is data: procedures return `(value, ok)` or `(value, Error)`, and `or_return`, `or_else`, `or_continue` and `#optional_ok` make that ergonomic instead of verbose. Concurrency is OS threads from `core:thread` with `core:sync` primitives; there is no async/await, no green threads and no channel-based runtime, and `context` is per-scope so it does not follow a value onto another thread for you. `odin build <dir>` compiles every `.odin` file in the directory as one package through LLVM and links with clang, with no incremental compilation or build cache — every `odin run` is a full rebuild. It is used today for games and game tooling (raylib, SDL, Vulkan and D3D12 bindings in `vendor:`), emulators, editors, audio software, CLI tools and freestanding/embedded targets. Releases are monthly `dev-YYYY-MM` snapshots and the language is still pre-1.0, so breaking changes do land — usually behind a deprecation warning for at least one release.

## Project structure

```
project/
  src/
    main.odin              package main; proc main() is the entry point
    app.odin               same package, more of package main
    render/
      render.odin          package render — the directory *is* the package
      render_linux.odin    _linux suffix: compiled only for that OS
      render_amd64.odin    _amd64 suffix: architecture constraint
      render_test.odin     @(test) procedures for this package
    math/
      vec.odin             package math, imported as "project:math" or by path
  vendor/                  third-party source you import as vendor:name
  assets/
  build/                   -out: targets, git-ignored
  ols.json                 editor config: collections, checker_path, defines
  Makefile or justfile     Odin has no build tool; this file is the build
```

The most common beginner mistake is putting two `package` declarations in one directory: every `.odin` file in a directory must declare the same package name, and that constraint *is* the module system — there are no nested namespaces inside a package. The second is putting `main` in a subdirectory and running `odin run .` from the repository root; the entry package is the directory you point at, so it is `odin run src` or a `cd`. The third is importing a sibling directory with a relative path — imports resolve through collections (`core:`, `base:`, `vendor:`, and any `-collection:name=path` you define), not through `..`.

## Toolchain

```bash
odin version

# run and build
odin run .                                  # build, then run
odin run . -- arg1 arg2                     # program arguments after --
odin run hellope.odin -file                 # treat one file as the whole package
odin build . -out:build/app
odin build . -o:speed -out:build/app
odin build . -debug -out:build/app-debug    # -debug implies -o:none
odin build . -o:speed -debug -out:build/app-prof   # optimised, still has symbols

# dependencies: there is no package manager. Vendor the source and declare a collection
odin build . -collection:shared=../shared    # then: import "shared:foo"

# type-check only (no codegen) — the editor-speed check
odin check .
odin check . -vet -vet-style -vet-shadowing -warnings-as-errors
odin check . -strict-style -vet -vet-tabs -disallow-do -warnings-as-errors

# tests
odin test .
odin test . -all-packages                   # include @(test) in imported packages
odin test . -define:ODIN_TEST_THREADS=1     # serialise the runner for reproducibility

# format, docs, cleanup
odinfmt -w src/                             # rewrite in place
odinfmt src/main.odin                       # print to stdout instead
odin doc .
odin strip-semicolon .

# sanitizers and targets
odin build . -debug -sanitize:address -out:build/app-asan
odin build . -target:linux_amd64 -out:build/app-linux
odin build . -target:"?"                    # list the available targets

# debug and profile
gdb ./build/app-debug
perf record -g ./build/app-prof && perf report
odin build . -show-timings -o:speed         # time the *compiler*, not the program
```

## Idioms that matter

- An allocator is a parameter, not a global. Pass it explicitly through every procedure that allocates and document who frees the result; `context.allocator` is a convenient default, not a design.
- `defer` is scoped to the enclosing *block*, so inside a loop body it runs at the end of each iteration — the opposite of Go's function-scoped `defer`. If you want one cleanup at the end of a loop, put the body in its own procedure.
- Every type has a zero value, so an "empty" struct is indistinguishable from a real one. When absence matters, return `(value, ok)` or use `Maybe(T)` rather than a sentinel.
- Errors are the last return value. `x := f() or_return` propagates, `x := m[k] or_else 0` supplies a default, and `#optional_ok` lets callers ignore a trailing `bool` — use these instead of nested `if err != nil`.
- `when` is compile time and requires a constant condition; `#config(NAME, default)` reads `-define:NAME=...`. For whole files, prefer the filename suffix (`_windows.odin`, `_arm64.odin`) over a `when` block at the top.
- Slices are the default sequence type. Use `[]T` for a view, `[dynamic]T` only when you append, `[N]T` when the size is known — and remember that `append` may reallocate, invalidating any slice you took earlier.
- Odin never converts numbers implicitly. Say what you mean with `f64(i)` or `i32(x)`, and use `distinct` for units and IDs so the compiler stops you mixing milliseconds with bytes.
- Generic code is explicit parametric polymorphism: `$T: typeid` with `where` clauses. There is no operator overloading or traits, so write against a small set of builtins (`len`, `cap`, `append`, indexing) or take a procedure as a parameter.
- `using` is for immediate refactoring only; the compiler's own vet checks flag it (`-vet-using-stmt`, `-vet-using-param`).
- `for x in slice` copies each element; use `for &x in slice` to mutate in place, and pass large structs as `^T` rather than by value.
- There is no string concatenation operator. Build strings with `fmt.tprintf` (which allocates from `context.temp_allocator`) or `strings.join`, and free the temporary arena at the end of the frame.
- Turn off a check where you have proven it is unnecessary (`#no_bounds_check` on one loop), not where it is inconvenient (`-no-bounds-check` for the whole program).

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Allocator mismatch | crash or corruption, often at free time | free with the allocator that allocated; thread one allocator through the call chain |
| `fmt.tprintf` / `fmt.aprintf` in a loop | memory grows every frame with no leak you can find | `free_all(context.temp_allocator)` per frame, or build into a reused buffer |
| Slice taken before an `append` | stale pointer, garbage elements, occasional corruption | re-slice after every `append`, or use indices instead of holding a slice |
| `defer` inside a loop, expecting function scope | cleanup runs earlier than intended (or per iteration) | move the body into its own procedure |
| Struct passed by value where mutation was meant | changes silently lost | take `^T` (pointer) and mutate through it |
| `for x in slice` then mutating `x` | mutation lost; each element was copied | `for &x in slice` |
| Unchecked integer arithmetic on sizes | `a * b` wraps, then a small allocation is followed by a large copy | check before multiplying; compare against `max(int)` and return an error |
| Map lookup without the `ok` result | missing key yields the zero value, mistaken for real data | `v, ok := m[k]` and branch on `ok` |
| Assuming `-o:speed` removes checks | release build panics on an index that "worked in debug" | checks are on in every mode; remove them deliberately with `#no_bounds_check` or `-no-bounds-check` |
| `cstring(s)` on a slice that is not NUL-terminated | C reads past the end of the buffer | `strings.clone_to_cstring(s, allocator)` and free it |
| Unused variable or import in a build without `-vet` | nothing happens locally, CI fails | run `odin check . -vet` in CI, not only locally |
| `or_return` in a procedure with unnamed multiple results | compile error at the call | name the results: `-> (n: int, err: Error)` |
| `@(test)` procedure declared inside another procedure | `odin test` errors instead of running it | move tests to file scope |
| `odin test` on a package with no tests | the command errors rather than reporting zero tests | point it at the package that owns the tests, or add `-all-packages` |
| Two package names in one directory | every file in the directory fails to compile | one package per directory; split the directory |
| Cross-compiling and assuming it links | codegen succeeds, linking fails for the target | build on the target or in per-OS CI |
| Uninitialised-looking struct treated as absent | logic takes the zero value for a real record | return `(value, ok)` / `Maybe(T)` explicitly |

## Debugging

Build with `odin build . -debug -out:build/app-debug` — `-debug` generates debug info, defines `ODIN_DEBUG`, and switches the default optimisation level to `-o:none`, which is what you want for stepping. Then `gdb ./build/app-debug` or `lldb ./build/app-debug`. For anything memory-shaped, `-sanitize:address` on a `-debug` build finds heap overflows and use-after-free with a real stack, and it is far cheaper than reasoning about the symptom.

A crash in Odin is not an exception with a trace; it is a trap with one line. Bounds failures print `file(line:col) Index 5 is out of bounds range 0..<3`; `assert` prints `file(line:col) Runtime assertion: <message>`; `panic()` prints `file(line:col) Panic: <message>`. There is no call stack in that message by default, which is why the debugger matters more here than in a language with exceptions. `core:log` gives you levelled, structured output (`log.create_console_logger()` and `context.logger = ...`) instead of scattered prints.

```bash
odin build . -debug -out:build/app-debug && gdb ./build/app-debug
#   b main.crashy_proc     break by procedure
#   b app.odin:42          break by line
#   run / c / n / s        start, continue, step over, step in
#   bt                     no stack in the panic message — get it here
#   p arr.len              inspect a field
odin build . -debug -sanitize:address -out:build/app-asan && ./build/app-asan
odin build . -build-mode:llvm-ir -out:build/app.ll     # read the generated IR
odin build . -keep-temp-files -out:build/app           # keep the .ll/.o around
odin test . -define:ODIN_TEST_THREADS=1                # deterministic test failures
```

The tracking allocator is the single most useful Odin-specific tool: wrap `context.allocator` at the top of `main` under `when ODIN_DEBUG`, and any leak or bad free is reported with the source location that caused it. A bad free now crashes with `Tracking allocator error: Bad free of pointer ...` at the offending line, so you rarely have to hunt.

The three tells that identify the usual culprit:

1. A crash inside `runtime` frames with a pointer that was never yours, or a `Bad free of pointer` line — allocator mismatch. The value was allocated with one allocator (often `context.temp_allocator`) and freed with another, or the temp arena was cleared while something still pointed into it.
2. Garbage or zeroed data that was valid a moment ago — a slice or pointer into `context.temp_allocator` outlived the frame. `free_all` zeroes the arena rather than unmapping it, so the data reads as zeros rather than faulting.
3. A panic on an index that "cannot be wrong" — the index came from a length computed one call up, usually `len` versus `cap` after an `append`, or a wrapped `int` from a size calculation.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `main.odin(6:5) Error: Undeclared name: fm` | typo, missing import, or the wrong package alias | fix the name; the caret marks the exact token |
| `Error: 'x' declared but not used` | a vet error from `-vet-unused` | use the value, or assign to `_` |
| `Error: Mismatched types in binary expression 'a + b' : 'int' vs 'f64'` | Odin has no implicit numeric conversion | convert explicitly: `f64(a) + b` |
| `Error: Invalid interval range` | a range written backwards, e.g. `10..=1` | use `for i in 1..=10` and count down with a reverse loop |
| `Syntax Error: Expected an operand` | malformed declaration, often `x :=` with no right-hand side | give the value, or declare with `x: int` |
| `Error: Assignment count mismatch` | the number of names and values differs | match them, or use `_` for the ones you ignore |
| `Error: When condition must be a constant boolean` | a runtime value in a `when` | use `if`, or move the value to `#config` / `-define:` |
| `Error: '@(test)' procedure must be declared at file scope` | a test nested inside another procedure | move it to file scope |
| `Error: no tests found in package` | `odin test` was pointed at a package with no `@(test)` | point it at the test package, or add `-all-packages` |
| `app.odin(42:9) Index 5 is out of bounds range 0..<3` | bounds check tripped | fix the index; check `len` versus `cap` one frame up |
| `app.odin(17:2) Runtime assertion: buffer must be non-empty` | a failed `assert` | fix the invariant, or remove the assert if it is not one |
| `app.odin(23:4) Panic: unreachable state` | explicit `panic()` | read the message you wrote; it is the fastest breadcrumb in the language |
| `playground.odin(25:2) Tracking allocator error: Bad free of pointer 2003974722200` | free with the wrong allocator, or double free | trace the allocation site; use one allocator per value |
| `Linking for cross compilation for this platform is not yet supported (windows amd64)` | `-target:` produced code but cannot link here | build on the target, or in CI on that OS |

## Performance

Cost concentrates in allocation, copying and formatting, not in arithmetic. Per-item `make`/`append` in a hot loop, large structs passed by value, `fmt.tprintf` called per element (it allocates from the temp arena every time), map lookups with string keys, and bounds checks on inner loops that were never measured are the usual four. Odin's own compile speed is a separate axis: `-show-timings` measures the compiler, and `-debug` (which generates a PDB on Windows) is the single largest compile-time cost, not optimisation level.

Measure with a `core:time` stopwatch around the real work first, then `perf record -g ./build/app-prof` on an `-o:speed -debug` build for a flat profile, or Tracy (`vendor:tracy`) if you need frame-level timelines in a game loop. For memory, the tracking allocator tells you which call sites allocate most — often more actionable than a CPU profile.

Wins, in order:

1. One arena per frame instead of per-item allocation: a `virtual.Arena` or `context.temp_allocator` reset with `free_all` once per iteration.
2. Remove `fmt` from the hot path. Format into a reused buffer, or log at a coarser granularity.
3. Pass `^T` instead of copying large structs, and use `for &x in slice` when iterating to mutate.
4. Build with `-o:speed` for release (the default is `-o:minimal`), and `-microarch:native` when you control the deployment machine.
5. Reserve capacity up front (`make([dynamic]T, 0, n)` / `reserve`) so `append` stops reallocating and invalidating slices.
6. Choose the layout for the loop: arrays of structs become structs of arrays with `soa_zip`, so a pass over one field touches one cache line per element instead of five.
7. `#simd[4]f32` and Odin's array programming (`a + b` over fixed arrays) for elementwise maths, rather than scalar loops.
8. `#no_bounds_check` on the one loop where you have proven `0 <= i < len`, keeping the check everywhere else.

The optimisation that is reliably a waste of time: disabling bounds checks and asserts program-wide (`-no-bounds-check -disable-assert`) or reaching for `-o:aggressive`, when the profile says the time is in allocator calls and `fmt.tprintf`. Those flags buy a few percent and cost you the diagnostics that would have found the real cost.

## Security

- `-no-bounds-check` or a stray `#no_bounds_check` on parsing code. An attacker-supplied length then becomes an out-of-bounds read of adjacent heap, which is the classic Odin-origin memory bug. Keep the check on any index derived from input; scope the attribute to loops with a proven range.
- Unchecked integer arithmetic in size calculations. Odin does not check overflow, so `width * height * 4` can wrap to a small number, pass an allocation, and then be used to copy far more. Validate each factor against `max(int) / other` before multiplying.
- `transmute` and pointer casts between unrelated types. `transmute` reinterprets bits with no check at all, so a wrong cast turns a length into a pointer. Use `cast` for numeric conversion and reserve `transmute` for cases where the layout is guaranteed and commented.
- `cstring(s)` on a non-terminated slice. `string` is a byte slice with a length, not a C string; handing it to C without cloning reads past the end. Use `strings.clone_to_cstring` with an explicit allocator and free it.
- `assert` used as input validation. `-disable-assert` compiles every `assert` out, so a check that guarded a buffer becomes absent in the release build. Validate with an `if` that returns an error, and keep `assert` for programmer errors only.
- Unbounded reads and allocations from untrusted sizes (`os.read_entire_file`, `make([]u8, n)` with `n` from a header). Cap the size, stream instead of slurping, and return an error rather than panicking.
- Loading shared libraries by path (`core:dynlib` `load_library`) from a directory an attacker can write to. Resolve absolute paths and verify what you loaded.
- Dependencies are vendored source with no version pinning by the toolchain, so a `git submodule` or copied `vendor/` tree is your entire supply chain. Record upstream commit hashes and review updates as code, not as a version bump.

## Review checklist

1. Every allocation has a matching free with the same allocator, and the owner is obvious from the signature.
2. No `context.temp_allocator` value escapes the frame that created it; arenas are reset where the loop iterates.
3. No slice is held across an `append` to the same container.
4. `defer` sits immediately after acquisition and its scope is the block you meant.
5. Large structs are passed as `^T`; loops that mutate use `for &x in ...`.
6. Sizes and indices derived from input are checked, and multiplications are guarded against overflow.
7. Every `(value, ok)` / `(value, Error)` result is consumed — `or_return`, `or_else`, or an explicit branch; nothing is silently dropped.
8. `odin check . -vet -vet-style -vet-shadowing -warnings-as-errors` is clean in CI.
9. Tests are `@(test)` procedures at file scope taking `^testing.T`, and `odin test .` passes with `-all-packages` where needed.
10. No new `-no-bounds-check`, `#no_bounds_check` or `-disable-assert` without a comment proving the range or the invariant.
11. Integer widths are explicit for anything crossing a file, socket or wire, and `distinct` types are used for units and IDs.
12. `odinfmt -w` is clean and no file mixes two package declarations in one directory.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://odin-lang.org/docs/](https://odin-lang.org/docs/)
