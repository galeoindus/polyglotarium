# Julia

**एक नज़र में (हिंदी):** वैज्ञानिक कंप्यूटिंग की नई भाषा — Python जैसी आसान, C जैसी तेज़। सूत्र यही है: दो भाषाओं की समस्या खत्म।

| | |
|---|---|
| पहला रिलीज़ | 2012 (1.0 in 2018) — Jeff Bezanson, Stefan Karpinski, Viral Shah, Alan Edelman |
| Paradigm | Multi-paradigm: dynamic with optional typing, multiple dispatch, functional |
| Typing | Dynamic with an optional rich type system; JIT compiled |
| Memory | Garbage collected |
| File extension | `.jl` |
| Current version | 1.11–1.12 (2025–26) |
| TIOBE, Dec 2026 | 26 (0.61%) |

## 1. What it is and where it is used

Julia was built to remove the two-language problem in scientific computing: prototype in a fast, dynamic language and keep the same code in production. Multiple dispatch and type specialisation give near-C speed without leaving the REPL.

**Used for:** numerical simulation, optimisation, differential equations, machine learning research, bioinformatics, finance modelling, HPC.

## 2. Syntax foundations

```julia
struct Order
    id::String
    amount::Float64
    status::String
end

const GST = 0.18

function total(orders::Vector{Order})
    isempty(orders) && throw(ArgumentError("no orders"))
    sum = 0.0
    for o in orders
        o.status == "cancelled" && continue
        sum += o.amount
    end
    return sum * (1 + GST)
end

orders = [Order("A1", 1000.0, "paid"), Order("A2", 500.0, "cancelled")]
println("Total: ", total(orders))
```

Functions are generic by default and dispatch on argument types. `::` annotates types. Broadcasting with `.` applies a function elementwise (`x .+ 1`). The first call compiles, which is why warm-up matters.

## 3. Syntax highlighting — this language's tokens

How Julia source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Julia | Colour |
|---|---|---|
| Keyword | `function, struct, const, using` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, for, &&` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `.+` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Type annotations after `::` colour as types; the broadcasting dot before an operator is a subtle but important token to notice.

## 4. Strengths

- Near-C performance from readable, dynamic-looking code.
- Multiple dispatch expresses mathematical structure elegantly.
- First-class arrays, linear algebra and parallelism.
- Excellent interop with Python, C and Fortran.
- Great for whole-pipeline work: experiment and production in one language.

## 5. Weaknesses and traps

- Time to first plot: compilation latency on every new function.
- Much smaller package ecosystem than Python or R.
- Package precompilation and environment management can be fiddly.
- Fewer jobs and less community material.
- Type instability silently destroys performance.

## 6. Common mistakes

- Writing type-unstable functions (changing variable types inside a loop).
- Using global variables in hot loops.
- Benchmarking the first call, which includes compilation.
- Not using `@code_warntype` or `@btime` when speed matters.
- Treating it as Python with different syntax instead of learning dispatch.

## 7. Best practices in 2026

- Keep functions type-stable and pass types as arguments, not globals.
- Benchmark with `BenchmarkTools` after a warm-up call.
- Use `Project.toml` per project for reproducibility.
- Prefer broadcasting and views over allocations in hot paths.
- Test with the built-in `Test` package.
- Use `PackageCompiler` when start-up latency matters in production.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Packages | Pkg, General registry |
| Data | DataFrames.jl, CSV.jl, Arrow.jl |
| Math | LinearAlgebra, DifferentialEquations.jl, JuMP |
| ML | Flux.jl, MLJ.jl |
| Plots | Plots.jl, Makie.jl |
| Tooling | Revise.jl, BenchmarkTools.jl, Pluto.jl |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Julia idiom: multiple dispatch, type stability and broadcasting | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you do numerical or scientific work where Python's speed forces you into C extensions.
- **Avoid when:** web backends, GUIs, or small scripts where Python's ecosystem wins.
- **Compared with:** faster than Python and R for compute, slower to start; less mature ecosystem; better designed for maths than any of them.
