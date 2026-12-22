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

**Classes, interfaces and `alias this`.** A `class` is a reference type with single inheritance and multiple interfaces; `interface` methods are abstract by default; `abstract class` cannot be instantiated; `final` on a method stops overriding, and `final` on a class stops inheritance (which also lets the compiler devirtualise). `alias this` gives implicit conversion to a member, and it is the standard way to write a wrapper that behaves like what it wraps:

```d
struct Meters
{
    double value;
    alias value this;              // Meters + 1.0 compiles; so does writeln(m)
    Meters opBinary(string op)(Meters rhs) const
        if (op == "+" || op == "-")
        { mixin("return Meters(value " ~ op ~ " rhs.value);"); }
}
```

**`inout`** is the const-transitivity marker that makes a function return the same constness it was given: `inout(int)[] first(inout(int)[] a)` returns `int[]` for an `int[]` argument and `const(int)[]` for a `const` one. Without it you either write two overloads or lose constness, which is why Phobos uses it heavily.

**Exceptions** are classes derived from `Throwable`, split into `Exception` (recoverable, catchable) and `Error` (a bug: assert failure, range error, out of memory). `catch (Exception e)` does not catch an `Error` and should not — an `Error` means the program is in an undefined state, and swallowing it converts a crash into silent corruption. `scope(failure)` is the local cleanup hook; `nothrow` functions may not throw at all, which is what makes them callable from `@nogc` and `-betterC` code.

**`@property`** on a getter or setter makes `x.y` call it without parentheses; use it for genuine field-like access only, because it is invisible at the call site and D's UFCS (`value.func(args)` for `func(value, args)`) already makes free functions read like methods.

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

A second complete example, since the shape repeats: read JSON lines, validate, emit a summary, with the test in the same file.

```d
// source/report.d
module report;

import std.algorithm : filter, map, sort, sum;
import std.array : array;
import std.conv : to;
import std.exception : enforce;
import std.json : JSONValue, parseJSON;
import std.stdio : writeln;

struct Reading
{
    string sensor;
    double celsius;

    static Reading fromJson(JSONValue v)
    {
        enforce(v.type == JSONType.object, "reading must be an object");
        return Reading(v["sensor"].str, v["celsius"].to!double);
    }
}

double[] valuesFor(const(Reading)[] rs, string sensor)
{
    return rs.filter!(r => r.sensor == sensor).map!(r => r.celsius).array;
}

unittest
{
    auto r = Reading.fromJson(parseJSON(`{"sensor":"a","celsius":21.5}`));
    assert(r.sensor == "a");
    assert(r.celsius == 21.5);

    import std.exception : assertThrown;
    assertThrown!Exception(Reading.fromJson(parseJSON(`[1,2]`)));
}
```

`enforce` is the idiom to remember: it is `if (!cond) throw new Exception(msg)`, and it is the right tool for input validation precisely because it is *not* an `assert` and therefore survives `-release`. Every place you would reach for `assert` on untrusted input, use `enforce` instead.

A test double for the same module, without a framework:

```d
interface Clock { long nowNanos(); }

struct FixedClock : Clock
{
    long t;
    long nowNanos() const { return t; }
}

unittest
{
    auto clock = FixedClock(1_000);
    assert(clock.nowNanos() == 1_000);
}
```

