# C# / .NET

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Static, nominally typed, class-based OO with functional features; classes, structs, records, generics, nullable reference types |
| Runtime or VM | .NET 11 is GA as checked on 2026-12-21; C# 15 is its default language version; CoreCLR is the principal managed runtime, with other runtimes/AOT options for supported targets |
| Package and build tool | NuGet + MSBuild, driven by the `dotnet` CLI |
| Test runner | xUnit, NUnit or MSTest through `dotnet test` (VSTest or Microsoft.Testing.Platform) |
| Linter | Roslyn analyzers — CAxxxx built in, plus StyleCop/IDExxxx; surfaced by `dotnet build` and `dotnet format analyzers` |
| Formatter | `dotnet format` (whitespace, style, analyzer fixes) |
| Debugger | Visual Studio, VS Code C# Dev Kit, Rider, `netcoredbg`; `dotnet-dump` for post-mortem |
| Profiler | `dotnet-counters`, `dotnet-trace`, `dotnet-gcdump`; BenchmarkDotNet for micro-benchmarks |

## Snapshot

C# is statically and nominally typed, and CLR generics retain runtime type information; value-type and reference-type generic instantiations have distinct runtime behavior. The runtime uses a generational garbage collector, but storage location is contextual: a value-type field can be stored inline within its containing object or array, a local may be kept in registers or on the stack, and boxing can place a value inside an object on the managed heap. Do not treat “struct lives inline” as a universal storage guarantee. `Task` and `async`/`await` provide asynchronous control flow. Historically the compiler lowered async methods to state machines and continuations were scheduled through awaiters, synchronization contexts or task schedulers. .NET 11 introduces Runtime Async as a preview feature; .NET 11 runtime/base libraries are built with it enabled, while project opt-in/out and target-framework settings can change the generated execution model. Do not infer that every project targeting an earlier framework uses Runtime Async. An async method does not imply that I/O occupies a thread-pool thread for its entire wait. Blocking thread-pool threads can still reduce throughput or cause starvation. `dotnet build`, `dotnet run` and `dotnet publish` are standard SDK workflows; publish output varies by framework-dependent, self-contained, single-file and NativeAOT options. As checked on 2026-12-21, .NET 11 is GA and C# 15 is the default language version for `net11.0`; .NET 10 remains the LTS release while .NET 11 is STS.

## Project structure

```
MyApp.sln                      solution; groups projects, holds build configurations
global.json                    pins the SDK feature band so CI and laptops agree
Directory.Build.props          settings inherited by every project (TFM, NRT, warnings)
Directory.Packages.props       central package versions (CPM), referenced without versions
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

Beginners put business logic in controllers or minimal-API handlers instead of the domain project, so it becomes untestable without a host. They register a `DbContext` as a singleton, or inject a scoped service into a hosted background service, and then chase "A second operation was started on this context" for a day. They also commit `bin/` and `obj/`, which turns every merge into a binary conflict and hides a broken restore.

## Toolchain

```bash
# create
dotnet --list-sdks
dotnet new sln -n MyApp
dotnet new classlib -n MyApp.Domain -o src/MyApp.Domain
dotnet new webapi   -n MyApp.Api    -o src/MyApp.Api
dotnet new xunit    -n MyApp.UnitTests -o tests/MyApp.UnitTests
dotnet sln add src/MyApp.Api/MyApp.Api.csproj tests/MyApp.UnitTests/MyApp.UnitTests.csproj
dotnet new editorconfig
dotnet new gitignore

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

# lint / format / type-check (the compiler is the type checker)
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
dotnet ef migrations add Initial -p src/MyApp.Infrastructure -s src/MyApp.Api
dotnet ef database update -p src/MyApp.Infrastructure -s src/MyApp.Api

