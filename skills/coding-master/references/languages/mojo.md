# Mojo

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm systems language with Python-like syntax; static nominal typing, value semantics, traits, parametric generics driven by compile-time parameters |
| Ownership | Single owner per value, destroyed after last use; `^` transfers, `.copy()` duplicates, argument conventions (`imm`/`mut`/`var`/`out`/`deinit`) are the API contract |
| Runtime or VM | None; AOT native code through LLVM. A CPython interpreter is loaded only when you call into Python |
| Package and build tool | `mojo` CLI (`run`, `build`, `precompile`, `debug`, `format`, `doc`); environment and dependencies via pixi, uv or conda; distribution as a conda package built with `rattler-build` |
| Test runner | `std.testing.TestSuite`, discovered through `__functions_in_module()` and run by executing the test file; there is no `mojo test` subcommand |
| Linter | No standalone linter; compiler diagnostics with `--Werror`, plus `mojo format` for style |
| Formatter | `mojo format` (80 columns by default, `-l` to change) |
| Debugger | `mojo debug` — LLDB with the Mojo plugin; `--cuda-gdb` for GPU targets |
| Profiler | No built-in CPU profiler; `std.benchmark` for microbenchmarks, `perf`/Instruments for CPU, Nsight Systems/Compute or rocprofv3 for GPU |
| Platforms | macOS and Linux (x86-64 and ARM64); no Windows support |
| Licence | Standard library open source; the compiler ships as a binary package distributed through conda/pip |
| Release cadence | 1.x, roughly every one to two months: 1.0.0 on 2026-08-11, 1.1.0 on 2026-09-17, 1.2.0 on 2026-10-22, 1.3.0 on 2026-12-17 |
| Coupled product | MAX ships the same compiler (MAX 26.8 contains Mojo 1.3), so pin the MAX and Mojo versions together |
| Where it is used | Numerical kernels, inference and data pipelines where a Python prototype is too slow and a C++/CUDA rewrite too expensive, with Python kept at the edges |

## Snapshot

Mojo is statically typed with value semantics: every value has exactly one owner, the compiler destroys it after its last use, and copy versus move is something you write down (`^` transfers ownership, `.copy()` duplicates). Types are nominal structs that opt into behaviour by conforming to traits such as `Copyable`, `Movable`, `Deinitable`, `ImplicitlyCopyable`, `Writable` and `Equality`; there is no inheritance.

Errors are values returned alongside the result rather than stack unwinding, so `raises` is part of the signature and a failure path costs about as much as checking a `Bool`. Since 1.3 a `try` block can have several typed `except` clauses and the compiler reports unhandled error types at compile time. Parallelism is a library concern, not a language one: `parallelize` spreads work items across cores, `vectorize` maps a body across SIMD lanes, and GPU kernels are launched through a device context rather than with a thread or async primitive in the language.

Code is compiled ahead of time by `mojo build`, or compiled and run in one step by `mojo run`. The toolchain installs like a Python or conda package on macOS and Linux. Python is not a dependency for compiled code — but the moment a program imports a Python module it loads a CPython interpreter in-process, and from then on the environment it runs in is part of its behaviour.

The honest summary of the language's state, as of December 2026: 1.0 shipped on 2026-08-11 and established the stability policy, core language features are stable, and a deliberately small set of standard-library APIs is marked stable. Everything else — GPU APIs, enum/union desugaring, large parts of the standard library, the debugger's ergonomics, package distribution — still moves between minor releases. A great deal of tutorial code online predates 1.0 and no longer compiles.

## Stability: what you can build on in 1.x

Read this before choosing Mojo for anything with a maintenance horizon.

**Stable, and safe to depend on:**

- The core syntax: `def`, `var`, indentation, `for`/`while`/`if`, `struct`, `trait`, parameters in `[...]`, `comptime`.
- Ownership and argument conventions: no keyword (borrowed), `mut`, `var`, `out`, `deinit`, `^`, `.copy()`.
- The lifecycle traits `Copyable`, `Movable`, `Deinitable`, `ImplicitlyCopyable` — stable in their entirety at 1.0.
- Standard-library APIs explicitly marked stable in the API reference: `Array` (renamed from `InlineArray` at 1.0), `List`, `Span`, `String`, `Bool`, `Optional`, and the traits above. Stability is marked per API, not per type, so a type can be half stable.

**Moving, so isolate it behind your own wrapper:**

- GPU APIs and the whole `max.gpu` surface, which track the MAX release rather than the Mojo release.
- `enum` and `union` (added in 1.3): the syntax is stable enough to use, but what they desugar to — the generated traits `__Enum`/`__Union`, the members they synthesise, and their layout — is explicitly documented as unstable.
- Anything in the standard library without a stable marker, which in 1.3 is still most of it.
- `Optional[T]`'s size for certain payloads (1.3 shrank several), the exact contents of compiler diagnostics, `-D` define plumbing, and `.mojoc` precompiled-module compatibility, which is locked to the compiler that produced it.
- Package distribution: there is no central registry with the social weight of PyPI or crates.io, so dependency strategy is "conda channel plus vendoring".

**Gone, and still all over the internet:**

| Removed | Replacement | Era |
|---|---|---|
| `fn` | `def` (already static, already non-raising unless declared) | pre-1.0 |
| `let` | `var` | pre-1.0 |
| `InlineArray` | `Array` | 1.0 |
| `mojo test` subcommand | a `TestSuite` `main()` in the file, run with `mojo run` | pre-1.0 |

The migration path is real: 1.0 shipped deprecated aliases and compiler fix-its for nearly every rename, so porting old code is mechanical — but it is work, and code you copy from a blog post is likely to need it.

## Language tour

A complete program with a trait, a struct, and a test in the same file:

```mojo
from std.testing import TestSuite, assert_equal

trait Shape:
    def area(self) -> Float64:
        ...

struct Rect(Shape, Movable):
    var w: Float64
    var h: Float64

    def __init__(out self, w: Float64, h: Float64):
        self.w = w
        self.h = h

    def area(self) -> Float64:
        return self.w * self.h

def test_rect_area():
    var r = Rect(3.0, 4.0)
    assert_equal(r.area(), 12.0)

def test_rect_is_not_copied():
    var a = Rect(1.0, 2.0)
    var b = a^            # move, not copy: a is uninitialized afterwards
    assert_equal(b.area(), 2.0)

def main():
    TestSuite.discover_tests[__functions_in_module()]().run()
```

Five things in those forty lines are the whole language. `def` is the only function keyword. `__init__(out self, ...)` is a constructor — `out` is uninitialized on entry and must be fully initialized before return, and it is *not* a function returning `Self`. `Rect(Shape, Movable)` opts into a trait's contract and into being movable; without `Movable` the struct could not be assigned at all. `a^` transfers ownership, and the compiler enforces that `a` is not used afterwards. And the test is just a function with a `test_` prefix, discovered by name at run time.

### Parameters and `comptime`

Anything known at compile time goes in square brackets and is read with `comptime`:

```mojo
def scale[dt: DType, width: Int](x: SIMD[dt, width], k: Float64) -> SIMD[dt, width]:
    return x * k

def main():
    var v = SIMD[DType.float32, 4](1.0, 2.0, 3.0, 4.0)
    print(scale[DType.float32, 4](v, 2.0))     # [2.0, 4.0, 6.0, 8.0]
```

`scale` is monomorphised once per `(dt, width)` pair, so the multiply has no runtime type or width branch. `comptime if` prunes a branch before code generation; `comptime assert` fails the build with a message. This is the mechanism that replaces templates, `#define`, and dtype dispatch tables in C++.

### SIMD is a first-class value

```mojo
def dot4(a: SIMD[DType.float32, 4], b: SIMD[DType.float32, 4]) -> Float32:
    return (a * b).reduce_add()

def main():
    var a = SIMD[DType.float32, 4](1.0, 2.0, 3.0, 4.0)
    var b = SIMD[DType.float32, 4](4.0, 3.0, 2.0, 1.0)
    print(dot4(a, b))       # 20.0
```

The width is part of the type, the arithmetic is elementwise, and `reduce_add` is the horizontal sum. `vectorize` generalises this over a whole buffer; `parallelize` runs independent work items on different cores.

### Errors are values

```mojo
def parse_digit(s: String) raises -> Int:
    if len(s) != 1:
        raise Error("expected exactly one character, got: " + s)
    var v = Int(s)                       # raises on a non-numeric string
    if v < 0 or v > 9:
        raise Error("digit out of range: " + s)
    return v

def main():
    try:
        print(parse_digit("7"))
    except as err:
        print("failed:", err)
```

`raises` in the signature is a checked part of the type: a caller either declares `raises` too or handles it. 1.3 lets you catch specific error types in separate `except` clauses, reports unhandled error types at compile time, and warns about unreachable clauses. Because errors are return values, they also work inside GPU kernels, where unwinding could not.

## Project structure

```text
my-project/
  pixi.toml                  environment manifest: pins the mojo and Python versions
  main.mojo                  executable entry point (def main)
  src/
    my_pkg/
      __init__.mojo            marks this directory as an importable package (may be empty)
      kernels.mojo             importable module: structs and functions, no main()
      types.mojo
  test/
    test_kernels.mojo          test_ functions plus a main() that runs TestSuite
  bench/
    bench_kernels.mojo         std.benchmark harness, kept out of the test run
  conda.recipe/
    recipe.yaml                rattler-build recipe; runs mojo precompile into $PREFIX/lib/mojo
  build/                       mojo build output (-o), git-ignored
```

The first mistake is putting importable modules in a plain directory next to `main.mojo` and expecting `from my_pkg.kernels import x` to work: a directory is a package only if it contains `__init__.mojo`, and Mojo will not import a `.mojo` file from another directory otherwise. The second is putting test files inside the package directory — every test file carries its own `def main()` and is compiled like any other module, so it ships with the package and collides with the real entry point; tests belong in a sibling `test/` tree. The third is expecting import-time side effects: `.mojo` files have no top-level code, so `__init__.mojo` can hold declarations but nothing that runs on import.

## Toolchain

```bash
# create a project and install the toolchain
uv init hello-world && cd hello-world
uv add mojo
# or, with pixi:
pixi init hello-world -c https://conda.modular.com/max/ -c conda-forge
cd hello-world && pixi add mojo

mojo --version                       # 1.3.0 at the time of writing
mojo hello.mojo                      # `run` is implied when you pass a file
mojo run main.mojo -- --count 3      # program arguments after the path

# build
mojo build main.mojo -o build/app    # optimised build; -O3 is the default
mojo build -O0 -g main.mojo -o build/app-debug
mojo build --print-effective-target  # what the compiler thinks it is targeting
mojo build --target-accelerator sm_90 main.mojo -o build/app-gpu

# assertions: on by default on CPU, off on GPU
mojo run -D ASSERT=all main.mojo     # turn every debug_assert on (do this in tests)
mojo run -D ASSERT=warn main.mojo    # report instead of aborting
mojo run -D ASSERT=none main.mojo    # off everywhere; measure before you ship this

# tests: a TestSuite in the file, executed by running the file
mojo run test/test_kernels.mojo
mojo run test/test_kernels.mojo --only test_matmul_shape
mojo run test/test_kernels.mojo --skip test_slow_path
mojo run test/test_kernels.mojo --skip-all      # list tests without running them

# format and document
mojo format main.mojo
mojo format $(find src test -name '*.mojo') -l 100
mojo doc src/my_pkg

# precompile a package for reuse (the .mojoc is locked to this compiler version)
mojo precompile src/my_pkg -o build/my_pkg.mojoc

# debug
mojo debug main.mojo                          # builds -O0 with full debug info, starts LLDB
mojo debug --pid 4321                         # attach to a running process
mojo debug --process-name app
mojo debug --X -b --X -o --X "b main.mojo:25" --X -o --X run main.mojo

# package for distribution
pixi global install rattler-build
rattler-build build --recipe conda.recipe/recipe.yaml
```