Pass `Clock` as an interface parameter rather than reading the clock inside the function, and the test needs no mocking library — D's `unittest` blocks have no fixture, no attribute and no runner, so the cheapest design is the one that takes its dependencies as arguments.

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
| `shared` data accessed without a cast | Compile error now, or a data race if you cast it away and mutate | `synchronized`, `core.atomic`, or `std.concurrency` message passing — never `cast(int[])sharedArr` and write |
| Fibers blocked by a synchronous call | A vibe.d server that stops answering under load with one core busy | Use the driver's async API (`vibe.core.net`), not `std.net.curl` or blocking file I/O, inside a request handler |
| `immutable` string built by `cast` | Corruption of interned literals, or a crash in an unrelated module | Build with `idup` or `to!string`, and let the compiler prove the transition |
| Template constraint failure reported as a wall of text | Instantiation error hundreds of lines deep, with no mention of your type | Add `static assert` with a message at the entry point; read from the last frame that mentions your module |
| `pure` function made impure by a `writeln` left in | Compile error in a caller three modules away | Remove the debug print; `debug` blocks are stripped and do not affect purity |
| `-release` build with `assert` doing validation | Untrusted input reaches the logic; a crash becomes corruption | `enforce` from `std.exception` for anything that validates input |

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
| `Error: cannot implicitly convert expression ... of type shared(int) to int` | Shared data needs an explicit, auditable transition | `core.atomic.atomicLoad`, a `synchronized` block, or message passing |
| `Error: function 'f' is not nothrow` | A `nothrow` function calls something that can throw | Wrap the call in `try`/`catch` inside the `nothrow` function, or drop the attribute |
| `Error: pure function 'f' cannot access mutable static data` | A `pure` function touches global state | Pass the state in, or drop `pure` and lose the optimisations |
| `Error: escaping reference to local variable 'x'` | DIP1000: a pointer or slice outlives its stack frame | Return an owned copy, or restructure so the lifetime is visible |
| `Error: template 'x' is not a template declaration, it is a ...` | The name resolves to something other than a template | Qualify the name, or check for a name collision with a local |
| `Error: no identifier for declarator 'x'` | A declaration missing a name, often from a bad `mixin` expansion | Print the generated code with `pragma(msg, generatedString)` |
| `object.Exception@...: <message>` with no trace | Built without `-g`, or the exception was caught and rethrown without context | Build with `-g`, and use `Throwable.next` chaining rather than rethrowing a new exception |
| `Error: unable to read module 'std/x'` after a `dub` upgrade | A dependency dropped or renamed a module | Pin the dependency, then migrate; check the package's changelog |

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

### A worked session: a `RangeError` that only appears in production

Symptom: one request in a thousand returns a 500, the log line is `core.exception.RangeError@source/app.d(63): index [17] is out of bounds for array of length 17`, and it never reproduces locally.

```bash
# 1. get the operand values, not just "unittest failure"
dmd -g -debug -checkaction=context -unittest -main source/app.d

# 2. find the allocation sites and confirm the buffer is what you think
dmd -g -vgc source/app.d            # implicit GC allocations, per line
gdb --args ./app --input replay.json
#   (gdb) break app.d:63
#   (gdb) run
#   (gdb) p index
#   (gdb) p data.length
#   (gdb) bt
```

The index is 17 against a length of 17, so the bound is `<=` where it should be `<`, or the slice was taken with `$` against a container that changed. Two tells narrow it further: if the length varies between runs with the same input, something is appending to the array while a slice into it is still live (the slice points at the old block after a reallocation); if the length is always one less than expected, a `split` or a `byLine` dropped a trailing empty element.

```bash
# 3. if it smells like a lifetime bug rather than an index bug
ldc2 -g -fsanitize=address source/app.d -of=app-asan && ./app-asan --input replay.json
```

AddressSanitizer turns a use-after-reallocation into an immediate report with both the free and the use stack, which is exactly the pair gdb cannot give you after the fact. Then fix the cause, not the symptom: `reserve` before the loop, or collect into a separate array, and add the `unittest` that would have caught it — a test at the boundary length (0, 1, and the exact buffer size) is the one that reproduces these.

The third family is DIP1000: build with `-preview=dip1000` in CI, not just locally. `Error: scope variable 'x' may not be returned` at compile time is infinitely cheaper than a segfault, and the flag is off by default, which is why the class of bug survives in codebases that believe they are `@safe`.

## Performance

