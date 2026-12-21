# C# / .NET

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Static, nominally typed, class-based OO with functional features; classes, structs, records, interfaces with default members, generics reified at runtime, nullable reference types as opt-in flow analysis |
| Runtime or VM | CoreCLR is the main managed runtime; Mono (legacy, WebAssembly), NativeAOT (no JIT, precompiled native image). As checked on 2026-12-21, .NET 11 is GA and C# 15 is its default language version |
| Target frameworks | `net8.0` and `net10.0` are LTS, `net9.0` and `net11.0` are standard-term; `netstandard2.0`/`netstandard2.1` for library reach, `net48` for .NET Framework |
| Package and build tool | NuGet (`PackageReference`, central versions via `Directory.Packages.props`) over MSBuild, driven by the `dotnet` CLI |
| Test runner | xUnit, NUnit or MSTest through `dotnet test` (VSTest or Microsoft.Testing.Platform); BenchmarkDotNet for micro-benchmarks |
| Linter | Roslyn analyzers — CAxxxx built in, IDExxxx from the SDK, plus StyleCop and third-party rules; severities from `.editorconfig`, enforced by `dotnet build` and `dotnet format analyzers` |
| Formatter | `dotnet format` (whitespace, style, analyzer fixes); no separate formatter binary ships with the SDK |
| Debugger | Visual Studio, Rider, VS Code C# Dev Kit (`coreclr` launch type), `netcoredbg`; `dotnet-dump` for post-mortem |
| Profiler | `dotnet-counters`, `dotnet-trace`, `dotnet-gcdump`, `dotnet-stack`; `dotnet-monitor` when collection has to happen in-cluster |
| Release cadence | A new major every November; even majors are LTS with three years of support, odd majors standard-term with 24 months; monthly patch servicing on the second Tuesday |
| Garbage collector | Tracing, generational, compacting; workstation or server flavour, background gen-2 collection on by default |
| Async model | `Task`/`ValueTask` with `async`/`await` over a compiler-generated state machine; Runtime Async is a preview execution model on .NET 11 |
| Where it is used | ASP.NET Core APIs and services, Azure and enterprise line-of-business, Unity scripting, Windows desktop (WPF/WinForms/WinUI), CLI tooling, MAUI mobile, gRPC services |

## Snapshot

C# is statically and nominally typed, and CLR generics retain runtime type information: `List<int>` and `List<string>` are distinct types at runtime, unlike Java erasure, and value-type instantiations get specialised code. The runtime uses a generational tracing collector, but storage location is contextual — a value-type field can be stored inline inside its containing object or array, a local may live in a register or on the stack, and boxing puts a value inside an object on the managed heap. Do not treat "struct lives inline" as a universal storage guarantee.

`Task` and `async`/`await` give asynchronous control flow. Historically the compiler lowered async methods to state machines and continuations were scheduled through awaiters, synchronization contexts or task schedulers. .NET 11 introduces Runtime Async as a preview feature: the .NET 11 runtime and base libraries are themselves built with it enabled, while project opt-in and target-framework settings change the generated execution model. Do not infer that a project targeting an earlier framework uses Runtime Async. An async method does not mean I/O occupies a thread-pool thread for the whole wait, but blocking thread-pool threads still reduces throughput and can starve the pool.

`dotnet build`, `dotnet run` and `dotnet publish` are the standard SDK workflows, and publish output differs substantially between framework-dependent, self-contained, single-file, trimmed and NativeAOT builds. The compiler is the type checker — there is no separate type-check step — which is why `dotnet build -warnaserror` is the gate everything else hangs off.

## Target frameworks, runtimes and the LTS split

"Which .NET" is really three separate questions, and conflating them is the most common source of confusion in the ecosystem.

**Target framework moniker (TFM)** — what your code compiles against. `net8.0`, `net9.0`, `net10.0`, `net11.0` are the current line. Platform variants narrow the API surface and pull in workloads: `net10.0-windows`, `net10.0-android`, `net10.0-ios`, `net10.0-maccatalyst`, `net10.0-browser` (WebAssembly). `net48` is .NET Framework 4.8 — Windows-only, closed source, serviced with the OS. `netstandard2.0` and `netstandard2.1` are not runtimes; they are API contracts a library targets so several runtimes can consume it, and `netstandard2.0` is the floor if .NET Framework matters.

