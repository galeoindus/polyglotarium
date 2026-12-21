# Odin

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative, procedural, data-oriented; static and strong; explicit integer widths; `distinct` types; no traits, no operator overloading, no exceptions, no methods |
| Runtime or VM | None. AOT native through LLVM, linked with clang, plus a small runtime (`base:runtime`) and an implicitly threaded `context` value |
| Package and build tool | `odin` CLI only. One directory is one package; no build tool, no dependency manager (`-collection:name=path` plus vendored source) |
| Test runner | `odin test .` runs `@(test)` procedures taking a single `^testing.T` from `core:testing` |
| Linter | `odin check` plus the `-vet` family: `-vet-unused`, `-vet-shadowing`, `-vet-style`, `-vet-tabs`, `-vet-using-stmt`, `-strict-style` |
| Formatter | `odinfmt`, shipped with the `ols` language server; `odin strip-semicolon` removes stray semicolons |
| Debugger | gdb or lldb on a `-debug` build; `-sanitize:address` for heap errors |
| Profiler | None built in. `perf`, Tracy (`vendor:tracy`), Superluminal or Instruments on an `-o:speed -debug` build |
| Release cadence | Monthly `dev-YYYY-MM` snapshots; December 2026 is `dev-2026-12`; pre-1.0, breaking changes listed per release |
| C interop | First class: `foreign import`, `proc "c"`, C-compatible struct layout, `cstring`, `#link_name`, `#packed`, `transmute` |
| Concurrency | OS threads from `core:thread`, `core:sync` primitives; no async/await, no green threads, no language channels |
| Memory model | Manual. Allocators are values passed to `make`/`new`; `context.allocator` and `context.temp_allocator` are ambient defaults; every type has a zero value |
| Where it is used | Games and game tooling (raylib, SDL, Vulkan, D3D12 via `vendor:`), emulators, editors, audio software, CLI tools, freestanding targets |

## Snapshot

Odin is statically typed, garbage-collector-free and deliberately small: a package is a directory, a procedure is `name :: proc(...) -> T`, and there are no classes, traits, exceptions or operator overloading to learn. The design brief on the project's own FAQ is simplicity, minimality and orthogonality — "the entire language specification should be possible to be memorized by a mere mortal" — and it borrows in stated order from Pascal, C, Go, Oberon-2, Newsqueak and GLSL. [cite:92464098]

Memory is explicit. An allocator is a value you pass to `make`, `new`, `append`, `delete` and the container operations, with `context.allocator` and `context.temp_allocator` as ambient defaults. Every type has a zero value, so "uninitialised" is not a state the language has — an empty struct is indistinguishable from a real one, and absence has to be modelled with `(value, ok)` or `Maybe(T)`.

Failure is data. Procedures return `(value, ok)` or `(value, Error)` last, and `or_return`, `or_else`, `or_continue`, `or_break` and `#optional_ok` make that ergonomic. There is no `try`, no `catch`, no unwinding: `panic()` traps, it does not throw. Concurrency is OS threads from `core:thread` with `core:sync` primitives — no async/await, no green threads, no scheduler — and `context` is per-scope, so a worker starts with the parent's context *value* copied at spawn time, not a live link to it.

`odin build` on a directory compiles every `.odin` file there as one package through LLVM and links with clang. There is no incremental compilation of your own code and no build tool: the Makefile in the repository *is* the build, and every `odin run` is a full rebuild. That is why compile speed is a feature the project markets rather than an accident.

Releases are monthly snapshots named `dev-YYYY-MM`, and the language is pre-1.0. Each snapshot's notes carry a `BREAKING Changes` heading: `dev-2026-12`, for instance, makes sorting stable with comparators required to be strict weak orders and parses `-define:NAME=VALUE` according to the `#config` default's type. [cite:6336696e] Pin a snapshot in CI, record it, and read those notes before bumping.

## Language tour

Declarations are name-first, `:` for a typed variable, `::` for a compile-time constant or procedure, and there are no prototypes.

