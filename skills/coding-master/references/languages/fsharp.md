# F#

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Functional-first, ML-family, statically typed with global type inference; records, discriminated unions, structural equality, no null by default |
| Runtime or VM | CLR (.NET 10) via FSharp.Core; Fable compiles to JavaScript/Python/Rust/Dart; NativeAOT supported |
| Package and build tool | NuGet + MSBuild (`dotnet build`); `.fsx` scripts run through `dotnet fsi` |
| Test runner | xUnit, NUnit, Expecto or FsCheck through `dotnet test` |
| Linter | FSharpLint (`dotnet-fsharplint`), FSharp.Analyzers.SDK, plus compiler warnings FS0025/FS1182 |
| Formatter | Fantomas — `dotnet fantomas` |
| Debugger | Rider, Visual Studio, VS Code with Ionide; `dotnet fsi` REPL for interactive inspection |
| Profiler | `dotnet-counters`, `dotnet-trace`; BenchmarkDotNet for micro-benchmarks |

## Snapshot

F# is a statically typed, functional-first language in the ML family: type inference is global within a file, records and discriminated unions give you structural equality and exhaustive pattern matching for free, and the default is immutability with no `null` in the type system. Everything compiles to the CLR and is ordinary .NET — the same BCL types, the same generics, the same assemblies — so F# and C# call each other without a marshalling layer, which is what makes it usable for one module inside an otherwise C# solution. Memory is GC-managed exactly as in C#; the difference is that the default data structures are persistent (a `list` is a linked list shared structurally on prepend), so allocation behaviour follows from the data structure choice rather than from mutation. Concurrency is `Async<'T>` for composable, cancellable workflows and `task { }` for direct interop with .NET's `Task`-based APIs; there are no threads of its own and no green threads, so blocking inside a workflow is the same capacity loss as in C#. It builds with `dotnet build` and runs on the CLR, or interactively with `dotnet fsi`; today it is used for domain modelling where illegal states must be unrepresentable, data and analytics pipelines, financial and actuarial systems, compilers and parsers, and safe scripting/automation where a `.fsx` beats a shell script.

## Project structure

```
MyApp.sln
global.json                    pins the SDK feature band
Directory.Build.props          shared settings: warnings-as-errors, LangVersion
src/
  MyApp.Core/
    MyApp.Core.fsproj          <Compile Include> order IS the dependency graph
    Domain.fs                  records and unions first; types only, no side effects
    Services.fs                functions over Domain; opens Domain
    MyApp.Core.fsi             optional signature file pinning the public surface
  MyApp.App/
    MyApp.App.fsproj
    Program.fs                 [<EntryPoint>] — must be the LAST Compile entry
tests/
  MyApp.Tests/
    MyApp.Tests.fsproj
    DomainTests.fs             xUnit/Expecto; the .fsproj lists it after the project ref
scripts/
  explore.fsx                  #r "nuget: ..." scratchpad; never shipped
```

Beginners hit three placement rules and lose hours to each. F# compiles top to bottom in `<Compile Include>` order with no forward references, so a type used by `Domain.fs` must be declared above it — putting `Program.fs` first breaks every module below it. A new `.fs` file that exists on disk but was never added to the `.fsproj` silently does not compile, and the "missing type" error names a type that is right there in the editor. And side effects at module top level run on load, so a `let` that opens a connection executes as soon as the assembly is touched.

## Toolchain

