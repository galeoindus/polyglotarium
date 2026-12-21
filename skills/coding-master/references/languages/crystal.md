# Crystal

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Object-oriented with modules, statically typed by whole-program inference, union types instead of null, macros for compile-time code generation |
| Runtime or VM | Native code through LLVM; no VM; Boehm-Demers-Weiser conservative garbage collector |
| Package and build tool | `shards` + `shard.yml` (dependencies land in `lib/`); the compiler is the build tool |
| Test runner | `crystal spec` — the built-in `Spec` module, RSpec-style `describe`/`it`/`should` |
| Linter | Ameba (`ameba`), configured by `.ameba.yml` |
| Formatter | `crystal tool format` (`--check` for CI) |
| Debugger | None built in — `crystal build --debug` then gdb or lldb |
| Profiler | None bundled — `perf record` or Instruments against a `--release --debug` binary |

## Snapshot

Crystal is a statically typed, compiled language with Ruby-like syntax whose types are almost entirely inferred: there is no `Nil` by accident, because `Nil` is just one member of a union and the compiler forces you to handle it before calling a method on the value. Memory is managed by a conservative garbage collector, and the language distinguishes value types (`struct`, copied on assignment) from reference types (`class`, `Pointer`). Concurrency is fibers — cheap green threads the scheduler runs on one thread by default, so fibers interleave but never run in parallel; parallelism is opt-in in source, either by resizing the default execution context (`Fiber::ExecutionContext.default.resize(maximum: N)`) or by spawning a parallel context, and the older `-Dpreview_mt` model is the deprecated route to the same end. It is built by invoking `crystal build` (with `shards build` for the targets declared in `shard.yml`) and produces a single dynamically linked native executable; `--release` means `-O3 --single-module` and is required before any benchmark. Today it is used for CLI tools, small and fast HTTP services (Kemal, Lucky, Marten), scrapers and data-munging utilities — the niche is "Ruby ergonomics, C-like deployment", and the cost of that niche is a small ecosystem and compile times that grow with every generic instantiation.

## Project structure

```
myapp/
├── shard.yml               # name, version, authors, targets, dependencies, crystal version
├── shard.lock              # exact resolved versions — commit for apps, ignore for libs
├── src/
│   ├── myapp.cr            # entry file: requires the rest of the tree
│   └── myapp/
│       ├── cli.cr
│       └── version.cr
├── spec/
│   ├── spec_helper.cr      # require "spec" plus require "../src/myapp"
│   └── myapp_spec.cr       # must end in _spec.cr or `crystal spec` ignores it
├── lib/                    # shards installs dependencies here — never commit
├── bin/                    # `shards build` writes the declared targets here
├── docs/                   # `crystal docs` output
└── .ameba.yml              # linter configuration
```

Beginners drop `.cr` files at the repository root instead of `src/`, which breaks `require "../src/myapp"` in the spec helper and leaves `shards build` with no target to build. The second mistake is naming a spec file `mytest.cr` rather than `mytest_spec.cr` — `crystal spec` only collects files matching `*_spec.cr`, so the test silently never runs. The third is committing `lib/` (shards owns it) while forgetting `shard.lock` in an application, which is the file that actually makes builds reproducible.

## Toolchain

```bash
# create a project
crystal init app myapp            # src/, spec/, shard.yml, .editorconfig, git init
crystal init lib mylib            # library layout, shard.lock ignored
cd myapp

# dependencies
shards install                    # resolve into lib/, write shard.lock
shards update                     # ignore locks and re-resolve
shards check                      # exit 1 if anything is missing
shards list
shards prune                      # drop unused shards from lib/

# build and run
shards build                      # builds the `targets:` entries into bin/
shards build --release
crystal build src/myapp.cr        # -> ./myapp
crystal build src/myapp.cr --release            # = -O3 --single-module
crystal build src/myapp.cr --release --no-debug # smaller binary, no symbols
crystal build src/myapp.cr --static             # fully static (Alpine Linux only)
crystal run src/myapp.cr
crystal run src/myapp.cr -- arg1 arg2           # program args after --
crystal eval 'puts 1 + 1'

# test
crystal spec
crystal spec spec/myapp_spec.cr
crystal spec spec/myapp_spec.cr:42              # one example, or one describe block
crystal spec --tag '~slow'                      # exclude a tag
crystal spec --no-color

# format, lint, docs
crystal tool format
crystal tool format --check .
ameba
ameba --gen-config                              # write a starter .ameba.yml
crystal docs

# type-check and inspect (compile only, do not run)
crystal build --no-codegen src/myapp.cr         # fast type check
crystal build --error-trace src/myapp.cr        # full inference trace on failure
crystal tool expand -c src/myapp.cr:12:5 src/myapp.cr
crystal tool context -c src/myapp.cr:12:5 src/myapp.cr
crystal tool implementations -c src/myapp.cr:12:5 src/myapp.cr
crystal tool hierarchy src/myapp.cr
crystal tool dependencies src/myapp.cr
crystal tool types src/myapp.cr
crystal tool unreachable --check src/myapp.cr
crystal tool flags

# debug and profile
crystal build --debug src/myapp.cr && gdb ./myapp
crystal build --release --debug src/myapp.cr && perf record -g ./myapp
crystal env
crystal clear_cache                             # after a compiler upgrade misbehaves
```

