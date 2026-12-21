# F#

## Snapshot
Functional-first on .NET, immutable by default, discriminated unions, pattern matching, type inference, computation expressions for async/query. Interoperates with C# and the whole .NET ecosystem.

## Commands
```bash
dotnet build
dotnet test
dotnet fsi script.fsx            # REPL / script
dotnet fantomas .                # format
dotnet fsharp-analyzers
dotnet run --project src/App
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Partial match | `MatchFailureException` | exhaustive match; the compiler warns with `--warnon:25` |
| `Option.get`/`.Value` on None | exception | `Option.defaultValue`, pattern match |
| Mutable `let mutable` shared | race, hidden state | immutable data, `ref` cells only where needed |
| Null from C# interop | `NullReferenceException` | `Option.ofObj` at the boundary |
| `seq` re-enumerated | repeated work / double DB query | `Seq.cache`/`List.ofSeq` |
| Blocking in `async`/`task` | thread starvation | `Async.AwaitTask`, `task { }` |
| Discriminated union with a large payload copied | performance | `[<Struct>]` or a reference cell |
| Float money | rounding | `decimal` |
| Exception for control flow | slow, unclear | `Result`/`Choice` |
| `use!` vs `use` in async | resource not disposed correctly | `use!` inside `async` |

## Debugging
`dotnet fsi` for a REPL against the real types; `%`-directives for timing. Rider/VS debugger with F# support. `MatchFailureException` names the value that failed — read it first. For async, `Async.RunSynchronously` with a timeout in a test reveals a stuck workflow. `#time` in the REPL for a quick measurement.

## Error decoder
`MatchFailureException` → a non-exhaustive match. `The value or constructor 'x' is not defined` → a missing `open` or a typo. `This expression was expected to have type X but here has type Y` → the type mismatch is usually one level up from the reported line. Full table: `../core/error-message-decoder.md`.

## Performance
`dotnet-trace`/BenchmarkDotNet. Wins: `List`/`Array` over `seq` in hot paths, avoid boxing (generic code), `[<Struct>]` for small unions, `StringBuilder`, `Span` in hot loops, and cached sequences where re-enumeration is expensive.

## Review checklist
1. Every `match` exhaustive or with a deliberate fallback.
2. No `Option.get`/`.Value` on unchecked options.
3. Immutability by default; mutation justified.
4. C# interop nullability handled at the boundary.
5. Sequences cached before reuse.
6. `decimal` for money.
7. `fantomas` formatted; build warnings clean.
8. Tests cover the error/None branches.