```odin
package main

import "core:fmt"

MAX_CONNECTIONS :: 128                    // constant, compile time
Colour :: enum { Red, Green, Blue }       // a type
Point  :: struct { x, y: f32 }            // a type

add :: proc(a, b: int) -> int { return a + b }

main :: proc() {
	count := 3                            // inferred int
	name: string = "hellope"              // explicit type
	pts := []Point{{1, 2}, {3, 4}}        // slice of struct literals

	defer fmt.println("leaving main")     // end of the enclosing *block*

	for i := 0; i < count; i += 1 { fmt.println(i) }
	for p, i in pts { fmt.println(i, p.x) }   // value + index (p is a copy)
	for &p in pts { p.x += 1 }                // reference: mutate in place

	switch c := Colour.Green; c {
	case .Red:   fmt.println("red")
	case .Green: fmt.println("green")     // no fallthrough unless written
	case:        fmt.println("other")
	}
}
```

What differs from C and Go, and catches people out on day one:

- `:=` declares, `=` assigns, `::` is a constant. `x :: 10` is not a variable. Statements end at the newline; semicolons are legal but `-vet` complains.
- There is no `while`: `for cond { }` is the while loop, `for { }` is infinite. No `++` or `--`.
- `switch` does not fall through; `fallthrough` is explicit and valid only as a case's last statement.
- `when` is compile-time `if` and needs a constant condition; `if` is runtime.
- Numbers never convert implicitly. `f64(i) + x`, never `i + x`. `cast(T)x` reinterprets pointers and bits; `transmute(T)x` reinterprets bits with no check at all.
- Multiple results are the normal way to report failure, and can be named: `-> (n: int, ok: bool)`.

Types beyond the obvious: `[N]T` fixed array (a value, copied on assignment), `[]T` slice (pointer plus length), `[dynamic]T`, `map[K]V`, `bit_set[Enum]`, tagged `union { A, B }` matched with `switch v in u`, `#soa[]T`, `matrix[R, C]T`, `#simd[N]T`, and `any` (two words, for introspection, not dynamic dispatch).

Generics are explicit parametric polymorphism — no constraint language, just `where` clauses over types: `clamp_to :: proc(x: $T, lo, hi: T) -> T where T == i32 || T == i64 || T == f32 || T == f64 { ... }`. `$T` in parameter position declares the type parameter and the compiler instantiates per concrete type; `$N: int` takes a constant, `$T: typeid` an explicit type argument. A failing `where` clause is a compile error at the call site. With no operator overloading, a generic cannot assume `+` on a user type — write against the builtins or take a procedure as a parameter.

## Project structure

```text
project/
  src/
    main.odin              package main; proc main() is the entry point
    app.odin               same package, more of package main
    render/
      render.odin          package render — the directory *is* the package
      render_linux.odin    _linux suffix: compiled only for that OS
      render_amd64.odin    _amd64 suffix: architecture constraint
      render_test.odin     @(test) procedures for this package
    math/vec.odin          package math, imported as "project:math" or by path
  vendor/                  third-party source you import as vendor:name
  build/                   -out: targets, git-ignored
  ols.json                 editor config: collections, checker_args, defines
  Makefile or justfile     Odin has no build tool; this file is the build
```

Three mistakes account for most early failures. Two `package` declarations in one directory: every `.odin` file there must declare the same package name, and that constraint *is* the module system — there are no nested namespaces inside a package. Putting `main` in a subdirectory and running `odin run .` from the root: the entry package is the directory you point at, so `odin run src`. And importing a sibling by relative path — imports resolve through collections (`core:`, `base:`, `vendor:`, and any `-collection:` you define), not through `..`.

Build tags are the other half of file naming. Suffixes match the target: `_windows`, `_linux`, `_darwin`, `_freebsd`, `_unix`, `_nix`, `_amd64`, `_arm64`, `_wasm32`, and combinations such as `_windows_amd64.odin`. A file named `foo_not_wasm.odin` is excluded on wasm. Prefer suffixes to a `when` block at the top of a file: an excluded file is not even parsed, so its imports need not exist on that target. `ols.json` then mirrors the build's collections so the editor resolves imports:

```json
{ "collections": [{ "name": "shared", "path": "../shared" }], "checker_args": "-vet -vet-style" }
```

## The package system and collections

A package is a directory, full stop. No manifest, no lockfile, no registry, no version solving. Three collections ship with the compiler:

- `base:` — `base:runtime` only. Every program links it; you rarely import it.
- `core:` — the standard library: `fmt`, `os`, `strings`, `mem`, `mem/virtual`, `slice`, `sort`, `strconv`, `time`, `sync`, `thread`, `log`, `math`, `encoding/json`, `testing`, `net`, `crypto`.
- `vendor:` — third-party C and C++ source vendored in the compiler repo and built with your program: raylib, SDL2/SDL3, GLFW, Vulkan, DirectX, stb, box2d, cgltf, OpenGL, X11, `vendor:tracy`.

Your own code joins through a declared collection: `odin build . -collection:shared=../shared` makes `import "shared:foo"` resolve. Without the flag it fails with `Error: The collection 'shared' was not found`, and editors need the same entry in `ols.json` — the single most common reason "it builds on the command line but not in VS Code".

Visibility is inverted from most languages: everything at file scope is visible to importers unless you opt out.

```odin
package geom

Vector :: struct { x, y: f64 }                     // visible to importers

@(private) internal_scale :: proc(v: Vector, k: f64) -> Vector { ... }  // package only
@(private="file") scratch: [1024]u8                                     // this file only
```

There is no `export` keyword and no header. A package's API is its file-scope names minus the `@(private)` ones, which makes it discoverable with `odin doc` — and means `@(private)` discipline is all that stands between you and a 400-symbol public surface.

Dependency management is deliberately manual; the FAQ's own answer to "how do I manage my code without a package manager" is that you vendor it. [cite:92464098] In practice: a `vendor/` directory imported after `-collection:vendor=./vendor`, a git submodule pinned to a commit plus a `-collection:` entry, or a single-file drop-in library. Nothing pins versions, so your supply chain is the commit hashes you record — and two dependencies vendoring different versions of the same C library collide at link time, where the fix is to unify the vendor tree rather than bump a lockfile.

## Toolchain

```bash
odin version

# run and build
odin run .                                  # build, then run
odin run . -- arg1 arg2                     # program arguments after --
odin build . -debug -out:build/app-debug    # -debug implies -o:none
odin build . -o:speed -debug -out:build/app-prof   # optimised, still has symbols

# dependencies: no package manager. Vendor the source, declare a collection
odin build . -collection:shared=../shared    # then: import "shared:foo"

# type-check only (no codegen) — the editor-speed check
odin check . -vet -vet-style -vet-shadowing -warnings-as-errors
odin check . -strict-style -vet -vet-tabs -disallow-do -warnings-as-errors

# tests
odin test . -all-packages                   # include @(test) in imported packages
odin test . -define:ODIN_TEST_THREADS=1     # serialise the runner for reproducibility
odin test . -define:ODIN_TEST_NAMES=parse   # run only matching procedures

# format, docs, cleanup
odinfmt -w src/                             # rewrite in place
odin doc . && odin strip-semicolon .

# sanitizers, targets, profiling
odin build . -debug -sanitize:address -out:build/app-asan
odin build . -target:linux_amd64 -out:build/app-linux
odin build . -target:"?"                    # list the available targets
odin build . -show-timings -o:speed         # time the *compiler*, not the program
gdb ./build/app-debug
perf record -g ./build/app-prof && perf report
```

Levels are `-o:none`, `-o:minimal` (the default), `-o:size`, `-o:speed`, `-o:aggressive`. `-debug` sets the level to `none`, defines `ODIN_DEBUG` and emits debug info; adding `-o:speed` after it gives an optimised binary that still has symbols and a usable stack — the build you want for profiling. Other flags worth knowing: `-microarch:native` (host instruction set — never ship it), `-thread-count:N`, `-keep-temp-files`, `-build-mode:llvm-ir` / `obj` / `shared`, `-no-entry-point`.

A CI job that fails on what actually breaks:

```bash
set -euo pipefail
odin version
odin check . -vet -vet-style -vet-shadowing -vet-unused -warnings-as-errors
odinfmt -w src/ && git diff --exit-code -- src/    # formatting is enforced, not suggested
odin test . -all-packages -define:ODIN_TEST_THREADS=1
odin build . -o:speed -out:build/app
```

## C interop and the foreign system