```bash
# create
dotnet new console  -lang F# -n MyApp.App     -o src/MyApp.App
dotnet new classlib -lang F# -n MyApp.Core    -o src/MyApp.Core
dotnet new xunit    -lang F# -n MyApp.Tests   -o tests/MyApp.Tests
dotnet new sln -n MyApp && dotnet sln add src/MyApp.App/MyApp.App.fsproj
dotnet add src/MyApp.App reference src/MyApp.Core
dotnet add src/MyApp.Core package FSharp.Data

# build, run
dotnet build -c Release -warnaserror
dotnet build -c Release -p:LangVersion=latest
dotnet run --project src/MyApp.App
dotnet run --project src/MyApp.App -c Release -- --input data.csv

# interactive and scripting
dotnet fsi                                       # REPL; #r "nuget: Newtonsoft.Json"
dotnet fsi scripts/explore.fsx
dotnet fsi --exec scripts/report.fsx -- arg1 arg2
dotnet fsi --use:scripts/prelude.fsx             # load definitions, then stay interactive
dotnet fsi --langversion:latest

# test
dotnet test -c Release
dotnet test --filter "FullyQualifiedName~DomainTests"
dotnet test --collect:"XPlat Code Coverage"

# lint / format / type-check (the compiler is the type checker)
dotnet build -warnaserror -p:WarningsAsErrors=FS0025   # incomplete matches become errors
dotnet tool install -g dotnet-fsharplint
dotnet fsharplint lint src/MyApp.Core/MyApp.Core.fsproj
dotnet tool install -g fantomas
dotnet fantomas src tests
dotnet fantomas --check src
dotnet list package --vulnerable --include-transitive

# package / publish
dotnet pack src/MyApp.Core -c Release -o artifacts/nupkg
dotnet publish src/MyApp.App -c Release -r linux-x64 --self-contained -p:PublishSingleFile=true
dotnet publish src/MyApp.App -c Release -r linux-x64 -p:PublishAot=true

# debug / diagnose
dotnet tool install -g dotnet-counters dotnet-trace dotnet-dump dotnet-stack
dotnet-counters monitor -p <pid> --counters System.Runtime
dotnet-trace collect -p <pid> --profile cpu-sampling
dotnet build-server shutdown
```

## Idioms that matter

- File order in the `.fsproj` is the dependency graph. There are no forward references and no header files, so types must be declared before use; reordering `<Compile Include>` lines is a real refactor, not a cosmetic one.
- Immutable by default; `let mutable` and `<-` are a smell outside a tight loop or an explicit accumulator. Mutation defeats structural sharing, makes equality and concurrency reasoning local again, and the compiler cannot help you.
- Model states as a discriminated union rather than a record with optional fields. `type Payment = Card of ... | Upi of ... | Failed of reason` makes illegal states unrepresentable and forces every consumer's `match` to handle each case.
- `Option<'T>` at every genuinely partial boundary, and compose with `Option.map`/`Option.bind`/`Option.defaultValue` instead of unwrapping. `.Value` and `Option.get` on `None` throw, and they are the F# equivalent of a null dereference.
- `Result<'T,'E>` for expected failures, exceptions for bugs. The error channel is in the signature, survives refactoring, and cannot be forgotten the way a thrown exception can; use `failwith` only for "this cannot happen".
- `task { }` when calling .NET async APIs, `async { }` when you need composable cancellation and `Async.Parallel`/`Async.Sequential` semantics. Never `Async.RunSynchronously` on a request thread — that is sync-over-async with the same starvation consequences as C#.
- `use` and `use!` for disposables, `let!` for sequencing inside a computation expression. `use` inside `async { }` does not await an `IAsyncDisposable`; that is what `use!` is for, and mixing them leaks the resource.
- Structural equality, comparison and hashing are generated for records and unions — free, correct, and a real cost on large payloads or inside a `Dictionary` key. Add `[<ReferenceEquality>]` when you mean identity, and `[<CustomEquality>]` when the generated one is wrong.
- `|>` pipelines read well to three or four stages; beyond that name the intermediates, because the allocation and control flow disappear at the call site. `seq` inside a pipeline is lazy and re-executed on every enumeration, so `Seq.cache` or `List.ofSeq` at the point where you cross a boundary (a second pass, a disposed connection, a log line).
- Choose the collection by shape: `list` for building by prepend and recursive consumption, `array` for storage, indexed access and interop, `ResizeArray<'T>` (`List<T>`) for amortised append, `Map`/`Set` for ordered immutable lookup.
- `[<Measure>]` units on money, durations and physical quantities. `[<Measure>] type INR` and `[<Measure>] type usd` make an accidental conversion a compile error instead of a bug found in reconciliation.
- `[<CLIMutable>]` and `[<CompiledName>]` when C# consumes your types; a bare record has no parameterless constructor and no setters, so serialisers and C# object initialisers cannot build it.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Non-exhaustive `match` | `Microsoft.FSharp.Core.MatchFailureException: The match cases were incomplete` at runtime, on the input nobody tested | Handle every case; promote FS0025 to an error with `<WarningsAsErrors>FS0025</WarningsAsErrors>` |
| `Option.get` / `.Value` on `None` | `ArgumentException`/`InvalidOperationException` from a helper, far from the call site | `Option.defaultValue`, `Option.map`, or `match` on the option |
| `null` arriving from C#/JSON into a type F# believes is non-null | `NullReferenceException` in code with no `null` in it | `Option.ofObj` at every interop boundary; DTOs with `[<CLIMutable>]` and explicit null handling |
| New `.fs` file not in `<Compile Include>` | "The namespace or module 'X' is not defined" although the file is open in the editor | Add the file to the `.fsproj` in the right position; the file list is the project |
| Compile-order break | A type is "not defined" in a file that plainly declares it, or a circular-reference error | Move the declaration above its first use; split the module |
| `seq` re-enumerated | The query runs twice, or a disposed connection is used on the second pass | `Seq.cache` / `List.ofSeq` at the boundary |
| `Async.RunSynchronously` on a request thread | Hang or thread-pool starvation; CPU flat, latency climbing | `task { }` with `let!`, or `Async.StartAsTask` and await it |
| `Async.Start` fire-and-forget | Exception disappears; work stops on shutdown | `Async.StartAsTask` and await/observe, or a hosted service with a lifetime |
| `use` instead of `use!` in an `async`/`task` block | The disposable is released before the async work completes, or never awaited | `use!` for `IAsyncDisposable`, `use` for `IDisposable` |
| `let mutable` or a `ref` cell shared across threads | Races that appear only under load | Immutable data and a `MailboxProcessor`, `lock`, or `Interlocked` where state is genuinely required |
| `float` for money | Cent drift in totals | `decimal`, or an integer minor unit with a `[<Measure>]` |
| `Unchecked.defaultof<_>` used to "initialise" | A `null` inside a non-null type, surfacing later as an NRE | `Option`, or restructure so the value is available at construction |
| Large `[<Struct>]` union or struct record | Copies on every `match` or function call; slower than the class it replaced | Keep struct types small; drop `[<Struct>]` unless measured |
| `failwith` on user input | A 500 with an internal message in the response, and no typed error for the caller | `Result<'T,'E>` and map to a response at the edge |
| `printfn` as logging | No levels, no structure, no correlation id, nothing to filter in production | `ILogger` from `Microsoft.Extensions.Logging` |