Configuration reaches the program through `-D name=value` and is read with `std.sys.defines` (`is_defined`, `get_defined_bool`, `get_defined_int`, `get_defined_string`), not from environment variables at run time. That is a deliberate choice: a define changes code generation and is visible in the build command, while an environment variable changes behaviour after the fact.

## Common tasks, with code

### Reserving and reusing a buffer

```mojo
from std.collections import List

def squares(n: Int) -> List[Int]:
    var out = List[Int](capacity=n)     # one allocation, no rehash
    for i in range(n):
        out.append(i * i)
    return out^                          # return by move, not copy
```

`List[Int](capacity=n)` pre-reserves, and `return out^` makes the ownership transfer explicit. Without the `^`, the compiler rejects the return because `List` is not `ImplicitlyCopyable` — which is the type system telling you that a copy would cost a full allocation.

### Configuration from a compile-time define

`-D name=value` on the command line reaches the program through `std.sys.defines` — `is_defined["NAME"]()`, `get_defined_bool`, `get_defined_int`, `get_defined_string` — and a `comptime if` around the read means only one branch reaches the binary. Read the exact import path from the standard library reference for your release; this is one of the areas that moved during 1.x.

### Crossing into Python at a boundary

```mojo
from std.python import Python

def main() raises:
    var m = Python.import_module("math")
    print(m.sqrt(2.0))          # 1.4142135623730951
```

Everything a `PythonObject` touches costs a refcount and a dynamic dispatch, and any operation on one may raise. Load the module once, convert to typed values, and keep the loop typed.

## Idioms that matter

- `def` is the only function keyword. It is already statically typed and non-raising unless you add `raises`.
- Argument conventions are the API contract, not decoration: no keyword is an immutable borrow (`imm`), `mut` is a mutable borrow, `var` is an owned value, `out` is the return slot, `deinit` consumes. Reading a call's signature tells you exactly what it does to your value.
- Move with `^`, copy with `.copy()`. Only cheap types (`Int`, `Float64`, `Bool`, `String`) are implicitly copyable, so `var b = a` on a `List` is a compile error rather than a silent deep copy — the compiler is forcing a decision about cost.
- Structs are neither copyable nor movable until you say so: add `Copyable` (which implies `Movable`) or just `Movable`. New structs written for performance usually want `Movable` only, so the type system stops accidental copies.
- Constructors are `def __init__(out self, ...)`, not functions returning `Self`. `out` is uninitialized on entry and must be fully initialized before return; a move constructor is `__init__(out self, *, deinit move: Self)`.
- Errors are values, not unwinding: `raises` in the signature, `raise Error("...")`, `try`/`except`/`else`/`finally` at the boundary. They are cheap enough to use on hot paths, and they work inside GPU kernels where unwinding could not.
- Bounds checks are on by default on CPU since 1.0, and negative indices are no longer normalized. Do not disable them globally; when a loop is measured hot, use the per-collection `check_bounds[cpu_default=False]` escape hatch rather than `-D ASSERT=none`.
- Keep Python at the edge. `from std.python import Python` gives you `import_module`, `evaluate` and `add_to_path`; every operation on a `PythonObject` may raise and defeats the type system, so convert at the boundary and keep the typed core fast.

## Style and conventions

- Four spaces, no tabs; `mojo format` settles it, so run it rather than arguing.
- `snake_case` for functions, variables and modules; `UpperCamelCase` for structs, traits and types; `UPPER_SNAKE` for compile-time constants that are not parameters.
- Docstrings on every public declaration; `mojo doc` turns them into documentation, so a missing docstring is a missing page.
- Prefer `comptime` parameters over runtime flags for anything that selects an algorithm, and name the parameter for what it selects (`width`, `dt`, `block_size`), not for how it is used.
- Keep `def main()` thin: parse arguments, call a typed function, print. Anything with logic goes in an importable module so it can be tested without running `main`.
- Docstrings use the section form the doc generator understands — a one-line summary, then `Args:`, `Returns:` and `Raises:` blocks. `mojo doc` silently drops what it cannot parse, so a malformed section is a missing page nobody notices until release.
- File names are `snake_case.mojo` and match the module. A package's `__init__.mojo` re-exports what the package offers rather than defining it, so the public surface is one file long and reviewable.
- Trailing commas wherever `mojo format` allows them, so adding an argument to a call is a one-line diff instead of two.
- No `print` debugging and no debug-only `-D` flag left in a diff. Use the debugger, and put anything you would have printed into a `test_` function where it runs in CI.

## Testing and CI

There is no test runner binary. A test file declares `test_` functions and a `main()` that runs them:

```mojo
from std.testing import TestSuite, assert_equal, assert_true

from my_pkg.kernels import squares

def test_squares_length():
    assert_equal(len(squares(5)), 5)

def test_squares_values():
    var got = squares(4)
    assert_equal(got[0], 0)
    assert_equal(got[3], 9)

def test_empty():
    assert_true(len(squares(0)) == 0)

def main():
    TestSuite.discover_tests[__functions_in_module()]().run()
```