The cost in D is mostly allocation and instantiation. Every closure, `~`, `array`, `to!string` and `format` allocates through the collector, and a stop-the-world pause in the wrong place is what shows up as tail latency; separately, templates that instantiate per type inflate compile time and binary size, which people often mistake for a runtime problem.

Measure in this order: build with `--build=release-debug` so the profile has symbols, then `perf record -g ./myapp` for time or `-profile=gc` for allocation sites; `-vgc` lists every implicit GC allocation per line and is the fastest way to find the one in a hot loop. Never benchmark a debug build — the difference is routinely 3-10x.

Wins, in the order they usually pay: build with `-release -O -inline` (or `ldc2 -O3`, which optimises better than `dmd`); remove allocations from hot loops with `Appender`, `reserve` and preallocated buffers; mark the hot path `@nogc` so the compiler enforces it; avoid `format`/`to!string` in loops (they allocate and parse); pass large structs by `ref` instead of by value; batch IO through a buffered writer rather than many small writes; and use `std.parallelism` for data-parallel work instead of hand-rolled threads.

A before/after on the change that most often pays, measured rather than argued:

```bash
# before: debug-ish build, GC-heavy formatting in the loop
dmd -O source/app.d && perf stat -e task-clock,page-faults ./app
#   task-clock  4,120 ms

# after: release with the right backend, allocation removed, checks scoped
ldc2 -O3 -release -boundscheck=safeonly -mcpu=native source/app.d -of=app-fast
perf stat -e task-clock,page-faults ./app-fast
#   task-clock  890 ms
```

The flags are half of that 4.6x. `ldc2 -O3 -mcpu=native` lets LLVM use the host's vector units, which `dmd`'s backend does not do aggressively; `-release` removes contracts and `assert`s; `-boundscheck=safeonly` keeps checks in `@safe` code. `-mcpu=native` is wrong for a binary you distribute — use `-mcpu=haswell` or similar for anything you ship.

Then measure the allocation side separately, because the two optimisations are independent: `-profile=gc` prints the call sites that allocate, and `-vgc` prints every implicit allocation per line at compile time. A program whose profile is dominated by GC will not get faster from `-O3`, and a program with no allocations in the hot loop will not get faster from `@nogc` either. Run both measurements before choosing which one to chase.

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

A `-betterC` build, end to end, since the flags are the part people get wrong:

```bash
# the library: no druntime, no GC, no module ctors
dmd -betterC -c -O -release src/codec.d -of=build/codec.o
ar rcs build/libcodec.a build/codec.o

# the consumer: plain C, links the archive plus nothing else
cc -O2 main.c build/libcodec.a -o app
```

Two things to know before committing to `-betterC`: the D side cannot use `string` literals as `string` (they become `immutable(char)[]`, which needs druntime for slicing helpers — use `const(char)*` or a `(ptr, len)` struct in the exported API), and a `-betterC` object must not be linked into a program that also links druntime with a different version, because the module-info symbols collide. Export a C ABI with `extern(C) nothrow @nogc` and pass plain structs by pointer; that boundary is what keeps the two runtimes from meeting.

## Concurrency and parallelism

D gives you three concurrency models and no opinion about which to use: shared memory with `shared` and `synchronized`, message passing with `std.concurrency`, and data parallelism with `std.parallelism`. There is no `async`/`await` in the language — vibe.d implements one with fibers, and that difference matters when you call a blocking function inside a request handler.

**Shared memory.** A `shared` variable can only be touched through a cast, an atomic, or a `synchronized` block. The cast is the escape hatch and the bug: `cast(int[])sharedArray` followed by a write is a data race the compiler cannot see. `synchronized (mutex)` is a monitor; `core.atomic.atomicOp!"+="(counter, 1)` is the lock-free primitive; `core.sync.mutex.Mutex` is a plain lock for cases where the object is not itself the monitor. With `-preview=nosharedaccess` (DIP1035) the compiler refuses unshared access to shared data outright, which turns the race into a compile error — worth enabling on new code even though it makes old code complain.