## Debugging

The REPL is the primary F# debugging tool, not the debugger. `dotnet fsi` loads your real assemblies and types, so you can paste a failing expression and inspect the actual value and inferred type — which matters because the type is often the bug. Rider and Visual Studio both step through F# with correct scope and `let` bindings; VS Code with Ionide gives you inline inferred types, which is usually faster than a breakpoint.

What a stack trace tells you: F# frames carry mangled names (`Domain.settle@42`, `Domain.settle@42-1`) — the `@` suffix is the line number of the lambda or inner binding, so read it as a source location, not a method name. `MatchFailureException` names the *value* that failed to match, which identifies the case you forgot. And a stack that ends in `FSharp.Core` collection code with a frame in your own module above it is almost always a partial function (`List.head`, `Seq.exactlyOne`, `Map.find`) on empty input.

```bash
dotnet fsi                                  # then: open MyApp.Core;;  let x = f input;;
dotnet fsi scripts/explore.fsx              # reproduce a failure against real data
dotnet fsi --use:scripts/prelude.fsx        # load definitions, then stay interactive
dotnet test --filter "FullyQualifiedName~DomainTests" --logger "console;verbosity=detailed"
dotnet build -warnaserror -p:WarningsAsErrors=FS0025   # make the incomplete match a compile error
dotnet-stack report -p <pid>                # managed stacks for a hang, no dump needed
dotnet-counters monitor -p <pid> --counters System.Runtime
dotnet-trace collect -p <pid> --profile cpu-sampling
```

In the REPL, `#time` turns on timing for each evaluation and `#time "on"`/`#time "off"` toggles it; `#r "nuget: PackageName, 1.2.3"` pulls a package without a project.

Three tells that identify the usual culprit:

1. `MatchFailureException` naming a value — a `match` or a `function` missed a case. Fix the match, then turn FS0025 into an error so it cannot recur.
2. An `ArgumentException` whose message is "The input list was empty" / "The input sequence has an insufficient number of elements" — a partial function (`List.head`, `Seq.head`, `List.item`) on an empty collection, not a logic error further up.
3. An `InvalidCastException` or `NullReferenceException` with a frame at a C#/JSON boundary and no `null` anywhere in your source — a `null` crossed into F#; wrap it with `Option.ofObj` or `Option.ofNullable` at that boundary.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `FS0025: Incomplete pattern matches on this expression.` | A `match` does not cover every case (a warning by default) | Add the missing cases; promote to an error with `<WarningsAsErrors>FS0025</WarningsAsErrors>` |
| `FS0039: The value or constructor 'x' is not defined.` | Missing `open`, a typo, or the file is above the definition | `open` the module, or move the file/declaration below its dependency |
| `FS0001: This expression was expected to have type 'X' but here has type 'Y'.` | Type mismatch; the real cause is usually one line up | Read the inferred type of the binding, not just the reported line; annotate to localise |
| `FS0003: This value is not a function and cannot be applied.` | Too many arguments to a function, or a curried call missing a space | Check arity; a missing argument in a pipeline is the usual cause |
| `FS0010: Unexpected symbol ... in expression` | A layout/indentation break, an unclosed `(`/`[`, or `=` where `->` belongs | Re-indent the block; F# is layout-sensitive |
| `FS0030: Value restriction. The value 'x' has been inferred to have generic type` | A generic value that is not a function, so it would be evaluated once at an unknown type | Add a type annotation, or make it a function (`let f () = ...`) |
| `FS0041: A unique overload for method 'X' could not be determined` | Overload resolution cannot pick without a type | Annotate the argument type |
| `FS1182: The value 'x' is unused.` | An unused binding, often a leftover after a refactor | Rename to `_` or delete |
| `FS0064: This construct causes code to be less generic than indicated by the type annotations` | A value restriction or a non-generic inference point | Annotate explicitly if the generalisation was intended |
| `FS0193: The type 'X' is not compatible with the type 'Y'.` | A CLR-level incompatibility, common with units of measure or a mismatched package version | Remove/convert the measure; check the restored package version |
| `Microsoft.FSharp.Core.MatchFailureException: The match cases were incomplete` | Runtime non-exhaustive match | Fix the match; treat FS0025 as an error |
| `System.ArgumentException: The input list was empty.` | `List.head`/`List.reduce` on `[]` | `List.tryHead`/`List.tryPick`, or `match` on the list |
| `NU1101: Unable to find package X` | Wrong feed, wrong id, or an unauthenticated private feed | `dotnet nuget list source`, check `nuget.config` |
| `MSB3021: Unable to copy file ... being used by another process` | A previous `dotnet run`/`fsi` still holds the assembly | Stop it, then `dotnet build-server shutdown` |

## Performance

Cost sits in the same four places as C# — allocations and GC, blocking I/O, database round-trips, serialisation — plus two that are specific to F#: lazy `seq` pipelines that re-execute, and structural equality/comparison running over large records or unions in a hot comparison or a dictionary. Measure first with `dotnet-counters monitor` for CPU, GC and thread-pool queue, then `dotnet-trace --profile cpu-sampling`; use BenchmarkDotNet for any micro-decision, because F# inlining and closure allocation behave differently from what the source suggests.

Wins in the order they usually pay:

1. Remove `Async.RunSynchronously` and any blocking call on a request path — the throughput ceiling is thread-pool capacity, not CPU.
2. Cache or materialise `seq` pipelines at their boundary: `Seq.cache`, `List.ofSeq`, `Array.ofSeq`. A `seq` used twice is a doubled query, and it hides in the type.
3. Pick the right collection: `array` for indexed hot loops and interop, `ResizeArray` for append-heavy building, `list` for prepend-and-recurse. Converting between them per element is the common accidental cost.
4. Cut boxing: generic code over value types boxes at `obj` boundaries, `Seq` pipelines over structs box on each step, and `box`/`unbox` in interop is a per-call allocation. Use `inline` with SRTP where it is genuinely on a hot path.
5. Avoid closures in inner loops — a lambda capturing a local allocates per iteration; hoist it or use a struct-based enumerator/`inline` higher-order function.
6. Drop `[<Struct>]` from unions and records that are large; struct copies on every `match` beat the class allocation only for small payloads, and measurement frequently reverses the intuition.
7. Override or disable generated equality on big types used as keys or compared in loops: `[<ReferenceEquality>]`, `[<CustomEquality; NoComparison>]`.
8. Stream rather than buffer for large data: `Seq`/`IAsyncEnumerable` over `List.ofSeq` of a million rows, with `Seq.chunkBySize` for batching.

