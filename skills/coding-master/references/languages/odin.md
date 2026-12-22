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

Odin is statically typed, garbage-collector-free and deliberately small: a package is a directory, a procedure is `name :: proc(...) -> T`, and there are no classes, traits, exceptions or operator overloading to learn. The design brief on the project's own FAQ is simplicity, minimality and orthogonality — "the entire language specification should be possible to be memorized by a mere mortal" — and it borrows in stated order from Pascal, C, Go, Oberon-2, Newsqueak and GLSL.

Memory is explicit. An allocator is a value you pass to `make`, `new`, `append`, `delete` and the container operations, with `context.allocator` and `context.temp_allocator` as ambient defaults. Every type has a zero value, so "uninitialised" is not a state the language has — an empty struct is indistinguishable from a real one, and absence has to be modelled with `(value, ok)` or `Maybe(T)`.

Failure is data. Procedures return `(value, ok)` or `(value, Error)` last, and `or_return`, `or_else`, `or_continue`, `or_break` and `#optional_ok` make that ergonomic. There is no `try`, no `catch`, no unwinding: `panic()` traps, it does not throw. Concurrency is OS threads from `core:thread` with `core:sync` primitives — no async/await, no green threads, no scheduler — and `context` is per-scope, so a worker starts with the parent's context *value* copied at spawn time, not a live link to it.

`odin build` on a directory compiles every `.odin` file there as one package through LLVM and links with clang. There is no incremental compilation of your own code and no build tool: the Makefile in the repository *is* the build, and every `odin run` is a full rebuild. That is why compile speed is a feature the project markets rather than an accident.

Releases are monthly snapshots named `dev-YYYY-MM`, and the language is pre-1.0. Each snapshot's notes carry a `BREAKING Changes` heading: `dev-2026-12`, for instance, makes sorting stable with comparators required to be strict weak orders and parses `-define:NAME=VALUE` according to the `#config` default's type. Pin a snapshot in CI, record it, and read those notes before bumping.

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

Dependency management is deliberately manual; the FAQ's own answer to "how do I manage my code without a package manager" is that you vendor it. In practice: a `vendor/` directory imported after `-collection:vendor=./vendor`, a git submodule pinned to a commit plus a `-collection:` entry, or a single-file drop-in library. Nothing pins versions, so your supply chain is the commit hashes you record — and two dependencies vendoring different versions of the same C library collide at link time, where the fix is to unify the vendor tree rather than bump a lockfile.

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

## Memory, allocators and arenas

There is no collector and no hidden allocation site. `new(T)`, `make([]T, n)`, `make(map[K]V)`, `append` and every container growth take an allocator, and passing none means `context.allocator` — a field of the implicitly passed `context` value that a caller can swap for the duration of a call. `context.temp_allocator` is the second ambient default, intended for values that must not outlive the frame.

`mem.Allocator` is a three-word struct — a procedure pointer, a data pointer and a mode — not an interface. That makes it copyable, cheap to pass, and free of dynamic dispatch:

```odin
Allocator :: struct {
	procedure: Allocator_Proc,   // proc(data: rawptr, mode: Allocator_Mode, size, align, old: rawptr) -> ([]byte, Allocator_Error)
	data:      rawptr,
	mode:      Allocator_Mode,
}
```

Arena allocation is the normal shape of an Odin program: allocate freely inside a frame, then throw the whole frame away. `core:mem/virtual` gives you the arena and `core:mem` gives you the scratch allocator.

