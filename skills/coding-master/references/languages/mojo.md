# Mojo

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm systems language with Python-like syntax; static nominal typing, value semantics, traits, parametric generics driven by `comptime` |
| Runtime or VM | None; AOT native code through LLVM (a CPython interpreter is loaded only when you call into Python) |
| Package and build tool | `mojo` CLI (`run`, `build`, `precompile`); environment and dependencies via pixi or uv; distribution as a conda package via `rattler-build` |
| Test runner | `std.testing.TestSuite`, run with `mojo run test_x.mojo`; the `mojo test` command was removed in October 2025 |
| Linter | No standalone linter; compiler warnings with `--Werror` and `--diagnose-missing-doc-strings` |
| Formatter | `mojo format` (80 columns by default, `-l` to change) |
| Debugger | `mojo debug` — LLDB with the Mojo plugin; `--cuda-gdb` for GPU targets |
| Profiler | No built-in CPU profiler; `std.benchmark`, `perf`/Instruments, Nsight Systems/Compute or rocprofv3 for GPU |

## Snapshot

Mojo is statically typed with value semantics: every value has exactly one owner, the compiler destroys it after its last use, and copy versus move is something you write down (`^` transfers ownership, `.copy()` duplicates). Types are nominal structs that opt into behaviour by conforming to traits such as `Copyable`, `Movable`, `ImplicitlyCopyable`, `Writable` and `Equality`; there is no inheritance. Errors are values returned alongside the result rather than stack unwinding, so `raises` is part of the signature and a failure path costs about as much as checking a `Bool`. Parallelism is a library concern, not a language one: `parallelize` spreads work items across cores, `vectorize` maps a body across SIMD lanes, and GPU kernels are launched through a device context (`max.gpu.host.DeviceContext`) rather than with a thread or async primitive in the language. Code is compiled ahead of time by `mojo build` (or compiled and run in one step by `mojo run`), and the toolchain installs like a Python package on macOS and Linux — Windows is not supported. It is used today for numerical kernels, inference and data pipelines where a Python prototype is too slow and a C++/CUDA rewrite too expensive, with Python kept at the edges. The language reached 1.0 in August 2026 and is now on a 1.x "mostly additive" path, but the standard library and especially the GPU APIs still change between minor releases, and a great deal of tutorial code you will find online predates 1.0 and no longer compiles.

## Project structure

```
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
mojo build main.mojo -o build/app    # -O3 is the default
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

# format
mojo format main.mojo
mojo format $(find src test -name '*.mojo') -l 100

# reuse a package, and emit docs
mojo precompile src/my_pkg -o build/my_pkg.mojoc
mojo doc src/my_pkg

# debug
mojo debug main.mojo                          # builds -O0 with full debug info, starts LLDB
mojo debug --pid 4321                         # attach to a running process
mojo debug --process-name app
mojo debug --X -b --X -o --X "b main.mojo:25" --X -o --X run main.mojo

# package for distribution
pixi global install rattler-build
rattler-build build --recipe conda.recipe/recipe.yaml
```

## Idioms that matter

