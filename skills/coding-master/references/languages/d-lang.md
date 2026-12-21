# D

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm (imperative, OO, generic, range-based) with static typing, templates, compile-time function evaluation; `@safe`/`@trusted`/`@system` memory-safety subset |
| Runtime or VM | Native, no VM; conservative garbage collector by default, `@nogc` / `-betterC` to opt out |
| Package and build tool | `dub` + `dub.json` or `dub.sdl`; compilers `dmd`, `ldc2`, `gdc` |
| Test runner | `dub test`, which compiles with `-unittest` and runs `unittest { }` blocks |
| Linter | D-Scanner via `dub lint` (`--style-check`, `--syntax-check`) |
| Formatter | `dfmt` (`--inplace`); configured through `.editorconfig` |
| Debugger | `dub build --build=debug` then gdb or lldb on the binary |
| Profiler | `-profile=gc` for allocation sites, `-vgc` to list GC allocations, `perf`/`callgrind` for time |

## Snapshot

D is a statically typed, multi-paradigm language with C-like syntax, templates that are compiled rather than erased, compile-time function evaluation, and a memory-safety system expressed in function attributes: code is `@system` by default and becomes `@safe` once the compiler can prove no pointer arithmetic, no `cast` and no uninitialised reads occur, with `@trusted` as the explicit, auditable bridge. Memory is managed by a conservative, stop-the-world garbage collector that is on by default but can be avoided entirely with `@nogc`, scope-based RAII and explicit allocators — and dropped altogether with `-betterC`. Concurrency is deliberately thin in the language: `shared` data, `synchronized` blocks, `core.thread` and `std.concurrency` message passing, plus `std.parallelism` for data parallelism. It is built by `dub` (or by invoking `dmd`, `ldc2` or `gdc` directly) into a native executable or shared library, and it interops with C without a shim — that is its main draw. Today it is used for high-performance services and tooling (vibe.d web services, games and audio engines), as a faster C, and as a compile-time metaprogramming playground; the ecosystem is small, and most teams that adopt it do so for one specific hot component rather than a whole product.

## Project structure

```
myapp/
├── dub.json                # or dub.sdl — package recipe: name, targetType, dependencies
├── dub.selections.json     # resolved dependency versions — commit it
├── source/
│   └── app.d               # default source root; `void main()` lives here
├── tests/                  # integration tests as a separate dub configuration
├── views/                  # only for a vibe.d target: templates and static assets
├── public/                 # only for a vibe.d target: served files
└── .dub/                   # build cache and fetched packages — never commit
```

Beginners put `.d` files at the repository root, where `dub` never looks: it compiles `sourcePaths`, which defaults to `source/`, so a root-level file is simply not part of the build. The second mistake is mixing `dub.json` and `dub.sdl` in one project — `dub` reads one recipe and the other file becomes a silent source of confusion. The third is leaving `dub.selections.json` out of version control: it is the lock file, and without it CI resolves whatever versions are newest that day.

## Toolchain

```bash
# create a project
dub init myapp                    # dub.json + source/app.d + .gitignore
dub init -f sdl -n myapp          # same, with dub.sdl and no interactive prompts
dub init -t vibe.d mysite         # vibe.d HTTP server skeleton
cd myapp

# dependencies
dub add vibe-d                    # adds a dependency to the recipe and fetches it
dub add vibe-d@~>0.10             # with a version spec
dub fetch <pkg>                   # explicit fetch into the shared cache
dub upgrade                       # update to the newest allowed versions
dub describe                      # resolved build settings, as JSON

# build and run
dub build                         # debug build
dub build --build=release         # -O -release -inline
dub build --build=release-debug   # optimised, with symbols: the profiling build
dub build --compiler=ldc2 --build=release
dub run
dub run -- arg1 arg2              # program args after --
dub clean

# test, coverage, lint, format
dub test                          # compiles with -unittest and runs unittest blocks
dub test --build=unittest-cov     # coverage; writes .lst files next to the sources
dub lint --style-check            # D-Scanner style checks
dub lint --syntax-check
dub run dfmt -- --inplace source/ # format in place
git diff --exit-code              # dfmt has no --check; this is the CI form of it

# direct compiler use, no dub
dmd -O -release -boundscheck=safeonly source/app.d
dmd -i source/app.d               # single file, imports compiled automatically
ldc2 -O3 -release source/app.d
gdc -O2 source/app.d
rdmd source/app.d                 # compile and run in one step

# diagnostics
dmd -g -debug -checkaction=context source/app.d     # assert messages with operand values
dmd -verrors=context source/app.d                   # carets under the offending token
dmd -vgc source/app.d                               # list GC allocations
dmd -profile=gc source/app.d && ./app               # allocation profile
dmd -preview=dip1000 -preview=in -g source/app.d    # scope/escape checking on
dmd -cov -unittest -main source/app.d && ./app      # coverage into .lst files

# debug
dub build --build=debug && gdb ./myapp
```