**Runtime** — what executes the assembly. CoreCLR with the JIT (tiered compilation plus dynamic PGO, on by default since .NET 8) is the default. Mono survives for legacy Xamarin-era scenarios and Blazor WebAssembly. NativeAOT compiles to a native executable with no JIT: fast startup, small memory, but no `Assembly.LoadFrom`, restricted reflection, and a hard requirement for `-r <rid>`.

**SDK version** — what builds it. `dotnet --list-sdks` and `dotnet --list-runtimes` answer different questions. An SDK 11.0.1xx builds `net11.0` and every earlier TFM; it cannot build a newer one. Feature bands (`11.0.1xx`, `11.0.2xx`) install side by side, which is why `global.json` pins the band:

```json
{ "sdk": { "version": "11.0.100", "rollForward": "latestPatch", "allowPrerelease": false } }
```

`rollForward` values that matter: `disable` (exact match — breaks any machine with a newer patch), `latestPatch` (the reproducible CI default), `latestFeature` (tolerates a new band, sensible on laptops), `latestMajor` (invites surprise).

**The LTS split.** Even majors are Long Term Support with three years of servicing; odd majors are Standard Term Support with 24 months (the policy was extended with .NET 9 — verify against the support matrix rather than assuming 18). A service that must stay patched for years pins an LTS TFM; an internal tool can ride the current STS release for its language features. Both are supported concurrently; the split is about how long you get fixes, not about capability.

Libraries multi-target, then guard with the predefined symbols (`NET8_0_OR_GREATER`, `NETSTANDARD2_0`, `NET48`):

```xml
<PropertyGroup>
  <TargetFrameworks>net10.0;netstandard2.0</TargetFrameworks>
  <Nullable>enable</Nullable>
</PropertyGroup>
```

Publish shape is the other half of the framework question:

```bash
dotnet publish -c Release -o out                          # framework-dependent, needs the runtime
dotnet publish -c Release -r linux-x64 --self-contained   # carries the runtime, ~70-90 MB untrimmed
dotnet publish -c Release -r linux-x64 -p:PublishSingleFile=true
dotnet publish -c Release -r linux-x64 -p:PublishTrimmed=true      # reflection breaks first
dotnet publish -c Release -r linux-x64 -p:PublishAot=true          # no JIT, milliseconds to start
```

Since .NET 8, `-r <rid>` no longer implies self-contained; say it explicitly. Trimming and AOT need `IsAotCompatible`/`IsTrimmable` on referenced libraries to fail at build time rather than at 3 a.m. `System.Text.Json` source generation (`JsonSerializerContext`) is effectively mandatory under AOT.

## Project structure

```text
MyApp.sln                      solution; groups projects, holds build configurations
global.json                    pins the SDK feature band so CI and laptops agree
Directory.Build.props          settings inherited by every project (TFM, NRT, warnings)
Directory.Packages.props       central package versions (CPM), referenced without versions
nuget.config                   feeds and credentials; scope it to the repo, not the machine
.editorconfig                  style rules and analyzer severities; read by dotnet format
src/
  MyApp.Api/
    MyApp.Api.csproj           TargetFramework, PackageReference, ProjectReference
    Program.cs                 host, DI registration, middleware order, route mapping
    appsettings.json           configuration; appsettings.Development.json overrides it
    Endpoints/                 one file per resource; thin, no business rules
  MyApp.Domain/                entities, value objects, invariants; references nothing
  MyApp.Infrastructure/        EF Core DbContext, migrations, HTTP clients, adapters
tests/
  MyApp.UnitTests/             fast, no I/O
  MyApp.IntegrationTests/      WebApplicationFactory + a real or containerised database
artifacts/                     `dotnet publish -o` output; git-ignored
```

Beginners put business logic in controllers or minimal-API handlers instead of the domain project, so it becomes untestable without a host. They register a `DbContext` as a singleton, or inject a scoped service into a hosted background service, then chase "A second operation was started on this context" for a day. They commit `bin/` and `obj/`, which turns every merge into a binary conflict and hides a broken restore, and they set `<Nullable>` per project so half the solution has NRT on.

## Toolchain

