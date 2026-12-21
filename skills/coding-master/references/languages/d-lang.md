# D

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm — imperative, OO, generic via templates, range-based — with static typing, compile-time function evaluation, and a memory-safety subset expressed in function attributes (`@safe`/`@trusted`/`@system`) |
| Runtime or VM | Native, no VM. druntime plus a conservative stop-the-world garbage collector, on by default; `@nogc` and `-betterC` let you opt out entirely |
| Compilers | `dmd` (reference implementation, fastest builds), `ldc2` (LLVM backend, best codegen), `gdc` (GCC backend, good for cross-arch) |
| Package and build tool | `dub` with `dub.json` or `dub.sdl`; the package registry is `code.dlang.org`. No CMake/Meson support of its own |
| Test runner | `dub test`, which compiles with `-unittest` and runs every `unittest { }` block; no third-party runner required |
| Linter | D-Scanner via `dub lint` (`--style-check`, `--syntax-check`), plus the compiler's own `-w`/`-de` |
| Formatter | `dfmt` (`dub run dfmt -- --inplace source/`), configured through `.editorconfig`; no `--check` mode |
| Debugger | `dub build --build=debug` then `gdb` or `lldb` on the binary; `serve-d` for editor-level debugging |
| Profiler | `-profile=gc` for allocation sites, `-vgc` to list GC allocations per line, `-profile=gc` plus `perf`/`callgrind` for time |
| Release cadence | The D2 line ships roughly every two months as `2.1xx`; front-end and druntime/Phobos move together. Check the current version on dlang.org rather than assuming |
| Garbage collector | Conservative, stop-the-world, non-moving; can be paused or disabled with `GC.disable`, and avoided per function with `@nogc` |
| Where it is used | High-performance services (vibe.d), games and audio engines, build tooling and compilers, numerical code, and anywhere a team wants C++-class speed with far less undefined behaviour |

## Snapshot

D is a statically typed, multi-paradigm language with C-like syntax, templates that are compiled rather than erased, compile-time function evaluation, and a memory-safety system expressed in function attributes: code is `@system` by default and becomes `@safe` once the compiler can prove no pointer arithmetic, no `cast` and no uninitialised reads occur, with `@trusted` as the explicit, auditable bridge. Memory is managed by a conservative, stop-the-world garbage collector that is on by default but can be avoided entirely with `@nogc`, scope-based RAII and explicit allocators — and dropped altogether with `-betterC`.

Concurrency is deliberately thin in the language: `shared` data, `synchronized` blocks, `core.thread`, `std.concurrency` message passing, and `std.parallelism` for data parallelism. There is no async/await and no built-in event loop; vibe.d supplies one if you want it.

It compiles to a native executable or shared library and interops with C without a shim — `extern(C)` plus a header import, no bindings generator needed. That is its main draw.

**The ecosystem is small, and you should plan around that.** Phobos (the standard library) is genuinely good: ranges, `std.algorithm`, `std.conv`, `std.format`, `std.json`, `std.process`, `std.socket`, `std.regex`. Beyond it, the package registry holds a few thousand packages against hundreds of thousands on npm or crates.io, many are single-maintainer, and several have had no release in years. There is one production-grade web framework (vibe.d), one serious numerical stack (mir + numir), and no dominant ORM. Editor support is `serve-d` plus one of the D plugins for VS Code, Emacs, Vim or Sublime — functional, not polished. Build tooling is `dub` and nothing else; if your organisation standardises on CMake, you will be shelling out to `dub` or writing your own rules.

The realistic adoption pattern is a single hot component — a parser, a codec, a simulation kernel, a CLI — linked into a larger C or C++ product through `extern(C)`, not a whole product written in D. Teams that try the whole product usually hit a missing library and lose a month.

## Project structure

```text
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

Beginners put `.d` files at the repository root, where `dub` never looks: it compiles `sourcePaths`, which defaults to `source/`, so a root-level file is simply not part of the build. The second mistake is mixing `dub.json` and `dub.sdl` in one project — `dub` reads one recipe and the other becomes a silent source of confusion. The third is leaving `dub.selections.json` out of version control: it is the lock file, and without it CI resolves whatever versions are newest that day.

A fourth, specific to D: modules are files, and the module name must match the path. `source/app/order.d` declaring `module app.order;` works; declaring `module order;` gives a link error or a duplicate-symbol error depending on the day. Subpackages under `source/` are just directories.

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
dmd -de -w source/app.d                             # deprecations and warnings fatal

# debug
dub build --build=debug && gdb ./myapp
```