The optimisation that is a waste of time: annotating everything `inline` to "remove the abstraction cost". F# already inlines small functions and `[<InlineIfLambda>]` handles the higher-order hot path; sprinkling `inline` on ordinary functions bloats the generated IL, slows JIT and startup, and buys nothing measurable. The exceptions are SRTP-constrained arithmetic and tiny higher-order helpers — and those you find by profiling, not by habit.

## Security

- **SQL built with `sprintf`.** `sprintf "SELECT * FROM Users WHERE Name = '%s'" name` is the idiomatic-looking way to write an injectable query, and it appears in F# code constantly because string formatting is so pleasant. Fix: `SqlCommand` with `SqlParameter`, or a type provider / Dapper parameter object — the format string must never contain user data.
- **`null` smuggled into the type system at an interop boundary.** A C# library or a JSON payload returns `null` for a type F# treats as non-null, and the first use is an NRE deep in a pipeline. Fix: `Option.ofObj`/`Option.ofNullable` at every interop and deserialisation boundary, and a DTO layer that never exposes raw `null` inward.
- **Path traversal.** `Path.Combine(root, input)` returns `input` unchanged when it is rooted, so `../../etc/passwd` escapes the directory. Fix: `Path.GetFullPath` then verify the result begins with the canonical root plus a separator, and reject otherwise.
- **Weak randomness for tokens and salts.** `System.Random`, `Guid.NewGuid()` and time-seeded values are not cryptographic. Fix: `RandomNumberGenerator.GetBytes(32)`, and `CryptographicOperations.FixedTimeEquals` for token comparison — a plain `=` on a token is a timing oracle.
- **Deserialising untrusted JSON straight into domain types.** Polymorphic deserialisation configured to trust type names, or a union deserialiser that accepts any case, gives an attacker control over which constructor runs. Fix: explicit DTOs, a strict converter, and validation into the domain type rather than deserialising into it.
- **Secrets in `.fsx` scripts and `Directory.Build.props`.** Scripts are checked in with connection strings because they are "just scratch". Fix: read configuration from environment variables, keep scripts out of the deployment artifact, and scan history for secrets.
- **`failwith`/exception messages returned to the caller.** Internal paths, SQL and type names leak in the response. Fix: `Result<'T,'E>` with a domain error type, mapped to a generic message plus a correlation id at the edge.
- **XML parsing with default settings.** `XmlReader`/`XDocument.Load` can resolve external entities, enabling XXE and SSRF. Fix: `XmlReaderSettings` with `DtdProcessing = DtdProcessing.Prohibit` and `XmlResolver = null`.

## Review checklist

1. Is every `match` exhaustive, and is FS0025 promoted to an error in the project file?
2. Any `Option.get`, `.Value`, `List.head`, `Seq.head` or `Map.find` on a value that can be `None`/empty?
3. Is every new `.fs` file in `<Compile Include>`, in an order where nothing is used before it is declared?
4. Is `null` handled at every C#/JSON boundary with `Option.ofObj` or an explicit DTO?
5. Is every `seq` that is used more than once cached or materialised?
6. Any `Async.RunSynchronously`, `Async.Start` or `.Result` on a request path?
7. Is `use`/`use!` chosen correctly, and is every disposable inside a computation expression released on the exception path?
8. Is `let mutable`/`ref` justified, and is the mutation confined to one thread or guarded?
9. Are money, time and units typed (`decimal` or a `[<Measure>]`, `DateTimeOffset.UtcNow`) rather than `float` and `DateTime.Now`?
10. Are generated structural equality and comparison appropriate for this type, or overridden?
11. Are new public types `[<CLIMutable>]`/`[<CompiledName>]`-annotated where C# or a serialiser consumes them?
12. Is `dotnet fantomas --check` clean and is `dotnet list package --vulnerable` clear for the packages this diff adds?

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://learn.microsoft.com/en-us/dotnet/fsharp/](https://learn.microsoft.com/en-us/dotnet/fsharp/)
