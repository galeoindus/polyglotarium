# C# / .NET

## Snapshot
Statically typed, JVM-like runtime (CLR), GC'd, reference types plus value types (`struct`), properties, LINQ, async/await with a real state machine, `decimal` for money. Nullable reference types (NRT) turn a whole class of defects into warnings — turn them on.

## Layout and commands
```
*.sln                        solution
src/App/App.csproj           project (TargetFramework, PackageReference)
tests/App.Tests/             xUnit / NUnit
bin/ obj/                    build output
Directory.Build.props        shared settings (enable NRT + warnings here)
```
```bash
dotnet restore
dotnet build -warnaserror
dotnet test --collect:"XPlat Code Coverage"
dotnet run --project src/App
dotnet format
dotnet list package --vulnerable --include-transitive
dotnet list package --outdated
dotnet trace collect -- dotnet run --project src/App     # dotnet-trace
dotnet counters monitor -p <pid>
dotnet-counters / dotnet-gcdump / dotnet-dump
```

## Idioms that matter
- `<Nullable>enable</Nullable>` and `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>` in `Directory.Build.props`, once, for every project.
- `async`/`await` all the way down; never `.Result` or `.Wait()` (deadlocks in sync contexts, thread-pool starvation); `ConfigureAwait(false)` in libraries.
- `record` / `record struct` for data; `init` setters for immutable construction; `required` members.
- LINQ for readable transforms, but know the cost: `IEnumerable` chains defer and can enumerate repeatedly. `.ToList()` when you need it once and reuse it.
- `using` declarations for disposable resources; `IAsyncDisposable` + `await using` for async ones.
- `decimal` for money, `double` for measurement, `long` for IDs.
- `string?` and explicit null checks; `?.`/`??`/`??=`.
- `ArgumentNullException.ThrowIfNull(x)` at public boundaries.
- Pattern matching (`switch` expressions, `is not null`) over casts and type checks.
- Dependency injection in ASP.NET; no `new`-ing services inside controllers.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Null deref on a non-nullable path | NRE | enable NRT; check at the boundary |
| `.Result` on an async call | deadlock, thread starvation | `await` |
| `async void` | unobservable exceptions | `async Task` (except event handlers) |
| Fire-and-forget task | lost exception | keep a reference, log in a continuation |
| `foreach` with mutation | `InvalidOperationException` | iterate a copy |
| `DateTime.Now` | timezone bugs, test flakiness | `DateTimeOffset.UtcNow`, inject a clock |
| Double money | rounding errors | `decimal` |
| `==` on `double` | false negatives | tolerance compare |
| Disposable not disposed | socket/DB exhaustion | `using` |
| LINQ multiple enumeration | double DB query | materialise once |
| String concat in a loop | O(n²) | `StringBuilder` |
| `catch (Exception) { }` | silent failure | log + rethrow with context |
| Culture-dependent parsing/formatting | wrong in another locale | `CultureInfo.InvariantCulture` |
| `static` mutable state | test bleed, thread-unsafe | scoped services, DI |
| Blocking call in ASP.NET request thread | throughput collapse | async all the way |

## Debugging
`dotnet watch` for the loop; attach with VS/Rider, or `dotnet-dump` for a production crash. A hang: `dotnet-stack report -p <pid>` shows every managed thread. Memory: `dotnet-gcdump` then analyse growth per type. Exceptions: enable first-chance exception breaking in the debugger to catch the throw site rather than the handler. Read the *deepest* frame in your code, and remember `async` stack traces are logical, not physical.

## Error decoder
`NullReferenceException` → NRT would have caught it. `InvalidOperationException: Collection was modified` → mutation in a loop. `Could not load file or assembly` → version/arch mismatch (`dotnet restore`). `MSB3021 file in use` → stop the running process (`dotnet build-server shutdown`). `NU1101` → feed/auth/network. Full table: `../core/error-message-decoder.md`.

## Performance
`dotnet-counters` first (CPU, GC, thread pool), then `dotnet-trace`. Wins: `async` instead of blocking, `Span<T>`/`Memory<T>` to avoid allocations, `ArrayPool`/`ObjectPool`, `StringBuilder`, avoid boxing value types in collections, compiled EF queries (`.AsNoTracking()`, projection instead of full entities), response compression, `IAsyncEnumerable` for streaming. Server GC for web workloads (`<ServerGarbageCollection>true</ServerGarbageCollection>`).

## Review checklist
1. NRT enabled, build warnings-as-errors, zero warnings in the diff.
2. No `.Result`/`.Wait()`/`async void`.
3. Every `IDisposable` in a `using`; async equivalents for async disposables.
4. `decimal` for money; `DateTimeOffset` for time; invariant culture for parsing/formatting.
5. LINQ chains materialised before reuse; no query inside a loop.
6. Every caught exception logged with context or rethrown.
7. DI used for services; no static mutable state.
8. `dotnet list package --vulnerable` clean.