The recipe that makes `shards build` produce a binary:

```yaml
# shard.yml
name: myapp
version: 0.1.0
authors:
  - Your Name <you@example.com>
crystal: ">= 1.10.0"
license: MIT
targets:
  myapp:                    # `shards build` writes bin/myapp from this
    main: src/myapp.cr
dependencies:
  kemal:
    github: kemalcr/kemal
    version: ~> 1.4
```

## Idioms that matter

- Let unions carry absence: return `String?` and narrow with `if value = maybe_value` — no sentinel strings, no exceptions for a missing row, and the compiler refuses the call until you have narrowed.
- Annotate the boundary, not the middle. Inference is whole-program, so one untyped public method can turn a type error three files away into an incomprehensible message; a return-type annotation localises it.
- Reach for `struct` for small, hot, immutable values. Structs are copied, cost no allocation, and never enter the GC's heap — but a method that mutates a struct mutates a copy.
- Use `case ... in` for exhaustive dispatch on a union or enum. The compiler rejects a missing branch, which is the cheapest way to survive adding a new variant.
- Build strings with `String.build { |io| ... }` or `String::Builder` in any loop; `+=` inside a loop allocates a new string per iteration.
- Define `#to_s(io : IO)` rather than only `#to_s` on types that get printed a lot; the IO form avoids an intermediate string allocation.
- Use `Slice` and `StaticArray` for numeric buffers — a view over existing memory instead of a copy of it.
- Keep macros for boilerplate and DSLs. A macro is expanded at compile time and its errors point at the expansion, so anything expressible with generics or a method should not be a macro.
- Pass ownership between fibers through a `Channel` instead of sharing mutable state; that is the model the scheduler is built for.
- Use `Hash#[]?` and `Array#[]?` when a key or index may be absent; `[]` raises, `[]?` returns `Nil`, and the difference is a runtime crash versus a union.
- Type money as `BigDecimal` or as integer minor units, and time as `Time.utc` with an explicit `Time::Location`; `Float64` and `Time.local` both look right until the first reconciliation.
- Rescue narrowly and re-raise or log: `rescue e : SpecificError` documents what can fail, while a bare `rescue` hides every bug in the block.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Calling a method on a `Nil`-including union | compile error `undefined method 'foo' for Nil` | narrow first: `if x`, `x.try(&.foo)`, `x \|\| default` |
| `not_nil!` on a value that can be nil | `NilAssertionError` at runtime, only on the bad path | handle the nil branch; keep `not_nil!` for proven invariants |
| Empty collection literal | `Array(NoReturn)` or `Hash(NoReturn, NoReturn)`, then bizarre method errors | annotate: `[] of Int32`, `{} of String => Int32` |
| Instance variable whose type cannot be inferred | `can't infer the type of instance variable '@x' of Foo` | declare it: `@x : Int32` |
| Struct passed to a method and mutated inside | the caller's value is unchanged | return the new value, or use a `class` for shared mutable state |
| `Hash#[]` on a possibly-missing key | `KeyError` at runtime | `h[key]?` plus a branch, or `h.fetch(key, default)` |
| `Array#[]` out of range | `IndexError` | `arr[i]?`, or guard with `arr.size` |
| Broad `rescue` around a block | real bugs swallowed, the program limps on with bad state | rescue a named exception class, log, and re-raise what you cannot handle |
| Unbounded `spawn` | memory growth and scheduler thrash under load | a bounded worker pool fed by a `Channel` |
| Unbuffered channel with no receiver | the program hangs with no error and no CPU use | give the channel a capacity, or guarantee a receiver before sending |
| Send or receive on a closed channel | `Channel::ClosedError` | check `closed?`, or treat close as the end-of-stream signal |
| Shared mutable object across fibers | wrong results only under parallelism, never in tests | `Mutex`/`Atomic`, or move ownership through a channel |
| Exception raised inside a `spawn`ed fiber | the failure never reaches the spawning fiber; the work just stops | wrap the body in `begin/rescue` and report through a channel |
| `Float64` for money | cent-level drift accumulating in totals | integer minor units or `BigDecimal` |
| Mutating a `Hash`/`Set` key after insertion | the entry becomes unreachable | key on immutable values only |
| Macro-heavy DSL | errors point into expanded code and compile time explodes | move logic into methods and generics |
| A dependency added to `shard.yml` without `shards install` | `can't find file` at compile time | run `shards install` and commit the updated lock |