```bash
# create
dotnet --list-sdks
dotnet new sln -n MyApp
dotnet new classlib -n MyApp.Domain -o src/MyApp.Domain
dotnet new webapi   -n MyApp.Api    -o src/MyApp.Api
dotnet new xunit    -n MyApp.UnitTests -o tests/MyApp.UnitTests
dotnet sln add src/MyApp.Api/MyApp.Api.csproj tests/MyApp.UnitTests/MyApp.UnitTests.csproj
dotnet new editorconfig && dotnet new gitignore

# dependencies
dotnet add src/MyApp.Api reference src/MyApp.Domain
dotnet add src/MyApp.Api package Microsoft.EntityFrameworkCore.SqlServer
dotnet add tests/MyApp.UnitTests package coverlet.collector
dotnet restore

# build, run, watch
dotnet build -c Release -warnaserror
dotnet run --project src/MyApp.Api
dotnet watch --project src/MyApp.Api run

# test
dotnet test -c Release --logger "console;verbosity=normal"
dotnet test --filter "FullyQualifiedName~OrderTests"
dotnet test --collect:"XPlat Code Coverage"
dotnet test --blame-hang-timeout 5m

# lint / format (the compiler is the type checker)
dotnet build -warnaserror -p:AnalysisLevel=latest-recommended
dotnet format --verify-no-changes
dotnet format analyzers --severity warn
dotnet list package --vulnerable --include-transitive
dotnet list package --outdated

# package / publish
dotnet pack src/MyApp.Domain -c Release -o artifacts/nupkg
dotnet publish src/MyApp.Api -c Release -o artifacts/publish
dotnet publish src/MyApp.Api -c Release -r linux-x64 --self-contained -p:PublishSingleFile=true
dotnet publish src/MyApp.Api -c Release -r linux-x64 -p:PublishAot=true

# database migrations (EF Core)
dotnet tool install --global dotnet-ef
dotnet ef migrations add Initial -p src/MyApp.Infrastructure -s src/MyApp.Api

# debug / diagnose
dotnet tool install -g dotnet-counters dotnet-trace dotnet-dump dotnet-gcdump dotnet-stack
dotnet-counters monitor -p <pid> --counters System.Runtime,Microsoft.AspNetCore.Hosting
dotnet-trace collect -p <pid> --profile cpu-sampling
dotnet-dump collect -p <pid>
dotnet build-server shutdown
```

`Directory.Build.props` is where the guarantees live, so they are reviewable in one diff:

```xml
<Project>
  <PropertyGroup>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
    <TreatWarningsAsErrors>true</TreatWarningsAsErrors>
    <AnalysisLevel>latest-recommended</AnalysisLevel>
    <EnforceCodeStyleInBuild>true</EnforceCodeStyleInBuild>
    <ServerGarbageCollection>true</ServerGarbageCollection>
    <ContinuousIntegrationBuild Condition="'$(CI)' == 'true'">true</ContinuousIntegrationBuild>
  </PropertyGroup>
</Project>
```

`ContinuousIntegrationBuild=true` is not cosmetic: it normalises paths in the PDB so builds are reproducible and source-link resolves.

## Language tour

**Records.** `record` (reference type) and `record struct` (value type) generate value equality, `Deconstruct`, `with` expressions and a readable `ToString`.

```csharp
public sealed record Money(decimal Amount, string Currency)
{
    public Money Add(Money other) =>
        other.Currency == Currency
            ? this with { Amount = Amount + other.Amount }
            : throw new InvalidOperationException($"cannot add {other.Currency} to {Currency}");
}
```

**Pattern matching** is exhaustive over a closed hierarchy when you switch on a sealed type, and the compiler warns on an unreachable arm.

```csharp
public abstract record Shape;
public sealed record Circle(double R) : Shape;
public sealed record Rect(double W, double H) : Shape;

static double Area(Shape s) => s switch
{
    Circle { R: 0 }             => 0,
    Circle c                    => Math.PI * c.R * c.R,
    Rect { W: var w, H: var h } => w * h,
    _ => throw new ArgumentOutOfRangeException(nameof(s), s, "unknown shape"),
};
```

**Nullable reference types** are flow analysis, not a runtime check. `string?` documents intent, `CS8602` flags a dereference the analysis cannot prove safe, and `!` is a promise the compiler cannot verify. Nothing changes after compilation — a `null` still throws `NullReferenceException`.

