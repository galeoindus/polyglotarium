# F#

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Functional-first, ML-family, statically typed with global type inference within a file; records, discriminated unions, structural equality, `null` absent from the type system |
| Runtime or VM | CLR (.NET 11 as of November 2026; .NET 10 is the current LTS) via FSharp.Core; Fable compiles to JavaScript and experimentally to Python, Rust, Dart; NativeAOT supported |
| Package and build tool | NuGet + MSBuild driven by the `dotnet` CLI; `.fsx` scripts run through `dotnet fsi`; Paket is optional |
| Test runner | xUnit, NUnit, Expecto or FsCheck, all through `dotnet test` |
| Linter | FSharpLint (`dotnet fsharplint`), FSharp.Analyzers.SDK analyzers, plus compiler warnings FS0025/FS1182 promoted to errors |
| Formatter | Fantomas — `dotnet fantomas`, with `--check` for CI |
| Debugger | Rider, Visual Studio 2026, VS Code with Ionide; `dotnet fsi` REPL; `dotnet-dump` and `dotnet-stack` in production |
| Profiler | `dotnet-counters`, `dotnet-trace`, `dotnet-gcdump`; BenchmarkDotNet for micro-benchmarks |
| Release cadence | Ships with .NET: a major each November (F# 11 in .NET 11, November 2026), monthly servicing patches; language version selected per project with `<LangVersion>` |
| Where it is used | Domain modelling where illegal states must be unrepresentable, analytics pipelines, financial and actuarial systems, compilers and parsers, Fable front ends, scripting in place of shell |
| File extensions | `.fs` compiled, `.fsi` signature, `.fsx` script, `.fsproj` project |
| Interop story | Ordinary .NET assemblies both ways, no marshalling layer between F# and C#; P/Invoke for the C ABI |

## Snapshot

F# is a statically typed, functional-first language in the ML family. Type inference is global within a file, records and discriminated unions give you structural equality and exhaustive pattern matching for free, and immutability is the default. Everything compiles to the CLR and is ordinary .NET — the same BCL types, the same generics, the same assemblies — so F# and C# call each other without a marshalling layer. That is what makes it usable for one module inside an otherwise C# solution.

Memory is GC-managed exactly as in C#; the difference is that the default data structures are persistent, so an F# `list` shares its tail on prepend and allocation behaviour follows from the data structure you pick rather than from mutation. Concurrency is `Async<'T>` for composable, cancellable workflows and `task { }` for interop with .NET's `Task`-based APIs. There are no green threads: a blocked thread is a lost thread, exactly as in C#.

The compiler is the type checker — there is no separate type-check pass — and two behaviours do most of the safety work: pattern-match exhaustiveness (FS0025) and the absence of implicit conversions. Both are warnings by default and both should be errors in the project file.

## History and versions

- 2005: a Microsoft Research project by Don Syme, derived from OCaml and backed by .NET generics. 2010: F# 2.0 in Visual Studio 2010, the first supported release.
- 2012: F# 3.0 adds type providers, the feature that made F# briefly famous for data work. 2015: F# 4.0, open source under Apache 2.0, running on .NET Core.
- 2020-2023: F# 5 adds string interpolation and `open type`; F# 6 adds `task { }`, resumable code and `InlineIfLambda`; F# 7 adds static abstract members in interfaces; F# 8 adds the `_.Property` shorthand.
- 2024-2026: F# 9 adds nullable reference type annotations; F# 10 ships in .NET 10, the current LTS; F# 11 in .NET 11 adds record spreads, `#elif`, an overload-resolution cache that speeds compilation, and warning FS3884 when a function value is used as an interpolated-string argument. F# 11.2, planned as the default for the .NET 11.0.200 SDK, lets extension members satisfy SRTP constraints and adds preview runtime-async support for computation-expression builders.

Two compatibility notes for an upgrade: supported numbered language modes start at F# 8, and the non-strict indentation mode has been removed. A project carrying `<LangVersion>7.0</LangVersion>` will not build on a current SDK, and the error is about the project file, not your code.

## Language tour

Values and functions are the same construct. Functions are curried, so `add 1` is a function and `add 1 2` is a call:

```fsharp
let add (x: int) (y: int) = x + y      // int -> int -> int
let inc = add 1                        // partial application
```

Records are immutable, compared structurally and updated with `with`; unions model alternatives, and `match` must cover every case:

```fsharp
type Tier =
    | Free
    | Pro of seats: int

type Customer = { Id: System.Guid; Name: string; Tier: Tier }

let describe tier =
    match tier with
    | Free -> "free"
    | Pro seats when seats > 50 -> $"pro, {seats} seats (volume)"
    | Pro seats -> $"pro, {seats} seats"

let upgrade c = { c with Tier = Pro 10 }
```

Absence is `Option<'T>`, failure is `Result<'T,'E>`, and both compose without unwrapping:

```fsharp
let parsePort (raw: string) : Result<int, string> =
    match System.Int32.TryParse raw with
    | true, p when p > 0 && p < 65536 -> Ok p
    | true, p -> Error $"port out of range: {p}"
    | false, _ -> Error $"not a number: {raw}"
```

Computation expressions are the abstraction behind `let!`, `use!` and `yield`. `async { }`, `task { }`, `seq { }` and `result { }` (FsToolkit.ErrorHandling) are builders, and writing one is normal work when every step needs retries or tracing:

```fsharp
type RetryBuilder(max: int) =
    member _.Bind(m: Async<'a>, f: 'a -> Async<'b>) = async {
        let! v = m
        return! f v }
    member _.Return(x: 'a) = async { return x }
    member _.ReturnFrom(m: Async<'a>) = m
    member _.Zero() = async { return () }
    member this.Delay(f: unit -> Async<'a>) =
        let rec loop n (work: unit -> Async<'a>) = async {
            try return! work ()
            with _ when n > 0 ->
                do! Async.Sleep 200
                return! loop (n - 1) work }
        loop max f
```

Units of measure are a compile-time dimension check that costs nothing at run time:

```fsharp
[<Measure>] type inr
[<Measure>] type kg

let price = 1499.00M<inr>
let rate: decimal<inr/kg> = price / 2.5<kg>
// let wrong = price + 10.0M<usd>          // FS0001 at compile time
```

The limit to know: inference does not cross file boundaries. A module's inferred signature is fixed where it is compiled, so a chain of generic helpers accumulates annotations — expect more of them than in OCaml.

## Project structure

```text
MyApp.sln
global.json                    pins the SDK feature band and roll-forward policy
Directory.Build.props          shared settings: warnings-as-errors, LangVersion, audit
.config/dotnet-tools.json      tool manifest — fantomas and fsharplint pinned, restored in CI
src/
  MyApp.Core/
    MyApp.Core.fsproj          <Compile Include> order IS the dependency graph
    MyApp.Core.fsi             optional signature file; MUST precede MyApp.Core.fs
    MyApp.Core.fs
    Domain.fs                  records and unions first; types only, no side effects
    Pricing.fs                 functions over Domain; opens Domain
  MyApp.App/
    MyApp.App.fsproj
    Program.fs                 [<EntryPoint>] — must be the LAST Compile entry
tests/
  MyApp.Tests/
    MyApp.Tests.fsproj
    PricingTests.fs            xUnit/Expecto; listed after the project reference
scripts/
  explore.fsx                  #r "nuget: ..." scratchpad; never shipped
```

Beginners hit four placement rules and lose hours to each. F# compiles top to bottom in `<Compile Include>` order with no forward references, so a type used by `Domain.fs` must be declared above it — putting `Program.fs` first breaks every module below it. A new `.fs` file that exists on disk but was never added to the `.fsproj` silently does not compile, and the "not defined" error names a type that is right there in the editor. A `.fsi` must be listed *before* the `.fs` it describes; listing it after is the most common cause of "the signature file is ignored". And side effects at module top level run on load, so a `let` that opens a connection executes as soon as the assembly is touched, including inside the test runner.

`Directory.Build.props` at the repo root is where the hard rules live:

```xml
<Project>
  <PropertyGroup>
    <TreatWarningsAsErrors>true</TreatWarningsAsErrors>
    <WarningsAsErrors>FS0025;FS1182;FS3370</WarningsAsErrors>
    <WarningsNotAsErrors>FS0064;FS3511</WarningsNotAsErrors>
    <LangVersion>latest</LangVersion>
    <Deterministic>true</Deterministic>
    <RestorePackagesWithLockFile>true</RestorePackagesWithLockFile>
    <NuGetAudit>true</NuGetAudit>
    <NuGetAuditMode>all</NuGetAuditMode>
  </PropertyGroup>
</Project>
```

A library `.fsproj` is mostly a file list, and that list is the design:

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net11.0</TargetFramework>
    <GenerateDocumentationFile>true</GenerateDocumentationFile>
  </PropertyGroup>
  <ItemGroup>
    <Compile Include="MyApp.Core.fsi" />
    <Compile Include="MyApp.Core.fs" />
    <Compile Include="Domain.fs" />
    <Compile Include="Pricing.fs" />
  </ItemGroup>
</Project>
```

`global.json` pins the SDK so a machine with two SDKs does not silently pick the wrong one: `{ "sdk": { "version": "11.0.100", "rollForward": "latestFeature" } }`.

## Toolchain

```bash
  # create
dotnet new console  -lang F# -n MyApp.App     -o src/MyApp.App
dotnet new classlib -lang F# -n MyApp.Core    -o src/MyApp.Core
dotnet new xunit    -lang F# -n MyApp.Tests   -o tests/MyApp.Tests
dotnet new sln -n MyApp && dotnet sln add src/MyApp.App/MyApp.App.fsproj
dotnet add src/MyApp.App reference src/MyApp.Core

  # local tools: pinned per repo, restored by CI
dotnet new tool-manifest && dotnet tool install fantomas && dotnet tool install dotnet-fsharplint
dotnet tool restore

  # build, run
dotnet build -c Release -warnaserror
dotnet run --project src/MyApp.App -c Release -- --input data.csv
dotnet build --no-restore -p:UseSharedCompilation=false   # when the compiler server wedges

  # interactive and scripting
dotnet fsi                                       # REPL; #r "nuget: Newtonsoft.Json"
dotnet fsi scripts/explore.fsx
dotnet fsi --exec scripts/report.fsx -- arg1 arg2
dotnet fsi --use:scripts/prelude.fsx             # load definitions, then stay interactive

  # test
dotnet test -c Release
dotnet test --filter "FullyQualifiedName~PricingTests"
dotnet test --no-build --logger "trx;LogFileName=results.trx"
dotnet test --collect:"XPlat Code Coverage" --results-directory artifacts/test
dotnet test --blame-hang-timeout 5m               # dumps a hung test instead of hanging CI

  # lint / format (the compiler is the type checker)
dotnet build -warnaserror -p:WarningsAsErrors=FS0025
dotnet fsharplint lint src/MyApp.Core/MyApp.Core.fsproj
dotnet fantomas src tests && dotnet fantomas --check src
dotnet list package --vulnerable --include-transitive

  # package / publish
dotnet pack src/MyApp.Core -c Release -o artifacts/nupkg
dotnet publish src/MyApp.App -c Release -r linux-x64 --self-contained -p:PublishSingleFile=true
dotnet publish src/MyApp.App -c Release -r linux-x64 -p:PublishAot=true -p:StripSymbols=true

  # debug / diagnose
dotnet tool install -g dotnet-counters dotnet-trace dotnet-dump dotnet-stack dotnet-gcdump
dotnet-counters monitor -p <pid> --counters System.Runtime
dotnet-trace collect -p <pid> --profile cpu-sampling --duration 00:00:00:30
dotnet-stack report -p <pid>
dotnet build-server shutdown
```

Two toolchain facts that cost people a day each. `dotnet test` builds the whole solution graph by default, so a large solution spends most of its wall clock in MSBuild rather than in tests — `--no-build` after an explicit `dotnet build` halves CI time. And the compiler server holds file locks, so a stale failure mentioning a file "being used by another process" is fixed by `dotnet build-server shutdown`, not by cleaning `obj/`.

## Idioms that matter

- File order in the `.fsproj` is the dependency graph. There are no forward references and no header files, so types must be declared before use; reordering `<Compile Include>` lines is a real refactor.
- Immutable by default; `let mutable` and `<-` are a smell outside a tight loop or an explicit accumulator. Mutation defeats structural sharing and makes equality and concurrency reasoning local again.
- Model states as a discriminated union rather than a record with optional fields. `type Payment = Card of ... | Upi of ... | Failed of reason` makes illegal states unrepresentable and forces every consumer's `match` to handle each case.
- `Option<'T>` at every genuinely partial boundary, composed with `Option.map`/`Option.bind`/`Option.defaultValue`. `.Value` and `Option.get` on `None` throw — they are the F# null dereference.
- `Result<'T,'E>` for expected failures, exceptions for bugs. The error channel is in the signature and survives refactoring; `failwith` is only for "this cannot happen".
- `task { }` when calling .NET async APIs, `async { }` when you need composable cancellation and `Async.Parallel`/`Async.Sequential`. Never `Async.RunSynchronously` on a request thread.
- `use` for `IDisposable`, `use!` for `IAsyncDisposable` — `use` inside `async { }` does not await disposal, and mixing them leaks the resource.
- Structural equality and comparison are generated for records and unions: correct and free, but a real cost on large payloads or as a `Dictionary` key. Add `[<ReferenceEquality>]` when you mean identity, `[<CustomEquality; NoComparison>]` when the generated one is wrong.
- `|>` pipelines read well to three or four stages; beyond that name the intermediates. `seq` inside a pipeline is lazy and re-executed on every enumeration, so `Seq.cache` or `List.ofSeq` where you cross a boundary.
- Choose the collection by shape: `list` for prepend-and-recurse, `array` for storage, indexed access and interop, `ResizeArray<'T>` for amortised append, `Map`/`Set` for ordered immutable lookup.
- `[<Measure>]` on money, durations and physical quantities turns an accidental conversion into a compile error instead of a reconciliation bug.
- `[<CLIMutable>]` and `[<CompiledName>]` when C# consumes your types; a bare record has no parameterless constructor and no setters, so serialisers and C# object initialisers cannot build it.
- Make the `Error` case a union of concrete failures, never `string`. `Result<'T, string>` cannot be matched on or mapped to a status code, and always ends up parsed with `Contains`.

Before and after — exceptions as control flow, then typed failure:

```fsharp
// before
let loadUser (json: string) =
    let doc = System.Text.Json.JsonDocument.Parse json
    let name = doc.RootElement.GetProperty("name").GetString()
    sprintf "%s is %d" name (doc.RootElement.GetProperty("age").GetInt32())

// after: one boundary, typed failures, no null, caller must handle it
type UserError = Malformed of string | MissingField of string
type User = { Name: string; Age: int }

let loadUser (json: string) : Result<User, UserError> =
    try
        use doc = System.Text.Json.JsonDocument.Parse json
        let root = doc.RootElement
        let str field =
            match root.TryGetProperty field with
            | true, v when v.ValueKind = System.Text.Json.JsonValueKind.String -> Ok(v.GetString())
            | true, _ -> Error(Malformed $"{field} is not a string")
            | false, _ -> Error(MissingField field)
        let int' field =
            match root.TryGetProperty field with
            | true, v when v.TryGetInt32() |> fst -> Ok(v.GetInt32())
            | true, _ -> Error(Malformed $"{field} is not an int")
            | false, _ -> Error(MissingField field)
        match str "name", int' "age" with
        | Ok name, Ok age -> Ok { Name = name; Age = age }
        | Error e, _ -> Error e
        | _, Error e -> Error e
    with :? System.Text.Json.JsonException as ex -> Error(Malformed ex.Message)
```

## Async, tasks and cancellation

F# has two async abstractions and the choice between them is not stylistic. `Async<'T>` is F#'s own workflow: cold (nothing runs until started), composable, cancellation-aware through a token that threads automatically, and not a .NET `Task`. `task { }` compiles to real `Task<'T>` code with resumable state machines, and is what you use when calling .NET APIs that already return tasks, because it costs no extra allocation and interoperates with everything.

| | `async { }` | `task { }` |
|---|---|---|
| Underlying type | `Async<'T>` (a function from context to work) | `Task<'T>` |
| Runs when | Started: `Async.Start`, `Async.RunSynchronously`, `Async.StartAsTask` | Immediately, like any .NET task |
| Cancellation | Ambient token, flows to every `let!` | You pass `CancellationToken` explicitly |
| `Async.Parallel` | Yes, with a natural sequential counterpart | `Task.WhenAll` |
| Consumed by C# | Needs `Async.StartAsTask` | Directly |
| `use!` for `IAsyncDisposable` | Supported | Supported |

```fsharp
open System.Threading
open System.Threading.Tasks

// task { }: straight interop with .NET APIs, explicit cancellation
let fetchAll (ids: string list) (ct: CancellationToken) : Task<Result<Item list, string>> =
    task {
        try
            let! items =
                ids
                |> List.map (fun id -> fetch id ct)
                |> Task.WhenAll
            return Ok(List.ofArray items)
        with
        | :? System.OperationCanceledException -> return Error "cancelled"
        | ex -> return Error ex.Message
    }
```

`Async.Parallel` has no built-in degree limit, which is how a list of 5,000 ids becomes 5,000 concurrent HTTP requests and a socket exhaustion incident. Bound it with a semaphore — and note the `finally` block in an `async` workflow cannot contain `do!`, so the release must be synchronous:

```fsharp
let boundedParallel (maxDegree: int) (work: 'a -> Async<'b>) (items: 'a list) : Async<'b list> =
    let gate = new SemaphoreSlim(maxDegree, maxDegree)
    items
    |> List.map (fun item -> async {
        do! gate.WaitAsync() |> Async.AwaitTask
        try
            return! work item
        finally
            gate.Release() |> ignore })
    |> Async.Parallel
    |> Async.map Array.toList
```

Cancellation semantics that matter in production. `Async.Start (work, ct)` cancels cooperatively: the token is checked at each `let!` boundary and at `Async.Sleep`, and a long CPU-bound loop with no `let!` in it will not observe cancellation at all — insert `ct.ThrowIfCancellationRequested()` or `do! Async.CancelCheck` yourself. `Async.TryCancelled` gives you a compensation hook. And `Async.RunSynchronously` with no timeout on a request thread is the single most common cause of thread-pool starvation in F# services: the thread is blocked, so the pool grows threads at roughly one per 500 ms, and latency climbs while CPU sits flat.

`task { }` and `async { }` interoperate through two conversions, and you should pick a direction per project rather than mixing: `Async.StartAsTask (workflow, cancellationToken = ct)` to expose an `Async` to .NET, and `Async.AwaitTask` to consume a `Task` from inside an `async`. Mixing both inside one module is how `SynchronizationContext` bugs get in — F# `async` does not capture a sync context by default (it resumes on the thread pool), while `task { }` does capture it, so a UI or ASP.NET-classic code path behaves differently depending on which you chose.

For a stateful agent, `MailboxProcessor` is still the right primitive, and it is `async`-based:

```fsharp
type Job = Job of (unit -> unit) * AsyncReplyChannel<exn option>

let worker (name: string) =
    MailboxProcessor.Start(fun inbox ->
        let rec loop () = async {
            let! Job (work, reply) = inbox.Receive()
            let outcome = try work (); None with ex -> Some ex
            reply.Reply outcome
            return! loop ()
        }
        loop ())

// usage: post and wait, with a timeout so a wedged agent fails instead of hanging
let run (agent: MailboxProcessor<Job>) (work: unit -> unit) =
    agent.PostAndAsyncReply((fun ch -> Job(work, ch)), timeout = 5_000)
```

`PostAndReply` with no timeout blocks forever if the agent is stuck; always pass one at a boundary you do not control. `MailboxProcessor` is also the standard way to serialise access to mutable state without a lock — the agent owns the state, and messages are the only way in, which is the actor model with a smaller vocabulary.

## Common tasks, with code

A complete program: parse a CSV of order lines, validate at the boundary with opaque types, price it, exit with a status code. Thin `main`, typed domain, no exceptions across module boundaries.

```fsharp
// Domain.fs
module MyApp.Core.Domain

open System

type Sku = private Sku of string

module Sku =
    let create (raw: string) =
        let trimmed = raw.Trim()
        if String.IsNullOrWhiteSpace trimmed then Error "empty sku"
        elif trimmed.Length > 32 then Error "sku longer than 32 characters"
        else Ok(Sku trimmed)

    let value (Sku s) = s

type Quantity = private Quantity of int

module Quantity =
    let create n =
        if n <= 0 then Error "quantity must be positive"
        elif n > 1_000_000 then Error "quantity too large"
        else Ok(Quantity n)

    let value (Quantity n) = n

type OrderLine = { Sku: Sku; Quantity: Quantity; UnitPrice: decimal }
type Order = { Id: Guid; Lines: OrderLine list }
```

```fsharp
// Pricing.fs
module MyApp.Core.Pricing

open System
open MyApp.Core.Domain

type PricingError = EmptyOrder | DiscountOutOfRange of decimal

let private round2 (d: decimal) = Math.Round(d, 2, MidpointRounding.ToEven)

let total (discountRate: decimal) (order: Order) : Result<decimal, PricingError> =
    if discountRate < 0m || discountRate > 1m then
        Error(DiscountOutOfRange discountRate)
    else
        match order.Lines with
        | [] -> Error EmptyOrder
        | lines ->
            let gross = lines |> List.sumBy (fun l -> decimal (Quantity.value l.Quantity) * l.UnitPrice)
            Ok(round2 (gross * (1m - discountRate)))
```

```fsharp
// Program.fs
module MyApp.App.Program

open System
open System.Globalization
open MyApp.Core.Domain
open MyApp.Core.Pricing

let parseLine (line: string) =
    match line.Split(',') with
    | [| sku; qty; price |] ->
        match Sku.create sku, Int32.TryParse qty,
              Decimal.TryParse(price, NumberStyles.Number, CultureInfo.InvariantCulture) with
        | Ok s, (true, q), (true, p) ->
            match Quantity.create q with
            | Ok qq -> Ok { Sku = s; Quantity = qq; UnitPrice = p }
            | Error e -> Error $"quantity: {e}"
        | _ -> Error $"malformed line: {line}"
    | _ -> Error $"malformed line: {line}"

[<EntryPoint>]
let main argv =
    if argv.Length < 1 then
        eprintfn "usage: myapp <orders.csv> [discount-rate]"
        2
    else
        let discount =
            if argv.Length > 1 then Decimal.Parse(argv[1], CultureInfo.InvariantCulture) else 0m

        let parsed = IO.File.ReadLines argv[0] |> Seq.skip 1 |> Seq.map parseLine |> Seq.toList
        let errors = parsed |> List.choose (function Error e -> Some e | Ok _ -> None)

        if not errors.IsEmpty then
            errors |> List.iter (eprintfn "parse error: %s")
            1
        else
            let order =
                { Id = Guid.NewGuid()
                  Lines = parsed |> List.choose (function Ok l -> Some l | Error _ -> None) }

            match total discount order with
            | Ok t ->
                printfn $"total: {t:0.00}"
                0
            | Error e ->
                eprintfn $"pricing failed: %A{e}"
                1
```

A test for it, xUnit style, covering the arithmetic and the rejections:

```fsharp
module MyApp.Tests.PricingTests

open System
open Xunit
open MyApp.Core.Domain
open MyApp.Core.Pricing

let private line sku qty price =
    let s = match Sku.create sku with Ok s -> s | Error e -> failwith e
    let q = match Quantity.create qty with Ok q -> q | Error e -> failwith e
    { Sku = s; Quantity = q; UnitPrice = price }

[<Fact>]
let ``total applies the discount to the sum of lines`` () =
    let order = { Id = Guid.NewGuid(); Lines = [ line "A-1" 2 10.00m; line "B-2" 1 5.50m ] }
    match total 0.10m order with
    | Ok t -> Assert.Equal(22.95m, t)
    | Error e -> Assert.Fail(sprintf "unexpected %A" e)

[<Fact>]
let ``empty order is rejected`` () =
    Assert.True(Result.isError (total 0m { Id = Guid.NewGuid(); Lines = [] }))

[<Theory>]
[<InlineData(0)>]
[<InlineData(-3)>]
let ``quantity rejects non-positive values`` (n: int) =
    Assert.True(Result.isError (Quantity.create n))
```

## Testing and CI

The test project is a normal `.fsproj` with `<IsPackable>false</IsPackable>`; the only F#-specific rules are that test files appear in `<Compile Include>` like any other, and that a test assembly has no `[<EntryPoint>]`.

```bash
dotnet test -c Release --no-build \
  --logger "trx;LogFileName=results.trx" \
  --collect:"XPlat Code Coverage" \
  --results-directory artifacts/test
```

CI with the gates that actually catch regressions:

```yaml
name: ci
on:
  push:
    branches: [main]
  pull_request:
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-dotnet@v4
        with:
          dotnet-version: 11.0.x
      - run: dotnet tool restore
      - run: dotnet fantomas --check src tests
      - run: dotnet build -c Release -warnaserror
      - run: dotnet test -c Release --no-build --blame-hang-timeout 5m
      - run: dotnet list package --vulnerable --include-transitive
```

`dotnet fantomas --check` fails on formatting *and* returns non-zero for files it cannot parse, so a green format step also proves the syntax. `--blame-hang-timeout` is the difference between a job that reports a hung test and one that burns the runner's six-hour limit.

## Style and conventions

F# has no single enforced style the way `gofmt` enforces Go's, so teams pick a convention and let Fantomas hold it. The Microsoft F# component design guidelines are the closest thing to a standard, and Fantomas' default settings implement most of them.

- **Naming.** `camelCase` for values and functions, `PascalCase` for types, modules, unions and record fields, `ALL_CAPS` for `[<Literal>]` constants. Acronyms are not shouted: `XmlParser`, not `XMLParser`.
- **Modules over namespaces for code with functions.** A namespace can only contain types and modules; putting `let` bindings in a namespace is an error. Most F# libraries use `namespace Foo` for the types and `module Bar =` for the functions, or a single top-level `module Foo.Bar`.
- **One module per file, named after the file.** `Pricing.fs` holds `module MyApp.Core.Pricing`. It is a convention, not a compiler rule, but the stack traces and `open` statements both assume it.
- **`[<RequireQualifiedAccess>]` on unions whose case names are generic** — `Result`, `Option`, a `Status` with `Active`/`Inactive` — so `Status.Active` cannot be confused with another module's `Active`. The compiler then forces qualification at every use site, which is the point.
- **Function order follows the file order.** Helpers above the functions that use them; the public entry point at the bottom of the module. The compiler enforces this, so it becomes the reading order too.
- **Small modules, no cycles.** The `.fsproj` compile order means a cycle is impossible, which is a feature: when you cannot place a type, the design is telling you the two modules are one.
- **Explicit public surface.** A `.fsi` file, or `private` on the helpers. Without one of them every `let` in the module is public API, and the next refactor is a breaking change.
- **Pipelines for data, `match` for control flow, `if` for two branches.** A `match` with two cases and no guards is an `if`. A five-stage pipeline is usually a named function waiting to happen.
- **No `sprintf` for user-facing text when interpolation will do** — `$"total: {t:0.00}"` is checked by the compiler for arity and by FS3884 for function values (F# 11).

Fantomas settings live in `.editorconfig`, which both Fantomas and the IDE read:

```ini
[*.fs]
fsharp_multiline_bracket_style = stroustrup
fsharp_max_line_length = 100
fsharp_max_value_binding_width = 60
fsharp_space_before_parameter = true
fsharp_bar_before_discriminated_union_declaration = true
```

The practical value of pinning the formatter is that diffs stay reviewable: a change that reflows 40 lines because someone's editor used a different setting hides the three lines that matter. `dotnet fantomas --check` in CI is what makes that hold.

Layout is significant in F# (the offside rule), so a few shapes are worth standardising on. `match` arms align with `|`; a record literal breaks one field per line when it has more than two; a computation expression body is indented two spaces from the `{`; and `|>` chains start a new line per stage rather than wrapping. Fantomas enforces all of these once configured, which is the real argument for configuring it rather than debating them.

Comments: `///` for XML doc comments that `GenerateDocumentationFile` turns into IntelliSense and a `.xml` file; `//` for the reason a non-obvious thing is the way it is; `(* ... *)` essentially never. A `///` comment on a `[<Measure>]` type is how the next person learns whether the unit is paise or rupees.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Non-exhaustive `match` | `MatchFailureException: The match cases were incomplete` at runtime, on the input nobody tested | Handle every case; promote FS0025 to an error |
| `Option.get` / `.Value` on `None` | `ArgumentException` from a helper, far from the call site | `Option.defaultValue`, `Option.map`, or `match` |
| `null` from C#/JSON into a non-null type | `NullReferenceException` in code with no `null` in it | `Option.ofObj` at every interop boundary; explicit DTOs |
| New `.fs` file not in `<Compile Include>` | "The namespace or module 'X' is not defined" although the file is open in the editor | Add the file to the `.fsproj` in the right position |
| `.fsi` listed after its `.fs` | Signature changes are silently ignored | Move the `.fsi` above the `.fs` |
| `seq` re-enumerated | The query runs twice, or a disposed connection is used on the second pass | `Seq.cache` / `List.ofSeq` at the boundary |
| `Async.RunSynchronously` on a request thread | Hang or thread-pool starvation; CPU flat, latency climbing | `task { }` with `let!`, or `Async.StartAsTask` |
| `use` instead of `use!` | The disposable is released before the async work completes | `use!` for `IAsyncDisposable` |
| `let mutable`/`ref` shared across threads | Races that appear only under load | Immutable data plus `MailboxProcessor`, `lock` or `Interlocked` |
| `float` for money | Cent drift in totals | `decimal`, or an integer minor unit with a `[<Measure>]` |
| `Result<'T, string>` as an error channel | Callers parse the message; nothing maps to a status code | A union of concrete cases, mapped at the edge |

## Where it hurts at scale

- **Compile order is a design constraint, not a detail.** Because there are no forward references, a type shared by two modules must live above both, and a genuinely cyclic design has no F# expression at all. Teams respond by growing a `Domain.fs` that everything depends on, which becomes a 3,000-line file nobody dares reorder. The mitigation is aggressive splitting by feature, not by layer, so the dependency graph is a tree rather than a fan-in.
- **Inference stops at the file boundary.** A module's inferred signature is fixed when it compiles, so generic helpers need explicit annotations earlier than in OCaml or Haskell. Code that is pleasant in one file becomes annotation-heavy across five, and the annotations are the ones the compiler would have inferred anyway.
- **No higher-kinded types, no typeclasses.** There is no `Functor`, no `Monad`, no `traverse` over an arbitrary effect. SRTP plus `inline` approximates it, at the cost of error messages that name generated types, and `static abstract members` (F# 7) help only for interfaces. Practical consequence: generic-over-effect code is written per effect, or via a library that accepts the duplication.
- **Tooling is good and not great.** Rider is the strongest experience; Ionide in VS Code is close for editing and weaker for refactoring; Visual Studio's F# support lags its C# support. Rename refactorings across files and "find all references" are the operations people notice.
- **The hiring pool is small.** F# developers are scarce, so a codebase that only F# programmers can maintain is a staffing constraint. Mitigations that work: keep the F# core pure and small, expose it behind ordinary .NET interfaces, and let C# developers work at the edges.
- **Fable is a different runtime with different rules.** `task { }` does not work, reflection is limited to what the compiler can see, and a dependency that uses `System.Reflection` at run time either fails or bloats the bundle. Sharing a domain module between server and client works; sharing a service module usually does not.
- **Type providers are a build-time dependency on the world.** `SqlProvider` and `JsonProvider` run at compile time, need a live schema or a sample file, and turn CI into something that can fail for reasons unrelated to your code. They are excellent for exploration and a liability in a build you must reproduce in five years.
- **Startup and trimming.** NativeAOT works and F# reflection (unions, `sprintf`, `%A` formatting, `System.Text.Json` without a source-generated context) is what breaks under trimming. A service that must start in 50 ms needs a source-generated serialiser and no type providers, and the errors arrive at publish time, not at build time.

None of these are reasons to avoid F#; they are the constraints that decide where in a system it belongs. The pattern that holds up: F# for the domain model and the decision logic, ordinary .NET at the boundaries, and the boundary code thin enough that a C# developer can read it.

## Debugging

The REPL is the primary F# debugging tool, not the debugger. `dotnet fsi` loads your real assemblies and types, so you can paste a failing expression and inspect the actual value *and* the inferred type — which matters, because the type is often the bug. Rider and Visual Studio 2026 step through F# with correct scope and `let` bindings; VS Code with Ionide shows inline inferred types, usually faster than a breakpoint.

What a stack trace tells you: F# frames carry mangled names (`Domain.settle@42`, `Domain.settle@42-1`) — the `@` suffix is the line number of the lambda or inner binding, so read it as a source location, not a method name. `MatchFailureException` names the *value* that failed to match, which identifies the case you forgot. A stack ending in `FSharp.Core` collection code with your module above it is almost always a partial function (`List.head`, `Seq.exactlyOne`, `Map.find`) on empty input.

```bash
dotnet fsi                                   # then: open MyApp.Core;; let x = f input;;
dotnet fsi --use:scripts/prelude.fsx         # load definitions, stay interactive
dotnet test --filter "FullyQualifiedName~PricingTests" --logger "console;verbosity=detailed"
dotnet build -warnaserror -p:WarningsAsErrors=FS0025   # incomplete match becomes a build error
dotnet-stack report -p <pid>                 # managed stacks for a hang, no dump needed
dotnet-dump collect -p <pid> -o /tmp/app.dmp && dotnet-dump analyze /tmp/app.dmp
dotnet-counters monitor -p <pid> --counters System.Runtime,Microsoft.AspNetCore.Hosting
dotnet-gcdump collect -p <pid>               # heap shape without a full dump
```

In the REPL, `#time` turns on timing for each evaluation; `#r "nuget: PackageName"` pulls a package without a project; `#load "Pricing.fs"` pulls a source file in so you can call it directly.

Three tells that identify the usual culprit:

1. `MatchFailureException` naming a value — a `match` or `function` missed a case. Fix it, then make FS0025 an error so it cannot recur.
2. "The input list was empty" or "The input sequence has an insufficient number of elements" — a partial function (`List.head`, `Seq.head`, `List.item`) on an empty collection, not a logic error further up.
3. `InvalidCastException`/`NullReferenceException` with a frame at a C#/JSON boundary and no `null` in your source — a `null` crossed in; wrap it with `Option.ofObj` at that boundary.

A worked session, because the REPL is a debugging tool and not a toy. Symptom reported: "the same order totals 22.95 in the test and 22.96 when it is loaded from the database". A one-paisa discrepancy is an invoice bug, not a rounding detail.

```fsharp
> #load "src/MyApp.Core/Domain.fs" "src/MyApp.Core/Pricing.fs";;
> open MyApp.Core.Domain
> open MyApp.Core.Pricing
> let line sku qty price =
-     match Sku.create sku, Quantity.create qty with
-     | Ok s, Ok q -> { Sku = s; Quantity = q; UnitPrice = price }
-     | Error e, _ | _, Error e -> failwith e;;
val line: string -> int -> decimal -> OrderLine

> let a = { Id = System.Guid.NewGuid(); Lines = [ line "A-1" 2 10.00m; line "B-2" 1 5.50m ] };;
> total 0.10m a;;
val it: Result<decimal,PricingError> = Ok 22.95M
```

So `total` is right for the fixture. Now the same order as it comes back from the database, whose `unit_price` column is `numeric(12,4)`:

```fsharp
> let l1 = List.head a.Lines
> let l2 = List.last a.Lines
> let fromDb = { a with Lines = [ { l1 with UnitPrice = 10.0030m }; { l2 with UnitPrice = 5.5003m } ] };;
> fromDb.Lines |> List.sumBy (fun l -> decimal (Quantity.value l.Quantity) * l.UnitPrice);;
val it: decimal = 25.5063M

> total 0.10m fromDb;;
val it: Result<decimal,PricingError> = Ok 22.96M
```

`round2` inside `total` rounds exactly once, at the end: 25.5063 × 0.9 = 22.95567, and `MidpointRounding.ToEven` takes that to 22.96. Nothing in `Pricing` is wrong. The defect is that four-decimal prices entered the domain at all — `UnitPrice` is a `decimal` with no scale, so the compiler happily accepts 10.0030, and only the code that read the column knows the column's scale.

Two lessons. The REPL answered "is `Pricing` wrong?" in one line, which is the question that would have cost an hour of `printfn` and rebuilds. And the fix belonged in the mapping function: round to two decimals at the boundary and return `Error` for a non-zero third decimal, because a domain type that cannot express its own scale is a validation gap rather than an arithmetic one. After that, the total is deterministic regardless of which database the row came from.

If the discrepancy had been larger than a paisa, the next move is `sprintf "%A" fromDb` — `%A` prints every field of every line, and the wrong one is usually visible without further work. Note one trap in `#load`: the loaded files are a separate compilation, so their types are not the assembly's types, and mixing the two produces "type X is not compatible with type X" errors that read like a compiler bug.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `FS0025: Incomplete pattern matches on this expression.` | A `match` does not cover every case | Add the missing cases; promote to an error |
| `FS0039: The value or constructor 'x' is not defined.` | Missing `open`, a typo, or the file is above the definition | `open` the module, or move the file below its dependency |
| `FS0001: This expression was expected to have type 'X' but here has type 'Y'.` | Type mismatch; the cause is usually one line up | Read the inferred type of the binding, not just the reported line |
| `FS0010: Unexpected symbol ... in expression` | A layout break, an unclosed bracket, or `=` where `->` belongs | Re-indent the block; F# is layout-sensitive |
| `FS0030: Value restriction. The value 'x' has been inferred to have generic type` | A generic value that is not a function, so it would be evaluated once at an unknown type | Annotate, or make it a function (`let f () = ...`) |
| `FS0193: The type 'X' is not compatible with the type 'Y'.` | A CLR-level incompatibility, common with units of measure or a version mismatch | Remove the measure; check the restored package version |
| `FS3884` (F# 11) | A function value used as an interpolated-string argument formats the delegate instead of calling it | Call the function, or drop the interpolation |
| `System.ArgumentException: The input list was empty.` | `List.head`/`List.reduce` on `[]` | `List.tryHead`/`List.tryPick`, or `match` on the list |
| `NU1101: Unable to find package X` | Wrong feed, wrong id, or an unauthenticated private feed | `dotnet nuget list source`, check `nuget.config` |
| `MSB3021: Unable to copy file ... being used by another process` | A previous `dotnet run`/`fsi` still holds the assembly | Stop it, then `dotnet build-server shutdown` |

## Performance

Cost sits in the same four places as C# — allocations and GC, blocking I/O, database round-trips, serialisation — plus two that are specific to F#: lazy `seq` pipelines that re-execute, and structural equality running over large records in a hot comparison or a dictionary. Measure with `dotnet-counters monitor` for CPU, GC and thread-pool queue, then `dotnet-trace --profile cpu-sampling`; use BenchmarkDotNet for any micro-decision, because F# inlining and closure allocation do not behave as the source suggests.

1. Remove `Async.RunSynchronously` and any blocking call on a request path — the throughput ceiling is thread-pool capacity, not CPU.
2. Cache or materialise `seq` pipelines at their boundary. A `seq` used twice is a doubled query, and it hides in the type.
3. Pick the right collection: `array` for indexed hot loops and interop, `ResizeArray` for append-heavy building, `list` for prepend-and-recurse. Converting per element is the common accidental cost.
4. Cut boxing: generic code over value types boxes at `obj` boundaries, `Seq` pipelines over structs box on each step, `box`/`unbox` is a per-call allocation. Use `inline` with SRTP where it is genuinely hot.
5. Avoid closures in inner loops — a lambda capturing a local allocates per iteration; hoist it, or use `[<InlineIfLambda>]` on the higher-order parameter.
6. Drop `[<Struct>]` from large unions and records; struct copies on every `match` beat the allocation only for small payloads, and measurement often reverses the intuition.

Startup deserves its own note, because F# services pay more of it than C# ones. Trimming and NativeAOT are supported, but reflection-heavy code — type providers, `System.Text.Json` without a source-generated context, `Activator.CreateInstance` — either breaks under trimming or grows the binary. If startup matters, publish with `-p:PublishAot=true -p:StripSymbols=true` and confirm every serialiser uses a source-generated context.

The optimisation that is a waste of time: annotating everything `inline` to "remove the abstraction cost". F# already inlines small functions and `[<InlineIfLambda>]` handles the higher-order hot path; sprinkling `inline` on ordinary functions bloats the IL and slows JIT and startup for nothing measurable. The exceptions are SRTP-constrained arithmetic and tiny higher-order helpers, and you find those by profiling.

## Security

- **SQL built with `sprintf`.** `sprintf "SELECT * FROM Users WHERE Name = '%s'" name` is the idiomatic-looking injectable query, and it appears constantly because string formatting is so pleasant. Use `SqlCommand` with `SqlParameter`; the format string must never contain user data.
- **`null` smuggled into the type system.** A C# library or JSON payload returns `null` for a type F# treats as non-null, and the first use is an NRE deep in a pipeline. Wrap with `Option.ofObj`/`Option.ofNullable` at every boundary.
- **Path traversal.** `Path.Combine(root, input)` returns `input` unchanged when it is rooted, so `../../etc/passwd` escapes. Take `Path.GetFullPath`, then verify the result begins with the canonical root plus a separator.
- **Weak randomness.** `System.Random`, `Guid.NewGuid()` and time-seeded values are not cryptographic. Use `RandomNumberGenerator.GetBytes(32)` and `CryptographicOperations.FixedTimeEquals` for token comparison — plain `=` on a token is a timing oracle.
- **Polymorphic deserialisation of untrusted JSON.** Trusting type names, or a union converter that accepts any case, hands an attacker control over which constructor runs. Use explicit DTOs and validate into the domain type.
- **Secrets in `.fsx` and `Directory.Build.props`.** Scripts get checked in with connection strings because they are "just scratch". Read configuration from environment variables and keep scripts out of the artifact.
- **Exception messages returned to callers.** Internal paths, SQL and type names leak. Map a domain error type to a generic message plus a correlation id at the edge.
- **XML with default settings.** `XDocument.Load` can resolve external entities, enabling XXE and SSRF. Set `DtdProcessing = DtdProcessing.Prohibit` and `XmlResolver = null`.
- **Logging whole records.** F#'s generated `ToString` prints every field, so a record holding a `Password` or `Token` writes the secret to disk when logged. Log an explicit projection.

## Interop and FFI

F# and C# are the same platform; the friction is about *shape*, not calling convention.

- **C# consuming F#.** Records need `[<CLIMutable>]` for object initialisers and most serialisers. Unions are not usable from C# without an adapter. In practice: expose classes and methods to C#, keep unions internal.
- **F# consuming C#.** Methods with `out` parameters come back as tuple-returning functions (`Decimal.TryParse s` gives `bool * decimal`), `void` returns `unit`, and `params` arrays take an explicit array. `null` is the real hazard — every reference from C# is potentially null and F# will not warn.
- **Overloads and optional parameters.** F# ignores C# optional parameters unless you pass them by name, so a `CancellationToken ct = default` signature needs `CancellationToken.None` at every call.
- **P/Invoke.** `[<DllImport("libfoo.so")>] extern int foo(int x)` works exactly as in C#; `nativeint` and `Span<'T>` are available, and pinning uses `fixed` expressions the same way.
- **Fable** compiles to JavaScript (and experimentally Python/Rust/Dart) through a `Fable.*` package set; `Async` works, `task { }` does not, and reflection is limited to what the compiler can see statically. Cross-target code lives behind `#if FABLE_COMPILER`.
- **Type providers** are compile-time interop: `JsonProvider<"schema.json">` generates types from a sample. Great for exploration, painful in CI, invisible to tools that do not run the compiler.

## Review checklist

1. Is every `match` exhaustive, and is FS0025 promoted to an error in the project file?
2. Any `Option.get`, `.Value`, `List.head`, `Seq.head` or `Map.find` on a value that can be `None`/empty?
3. Is every new `.fs` file in `<Compile Include>`, in an order where nothing is used before it is declared, with any `.fsi` above its `.fs`?
4. Is `null` handled at every C#/JSON boundary with `Option.ofObj` or an explicit DTO?
5. Is every `seq` used more than once cached or materialised?
6. Any `Async.RunSynchronously`, `Async.Start` or `.Result` on a request path?
7. Is `use`/`use!` chosen correctly, and is every disposable inside a computation expression released on the exception path?
8. Is `let mutable`/`ref` justified, and is the mutation confined to one thread or guarded?
9. Are money, time and units typed (`decimal` or a `[<Measure>]`, `DateTimeOffset.UtcNow`) rather than `float` and `DateTime.Now`?
10. Is the error channel a union of concrete cases, mapped to a status code at the edge?
11. Are new public types `[<CLIMutable>]`/`[<CompiledName>]`-annotated where C# or a serialiser consumes them?
12. Is `dotnet fantomas --check` clean, and is `dotnet list package --vulnerable` clear for the packages this diff adds?

## Primary sources and version checks

- [F# documentation](https://learn.microsoft.com/en-us/dotnet/fsharp/)
- [F# language reference](https://learn.microsoft.com/en-us/dotnet/fsharp/language-reference/)
- [What's new in F# 11](https://learn.microsoft.com/en-us/dotnet/fsharp/whats-new/fsharp-11)
- [F# compiler source and release notes](https://github.com/dotnet/fsharp)
- [F# language design RFCs](https://github.com/fsharp/fslang-design)
- [FSharp.Core on NuGet](https://www.nuget.org/packages/FSharp.Core)
- [Fantomas](https://github.com/fsprojects/fantomas)
