# Julia

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multiple dispatch as the core abstraction, functional and array-oriented in style. Dynamically typed with optional annotations; annotations drive dispatch and performance, not enforcement |
| Runtime or VM | JIT to native code through LLVM, compiled per method signature on first call; non-moving mark-sweep GC; no bytecode VM at run time |
| Package and build tool | Pkg with `Project.toml` + `Manifest.toml`; precompiled method caches (`.ji`); `juliaup` for toolchains; `JuliaC.jl` for trimmed binaries |
| Test runner | `Test` standard library (`@testset`, `@test`) executed by `Pkg.test()` |
| Linter | No official linter: JET.jl for static errors and `@report_opt`, Aqua.jl for package QA, `--depwarn=error` |
| Formatter | JuliaFormatter.jl (`format(".")`); not bundled with Julia |
| Debugger | Debugger.jl (`@enter`, `@run`) and Infiltrator.jl (`@infiltrate`) |
| Profiler | `Profile` standard library + ProfileView.jl/PProf.jl; BenchmarkTools `@btime`; `@code_warntype` for the compiler's view |

## Snapshot

Julia is dynamically typed, and its type annotations exist to select methods and to let the compiler generate specialised code — a function is compiled separately for each concrete argument signature it is called with. Memory is managed by a non-moving mark-sweep GC, so arrays do not move and `unsafe` pointers into them stay valid; arrays are column-major and indexing is 1-based. Concurrency is task-based (`Task`, `@spawn`, `@sync`) over a thread pool sized by `-t`, with `Distributed` for multi-process work; there is no shared-memory race checker, so discipline and `@threads` over independent indices are the rule. Code is compiled at run time on first call, which is why time-to-first-result and type stability dominate both perceived speed and real speed. Today it is used for numerical and scientific computing, differential equations, optimisation, ML research, bioinformatics and geospatial work — anywhere a Python prototype needed a C or Fortran rewrite.

## Project structure

```
MyPkg/
  Project.toml              name, uuid, version, [deps], [compat], [weakdeps]
  Manifest.toml             exact resolved versions; commit for apps, not libraries
  src/MyPkg.jl              module MyPkg ... include(...) ... end
  src/types.jl              concrete structs, one concern per file
  src/solve.jl              implementation, docstring above every public method
  ext/MyPkgPlotsExt.jl      package extension, loaded only when a weak dep is present
  test/runtests.jl          top-level @testset; this is what Pkg.test() runs
  test/Project.toml         test-only deps: Test, Aqua, JET, BenchmarkTools
  bench/benchmarks.jl       BenchmarkTools group, run manually or in CI
  docs/make.jl              Documenter build
  .JuliaFormatter.toml      formatter configuration
```

Beginners `Pkg.add` into the default global environment instead of the project, so the code runs on their machine and cannot be reproduced on CI. They forget the `uuid` in `Project.toml`, or put `using` statements inside functions where they are both slow and invisible to precompilation. They also skip `test/Project.toml`, which silently promotes test-only packages into the library's real dependencies, and commit `Manifest.toml` for a library where downstream resolution should stay free.

## Toolchain

```bash
# Toolchains
juliaup add 1.13 && juliaup default 1.13
juliaup status
julia +1.13 --version

# Create a package (Project.toml + src/ + test/ skeleton)
julia -e 'using Pkg; Pkg.generate("MyPkg")'

# Dependencies, inside the project environment
julia --project=. -e 'using Pkg; Pkg.instantiate()'
julia --project=. -e 'using Pkg; Pkg.add("JSON3")'
julia --project=. -e 'using Pkg; Pkg.add(["Aqua", "JET"]); Pkg.status()'
julia --project=. -e 'using Pkg; Pkg.update(); Pkg.resolve()'
julia --project=. -e 'using Pkg; Pkg.precompile()'

# Run
julia --project=. src/MyPkg.jl
julia --project=. --startup-file=no script.jl
julia --project=. -t auto script.jl            # threads = all cores
julia --project=. --heap-size-hint=8G script.jl

# Test
julia --project=. -e 'using Pkg; Pkg.test()'
julia --project=. --check-bounds=yes test/runtests.jl
julia --project=. --depwarn=error test/runtests.jl
julia --project=. --code-coverage=user test/runtests.jl   # then Coverage.jl
julia --project=. -e 'using Aqua, MyPkg; Aqua.test_all(MyPkg)'

# Static analysis
julia --project=. -e 'using JET; JET.report_package("MyPkg")'
julia --project=. -e 'using JET, MyPkg; JET.@report_opt MyPkg.solve(1.0)'

# Format (JuliaFormatter is not in the stdlib)
julia --project=@. -e 'using JuliaFormatter; format(".")'
julia --project=@. -e 'using JuliaFormatter; format("src"; verbose=true)'

# Profile and benchmark
julia --project=. -e 'using Profile; @profile MyPkg.solve(x); Profile.print()'
julia --project=. -e 'using BenchmarkTools; @btime MyPkg.solve($x)'
julia --project=. -e 'using Profile, ProfileView; @profview MyPkg.solve(x)'

# Interactive debugging
julia --project=. -i -e 'using Debugger, MyPkg; @run MyPkg.solve(1.0)'
julia --project=. --trace-eval test/runtests.jl           # watch top-level evaluation
```

