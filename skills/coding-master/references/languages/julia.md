# Julia

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multiple dispatch as the organising abstraction; imperative, functional and array-oriented styles are all idiomatic. Dynamically typed, with optional annotations that select methods and drive code generation rather than enforce anything |
| Runtime or VM | No bytecode VM. Each method is JIT-compiled through LLVM to native code for the concrete argument types it is first called with. Non-moving mark-sweep GC; tasks over a thread pool sized by `-t` |
| Package and build tool | Pkg: `Project.toml` (direct deps, compat bounds) plus `Manifest.toml` (exact resolution). Precompiled `.ji` caches and, since 1.11, native `pkgimage` caches. `juliaup` for toolchains, `JuliaC.jl` for trimmed apps |
| Test runner | `Test` stdlib: `@testset`, `@test`, `@test_throws`, `@test_broken`, `@inferred`. Run with `Pkg.test()`, which builds a throwaway env from `test/Project.toml` |
| Linter | None official. JET.jl for inference errors, Aqua.jl for package QA (ambiguities, unbound type params, stale deps), plus `--depwarn=error` and `--check-bounds=yes` |
| Formatter | JuliaFormatter.jl, configured by `.JuliaFormatter.toml`. Not bundled, and not the only style in circulation (Blue, SciML, YASGuide) |
| Debugger | Debugger.jl (`@enter`, `@run`) and Infiltrator.jl (`@infiltrate`). In practice `@code_warntype` finds more bugs than the stepper |
| Profiler | `Profile` stdlib plus ProfileView.jl or PProf.jl; `Profile.Allocs` for allocation records; BenchmarkTools.jl `@btime` for timing |
| Release cadence | Minor releases roughly every 4-6 months, with designated LTS versions supported for about three years; patch releases as needed. Check the current release before pinning |
| Where it is used | Scientific computing, differential equations (SciML), optimisation and energy modelling (JuMP), ML research (Flux, Lux), bioinformatics (BioJulia), geospatial (ArchGDAL), actuarial work |
| File and entry point | `.jl` everywhere. A script runs top to bottom; a package is `src/MyPkg.jl` containing `module MyPkg ... end` |
| Loaded-by-default stdlibs | `Base`, `Core`, `LinearAlgebra`, `SparseArrays`, `Random`, `Statistics`, `Dates`, `Printf`, `Pkg`, `Test`, `Profile`, `Distributed`, `Serialization`, `Logging`, `TOML` |

## Snapshot

Julia's type system is a lattice of abstract and concrete types, and a function is a generic function with many methods attached to it. `f(1)` and `f(1.0)` do not run one function with a branch — they run two different compiled methods, chosen by the concrete types of every argument. That single mechanism replaces overloading, templates, and most uses of a visitor or strategy pattern. Annotations are not checks on values; they are predicates on which method applies, and the compiler infers the rest.

Code is compiled at run time, per signature, on first call. Your code is never compiled ahead of time — only stdlib and package code that an author precompiled into a `.ji` or pkgimage. So the first call to `solve(data)` may take two seconds and the second forty microseconds, and both numbers are real. Time-to-first-result and type stability dominate perceived speed and actual speed respectively; confusing the two is the most common way people optimise the wrong thing.

Memory comes from a non-moving mark-sweep collector with generational behaviour since 1.10. Non-moving matters: arrays never relocate, so a `Ptr` into a `Vector` stays valid for the object's lifetime, which is why `ccall` and `unsafe_wrap` are usable in production. Arrays are column-major and 1-based by default; `OffsetArrays` changes the base, never the memory order.

Concurrency is task-based: `@spawn` creates a `Task`, `@sync` waits for children, `Threads.@threads` splits a loop, `-t N` sets the thread count. Nothing checks for data races, so the discipline is: partition indices, give each task its own output buffer, use `Threads.Atomic` or a lock only where a partition is impossible. `Distributed` is a separate model — multi-process, serialising arguments, failing differently.

Where it sits today: the language you reach for when a Python prototype needs a C or Fortran rewrite and you would rather not maintain three languages.

## Language tour

**Structs are concrete and typed.** No inheritance for data; fields are declared with types, and a struct cannot gain fields later.