```odin
package main

import "core:fmt"
import "core:mem/virtual"

Frame :: struct {
	arena: virtual.Arena,
}

frame_init :: proc(f: ^Frame) -> bool {
	return virtual.arena_init_growing(&f.arena) == nil
}

frame_reset :: proc(f: ^Frame) {
	virtual.arena_free_all(&f.arena)   // keeps the pages, invalidates every pointer into them
}

frame_destroy :: proc(f: ^Frame) {
	virtual.arena_destroy(&f.arena)
}

strip_cr :: proc(f: ^Frame, input: []u8) -> []u8 {
	alloc := virtual.arena_allocator(&f.arena)
	out := make([dynamic]u8, 0, len(input), alloc)
	for b in input {
		if b != '\r' {
			append(&out, b)            // growth comes from the arena, never the heap
		}
	}
	return out[:]                      // valid until frame_reset or frame_destroy
}

main :: proc() {
	f: Frame
	if !frame_init(&f) {
		fmt.eprintln("frame_init failed")
		return
	}
	defer frame_destroy(&f)

	data := []u8{'a', '\r', 'b', '\n'}
	for i in 0 ..< 3 {
		clean := strip_cr(&f, data)
		fmt.printf("pass %d: %s\n", i, string(clean))
		frame_reset(&f)               // one reset per iteration, not per allocation
	}
}
```

The rules that keep this honest:

- **A dynamic array does not remember its allocator.** `delete(arr)` frees through `context.allocator`, so an array grown from an arena and deleted with the default allocator trips `Bad free of pointer`. Either do not delete arena memory (reset the arena) or delete inside a scope where `context.allocator` is the same allocator. Maps *do* store their allocator, which is why the same mistake on a map is silent and on a slice is loud.
- **`delete` is not a destructor.** For a container of pointers or strings you own, free the elements first; `delete(m)` frees the table, not the values behind it.
- **Threads do not share an arena safely.** Odin's default heap allocator wraps `malloc` and is thread-safe; `virtual.Arena` is not, and neither is a `mem.Dynamic_Pool`. Give each worker its own arena, or serialise allocation behind a mutex.
- **`-default-to-nil-allocator`** compiles so that an unpassed allocator traps instead of silently using the heap. It is how you find the one procedure that forgot to thread its allocator through — expect a wave of panics on the first build, then fix the signatures.
- **`mem.scratch_allocator`** is the fixed-size alternative when you want an arena with a compile-time ceiling: init once with a byte count, take `mem.scratch_allocator(&s)` per frame, and a frame that needs more than the budget fails at allocation rather than at 3 a.m.

Leak hunting uses the tracking allocator in `core:mem`, which records every live allocation with its call site and catches frees that never matched:

```odin
package main

import "core:fmt"
import "core:mem"

run :: proc() {
	// deliberately leaky: a map that is never deleted
	m := make(map[string]int)
	m["leaked"] = 1
}

main :: proc() {
	track: mem.Tracking_Allocator
	mem.tracking_allocator_init(&track, context.allocator)
	defer mem.tracking_allocator_destroy(&track)
	context.allocator = mem.tracking_allocator(&track)

	run()

	if len(track.allocation_map) > 0 {
		fmt.eprintf("=== %v allocations not freed ===\n", len(track.allocation_map))
		for _, entry in track.allocation_map {
			fmt.eprintf("- %v bytes @ %v\n", entry.size, entry.location)
		}
	}
	for entry in track.bad_free_array {
		fmt.eprintf("bad free @ %v\n", entry.location)
	}
}
```

That is the first thing to add to a failing long-running program: the report names the file and line that allocated, which is usually the whole diagnosis. Run it on a `-debug` build and read it top to bottom before reaching for a heap profiler.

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

## Concurrency: threads, sync, and the context value

Concurrency is OS threads and nothing else. `core:thread` creates and joins them; `core:sync` supplies the primitives; `core:sync/atomic` (or the `atomic_*` procedures in `core:sync`) gives you lock-free counters. There is no scheduler, no green thread, no channel type and no `async`.