**Message passing.** `std.concurrency.spawn` starts a thread with its own `Tid`, `receive` pulls a typed message, `send(tid, msg)` pushes one. This is the model that scales without locks, and it has one hard rule: a message may not contain unshared references to GC memory, because two threads would then own the same allocation. Sending an `int`, a `string` (immutable, therefore safe), or a `struct` of value types is fine; sending a mutable array requires `cast(shared)` and a protocol for who reads it.

```d
import std.concurrency;
import std.stdio : writeln;

void worker()
{
    while (true)
    {
        receive(
            (int n) { ownerTid.send(n * n); },
            (string stop) { if (stop == "stop") return; },
        );
    }
}

void main()
{
    auto w = spawn(&worker);
    foreach (i; 0 .. 5) w.send(cast(int) i);
    foreach (i; 0 .. 5) writeln(receiveOnly!int);
    w.send("stop");
}
```

**Data parallelism.** `std.parallelism` is the pragmatic option for CPU-bound work over a range:

```d
import std.parallelism : taskPool, parallel, amap;
import std.algorithm : sum;
import std.range : iota;

// parallel foreach: the loop body runs on the pool, one chunk per worker
auto total = 0L;
foreach (i; parallel(iota(0, 1_000_000))) total += i * i;   // not safe: shared accumulator

// the correct form: reduce through the library, not through a shared variable
auto safeTotal = iota(0, 1_000_000).amap!(i => cast(long) i * i).sum;
```

The first version in that block is the classic mistake, shown deliberately: `parallel` distributes the loop but `total +=` is a shared mutable write across threads. Use `amap`/`map` plus a reduction, or `taskPool.reduce`. `taskPool.workerLocalStorage` gives each worker a private slot when you need a per-thread accumulator with a defined merge step, and `taskPool.totalCPUs`/`defaultPoolThreads` are what you tune rather than raw thread counts.

Two D-specific traps. First, **fibers are not threads**: vibe.d schedules many fibers on one thread, so a blocking call (`Thread.sleep`, synchronous socket read, `std.file.read` on a slow mount) blocks every fiber on that thread. Use the driver's async API inside a handler. Second, **the GC is stop-the-world and global**: a thread allocating heavily in a loop pauses every other thread, so a worker pool that allocates per item serialises on collection. Preallocate per worker, or make the hot path `@nogc`.

## Metaprogramming in practice

The compile-time layer is D's main differentiator and its main source of unreadable code. Four tools cover most of what you actually need: `static foreach` over members, `__traits` for introspection, `mixin` for generating code from a string, and `opDispatch` for catching names that do not exist.

**Reflection without a runtime.** `__traits(allMembers, T)` gives the member names as a compile-time tuple; `__traits(getMember, obj, name)` reaches the member; `std.traits.FieldNameTuple` and `fields` give the fields. That is enough to write a serialiser, a comparator or a `toString` that stays in sync with the struct:

```d
import std.conv : to;
import std.traits : FieldNameTuple, fields;

string toJson(T)(T value)
{
    string out_ = "{";
    static foreach (i, name; FieldNameTuple!T)
    {{
        static if (i > 0) out_ ~= ",";
        out_ ~= `"` ~ name ~ `":` ~ to!string(__traits(getMember, value, name));
    }}
    return out_ ~ "}";
}

struct Point { double x; double y; }
static assert(toJson(Point(1, 2)) == `{"x":1,"y":2}`);
```

Note the doubled braces in the `static foreach` body: the outer pair is the compile-time loop, the inner pair is the runtime block it emits. Getting that wrong produces an error about `static foreach` in a function scope, and the fix is the extra pair — a piece of syntax nobody guesses.

**`mixin` and token strings.** `mixin("int x = 1;")` compiles a string as code; `q{ ... }` captures source as a token string, so a generator can be written in D and still be syntax-checked. `mixin template` is the packaged form: a template body that is pasted into the instantiation site, with its own scope, which is how `opCmp`/`opEquals` boilerplate gets generated.

