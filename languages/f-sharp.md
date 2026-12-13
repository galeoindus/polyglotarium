# F#

**एक नज़र में (हिंदी):** .NET पर functional भाषा — कम कोड, कम bug। Data processing और finance में पसंद की जाती है।

| | |
|---|---|
| पहला रिलीज़ | 2005 (1.0 in 2005, Microsoft Research) — Don Syme, Microsoft Research |
| Paradigm | Functional-first, with object-oriented and .NET interop |
| Typing | Static, strong, inferred; discriminated unions and units of measure |
| Memory | Garbage collected (.NET) |
| File extension | `.fs, .fsx, .fsi` |
| Current version | F# 9–10 (2025–26) |
| TIOBE, Dec 2026 | not in top 50 |

## 1. What it is and where it is used

F# is a functional-first language on .NET: immutable by default, pipelines with `|>`, pattern matching, discriminated unions and type inference. It interops fully with C# libraries and is unusually good at data transformation.

**Used for:** data processing and scripting, financial modelling, domain modelling, web APIs (Giraffe, Saturn), Azure functions, scientific work.

## 2. Syntax foundations

```f#
type Order = { Id: string; Amount: decimal; Status: string }

let gst = 0.18m

let total (orders: Order list) =
    match orders with
    | [] -> Error "no orders"
    | _ ->
        orders
        |> List.filter (fun o -> o.Status <> "cancelled")
        |> List.sumBy (fun o -> o.Amount)
        |> fun sum -> Ok (sum * (1m + gst))

let orders = [ { Id = "A1"; Amount = 1000m; Status = "paid" }
               { Id = "A2"; Amount = 500m; Status = "cancelled" } ]

printfn "%A" (total orders)
```

`let` binds immutably. Records and discriminated unions model data precisely. `|>` pipes. `m` suffix marks decimal literals. Significant indentation replaces most braces.

## 3. Syntax highlighting — this language's tokens

How F# source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in F# | Colour |
|---|---|---|
| Keyword | `let, type, module, match` | #569CD6 blue / #C678DD purple |
| Control keyword | `if, then, else, return` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18m` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `orders` | #9CDCFE light blue / #E06C75 red |
| Operator | `|>` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: The pipe `|>` and `<>` inequality are the tokens that mark F# style; discriminated-union cases usually colour as types or constants.

## 4. Strengths

- Concise, correct code with very few runtime surprises.
- Discriminated unions and pattern matching model domains well.
- Full .NET interop — use any C# library.
- REPL-driven development with `.fsx` scripts.
- Excellent for data pipelines and financial calculations.

## 5. Weaknesses and traps

- Small community and job market.
- Tooling and docs are thinner than C#.
- Not the default choice inside most .NET teams.
- Learning curve for developers without FP experience.
- Some libraries assume C# idioms.

## 6. Common mistakes

- Using mutable state and loops instead of pipelines.
- Ignoring the compiler's exhaustiveness warnings on matches.
- Fighting type inference with too many annotations.
- Using `float` for money instead of `decimal`.
- Treating F# as C# with different syntax.

## 7. Best practices in 2026

- Model with records and discriminated unions; make invalid states unrepresentable.
- Prefer `Result`/`Option` over exceptions for expected failures.
- Keep functions small and composable with `|>`.
- Use `Fantomas` for formatting and `FSharpLint` in CI.
- Test with xUnit or Expecto; property-test with FsCheck.
- Script data tasks in `.fsx` before building a service.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Runtime | .NET |
| Build | dotnet CLI, FAKE |
| Web | Giraffe, Saturn |
| Data | FSharp.Data, Deedle |
| Testing | xUnit, Expecto, FsCheck |
| Format / lint | Fantomas, FSharpLint |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the F# idiom: pipelines, discriminated unions and immutable data | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you want functional correctness on .NET, especially for data transformation and finance.
- **Avoid when:** teams without FP background on tight deadlines, or projects needing the largest hiring pool.
- **Compared with:** more concise than C#, less pure than Haskell, easier than Scala for beginners.