```odin
package main

import "core:fmt"
import "core:sync"
import "core:thread"

Job :: struct {
	mu:    sync.Mutex,
	total: i64,
	done:  i32,
}

worker :: proc(t: ^thread.Thread) {
	job := cast(^Job)t.data       // the user pointer handed over at creation
	partial: i64
	for i in 0 ..< 100_000 {
		partial += i64(i)         // local accumulation: no lock in the loop
	}
	sync.mutex_lock(&job.mu)
	job.total += partial
	sync.mutex_unlock(&job.mu)
	sync.atomic_add(&job.done, 1)
}

main :: proc() {
	job: Job
	threads: [4]^thread.Thread
	for i in 0 ..< len(threads) {
		threads[i] = thread.create(worker)
		if threads[i] == nil {
			fmt.eprintln("thread.create failed")
			return
		}
		threads[i].data = &job
		thread.start(threads[i])
	}
	for t in threads {
		thread.join(t)
		thread.destroy(t)
	}
	fmt.printf("total=%v done=%v\n", job.total, sync.atomic_load(&job.done))
}
```

What matters in review:

- **`context` is copied into the thread at creation, not shared.** A worker sees the parent's `context.allocator`, `context.logger` and `context.user_ptr` *by value* at spawn time. Changing `context.allocator` in `main` afterwards does not reach a running worker, and a worker that sets its own allocator does not affect the parent. Set the context you want inside the thread entry, not after `thread.create`.
- **`context.user_ptr` is the idiomatic way to pass per-thread state.** It is a `rawptr` slot in the context meant exactly for this; a global with a mutex is the alternative and is worse.
- **`sync.Mutex` is not reentrant.** Locking twice in one call chain deadlocks with no diagnostic. Keep the locked region small, and never call out to user code while holding one.
- **Atomics are for counters and flags, not for publishing structs.** `sync.atomic_add`, `atomic_load`, `atomic_store` and `atomic_compare_exchange_strong` on an aligned integer are fine; anything more needs a mutex, because Odin makes no promises about reordering that you can lean on casually.
- **`thread.Pool` exists in `core:thread`** for the "many small tasks" case, and its API has changed across snapshots — read the package source in your pinned snapshot rather than copying a blog post.
- **No race detector in the default build.** `-sanitize:thread` builds with ThreadSanitizer on targets where the runtime supports it (check the release notes for your snapshot and OS); without it, a data race is a heisenbug you reproduce by adding prints.
- **`-thread-count:N`** sizes the runtime's default thread pool; it does not limit your own `thread.create` calls, so a program that spawns 200 workers still spawns 200 OS threads.

The pattern that scales badly and is easy to write: one mutex around the whole job, taken per item. Two changes fix it — accumulate into a local and take the lock once per batch (as above), or shard the state (`[N]struct{ mu: sync.Mutex; ... }` indexed by `hash % N`) so contention drops with the shard count. A worker pool with a bounded queue beats "spawn a thread per request" every time, because thread creation in Odin costs a real OS thread, a stack and a `context` copy.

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

Sorting without operator overloading passes the comparison in: `slice.sort_by(people, proc(a, b: Person) -> bool { return a.name < b.name })`. Since sorting became stable in `dev-2026-12`, that predicate must be a strict weak order; a `<=` comparator now yields an inconsistent result rather than a benign one.

## Compile-time programming and directives

`when` is compile-time `if`; its condition must be constant. `#config(NAME, default)` reads a `-define:NAME=VALUE` from the command line and, in `dev-2026-12`, parses the value according to the type of the default — so `#config(THREADS, 4)` yields an `int` and `-define:THREADS=lots` is a compile error rather than a silent string.

```odin
package main

import "core:fmt"

DEBUG      :: #config(DEBUG, false)
THREADS    :: #config(THREADS, 4)
LOG_LEVEL  :: #config(LOG_LEVEL, "warn")

#assert(THREADS > 0, "THREADS must be positive")
#assert(size_of(int) == 8, "this program assumes a 64-bit target")

log :: proc(args: ..any) {
	when DEBUG {
		fmt.println(..args)          // the whole body vanishes in a release build
	}
}

main :: proc() {
	when ODIN_OS == .Windows {
		fmt.println("target: windows")
	} else when ODIN_OS == .Linux {
		fmt.println("target: linux")
	}

	when ODIN_ARCH == .amd64 {
		fmt.println("arch: amd64")
	}

	loc := #caller_location
	fmt.println(loc.file_path, loc.line, loc.column)

	if #exists("assets/config.toml") {     // resolved at compile time, not at run time
		fmt.println("config present in the source tree")
	}

	fmt.println("threads:", THREADS, "level:", LOG_LEVEL)
	log("debug only:", 42)
}
```