```julia
abstract type Shape end
struct Circle <: Shape; r::Float64; end
struct Rect <: Shape; w::Float64; h::Float64; end

area(c::Circle) = π * c.r^2
area(r::Rect) = r.w * r.h
area.((Circle(1.0), Rect(2.0, 3.0)))     # broadcast over a tuple
```

**Parametric structs keep element types concrete.** `struct Sample{T<:Real}` with `values::Vector{T}` and `label::Symbol` makes `Sample{Float64}` hold an unboxed `Vector{Float64}`, while bare `Sample` is an abstract `UnionAll` you cannot instantiate.

**Methods accumulate on the generic function**, from any file or package, newest definition winning for matching signatures — which is what makes both extension and accidental breakage easy.

```julia
describe(x::Integer) = "integer $(x)"
describe(x::AbstractFloat) = "float $(x)"
describe(x) = "something else: $(typeof(x))"
```

**Interfaces are duck-typed conventions, not declarations.** Subtype `AbstractArray` and implement `size`, `getindex`, optionally `axes`/`IndexStyle`. Iteration needs `iterate`; printing needs `show`. A missing method surfaces as a `MethodError` at the call site, not at the type definition.

**Multiple return values are tuples**, destructured by assignment: `lo, hi = extrema(xs)`, `return lo, hi, mean`.

**Broadcast is the vectorised layer, and it is not a macro.** The dot syntax fuses elementwise operations into one loop with no temporaries:

```julia
x = collect(1.0:1.0e6)
y = @. sin(x) + 2 * cos(x)      # one fused loop, no intermediates
z = similar(x); @. z = sin(x) + 2 * cos(x)    # into preallocated output
```

**Exceptions are typed.** `struct ConfigError <: Exception; msg::String; end` with `Base.showerror(io, e) = print(io, "ConfigError: ", e.msg)`. `catch e` catches interrupts too, so narrow: `catch e; e isa ConfigError || rethrow(); ...`.

**Macros are functions from expressions to expressions**, expanded before lowering. Write one when you must control evaluation (a block, a symbol, a short circuit); write a function when you need a value.

```julia
macro timed(ex)
    quote
        local t0 = time_ns()
        local val = $(esc(ex))
        (val, (time_ns() - t0) / 1e9)
    end
end
```

**Strings are UTF-8 and indexed by byte.** `length(s)` counts characters, `ncodeunits(s)` counts bytes, `eachindex(s)` yields valid offsets. Use `eachindex`, `nextind` or `collect(s)` when iterating; `s[2]` on `"αβ"` throws `StringIndexError`.

## Project structure

```text
MyPkg/
  Project.toml              name, uuid, version, [deps], [compat], [weakdeps], [extensions]
  Manifest.toml             exact resolved versions; commit for apps, not for libraries
  LocalPreferences.toml     per-machine overrides for preference-driven packages
  src/MyPkg.jl              module MyPkg ... include("types.jl") ... end
  src/solve.jl              implementation; docstring above every public method
  ext/MyPkgPlotsExt.jl      package extension, loaded only when a weak dep is present
  test/runtests.jl          top-level @testset; this is what Pkg.test() runs
  test/Project.toml         test-only deps: Test, Aqua, JET, BenchmarkTools
  bench/benchmarks.jl       BenchmarkTools group, run manually or in CI
  docs/make.jl              Documenter build
  .JuliaFormatter.toml      formatter configuration
```

A `Project.toml` that will actually resolve downstream:

```toml
name = "MyPkg"
uuid = "6b1f3a2e-0c4d-4a1e-9f6c-2f7b8d1e5a30"
version = "0.3.1"

[deps]
LinearAlgebra = "37e2e46d-f89d-539d-b4ee-838fcccc9c8e"

[weakdeps]
Plots = "91a5bcdd-55d7-5caf-9e0b-520d859cae80"

[extensions]
MyPkgPlotsExt = "Plots"

[compat]
Plots = "1.38"
julia = "1.10"
```

Three things make it correct: the `uuid` is present and never changes (it is the identity downstream resolution uses), `[compat]` bounds every dependency and `julia` itself, and `[weakdeps]`/`[extensions]` put optional integrations in `ext/` instead of forcing `Plots` on everyone.

Where beginners go wrong, in order of frequency:

- `Pkg.add` into the default global environment instead of the project. It runs on their machine and cannot be reproduced on CI. Fix: `Pkg.activate(".")` first, or always launch with `--project=.`.
- No `uuid`, so the package cannot be `dev`ed or depended on and `Pkg` reports `expected package MyPkg to exist at path ...` in confusing ways.
- `using` statements inside function bodies: a lookup per call, invisible to precompilation, and order-dependent `UndefVarError` on a cold load.
- No `test/Project.toml`, so `Pkg.add("Aqua")` in the REPL promotes a test tool into the library's real dependencies and every user installs it.
- Committing `Manifest.toml` for a library — downstream resolution must stay free. For an application or an analysis repository, commit it; that is the reproducibility argument.
- Hand-editing `Manifest.toml`. Use `Pkg.pin`, `Pkg.free`, `Pkg.update(names=[...])`.

## Toolchain

```bash
 # Toolchains
juliaup add 1.11 && juliaup default 1.11     # check the current release before pinning
juliaup status && julia +1.11 --version

 # Create a package skeleton (Project.toml, src/, test/)
julia -e 'using Pkg; Pkg.generate("MyPkg")'

 # Dependencies, inside the project environment
julia --project=. -e 'using Pkg; Pkg.instantiate()'
julia --project=. -e 'using Pkg; Pkg.add("JSON3")'
julia --project=. -e 'using Pkg; Pkg.status(; outdated=true)'
julia --project=. -e 'using Pkg; Pkg.pin(name="JSON3", version="1.14.0")'
julia --project=. -e 'using Pkg; Pkg.develop(path="../MyPkg")'
julia --project=. -e 'using Pkg; Pkg.precompile(strict=true)'

 # Run
julia --project=. --startup-file=no script.jl
julia --project=. -t auto script.jl                  # threads = all cores
julia --project=. -t 8 --heap-size-hint=8G script.jl
julia --project=. --pkgimages=no script.jl           # disable native code cache (1.11+)
julia --project=. -O0 script.jl                      # fast compile, slow code: edit loop
julia --project=. --compile=min --trace-compile=stderr script.jl

 # Test
julia --project=. -e 'using Pkg; Pkg.test()'
julia --project=. -e 'using Pkg; Pkg.test("MyPkg"; julia_args=["--check-bounds=yes"])'
julia --project=. --depwarn=error test/runtests.jl
julia --project=. --code-coverage=user test/runtests.jl     # then Coverage.jl
julia --project=. -e 'using Aqua, MyPkg; Aqua.test_all(MyPkg)'

 # Static analysis
julia --project=. -e 'using JET; JET.report_package("MyPkg")'
julia --project=. -e 'using JET, MyPkg; JET.@report_opt MyPkg.solve(1.0)'

 # Format (JuliaFormatter is not in the stdlib)
julia --project=@. -e 'using JuliaFormatter; format(".")'
julia --project=@. -e 'using JuliaFormatter; format(".", overwrite=false)'   # CI: fail, do not rewrite

 # Profile and benchmark
julia --project=. -e 'using Profile; @profile MyPkg.solve(x); Profile.print()'
julia --project=. -e 'using BenchmarkTools; @btime MyPkg.solve($x)'
julia --project=. -e 'using Profile, ProfileView; @profview MyPkg.solve(x)'
julia --project=. -e 'using Profile; Profile.Allocs.@profile sample_rate=0.01 MyPkg.solve(x)'

 # Interactive debugging
julia --project=. -i -e 'using Debugger, MyPkg; @run MyPkg.solve(1.0)'
julia --project=. --trace-eval test/runtests.jl      # watch top-level evaluation
```

Two flags worth internalising. `--startup-file=no` removes `~/.julia/config/startup.jl` from the picture, which is where half the "works for me" differences come from. `-O0` with `--compile=min` is right while editing logic in a slow-starting package; switch back before measuring.

`Pkg.test()` does more than run `test/runtests.jl`: it builds a temporary environment from `test/Project.toml` (or `[extras]`/`[targets]`), instantiates it in isolation, and runs the tests with the package `dev`ed in. That isolation is why a test can pass under `julia test/runtests.jl` and fail under `Pkg.test()` — the standalone run sees your global environment.

## Idioms that matter