A test file with no `main()` runs nothing and exits 0, which is the failure mode to watch for in CI — the suite passing in 0.0 seconds is a bug, not a fast build. `--only` and `--skip` filter by name, and `--skip-all` lists what would have run.

```yaml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: prefix-dev/setup-pixi@v0
        with:
          manifest-path: pixi.toml
      - run: pixi run mojo format --check src test
      - run: pixi run mojo build --Werror main.mojo -o build/app
      - run: pixi run mojo run -D ASSERT=all test/test_kernels.mojo
```

Run the suite with `-D ASSERT=all`: assertions are on by default on CPU and off on GPU, and a GPU test that never checks its bounds is testing a different program. Anything touching a GPU also needs a GPU runner, which is where Mojo CI costs real money.

## Ecosystem and libraries

Small, and honest about it. What exists:

- The standard library, open source and reasonably broad for collections, strings, SIMD, atomics, benchmarking and the Python bridge.
- MAX, Modular's inference-serving stack, which is written in Mojo and is the largest real codebase in the language — a useful reference for how the language is meant to be used at scale.
- Interop as the real ecosystem strategy: call C libraries through the C FFI, call Python libraries through the bridge, and call Mojo from Python when a hot function needs rewriting.

What does not exist yet, and should shape your design: a mature third-party library ecosystem, a package registry with dependency resolution and version constraints worth the name, a formatter-agnostic linting culture, a profiler with a UI, and a body of Stack Overflow answers. Anything you build will spend its first week binding to C or Python.

How to judge a Mojo library before you depend on it, since there is no registry metadata to lean on: does it pin a compiler version (a `pixi.toml` or `recipe.yaml` carrying `mojo ==x.y.z`), does its test suite run in CI with `-D ASSERT=all`, and does it wrap a C or Python dependency you would have to ship anyway? Two of those three answered well is the bar. Anything that tracks latest will break on your next toolchain bump, and anything without tests in CI is a file, not a library.

The dependency strategy that holds for the next year: standard library first, C library through the FFI second, Python package third, and your own vendored copy of anything small enough to read in an afternoon. Vendoring a 300-line C header beats taking a dependency that pins a compiler you do not use.

## Interop and FFI

Three directions, each with its own rules.

**C from Mojo.** The C FFI page documents the supported path: `external_call` with the symbol name, return type and argument types, `UnsafePointer`/`OwnedPointer` for buffers, and explicit length arguments. The safety rules are the C rules — no NUL-termination assumption, no length inference, no aliasing checks — and they are documented as such. A `Span` carries its length; a pointer does not.

**Python from Mojo.** `Python.import_module` loads a module into an in-process CPython, `PythonObject` wraps the result, and every attribute access or call is dynamic and may raise. `Python.add_to_path` changes module resolution for the whole process, which is a security decision, not a convenience.

**Mojo from Python.** 1.3 rewrote this documentation: Mojo modules can be imported into Python and their functions and methods called, which is the practical adoption path — keep the application in Python, move the kernel to Mojo, and call it. The performance boundary is exactly the call, so batch the work.

## Ownership, references and lifetimes

The ownership model is the part of Mojo that has no Python analogue and no C++ analogue either, so it is worth reading once properly rather than learning from error messages.

Every value has exactly one owner. The compiler destroys it at its **last use**, not at the end of the enclosing scope, which is why a debugger so often reports a variable as unavailable. Copy versus move is written down: `^` transfers ownership, `.copy()` duplicates, and a plain `var b = a` compiles only for types that opted into `ImplicitlyCopyable` — `Int`, `Float64`, `Bool`, `String`, `SIMD` and the other cheap scalars. For everything else the compiler stops and makes you choose, which is the type system doing its job: a silent deep copy of a `List` is the bug you did not see.

A struct opts into being usable at all by conforming to lifecycle traits:

| Trait | What it adds | You write |
|---|---|---|
| `Movable` | assignment and return by transfer | `__moveinit__(out self, deinit move: Self)` |
| `Copyable` | `.copy()`, and implies `Movable` | `__copyinit__(out self, existing: Self)` |
| `Deinitable` | a destructor | `__del__(deinit self)` |
| `ImplicitlyCopyable` | plain `var b = a` compiles | nothing — this is a promise, not a mechanism |

A struct holding a raw allocation needs all three written out, because nothing can be synthesised for a pointer:

```mojo
struct Buffer(Movable, Deinitable):
    var data: UnsafePointer[Float32]
    var len: Int

    def __init__(out self, len: Int):
        self.len = len
        self.data = alloc[Float32](len)      # uninitialised, owned by this struct

    def __moveinit__(out self, deinit move: Self):
        self.data = move.data^               # take the pointer, leave the source empty
        self.len = move.len

    def __del__(deinit self):
        self.data.free()                     # runs exactly once, at last use
```

The `deinit move: Self` argument is how a move constructor receives a value whose destructor will not run; the `^` on each field is how you take ownership out of it. Forget the `^` and the field is copied — for a pointer that is a double free, and for a `List` it is a compile error, which is the better outcome. The exact spelling of the pointer type — `UnsafePointer` versus `Pointer`, and the mutability origin in the type parameter — moved during 1.x; check the current release against your installed compiler if the struct does not parse.

**Argument conventions are the API contract.** Five spellings, and reading a signature tells you what the callee can do to your value:

| Convention | Meaning | Cost at the call site |
|---|---|---|
| no keyword (or `imm`) | immutable borrow | nothing, no copy, read-only |
| `mut` | mutable borrow | nothing, but the value is exclusively borrowed for the call |
| `var` | owned value, transferred in | the caller's binding is consumed |
| `out` | the return slot, uninitialised on entry | the caller provides storage |
| `deinit` | consumed, destructor not run by the caller | the value is gone |