This is Odin's real draw, and it is nearly free: no bindgen for simple cases, no marshalling layer, no `unsafe` block — the language is already as unsafe as C, so interop is a declaration rather than a permission.

```odin
package main

import "core:fmt"

// "system:c" links the platform C library. A quoted path links a library by name
// or path instead: "vendor:raylib", "libm", "./libfoo.a"
foreign import libc "system:c"

@(default_calling_convention = "c")
foreign libc {
	sqrt   :: proc(x: f64) -> f64 ---
	strlen :: proc(s: cstring) -> uintptr ---
	puts   :: proc(s: cstring) -> i32 ---
}

main :: proc() {
	fmt.println(sqrt(2.0))
	puts("hellope")
}
```

The rules that matter:

- `proc "c"` sets the C calling convention per procedure; `@(default_calling_convention = "c")` applies it to a whole `foreign` block. Odin's own is `"odin"`; `"stdcall"`, `"fastcall"`, `"vectorcall"` (i386/amd64, added in `dev-2026-12`) and `"contextless"` also exist.
- A bodyless declaration — `---` — is a foreign procedure. Give it a body and it becomes an ordinary Odin procedure.
- Structs passed to C must match layout: `struct #packed` removes padding, `#align(N)` sets it, `#raw_union` gives a C union, `[N]T` maps to a C array, and field order is declaration order, always.
- `cstring` is NUL-terminated and is *not* a `string`. A `string` is a pointer plus an `int` length — a byte slice, not a NUL-terminated buffer. They are not interchangeable, and that asymmetry is the most common FFI bug in the language.
- `#link_name = "c_actual_name"` renames. Callbacks use `proc "c"` types, which cannot capture — pass a `rawptr` user-data and recover it inside.

The conversion directions, done properly: Odin to C is `strings.clone_to_cstring(s, context.allocator)` with a matching `defer delete(cs)`; C to Odin is `string(cs)`, which copies into Odin memory. If the C side owns the memory, wrap it with `string(owned)` without copying and release it with C's `free`, never with `delete`.

The traps, in order of how often they bite:

1. **`cstring(s)` on a non-terminated slice.** A string literal is NUL-terminated by the compiler, but `s[3:9]` is not, and C reads past the end. Always `strings.clone_to_cstring` for anything derived.
2. **Lifetime of a `cstring` handed to C.** If C stores the pointer and you passed an arena allocation, the frame reset leaves a dangling pointer. Document ownership on every wrapper.
3. **Struct layout drift.** A header with `#pragma pack` or bitfields must be mirrored with `#packed` and explicit padding. Assert `size_of` and `offset_of` in a test — the cheapest test in the codebase, and it catches every upstream header change.
4. **Integer width at the boundary.** C's `int` is `i32`; `long` is `i64` on LP64 and `i32` on Windows LLP64. Use `uintptr` for `size_t`, and never map a Windows `BOOL` to a one-byte `bool`.

The `vendor:` collection means you usually do not write bindings yourself — pre-translated headers for the big graphics and windowing libraries are built from source with your program, so there is no DLL hunt at runtime. There is no `odin` bindgen; past a few dozen functions, use an existing binding rather than hand-translating a header.

## Idioms that matter

- An allocator is a parameter, not a global. Pass it explicitly through every procedure that allocates and document who frees the result; `context.allocator` is a convenient default, not a design.
- `defer` is scoped to the enclosing *block*, so inside a loop body it runs at the end of each iteration — the opposite of Go's function-scoped `defer`. For one cleanup at the end of a loop, put the body in its own procedure.
- Every type has a zero value, so an "empty" struct is indistinguishable from a real one. When absence matters, return `(value, ok)` or use `Maybe(T)` rather than a sentinel.
- Errors are the last return value: `x := f() or_return` propagates, `x := m[k] or_else 0` supplies a default, `#optional_ok` lets callers ignore a trailing `bool`. Use these instead of nested `if err != nil`.
- `when` is compile time and requires a constant condition; `#config(NAME, default)` reads `-define:NAME=...`. For whole files, prefer the filename suffix.
- Slices are the default sequence type: `[]T` for a view, `[dynamic]T` only when you append, `[N]T` when the size is known. `append` may reallocate and invalidate every slice you took earlier.
- Odin never converts numbers implicitly. Say what you mean with `f64(i)` or `i32(x)`, and use `distinct` for units and IDs so the compiler stops you mixing milliseconds with bytes.
- `for x in slice` copies each element; use `for &x in slice` to mutate, and pass large structs as `^T`.
- There is no string concatenation operator. Build strings with `fmt.tprintf` (allocating from `context.temp_allocator`) or `strings.join`, then free the arena at the end of the frame.
- `#partial switch` lets a `switch` over an enum omit cases — not the same as a `case:` catch-all: with `#partial`, an enum that gained a member upstream falls through to nothing instead of erroring.