A recipe, since D puts the test in the source tree:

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

`--build=release` maps to `-O -release -inline -boundscheck=safeonly`. The `-boundscheck=safeonly` part is the one to remember: bounds checks stay on in `@safe` code and disappear in `@system` code. If you want them everywhere, pass `-boundscheck=on` explicitly; if you want them nowhere for speed, `-boundscheck=off` and accept that an out-of-range index is now a memory read.

## Language tour

**Attributes are the type system's second half.** `@safe`, `@trusted`, `@system`, `@nogc`, `pure`, `nothrow`, `@live` and `scope` compose, and the compiler checks them transitively: a `pure nothrow @safe @nogc` function can only call others with at least those guarantees.

```d
@safe pure nothrow @nogc
int checksum(const(int)[] data)
{
    int h = 0;
    foreach (b; data) h = h * 31 + b;
    return h;
}
```

Try to make that function allocate, call `writeln`, or index a raw pointer and the compiler refuses. That is the point: the attributes are a proof you carry, not a comment.

**Templates are the dispatch mechanism.** `static if`, `is(T == ...)`, `__traits` and `mixin` replace runtime reflection.

```d
string describe(T)(T value)
{
    static if (is(T : double))                  return "float";
    else static if (is(T : long))               return "integer";
    else static if (__traits(compiles, value.length)) return "sequence";
    else                                        return "other";
}

static assert(describe(1.5) == "float");
static assert(describe("abc") == "sequence");
```

`__traits` is the introspection API: `allMembers`, `hasMember`, `identifier`, `getMember`, `compiles`. `static assert(__traits(compiles, expr))` is how you assert a capability at compile time, and it is used constantly in Phobos to reject an instantiation with a readable message instead of a template backtrace.

**Compile-time function evaluation.** Any function callable at compile time can be, marked by `enum` or `static` context:

```d
enum factorial(int n) = n <= 1 ? 1 : n * factorial(n - 1);
static assert(factorial(10) == 3_628_800);

string makeTable()
{
    import std.conv : to;
    string s = "immutable int[4] squares = [";
    foreach (i; 0 .. 4) s ~= (i * i).to!string ~ ",";
    return s ~ "];";
}

mixin(makeTable());          // compiles the generated declaration into this module
static assert(squares[3] == 9);
```

CTFE is genuinely useful — lookup tables, regex compilation, serialisation codecs — and also genuinely capable of turning a 2-second build into a 90-second one.

**Ranges are the iteration protocol.** A range is anything with `empty`, `front` and `popFront`; `std.algorithm` composes over them lazily, so a pipeline allocates once at the end.

```d
import std.algorithm : filter, map, sum;
import std.array : array;
import std.range : iota;

auto total = iota(1, 100)
    .filter!(n => n % 3 == 0)
    .map!(n => n * n)
    .sum;              // no allocation at all
```

**Contracts** are `in`/`out`/`invariant`, and they are for internal invariants only — `-release` strips them.

```d
int div(int a, int b)
in (b != 0, "division by zero")
out (r; r * b <= a)
{
    return a / b;
}
```

**Slices are views.** `arr[1 .. $]` aliases `arr`; there is no copy and no reference count. `arr.dup` copies, `arr.idup` copies to `immutable`. Getting this wrong is the most common logic bug in D code written by people arriving from a language with value semantics.

## Common tasks, with code

A complete program: parse a small config, aggregate, print, with `unittest` blocks in the same file.