```mojo
def total(values: Span[Int]) -> Int:          # borrowed: no copy, no transfer
    var s = 0
    for v in values:
        s += v
    return s

def scale_in_place(mut values: List[Float32], k: Float32):   # mutable borrow
    for i in range(len(values)):
        values[i] *= k

def consume(var payload: List[Int]) -> Int:   # ownership transferred
    return len(payload^)                       # and passed on, not copied
```

`Span[T]` is the borrowable view of a contiguous run of `T` — the parameter type for anything that reads a buffer and does not own it. Reaching for `List[T]` in a read-only signature is the most common beginner signature in the language: it forces the caller to hand over ownership or copy, for no reason. Take `Span` to read, `mut Span` to write in place, and `var List` only when you are keeping the value.

**Returning a reference.** A getter that does not copy returns a reference with an origin naming where the referent lives:

```mojo
struct Grid(Movable):
    var cells: List[Int]

    def __getitem__(self, i: Int) -> ref [self] Int:
        return self.cells[i]
```

The `[self]` origin is the compiler's proof that the reference cannot outlive the `Grid`. Drop it and you get a dangling reference at run time rather than an error at compile time. The `ref [origin]` spelling is the 1.x form and has moved between releases — check the current release against your installed compiler if the parse fails on it.

**Three rules that prevent most ownership bugs.** Do not borrow a value across a call that can invalidate it: `var r = ref_of(xs[0])` then `xs.append(...)` is a dangling reference, and the compiler will catch it if you let it. Use `_ = x^` to discard a value deliberately, which documents intent where a silent drop would look like a mistake. And do not fight the "use of uninitialized value" error with a `.copy()`; it is telling you the value was already transferred, and the fix is to restructure the function so each value has one path out.

## Parallelism and GPU kernels

Nothing in the language syntax says "thread". Parallelism is three library functions and a device context, and the design constraint that makes them usable is that each work item must be independent.

```mojo
from algorithm import parallelize, vectorize
from sys.info import simd_width_of

def fill_squares(out: Span[Int]):
    def body(i: Int):
        out[i] = i * i
    parallelize[body](len(out))          # one work item per index, across cores
```

`parallelize[body](n)` calls `body(i)` for every `i` in `0..n`, distributing work items over the cores available. Because each item writes only `out[i]`, there is no race by construction. The moment two items touch the same location you need an atomic (`std.atomics`) or a different decomposition, and the compiler will not warn you — the data race is a library-level property, not a language one.

SIMD is the inner-loop tool and the width is a compile-time parameter:

```mojo
def saxpy(out: Span[Float32], x: Span[Float32], a: Float32):
    def body[width: Int](i: Int):
        out.simd_store[width](i, x.simd_load[width](i) * a)

    vectorize[body, simd_width_of[DType.float32]()](len(out))
```

`vectorize` splits `len(out)` into `width`-lane chunks, calls the body once per chunk with the chunk's start index, and handles the remainder — which is the part hand-written code gets wrong. The body receives `width` as a compile-time parameter so `simd_load` and `simd_store` monomorphise to the right instruction with no runtime branch. The closure syntax for a parameterised nested function has changed across 1.x; if the parse fails, check the current release's `algorithm` documentation rather than guessing.

The usual composition is `parallelize` outside, `vectorize` inside: threads across the outer dimension, lanes across the inner. Two things to get right. Work items must be large enough to pay for the scheduling, so parallelise over rows of a matrix rather than over individual elements of a short one. And a nested `parallelize` inside a `parallelize` is not free — measure before you nest.

**GPU.** Kernels are functions launched through a device context, not a language construct:

```mojo
# sketch: the GPU surface tracks the MAX release, not the Mojo release.
# Import paths and the launch spelling move — check the current release.
def add_one(n: Int, out: UnsafePointer[Float32]):
    var i = block_idx.x * block_dim.x + thread_idx.x
    if i < n:
        out[i] = out[i] + 1.0
```

The three facts that matter more than the spelling. Bounds checks are **off by default on GPU**, so the `if i < n` guard above is the check, not a formality — an over-large grid reads past the buffer silently and produces wrong results or a device fault. Grid and block dimensions must be derived from the input shape and clamped, never hard-coded to a size that happened to work. And `barrier()` inside a block plus a device-wide `sync()` before you stop the clock; a host timer around an enqueue measures queueing, not work.

```bash
mojo build --target-accelerator sm_90 main.mojo -o build/app-gpu
mojo run -D ASSERT=all test/test_kernels.mojo      # assertions back on, including GPU
nsys profile --stats=true ./build/app-gpu
ncu --set full ./build/app-gpu                     # one kernel, in detail
```

Assertions on CPU are on by default and off on GPU, which means a GPU test suite that never re-enables them is testing a different program from the one your CPU tests cover. `-D ASSERT=all` is the flag that closes that gap, and it is the single most valuable line in a Mojo CI file.

## Packaging, environments and deployment

Mojo has no registry of its own weight, so a project's dependency story is a conda environment plus whatever you vendor. The manifest is the contract.

```toml
# pixi.toml
[project]
name = "my-project"
channels = ["https://conda.modular.com/max/", "conda-forge"]
platforms = ["osx-arm64", "linux-64"]

[dependencies]
mojo = "==1.3.0"
python = "3.12.*"

[tasks]
test = "mojo run -D ASSERT=all test/test_kernels.mojo"
fmt = "mojo format src test"
```

Exact pinning (`==1.3.0`) rather than a range is the right default while 1.x is additive-but-moving: the compiler decides what your code means, and a floating pin means a Tuesday afternoon where nothing builds. If you also use MAX, pin it in the same manifest — MAX 26.8 carries Mojo 1.3, so the two version numbers are a pair, not independent choices.

Distribution is a conda package built with `rattler-build` from a recipe that precompiles the package:

```yaml
# conda.recipe/recipe.yaml
context:
  version: "1.3.0"

package:
  name: my-pkg
  version: ${{ version }}

source:
  path: ..

build:
  script:
    - mojo precompile src/my_pkg -o $PREFIX/lib/mojo/my_pkg.mojoc

requirements:
  run:
    - mojo ==1.3.0
```

`mojo precompile` writes a `.mojoc` that is locked to the compiler that produced it — faster startup for consumers, and a hard failure after any toolchain bump, so rebuild it in the same step that bumps the compiler. Pin a commit SHA in `source` for anything you ship, and treat the recipe as a supply-chain artefact: a conda package can run arbitrary code at install time, which is exactly why the recipe is worth reviewing line by line.

`mojo build` produces a native binary that does **not** embed Python packages. A binary that imports Python at run time needs the CPython it will find, so either ship the environment alongside the binary or keep the Python surface out of the shipped path. The failure looks like `ModuleNotFoundError` from CPython at run time, thrown from a program that compiled perfectly, and it is the most common deployment surprise in the language.

Configuration splits along the same line. `-D name=value` is a build-time define read through `std.sys.defines`, visible in the build command and able to change code generation; environment variables are read at run time and change behaviour after the fact. A service should get its paths and credentials from the environment and its algorithm selection from defines, and neither should be read through the other's mechanism.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `fn` in new code | parse error; the whole file fails to compile | write `def`; `fn` was removed, not deprecated |
| Old ownership keywords (`borrowed`, `inout`, `owned`) | errors or deprecation warnings pointing at the argument list | `imm` (or nothing), `mut`, `var` respectively |
| `var b = a` on a `List`, `Dict` or custom struct | `cannot be implicitly copied, it does not conform to 'ImplicitlyCopyable'` | `var b = a^` to move, `a.copy()` to duplicate |
| Struct field assigned from a borrowed argument | same copy error inside `__init__` | take the argument as `var` and assign `self.field = arg^` |
| Struct with no traits | `cannot be copied or moved; consider conforming it to 'Copyable'` | add `Movable` (move only) or `Copyable` |
| `__init__(mut self, ...)` from pre-1.0 code | "cannot have both an `out` argument and an explicit result type" style errors | `def __init__(out self, ...)`, no `-> Self` |
| Running `mojo test` | unknown command | put `TestSuite.discover_tests[__functions_in_module()]().run()` in `main()` and run the file |
| Test file with no `main()` | nothing runs, no output, exit 0 | add the `TestSuite` main; tests are only discovered through it |
| `PythonObject` inside a hot loop | correct but 10-100x slower than the same arithmetic on typed values | convert to `List`/`SIMD` at the boundary, keep the loop typed |
| Calling `Python.import_module` from a non-raising function | compile error about an unhandled error | mark the caller `raises`, or handle it where the module is loaded |
| Negative index into a list | `Assert Error: index -1 is out of bounds` since 1.0 | index from the end explicitly with `len(x) - 1` |
| GPU kernel with a grid derived from the input size | silently wrong results or a device fault, since GPU bounds checks are off by default | derive grid and block from the shape, and test with `-D ASSERT=all` |
| Assuming a `.mojoc` is portable | compiler error on load after any toolchain bump | rebuild with `mojo precompile`; the format is version-locked |
| `mojo build` binary run outside its environment | `ModuleNotFoundError` from CPython at run time | ship the environment; binaries never embed Python packages |
| Reading a variable after `^` | use of an uninitialized value | reassign it, or copy instead of transferring |

## Debugging

Attach with `mojo debug file.mojo`, which compiles at `-O0` with full debug info and drops you into LLDB with the Mojo plugin loaded. For an already-built binary or a live process, use `mojo debug ./build/app`, `--pid <n>` or `--process-name <name>`, and build with `-O0 -g` first or you will step through optimised code with no values. `--vscode` hands the session to the Mojo VS Code extension, and `--X` forwards any argument to LLDB, which is how you script a session.

What a trace tells you: `bt` lists frames bottom-up, and when you are debugging a `.mojo` file the frames carry a `JIT(...)` prefix because the file is compiled in memory rather than written to disk. Frames also contain compiler-generated arguments such as `__error__` and `__result__` — ignore them. `bt N` truncates. A crash on an unhandled error prints `Unhandled exception caught during execution: <message>`; if no stack trace was collected, set `MODULAR_DEBUG=stack-trace-on-error` and re-run.

```bash
mojo debug main.mojo                      # stop, then:
#   b main.mojo:25                        breakpoint at a line
#   b build_histogram                     breakpoint at a function
#   breakpoint set -f main.mojo -l 25 -i 4  skip the first four hits
#   run / c / n / s / finish              start, continue, step over, step in, run to return
#   bt / up / down                        stack, caller frame, back
#   v pixels                              inspect a value (preferred over p)
#   quit
mojo debug -D BREAK_ON_BAD_BIN main.mojo  # a breakpoint() guarded by a compile-time define
mojo build -g1 main.mojo -o build/app     # line tables only: file:line in crash traces
MODULAR_DEBUG=stack-trace-on-error ./build/app
```

The three tells that identify the usual culprit:

1. `v x` reports `<variable not available>` — the value was destroyed after its last use, which is the ownership model working, not a debugger bug. Move the breakpoint earlier or hold a reference to keep it alive.
2. A breakpoint on a small function never resolves — it was inlined at the optimised level. Rebuild with `-O0` or break on a line in the caller instead.
3. `Assert Error: index N is out of bounds, valid range is 0 to M` with no frame of yours in the trace — the index was computed one call up from a length you can see; check the `len()`, slice or `cap` arithmetic there, and remember negative indices are no longer accepted.

### A debugging session, start to finish