## Common tasks, with code

A complete small program — a word counter that reports errors and frees what it allocates:

```odin
package main

import "core:fmt"
import "core:os"

Word_Count :: struct { lines, words, bytes: int }

count :: proc(data: string) -> (wc: Word_Count) {
	wc.bytes = len(data)
	in_word := false
	for r in data {
		if r == '\n' { wc.lines += 1 }
		if r == ' ' || r == '\t' || r == '\n' || r == '\r' {
			in_word = false
		} else if !in_word {
			in_word = true
			wc.words += 1
		}
	}
	return
}

main :: proc() {
	if len(os.args) < 2 {
		fmt.eprintln("usage: wc <file>")
		os.exit(1)
	}
	path := os.args[1]

	data, ok := os.read_entire_file(path, context.allocator)
	if !ok {
		fmt.eprintln("wc: cannot read", path)
		os.exit(1)
	}
	defer delete(data)

	wc := count(string(data))
	fmt.printf("%8d %8d %8d %s\n", wc.lines, wc.words, wc.bytes, path)
}
```

Reading a config file into a map, with the ownership question answered explicitly:

```odin
Config :: struct { values: map[string]string }
Config_Error :: enum { None, Cannot_Read, Malformed_Line }

config_load :: proc(path: string, allocator := context.allocator) -> (cfg: Config, err: Config_Error) {
	data, ok := os.read_entire_file(path, allocator)
	if !ok { return {}, .Cannot_Read }
	defer delete(data)                       // safe: the map holds clones, not views

	cfg.values = make(map[string]string, 0, 8, allocator)
	iter := string(data)
	for line in strings.split_lines_iterator(&iter) {
		if len(line) == 0 || line[0] == '#' { continue }
		eq := strings.index_byte(line, '=')
		if eq < 0 { config_destroy(&cfg, allocator); return {}, .Malformed_Line }
		key := strings.trim_space(line[:eq])
		val := strings.trim_space(line[eq + 1:])
		if len(key) == 0 { config_destroy(&cfg, allocator); return {}, .Malformed_Line }
		cfg.values[strings.clone(key, allocator)] = strings.clone(val, allocator)
	}
	return cfg, .None
}

config_destroy :: proc(cfg: ^Config, allocator := context.allocator) {
	for k, v in cfg.values { delete(k, allocator); delete(v, allocator) }
	delete(cfg.values)
	cfg.values = nil
}
```

What that example does on purpose: `delete` on a map frees the table but not the strings in it, so every cloned key and value needs its own `delete`. A `map[string]string` filled from borrowed slices is the most common dangling-pointer bug in an Odin program, because it looks exactly like the code above minus the `strings.clone` calls.

Sorting without operator overloading passes the comparison in: `slice.sort_by(people, proc(a, b: Person) -> bool { return a.name < b.name })`. Since sorting became stable in `dev-2026-12`, that predicate must be a strict weak order; a `<=` comparator now yields an inconsistent result rather than a benign one. [cite:6336696e]

## Testing and CI

Tests are ordinary procedures marked `@(test)` at file scope, taking exactly one `^testing.T`, conventionally in `*_test.odin` within the package.

```odin
package math

import "core:testing"

@(test)
test_clamp_bounds :: proc(t: ^testing.T) {
	testing.expect_value(t, clamp_to(5, 0, 3), 3)
	testing.expect_value(t, clamp_to(-1, 0, 3), 0)
}

@(test)
test_struct_layout_matches_c :: proc(t: ^testing.T) {
	// the cheapest interop test there is: catch an upstream header change
	testing.expect_value(t, size_of(Vec3), 12)
	testing.expect_value(t, offset_of(Vec3, z), 8)
}
```