```d
// source/app.d
module app;

import std.algorithm : filter, map, sort, sum, uniq;
import std.array : array, split;
import std.conv : to, ConvException;
import std.stdio : byLine, stdin, writeln;
import std.string : strip;

struct Sample
{
    string host;
    double latencyMs;

    static Sample parse(string line)
    in (!line.empty, "empty line")
    {
        auto parts = line.split('\t');
        if (parts.length != 2)
            throw new ConvException("expected 2 tab-separated fields: " ~ line);
        return Sample(parts[0].strip, parts[1].strip.to!double);
    }
}

/// Median of a non-empty slice; sorts a copy so the caller's data is untouched.
double median(const(double)[] values)
in (!values.empty, "median of an empty range")
{
    auto sorted = values.dup.sort.release;
    const mid = sorted.length / 2;
    return sorted.length % 2 ? sorted[mid]
                             : (sorted[mid - 1] + sorted[mid]) / 2.0;
}

int run(string[] lines)
{
    Sample[] samples;
    foreach (line; lines)
    {
        if (line.strip.empty) continue;
        samples ~= Sample.parse(line);
    }

    foreach (group; samples.map!(s => s.host).array.sort.uniq)
    {
        auto lat = samples
            .filter!(s => s.host == group)
            .map!(s => s.latencyMs)
            .array;
        writeln(group, "\tn=", lat.length,
                "\tp50=", median(lat),
                "\tmean=", lat.sum / lat.length);
    }
    return 0;
}

void main(string[] args)
{
    if (args.length > 1)
        run(args[1 .. $]);
    else
        run(stdin.byLine.array);
}

unittest
{
    auto s = Sample.parse("api-1\t12.5");
    assert(s.host == "api-1");
    assert(s.latencyMs == 12.5);

    assert(median([3.0, 1.0, 2.0]) == 2.0);
    assert(median([4.0, 1.0, 3.0, 2.0]) == 2.5);
}

unittest
{
    import std.exception : assertThrown;
    double[] empty;
    assertThrown!ConvException(Sample.parse("only-one-field"));
    assertThrown!Error(median(empty));
}
```

Note the second `unittest` block: `assertThrown!Error` catches the contract violation, which only works because contracts are on in a debug build. That test is exactly the kind that silently disappears under `-release` — which is why contract tests belong in the debug-only configuration and explicit validation belongs in the code path.

Build and test sequence:

```bash
dub init -n app
# drop the code above into source/app.d, add the uniq import
dub test                              # runs both unittest blocks
dub build --build=release-debug && perf record -g ./app
dub run -- data.tsv
```

Every symbol comes from an explicit selective import, which is the house style: `import std.algorithm : filter, map, sort, sum, uniq;` and so on. A missing one is reported as `Error: undefined identifier 'uniq'`, which is D's way of saying you forgot a name in the import list.

C interop, which is the reason many people are here at all:

```d
extern (C) nothrow @nogc:
    int sqlite3_open(const char* filename, void** db);
    int sqlite3_close(void* db);

void example()
{
    void* db;
    if (sqlite3_open("data.db", &db) != 0)
        throw new Exception("cannot open database");
    scope (exit) sqlite3_close(db);   // runs on return and on exception
}
```

`scope (exit)` is the D equivalent of a `finally`, without the block nesting. `scope (success)` and `scope (failure)` give you the other two cases, and they run on every exit path including `return` and unwinding.

## Idioms that matter

- Write `@safe` by default and let `@trusted` be rare and commented. The compiler's proof is the only memory-safety guarantee you have, and every blanket `@trusted` on a module deletes it.
- Treat a slice as a view, never as a copy. `arr[1 .. $]` aliases `arr`; `.dup` (or `.idup` for immutable) is what makes it independent.
- Use `scope(exit)` / `scope(success)` / `scope(failure)` for cleanup instead of a `try`/`finally` at the end of a long function; they run on every exit path.
- Prefer ranges and `std.algorithm` pipelines to index loops: `arr.filter!(a => a.active).map!(a => a.id).array` is lazy until `.array`, so it allocates once, not per step.
- Put `unittest` blocks next to the code they test. They compile out of release builds, run under `dub test`, and cost nothing at runtime — the cheapest test infrastructure of any language here.
- Use `in`/`out`/`invariant` contracts for *internal* invariants only; they are stripped by `-release`, so they are not input validation.
- Reach for `static if`, `__traits` and `mixin` instead of runtime reflection: template instantiation is the dispatch mechanism, and it costs nothing at run time.
- Use `final switch` on an enum so a missing case is a compile error rather than a silently skipped branch.
- Distinguish `Nullable!T` (for structs) from class references, which are already nullable — and check class references explicitly, since a null dereference is a segfault, not an exception.
- Iterate with `foreach (ref x; arr)` when you intend to mutate, and `foreach (x; arr)` when you do not; the difference is a copy per element.
- Build strings with `Appender!string` or `std.array.appender`; `a ~ b ~ c` in a loop reallocates and re-copies the whole string each time.
- Mark latency-critical code `@nogc` early. It is far cheaper to keep a function allocation-free from the start than to retrofit it after the collector shows up in your tail latency.

