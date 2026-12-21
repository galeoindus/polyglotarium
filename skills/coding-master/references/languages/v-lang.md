# V (Vlang)

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative, structured, multi-paradigm with generics and sum types; static and strong; variables immutable by default (`mut` to opt in); no `null`, no exceptions, no global variables |
| Runtime or VM | Compiles to C and then to a native binary — no VM, no interpreter in the shipped artefact; `-gc none` (default), `-gc boehm`, or `-autofree` |
| Package and build tool | `v` itself: `v new`, `v build`, `v run`, `v -prod`; modules from VPM or git via `v.mod`; no external build system needed |
| Test runner | Built in — `v test .` runs `*_test.v` files; assertions with `assert`; `v -stats test .` for timing |
| Linter | `v vet` (built in) and the compiler's own strictness; `v fmt -verify` for formatting |
| Formatter | `v fmt -w .` — the canonical formatter ships with the toolchain and is not configurable |
| Debugger | `v -g` then `gdb`/`lldb` on the generated C or the binary; `-show-c-output`; `eprintln`/`dump()` for quick inspection |
| Profiler | `v -profile profile.txt run app.v` (built-in sampling profiler), `-prof` on the C compiler, `perf` on the binary |

## Snapshot

V is a small, opinionated language that compiles through C: `v build app.v` produces C, invokes a C compiler (`cc` by default, or `gcc`/`clang`/`tcc`/`msvc`), and links a single native binary with no runtime dependencies — a few hundred kilobytes for a CLI. The design choices are deliberate constraints, and each one removes a class of defect: variables are immutable unless declared `mut`, so accidental reassignment is a compile error; there is no `null`, so optional absence is an `?T` and must be handled; there are no exceptions, so failure is a `!T` result that propagates with `!` or is handled with `or { ... }`; and there are no global variables, so state is passed explicitly. Memory management defaults to `-gc none` for code that allocates predictably, with `-autofree` (the compiler inserts frees) and `-gc boehm` for programs that need a collector. Interop with C is direct and unceremonious — `#include <stdio.h>`, `C.printf(...)`, and `unsafe { ... }` where the type system cannot help — which makes V practical for wrapping existing libraries. The honest caveats matter more here than for a mature language: V is pre-1.0, the compiler is young, some advertised features are partial, the standard library and documentation have gaps, and a few claims in its marketing (memory safety without a GC, stability of `-autofree`) should be verified on your own code rather than trusted. Use it for small, self-contained binaries and CLIs where the C backend is an asset; do not bet a large team on it without a spike first.

## Project structure

```
project/
  v.mod                  module metadata: name, version, dependencies
  src/
    main.v               fn main() — one per executable, at the root of the module
    cli.v                argument parsing
    app/
      service.v          package app; exported names start uppercase
      service_test.v     tests live beside the code they test
  cmd/
    tool/main.v          a second binary in the same module
  tests/                 integration tests that build and run the binary
  .vscode/               editor settings for v-analyzer
```

Rules the toolchain enforces or expects: one `fn main()` per executable and it must be in the module root or a `cmd/<name>` directory; a file belongs to the package named after its directory, and every `.v` file in a directory is compiled together, so two `main.v` files in one directory is an error; tests are `*_test.v` in the same package and can call unexported functions; `v.mod` is what makes a directory a module and what `v install` reads.

## Toolchain

```bash
v new myapp                      # scaffold v.mod + main.v
v run .                          # compile in memory and run (fast loop)
v build -o bin/myapp .           # debug-ish build, keeps bounds checks
v -prod build -o bin/myapp .     # optimised: -O2/-O3 at the C level, no debug info
v -prod -cflags "-static" build  # static binary for a scratch container
v -cc clang build .              # choose the C backend

v test .                         # run *_test.v
v -stats test .                  # with timings
v vet .                          # built-in vet checks
v fmt -w .                       # format in place; -verify in CI
v -check-syntax .
v -g build . && gdb bin/myapp    # debug through the generated C
v -profile profile.txt run .     # built-in profiler

v up                             # update the toolchain (self-updating)
v install <module>               # from VPM
v search <term>
```

In CI, pin the V version explicitly (the toolchain is pre-1.0 and syntax has changed between releases) and run `v fmt -verify`, `v vet`, `v test`, then `v -prod build`.

## Idioms that matter