- **Dispatch instead of branching on type.** `f(x::AbstractVector)` and `f(x::AbstractMatrix)` compile a specialised method each; `if x isa Vector` inside one method defeats the compiler. If you are writing `typeof(x) === ...`, the method table should be doing that work.
- **Every method should return one concrete type.** Returning `Float64` on one branch and `Nothing` on another forces boxing at every call site — the single largest performance defect in Julia code. Return a sentinel, or a `Union` of two or three members the compiler can still split on.
- **Type every struct field concretely, and parametrise.** `struct S; x; end` stores `x::Any` and boxes it; `struct S{T}; x::T; end` lets the compiler keep it in registers.
- **Never use non-`const` globals inside functions.** A global's type can change at any time, so the compiler re-resolves it on every access. Pass it in, or declare `const CACHE = Dict{String,Int}()` — `const` binds the binding, not the contents, so the dict stays mutable.
- **Containers should have concrete element types.** `Vector{Real}` boxes each element and dispatches dynamically. Use `Vector{Float64}`, or parametrise the function on `T` and let it specialise.
- **Respect column-major order.** The first index is contiguous, so `for j in axes(A,2), i in axes(A,1)` walks memory in order and is several times faster than the transposed loop.
- **`@views` for slices, `.=` for in-place broadcast.** `A[1:10, :]` allocates a copy per call; `@views A[1:10, :]` and `A[1:10, :] .= 0` do not.
- **Iterate with `eachindex`/`axes`, not `1:length(x)`.** Offset axes make the hardcoded range wrong, and `eachindex` is what the compiler optimises best.
- **The trailing `!` marks mutation.** `sort!` versus `sort`, `push!` versus `vcat`. A function that mutates an argument without the `!` is a latent aliasing bug.
- **Compare floats with `isapprox`, never `==`.** `0.1 + 0.2 == 0.3` is false. In tests, `@test a ≈ b` with a deliberate tolerance.
- **Handle `missing` at boundaries.** `ismissing`, `coalesce`, `skipmissing`, `passmissing` — not in the middle of arithmetic.
- **Assign arrays knowingly.** `b = a` aliases, `b = copy(a)` does not. Aliasing is the usual cause of "my function corrupted the caller's data" and of shared buffers across threads.
- **Docstrings above the definition, in signature order.** `"""..."""` immediately before it becomes `?name` output and Documenter input; separated by a blank line it is a free-floating string that does nothing.

## Common tasks, with code

### A complete small program

Reads meter readings from a CSV and writes a report, dispatching on output format. Run with `julia --project=. -t auto meter_report.jl readings.csv json`.

```julia
 # meter_report.jl
using Dates, Printf, Statistics

struct Reading
    ts::DateTime
    kwh::Float64
end

struct Meter
    id::String
    readings::Vector{Reading}
end

struct Anomaly
    at::DateTime
    kwh::Float64
end

const FMT = dateformat"yyyy-mm-dd HH:MM:SS"

function load_meters(path::AbstractString)::Vector{Meter}
    meters = Dict{String,Meter}()
    for line in eachline(path)
        (isempty(strip(line)) || startswith(line, "id,")) && continue
        parts = split(line, ',')
        length(parts) == 3 || throw(ArgumentError("bad row: $(repr(line))"))
        id, ts, kwh = strip.(parts)
        r = Reading(DateTime(ts, FMT), parse(Float64, kwh))
        if haskey(meters, id)
            push!(meters[id].readings, r)
        else
            meters[id] = Meter(id, [r])
        end
    end
    return sort!(collect(values(meters)); by = m -> m.id)
end

total_kwh(m::Meter) = sum(r -> r.kwh, m.readings)
peak_kwh(m::Meter) = maximum(r -> r.kwh, m.readings)

function anomalies(m::Meter; z::Float64 = 3.0)::Vector{Anomaly}
    length(m.readings) < 8 && return Anomaly[]
    ks = [r.kwh for r in m.readings]
    μ, σ = mean(ks), std(ks)
    σ == 0 && return Anomaly[]
    return [Anomaly(r.ts, r.kwh) for r in m.readings if abs(r.kwh - μ) > z * σ]
end

abstract type OutputFormat end
struct TextFormat <: OutputFormat end
struct JsonFormat <: OutputFormat end

function emit(io::IO, m::Meter, ::TextFormat)
    @printf(io, "%-6s %10.2f kWh  peak %7.2f  anomalies %d\n",
            m.id, total_kwh(m), peak_kwh(m), length(anomalies(m)))
end

function emit(io::IO, m::Meter, ::JsonFormat)
    @printf(io, "{\"id\":\"%s\",\"total\":%.3f,\"peak\":%.3f,\"anomalies\":%d}\n",
            m.id, total_kwh(m), peak_kwh(m), length(anomalies(m)))
end

pick_format(::Nothing) = TextFormat()
pick_format(s) = lowercase(s) == "json" ? JsonFormat() : TextFormat()

function main(args::Vector{String} = ARGS)
    isempty(args) && (println(stderr, "usage: meter_report.jl <csv> [text|json]"); return 1)
    meters = load_meters(args[1])
    fmt = pick_format(length(args) > 1 ? args[2] : nothing)
    open("report.out", "w") do io
        for m in meters
            emit(io, m, fmt)
        end
    end
    @printf(stderr, "wrote %d meters to report.out\n", length(meters))
    return 0
end

exit(main())
```