## Idioms that matter

- **Dispatch instead of branching on type.** `f(x::AbstractVector)`, `f(x::AbstractMatrix)` compiles a specialised method per signature; `if x isa Vector` inside one method defeats the compiler and slows every call.
- **Every method should return one concrete type.** A function returning `Float64` on one branch and `Nothing` on another forces boxing at every call site; that is the single largest performance defect in Julia code.
- **Type every struct field concretely, and parametrise the struct.** `struct S; x; end` stores `x::Any` and boxes it; `struct S{T}; x::T; end` lets the compiler keep it in registers.
- **Never use non-`const` globals inside functions.** A global's type can change at any time, so the compiler must re-resolve it on every access; pass it as an argument or mark it `const`.
- **Containers should have concrete element types.** `Vector{Real}` or `Vector{Any}` boxes each element and dispatches dynamically; use `Vector{Float64}`, or parametrise the function on `T` and let it specialise.
- **Respect column-major order.** The first index is contiguous, so `for j in axes(A,2), i in axes(A,1)` walks memory in order and is several times faster than the transposed loop on large arrays.
- **`@views` for slices, `.=` for in-place broadcast.** `A[1:10, :]` allocates a copy per call; `@views A[1:10, :]` and `A[1:10, :] .= 0` do not.
- **Iterate with `eachindex`/`axes`, not `1:length(x)`.** Offset arrays and non-1-based axes make the hardcoded range wrong; `eachindex` is also what the compiler can best optimise.
- **The trailing `!` marks mutation.** `sort!` vs `sort`, `push!` vs `vcat`: callers rely on that convention, and a function that mutates an argument without the `!` is a latent aliasing bug.
- **Compare floats with `isapprox`, never `==`.** Binary floating point makes `0.1 + 0.2 == 0.3` false; `isapprox(a, b)` with an explicit `rtol` is the honest comparison.
- **Handle `missing` explicitly.** `missing` propagates through arithmetic and throws `TypeError` in a boolean context, so use `ismissing`, `coalesce`, `skipmissing` or `passmissing` at the boundary rather than deep inside the algorithm.
- **Assign arrays knowingly.** `b = a` aliases; `b = copy(a)` does not. Aliasing is the most common source of "my function corrupted the caller's data" and of silently shared buffers across threads.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Type instability | 10-100x slowdown, allocations per call | Annotate the return, `@code_warntype`, split into methods with concrete returns |
| Non-`const` global in a function | Slow and unpredictable, worse as the session grows | Pass as an argument; `const` at module level |
| `Any`/abstract struct fields | Boxing on every access, dynamic dispatch | Parametrise the struct: `struct S{T}; x::T; end` |
| `Vector{Any}` or `Vector{Real}` | Element access allocates, iteration is slow | Concrete element type, or a function parametrised on the eltype |
| Growing an array in a loop | Superlinear time, GC pressure | `sizehint!`, preallocate with `similar`, or `push!` with a known bound |
| Wrong iteration order | Large arrays much slower than expected | Loop so the first index varies fastest |
| Slicing in a hot loop | Massive allocation counts | `@views`, `view`, or `.=` into a preallocated destination |
| `@time` on a first call | Includes compilation; conclusions are wrong | `@btime` from BenchmarkTools, after a warm-up call |
| `==` on floats | Tests fail intermittently | `isapprox` with an explicit tolerance |
| `1:length(x)` with offset axes | `BoundsError` or a silently skipped element | `eachindex(x)`, `axes(x, 1)` |
| `@inbounds` without proven bounds | Segfault or silent memory corruption | Remove it; use `--check-bounds=yes` when debugging |
| Integer index into a `String` | `StringIndexError` on non-ASCII text | `eachindex(str)`, `nextind`, `collect(str)`, `graphemes` |
| Soft scope at top level | A `for` loop at global scope does not update the outer variable | Wrap in a function or a `let` block |
| `missing` in an `if` | `TypeError: non-boolean (Missing) used in boolean context` | `ismissing`, `coalesce`, `skipmissing` |
| `Dict()` without parameters | `Dict{Any,Any}`: slow, boxes keys and values | `Dict{String,Int}()` |
| Integer division expectation | `1/2` gives `0.5`, then `InexactError` later | `div`, `÷`, `fld`, `cld` where integers are meant |
| World-age surprise | `MethodError` for a method defined at run time | `Base.invokelatest`, or restructure to avoid `eval` |
| Package added to the global env | Works locally, fails on CI | `Pkg.activate(project)` then `Pkg.add`; commit `Project.toml` |