`core:testing` covers most needs with `expect`, `expect_value`, `expect_string`, `expect_slice`, `expectf`, `fail`, `failf` and `cleanup`; `testing.T` carries `error_count` and `failures` for custom helpers.

Three behaviours that surprise people. `odin test` on a package with no `@(test)` procedures errors with `no tests found in package` rather than reporting zero tests. The runner is concurrent by default, so a shared mutable global is a flaky test waiting to happen. And an `@(test)` inside another procedure is a compile error, not a silently skipped test.

Cross-compilation needs its own CI line: `odin build -target:windows_amd64` produces code but cannot always link on a Linux host — the error is explicit (`Linking for cross compilation for this platform is not yet supported`) — so the honest setup is one job per target OS, not one job emitting six binaries. Add `-sanitize:address` on Linux only; it is not available everywhere.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Allocator mismatch | crash or corruption, often at free time | free with the allocator that allocated; thread one allocator through the call chain |
| `fmt.tprintf` / `fmt.aprintf` in a loop | memory grows every frame with no leak you can find | `free_all(context.temp_allocator)` per frame, or format into a reused buffer |
| Slice taken before an `append` | stale pointer, garbage elements, occasional corruption | re-slice after every `append`, or hold indices |
| Map holding substrings of a freed buffer | strings read as garbage once the buffer is deleted | `strings.clone` every key and value, and free them |
| `for x in slice` then mutating `x` | mutation lost; each element was a copy | `for &x in slice` |
| Unchecked integer arithmetic on sizes | `a * b` wraps, a small allocation is followed by a large copy | check each factor against `max(int) / other` before multiplying |
| Map lookup without the `ok` result | a missing key yields the zero value, mistaken for real data | `v, ok := m[k]` and branch on `ok` |
| Assuming `-o:speed` removes checks | release build panics on an index that "worked in debug" | checks are on in every mode; remove them deliberately |
| `cstring(s)` on a non-terminated slice | C reads past the end of the buffer | `strings.clone_to_cstring(s, allocator)` and free it |
| Two package names in one directory | every file in the directory fails to compile | one package per directory |
| `#partial switch` on an enum that gained a member | the new case silently does nothing | drop `#partial` on enums you do not own |
| Borrowing `context` into another thread | wrong allocator or logger on the worker | copy the values at spawn time, set `context` inside the thread |

## Debugging

Build with `odin build . -debug -out:build/app-debug`: `-debug` generates debug info, defines `ODIN_DEBUG`, and switches the default optimisation level to `-o:none`, which is what you want for stepping. Then `gdb ./build/app-debug` or `lldb ./build/app-debug`. For anything memory-shaped, `-sanitize:address` on a `-debug` build finds heap overflows and use-after-free with a real stack.

A crash is not an exception with a trace; it is a trap with one line. Bounds failures print `file(line:col) Index 5 is out of bounds range 0..<3`; `assert` prints `file(line:col) Runtime assertion:` and then your message; `panic()` prints `file(line:col) Panic:` and then your message. There is no call stack in that message, which is why the debugger matters more here than in a language with exceptions; `core:log` gives levelled structured output instead of scattered prints.

```bash
odin build . -debug -out:build/app-debug && gdb ./build/app-debug
#   b main.crashy_proc | b app.odin:42     break by procedure or line
#   run / c / n / s / bt / p arr.len       start, continue, step, backtrace, print
odin build . -debug -sanitize:address -out:build/app-asan && ./build/app-asan
odin build . -build-mode:llvm-ir -out:build/app.ll     # read the generated IR
```

The tracking allocator is the single most useful Odin-specific tool: under `when ODIN_DEBUG`, declare a `mem.Tracking_Allocator`, call `mem.tracking_allocator_init(&track, context.allocator)`, set `context.allocator = mem.tracking_allocator(&track)`, and at exit walk `track.allocation_map` and `track.bad_free_array` printing each entry's `size` and `location`. A bad free then reports `Tracking allocator error: Bad free of pointer ...` at the offending line, so you rarely have to hunt.