Before and after, on the two idioms that bite hardest:

```d
// before: quadratic, one allocation per iteration, GC pressure proportional to n^2
string joinAll(string[] parts)
{
    string out_;
    foreach (p; parts) out_ ~= p ~ ",";
    return out_;
}

// after: one buffer, amortised growth, and it can be made @nogc with a custom allocator
string joinAll(string[] parts)
{
    import std.array : appender;
    auto buf = appender!string();
    buf.reserve(parts.length * 8);
    foreach (p; parts) { buf.put(p); buf.put(','); }
    return buf.data;
}
```

```d
// before: a copy per element, and the mutation is lost
void bump(int[] xs) { foreach (x; xs) x += 1; }

// after
void bump(int[] xs) { foreach (ref x; xs) x += 1; }
```

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Slice aliasing | Mutating a "copy" changes the original array | `.dup` at the boundary; document ownership |
| Bounds checks off in release | Silent out-of-bounds read in `@system` code, or garbage output | `-boundscheck=safeonly` (the release default) plus `@safe` where it matters |
| `@trusted` applied to make code compile | Real memory unsafety, and the audit trail says otherwise | Keep `@trusted` to a single small function with a stated invariant |
| Null class reference dereferenced | Segfault with no message | Check before use, or `-check=nullderef=on` while hunting |
| `assert` or contracts used as validation | Checks vanish in `-release`, bad input reaches the logic | Validate input explicitly; keep asserts for invariants |
| Struct passed by value and mutated in the callee | The caller's struct is unchanged | Return the modified struct, or pass `ref` |
| Closure created in a loop | Every closure captures the same loop variable; plus one allocation per iteration | Capture a copy (`auto j = i;`) or hoist the closure |
| `~` string concatenation in a loop | Quadratic time and heavy GC pressure | `Appender!string`, `reserve`, then `.data` |
| Appending to an array while holding a slice of it | The slice points into freed memory after reallocation | Reserve capacity first, or collect into a separate array |
| `cast` to `immutable` or `shared` and then mutate | Undefined behaviour; strings are interned and shared | Use `idup`/`to!string`, or keep a single owner |
| Range over a temporary | The range outlives the data it points at | `.array` the result (which copies), or bind the container to a named variable first |
| GC allocation inside a `@nogc` function | Compile error, and the usual "fix" is deleting `@nogc` | Find the allocation with `-vgc`, then use `Appender`, `scope` buffers or a custom allocator |
| Integer overflow | Wraps silently and produces a plausible wrong answer | Use `core.checkedint` or widen the type |
| `__gshared` used for per-thread state | Data races that only appear under load | `shared` + `synchronized`, or `static` thread-local |
| `catch (Exception)` treated as a catch-all | An `Error` (assert, range error, out of memory) is not an `Exception`, so it escapes and terminates the process | Catch `Exception` for recoverable failures; treat `Error` as a bug and let it kill the program |
| `switch` over an enum without `final` | A new enum member silently does nothing | `final switch`, so adding a member fails the build |
| Template-heavy code | Minutes-long compiles and large binaries | `-vtemplates` to see instantiation counts; move logic out of templates |
| `dub.selections.json` not committed | CI resolves different dependency versions than the developer | Commit the lock file |
| Module name does not match the file path | `Error: module app.order is in file 'app/order.d' which cannot be read`, or a duplicate-symbol link error | Rename the module or move the file; `dub` maps modules to paths under `source/` |
| A dependency that no longer builds on your compiler | Phobos or a package changed under you after `dub upgrade` | Pin the version in the recipe, and keep `dub.selections.json` in git |

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `core.exception.RangeError@source/app.d(12): index [5] is out of bounds for array of length 3` | An index or slice bound is wrong | Fix the bound; keep `@safe` so this stays a throw and not a read of garbage |
| `core.exception.AssertError@source/app.d(7): unittest failure` | A `unittest` block's `assert` failed | The message is empty by default; add a string or use `-checkaction=context` |
| `object.Exception@source/app.d(20): my message` | An uncaught exception terminated the program | Catch it, or fix the condition; the header line gives the throw site |
| `core.exception.InvalidMemoryOperationError@(0): Invalid memory operation` | The GC was used while the GC was running, usually from a destructor | Move allocation out of destructors, or use `@nogc` there |
| `Error: cannot implicitly convert expression ... of type int to string` | D never converts implicitly between unrelated types | `to!string(x)` from `std.conv`, or an explicit cast for a numeric conversion |
| `Error: undefined identifier 'foo'` | Missing import, or a name not in scope | Add the `import`, or qualify it |
| `Error: no property 'bar' for type 'Foo'` | The member does not exist, or the type is a pointer to it | Check the type: `pragma(msg, typeof(x))` is the fast answer |
| `Error: function 'foo' is not callable using argument types (int)` | No overload matches, usually an implicit-conversion assumption | Convert at the call site with `to!T` |
| `Error: template instance foo!int does not match template declaration` | The constraint on the template rejects the type | Read the constraint; the failing `static if` is the reason |
| `Error: @safe function 'f' cannot call @system function 'g'` | An unsafe operation reached `@safe` code | Isolate it in a small `@trusted` wrapper with a stated reason |
| `Error: scope variable 'x' may not be returned` | DIP1000 escape analysis: a `scope` reference outlives its owner | Return an owned copy, or drop `scope` and accept the GC |
| `Error: module 'std.foo' is in file 'std/foo.d' which cannot be read` | The import path is wrong or a dependency is missing | Fix the `-I` paths, or `dub add` the package |
| `Error: static assert "..." is false` | A compile-time check in a template or a library rejected the instantiation | Read the message; it is written for exactly this case |
| `Deprecation: ...` | The feature still works but is scheduled for removal | Fix it now; `-de` turns deprecations into errors so CI notices |