What makes this Julia rather than Python with different syntax: `emit` has methods instead of a format switch, `total_kwh` returns `Float64` on every path so the loop stays monomorphic, `load_meters` declares its return type so the element type is provable, and `Anomaly` is concrete so the comprehension produces `Vector{Anomaly}` and not `Vector{Any}`.

### Parallel map over independent work

```julia
using Base.Threads

function parallel_total(meters::Vector{Meter})::Float64
    partial = zeros(Float64, nthreads())
    @threads for i in eachindex(meters)      # each task writes its own slot
        partial[threadid()] += total_kwh(meters[i])
    end
    return sum(partial)
end
```

`threadid()` is the only shared write and it targets a distinct slot, which is why no lock is needed. A `+=` into one shared accumulator is a data race that silently loses counts.

## Testing and CI

```julia
 # test/runtests.jl
using Test
using MyPkg

@testset "MyPkg" begin
    @testset "total_kwh" begin
        m = Meter("m1", [Reading(DateTime(2026, 1, 1), 1.5),
                         Reading(DateTime(2026, 1, 2), 2.5)])
        @test total_kwh(m) == 4.0
        @test total_kwh(m) isa Float64
        @test_throws MethodError total_kwh("not a meter")
        @test @inferred(total_kwh(m)) == 4.0    # fails if the return type goes unstable
    end

    @testset "anomalies" begin
        flat = Meter("flat", [Reading(DateTime(2026, 1, i), 1.0) for i in 1:20])
        @test isempty(anomalies(flat))          # σ == 0 short circuit
        spiky = Meter("spiky", vcat(flat.readings, [Reading(DateTime(2026, 1, 21), 99.0)]))
        @test length(anomalies(spiky)) == 1
    end

    @testset "float comparisons" begin
        m = Meter("f", [Reading(DateTime(2026,1,1), 0.1), Reading(DateTime(2026,1,2), 0.2)])
        @test total_kwh(m) ≈ 0.3
    end
end
```

`@inferred` is the cheapest type-stability regression test in the language: it asserts that inference produces one concrete type and fails the day someone adds a `return nothing` branch.

```yaml
 # .github/workflows/ci.yml
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        julia-version: ['1.10', '1']
    steps:
      - uses: actions/checkout@v4
      - uses: julia-actions/setup-julia@v2
        with:
          version: ${{ matrix.julia-version }}
      - uses: julia-actions/cache@v2
      - uses: julia-actions/julia-buildpkg@v1
      - uses: julia-actions/julia-runtest@v1
      - uses: julia-actions/julia-processcoverage@v1
```