```d
mixin template Comparable()
{
    int opCmp(ref const typeof(this) rhs) const
    {
        static foreach (name; FieldNameTuple!(typeof(this)))
            if (__traits(getMember, this, name) != __traits(getMember, rhs, name))
                return __traits(getMember, this, name) < __traits(getMember, rhs, name) ? -1 : 1;
        return 0;
    }
}

struct Version_ { int major; int minor; mixin Comparable!(); }
static assert(Version_(1, 2) < Version_(1, 3));
```

**`opDispatch`** catches member access that does not resolve, which is how a config object or a dynamic proxy is written:

```d
struct Config
{
    string[string] values;
    auto opDispatch(string key)() const
    {
        static if (key == "port") return values["port"].to!int;
        else return values[key];
    }
}

auto c = Config(["host": "localhost", "port": "8080"]);
assert(c.host == "localhost");
assert(c.port == 8080);
```

Two costs to keep in view. Compile time: every instantiation is real work, and a template that instantiates per type multiplies it — `-vtemplates` prints instantiation counts per template, and a build that went from 3 to 40 seconds usually has one template to blame. Binary size: each instantiation is emitted code, so a generic function used with 200 types is 200 copies. Move logic out of the template into a non-template helper that takes a `void[]` or a type-erased interface when the per-type part is small.

The debugging tools for this layer are all compile-time: `pragma(msg, expr)` prints during compilation (and `pragma(msg, typeof(x))` is the fastest way to find out what a range pipeline actually returns), `static assert(cond, "message")` fails the build with your message instead of a template backtrace, and `__traits(compiles, expr)` lets you branch on whether an expression would compile — which is how Phobos rejects a bad instantiation with a readable sentence.

## Style and conventions

D's own style is consistent enough that deviating costs you review comments; `dfmt` and D-Scanner enforce most of it mechanically.

| Element | Convention | Example |
|---|---|---|
| Module | lowercase, dotted, matches path | `module app.order;` |
| Type, template parameter | `PascalCase`; `T`, `U`, `Range` | `struct Sample`, `T` |
| Function, variable | `camelCase` | `parseLine`, `latencyMs` |
| Enum member | `camelCase` | `Color.red` |
| Compile-time constant | `camelCase` with `enum` | `enum maxRetries = 3;` |
| Unit suffix in a name | keep it | `latencyMs`, `timeoutNanos` |

Selective imports are the house style and the reason error messages stay readable: `import std.algorithm : filter, map;` instead of `import std.algorithm;`. A missing name then reports `Error: undefined identifier 'uniq'` rather than a page of overload candidates. Local imports inside a function are idiomatic in D and keep a module's dependency surface honest.

`.editorconfig` drives `dfmt`, which has no configuration file of its own:

```ini
root = true

[*.d]
indent_style = space
indent_size = 4
end_of_line = lf
insert_final_newline = true
dfmt_brace_style = allman
dfmt_soft_max_line_length = 100
dfmt_space_after_cast = true
dfmt_align_switch_statements = true
```

`dfmt` has no `--check` flag, so the CI form is `dub run dfmt -- --inplace source/ && git diff --exit-code` — format in place and fail if anything changed. D-Scanner's `dub lint --style-check` covers the checks a formatter cannot: unused variables, redundant attributes, `@property` misuse, and a long list of naming and structure rules. Treat its output as advisory on legacy files and as a gate on new ones.

Attributes belong on the declaration, not on the module, with one exception: `@safe:` at the top of a file is a defensible default and `@trusted:` at the top of a file is not. Documentation comments are `///` above the declaration and are compiled into the docs by `dub build --build=docs`; the `Params`/`Returns`/`Throws` sections are conventional and the examples inside `---` fences are run as unittests by `dmd -D`'s test extraction, which is how Phobos keeps its documentation honest.