## Debugging

`@code_warntype` is the first tool, not the debugger: it prints inferred types for every variable and flags non-concrete ones in red. `@code_typed` shows the optimised IR with concrete types, `@code_llvm`/`@code_native` the generated code, and `@which f(x)` names the exact method that will be called.

```bash
julia --project=. -e 'using MyPkg; @code_warntype MyPkg.solve(1.0)'
julia --project=. -e 'using MyPkg; @code_typed MyPkg.solve(1.0)'
julia --project=. -e 'using MyPkg; @which MyPkg.solve(1.0)'
julia --project=. -e 'using JET; JET.@report_opt MyPkg.solve(1.0)'
julia --project=. -i -e 'using Debugger, MyPkg; @enter MyPkg.solve(1.0)'   # step with `n`, `s`, `fr`, `@locals`
julia --project=. -e 'using Infiltrator; @infiltrate'                     # drop-in breakpoint inside a function
julia --project=. --trace-eval test/runtests.jl                           # locate a hang or slow precompile
julia --project=. --check-bounds=yes script.jl                            # force bounds checks while hunting corruption
```

A Julia stack trace is numbered and read from the bottom up: the last frame is the throw site, and each frame carries the argument types, which is the important part. A `MethodError` is a type mismatch, not a missing function — the "closest candidates" list shows what signatures exist and which argument failed to match. `LoadError` wrapping another error during precompilation means the package failed to load, not that your script is wrong; run with `--startup-file=no` and the error's real cause appears.