- `def` is the only function keyword. `fn` was removed outright, so a large share of the Mojo code in circulation no longer parses; `def` is already statically typed and non-raising unless you add `raises`.
- Argument conventions are the API contract, not decoration: no keyword is an immutable borrow (`imm`), `mut` is a mutable borrow, `var` is an owned value, `out` is the return slot, `deinit` consumes. Reading a call's signature tells you exactly what it does to your value.
- Move with `^`, copy with `.copy()`. Only cheap types (`Int`, `Float64`, `Bool`, `String`) are implicitly copyable, so `var b = a` on a `List` is a compile error rather than a silent deep copy — the compiler is forcing a decision about cost.
- Structs are neither copyable nor movable until you say so: add `Copyable` (which implies `Movable`) or just `Movable`. New structs written for performance usually want `Movable` only, so the type system stops accidental copies.
- Constructors are `def __init__(out self, ...)`, not functions returning `Self`. `out` is uninitialized on entry and must be fully initialized before return; a move constructor is `__init__(out self, *, deinit move: Self)`.
- `comptime` replaced `alias` and `@parameter`. Anything that must be known at compile time — dtypes, widths, sizes, feature flags — goes in `[...]` parameters and is read with `comptime if` / `comptime for`, so the branch never reaches the binary.
- Errors are values, not unwinding: `raises` in the signature, `raise Error("...")` (or a bare string), `try`/`except`/`else`/`finally` at the boundary. They are cheap enough to use on hot paths, and they work inside GPU kernels where unwinding could not.
- Bounds checks are on by default on CPU since 1.0, and negative indices are no longer normalized. Do not disable them globally; when a loop is measured hot, use the per-collection `check_bounds[cpu_default=False]` escape hatch rather than `-D ASSERT=none`.
- Take `ref` bindings for in-place element access (`ref item = list[i]`), and treat any reference into a container as invalidated by a mutation of that container — Mojo's interior origins track exactly this, and appending can move the buffer.
- Prefer `List`, `Dict`, `String` and `Span` (a borrowed view) over pointers. `UnsafePointer` with `alloc`/`dealloc` belongs at the FFI and kernel boundary, where the types cannot express the layout.
- Configuration comes from `-D name=value` read through `std.sys.defines` (`is_defined`, `get_defined_bool`, `get_defined_int`, `get_defined_string`), not from environment variables at runtime.
- Keep Python at the edge. `from std.python import Python` gives you `import_module`, `evaluate` and `add_to_path`, and every operation on a `PythonObject` may raise and defeats the type system; converting at the boundary keeps the typed core fast.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `fn` in new code | parse error; the whole file fails to compile | write `def`; `fn` was removed, not deprecated |
| Old ownership keywords (`borrowed`, `inout`, `owned`) | errors or deprecation warnings pointing at the argument list | `imm` (or nothing), `mut`, `var` respectively |
| `var b = a` on a `List`, `Dict` or custom struct | `cannot be implicitly copied, it does not conform to 'ImplicitlyCopyable'` | `var b = a^` to move, `a.copy()` to duplicate |
| Struct field assigned from a borrowed argument | same copy error inside `__init__` | take the argument as `var` and assign `self.field = arg^` |
| Struct with no traits | `cannot be copied or moved; consider conforming it to 'Copyable'` | add `Movable` (move only) or `Copyable` |
| `__init__(mut self, ...)` from pre-1.0 code | "cannot have both an `out` argument and an explicit result type" style errors | `def __init__(out self, ...)`, no `-> Self` |
| `let x = ...` | syntax error; `let` does not exist | `var x = ...` |
| `alias X = ...`, `@parameter if/for` | syntax error | `comptime X = ...`, `comptime if`, `comptime for` |
| Running `mojo test` | unknown command | put `TestSuite.discover_tests[__functions_in_module()]().run()` in `main()` and run the file |
| Test file with no `main()` | nothing runs, no output, exit 0 | add the `TestSuite` main; tests are only discovered through it |
| `PythonObject` inside a hot loop | correct but 10-100x slower than the same arithmetic on typed values | convert to `List`/`SIMD` at the boundary, keep the loop typed |
| Calling `Python.import_module` from a non-raising function | compile error about an unhandled error | mark the caller `raises`, or handle it where the module is loaded |
| Negative index into a list | `Assert Error: index -1 is out of bounds` since 1.0 | index from the end explicitly with `len(x) - 1` |
| GPU kernel with a grid derived from the input size | silently wrong results or a device fault, since GPU bounds checks are off by default | derive grid and block from the shape, and test with `-D ASSERT=all` |
| Assuming a `.mojoc` is portable | compiler error on load after any toolchain bump | rebuild with `mojo precompile`; the format is version-locked |
| `mojo build` binary run outside its environment | `ModuleNotFoundError` from CPython at runtime | ship the environment; binaries never embed Python packages |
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
2. A breakpoint on a small function never resolves — it was inlined at `-O3` (the default). Rebuild with `-O0` or break on a line in the caller instead.
3. `Assert Error: index N is out of bounds, valid range is 0 to M` with no frame of yours in the trace — the index was computed one call up from a length you can see; check the `len()`, slice or `cap` arithmetic there, and remember negative indices are no longer accepted.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `error: value of type 'List[Int]' cannot be implicitly copied, it does not conform to 'ImplicitlyCopyable'` | an assignment or argument would have made a silent copy | follow the notes: `^` to transfer, `.copy()` to duplicate |
| `value of type 'X' cannot be copied or moved; consider conforming it to 'Copyable'` | your struct declares no lifecycle traits | add `Copyable` (implies `Movable`) or `Movable` |
| `mojo: error: failed to parse the provided Mojo source module` | the driver's summary line after any front-end error | scroll up to the first real `error:`; this line is never the cause |
| `Assert Error: index 9 is out of bounds, valid range is 0 to 4` | a bounds check tripped at runtime | fix the index; check `len()` and slice arithmetic one frame up |
| `Unhandled exception caught during execution: record not found` | a `raises` propagated out of `main` | catch it with `try`/`except`, or declare `def main() raises` |
| `mojo: error: execution exited with a non-zero result: 1` | a test suite (or the program) failed | read the `FAIL` lines above; the exit code is just the summary |
| `note: constraint failed: this function requires a GPU target` | a `comptime assert` you wrote rejected the build | fix the target flags, or the parameter that made the assert false |
| `error: 'mut' argument may not have a default` | a `mut` parameter was given a default value | drop the default; `mut` arguments are always supplied |
| `error: a function cannot have both an 'out' argument and an explicit result type` | `out` *is* the return slot | delete `-> T`, or delete the `out` argument |
| `error: use of uninitialized value 'x'` | the value was transferred with `^` or never assigned | reassign before use, or copy instead of moving |
| `error: expected ... found ...` (type mismatch) | two unrelated types met, usually an untyped literal or a missing conversion | convert explicitly (`Int(x)`, `Float64(x)`) |
| `error: no implementation of 'X' for type 'Y'` | a trait method is missing | implement the method, or drop the conformance |
| `error: cannot transfer a borrowed value` | `^` applied to something you do not own | take the argument as `var` so you own a value to move |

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
7. `@always_inline` on the two-line accessors that show up in the profile, and keep the large functions out of line so code size does not hurt the instruction cache.
8. Price the asserts before removing them: build the same binary with `-D ASSERT=none` and compare. If the delta is small, keep the checks.