A recipe and a test, since D puts both in the source tree:

```sdl
// dub.sdl — the fields that actually change behaviour
name "myapp"
description "A minimal D application."
authors "You"
targetType "executable"
mainSourceFile "source/app.d"
dependency "vibe-d" version="~>0.10.0"
dflags "-preview=dip1000" "-preview=in"
```

```d
// source/app.d — contracts, a unittest block, and @safe in one place
import std.exception : assertThrown;

@safe:

int div(int a, int b)
in (b != 0, "division by zero")
out (r; r * b <= a)
{
    return a / b;
}

unittest
{
    assert(div(6, 3) == 2);
    assertThrown!Error(div(1, 0));
}
```

## Idioms that matter

- Write `@safe` by default and let `@trusted` be rare and commented. The compiler's proof is the only memory-safety guarantee you have, and every blanket `@trusted` on a module deletes it.
- Treat a slice as a view, never as a copy. `arr[1 .. $]` aliases `arr`; `.dup` (or `.idup` for immutable) is what makes it independent, and forgetting it is the most common logic bug in D.
- Use `scope(exit)` / `scope(success)` / `scope(failure)` for cleanup instead of a `try`/`finally` at the end of a long function; they run on every exit path, including exceptions and `return`.
- Prefer ranges and `std.algorithm` pipelines to index loops: `arr.filter!(a => a.active).map!(a => a.id).array` is lazy until `.array`, so it allocates once, not per step.
- Put `unittest` blocks next to the code they test. They compile out of release builds, run under `dub test`, and cost nothing at runtime.
- Use `in`/`out`/`invariant` contracts for *internal* invariants only; they are stripped by `-release`, so they are not input validation.
- Reach for `static if`, `__traits` and `mixin` instead of runtime reflection: template instantiation is the dispatch mechanism, and it costs nothing at run time.
- Use `final switch` on an enum so a missing case is a compile error rather than a silently skipped branch.
- Distinguish `Nullable!T` (for structs) from class references, which are already nullable — and check class references explicitly, since a null dereference is a segfault, not an exception.
- Iterate with `foreach (ref x; arr)` when you intend to mutate, and `foreach (x; arr)` when you do not; the difference is a copy per element.
- Build strings with `Appender!string` or `std.array.appender`; `a ~ b ~ c` in a loop reallocates and re-copies the whole string each time.
- Mark latency-critical code `@nogc` early. It is far cheaper to keep a function allocation-free from the start than to retrofit it after the collector shows up in your tail latency.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Slice aliasing | mutating a "copy" changes the original array | `.dup` at the boundary; document ownership |
| Bounds checks off in release | silent out-of-bounds read in `@system` code, or garbage output | `-boundscheck=safeonly` (the release default) plus `@safe` where it matters |
| `@trusted` applied to make code compile | real memory unsafety, and the audit trail says otherwise | keep `@trusted` to a single small function with a stated invariant |
| Null class reference dereferenced | segfault with no message | check before use, or `-check=nullderef=on` while hunting |
| `assert` or contracts used as validation | checks vanish in `-release`, bad input reaches the logic | validate input explicitly; keep asserts for invariants |
| Struct passed by value and mutated in the callee | the caller's struct is unchanged | return the modified struct, or pass `ref` |
| Closure created in a loop | every closure captures the same loop variable; plus one allocation per iteration | capture a copy (`foreach (i; 0 .. n) { auto j = i; ... }`) or hoist the closure |
| `~` string concatenation in a loop | quadratic time and heavy GC pressure | `Appender!string`, `reserve`, then `.data` |
| Appending to an array while holding a slice of it | the slice points into freed memory after reallocation | reserve capacity first, or collect into a separate array |
| `cast` to `immutable` or `shared` and then mutate | undefined behaviour; strings are interned and shared | use `idup`/`to!string`, or keep a single owner |
| Range over a temporary | the range outlives the data it points at | `.array` the result (which copies), or bind the container to a named variable first |
| GC allocation inside a `@nogc` function | compile error, and the usual "fix" is deleting `@nogc` | find the allocation with `-vgc`, then use `Appender`, `scope` buffers or a custom allocator |
| Integer overflow | wraps silently and produces a plausible wrong answer | use `core.checkedint` or widen the type |
| `__gshared` used for per-thread state | data races that only appear under load | `shared` + `synchronized`, or `static` thread-local |
| `catch (Exception)` treated as a catch-all | an `Error` (assert, range error, out of memory) is not an `Exception`, so it escapes and terminates the process | catch `Exception` for recoverable failures; treat `Error` as a bug and let it kill the program |
| `switch` over an enum without `final` | a new enum member silently does nothing | `final switch`, so adding a member fails the build |
| Template-heavy code | minutes-long compiles and large binaries | `-vtemplates` to see instantiation counts; move logic out of templates |
| `dub.selections.json` not committed | CI resolves different dependency versions than the developer | commit the lock file |