The report is "the binary aborts on some inputs, with an index error, but not under `mojo run`". That asymmetry is the first clue: `mojo run` builds at a different optimisation level than the shipped artefact, so the line numbers and the inlining both differ.

```bash
mojo --version                      # 1.3.0 — the first line of any bug report
mojo build -O0 -g main.mojo -o build/app-debug
mojo debug build/app-debug
#   (lldb) run -- --input bad.json
#   Assert Error: index 512 is out of bounds, valid range is 0 to 511
#   (lldb) bt
#   * frame #0: app`histogram_bin(...) at main.mojo:41
#   (lldb) v n_bins
#   (lldb) v idx
```

Two values, one comparison, and the bug is visible: `idx` is 512 and `n_bins` is 512, so the last bucket is one past the end. The trace names `main.mojo:41` because the binary was built with `-g`; a crash from an optimised build gives you a symbol and no line, which is why the rebuild is step one.

When the variable instead reports `<variable not available>`, that is not a debugger defect — the value was destroyed after its last use, which is the ownership model. Move the breakpoint earlier, or bind the value to a name that is used again after the point you want to inspect. When a breakpoint on a small function never resolves, it was inlined; break on a line in the caller, or rebuild at `-O0`.

For an unhandled error rather than a crash, the message is `Unhandled exception caught during execution: <text>` and the stack may be empty. Re-run with `MODULAR_DEBUG=stack-trace-on-error` set, which asks the runtime to capture one:

```bash
MODULAR_DEBUG=stack-trace-on-error ./build/app --input bad.json
```

The three tells, in the order they pay: an `Assert Error` whose index is one past a length you can compute one frame up; a value that is `<variable not available>` because ownership already consumed it; and a difference between `mojo run` and the shipped binary, which is almost always the optimisation level or a `-D` define that the release build set and the local run did not. Print `mojo build --print-effective-target` when the difference smells like the target rather than the code.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `error: value of type 'List[Int]' cannot be implicitly copied, it does not conform to 'ImplicitlyCopyable'` | an assignment or argument would have made a silent copy | follow the notes: `^` to transfer, `.copy()` to duplicate |
| `value of type 'X' cannot be copied or moved; consider conforming it to 'Copyable'` | your struct declares no lifecycle traits | add `Copyable` (implies `Movable`) or `Movable` |
| `mojo: error: failed to parse the provided Mojo source module` | the driver's summary line after any front-end error | scroll up to the first real `error:`; this line is never the cause |
| `Assert Error: index 9 is out of bounds, valid range is 0 to 4` | a bounds check tripped at run time | fix the index; check `len()` and slice arithmetic one frame up |
| `Unhandled exception caught during execution: record not found` | a `raises` propagated out of `main` | catch it with `try`/`except`, or declare `def main() raises` |
| `note: constraint failed: this function requires a GPU target` | a `comptime assert` you wrote rejected the build | fix the target flags, or the parameter that made the assert false |
| `error: 'mut' argument may not have a default` | a `mut` parameter was given a default value | drop the default; `mut` arguments are always supplied |
| `error: a function cannot have both an 'out' argument and an explicit result type` | `out` *is* the return slot | delete `-> T`, or delete the `out` argument |
| `error: use of uninitialized value 'x'` | the value was transferred with `^` or never assigned | reassign before use, or copy instead of moving |

## Performance

Cost usually sits in one of four places, in this order of frequency: Python-object dispatch (any `PythonObject` touched per element), copies you did not intend (a large struct passed as `var`, a `.copy()` inside a loop, a fresh `List` per iteration), scalar code where SIMD or threads were available, and allocation churn from growing containers or concatenating strings. A fifth cost is compile time: deep `comptime` specialisation can make a build take minutes, which feels like a slow program but is not one.

Measure first, and measure the right thing: `std.benchmark.run` for a microbenchmark with warmup and mean/min/max, `perf record -g ./build/app` then `perf report` for a CPU profile of the real binary (built with `-g` for symbols), `perf stat` when you suspect IPC or branch misses, `nsys profile` plus `nsys stats --report cuda_gpu_kern_sum` for which kernel owns the GPU time, and `ncu --set full` for one kernel in detail. On the GPU, always synchronise before stopping the clock — a host timer around an `enqueue_function` measures queueing, not work, and can overstate throughput by two orders of magnitude.

Wins, in the order they usually pay:

1. Remove `PythonObject` from the hot path. Convert once at the boundary into `List`, `SIMD` or a `Span`; this is routinely worth 10x or more and no arithmetic tweak comes close.
2. Stop copying: borrow (`mut`/no keyword), return `ref` where the caller needs to read in place, and take `var` only where ownership genuinely transfers.
3. `vectorize[simd_width](n, body)` over the inner loop, with `simd_width = simd_width_of[DType.float32]()`; handle the tail rather than assuming divisibility.
4. `parallelize[body](num_work_items)` over independent items, each writing only its own output slot — that structure removes races by construction.
5. Reserve and reuse buffers across iterations instead of appending into a fresh container; for batch work an arena-style allocation beats per-item allocation.
6. Specialise on dtype and width with `comptime` parameters so the loop body has no runtime branch on shape or type.
7. Price the asserts before removing them: build with `-D ASSERT=none` and compare. If the delta is small, keep the checks.

The optimisation that is almost always wasted effort: hand-unrolling the loop body or hand-writing wider SIMD before removing a `PythonObject` from it, or chasing `-O3` versus `-O2` on a kernel whose profile is dominated by memory traffic or attribute lookups. Also wasted: benchmarking with `print` inside the loop, where I/O and formatting dominate everything you are trying to measure.

## Where it hurts at scale

- **Young ecosystem.** Everything non-trivial is a binding. The cost of Mojo is not learning the language, it is the C and Python glue around it, and that cost lands on the first month of every project.
- **Churn is managed, not absent.** 1.x is mostly additive, but 1.3 still added two keywords (`enum`, `union`) that can collide with existing field names, and renamed or resized standard-library APIs. A codebase that pins the compiler survives; one that tracks latest does not.
- **Debuggability is the weakest tool.** LLDB with a plugin, no built-in profiler, and values that vanish because ownership destroyed them. Compared with the ergonomics of Python or the maturity of `gdb` on C++, this is where the hours go.
- **Compile times scale with specialisation.** Generics over dtypes and widths are a combinatorial expansion. Deeply parameterised kernels compile slowly, and build time becomes the inner loop of development.
- **No Windows, and a GPU toolchain that tracks MAX.** CI matrices are narrower than the team expects, and the GPU surface changes on MAX's schedule, not Mojo's.
- **Documentation moved and tutorials did not.** The docs live at `mojolang.org` now; a large fraction of search results point at pre-1.0 syntax. Every onboarding needs a filter, and the compiler's fix-its are the filter.

## Security

- `Python.evaluate()` / `Python.eval()` on data from a request. Any string you pass is executed by the in-process CPython interpreter, which is remote code execution with extra steps. Build values with typed APIs; never assemble Python source from input.
- `UnsafePointer` arithmetic over lengths taken from input. A single missing check is an out-of-bounds read or write, and `unsafe_ptr().load/store` will not check for you. Validate at the boundary and keep `check_bounds` on the parsing path.
- `-D ASSERT=none` in a service that parses untrusted data. This compiles the bounds checks out of every collection access in the program; disable asserts per collection or per loop after measurement, not for the whole build.
- C FFI string and length mismatches. Passing a `Span` or `String` to a C function that assumes NUL termination, or omitting the length argument, is the classic overrun; agree on the convention explicitly at every call site.
- GPU kernels with host-derived grid sizes and no clamping. Bounds checks are off by default on GPU, so an over-large grid reads past the buffer silently; validate the shape on the host and run the kernel tests with `-D ASSERT=all`.
- Toolchain and package supply chain. A `.mojoc` is locked to the compiler that produced it, and a conda package can ship anything at all; pin the compiler and a full commit SHA in `recipe.yaml` so a build is reproducible and reviewable.

## Review checklist

1. Every function is `def`; no `fn`, `alias`, `let`, `@parameter` or `borrowed`/`inout`/`owned` survives in the diff.
2. Argument conventions match intent: borrowed where read-only, `mut` where in place, `var` only where ownership transfers, `out self` in constructors.
3. No `.copy()` inside a loop, and no large struct passed by value that could be borrowed.
4. No `PythonObject` reaches a loop that runs per element; Python calls sit at the boundary and their errors are handled.
5. `comptime` is used for anything constant (dtype, width, flags) instead of a runtime branch, and `-D` defines are read through `std.sys.defines`.
6. Tests exist in a separate `test/` tree, each file has a `TestSuite` main, and they are run in CI with `-D ASSERT=all`.
7. No new `-D ASSERT=none` anywhere; any removed check is justified by a benchmark in the description.
8. Indices are derived from `len()` and never negative; container references are not held across an append or insert.
9. Every `raises` is either handled at a boundary or propagated explicitly — no silent `try`/`except` that swallows the message.
10. `UnsafePointer`, `alloc` and FFI calls carry an explicit length and an explicit ownership comment.
11. `mojo format` is clean and the build has no new warnings (`--Werror` where the project uses it).
12. Anything using `enum`, `union`, GPU APIs or an unstable standard-library call has a comment naming the version it was written against.

## History and versions

| Version | Date | What changed for working code |
|---|---|---|
| 0.25.x | 2025 | The last of the fast-moving pre-1.0 series; `mojo test` removed in this era, tests moved to `TestSuite` |
| 1.0.0 | 2026-08-11 | Stability policy published; core language declared stable; `InlineArray` renamed `Array`; first standard-library APIs marked stable; a final round of renames with deprecated aliases and fix-its |
| 1.3.0 | 2026-12-17 | `enum` and `union` declarations with `match`/`case` patterns; `guard`; multiple typed `except` clauses; lambda type inference; interior origins across the standard library; large compiler and standard-library speedups |

The version you care about is the compiler, and it is not the only version in the stack. MAX 26.8 shipped alongside Mojo 1.3, the `mojo` PyPI wheel is versioned `1.3.0`, and the conda package carries its own build number. Pin all three in the same manifest, and record the compiler version in any bug report: a Mojo issue without `mojo --version` is not actionable.

Two structural facts about the versioning: 1.x keeps its additive promise with deprecated aliases and compiler fix-its rather than silence, and precompiled modules (`.mojoc`) plus the standard library ABI are locked to the compiler that produced them, so a toolchain bump is a full rebuild — plan for it in CI rather than discovering it in a release.

## Primary sources and version checks

- [Mojo documentation](https://mojolang.org/docs/)
- [Mojo Manual](https://mojolang.org/docs/manual/)
- [Mojo quickstart](https://mojolang.org/docs/manual/quickstart/)
- [Mojo releases and changelogs](https://mojolang.org/releases/)
- [Mojo 1.3.0 changelog](https://mojolang.org/releases/v1.3.0/)
- [Mojo 1.0.0 changelog and stability policy](https://mojolang.org/releases/v1.0.0/)
- [Using Mojo's C foreign function interface](https://mojolang.org/docs/manual/c-ffi/)
- [Calling Python from Mojo](https://mojolang.org/docs/manual/python/python-from-mojo/)
- [Installing Mojo](https://mojolang.org/install/)
- [Modular 26.5: Mojo 1.0 is here](https://www.modular.com/blog/modular-26-5-mojo-1-0-is-here)