Test the LTS and the current stable in the matrix; testing only `1` hides the day the code starts requiring a new feature. Add a job that runs `Aqua.test_all` and `JET.report_package` and fails on their output — they catch ambiguities, unbound type parameters, stale deps and inference errors that no unit test will.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Type instability | 10-100x slowdown, allocations per call | Annotate the return, read `@code_warntype`, split into methods with concrete returns |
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
| Integer index into a `String` | `StringIndexError` on non-ASCII text | `eachindex(str)`, `nextind`, `collect(str)` |
| Soft scope at top level | A `for` loop at global scope does not update the outer variable | Wrap in a function or a `let` block |
| `missing` in an `if` | `TypeError: non-boolean (Missing) used in boolean context` | `ismissing`, `coalesce`, `skipmissing` |
| Package added to the global env | Works locally, fails on CI | `Pkg.activate(project)` then `Pkg.add`; commit `Project.toml` |
| Method ambiguity | `MethodError: ambiguous` on the one combination you did not test | `Aqua.test_all` in CI; add a disambiguating method |
| `push!` from several threads into one vector | Lost elements, corrupt internal state, no error | Per-task buffers then `append!`; or a `Channel` |
| Stale precompile cache | Edits not taking effect after changing a dependency | `Pkg.precompile()`, or delete `~/.julia/compiled/v1.11/MyPkg` |

## Debugging

`@code_warntype` is the first tool, not the debugger: it prints the inferred type of every variable and flags non-concrete ones in red (as `Any` or a `Union` when colour is off). `@code_typed` shows optimised IR after inference, `@code_llvm`/`@code_native` the generated code, `@which f(x)` the exact method that will run — which settles "why is it taking the generic path" in one line.

```bash
julia --project=. -e 'using MyPkg; @code_warntype MyPkg.solve(1.0)'
julia --project=. -e 'using MyPkg; @code_typed MyPkg.solve(1.0)'
julia --project=. -e 'using MyPkg; @which MyPkg.solve(1.0)'
julia --project=. -e 'using JET; JET.@report_opt MyPkg.solve(1.0)'
julia --project=. -i -e 'using Debugger, MyPkg; @enter MyPkg.solve(1.0)'   # n, s, fr, @locals
julia --project=. --trace-eval test/runtests.jl                            # locate a hang
julia --project=. --check-bounds=yes script.jl                             # hunting corruption
julia --project=. --startup-file=no script.jl                              # rule out startup.jl
```

A Julia stack trace is numbered and read from the bottom up: the last frame is the throw site, and each frame carries argument types, which is the part that matters. A `MethodError` is a type mismatch, not a missing function — the "closest candidates" list shows which signatures exist and which argument failed to match. `LoadError` wrapping another error during precompilation means the package failed to load, not that your script is wrong.

Four tells that identify the usual culprit:

- Slow the first time and fast the second is compilation latency, not an algorithm. Confirm with `@time` on the second call.
- A `MethodError` naming `::Missing` means missing data flowed into numeric code; fix the boundary, not the method table.
- A 50x slowdown that appeared after adding one field to a struct is type instability; `@code_warntype` confirms in seconds.
- `MethodError: ambiguous` means two methods tie on the argument types; `Aqua.test_all` finds every one before a user does.

For a hang, `Ctrl-C` prints where the interpreter was; `JULIA_DEBUG=loading julia --project=. -e 'using MyPkg'` prints the loading sequence when a package hangs during precompilation; `@info`/`@debug` from `Logging` beats print statements because it carries module and line.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `MethodError: no method matching f(::Int64, ::String)` | No method accepts those types | Read "closest candidates"; convert the argument or add a method |
| `MethodError: ambiguous ...` | Two methods tie for the same signature | Add an explicit method for the ambiguous combination |
| `UndefVarError: x not defined` | Typo, wrong scope, or a missing `using` | Check module scope; `import` the name explicitly |
| `BoundsError: attempt to access 3-element Vector{Int64} at index [4]` | Index out of range (1-based) | `eachindex`, `axes`, or fix the off-by-one |
| `DimensionMismatch: A has dimensions (3,4) but B has dimensions (3,3)` | Shapes do not align | Check `size`, transpose with `'` or `permutedims` |
| `StringIndexError: invalid index [2] for string` | Index into the middle of a UTF-8 character | `eachindex`, `nextind`, or `collect(str)` |
| `TypeError: non-boolean (Missing) used in boolean context` | `missing` reached an `if`/`&&` | `ismissing`, `coalesce`, `skipmissing` |
| `ArgumentError: Package Foo not found in current path` | Dependency not added to this environment | `julia --project=. -e 'using Pkg; Pkg.add("Foo")'` |
| `StackOverflowError` | Unbounded recursion, or a method calling itself through a conversion | Add a base case; look for `f(x::T) = f(convert(T, x))` |
| `ERROR: LoadError: ...` during precompilation | The package failed while loading | Read the innermost error; test with `--startup-file=no` |
| `OutOfMemoryError` | Materialising a huge broadcast or slice | `@views`, chunk the work, or `--heap-size-hint` |
| `Test.FallbackTestSetException: Some tests did not pass` | `Pkg.test()` had failures | Read the per-`@testset` breakdown above the summary |
| `ConcurrencyViolationError` (1.11+) | A mutable container used from two tasks at once | Give each task its own container; lock only where unavoidable |