## Debugging

`dub build --build=debug` gives you `-g -debug`, which is what gdb and lldb need. Attach with `gdb ./myapp` (or `gdb --args ./myapp arg1`), `break source/app.d:42` or `break mymodule.myfunc`, then `run`, `bt`, `frame N`, `info locals`. D's symbols are mangled but gdb understands them, so `p someVar` and `p *somePtr` work; `-gs` forces stack frames even in optimised builds, at a small cost. On Windows, `-gc` emits C-compatible debug info that the Visual Studio debugger and windbg can read.

An uncaught exception prints a header line naming the type, the file and the line, then a trace: `core.exception.RangeError@source/app.d(12): index [5] is out of bounds for array of length 3`. The first line is the real information — exception type, source location, and for `RangeError` the actual index and length, which usually tells you which assumption was wrong without any further debugging. Frames marked `??` have no debug info; rebuild with `-g` (and without `-release`) to resolve them.

```bash
dub build --build=debug && gdb ./myapp        # symbols, then bt on the crash
dmd -g -debug -checkaction=context app.d      # assert failures print the operand values
dmd -verrors=context app.d                    # compiler carets under the exact token
dmd -vgc app.d                                # every implicit GC allocation, per line
dmd -profile=gc app.d && ./app                # allocation hot spots with call sites
dub test --build=unittest-cov && cat source/*.lst   # line coverage, annotated
dmd -cov -unittest -main app.d && ./app       # same, without dub
# compile-time inspection: pragma(msg, typeof(x)); static assert(false, "here");
```

Three tells that identify the usual culprit: a `RangeError` with a plausible index and a shorter-than-expected length means a slice or a `$`-relative bound computed against the wrong container; a crash that only happens with `-release` means a check was stripped (assert, contract, or bounds check in `@system` code) or an integer now wraps; and corruption that only appears when a `@trusted` function is on the path means a `cast`, an `assumeUnique`, or a slice that outlived its owner.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `core.exception.RangeError@source/app.d(12): index [5] is out of bounds for array of length 3` | an index or slice bound is wrong | fix the bound; keep `@safe` so this stays a throw and not a read of garbage |
| `core.exception.AssertError@source/app.d(7): unittest failure` | a `unittest` block's `assert` failed | the message is empty by default; add a string or use `-checkaction=context` |
| `object.Exception@source/app.d(20): my message` | an uncaught exception terminated the program | catch it, or fix the condition; the header line gives the throw site |
| `core.exception.InvalidMemoryOperationError@(0): Invalid memory operation` | the GC was used while the GC was running, usually from a destructor | move allocation out of destructors, or use `@nogc` there |
| `Error: cannot implicitly convert expression ... of type int to string` | D never converts implicitly between unrelated types | `to!string(x)` from `std.conv`, or an explicit cast for a numeric conversion |
| `Error: undefined identifier 'foo'` | missing import, or a name that is not in scope | add the `import`, or qualify it |
| `Error: no property 'bar' for type 'Foo'` | the member does not exist, or the type is a pointer to it | check the type: `typeof(x)` via `pragma(msg)` is the fast answer |
| `Error: function 'foo' is not callable using argument types (int)` | no overload matches, usually an implicit-conversion assumption | convert at the call site with `to!T` |
| `Error: template instance foo!int does not match template declaration` | the constraint on the template rejects the type | read the constraint; the failing `static if` is the reason |
| `Error: @safe function 'f' cannot call @system function 'g'` | an unsafe operation reached `@safe` code | isolate it in a small `@trusted` wrapper with a stated reason |
| `Error: scope variable 'x' may not be returned` | DIP1000 escape analysis: a `scope` reference outlives its owner | return an owned copy, or drop `scope` and accept the GC |
| `Error: module 'std.foo' is in file 'std/foo.d' which cannot be read` | the import path is wrong or a dependency is missing | fix the `-I` paths, or `dub add` the package |
| `Error: static assert "..." is false` | a compile-time check in a template or a library rejected the instantiation | read the message; it is written for exactly this case |
| `Deprecation: ...` | the feature still works but is scheduled for removal | fix it now; `-de` turns deprecations into errors so CI notices |