**Generics** constrain with `where T : class`, `struct`, `notnull`, `unmanaged`, `new()`, an interface, or `allows ref struct` (C# 13) to accept `Span<T>`. `static abstract` interface members (C# 11) enable generic maths: `where T : INumber<T>` and then `a + b` compiles.

**Primary constructors** on classes (`class OrderService(IOrderStore store, TimeProvider clock)`) capture parameters without generating public properties — unlike records — and the captured parameter stays mutable, which surprises people who expect `init` semantics.

**Spans** — `Span<T>`, `ReadOnlySpan<T>`, `Memory<T>` — are `ref struct`s: stack-only, not storable in class fields, not boxable, not usable across an `await` (C# 13 allows them as locals in async methods provided they do not cross one). They are the difference between parsing a 4 KB header with zero allocations and allocating six strings.

**Source generators** emit code at compile time; `System.Text.Json` source generation is the case that matters because it makes AOT viable. Generated code is build output and belongs in `obj/`.

## Common tasks, with code

A complete console program: read a CSV, aggregate by region, emit JSON. One file, no packages, top-level statements.

```csharp
using System.Globalization;
using System.Text.Json;

if (args.Length == 0 || !File.Exists(args[0]))
{
    Console.Error.WriteLine("usage: orders <orders.csv>");
    return 2;
}

var orders = new List<Order>();
foreach (var line in File.ReadLines(args[0]).Skip(1))
{
    if (string.IsNullOrWhiteSpace(line)) continue;
    orders.Add(Order.Parse(line));
}

var totals = orders
    .GroupBy(o => o.Region, StringComparer.Ordinal)
    .Select(g => new RegionTotal(g.Key, g.Count(), g.Sum(o => o.Amount)))
    .OrderByDescending(r => r.Total)
    .ToList();

Console.WriteLine(JsonSerializer.Serialize(totals, JsonOptions.Default));
return 0;

public sealed record Order(string Id, string Region, decimal Amount, DateOnly Placed)
{
    public static Order Parse(string line)
    {
        var parts = line.Split(',');
        if (parts.Length != 4)
            throw new FormatException($"expected 4 fields, got {parts.Length}: {line}");

        return new Order(
            parts[0].Trim(),
            parts[1].Trim(),
            decimal.Parse(parts[2], NumberStyles.Number, CultureInfo.InvariantCulture),
            DateOnly.ParseExact(parts[3].Trim(), "yyyy-MM-dd", CultureInfo.InvariantCulture));
    }
}

public sealed record RegionTotal(string Region, int Count, decimal Total);

internal static class JsonOptions
{
    public static readonly JsonSerializerOptions Default =
        new(JsonSerializerDefaults.Web) { WriteIndented = true };
}
```

The test, in the test project:

```csharp
using System.Globalization;
using Xunit;

public class OrderTests
{
    [Theory]
    [InlineData("A1,eu,10.50,2026-01-04", "eu", "10.50")]
    [InlineData("B2, apac ,7,2026-02-11", "apac", "7")]
    public void Parses_a_well_formed_row(string line, string region, string amount)
    {
        var order = Order.Parse(line);

        Assert.Equal(region, order.Region);
        Assert.Equal(decimal.Parse(amount, CultureInfo.InvariantCulture), order.Amount);
    }

    [Fact]
    public void Rejects_a_short_row() =>
        Assert.Throws<FormatException>(() => Order.Parse("A1,eu,10.50"));
}
```

From empty directory to green test:

```bash
dotnet new console -n Orders -o src/Orders
dotnet new xunit   -n Orders.Tests -o tests/Orders.Tests
dotnet new sln -n Orders && dotnet sln add src/Orders tests/Orders.Tests
dotnet add tests/Orders.Tests reference src/Orders
dotnet build -warnaserror && dotnet test && dotnet run --project src/Orders -- orders.csv
```

Bind configuration with `ValidateDataAnnotations()` and `ValidateOnStart()` so bad options fail at startup rather than as a null dereference on request 400.

## Idioms that matter

- Put `<Nullable>enable</Nullable>`, `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>`, `<AnalysisLevel>latest-recommended</AnalysisLevel>` and `<ImplicitUsings>enable</ImplicitUsings>` in `Directory.Build.props` once. Per-project settings drift; a props file makes the guarantee uniform and reviewable in one diff.
- `async`/`await` all the way down, and never `.Result`, `.Wait()` or `.GetAwaiter().GetResult()`. Sync-over-async blocks a thread-pool thread that the continuation also needs, which is a deadlock under a synchronization context and starvation under load. In reusable library code use `ConfigureAwait(false)` on awaits whose continuations do not need the caller's context; UI code that touches UI state generally does need it. Do not apply it mechanically when a custom context or scheduler is part of the contract.
- `record` and `record struct` for data, `init` setters for immutable construction, `required` members instead of a constructor with eight positional parameters. You get value equality, `with` expressions and a readable `ToString` for free.
- `decimal` for money, `double` for measurement, `long` for identifiers, `DateTimeOffset` for instants, `DateOnly`/`TimeOnly` for calendar concepts, `TimeProvider` instead of `DateTime.Now`. Each choice removes a defect class rather than a line of code.
- `ArgumentNullException.ThrowIfNull(x)` and `ArgumentException.ThrowIfNullOrWhiteSpace(s)` at public boundaries, then trust non-null inside. Validation at the edge means the interior does not need defensive checks everywhere.
- Prefer pattern matching — `switch` expressions, `is not null`, property and list patterns — over casts and chained `if (x is T)`; the compiler checks exhaustiveness over closed hierarchies.
- LINQ is deferred and re-executed on every enumeration. Call `.ToList()`/`.ToArray()` at the point you cross a boundary (a return, a loop, a second use) and you stop double-querying and double-materialising. `Any()` beats `Count() > 0`; `TryGetValue` beats `ContainsKey` then index.
- `Span<T>`/`Memory<T>`/`ReadOnlySpan<char>` for parsing and slicing without allocation; `stackalloc` for small bounded buffers. They are `ref struct`s — no ordinary fields, no boxing.
- Register `HttpClient` through `IHttpClientFactory` and use `IAsyncEnumerable<T>` for streaming responses. A `new HttpClient()` per request exhausts ephemeral ports; a buffered stream blows the memory budget on large payloads.
- Propagate a `CancellationToken` through every async signature and pass it to `Task.Delay`, EF queries and HTTP calls. Without it a cancelled request keeps burning CPU and database time after the client is gone.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Null dereference on a path NRT would have flagged | `NullReferenceException` with no useful frame; often from JSON or a `FirstOrDefault` | `<Nullable>enable</Nullable>`; `?.`/`??`; `[NotNullWhen(true)]` on `TryX` methods |
| Sync-over-async (`.Result`, `.Wait()`) | Hang under a sync context, or thread-pool starvation with flat CPU | `await`; if unavoidable, `Task.Run(...).GetAwaiter().GetResult()` only at a true entry point |
| `async void` | Process crash from an unobserved exception, or a test that passes before the work finishes | `async Task`; `async void` only for event handlers, with the body wrapped in `try`/`catch` |
| `DbContext` captured across threads or resolved from the root provider | `InvalidOperationException: A second operation was started on this context instance` | Scoped `DbContext`, one unit of work per request; `IDbContextFactory<T>` for background work |
| `IDisposable` not disposed | Socket/handle growth, connection-pool exhaustion under load | `using`/`await using`; analyzers CA2000 and IDE0063 |
| LINQ query re-enumerated, or N+1 in EF | The same query twice in logs; request time scales with row count | Materialise once; `.Include`/projection; check with `LogTo(Console.WriteLine)` |
| `new HttpClient()` per call | `SocketException: Only one usage of each socket address is normally permitted` | `IHttpClientFactory` or a single static `HttpClient` |
| `DateTime.Now` / `DateTime` for instants | Timezone bugs that appear only in another region; flaky date tests | `DateTimeOffset.UtcNow`; inject `TimeProvider` |
| `double` for money | Cents drift, failed reconciliation, `0.1 + 0.2 != 0.3` | `decimal`, with an explicit `MidpointRounding` |
| Culture-sensitive `Parse`/`ToString` | `1,5` parses as 15 in one locale and 1.5 in another; day and month swap | `CultureInfo.InvariantCulture` for wire formats, `CurrentCulture` for display only |
| `catch (Exception) { }` or `throw ex;` | Failure invisible in logs, or a stack trace that starts at the handler | Log with the exception object, then `throw;` — never `throw ex;` |
| Shared `static` mutable state, or one `Random` instance | Test bleed between cases; duplicated or corrupt results under concurrency | Scoped services via DI; `Random.Shared` for non-crypto, `RandomNumberGenerator` for crypto |
| Captive dependency (scoped into singleton) | `ObjectDisposedException` on the second request, or cross-request data | Resolve per scope, or inject `IServiceScopeFactory` and create a scope |

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `CS8602: Dereference of a possibly null reference.` | NRT is on and the flow analysis cannot prove non-null | Fix the flow, or assert with `!` only where you can name the invariant |
| `CS8618: Non-nullable property 'X' must contain a non-null value when exiting constructor.` | A `required`/non-null member is unset on some path | `required` modifier, `= string.Empty`, or `[MemberNotNull]` on the init method |
| `CS4014: Because this call is not awaited, execution of the current method continues before the call is completed.` | A `Task` was discarded | `await` it; if intentional, assign to `_` and log failures explicitly |
| `CS1998: This async method lacks 'await' operators and will run synchronously.` | `async` with no `await` — a pointless state machine | Remove `async`, return `Task.FromResult`/`Task.CompletedTask` |
| `CS0246: The type or namespace name 'X' could not be found` | Missing `using`, missing `PackageReference`, or a TFM that lacks the type | `dotnet add package`, check the `using`, check the TFM supports it |
| `NU1101: Unable to find package X` | Wrong feed, wrong casing, or an unauthenticated private feed | `dotnet nuget list source`, check `nuget.config`, `dotnet restore -v n` |
| `System.InvalidOperationException: A second operation was started on this context instance` | Concurrent use of one `DbContext` | Scope it per request; `await` the first query before starting the second |
| `System.ObjectDisposedException: Cannot access a disposed object` | A scoped or `using`-ed service was used after its lifetime ended | Resolve inside the scope; `IDbContextFactory` for background work |
| `System.Threading.Tasks.TaskCanceledException: A task was canceled.` | Cancellation token fired, or an HTTP timeout surfaced as cancellation | Distinguish caller cancellation from timeout; check `HttpClient.Timeout` |
| `System.Text.Json.JsonException: The JSON value could not be converted to X` | Shape or casing mismatch (`PascalCase` vs `camelCase`), or an enum sent as a string | `PropertyNameCaseInsensitive`, `JsonStringEnumConverter`, explicit DTOs |

## Debugging

Attach with Visual Studio or Rider ("Attach to Process"), or VS Code's C# Dev Kit using `launch.json` with `"type": "coreclr"`, `"request": "attach"`, `"processId"`. `dotnet watch run` restarts on file save and keeps the debugger attached. For production, `dotnet-dump collect -p <pid>` then `dotnet-dump analyze <file>` gives a live heap and thread snapshot with SOS commands.

What a stack trace tells you: read from the top (throw site) to the bottom (entry point), and ignore framework frames until you find the first frame in your own assembly — that is where the bug is, not necessarily where the exception surfaced. `InnerException` chains carry the real cause; `AggregateException` from `Task.Wait` buries it one level deeper. In async code the physical stack is often useless because continuations run on a different thread, so trust the logical frames the exception carries, which appear inside `MoveNext`.

```bash
dotnet-dump collect -p <pid>                       # full dump of a hung or crashing process
dotnet-dump analyze core_dump                      # then: clrstack, dumpheap -stat, syncblk, dumpasync
dotnet-stack report -p <pid>                       # every managed thread's stack, no dump needed
dotnet-counters monitor -p <pid> --counters System.Runtime,Microsoft.AspNetCore.Hosting
dotnet-trace collect -p <pid> --profile cpu-sampling   # open the .nettrace in PerfView or VS
dotnet-gcdump collect -p <pid>                     # heap by type; diff two of them for a leak
dotnet build -warnaserror -p:AnalysisLevel=latest-recommended   # many "runtime" bugs are analyzer hits
```

Three tells that identify the usual culprit:

1. The top frames are `TaskAwaiter.ThrowForNonSuccess` / `AsyncMethodBuilderCore` / `MoveNext` — the exception is inside an `async` method and the visible frame is not the origin; look for the deepest `MoveNext` in your assembly and suspect an unawaited task upstream.
2. The stack bottoms out in `Monitor.Wait` / `ManualResetEventSlim.Wait` / `ThreadPoolWorkQueue` with no frames in your code — a sync-over-async block or thread-pool starvation, not a logic bug.
3. Frames alternate between your `foreach`/`ToList` and `Microsoft.EntityFrameworkCore.Query.*` dozens of times — N+1 lazy loading; the fix is a projection or `.Include`, not a faster loop.

SOS commands worth knowing: `clrstack -a`, `dumpheap -stat` (first thing to run for a leak), `dumpasync`, `syncblk` (the answer to "why is it hung"), `gcroot <addr>`.

## Testing and CI

`dotnet test` fronts two different platforms. VSTest is the long-standing one; Microsoft.Testing.Platform is the newer, AOT-friendly runner that xUnit v3 and newer MSTest support. They are not interchangeable — a repo using one does not get the other's flags.

```bash
dotnet test -c Release --logger "trx;LogFileName=results.trx"
dotnet test -c Release --collect:"XPlat Code Coverage" --results-directory ./TestResults
dotnet test --filter "Category=Unit&FullyQualifiedName!~Slow"
dotnet test --blame-hang --blame-hang-timeout 5m
```

A CI job that matches the local loop:

```yaml
name: build
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-dotnet@v4
        with:
          global-json-file: global.json
      - run: dotnet restore --locked-mode
      - run: dotnet build -c Release --no-restore -warnaserror
      - run: dotnet format --verify-no-changes --no-restore
      - run: dotnet test -c Release --no-build --logger "trx;LogFileName=results.trx"
      - run: dotnet list package --vulnerable --include-transitive
```

`dotnet restore --locked-mode` is the point of committing `packages.lock.json` (`<RestorePackagesWithLockFile>true</RestorePackagesWithLockFile>`): it fails the build instead of silently resolving a different transitive graph than the developer had. Integration tests that need a database use `WebApplicationFactory<TEntryPoint>` plus a container or SQLite in-memory, never a shared staging server — a test depending on external state fails on someone else's branch.

## Performance

Cost usually sits in four places: allocations driving gen-0 GC (LINQ closures, boxing, string concatenation), synchronous I/O blocking thread-pool threads and capping throughput, database round-trips (N+1, over-fetching full entities), and JSON serialisation of large object graphs. Measure before touching any of it: `dotnet-counters monitor` for CPU, GC heap, gen-0 rate and thread-pool queue length, then `dotnet-trace --profile cpu-sampling` for the hot path, then BenchmarkDotNet for a micro-decision.

```csharp
[MemoryDiagnoser]
public class ConcatBench
{
    private readonly string[] _parts = Enumerable.Range(0, 32).Select(i => i.ToString()).ToArray();

    [Benchmark(Baseline = true)]
    public string Concat() { var s = ""; foreach (var p in _parts) s += p; return s; }

    [Benchmark]
    public string Builder()
    {
        var sb = new StringBuilder();
        foreach (var p in _parts) sb.Append(p);
        return sb.ToString();
    }
}
```

`[MemoryDiagnoser]` is the attribute people skip and then argue about GC without data.

Wins in the order they usually pay:

1. Remove sync-over-async and blocking calls. Removing blocking waits can improve web throughput substantially in some workloads; quantify the effect under representative load rather than expecting a fixed multiplier.
2. Kill N+1 queries: project with `.Select(...)` into a DTO, add `.AsNoTracking()` to read paths, and confirm with EF logging that you issue one query.
3. Materialise once — `.ToList()` at the boundary instead of re-enumerating a deferred query.
4. Reduce allocations in hot loops: `StringBuilder` or `string.Create` over `+=`, `Span<char>` for parsing, `ArrayPool<T>`/`ObjectPool<T>` for large transient buffers, `FrozenDictionary` for read-mostly lookups.
5. Cache with `IMemoryCache` or `HybridCache` for expensive pure results, with an explicit size limit and expiry — an unbounded cache is a memory leak with better PR.
6. Turn on Server GC (`<ServerGarbageCollection>true</ServerGarbageCollection>`) and set a container-aware heap limit (`DOTNET_GCHeapHardLimitPercent`) for multi-core services; keep Workstation GC for desktop.
7. Stream instead of buffer: `IAsyncEnumerable<T>`, `JsonSerializer.DeserializeAsyncEnumerable`, response compression for large JSON.
8. Only then micro-optimise, and only with a BenchmarkDotNet harness you keep in the repo.

The optimisation that is a waste of time: hand-converting `List<T>` to arrays, swapping `foreach` for indexed `for`, or pooling small short-lived objects "to reduce GC". Short-lived small allocations die in gen 0 and cost a pointer bump; the measurement noise from these rewrites exceeds the gain, and the pooled version usually introduces a lifetime bug that costs more than the microseconds it saved.

## Security

- **Insecure deserialisation.** `BinaryFormatter` (removed or blocked on modern .NET) and Newtonsoft's `TypeNameHandling.All`/`Auto` let an attacker name the type to instantiate, which is remote code execution. Fix: `System.Text.Json` with concrete DTOs; if you must accept polymorphic payloads, use an explicit allow-list discriminator, never `TypeNameHandling`.
- **SQL injection through string building.** `FromSqlRaw($"... {userInput}")` and `new SqlCommand("... '" + name + "'")` are injectable. Fix: parameterise (`FromSql` with an interpolated `FormattableString`, `SqlParameter`, or LINQ), and treat raw SQL as code that needs review.
- **Path traversal.** `Path.Combine(root, userInput)` returns the user input unchanged when it is rooted, so `../../etc/passwd` and `/etc/passwd` both escape. Fix: `Path.GetFullPath`, then verify the result starts with the canonical root plus a separator.
- **Missing or misordered authorization middleware.** In an explicitly ordered pipeline, authorization must run before endpoint execution and authentication before authorization. Merely mapping controllers is not the authorization step, and endpoint protection also depends on endpoint metadata and policies. Fix: a fallback policy requiring authenticated users, `[Authorize]` where appropriate, and `[AllowAnonymous]` as an explicit exception.
- **Over-posting / mass assignment.** Binding a request body straight to an EF entity lets a caller set `IsAdmin` or `OwnerId`. Fix: separate request DTOs, and map only the fields you intend to accept.
- **Weak randomness for tokens, reset links and nonces.** `new Random()` and `Guid.NewGuid()` are not cryptographic. Fix: `RandomNumberGenerator.GetBytes(32)`, `RandomNumberGenerator.GetHexString`, and `CryptographicOperations.FixedTimeEquals` for comparisons.
- **Secrets in `appsettings.json` or source.** Connection strings and API keys committed to git survive in history forever. Fix: `dotnet user-secrets` locally, environment variables or a managed identity/vault in deployment, and `dotnet list package --vulnerable` plus secret scanning in CI.
- **Unsafe XML parser configuration.** Current .NET XML reader defaults prohibit DTD processing and modern framework defaults avoid resolving external resources; do not describe ordinary default `XmlReaderSettings` as XXE-vulnerable. Risk returns if code opts into DTD parsing or supplies an unsafe resolver. For untrusted XML, use an explicitly configured `XmlReader` with `DtdProcessing = Prohibit`, `XmlResolver = null`, and a document-size limit; review legacy or custom readers separately.

## Review checklist

1. Does the diff build with `-warnaserror` and zero new analyzer hits, with NRT enabled?
2. Any `.Result`, `.Wait()`, `.GetAwaiter().GetResult()`, `async void`, or discarded `Task`?
3. Is every `IDisposable`/`IAsyncDisposable` in `using`/`await using`, and every created `HttpClient` from the factory?
4. Is `DbContext` scoped to one unit of work, and is no scoped service captured by a singleton or background task?
5. Are money, time and identifiers typed correctly (`decimal`, `DateTimeOffset`/`TimeProvider`, `long`)?
6. Is every `Parse`/`ToString`/`StringComparison` explicit about culture and comparison kind?
7. Are deferred LINQ queries materialised before reuse, and is there no query inside a loop?
8. Does every `catch` log the exception object and rethrow with `throw;` — or justify swallowing it?
9. Is there new mutable `static` state, or a `lock` on `this`/`typeof`/a string?
10. Is a `CancellationToken` accepted and forwarded on every new async boundary?
11. Are new endpoints covered by an authorization policy, with a DTO rather than an entity bound to the request?
12. Is `dotnet list package --vulnerable --include-transitive` clean for the packages this diff adds?
13. Does the targeted TFM actually contain the API the diff calls, and does every `#if` branch compile for each TFM in a multi-targeted library?
14. If `PublishAot` or `PublishTrimmed` is on, do the new reflection, serialisation and dynamic-load paths survive it? Build the publish shape in CI, not just `dotnet build`.

## Primary sources and version checks

The release and language-version statements here were checked against the official sources below on 2026-12-21. Tool recommendations are workflow choices, not normative language requirements; confirm their current CLI options and supported compiler/runtime matrix against the versions pinned by the project. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee or security behaviour, check the exact version used by the target project and record it in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [C# documentation](https://learn.microsoft.com/en-us/dotnet/csharp/)
- [.NET releases and support policy](https://learn.microsoft.com/en-us/dotnet/core/releases-and-support)
- [C# language versioning](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/language-versioning)
- [.NET runtime and SDK versioning](https://learn.microsoft.com/en-us/dotnet/core/versions/)
- [Garbage collection fundamentals](https://learn.microsoft.com/en-us/dotnet/standard/garbage-collection/fundamentals)
- [Native AOT deployment](https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/)
- [Diagnostics tooling overview](https://learn.microsoft.com/en-us/dotnet/core/diagnostics/)
- [.NET runtime release notes](https://github.com/dotnet/runtime/releases)