## Debugging

`dub build --build=debug` gives you `-g -debug`, which is what gdb and lldb need. Attach with `gdb ./myapp` (or `gdb --args ./myapp arg1`), `break source/app.d:42` or `break app.myfunc`, then `run`, `bt`, `frame N`, `info locals`. D's symbols are mangled but gdb understands them, so `p someVar` and `p *somePtr` work; `-gs` forces stack frames even in optimised builds, at a small cost. On Windows, `-gc` emits C-compatible debug info that the Visual Studio debugger and windbg can read.

An uncaught exception prints a header line naming the type, the file and the line, then a trace: `core.exception.RangeError@source/app.d(12): index [5] is out of bounds for array of length 3`. The first line is the real information — exception type, source location, and for `RangeError` the actual index and length, which usually tells you which assumption was wrong without further debugging. Frames marked `??` have no debug info; rebuild with `-g` (and without `-release`) to resolve them.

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

`-checkaction=context` is the single most valuable debugging flag in D and almost nobody enables it by default: it changes `assert(x == y)` failures from "unittest failure" to a message containing both operand values.

Three tells that identify the usual culprit: a `RangeError` with a plausible index and a shorter-than-expected length means a slice or a `$`-relative bound computed against the wrong container; a crash that only happens with `-release` means a check was stripped (assert, contract, or bounds check in `@system` code) or an integer now wraps; and corruption that only appears when a `@trusted` function is on the path means a `cast`, an `assumeUnique`, or a slice that outlived its owner.

There is no D-level memory sanitiser equivalent to `compute-sanitizer`; if you suspect a lifetime bug, build with `-fsanitize=address` through `ldc2` (`ldc2 -fsanitize=address`) or `gdc`, both of which forward to the LLVM/GCC sanitisers.

## Performance

The cost in D is mostly allocation and instantiation. Every closure, `~`, `array`, `to!string` and `format` allocates through the collector, and a stop-the-world pause in the wrong place is what shows up as tail latency; separately, templates that instantiate per type inflate compile time and binary size, which people often mistake for a runtime problem.

Measure in this order: build with `--build=release-debug` so the profile has symbols, then `perf record -g ./myapp` for time or `-profile=gc` for allocation sites; `-vgc` lists every implicit GC allocation per line and is the fastest way to find the one in a hot loop. Never benchmark a debug build — the difference is routinely 3-10x.

Wins, in the order they usually pay: build with `-release -O -inline` (or `ldc2 -O3`, which optimises better than `dmd`); remove allocations from hot loops with `Appender`, `reserve` and preallocated buffers; mark the hot path `@nogc` so the compiler enforces it; avoid `format`/`to!string` in loops (they allocate and parse); pass large structs by `ref` instead of by value; batch IO through a buffered writer rather than many small writes; and use `std.parallelism` for data-parallel work instead of hand-rolled threads.