- **`mut` is the opt-in for change.** `mut count := 0` then `count++`; a struct method that mutates takes `mut s Service` and is called on a `mut` variable. Most "cannot assign to immutable" errors are a missing `mut`, not a logic bug.
- **Errors are values, and `!` is the propagation operator.** `fn read(p string) !string` returns `!string`; `data := read(path)!` propagates, `data := read(path) or { return err }` handles. There is no `try`, no exception, and an unhandled `!` is a compile error.
- **`?T` is the option type.** `fn find(id int) ?User` returns `none` on absence; `if u := find(1) { ... }` handles it. Never reach for a sentinel value — there is no `null` to abuse.
- **Sum types replace inheritance.** `type Shape = Circle | Square` with a `match shape { Circle { ... } Square { ... } }` that the compiler checks for exhaustiveness.
- **Generics are explicit and shallow.** `fn max[T](a T, b T) T` works for the types you instantiate; there is no trait/typeclass machinery to design around.
- **`$if` is compile-time branching.** `$if windows { ... } $else { ... }`, `$if debug { ... }` — used for platform code instead of build tags scattered in files.
- **Struct attributes carry behaviour.** `@[heap]`, `@[inline]`, `@[direct_array_access]`, `@[json: 'name']`, `@[flag]` on enums. Pre-0.4 releases wrote these as `[inline]`; check the toolchain's accepted form.
- **`unsafe { }` is the honest boundary.** Pointer arithmetic, `C` calls that need it, and `@[direct_array_access]` all require it, and every block is a review item.
- **C interop is a first-class feature.** `#include <math.h>` at file scope, `C.sqrt(2.0)` at call site; wrap C in a V package so `unsafe` stays in one place.
- **Strings are immutable and UTF-8.** Build with a `strings.Builder` in a loop, not `s += x`; indexing gives bytes, so iterate runes with `for r in s.runes()` for text.
- **`defer` for cleanup, in reverse order.** `defer { f.close() }` immediately after opening; it runs at function exit, including on the `err` path.
- **No global state means explicit wiring.** Pass a `Config`/`App` struct through constructors; that is also what makes the tests trivial.
- **Keep `-gc none` only where allocation is bounded.** Long-running services that allocate per request need `-autofree` or `-gc boehm`; test memory over hours before you choose.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Assuming V is stable like Go | A toolchain update changes syntax or breaks a build | Pin the V version in CI and the Dockerfile; upgrade deliberately with a test run |
| `-gc none` on an allocating service | Resident memory climbs until the OOM killer | Use `-autofree` or `-gc boehm`; measure with `/usr/bin/time -v` over a soak test |
| `unsafe` used to silence the compiler | Segfaults the type system was preventing | Confine `unsafe` to a thin wrapper; document why per block |
| `?T`/`!T` ignored with `or { 0 }` | A failure becomes a plausible-looking zero | Handle the error, or `or { return err }`; log before defaulting |
| Immutable-by-default confusion | "cannot assign to `x`: `x` is immutable" | Declare `mut x := ...`; for structs, `mut s` on the receiver |
| String concatenation in a loop | Quadratic time and allocation churn | `strings.Builder` |
| Byte indexing on UTF-8 text | Broken characters, wrong `len` for non-ASCII | `s.runes()`, `utf8` module, count runes not bytes |
| Two `main.v` in one directory | `multiple main functions` at compile | One entry point per directory; put extra binaries in `cmd/<name>/` |
| Unpinned VPM dependency | A dependency update breaks the build silently | Pin in `v.mod`/lock and vendor for CI |
| Relying on a feature the docs describe but the release lacks | Compiles on one machine, not another | Spike the feature against the pinned toolchain; keep a fallback |
| `-prod` only in release | Bounds checks and debug asserts behave differently between builds | Run the test suite against both `v build` and `v -prod` |
| Cross-compiling without the C toolchain | Link errors for the target platform | Install the target `cc`/sysroot; use the documented cross flags |
| Ignoring `v fmt` in review | Diff noise and merge conflicts on every PR | `v fmt -w .` locally, `v fmt -verify` in CI |
| Assuming the C backend output is portable C | Generated C trips warnings or fails on another `cc` | Test with `-cc gcc` and `-cc clang`; report codegen bugs with the C file (`-o out.c`) |

## Debugging

V compiles to C, and that is the debugging advantage: `v -o app.c app.v` keeps the generated C, so you can read exactly what your code became, run `gcc -fsanitize=address` on it, or step through it in `gdb` with `-g`. For most work, `v run` plus `eprintln` and `dump()` is faster; for anything involving memory, the sanitisers are decisive.

```bash
v -g -o app.c app.v            # keep generated C for inspection
gcc -g -fsanitize=address app.c -o app_asan && ./app_asan
v -g run .                     # then: gdb --args ./app
v -show-c-output build .       # see C compiler warnings
v -profile profile.txt run .   # sampling profile, plain text
v -d debug run .               # enable $if debug blocks
```

Three tells:

1. **A crash with no V-level line** — build with `-g`, keep the C, and get a backtrace from `gdb`; the C line names the V function.
2. **Memory growth in a long run** — check the GC flag first, then `valgrind --leak-check=full` or `-fsanitize=address` on the generated C.
3. **A compile error that makes no sense** — simplify to a ten-line file and test it against the pinned toolchain; pre-1.0 compiler bugs and stale caches (`~/.vmodules/cache`) are real, and `v -no-cache` distinguishes them.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `error: cannot assign to 'x': 'x' is immutable` | Variable or field not declared `mut` | `mut x := ...`; `mut s` receiver for mutating methods |
| `error: undefined: x` | Name not in scope, or the package was not imported | Import the module; check the package name of the directory |
| `error: function 'x' doesn't return ...` | A `!`/`?` function path does not return a value | Return the error or the value on every branch |
| `error: `x` cannot be used as `y`` | Type mismatch, often `int` vs `i64` or a sum type | Convert explicitly (`i64(n)`), or `match` the sum type |
| `error: multiple main functions` | Two `main.v` in one directory | One entry point per directory |
| `error: cannot use `?` with ...` / unhandled `!` | An option or result value used without handling | `or { ... }`, `if x := f()`, or `f()!` inside a function that returns `!` |
| `error: unsafe operation outside unsafe block` | Pointer or C call outside `unsafe` | Wrap the minimal expression in `unsafe { }` |
| `undefined reference to ...` at link | Missing C library or a symbol from `#include` not linked | `-cflags "-lfoo"` or `#flag -lfoo` |
| `fatal error: foo.h: No such file` | Header not installed for the chosen `cc` | Install the dev package; check `-cc` |
| `segmentation fault` at run | `unsafe` pointer misuse or a C call with wrong types | `-g`, `-fsanitize=address`, then read the generated C |
| `error: module 'x' not found` | VPM module not installed or wrong path | `v install x`; check `~/.vmodules` |
| `V panic: ...` at run | Explicit `panic()` or an internal invariant | Read the panic message; a compiler panic means simplify and report upstream |
| `C compiler error` with generated code | Codegen or `cc` version issue | `v -show-c-output`, `-keepc`, try `-cc clang` |

## Performance

V's performance story is "C with less ceremony": `-prod` hands optimisation to the C compiler, and the wins come from the same places they do in C.

1. **Build with `-prod`** for anything measured; the debug build keeps checks that change timings.
2. **Choose the memory mode deliberately** — `-gc none` is fastest and only safe for bounded allocation; `-autofree` adds compile-time frees with some cost; Boehm GC costs throughput but is predictable.
3. **`strings.Builder` for concatenation**, preallocated arrays (`[]int{cap: n}`) for known sizes.
4. **Keep `unsafe` out of hot paths unless measured** — `@[direct_array_access]` removes bounds checks and removes your safety net; benchmark first.
5. **Prefer slices over copies**: V slices share the backing array; `arr[1..]` does not copy, but mutating through a slice changes the original.
6. **C interop is not free** — every `C.` call is a foreign call; batch work inside the C function rather than calling per element.
7. **Profile with `-profile`, then look at the C** — the profile names V functions, the C shows what the compiler emitted.

## Security

V's pitch is safety without a garbage collector, and the parts of that which hold are structural: no `null`, no uninitialised variables, bounds-checked arrays (in non-`-prod` builds), immutable by default, no exceptions to swallow. The parts to verify rather than assume: `unsafe` blocks, `-prod` builds that drop bounds checks, C libraries you link, and the youth of the compiler.

- **Audit every `unsafe` block.** It is the only place memory safety is your responsibility; keep them few, wrapped, and commented.
- **Do not ship `-prod` with untrusted input unless you know bounds checks are off.** If the parser handles hostile data, keep checked builds for that path or validate lengths yourself.
- **Validate at the boundary.** Types are checked at compile time, not at runtime — JSON, CLI args and network input still need explicit validation.
- **Pin the toolchain and dependencies.** A pre-1.0 compiler plus unpinned VPM modules is a supply-chain risk; vendor or lock, and review what `v install` fetches.
- **Treat C interop as a trust boundary.** A bug in the C library is a bug in your binary; check the library's own security record and keep it patched.
- **No secrets in the binary.** Strings are in the binary in plaintext and `strings` finds them.
- **Static linking helps deployment, not safety** — it fixes the glibc version but also freezes known CVEs in dependencies; rebuild regularly.

## Review checklist

- V version pinned in CI, Dockerfile and README.
- `v fmt -verify`, `v vet`, `v test` and `v -prod build` all green.
- Memory mode chosen deliberately (`-gc none` / `-autofree` / `-gc boehm`) with a soak test behind the choice.
- Every `unsafe` block justified and isolated; C interop behind a wrapper package.
- All `!` and `?` results handled; no silent `or { 0 }` on a real failure.
- `mut` used only where mutation is intended; struct receivers `mut` only for mutating methods.
- String building uses `strings.Builder`; rune-aware handling for non-ASCII text.
- Bounds checks retained on paths that parse untrusted input.
- Dependencies pinned; toolchain update is a reviewed PR with the test suite run.
- Both debug and `-prod` builds tested — behaviour differences documented.

## Primary sources and version checks

- [The V programming language](https://vlang.io/)
- [V documentation](https://github.com/vlang/v/blob/master/doc/docs.md)
- [V source and release notes](https://github.com/vlang/v/releases)
- [VPM package index](https://vpm.vlang.io/)
- [v-analyzer language server](https://github.com/vlang/v-analyzer)

Version-sensitive: V is pre-1.0 and both syntax and standard library change between releases — attributes moved from `[attr]` to `@[attr]`, error handling and generics have been reworked, and `-autofree` is still evolving. Confirm behaviour against the exact toolchain version (`v version`) and prefer testing a feature over trusting a tutorial or the website's claims.