The three tells that identify the usual culprit:

1. A crash inside `runtime` frames with a pointer that was never yours, or a `Bad free of pointer` line — allocator mismatch. The value was allocated with one allocator (often `context.temp_allocator`) and freed with another, or the temp arena was cleared while something still pointed into it.
2. Garbage or zeroed data that was valid a moment ago — a slice or pointer into `context.temp_allocator` outlived the frame. `free_all` zeroes the arena rather than unmapping it, so the data reads as zeros rather than faulting.
3. A panic on an index that "cannot be wrong" — the index came from a length computed one call up, usually `len` versus `cap` after an `append`, or a wrapped `int` from a size calculation.

For a hang rather than a crash, attach before adding logging: `gdb -p` with the process id, then `thread apply all bt`. An Odin program with four workers and a stuck mutex shows the deadlock in the backtraces and nothing at all in print statements.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `main.odin(6:5) Error: Undeclared name: fm` | typo, missing import, or the wrong package alias | fix the name; the caret marks the exact token |
| `Error: 'x' declared but not used` | a vet error from `-vet-unused` | use the value, or assign to `_` |
| `Error: Mismatched types in binary expression 'a + b' : 'int' vs 'f64'` | no implicit numeric conversion | convert explicitly: `f64(a) + b` |
| `Error: Invalid interval range` | a range written backwards, e.g. `10..=1` | use `for i in 1..=10`, and count down with `for i := n; i > 0; i -= 1` |
| `Error: no tests found in package` | `odin test` pointed at a package with no `@(test)` | point it at the test package, or add `-all-packages` |
| `Error: The collection 'shared' was not found` | `import "shared:foo"` without `-collection:shared=...` | add the flag, and the same entry in `ols.json` |
| `app.odin(42:9) Index 5 is out of bounds range 0..<3` | bounds check tripped | fix the index; check `len` versus `cap` one frame up |
| `app.odin(17:2) Runtime assertion: buffer must be non-empty` | a failed `assert` | fix the invariant, or delete the assert if it is not one |
| `app.odin(23:4) Panic: unreachable state` | explicit `panic()` | read the message you wrote; it is the fastest breadcrumb in the language |
| `playground.odin(25:2) Tracking allocator error: Bad free of pointer 2003974722200` | free with the wrong allocator, or double free | trace the allocation site; one allocator per value |
| `Linking for cross compilation for this platform is not yet supported (windows amd64)` | `-target:` produced code but cannot link here | build on the target, or in CI on that OS |

## Performance

Cost concentrates in allocation, copying and formatting, not arithmetic. Per-item `make`/`append` in a hot loop, large structs passed by value, `fmt.tprintf` called per element (it allocates from the temp arena every time), map lookups with string keys, and bounds checks on inner loops that were never measured are the usual five. Odin's own compile speed is a separate axis: `-show-timings` measures the compiler, and `-debug` (which generates a PDB on Windows) is the largest compile-time cost, not optimisation level.

Measure with a `core:time` stopwatch around the real work first (`start := time.tick_now()`, then `time.tick_since(start)`), then `perf record -g ./build/app-prof` on an `-o:speed -debug` build, or Tracy (`vendor:tracy`) for frame-level timelines in a game loop. For memory, the tracking allocator names the call sites that allocate most — usually more actionable than a CPU profile, because in Odin the allocation *is* the cost.

Wins, in order:

1. One arena per frame instead of per-item allocation: a `virtual.Arena`, or `context.temp_allocator` reset with `free_all` once per iteration.
2. Remove `fmt` from the hot path: format into a reused buffer, or log at a coarser granularity.
3. Pass `^T` instead of copying large structs, and use `for &x in slice` when iterating to mutate.
4. Build with `-o:speed` for release (the default is `-o:minimal`), and `-microarch:native` only where you control the machine.
5. Reserve capacity up front (`make([dynamic]T, 0, n)`, `reserve`) so `append` stops reallocating and invalidating slices.
6. `#no_bounds_check` on the one loop where you have proven `0 <= i < len`, keeping the check everywhere else.