A common waste of time is adding `-O3 -inline` and expecting a win on a program whose profile is dominated by GC allocation. The optimiser cannot remove the collector's work, and the same code often gets faster from a single `Appender` substitution than from every flag combined.

The other D-specific performance trap: `-release` changes semantics, so a benchmark that only runs in release is benchmarking code paths you have never tested. Keep a `release-debug` configuration that has both the optimisation and the symbols, and run the test suite against it as well as against plain debug.

## Interop and FFI

`extern(C)` is the default calling convention for the platform's C ABI when you mark it, and the binding is written by hand or generated by `dstep` from headers:

```d
extern (C) @nogc nothrow:
    struct timespec { long tv_sec; long tv_nsec; }
    int clock_gettime(int clk_id, timespec* tp);

enum CLOCK_MONOTONIC = 1;

long nowNanos()
{
    timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts) != 0) return 0;
    return ts.tv_sec * 1_000_000_000L + ts.tv_nsec;
}
```

**ImportC** goes further: current `dmd` and `ldc2` can `import` a C header directly and compile it as D, which removes the binding step for simple headers. It does not handle every macro or compiler extension, so check your header compiles under it before committing to the approach.

**`extern(C++)`** works for classes and free functions with matching mangling, but the mangling is compiler-specific: a D object compiled with `dmd` links against C++ built by `gcc` only in restricted cases, and virtual inheritance, templates and exceptions across the boundary are where it stops being worth it. In practice, C++ interop means a thin `extern(C)` façade on both sides.

**`-betterC`** drops druntime and Phobos entirely: no GC, no module constructors, no `TypeInfo`, no exceptions, no associative arrays, no `string` slicing helpers from Phobos. What remains is a language that looks like C with templates, `scope(exit)`, ranges that work on arrays, and `@safe`. It is the right mode for a library embedded in a C project and the wrong mode for an application.

Calling out from D to a shared library uses `extern(C)` plus the normal linker flags; there is no `dlopen` magic required, though `core.sys.posix.dlfcn` exists if you want it at runtime.

## Security

- **Blanket `@trusted`.** A module-level `@trusted:` is how memory-unsafe code enters a codebase that believes it is `@safe`. Keep `@trusted` to one function, one invariant, one comment — that is the entire value of the attribute system.
- **`@system` C-interop code.** `strcpy`, `sprintf` and fixed-size buffers are the classic D breach vector precisely because D makes calling C easy. Prefer `std.string`/`std.format` on D arrays, and bounds-check anything that crosses into C.
- **SQL built by concatenation.** D has no compile-time query type to stop you. Use the driver's placeholders (`?` in `mysql-native`/`vibe.db`) and never interpolate.
- **Casts that break immutability.** `cast(string)` or `assumeUnique` on data that is still shared with another reference lets a later write corrupt interned strings or another thread's view. Use `idup` and give one owner.
- **Shell injection.** `executeShell("cmd " ~ userInput)` parses the value as shell syntax. Use `std.process.execute` with an argv array so nothing is re-parsed.
- **`= void` initialisation.** Marking a buffer `= void` leaves whatever was on the stack or heap in it; if it is written out before being fully filled, that is an information leak. Initialise, or prove the fill covers the whole buffer.
- **Validation that disappears in release.** Assertions and contracts are stripped by `-release`, so any input check written as an `assert` is absent in production. Validate explicitly and return an error.
- **Non-cryptographic randomness for tokens.** `std.random`'s generators are statistically good and cryptographically useless. Use the OS entropy source (`/dev/urandom` via `std.stdio.File`, or `getrandom` through `core.sys.posix`) for anything security-relevant.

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
13. Every new dependency is actually maintained — check its last release date and whether it builds against your compiler, because in a registry this size an abandoned package is the normal case, not the exception.
14. Module names match file paths, and every new module is reachable from `source/`.

## Primary sources and version checks

- [D language specification](https://dlang.org/spec/spec.html)
- [Phobos standard library reference](https://dlang.org/phobos/)
- [D downloads and current release](https://dlang.org/download.html)
- [Garbage collector interface and behaviour](https://dlang.org/spec/garbage.html)
- [Function attributes and the safe subset](https://dlang.org/spec/function.html)
- [dub package manager documentation](https://dub.pm/)
