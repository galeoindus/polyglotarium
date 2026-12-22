# C# / .NET

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Static, nominally typed, class-based OO with functional features; classes, structs, records, interfaces with default members, generics reified at runtime, nullable reference types as opt-in flow analysis |
| Runtime or VM | CoreCLR is the main managed runtime; Mono (legacy, WebAssembly), NativeAOT (no JIT, precompiled native image). As checked on 2026-12-21, .NET 11 is GA and C# 15 is its default language version |
| Target frameworks | `net10.0` is the in-support LTS and `net11.0` the current standard-term release; `net8.0` and `net9.0` ended support on 10 November 2026 — `netstandard2.0`/`netstandard2.1` for library reach, `net48` for .NET Framework |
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

**Target framework moniker (TFM)** — what your code compiles against. `net10.0` and `net11.0` are the current line; `net8.0` and `net9.0` both reached end of support on 10 November 2026, so a new project should not target them. Platform variants narrow the API surface and pull in workloads: `net10.0-windows`, `net10.0-android`, `net10.0-ios`, `net10.0-maccatalyst`, `net10.0-browser` (WebAssembly). `net48` is .NET Framework 4.8 — Windows-only, closed source, serviced with the OS. `netstandard2.0` and `netstandard2.1` are not runtimes; they are API contracts a library targets so several runtimes can consume it, and `netstandard2.0` is the floor if .NET Framework matters.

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

The rest of the CLI surface you actually use:

```bash
dotnet new list                                   # installed templates, short names
dotnet new globaljson --sdk-version 11.0.100 --roll-forward latestPatch
dotnet new buildprops && dotnet new packagesprops && dotnet new tool-manifest
dotnet workload list && dotnet workload restore
dotnet tool restore                               # from .config/dotnet-tools.json — commit it
dotnet nuget locals all --clear                   # the fix for a corrupt package cache
dotnet package search Serilog --take 5            # .NET 9+ CLI search, no browser
dotnet package list --include-transitive --vulnerable
dotnet sdk check                                  # which installed bands are out of support
```

Commit `.config/dotnet-tools.json` instead of installing tools globally on each agent: it pins `dotnet-ef` the way `global.json` pins the SDK, and `dotnet tool restore` is one CI line. `dotnet sdk check` is the command people forget — it lists each SDK and runtime band with its support end date, which answers "why are we still on a version that stopped getting patches".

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

**Collections, and what each one costs.** `List<T>` for a growable array, `Dictionary<TKey,TValue>` for lookup, `ImmutableArray<T>` when a snapshot must not change under a reader, `FrozenDictionary<K,V>` for read-mostly data built once, `ConcurrentDictionary<K,V>` for shared mutable state, `PriorityQueue<TElement,TPriority>` for schedulers. `Collection<T>` and `ReadOnlyCollection<T>` add a wrapper and rarely earn it; expose `IReadOnlyList<T>` over a private `List<T>`. `Count` is O(1) on the concrete types and O(n) on `IEnumerable<T>`, which re-enumerates.