## Performance

The cost in D is mostly allocation and instantiation. Every closure, `~`, `array`, `to!string` and `format` allocates through the collector, and a stop-the-world pause in the wrong place is what shows up as tail latency; separately, templates that instantiate per type inflate compile time and binary size, which people often mistake for a runtime problem.

Measure in this order: build with `--build=release-debug` so the profile has symbols, then `perf record -g ./myapp` for time or `-profile=gc` for allocation sites; `-vgc` lists every implicit GC allocation per line and is the fastest way to find the one in a hot loop. Never benchmark a debug build — the difference is routinely 3-10x.

Wins, in the order they usually pay: build with `-release -O -inline` (or `ldc2 -O3`, which optimises better than `dmd`); remove allocations from hot loops with `Appender`, `reserve` and preallocated buffers; mark the hot path `@nogc` so the compiler enforces it; avoid `format`/`to!string` in loops (they allocate and parse); pass large structs by `ref` instead of by value; batch IO through a buffered writer rather than many small writes; and use `std.parallelism` for data-parallel work instead of hand-rolled threads.

A common waste of time is adding `-O3 -inline` and expecting a win on a program whose profile is dominated by GC allocation. The optimiser cannot remove the collector's work, and the same code often gets faster from a single `Appender` substitution than from every flag combined.

## Security

- **Blanket `@trusted`.** A module-level `@trusted:` is how memory-unsafe code enters a codebase that believes it is `@safe`. Keep `@trusted` to one function, one invariant, one comment — that is the entire value of the attribute system.
- **`@system` C-interop code.** `strcpy`, `sprintf` and fixed-size buffers are the classic D breach vector precisely because D makes calling C easy. Prefer `std.string`/`std.format` on D arrays, and bounds-check anything that crosses into C.
- **SQL built by concatenation.** D has no compile-time query type to stop you. Use the driver's placeholders (`?` in `mysql-native`/`vibe.db`) and never interpolate.
- **Casts that break immutability.** `cast(string)` or `assumeUnique` on data that is still shared with another reference lets a later write corrupt interned strings or another thread's view. Use `idup` and give one owner.
- **Shell injection.** `executeShell("cmd " ~ userInput)` parses the value as shell syntax. Use `std.process.execute` with an argv array so nothing is re-parsed.
- **`= void` initialisation.** Marking a buffer `= void` leaves whatever was on the stack or heap in it; if it is written out before being fully filled, that is an information leak. Initialise, or prove the fill covers the whole buffer.
- **Validation that disappears in release.** Assertions and contracts are stripped by `-release`, so any input check written as an `assert` is absent in production. Validate explicitly and return an error.
- **Non-cryptographic randomness for tokens.** `std.random`'s generators are statistically good and cryptographically useless. Use the OS entropy source for anything security-relevant.

## Review checklist

1. `@trusted` appears only on small functions, each with a stated invariant; nothing is blanket-`@trusted`.
2. Every slice that escapes a function is `.dup`ed or documented as a view.
3. No `assert` or contract is doing input validation — those checks do not survive a release build.
4. `final switch` on enums; no `switch` that silently skips a new member.
5. `@nogc` (or a stated reason not to have it) on the latency-critical path, and `-vgc` is clean there.
6. `scope(exit)`/`scope(failure)` handle cleanup instead of duplicated code on each return path.
7. Closures inside loops capture a copy; no per-iteration allocation in a hot path.
8. `dub test` is green and the new `unittest` blocks cover the failure path, not only the success path.
9. `-boundscheck=safeonly` (or stricter) for the release build; nothing relies on a stripped check.
10. `dub lint --style-check` is clean on the changed files, and `dfmt` leaves no diff.
11. `dub.selections.json` is committed and unchanged by the build.
12. The change has been built and run with `--build=release`, not only in debug.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://dlang.org/spec/spec.html](https://dlang.org/spec/spec.html)