The optimisation that is almost always wasted effort: hand-unrolling the loop body or hand-writing wider SIMD before removing a `PythonObject` from it, or chasing `-O3` versus `-O2` on a kernel whose profile is dominated by memory traffic or attribute lookups. Also wasted: benchmarking with `print` inside the loop, where I/O and formatting dominate everything you are trying to measure.

## Security

- `Python.evaluate()` / `Python.eval()` on data from a request. Any string you pass is executed by the in-process CPython interpreter, which is remote code execution with extra steps. Build values with typed APIs; never assemble Python source from input.
- `Python.add_to_path()` pointing at a writable directory. The next `import_module("numpy")` can resolve to an attacker's file in that directory. Use absolute, read-only paths and pin the environment.
- `UnsafePointer` arithmetic over lengths taken from input. A single missing check is an out-of-bounds read or write, and `unsafe_ptr().load/store` will not check for you. Validate at the boundary and keep `check_bounds` on the parsing path.
- `-D ASSERT=none` in a service that parses untrusted data. This compiles the bounds checks out of every collection access in the program; disable asserts per collection or per loop after measurement, not for the whole build.
- C FFI string and length mismatches. Passing a `Span` or `String` to a C function that assumes NUL termination, or omitting the length argument, is the classic overrun; agree on the convention explicitly at every call site.
- GPU kernels with host-derived grid sizes and no clamping. Bounds checks are off by default on GPU, so an over-large grid reads past the buffer silently; validate the shape on the host and run the kernel tests with `-D ASSERT=all`.
- Toolchain and package supply chain. A `.mojoc` is locked to the compiler that produced it, and a conda package can ship anything at all; pin `mojo-compiler` and a full 40-character commit SHA in `recipe.yaml` so a build is reproducible and reviewable.
- Runtime environment drift for `mojo build` output. Binaries load CPython and its packages from whatever environment they are started in, so an operator can change the behaviour of a "compiled" program by editing a `.py` file on the path. Ship and pin the environment.

## Review checklist

1. Every function is `def`; no `fn`, `alias`, `let`, `@parameter` or `borrowed`/`inout`/`owned` survives in the diff.
2. Argument conventions match intent: borrowed where read-only, `mut` where in place, `var` only where ownership transfers, `out self` in constructors.
3. No `.copy()` inside a loop, and no large struct passed by value that could be borrowed.
4. New structs declare `Movable` or `Copyable` deliberately; `ImplicitlyCopyable` only for cheap, side-effect-free types.
5. No `PythonObject` reaches a loop that runs per element; Python calls sit at the boundary and their errors are handled.
6. `comptime` is used for anything constant (dtype, width, flags) instead of a runtime branch, and `-D` defines are read through `std.sys.defines`.
7. Tests exist in a separate `test/` tree, each file has a `TestSuite` main, and they are run in CI with `-D ASSERT=all`.
8. No new `-D ASSERT=none` anywhere; any removed check is justified by a benchmark in the description.
9. Indices are derived from `len()` and never negative; container references are not held across an append or insert.
10. Every `raises` is either handled at a boundary or propagated explicitly — no silent `try`/`except` that swallows the message.
11. `UnsafePointer`, `alloc` and FFI calls carry an explicit length and an explicit ownership comment.
12. `mojo format` is clean and the build has no new warnings (`--Werror` where the project uses it).

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://docs.modular.com/mojo/](https://docs.modular.com/mojo/)