**Parameter passing.** `ref`, `out`, `in` (read-only reference, avoids a copy for large structs), `ref readonly` returns, and `scoped` (C# 11) to stop a `ref struct` escaping. Static abstract interface members then enable generic maths that compiles once per type and inlines:

```csharp
public static T Sum<T>(ReadOnlySpan<T> values) where T : INumber<T>
{
    T total = T.Zero;
    foreach (var v in values) total += v;
    return total;
}
```

**Exceptions, `Result`, and when to throw.** Throw for programmer error and unrecoverable state; return a result type for expected failures. .NET has no built-in `Result<T>`, so pick one convention per layer. `Exception.StackTrace` is null until thrown, so log the object, not `ex.Message`.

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

A minimal API endpoint with typed results, validation and a `CancellationToken`:

```csharp
using System.ComponentModel.DataAnnotations;
using Microsoft.AspNetCore.Http.HttpResults;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddProblemDetails();
builder.Services.AddSingleton(TimeProvider.System);
var app = builder.Build();
app.UseExceptionHandler();

app.MapPost("/orders", async Task<Results<Created<OrderDto>, ValidationProblem>> (
    CreateOrderRequest req, IOrderStore store, TimeProvider clock, CancellationToken ct) =>
{
    var errors = new Dictionary<string, string[]>();
    if (req.Amount <= 0) errors["amount"] = ["must be positive"];
    if (string.IsNullOrWhiteSpace(req.Region)) errors["region"] = ["required"];
    if (errors.Count > 0) return TypedResults.ValidationProblem(errors);

    var order = await store.CreateAsync(req, clock.GetUtcNow(), ct);
    return TypedResults.Created($"/orders/{order.Id}", order);
});
app.Run();

public sealed record CreateOrderRequest(
    [property: Range(0.01, 1_000_000)] decimal Amount,
    [property: Required, MaxLength(8)] string Region);

public sealed record OrderDto(string Id, decimal Amount, string Region, DateTimeOffset Placed);
```

`TypedResults` rather than `Results` gives the handler a concrete return type: testable without an HTTP client, and OpenAPI infers the shape. `AddProblemDetails()` with `UseExceptionHandler()` turns an unhandled exception into an RFC 9457 body rather than a bare 500. Under AOT or trimming, serialisation must be source-generated — `[JsonSerializable(typeof(OrderDto))]` on a `partial class ApiJson : JsonSerializerContext`, inserted into `TypeInfoResolverChain`. Skip it and there is no compile error: trimming drops the reflection metadata, the app starts, and the first serialisation throws `NotSupportedException: Metadata for type 'OrderDto' was not provided`.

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
| `IOptions<T>` captured in a field | A config reload never reaches the service; tests cannot override it | `IOptionsMonitor<T>` for reloadable settings |
| `static JsonSerializerOptions` mutated after first use | `InvalidOperationException: ... instance is already frozen` | Configure once at construction; never touch `.Converters` after |
| Unbounded `IMemoryCache` used as a cache | Working set climbs for hours, then an OOM kill with a flat managed heap | `SetSizeLimit` plus per-entry `Size`, or `HybridCache` with a policy |
| Culture-sensitive `StartsWith()`/`ToUpper()` on identifiers | Turkish `i`/`İ` casing bug, or a prefix match that differs per locale | `StringComparison.OrdinalIgnoreCase` for identifiers, `CurrentCulture` for display |
| `record` used as a mutable aggregate | `with` copies diverge silently and equality shifts under you | Records for immutable data; classes with explicit mutation for aggregates |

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

### A worked session: memory climbing in a container

Symptom: the pod is OOM-killed every few hours and the logs say nothing.

```bash
dotnet-counters monitor -p 4711 --counters System.Runtime,Microsoft.AspNetCore.Hosting
#   cpu-usage 12%  working-set 1.4 GB  gc-heap-size 82 MB  gen-0-gc-count rising
```

A managed heap flat at 82 MB while the working set climbs means the growth is not managed objects. That comparison alone saves an hour: it rules out an object cache and points at native memory — connection pools, sockets, TLS buffers. Two branches:

```bash
dotnet-dump collect -p 4711 -o live.dmp && dotnet-dump analyze live.dmp
#   > dumpheap -stat     # confirm no managed type is growing
#   > dumpasync          # tasks parked, and on what
#   > syncblk            # threads blocked rather than leaking
dotnet-gcdump collect -p 4711 -o a.gcdump     # then again ten minutes later
dotnet-gcdump report a.gcdump > a.txt && dotnet-gcdump report b.gcdump > b.txt
diff a.txt b.txt | head -40                   # the type that grew, if managed
```

If `dumpheap -stat` shows a growing managed type it is a cache or an event subscription; `gcroot <addr>` prints the retention chain, usually `static field -> ConcurrentDictionary -> your key`. If nothing managed grows, count connections: `dotnet-counters monitor -p 4711 --counters Microsoft.Data.SqlClient.EventSource` shows pool sizes, and an unbounded pool is a `SqlConnection` opened outside a `using`. Sockets are the other usual suspect — a `new HttpClient()` per call leaves `TIME_WAIT` sockets behind. The fix is structural (bounded cache, factory-managed handler chain, a dashboard on `process_working_set_bytes`), not a bigger memory limit.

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
| `CS1996: Cannot await in the body of a lock statement` | `lock` compiles to `Monitor`, which is thread-affine and cannot be held across an await | `SemaphoreSlim.WaitAsync` with `try`/`finally` `Release` |
| `NETSDK1147: ... the following workloads must be installed` | A platform TFM (`net10.0-android`, `-ios`) with no workload | `dotnet workload restore`, and pin the SDK band |
| `NU1605: Detected package downgrade` | A direct `PackageReference` is older than a dependency requires | Bump the direct reference, or set the version centrally |
| `InvalidOperationException: Unable to resolve service for type 'X' while attempting to activate 'Y'` | Never registered, or registered in a different container | Register it, and set `ValidateOnBuild = true` so this fails at startup |
| `System.TypeInitializationException` | A `static` field initialiser threw; the cause is `InnerException` | Read `InnerException`, move the work out of the initialiser |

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

Before and after on the allocation pattern every parser has: `Split` plus substrings versus one span pass.

```csharp
// before: 4 allocations per line — the Split array, the substrings, the parsed strings
public static (string Host, int Port) Parse(string line)
{
    var parts = line.Split(':');
    return (parts[0], int.Parse(parts[1]));
}

// after: no intermediate allocation, and explicit about what it rejects
public static (string Host, int Port) Parse(ReadOnlySpan<char> line)
{
    var colon = line.LastIndexOf(':');
    if (colon <= 0 || colon == line.Length - 1)
        throw new FormatException($"expected host:port, got '{line}'");

    var portSpan = line[(colon + 1)..];
    if (!int.TryParse(portSpan, out var port) || port is < 1 or > 65535)
        throw new FormatException($"bad port '{portSpan}'");

    return (line[..colon].ToString(), port);
}
```

A million lines is a million fewer `string` objects and one gen-0 collection instead of a dozen. The final `ToString()` is deliberate: the host escapes as a `string` because something stores it, so the allocation happens once rather than four times. Judge it with `[MemoryDiagnoser]` — `Allocated` is the number that moves, not the nanoseconds.

The optimisation that is a waste of time: hand-converting `List<T>` to arrays, swapping `foreach` for indexed `for`, or pooling small short-lived objects "to reduce GC". Short-lived small allocations die in gen 0 and cost a pointer bump; the measurement noise from these rewrites exceeds the gain, and the pooled version usually introduces a lifetime bug that costs more than the microseconds it saved.

## Dependency injection and lifetimes

Three lifetimes, one rule: a service must never capture a service that will be disposed before it.

| Lifetime | Registration | One instance per | Disposed by |
|---|---|---|---|
| Singleton | `AddSingleton<T>()` | process | the host, at shutdown |
| Scoped | `AddScoped<T>()` | HTTP request or explicit `CreateScope()` | the scope, when it ends |
| Transient | `AddTransient<T>()` | each resolution | the scope that resolved it |

`DbContext` and anything holding request state are scoped; stateless collaborators, caches and `IOptions` wrappers are singleton; `HttpClient` is never a singleton you `new` and never a transient you construct per call — `AddHttpClient<TClient>()` gives a typed client over a pooled handler.

The classic defect is a singleton taking a scoped dependency. In Development the host validates scopes and you get `System.InvalidOperationException: Cannot consume scoped service 'MyApp.Infrastructure.AppDbContext' from singleton 'MyApp.Api.OutboxWorker'.` In Production `ValidateScopes` defaults to `false`, so the graph resolves and the root provider hands out an instance that lives for the process: cross-request state, a `DbContext` shared by concurrent requests, and `A second operation was started on this context instance` under load. Set it explicitly rather than trusting the environment default:

```csharp
builder.Host.UseDefaultServiceProvider(o =>
{
    o.ValidateScopes = true;    // default true only in Development
    o.ValidateOnBuild = true;   // every registered graph constructible at startup
});

builder.Services.AddSingleton(TimeProvider.System);
builder.Services.AddScoped<IOrderStore, EfOrderStore>();
builder.Services.AddHttpClient<IRatesClient, RatesClient>(c =>
{
    c.BaseAddress = new Uri("https://rates.example.invalid/");
    c.Timeout = TimeSpan.FromSeconds(5);
});
builder.Services.AddOptions<PaymentOptions>()
    .Bind(builder.Configuration.GetSection("Payments"))
    .ValidateDataAnnotations()
    .ValidateOnStart();
```

Background work runs outside any request scope, so it creates one through `IServiceScopeFactory`: `await using var scope = scopes.CreateAsyncScope();` then `scope.ServiceProvider.GetRequiredService<IOrderStore>()` per iteration. `CreateAsyncScope` matters — a scope holding an `IAsyncDisposable` throws `InvalidOperationException: 'X' type only implements IAsyncDisposable` when disposed synchronously. Never put a `using` on a service you resolved from the container; the container owns it. Keyed registrations (since .NET 8) cover two implementations of one interface without a factory: `AddKeyedScoped<IStore, PostgresStore>("pg")` with `[FromKeyedServices("pg")]` on the parameter.

## Concurrency and parallelism

The thread pool is shared, and its scheduling assumes work items finish quickly. Nearly everything that degrades at scale in an ASP.NET Core service degrades by occupying a pool thread while waiting for something else.

- `lock` (which is `Monitor`) for short CPU-only critical sections over a `private readonly object _gate = new();`. Never lock on `this`, a `Type` or a `string` — those are reachable from outside and a foreign lock can deadlock you. `await` inside `lock` is `CS1996`: the compiler stopping you from releasing a thread-affine lock on another thread.
- `SemaphoreSlim(1, 1)` with `await WaitAsync()` and `Release()` in `finally` for the async equivalent. It is not reentrant, so a helper re-entering the same semaphore inside the critical section deadlocks.
- `Interlocked.Increment`/`Add`/`CompareExchange` for counters and single-word state; `Volatile.Read`/`Write` for a flag. A compound read-modify-write is never atomic, and `long`/`double` are not guaranteed atomic on every platform.
- `Channel<T>` for producer/consumer. `Channel.CreateBounded<T>(new BoundedChannelOptions(512) { FullMode = BoundedChannelFullMode.Wait })` gives backpressure; an unbounded channel is a memory leak with a queue API.
- `Parallel.ForEachAsync(items, new ParallelOptions { MaxDegreeOfParallelism = 8 }, body)` for bounded parallel I/O. `Task.WhenAll` over ten thousand tasks is not parallelism, it is ten thousand continuations queued at once.
- `await Task.WhenAll(...)` rethrows the first exception, not an `AggregateException`; the rest are only reachable through the task objects.
- `Task.Run` inside a request handler moves work to another pool thread and buys nothing. `ThreadPool.SetMinThreads` is a plaster over blocking calls that hides starvation until the next spike.

```csharp
using System.Threading.Channels;

var channel = Channel.CreateBounded<Work>(new BoundedChannelOptions(512)
{
    FullMode = BoundedChannelFullMode.Wait,
});

var producers = Enumerable.Range(0, 2).Select(p => Task.Run(async () =>
{
    for (var i = 0; i < 5_000; i++)
        await channel.Writer.WriteAsync(new Work(p, i));
}));

var consumers = Enumerable.Range(0, 4).Select(_ => Task.Run(async () =>
{
    await foreach (var item in channel.Reader.ReadAllAsync())
        Process(item);
}));

await Task.WhenAll(producers);
channel.Writer.Complete();
await Task.WhenAll(consumers);

static void Process(Work w) => Thread.SpinWait(10);
record struct Work(int Producer, int Index);
```

`ConcurrentDictionary.GetOrAdd` runs the factory more than once under contention — documented, not a bug. If the factory has side effects (an insert, a charge, an HTTP call), use `Lazy<T>` values with `LazyThreadSafetyMode.ExecutionAndPublication`. The dictionary also does not make your values thread-safe: an atomic map of mutable `List<T>` is still a data race.

## Data access with EF Core

`DbContext` is three things at once — a unit of work, an identity map and a change tracker. It is not thread-safe, it is not a connection, and its lifetime should be one request or one explicit unit of work.

1. **Project.** `Select(o => new OrderDto(...))` issues one statement with the columns you need. `Include` then mapping in memory fetches every column of every table and produces a cartesian explosion across two or more collections.
2. **`AsNoTracking()` on read paths.** Tracking exists so `SaveChanges` can diff; a read-only query that tracks allocates a snapshot per entity.
3. **`AsSplitQuery()` when including two or more collections**, trading one wide join for a few narrow queries. Measure both — the answer depends on row counts.
4. **Never let `IQueryable<T>` escape the data layer.** A caller adding `.Where` composes onto a query you thought was bounded, and the SQL you reviewed is not the SQL that runs.
5. **`ExecuteUpdateAsync`/`ExecuteDeleteAsync` for bulk writes** — one statement, bypassing the tracker, so entities already loaded will not reflect the change.
6. **Migrations are a deployment step.** `Database.Migrate()` at boot races when two replicas start together and needs DDL rights the app should not hold. Generate an idempotent script in the pipeline and run it as a job.

```csharp
public sealed class EfOrderStore(AppDbContext db) : IOrderStore
{
    public async Task<IReadOnlyList<OrderDto>> RecentAsync(string region, int take, CancellationToken ct) =>
        await db.Orders
            .AsNoTracking()
            .Where(o => o.Region == region)
            .OrderByDescending(o => o.Placed)
            .Take(take)
            .Select(o => new OrderDto(o.Id, o.Amount, o.Region, o.Placed))
            .ToListAsync(ct);

    public async Task<OrderDto> CreateAsync(CreateOrderRequest req, DateTimeOffset now, CancellationToken ct)
    {
        var order = new Order { Id = Guid.NewGuid(), Amount = req.Amount, Region = req.Region, Placed = now };
        db.Orders.Add(order);
        await db.SaveChangesAsync(ct);
        return new OrderDto(order.Id.ToString("n"), order.Amount, order.Region, order.Placed);
    }
}
```

Optimistic concurrency needs a token the database maintains: `[Timestamp] public byte[] RowVersion { get; set; } = [];` maps to `rowversion` on SQL Server, while PostgreSQL uses `modelBuilder.Entity<Order>().UseXminAsConcurrencyToken()`. A conflict surfaces as `DbUpdateConcurrencyException`, whose `Entries` names the losing row — return 409 rather than retrying blindly.

```bash
dotnet ef migrations add AddOrderRowVersion -p src/MyApp.Infrastructure -s src/MyApp.Api
dotnet ef migrations script --idempotent -p src/MyApp.Infrastructure -s src/MyApp.Api -o artifacts/migrate.sql
dotnet ef migrations has-pending-model-changes -p src/MyApp.Infrastructure -s src/MyApp.Api
```

`has-pending-model-changes` (EF Core 8+) is the CI gate for a model edited without a migration; without it the failure arrives as a runtime `InvalidOperationException: The model backing the context has changed`, or a silently missing column. Log SQL while diagnosing, never permanently: `LogTo(Console.WriteLine)` with `EnableSensitiveDataLogging()` belongs in Development only, because parameters are frequently personal data.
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