## Debugging

There is no Crystal debugger, so the workflow is: build with symbols, then drive gdb or lldb. `crystal build --debug src/myapp.cr` keeps DWARF information and disables the aggressive inlining that makes stack frames vanish; attach with `gdb ./myapp` (or `lldb ./myapp`), `break` on a function or a `file:line`, and `bt` for the backtrace. Crystal's methods survive into the debug info in mangled form, so `break src/myapp/foo.cr:42` is the reliable way in, with tab-completion on the mangled symbol if you need a specific overload, though local variables in optimised builds may be shown as `<optimized out>`.

A runtime stack trace from `raise` or an unhandled exception lists frames as `from src/myapp/foo.cr:12:7 in 'Foo#bar'`. Read the top three frames: those are your code, and everything below is the standard library and the prelude. For a compile-time failure the trace is different — the compiler prints a chain like `instantiating 'Foo#bar()'` and only the last line names the real type problem, which is why `--error-trace` matters.

```bash
crystal build --error-trace src/myapp.cr        # the whole inference chain, not just the leaf error
crystal build --no-codegen src/myapp.cr         # type-check only; seconds instead of a full build
crystal tool expand -c src/app.cr:10:5 src/app.cr   # what did this macro actually generate?
crystal tool context -c src/app.cr:10:5 src/app.cr  # what type does the compiler think this is?
crystal tool implementations -c src/app.cr:10:5 src/app.cr  # which overloads can this call reach?
crystal tool hierarchy src/app.cr               # class/struct tree with sizes
crystal tool unreachable --check src/app.cr     # dead code, and a CI gate for it
crystal spec spec/foo_spec.cr:42                # rerun the single failing example
```

Three tells that identify the usual culprit: `undefined method 'x' for Nil` always means a union you never narrowed, not a missing method — look for the `[]?`/`find`/`try` that produced it; a spec that passes alone and fails in the suite means leaked class-level or constant state, since the whole suite runs in one process; and a program that finishes its work but never exits means a fiber waiting on a channel that nobody will send to.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `undefined method 'foo' for Nil` | the receiver's type includes `Nil` | narrow the union: `if x = maybe`, `x.try`, `x \|\| default` |
| `Nil assertion failed (NilAssertionError)` | a `not_nil!` on a nil value | replace with a real branch; the assertion was the bug, not the fix |
| `can't infer the type of instance variable '@x' of Foo` | the ivar is only assigned inside a branch | declare `@x : Int32`, or initialise it in `initialize` |
| `can't infer the type of instance variable '@x'` on an empty literal | `@x = []` gives no element type | `@x = [] of Int32` |
| `no overload matches 'Array(Int32)#[]' with type String` | the argument type is wrong for every overload | read the listed overloads; usually a string where an index was expected |
| `method Foo#bar must return String but it is returning (String \| Nil)` | a branch returns nil from a typed method | handle the nil path, or widen the return type to `String?` |
| `undefined constant Foo` | the file defining it was never required | add the `require "./foo"` on the path that needs it |
| `can't find file 'foo'` | wrong require path, or a shard that was never installed | fix the relative path, run `shards install` |
| `instantiating 'Foo#bar()':` followed by a type error | the compiler is showing the call chain to the failure | rerun with `--error-trace` and fix the innermost line |
| `Index out of bounds (IndexError)` | array or string index past the end | `arr[i]?`, or guard with `size` |
| `Missing hash key: "k" (KeyError)` | `Hash#[]` on an absent key | `h["k"]?`, `fetch` with a default, or `has_key?` |
| `Closed stream (IO::Error)` | reading or writing an IO that was closed | check `closed?`, or fix the ownership of the IO |
| `Channel::ClosedError` | send or receive after close | check `closed?`; a closed channel is an end-of-stream signal, not an error |
| `undefined local variable or method 'x'` | a name the compiler cannot resolve in scope | check spelling, or the block parameter shadowing it |