The optimisation reliably wasted: disabling bounds checks and asserts program-wide (`-no-bounds-check -disable-assert`) when the profile says the time is in allocator calls and `fmt.tprintf`. Those flags buy a few percent and cost the diagnostics that would have found the real cost.

## Where it hurts at scale

"Scale" means something different here than in a language with a decade of tooling. What actually bites on a large Odin codebase:

- **No dependency versioning and no build cache.** Two vendor trees, two versions of the same C library, one link error, and the fix is a manual merge rather than a resolver. Every build is a full rebuild, so the edit-compile loop is linear in project size and projects stay under roughly 150k lines; above that, split into separate programs or `-build-mode:shared` libraries.
- **`@(private)` is opt-out.** Every package's surface grows unless someone prunes it, and nothing warns about a name no importer uses. API rot is invisible until it breaks a build.
- **Error plumbing has no choke point.** `or_return` makes failure cheap to write but not free to read: a thirty-line function with nine `or_return`s has nine failure paths and nowhere to log them. Wrap at the package boundary.
- **Pre-1.0 churn.** A `BREAKING Changes` entry per month is normal. A codebase that neither pins a snapshot nor tests against the next one discovers a rename at the worst possible moment. [cite:6336696e]

None of these argue against the language, but they are why a large Odin codebase needs more `CODEOWNERS` and CI discipline than its size suggests.

## Security

- `-no-bounds-check` or a stray `#no_bounds_check` on parsing code. An attacker-supplied length becomes an out-of-bounds read of adjacent heap, the classic Odin-origin memory bug. Keep the check on any index derived from input, and scope the attribute to loops with a proven range — one inside a loop over a wire-supplied length survives review because the reviewer assumes someone proved it.
- Unchecked integer arithmetic in size calculations. Odin does not check overflow, so `width * height * 4` can wrap small, pass an allocation, then copy far more. Validate each factor against `max(int) / other` before multiplying.
- `transmute` and pointer casts between unrelated types. `transmute` reinterprets bits with no check at all, so a wrong cast turns a length into a pointer. Use `cast` for numeric conversion and reserve `transmute` for guaranteed layouts, commented.
- `assert` used as input validation: `-disable-assert` compiles every `assert` out, so a check guarding a buffer is absent in release. Validate with an `if` returning an error.
- Unbounded reads and allocations from untrusted sizes (`os.read_entire_file`, `make([]u8, n)` with `n` from a header). Cap the size, stream rather than slurp, return an error rather than panicking.
- A `string` pointing into `context.temp_allocator` that leaves its frame and reaches a socket sends whatever the arena holds — zeros, or another request's data if it was reused. Treat any `string` crossing a boundary as needing an explicit allocator.

## Review checklist

1. Every allocation has a matching free with the same allocator, and the owner is obvious from the signature.
2. No `context.temp_allocator` value escapes the frame that created it; arenas reset where the loop iterates.
3. No slice is held across an `append` to the same container.
4. Every map with string keys either clones its keys or provably outlives the buffer they point into.
5. `defer` sits immediately after acquisition and its scope is the block you meant.
6. Large structs are passed as `^T`; loops that mutate use `for &x in ...`.
7. Sizes and indices derived from input are checked, and multiplications are guarded against overflow.
8. Every `(value, ok)` / `(value, Error)` result is consumed — `or_return`, `or_else`, or an explicit branch.
9. `odin check . -vet -vet-style -vet-shadowing -warnings-as-errors` is clean in CI.
10. Tests are `@(test)` procedures at file scope taking `^testing.T`, and pass with `-all-packages` where needed.
11. No new `-no-bounds-check`, `#no_bounds_check` or `-disable-assert` without a comment proving the range or the invariant.

## Primary sources and version checks

- [Odin documentation](https://odin-lang.org/docs/)
- [Odin language overview](https://odin-lang.org/docs/overview/)
- [Odin FAQ](https://odin-lang.org/docs/faq/)
- [Odin release notes and monthly snapshots](https://github.com/odin-lang/Odin/releases)

Checked December 2026 against the `dev-2026-12` snapshot notes; the monthly cadence and pre-1.0 status both still hold at that date. If you are reading this several snapshots later, re-read `BREAKING Changes` before trusting any core-library signature above — that list is the only reliable changelog the project publishes.