The directives worth knowing, because they replace whole categories of runtime code:

| Directive | What it does |
|---|---|
| `#config(NAME, default)` | Reads `-define:NAME=VALUE`; typed by the default's type |
| `#assert(cond, msg)` | Compile-time assertion; fails the build, costs nothing at run time |
| `#exists(path)` | True if a file exists relative to the source file, at compile time |
| `#load(path)` | Embeds a file's bytes as a `[]u8` constant; `#load_hash` gives a hash |
| `#caller_location` | `runtime.Source_Code_Location` with `file_path`, `line`, `column`, `procedure` |
| `#procedure` | The current procedure's value, for self-reference without naming it |
| `#defined(name)` | True if a define exists, without a default |
| `#force_inline` / `#force_no_inline` | Per-procedure inlining control, overriding the optimiser |
| `#no_bounds_check` / `#bounds_check` | Scoped bounds-check control on a block or loop |
| `#partial` | Lets a `switch` over an enum omit cases, or a struct literal omit fields |
| `#soa[]T` / `#simd[N]T` | Struct-of-arrays layout and explicit vector types |

Generics are the other compile-time axis, and they are deliberately plain: `$T` in a parameter position declares a type parameter, `$N: int` a constant parameter, `$T: typeid` an explicit one, and a `where` clause is the only constraint language there is.

```odin
sum :: proc(xs: []$T) -> T where T == int || T == i64 || T == f32 || T == f64 {
	total: T
	for x in xs { total += x }
	return total
}

fixed_array :: proc($N: int, value: u8) -> [N]u8 {
	out: [N]u8
	for i in 0 ..< N { out[i] = value }
	return out
}

main :: proc() {
	fmt.println(sum([]int{1, 2, 3}))          // 6
	fmt.println(sum([]f32{1.5, 2.5}))        // 4
	fmt.println(len(fixed_array(8, 'x')))    // 8, size known at compile time
}
```

Two consequences follow from having no traits and no operator overloading. A generic body can only use operations the builtin types already have, so "write a generic that works with any addable type" is not expressible — write it for the numeric builtins, or take a procedure parameter (`op: proc(a, b: T) -> T`) and let the caller supply the operation. And instantiating a generic per type means per-type code size: a generic over twelve struct types is twelve copies of the body, which matters in a program that ships as a 2 MB binary.

`-show-timings` plus `#assert` misuse is where compile time goes. An `#assert` whose condition calls a procedure is a compile error, not a slow build, but a generic instantiated in a hot header-like package with hundreds of types is a measurable cost — flatten it with a procedure parameter when the profile of the build matters.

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

## Ecosystem and libraries

The standard library is `core:`, and it is broad enough that a normal program imports four or five packages and vendors nothing. What is actually in there, because guessing wastes an afternoon:

| Package | What it gives you |
|---|---|
| `core:fmt` | `println`, `printf`, `tprintf`, `aprintf`, `sbprintf` — the allocating variants are the ones that bite in loops |
| `core:strings` | `builder`, `split`, `join`, `has_prefix`, `clone`, `clone_to_cstring`, `split_lines_iterator` |
| `core:slice` | `sort_by_cmp`, `reverse`, `contains`, `clone`, `linear_search` |
| `core:sort` | `sort`, `stable_sort`, `insertion_sort` — comparators must be strict weak orders in `dev-2026-12` |
| `core:mem` and `core:mem/virtual` | Tracking and scratch allocators, arenas, dynamic pools |
| `core:os` | `read_entire_file`, `write_entire_file`, `args`, `exit`, `stat`, `get_env`, directory walking |
| `core:encoding/json` | `unmarshal` into a struct with `json:"name"` tags, `marshal`, `Value` for dynamic shapes |
| `core:net` | TCP and UDP sockets (`net.dial_tcp`, `net.listen_tcp`), address parsing; no HTTP server |
| `core:crypto` | Hashing and primitives (`sha2`, `blake2b`, `chacha20`, `ed25519`); read the package before rolling your own |
| `core:time` | `tick_now`, `tick_since`, `time.Time`, `Duration`, monotonic versus wall clock |
| `core:sync`, `core:thread` | Mutexes, condition variables, atomics; thread creation and join |
| `core:testing` | The `@(test)` harness and its `expect*` helpers |
| `core:container` | `queue`, `priority_queue`, `small_array`, intrusive lists — the containers the language does not put in the prelude |
| `core:reflect` | `type_info_of` and field tag access; the basis of custom serialisers |
| `core:log` | Levelled, structured logging with a `Logger` value carried in `context.logger` |

`vendor:` is the other half, and it is the reason graphics work in Odin needs no binding generator: C and C++ source for raylib, SDL2 and SDL3, GLFW, Vulkan, OpenGL, DirectX, stb, box2d, cgltf, miniaudio and Tracy is vendored in the compiler repository and compiled with your program. There is no DLL to find at run time, no ABI to mismatch, and no separate install step — the cost is that the first build of a program importing `vendor:vulkan` compiles a lot of C.

Beyond the tree, the ecosystem is small and source-first: `ols` (the language server, which also ships `odinfmt`), editor plugins built on it, and a long tail of single-author libraries that you read before you use. There is no registry, so "is this library maintained" is answered by looking at the last commit, not at a download count. Two habits follow: pin dependencies as submodules or vendored copies with a recorded commit hash, and prefer the standard library over a third-party package for anything you would otherwise import blind.

Profiling and inspection tooling is thinner than in older ecosystems, and the parts that exist are worth knowing: `core:prof/spall` writes a trace that Perfetto opens (check the package in your snapshot for the current entry point), `vendor:tracy` gives frame-level timelines when you already use Tracy, and `odin doc .` prints the API of a package as Markdown — which is the fastest way to read a vendored library you have never seen.

## Where it hurts at scale

"Scale" means something different here than in a language with a decade of tooling. What actually bites on a large Odin codebase:

- **No dependency versioning and no build cache.** Two vendor trees, two versions of the same C library, one link error, and the fix is a manual merge rather than a resolver. Every build is a full rebuild, so the edit-compile loop is linear in project size and projects stay under roughly 150k lines; above that, split into separate programs or `-build-mode:shared` libraries.
- **`@(private)` is opt-out.** Every package's surface grows unless someone prunes it, and nothing warns about a name no importer uses. API rot is invisible until it breaks a build.
- **Error plumbing has no choke point.** `or_return` makes failure cheap to write but not free to read: a thirty-line function with nine `or_return`s has nine failure paths and nowhere to log them. Wrap at the package boundary.
- **Pre-1.0 churn.** A `BREAKING Changes` entry per month is normal. A codebase that neither pins a snapshot nor tests against the next one discovers a rename at the worst possible moment.

None of these argue against the language, but they are why a large Odin codebase needs more `CODEOWNERS` and CI discipline than its size suggests.

## Security