## Performance

Cost concentrates in allocation and dispatch: every `class` instance, closure, string interpolation and array growth is a GC-visible allocation, and every call on a wide union may check several types. Compile-time inference is free at runtime, but large unions and heavy generics make the binary and the compile slow, which is a different problem people often confuse with runtime speed.

Measure in this order: rebuild with `--release` before believing any number (an unoptimized build can be an order of magnitude slower and will send you after the wrong function), then `perf record -g ./myapp` and `perf report` for a profile, or `valgrind --tool=callgrind` for call counts; add `--debug` to the release build so the profile has symbols. Use `GC.stats` to check heap growth if you suspect allocation pressure.

Wins, in the order they usually pay: build with `--release`; remove allocation from hot loops (string interpolation, temporary arrays, block-created closures); use `String::Builder` or `String.build` instead of `+=`; switch numeric buffers to `Slice`/`StaticArray`/`Pointer`; make small hot values `struct`s so they never reach the heap; replace `Array` scans with a `Hash`/`Set` index; and buffer IO (`IO::Buffered`, larger read buffers) instead of many small reads.

A common waste of time is sprinkling `@[AlwaysInline]` on methods. LLVM already inlines what is worth inlining at `-O3`; the annotation mostly increases compile time and makes profiles harder to read. If a function is not being inlined, the reason is usually that it is large or virtual, and neither is fixed by the annotation.

## Security

- **Shell injection through `Process.run` or backticks.** Interpolating a user string into a command runs it through a shell. Pass an argv array (`Process.run("git", ["log", path])`) so no shell parses the value.
- **SQL built by string interpolation.** `db.query("... WHERE id = #{id}")` is injection by construction; use the driver's placeholder form `db.query("... WHERE id = ?", id)`.
- **TLS verification disabled.** Crystal's `HTTP::Client` verifies by default, and the recurring defect is copying a snippet that passes an insecure `OpenSSL::SSL::Context::Client`. Leave verification on and add the CA instead.
- **Predictable tokens from `Random`.** `Random.rand`/`Random::Secure` are different things: use `Random::Secure.hex(32)` for anything security-relevant, never the default PRNG.
- **Token comparison with `==`.** String equality exits early and leaks timing; use a constant-time comparison for secrets and MACs.
- **Path traversal in file handling.** `File.read(File.join(dir, user_input))` escapes the directory on `../`. Expand and verify the resolved path still starts with the intended prefix.
- **Unbounded deserialisation.** `JSON.parse`/`YAML.parse` on attacker-controlled input can allocate enormous structures; prefer `JSON::Serializable` into typed fields and cap request body sizes at the server.
- **Secrets captured at compile time.** A macro that reads an environment variable and interpolates it bakes the value into the binary, where it is readable with `strings`.

## Review checklist

1. Every `not_nil!` is justified by an invariant stated nearby, and unions are narrowed rather than asserted.
2. Empty collection literals carry an element type (`[] of Int32`, `{} of String => Int32`).
3. Instance variables that are only conditionally assigned have explicit type annotations.
4. `rescue` names a specific exception class, logs, and re-raises what it cannot handle.
5. Fibers are bounded by a pool; shared mutable state is behind a `Mutex`/`Atomic` or replaced by channel ownership.
6. Channels have a defined close protocol; sends and receives handle `closed?`.
7. Money is integer minor units or `BigDecimal`; time is UTC with an explicit location.
8. Hot loops do not build strings with `+=` or allocate closures per iteration.
9. `crystal tool format --check` and `ameba` are clean on the changed files.
10. `crystal spec` covers the nil, empty and error paths of the new code, not just the happy one.
11. The change has been built and exercised with `--release`, not only in a debug build.
12. Any new shard is in `shard.yml` with a version constraint, and `shard.lock` is updated.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://crystal-lang.org/reference/](https://crystal-lang.org/reference/)
