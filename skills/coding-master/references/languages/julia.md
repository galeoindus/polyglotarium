# Julia

## Snapshot
Dynamically typed with multiple dispatch, JIT-compiled, 1-based indexing, column-major arrays, GC'd. Fast when types are stable and slow when they are not — type instability is the central performance defect. Best for numerical and scientific computing.

## Commands
```bash
julia script.jl
julia --project=. -e 'using Pkg; Pkg.instantiate()'
julia --project=. -e 'using Pkg; Pkg.test()'
julia -e 'using Profile; @profile f(); Profile.print()'
julia -e 'using BenchmarkTools; @benchmark f(x)'
julia --project=. -t auto script.jl     # threads
julia --project=. -e 'using JET; @report_opt f(1)'
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Type instability (an untyped container or a union return) | 10–100× slower | annotate fields, `@code_warntype`, concrete types |
| Global variables in a function | slow, untyped | pass as arguments, or `const` |
| Growing an array in a loop | O(n²) | `push!` with `sizehint!`, or preallocate |
| Column-major misunderstanding | very slow iteration | iterate columns first (first index innermost) |
| `Array{Any}` | boxing on every element | concrete element type |
| Float vs Int in a loop | type instability | consistent types |
| Broadcasting vs loop confusion | wrong shape or slow | `.` operators for vectorised, loops when clearer |
| `==` on floats | false | `isapprox` |
| Mutating a function argument unexpectedly | aliasing bugs | `!` convention, document mutation |
| `@time` including compilation | misleading | `@btime` from BenchmarkTools, after a warm-up |
| Missing `const` on a module-level constant | recompilation, slow access | `const X = ...` |

## Debugging
`@code_warntype f(x)` for type stability (red `Any` is the problem), `@code_llvm`/`@code_native` for what was generated. `Infiltrator.jl` `@infiltrate` for a real breakpoint inside a function. `Debugger.jl` `@enter f(x)` for stepping. `JET.jl` for static error detection. Errors name the method and the argument types — a `MethodError` almost always means a type mismatch, not a missing function.

## Error decoder
`MethodError: no method matching f(::Int64)` → the signature does not accept that type; read the "closest candidates" list. `UndefVarError` → a typo or a missing `using`. `BoundsError` → an index out of range (1-based). `DimensionMismatch` → array shapes. `StackOverflowError` → infinite recursion. `InexactError` → a float where an integer was required. Full table: `../core/error-message-decoder.md`.

## Performance
`@btime` and `Profile` first. Wins: kill type instability, avoid globals, preallocate and `sizehint!`, iterate in memory order, `@views`/`@inbounds` only with proven bounds, `StaticArrays` for tiny fixed arrays, multithread with `Threads.@threads` over independent work, and check allocation counts with `@time` before blaming the algorithm.

## Review checklist
1. No untyped globals in hot code; module-level constants are `const`.
2. Struct fields have concrete types; no `Array{Any}` in a hot path.
3. `@code_warntype` clean on the hot functions.
4. Mutation marked with `!` and documented.
5. `isapprox` for float comparisons.
6. Iteration order respects column-major layout.
7. `Pkg.test()` green; `Project.toml`/`Manifest.toml` committed.
8. Benchmarks (`@btime`) exist for the performance-critical path.