- `-no-bounds-check` or a stray `#no_bounds_check` on parsing code. An attacker-supplied length becomes an out-of-bounds read of adjacent heap, the classic Odin-origin memory bug. Keep the check on any index derived from input, and scope the attribute to loops with a proven range — one inside a loop over a wire-supplied length survives review because the reviewer assumes someone proved it.
- Unchecked integer arithmetic in size calculations. Odin does not check overflow, so `width * height * 4` can wrap small, pass an allocation, then copy far more. Validate each factor against `max(int) / other` before multiplying.
- `transmute` and pointer casts between unrelated types. `transmute` reinterprets bits with no check at all, so a wrong cast turns a length into a pointer. Use `cast` for numeric conversion and reserve `transmute` for guaranteed layouts, commented.
- `assert` used as input validation: `-disable-assert` compiles every `assert` out, so a check guarding a buffer is absent in release. Validate with an `if` returning an error.
- Unbounded reads and allocations from untrusted sizes (`os.read_entire_file`, `make([]u8, n)` with `n` from a header). Cap the size, stream rather than slurp, return an error rather than panicking.
- A `string` pointing into `context.temp_allocator` that leaves its frame and reaches a socket sends whatever the arena holds — zeros, or another request's data if it was reused. Treat any `string` crossing a boundary as needing an explicit allocator.

## Style and conventions

Odin's style is enforced by tooling more than by argument, so the useful conventions are the ones a build can check.

- **Tabs for indentation, spaces for alignment.** `odinfmt` writes tabs; `-vet-tabs` fails a build that contains a space-indented block. Mixed indentation in a diff is the most common review comment on a first contribution.
- **Braces on the same line**, one true brace style, no semicolons. `-vet-style` rejects the C habits: `if (x) {` with redundant parentheses, a space before the call's parenthesis, `x ++` written with a space.
- **Naming.** Procedures, variables and package names are `snake_case` (`read_entire_file`, `frame_reset`); types, constants and enum members are `Ada_Case` (`Vector3`, `MAX_CONNECTIONS`, `.Permission_Denied`). Enum *type* names are `Ada_Case` too, and the convention of a trailing `_Error` on error enums (`Config_Error`) is what makes `(value, Error)` signatures readable at the call site.
- **File layout, top to bottom:** `package`, imports, constants, types, procedures, `main` last. A reader who knows the convention finds `main` without searching, and a diff that adds a type at the bottom is visibly wrong.
- **Imports are explicit and unaliased** unless two packages collide; then alias at the import (`import str "core:strings"`), never shadow a package name with a variable.
- **`@(private)` by default in a new package.** Everything at file scope is public unless marked, so a package that does not prune its surface grows one accidentally. `@(private="file")` for helpers that must not even be visible inside the package.
- **Doc comments are `//` immediately above the declaration**, starting with the identifier's name; `odin doc` renders them, which makes a missing comment visible in generated documentation.
- **No `using` statements** (`-vet-using-stmt` exists for a reason): `using` splats fields into the enclosing scope and makes it impossible to tell where a name came from.
- **`or_return` over nested `if`.** A function with five failure paths reads as five lines, not fifteen; the caller sees `(value, Error)` and handles it once.
- **`defer` on the line after acquisition**, always, and never inside a loop body unless you mean "at the end of each iteration" — that is what block scoping means here.

A file that passes `odin check . -vet -vet-style -vet-shadowing -vet-unused -warnings-as-errors` and `odinfmt` unchanged is, in practice, stylistically done. That is the whole policy, and it is worth wiring into CI on the first commit rather than retrofitting after ten thousand lines:

```bash
odin check . -vet -vet-style -vet-shadowing -vet-unused -warnings-as-errors
odinfmt -w src/ && git diff --exit-code -- src/
```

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

Checked December 2026 against the `dev-2026-12` snapshot notes; the monthly cadence and pre-1.0 status both still hold at that date. 

`odin version` prints the snapshot name and, for a build from source, the commit it was cut from — quote that string in any bug report, because a bug that reproduces on one snapshot and not the next is the normal state of a pre-1.0 language. Record the snapshot you build against (`odin version` prints it) in the repository and in the CI log, and re-read `BREAKING Changes` for every snapshot you skip — the release page is the only changelog the project publishes, and it is written for people who read it before upgrading rather than after.

If you are reading this several snapshots later, re-read `BREAKING Changes` before trusting any core-library signature above — that list is the only reliable changelog the project publishes.