## Performance

Cost lives in four places: dispatch and boxing from type instability, allocation (slices, temporaries, growing arrays), cache misses from wrong iteration order, and compilation latency. The first three are algorithmic in effect; the fourth is what users feel first and most often mistake for the other three.

Measure in this order: `@time` once to see allocations, `@btime` for a real timing after warm-up, `@code_warntype` for inferred types, then `Profile`/`ProfileView` for where the time goes. `@allocated` and `Profile.Allocs` answer "what is allocating", usually the same question as "why is this slow".

```julia
using BenchmarkTools
x = rand(1000)

@time  solve(x)            # first call: includes compilation. Read the allocations, not the time
@time  solve(x)            # second call: the real timing
@btime solve($x)           # interpolate the variable, or you are measuring a global
@ballocated solve($x)      # bytes per call: the number that predicts GC pressure
```

Wins in order:

1. Remove non-`const` globals and type the struct fields; often 10-100x on its own.
2. Fix type instability at the source: one concrete return type per method, no `Union` of hot-path types.
3. Stop allocating: `@views`, `.=` into preallocated output, `similar` instead of `vcat` in a loop, `sizehint!` before `push!`.
4. Iterate in memory order, first index innermost, with `eachindex`/`axes` so bounds become provable.
5. Make dispatch static where it matters: parametrise on the element type, avoid `Vector{AbstractType}`, keep `Function` arguments concrete.
6. Multithread independent work with `Threads.@threads` or `@sync`/`@spawn`; keep per-task state separate rather than locking.
7. Reduce time-to-first-result with `PrecompileTools.@compile_workload` around the real entry points.

### The compile-time problem

Two latencies get conflated. Package load time is the cost of `using MyPkg`: deserialising precompiled code, fixed per package. First-call latency (TTFX) is compiling the specific method for your argument types, and it scales with how many distinct signatures the workload touches — which is why a plotting script hitting forty methods feels worse than a solver hitting three.

```julia
 # src/precompile.jl, included at the end of the module
using PrecompileTools: @compile_workload, @setup_workload

@setup_workload begin
    path = joinpath(@__DIR__, "..", "test", "sample.csv")
    isfile(path) || return
    meters = load_meters(path)
    @compile_workload begin
        for m in meters
            total_kwh(m); peak_kwh(m); anomalies(m)
            emit(devnull, m, TextFormat())
        end
    end
end
```

`@compile_workload` runs the block during precompilation and records native code so the first real call is already compiled; `@setup_workload` keeps fixture construction out of the recorded cost. Keep the workload small and representative — one that touches everything doubles precompile time and helps nobody. Since 1.11 the recorded code lives in `pkgimage` files under `~/.julia/compiled/v1.11/MyPkg/`, and `--pkgimages=no` turns it off when a stale cache is lying to you.

The other half is invalidation: editing one method can invalidate precompiled code for many downstream packages, which recompile on the next load with no warning beyond a slow `using`. `SnoopCompile.jl` reports what invalidated what; reach for it when `using` a big stack takes 30 seconds after a small edit.

## Where it hurts at scale

- **Deployment.** Shipping Julia means shipping a runtime. `PackageCompiler.jl` builds a sysimage and app bundle; `JuliaC.jl` is the newer trimmed-binary route. Either way the artefact is tens to hundreds of megabytes and does not start like a Go binary. Plan for a container, not a 20 MB static executable.
- **Precompilation in CI.** A cold `Pkg.instantiate(); Pkg.precompile()` on a large SciML stack takes minutes to tens of minutes. Cache `~/.julia` between runs and pin the manifest so the cache hits.
- **Invalidation cascades.** A small edit to a widely used internal method can invalidate the downstream graph. Keep core generic functions narrow, and track `using` time as a regression metric.
- **Threads.** `-t` defaults to 1 in many launchers, so threaded code silently runs serially — correct but slow, the good failure. The bad failure is a shared mutable container touched from two tasks; since 1.11 some paths raise `ConcurrencyViolationError`, which is a diagnosis rather than a guarantee.
- **Distributed.** Every worker needs the same environment and package versions, and closures are serialised — a closure capturing a large array sends the whole array. `@everywhere` at scale becomes a startup storm; precompile before spawning.