Three tells that identify the usual culprit: a function that is slow the first time and fast the second is compilation latency, not an algorithm; a `MethodError` naming `::Missing` means missing data flowed into numeric code; and a 50x slowdown that appeared after adding one field to a struct is type instability, confirmed in seconds with `@code_warntype`.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `MethodError: no method matching f(::Int64, ::String)` | No method accepts those types | Read "closest candidates"; convert the argument or add a method |
| `UndefVarError: x not defined` | Typo, wrong scope, or a missing `using` | Check the module scope; `import` the name explicitly |
| `BoundsError: attempt to access 3-element Vector{Int64} at index [4]` | Index out of range (1-based) | `eachindex`, `axes`, or fix the off-by-one |
| `DimensionMismatch: A has dimensions (3,4) but B has dimensions (3,3)` | Shapes do not align for the operation | Check `size`, transpose with `'` or `permutedims` |
| `InexactError: Int64(3.5)` | Assigning a float into an integer container | `round`/`floor`/`trunc` explicitly, or use a float container |
| `StringIndexError: invalid index [2] for string` | Index into the middle of a UTF-8 character | `eachindex`, `nextind`, or `collect(str)` |
| `TypeError: non-boolean (Missing) used in boolean context` | `missing` reached an `if`/`&&` | `ismissing`, `coalesce`, `skipmissing` |
| `ArgumentError: Package Foo not found in current path` | Dependency not added to this environment | `julia --project=. -e 'using Pkg; Pkg.add("Foo")'` |
| `KeyError: key "x" not found` | `Dict` lookup without a default | `get(d, k, default)`, `haskey`, or `get!` |
| `StackOverflowError` | Unbounded recursion, or a method calling itself through a conversion | Add a base case; check for an accidental `f(x::T) = f(convert(T, x))` loop |
| `ERROR: LoadError: …` during precompilation | The package failed while loading | Read the innermost error; test with `--startup-file=no` |
| `SingularException(3)` / `PosDefException` | Matrix is singular or not positive definite | Regularise, use `\` with a factorisation, or check the data |
| `OutOfMemoryError` | Materialising a huge broadcast or slice | Use `@views`, chunk the work, or `--heap-size-hint` |
| `Test.FallbackTestSetException: Some tests did not pass` | `Pkg.test()` had failures | Read the per-`@testset` breakdown above the summary line |

## Performance

Cost lives in three places: dynamic dispatch and boxing from type instability, allocation (slices, temporaries, growing arrays), and cache misses from wrong iteration order. Compilation latency is the fourth, and it is the one users feel first.

Measure in this order: `@time` once to see allocations, `@btime` from BenchmarkTools for a real timing after warm-up, `@code_warntype` for the inferred types, then `Profile`/`ProfileView` for where the time actually goes. `@allocated` and `Profile.Allocs` answer "what is allocating", which is usually the same question as "why is this slow".

Wins in order:

1. Remove non-`const` globals and type the struct fields; this alone often gives 10-100x.
2. Fix type instability at the source: one concrete return type per method, no `Union` of hot-path types.
3. Stop allocating: `@views` on slices, `.=` into preallocated output, `similar` instead of `vcat` in a loop, `sizehint!` before `push!`.
4. Iterate in memory order, first index innermost, and use `eachindex`/`axes` so the compiler can prove bounds.
5. Make dispatch static where it matters: parametrise on the element type, avoid `Vector{AbstractType}`, and keep `Function` arguments concrete or use `FunctionWrappers` sparingly.
6. Multithread independent work with `Threads.@threads` or `@sync`/`@spawn`, sized with `-t`; keep per-task state separate rather than locking.
7. For small fixed-size data, `StaticArrays` removes heap allocation entirely; for tight numeric loops, `@simd` and `LoopVectorization` pay off only after 1-5.
8. Reduce time-to-first-result with `PrecompileTools.@compile_workload` around the real entry points, and check TTFX as a metric rather than guessing.

The optimisation that wastes time: sprinkling `@inbounds`, `@simd` and `--compile=all` before the function is type-stable. On an unstable function they change nothing measurable and `@inbounds` on unproven bounds turns a `BoundsError` into memory corruption. The second waste is benchmarking with `@time` on a cold call and optimising the compiler's first-call latency as if it were the algorithm.

## Security

- **`eval` and `Meta.parse` on untrusted input.** `eval(Meta.parse(user_string))` executes arbitrary code with your process's privileges — this is the Julia equivalent of `eval` in a scripting language and it has no sandbox. Parse into a restricted data format (JSON, TOML) and dispatch on values instead.
- **`Serialization.deserialize` on untrusted bytes.** The documented contract is that deserialising untrusted data can execute arbitrary code; it is for trusted caches and inter-process handoff only, never for files a user uploads or bytes from the network.
- **Shell interpolation.** Backticks do not invoke a shell, so `run(`ls $userarg`)` passes the argument literally; but `run(`sh -c $userarg`)` and any `Cmd(["sh","-c",s])` reintroduce full shell injection. Never route user text through a shell; build `Cmd` vectors with separate arguments.
- **Package supply chain.** `Pkg.add` from a URL or an unregistered repo runs `deps/build.jl` at install time, so adding a dependency is executing code. Prefer registered packages, pin versions in `Manifest.toml` for applications, and review what a new dependency's build script does.
- **HTTP without verification.** Disabling TLS checks (`sslconfig = false`, custom `verify_mode`) or following redirects to unexpected schemes in `Downloads.download`/`HTTP.jl` removes transport security. Leave verification on, cap redirects, and validate the final URL before writing to disk.
- **Archive extraction path traversal.** Extracting an untrusted tarball or zip with entry names containing `../` writes outside the destination. Resolve each entry path against the destination root and reject anything that escapes it.
- **Non-cryptographic randomness.** `rand()` and `hash()` are fast, seeded and predictable; tokens, salts and session identifiers must come from `RandomDevice()` or the OS entropy source.
- **SQL built by string interpolation.** `DBInterface.execute(conn, "SELECT * FROM t WHERE id = '$id'")` is injectable exactly as in any other language. Use the driver's parameter binding, or `DBInterface.executemany` with placeholders.

## Review checklist

1. No non-`const` globals read or written inside hot functions.
2. Every struct field has a concrete type or is a type parameter; no `Any` fields in data structures on the hot path.
3. `@code_warntype` on the main entry points shows no red `Any`/`Union` on hot variables.
4. Containers have concrete element types; no `Vector{Any}` or `Dict{Any,Any}` in a loop.
5. Mutation is marked with `!` and does not silently alias a caller's array.
6. Slices in loops use `@views`/`view`; broadcast uses `.=` where the destination is preallocated.
7. Iteration uses `eachindex`/`axes` and respects column-major order.
8. Float comparisons use `isapprox`; `missing` is handled at boundaries, not in the middle of arithmetic.
9. `Project.toml` has a `uuid`, `[compat]` bounds, and a `test/Project.toml` for test-only deps.
10. `Pkg.test()` is green, and Aqua's ambiguities/unbound-type-parameters checks pass.
11. No `eval`, `Meta.parse` or `deserialize` on data that came from a user, a file or the network.
12. Benchmarks exist for the performance-critical path and are run with `@btime`, not `@time` on a cold call.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://docs.julialang.org/](https://docs.julialang.org/)