# debug / diagnose
dotnet tool install -g dotnet-counters dotnet-trace dotnet-dump dotnet-gcdump dotnet-stack
dotnet-counters monitor -p <pid> --counters System.Runtime,Microsoft.AspNetCore.Hosting
dotnet-trace collect -p <pid> --profile cpu-sampling
dotnet-dump collect -p <pid>
dotnet build-server shutdown
dotnet nuget locals all --clear
```

## Idioms that matter

- Put `<Nullable>enable</Nullable>`, `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>`, `<AnalysisLevel>latest-recommended</AnalysisLevel>` and `<ImplicitUsings>enable</ImplicitUsings>` in `Directory.Build.props` once. Per-project settings drift; a props file makes the guarantee uniform and reviewable in one diff.
- `async`/`await` all the way down, and never `.Result`, `.Wait()` or `.GetAwaiter().GetResult()`. Sync-over-async blocks a thread-pool thread that the continuation also needs, which is a deadlock under a synchronization context and starvation under load. In reusable library code, use `ConfigureAwait(false)` on awaits whose continuations do not need the caller's context; UI code that updates UI state generally needs the captured context. Do not apply it mechanically when a custom context or scheduler is part of the contract.
- `record` and `record struct` for data, `init` setters for immutable construction, `required` members instead of a constructor with eight positional parameters. You get value equality, `with` expressions and a readable `ToString` for free.
- `decimal` for money, `double` for measurement, `long` for identifiers, `DateTimeOffset` for instants and `DateOnly`/`TimeOnly` for calendar concepts. Each choice removes a defect class rather than a line of code.
- `ArgumentNullException.ThrowIfNull(x)` and `ArgumentException.ThrowIfNullOrWhiteSpace(s)` at public boundaries, then trust non-null inside. Validation at the edge means the interior does not need defensive checks everywhere.
- Prefer pattern matching — `switch` expressions, `is not null`, property and list patterns — over casts and chained `if (x is T)`. The compiler checks exhaustiveness on switch expressions over closed hierarchies.
- LINQ is deferred and re-executed on every enumeration. Call `.ToList()`/`.ToArray()` at the point you cross a boundary (a return, a loop, a second use) and you stop double querying and double materialising.
- `Span<T>`/`Memory<T>`/`ReadOnlySpan<char>` for parsing and slicing without allocation; `stackalloc` for small, bounded buffers. They are `ref struct`s, so they cannot be stored in ordinary class/struct fields or boxed. Since C# 13 they may be used as locals in async methods, but cannot be accessed across an `await` boundary; verify the project language version.
- `using` declarations for `IDisposable`, `await using` for `IAsyncDisposable`. Disposal must be exception-safe; a manual `try/finally` that you forget once leaks a connection for the process lifetime.
- Register `HttpClient` through `IHttpClientFactory` and use `IAsyncEnumerable<T>` for streaming responses. A `new HttpClient()` per request exhausts ephemeral ports; a buffered stream blows the memory budget on large payloads.
- Propagate a `CancellationToken` through every async signature and pass it to `Task.Delay`, EF queries and HTTP calls. Without it a cancelled request keeps burning CPU and database time after the client is gone.
- Model state transitions as a closed hierarchy (abstract record + derived records) and switch over them. Illegal states become unrepresentable instead of being caught by a runtime check you will forget.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Null dereference on a path NRT would have flagged | `NullReferenceException` with no useful frame; often from JSON or a `FirstOrDefault` | `<Nullable>enable</Nullable>`; `?.`/`??`; `[NotNullWhen(true)]` on `TryX` methods |
| Sync-over-async (`.Result`, `.Wait()`) | Hang under a sync context, or thread-pool starvation with flat CPU | `await`; if unavoidable, `Task.Run(...).GetAwaiter().GetResult()` only at a true entry point |
| `async void` | Process crash from an unobserved exception, or a test that passes before the work finishes | `async Task`; `async void` only for event handlers, and wrap the body in `try/catch` |
| Unawaited `Task` (CS4014 suppressed) | Work silently dropped on shutdown; exception never logged | `await`, or `_ = Task.Run(...)` with explicit error logging and lifetime tracking |
| `DbContext` captured across threads or resolved from the root provider | `InvalidOperationException: A second operation was started on this context instance` | Scoped `DbContext`, one unit of work per request; `IDbContextFactory<T>` for background work |
| `IDisposable` not disposed | Socket/handle growth, connection-pool exhaustion under load | `using`/`await using`; analyzers CA2000 and IDE0063 |
| LINQ query re-enumerated or N+1 in EF | Same query twice in logs; request time scales with row count | Materialise once; `.Include`/projection; check with `LogTo(Console.WriteLine)` |
| `new HttpClient()` per call | `SocketException: Only one usage of each socket address is normally permitted` | `IHttpClientFactory` or a single static `HttpClient` |
| `DateTime.Now` / `DateTime` for instants | Timezone bugs that appear only in another region; flaky date tests | `DateTimeOffset.UtcNow`; inject `TimeProvider` and use `TimeProvider.System` |
| `double` for money | Cents drift, failed reconciliation, `0.1 + 0.2 != 0.3` | `decimal`, with an explicit `MidpointRounding` |
| Mutating a collection inside `foreach` | `InvalidOperationException: Collection was modified` | Iterate a snapshot (`ToList()`) or collect then remove |
| Culture-sensitive `Parse`/`ToString` | `1,5` parses as 15 in one locale, 1.5 in another; dates silently swap | `CultureInfo.InvariantCulture` for wire/format, `CurrentCulture` for display only |
| `catch (Exception) { }` or `throw ex;` | Failure invisible in logs, or a stack trace that starts at the handler | Log with the exception object, then `throw;` — never `throw ex;` |
| Shared `static` mutable state / one `Random` instance | Test bleed between cases; duplicated or corrupt results under concurrency | Scoped services via DI; `Random.Shared` for non-crypto, `RandomNumberGenerator` for crypto |
| Struct copied by accident | Mutation has no effect, or a large struct copies on every call | Consider `readonly struct`, `in` parameters or a class based on semantics, size and measurements; no universal byte threshold applies |
| Locking on `this`, `typeof(T)` or a `string` | Deadlock or contention you cannot explain | `private readonly object _gate = new();` or the `System.Threading.Lock` type |
| `Task.Run` inside an ASP.NET request | Thread-pool hops, lost `HttpContext`, capacity collapse | Await the I/O directly; `Task.Run` is for CPU-bound work off a UI thread |

## Debugging

Attach with Visual Studio or Rider ("Attach to Process"), or VS Code's C# Dev Kit using `launch.json` with `"type": "coreclr"`, `"request": "attach"`, `"processId"`. `dotnet watch run` restarts on file save and keeps the debugger attached. For production, `dotnet-dump collect -p <pid>` and then `dotnet-dump analyze <file>` gives you a live heap and thread snapshot with SOS commands.

What a stack trace tells you: read from the top (throw site) to the bottom (entry point), and ignore framework frames until you find the first frame in your own assembly — that is where the bug is, not necessarily where the exception surfaced. `InnerException` chains carry the real cause; `AggregateException` from `Task.Wait` buries it one level deeper. In async code the physical stack is often useless because continuations run on a different thread: the logical trace is what the exception carries, so trust the frames in `MoveNext`.

```bash
dotnet-dump collect -p <pid>                       # full dump of a hung or crashing process
dotnet-dump analyze core_dump                      # then: clrstack, dumpheap -stat, pe -nested, syncblk
dotnet-stack report -p <pid>                       # every managed thread's managed stack, no dump needed
dotnet-counters monitor -p <pid> --counters System.Runtime,Microsoft.AspNetCore.Hosting
dotnet-trace collect -p <pid> --profile cpu-sampling   # open the .nettrace in PerfView or VS
dotnet-gcdump collect -p <pid>                     # heap by type, diff two of them for a leak
dotnet build -warnaserror -p:AnalysisLevel=latest-recommended   # many "runtime" bugs are analyzer hits
```

Three tells that identify the usual culprit:

1. The top frames are `TaskAwaiter.ThrowForNonSuccess` / `AsyncMethodBuilderCore` / `MoveNext` — the exception is inside an `async` method and the visible frame is not the origin; look for the deepest `MoveNext` in your assembly, and suspect an unawaited task upstream.
2. The stack bottoms out in `Monitor.Wait` / `ManualResetEventSlim.Wait` / `ThreadPoolWorkQueue` with no frames in your code — a sync-over-async block, or thread-pool starvation from blocking calls, not a logic bug.
3. Frames alternate between your `foreach`/`ToList` and `Microsoft.EntityFrameworkCore.Query.*` dozens of times — N+1 lazy loading; the fix is a projection or `.Include`, not a faster loop.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `CS8602: Dereference of a possibly null reference.` | NRT is on and the flow analysis cannot prove non-null | Fix the flow, or assert with `!` only where you can name the invariant |
| `CS8618: Non-nullable property 'X' must contain a non-null value when exiting constructor.` | A `required`/non-null member is unset on some path | `required` modifier, `= string.Empty`, or `[MemberNotNull]` on the init method |
| `CS4014: Because this call is not awaited, execution of the current method continues before the call is completed.` | A `Task` was discarded | `await` it; if intentional, assign to `_` and log failures explicitly |
| `CS1998: This async method lacks 'await' operators and will run synchronously.` | `async` with no `await` — a pointless state machine | Remove `async`, return `Task.FromResult`/`Task.CompletedTask` |
| `CS0161: 'X': not all code paths return a value` | A branch falls through | Return on every path; switch expressions make this explicit |
| `CS0246: The type or namespace name 'X' could not be found` | Missing `using`, missing `PackageReference`, or wrong target framework | `dotnet add package`, check the `using`, check the TFM supports it |
| `CS0121: The call is ambiguous between the following methods` | Overload resolution cannot pick (often `null` or a lambda) | Cast the argument, or use a named/typed local |
| `NU1101: Unable to find package X` | Wrong feed, wrong casing, private feed not authenticated | `dotnet nuget list source`, check `nuget.config` credentials, `dotnet restore -v n` |
| `MSB3021: Unable to copy file ... being used by another process` | A previous run still holds the DLL | Stop the process, then `dotnet build-server shutdown` |
| `System.InvalidOperationException: A second operation was started on this context instance` | Concurrent use of one `DbContext` | Scope it per request; `await` the first query before starting the second |
| `System.ObjectDisposedException: Cannot access a disposed object` | Used a scoped/`using`-ed service after its lifetime ended | Resolve inside the scope; use `IDbContextFactory` for background work |
| `System.Threading.Tasks.TaskCanceledException: A task was canceled.` | Cancellation token fired, or an HTTP timeout surfaced as cancellation | Distinguish caller cancellation from timeout; check `HttpClient.Timeout` |
| `System.Text.Json.JsonException: The JSON value could not be converted to X` | Shape or casing mismatch (`PascalCase` vs `camelCase`), or an enum sent as a string | `JsonSerializerOptions.PropertyNameCaseInsensitive`, `JsonStringEnumConverter`, DTOs |
| `System.InvalidCastException: Unable to cast object of type 'X' to type 'Y'.` | Runtime type is not what the cast assumed (often a deserialised base type) | Pattern-match with `is T t`, and fix the serialisation contract |

## Performance

Cost usually sits in four places: allocations driving gen-0 GC (LINQ closures, boxing, string concatenation), synchronous I/O blocking thread-pool threads and capping throughput, database round-trips (N+1, over-fetching full entities), and JSON serialisation of large object graphs. Measure before you touch any of it: `dotnet-counters monitor` for CPU, GC heap, gen-0 rate and thread-pool queue length, then `dotnet-trace --profile cpu-sampling` for the hot path, then BenchmarkDotNet for a micro-decision.

Wins in the order they usually pay:

1. Remove sync-over-async and blocking calls. Removing blocking waits can improve web throughput substantially in some workloads; quantify the effect under representative load rather than expecting a fixed multiplier.
2. Kill N+1 queries: project with `.Select(...)` into a DTO, add `.AsNoTracking()` to read paths, and confirm with EF logging that you issue one query.
3. Materialise once — `.ToList()` at the boundary instead of re-enumerating a deferred query, and `Any()` instead of `Count() > 0`.
4. Reduce allocations in hot loops: `StringBuilder` or `string.Create` over `+=`, `Span<char>` for parsing, `ArrayPool<T>`/`ObjectPool<T>` for large transient buffers, `CollectionsMarshal`/`FrozenDictionary` for read-mostly lookups.
5. Cache with `IMemoryCache`/`HybridCache` for expensive pure results, with an explicit size limit and expiry — an unbounded cache is a memory leak with better PR.
6. Turn on Server GC (`<ServerGarbageCollection>true</ServerGarbageCollection>`) and set a container-aware heap limit for multi-core services; keep Workstation GC for desktop.
7. Stream instead of buffer: `IAsyncEnumerable<T>`, `JsonSerializer.DeserializeAsyncEnumerable`, response compression for large JSON.
8. Only then micro-optimise, and only with a BenchmarkDotNet harness that you keep.

The optimisation that is a waste of time: hand-converting `List<T>` to arrays, swapping `foreach` for indexed `for`, or pooling small short-lived objects "to reduce GC". Short-lived small allocations die in gen 0 and cost a pointer bump; the measurement noise from these rewrites exceeds the gain, and the pooled version usually introduces a lifetime bug that costs more than the microseconds it saved.

## Security

- **Insecure deserialisation.** `BinaryFormatter` (removed/blocked on modern .NET) and Newtonsoft's `TypeNameHandling.All`/`Auto` let an attacker name the type to instantiate, which is remote code execution. Fix: `System.Text.Json` with concrete DTOs; if you must accept polymorphic payloads, use an explicit allow-list discriminator, never `TypeNameHandling`.
- **SQL injection through string building.** `FromSqlRaw($"... {userInput}")` and `new SqlCommand("... '" + name + "'")` are injectable. Fix: parameterise (`FromSql` with an interpolated `FormattableString`, `SqlParameter`, or LINQ), and treat raw SQL as code that needs review.
- **Path traversal.** `Path.Combine(root, userInput)` returns the user input unchanged when it is rooted, so `../../etc/passwd` and `/etc/passwd` both escape. Fix: `Path.GetFullPath` then verify the result starts with the canonical root plus a separator, and reject anything else.
- **Missing or misordered authorization middleware.** In an explicitly ordered middleware pipeline, authorization must run before endpoint execution; authentication should precede authorization. Merely mapping controllers is not itself the authorization step, and endpoint protection also depends on endpoint metadata/policies. Fix: configure a fallback policy requiring authenticated users, use `[Authorize]` where appropriate, and make `[AllowAnonymous]` an explicit exception.
- **Over-posting / mass assignment.** Binding a request body straight to an EF entity lets a caller set `IsAdmin` or `OwnerId`. Fix: separate request DTOs, and map only the fields you intend to accept.
- **Weak randomness for tokens, reset links and nonces.** `new Random()` and `Guid.NewGuid()` are not cryptographic. Fix: `RandomNumberGenerator.GetBytes(32)`, `RandomNumberGenerator.GetHexString`, and `CryptographicOperations.FixedTimeEquals` for comparisons.
- **Secrets in `appsettings.json` or source.** Connection strings and API keys committed to git survive in history forever. Fix: `dotnet user-secrets` locally, environment variables or a managed identity/vault in deployment, and `dotnet list package --vulnerable` plus secret scanning in CI.
- **Unsafe XML parser configuration.** Current .NET XML reader defaults prohibit DTD processing, and modern framework defaults avoid resolving external resources; do not describe ordinary default `XmlReaderSettings` as XXE-vulnerable. Risk returns if code opts into DTD parsing or supplies an unsafe resolver. For untrusted XML, use an explicitly configured `XmlReader` with `DtdProcessing = Prohibit`, `XmlResolver = null`, and appropriate document-size limits; review any legacy/custom reader separately.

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

## Primary sources and version checks

The release/standard statements and core language/runtime semantics in this reference were checked against the official sources below on 2026-12-21. Third-party tool recommendations are workflow choices, not normative language requirements; confirm their current CLI options and supported compiler/runtime matrix against the versions pinned by the project. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record it in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [.NET 11 release overview and GA status](https://learn.microsoft.com/en-us/dotnet/core/whats-new)
- [What’s new in C# 15](https://learn.microsoft.com/en-us/dotnet/csharp/whats-new)
- [C# language versioning](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/language-versioning)
- [Runtime Async on .NET 11](https://learn.microsoft.com/en-us/dotnet/csharp/asynchronous-programming/runtime-async)
- [.NET releases and support policy](https://learn.microsoft.com/en-us/dotnet/core/releases-and-support)