Naming that carries the unit (`timeoutMs`, not `timeout`) and naming that carries the ownership (`ownedBuffer`, `borrowedView`) remove more review comments than any other single convention, because D's slice semantics make ownership the question a reviewer always has.
## Security

- **Blanket `@trusted`.** A module-level `@trusted:` is how memory-unsafe code enters a codebase that believes it is `@safe`. Keep `@trusted` to one function, one invariant, one comment — that is the entire value of the attribute system.
- **`@system` C-interop code.** `strcpy`, `sprintf` and fixed-size buffers are the classic D breach vector precisely because D makes calling C easy. Prefer `std.string`/`std.format` on D arrays, and bounds-check anything that crosses into C.
- **SQL built by concatenation.** D has no compile-time query type to stop you. Use the driver's placeholders (`?` in `mysql-native`/`vibe.db`) and never interpolate.
- **Casts that break immutability.** `cast(string)` or `assumeUnique` on data that is still shared with another reference lets a later write corrupt interned strings or another thread's view. Use `idup` and give one owner.
- **Shell injection.** `executeShell("cmd " ~ userInput)` parses the value as shell syntax. Use `std.process.execute` with an argv array so nothing is re-parsed.
- **`= void` initialisation.** Marking a buffer `= void` leaves whatever was on the stack or heap in it; if it is written out before being fully filled, that is an information leak. Initialise, or prove the fill covers the whole buffer.
- **Validation that disappears in release.** Assertions and contracts are stripped by `-release`, so any input check written as an `assert` is absent in production. Validate explicitly and return an error.
- **Non-cryptographic randomness for tokens.** `std.random`'s generators are statistically good and cryptographically useless. Use the OS entropy source (`/dev/urandom` via `std.stdio.File`, or `getrandom` through `core.sys.posix`) for anything security-relevant.

## Testing and CI

D has built-in `unittest` blocks. Place tests near the declarations they protect, but keep integration tests at package boundaries so they can exercise file, network and process behavior without making every module test depend on external state. Test both debug and release-relevant behavior: assertions and bounds checks can differ by build configuration, so do not use a debug-only pass as the only release gate.

For a DUB package, the standard project-level test command is:

```bash
dub test
```

For a standalone DMD module, the compiler's unit-test switch can be used when compiling the test program; check the selected compiler's manual before translating that command to LDC or GDC. Keep compiler and DUB versions pinned in CI, run the package tests on every supported operating system, and add a separate coverage job only where the compiler/toolchain supports the required instrumentation. A passing unit suite does not test ABI compatibility with C libraries, linker configuration or target-specific runtime behavior; keep those as integration jobs.

Sources: [D language unit-test specification](https://dlang.org/spec/unittest.html), [DUB documentation](https://dub.pm/).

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
15. `shared` data is only touched through `synchronized`, `core.atomic` or message passing — no `cast` that erases `shared`.
16. New compile-time code is measured: `-vtemplates` counts do not jump, and the build time has not doubled for a template that could be a runtime loop.
17. Every new dependency has a maintainer, a release within the last couple of years, and a licence compatible with the product.
18. The change builds under both `dmd` and `ldc2` if the project ships to more than one compiler, and under `-preview=dip1000` if it claims to be `@safe`.

## Primary sources and version checks

Version statements here describe the D2 line as of late 2026; the release cadence is roughly every two months, so check dlang.org for the current `2.1xx` before pinning anything. Function attributes, `-preview` flags and the `@safe` subset have all changed meaning across releases, and the specification page is the only reliable statement of what a given version accepts. When a flag matters to your build, record the compiler and its version in the review rather than the language version alone.

- [D language specification](https://dlang.org/spec/spec.html)
- [Phobos standard library reference](https://dlang.org/phobos/)
- [D downloads and current release](https://dlang.org/download.html)
- [Garbage collector interface and behaviour](https://dlang.org/spec/garbage.html)
- [Function attributes and the safe subset](https://dlang.org/spec/function.html)
- [dub package manager documentation](https://dub.pm/)