## Style and conventions

The official style guide is short and mostly about naming; Blue, SciML and YASGuide add formatting rules JuliaFormatter can enforce. Pick one, put it in `.JuliaFormatter.toml`, stop discussing it.

- **Names.** `snake_case` for functions and variables, `CamelCase` for types and modules, `SCREAMING_SNAKE_CASE` only for true constants. `!` suffix for mutation, nothing otherwise. Predicates start with `is`/`has` and return `Bool`.
- **Argument order.** Mutated argument first (`sort!(v)`), then the object of the verb, then options as keywords. Keyword arguments for anything a caller would vary; positional for the data the function is about.
- **Docstrings.** Every exported name gets one, with a signature block, a description, and a `# Examples` section that Documenter executes as a doctest. Executed examples are the only documentation that cannot rot.
- **`export` sparingly.** An exported name is API. Export what a user types at the REPL daily; use `using MyPkg: thing` otherwise.
- **Comments explain why.** The code says what. A comment naming the paper, the tolerance choice, or the reason for an `@inbounds` earns its line.

## Security

- **`Serialization.deserialize` on untrusted bytes.** The documented contract is that it can execute arbitrary code; it is for trusted caches and inter-process handoff only.
- **Shell interpolation.** Backticks do not invoke a shell, so ``run(`ls $userarg`)`` passes the argument literally; ``run(`sh -c $userarg`)`` and `Cmd(["sh","-c",s])` reintroduce full injection. Build `Cmd` vectors with separate arguments.
- **Package supply chain.** `Pkg.add` from a URL or an unregistered repo runs `deps/build.jl` at install time, so adding a dependency executes code. Prefer registered packages and read a new dependency's build script.
- **HTTP without verification.** `sslconfig = false` or a permissive `verify_mode` in `HTTP.jl`/`Downloads` removes transport security. Leave verification on, cap redirects, validate the final URL before writing to disk.

## Review checklist

1. No non-`const` globals read or written inside hot functions.
2. Every struct field has a concrete type or is a type parameter; no `Any` fields on the hot path.
3. `@code_warntype` on the main entry points shows no red `Any`/`Union`, and `@inferred` covers the critical ones in tests.
4. Containers have concrete element types; no `Vector{Any}` or `Dict{Any,Any}` in a loop.
5. Mutation is marked with `!` and does not silently alias a caller's array.
6. Slices in loops use `@views`/`view`; broadcast uses `.=` into preallocated destinations.
7. Iteration uses `eachindex`/`axes` and respects column-major order.
8. Float comparisons use `isapprox`; `missing` is handled at boundaries.
9. `Project.toml` has a `uuid`, `[compat]` bounds for every dep and for `julia`, and `test/Project.toml` exists.
10. `Pkg.test()` is green and Aqua's ambiguity and unbound-type-parameter checks pass.
11. Shared mutable state across threads is absent, or behind a lock with a comment saying why a partition is impossible.
12. No `eval`, `Meta.parse` or `deserialize` on data from a user, a file or the network.

## Primary sources and version checks

- [Julia language documentation](https://docs.julialang.org/)
- [Julia manual: performance tips](https://docs.julialang.org/en/v1/manual/performance-tips/)
- [Julia manual: multi-threading](https://docs.julialang.org/en/v1/manual/multi-threading/)
- [Julia NEWS: release notes per version](https://docs.julialang.org/en/v1/NEWS/)
- [Pkg documentation: environments, manifests, extensions](https://pkgdocs.julialang.org/)
- [Julia releases on GitHub](https://github.com/JuliaLang/julia/releases)
- [Julia downloads and platform support](https://julialang.org/downloads/)
- [Julia manual: style guide](https://docs.julialang.org/en/v1/manual/style-guide/)
- [Test standard library reference](https://docs.julialang.org/en/v1/stdlib/Test/)
