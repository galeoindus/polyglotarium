# VB.NET

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Static, nominally typed, class-based OO; case-insensitive identifiers, `Option Strict` decides how much compile-time safety you get |
| Runtime or VM | CLR — .NET Framework 4.8 (Windows only) or .NET 10 (cross-platform) |
| Package and build tool | NuGet + MSBuild; `dotnet build` for SDK-style projects, `msbuild` from VS Build Tools for legacy `.vbproj` |
| Test runner | MSTest, NUnit or xUnit through `dotnet test` (VSTest) |
| Linter | Roslyn VB analyzers — `BCxxxx` compiler warnings plus `CAxxxx`; surfaced by `dotnet build` |
| Formatter | `dotnet format` (whitespace + analyzer fixes); the VS editor is the practical formatter |
| Debugger | Visual Studio with Edit and Continue; VS Code via C# Dev Kit |
| Profiler | `dotnet-counters`/`dotnet-trace` on .NET; VS Diagnostic Tools and PerfView on .NET Framework |

## Snapshot

VB.NET is a statically typed .NET language whose type system is C#'s — the same CLR types, the same generics, the same BCL — wrapped in a verbose, English-like syntax. What differs is the default posture: identifiers are case-insensitive, the compiler's default for `Option Strict` is Off, so narrowing conversions and late binding are allowed unless a project turns them on, and `Option Compare` decides whether `=` is ordinal or case-insensitive. Memory is GC-managed exactly as in C#: `Class` instances on the heap behind references, `Structure` values inline and copied on assignment, `String` immutable. Concurrency uses `Async`/`Await` over `Task`, `SyncLock` for monitors and `Using` for deterministic disposal; VB has no `ref` returns, no pointers, no `unsafe`, and only partial support for `Span(Of T)` and ref structs, so allocation-sensitive code usually belongs in C# or F#. It builds through MSBuild like any .NET project; the practical split is legacy `.vbproj` on .NET Framework (needs `msbuild` on Windows) versus SDK-style `.vbproj` on modern .NET (`dotnet build` works anywhere). Today it is almost entirely maintenance work: ASP.NET Web Forms and WinForms line-of-business apps, Office and COM automation, SSRS/SSIS scripting, and ports of those systems that keep the language while moving the runtime.

## Project structure

```
Legacy.sln                     solution
Legacy.vbproj                  legacy project: <TargetFrameworkVersion>, explicit <Compile Include> per file
Legacy.Tool/
  Legacy.Tool.vbproj           SDK-style: <TargetFramework>net10.0</TargetFramework>, <OptionStrict>On</OptionStrict>
  My Project/
    AssemblyInfo.vb            assembly attributes
    Settings.settings          My.Settings store — Windows-only, do not use in new code
    Resources.resx             designer resources
  Program.vb                   Module Program with Sub Main
  Data/
    OrderRepository.vb         Class with a Using block per connection
  Forms/
    MainForm.vb                partial Class; the designer file is generated
    MainForm.Designer.vb       generated — never hand-edit, it is regenerated and your edit is lost
tests/
  Legacy.Tool.Tests/           MSTest or xUnit; <IsTestProject>true</IsTestProject>
Directory.Build.props          Option Strict/Explicit/Compare/Infer for every project at once
```

Beginners hand-edit `.Designer.vb` files and lose the change at the next designer save; put layout code in the `.vb` partial and keep the designer file generated. They put `Option Strict On` at the top of one file and assume the project is safe, when the setting is a project property and every other file is still permissive. And they leave `My.Settings` and `My.Computer` calls in a library that is later ported to .NET 6+, where the `My` namespace does not exist.

## Toolchain

```bash
# create
dotnet new console  -lang VB -n Legacy.Tool -o src/Legacy.Tool
dotnet new classlib -lang VB -n Legacy.Core -o src/Legacy.Core
dotnet new winforms -lang VB -n Legacy.Desktop -o src/Legacy.Desktop
dotnet new xunit    -lang VB -n Legacy.Tests -o tests/Legacy.Tests
dotnet new sln -n Legacy && dotnet sln add src/Legacy.Tool/Legacy.Tool.vbproj
dotnet add src/Legacy.Tool reference src/Legacy.Core
dotnet add src/Legacy.Tool package Newtonsoft.Json

# build — the safety switches, applied at the project level
dotnet build -c Release -warnaserror
dotnet build -c Release /p:OptionStrict=On /p:OptionExplicit=On /p:OptionInfer=On /p:OptionCompare=Binary
dotnet build -c Release -p:RemoveIntegerChecks=false      # keep overflow checks on (the default)

# legacy .NET Framework solution: use MSBuild from VS Build Tools on Windows
dotnet msbuild Legacy.sln /t:Rebuild /p:Configuration=Release /p:Platform="Any CPU"
nuget restore Legacy.sln

# run and test
dotnet run --project src/Legacy.Tool
dotnet test -c Release --logger "console;verbosity=normal"
dotnet test --filter "FullyQualifiedName~OrderRepositoryTests"
dotnet test --collect:"XPlat Code Coverage"

# lint / format / type-check (vbc runs inside dotnet build; it is the type checker)
dotnet format
dotnet format --verify-no-changes
dotnet format analyzers --severity warn
dotnet build -warnaserror -p:AnalysisLevel=latest-recommended
dotnet list package --vulnerable --include-transitive
dotnet list package --outdated

# package / publish
dotnet pack src/Legacy.Core -c Release -o artifacts/nupkg
dotnet publish src/Legacy.Tool -c Release -o artifacts/publish
dotnet publish src/Legacy.Tool -c Release -r win-x64 --self-contained -p:PublishSingleFile=true

# debug / diagnose
dotnet tool install -g dotnet-counters dotnet-trace dotnet-dump dotnet-stack
dotnet-counters monitor -p <pid> --counters System.Runtime
dotnet-trace collect -p <pid> --profile cpu-sampling
dotnet-dump collect -p <pid>
dotnet build-server shutdown
```

## Idioms that matter

- Set `Option Strict On`, `Option Explicit On`, `Option Infer On` and `Option Compare Binary` in `Directory.Build.props` (`<OptionStrict>On</OptionStrict>` etc.). The compiler default for `Option Strict` is Off, so an unconfigured project silently narrowing-converts and late-binds — the two largest defect sources in VB.
- `Option Compare Binary`, never `Text`. `Text` makes `=` case-insensitive, which turns `If userName = storedUser Then` into an authentication bypass and makes `"a" = "A"` True.
- `AndAlso`/`OrElse` for Boolean logic, `And`/`Or` only for bitwise integer work. `And` evaluates both operands, so the null-guard idiom `If x IsNot Nothing And x.Foo` dereferences `x` anyway.
- `Is`/`IsNot` for reference identity, `Equals`/`=` for value equality. Under `Option Strict Off`, `=` on two `Object` variables compiles and quietly does reference comparison, which is almost never what was meant.
- `CInt` rounds to even (banker's rounding): `CInt(2.5)` is 2 and `CInt(3.5)` is 4. `Int`/`Fix` truncate toward negative/zero. `Math.Round(x, MidpointRounding.AwayFromZero)` when you want schoolbook rounding. Pick deliberately and say which in the code.
- Know the operators that are not what a C-family reader expects: `\` is integer division, `/` is floating division, `Mod` is remainder, and `^` is exponentiation — XOR is `Xor`. `2 ^ 10` is 1024, not 8.
- `Nothing` means `default(T)`: `null` for a reference type but `0`/`False`/the zeroed struct for a value type. `IsNothing(someInteger)` is always `False`; use `= 0` or a `Nullable(Of Integer)`.
- Strings: use the .NET `Substring`/`IndexOf` (0-based). The VB runtime `Mid`/`InStr`/`Len`/`Right` helpers mix 1-based start positions with 0-based .NET semantics, and `Mid(s, i, n) = "xy"` is a statement that mutates in place — a construct with no C# equivalent and a reliable source of off-by-one bugs.
- `Using` for every `IDisposable`, `SyncLock` on a private object field for monitors, `Try`/`Catch`/`Finally` with `Catch ex As SqlException When ex.Number = 2627` filters. Never `On Error Resume Next` in new code.
- Value semantics bite in two places: `ByVal` is the default and is what you want, while `ByRef` lets the callee reassign the caller's variable; and a `Structure` is copied on assignment, so mutating one obtained from a `List(Of T)` indexer mutates a copy. Keep `ByRef` only where the original contract needs it, make small structs `ReadOnly`, and prefer `Class` for anything with mutable state.
- `Select Case` supports ranges (`Case 1 To 10`) and comparisons (`Case Is > 5`), has no fallthrough, and needs `Case Else` to be exhaustive. Use it instead of long `ElseIf` chains on one variable.
- Identifier case does not matter: `orderId` and `OrderID` are the same variable, and you cannot declare two locals differing only in case. Wire names (JSON, XML) are controlled by attributes, not by identifier casing — always set them explicitly.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `Option Strict Off` implicit narrowing conversion | `Double` silently truncated to `Integer`, an `Object` converted at runtime, wrong totals with no error | `<OptionStrict>On</OptionStrict>` project-wide; convert with `CInt`/`Convert.ToInt32` explicitly |
| `Option Compare Text` | `"Admin" = "admin"` is True; a username, role or path comparison is case-insensitive | `Option Compare Binary`; `String.Equals(a, b, StringComparison.Ordinal)` |
| Late binding on an `Object` variable | `MissingMemberException`/`InvalidCastException` only in production, on one code path | Type the variable; `DirectCast`/`TryCast` with an explicit `Is Nothing` check |
| `On Error Resume Next` | The next statement runs on garbage state; `Err` cleared by the next success, so the failure never surfaces | `Try`/`Catch` with logging; remove `On Error` entirely |
| `And`/`Or` on Booleans | `NullReferenceException` on `If x IsNot Nothing And x.Foo` | `AndAlso`/`OrElse` |
| `Nothing` vs `DBNull` | `InvalidCastException`/`NullReferenceException` reading an empty column; `IsNothing` on a `DBNull` is False | `IsDBNull(value)` first, then `IsNothing`; use `Nullable(Of T)` or `DBNull.Value` explicitly |
| `CInt` banker's rounding where truncation was meant | Amounts round the "wrong" way at .5, off-by-one in pagination and tax | `Math.Truncate`, `Int()`, or `Math.Round(x, MidpointRounding.AwayFromZero)` |
| `^` assumed to be XOR | A bitmask or hash computed as an exponent — huge numbers or overflow | `Xor` for bitwise, `Math.Pow` for exponentiation |
| `ReDim` without `Preserve` | Array contents silently zeroed | `ReDim Preserve` (last dimension only) or use `List(Of T)` |
| `ByRef` parameter reassigned in the callee | Caller's variable changes after a call that looked like a pure function | `ByVal` by default; return a value instead |
| `Structure` mutated through a copy | `list(0).Field = x` fails to compile, or a local copy is changed and the original is not | `ReadOnly Structure`, or use a `Class` |
| `Return` inside `Finally` | The exception is swallowed and the method returns normally | Never `Return`/`Exit Sub` from `Finally`; put cleanup only there |
| `Date.Now` / `Now` for instants | Timezone drift, DST bugs, tests that fail after 23:00 | `DateTimeOffset.UtcNow`; inject a clock for testability |
| `Double`/`Single` for money | Cent-level drift, failed reconciliation against the ledger | `Decimal` with an explicit rounding mode |
| `&` concatenation in a loop | Quadratic time and gen-0 GC pressure on large exports | `StringBuilder`, or `String.Join` |
| `My.Settings` / `My.Computer` / `Interaction.MsgBox` in a library | Cannot port to .NET 6+; blocks in a service; secrets in a user-profile file | Configuration + `ILogger`; keep `My` in the WinForms UI project only |
| Unclosed `SqlConnection`/`DataReader` | Connection-pool exhaustion, `Timeout expired ... pool` under load | `Using` for both, and never return a `DataReader` from a method |

## Debugging

Attach with Visual Studio (Debug > Attach to Process) — Edit and Continue works for VB on .NET Framework and is the fastest loop for a form or a business rule; on modern .NET it is limited, so expect to restart. VS Code attaches through C# Dev Kit with `"type": "coreclr"`. Because VB's `Debug`/`Trace` classes are the idiomatic logging of the ecosystem, `Debug.WriteLine` and `Trace.WriteLine` output goes to the Output window and to any configured `TraceListener`, which is often the only instrumentation a legacy app has.

What a stack trace tells you: read the innermost frame in your assembly, not the outermost. VB reports exceptions with `ex.ToString()`, which concatenates the message, the stack and every `InnerException` — always log `ex.ToString()`, never `ex.Message`, or you lose the cause. A `TargetInvocationException` or `RuntimeBinderException` means the failure is one frame down in reflection or late binding, so unwrap `InnerException` first.

```bash
dotnet run --project src/Legacy.Tool        # then attach, or start with F5 under the debugger
dotnet build -warnaserror -p:OptionStrict=On -p:AnalysisLevel=latest-recommended
dotnet-stack report -p <pid>                # every managed thread's stack, no dump needed
dotnet-dump collect -p <pid>                # then: clrstack, dumpheap -stat, pe -nested
dotnet-counters monitor -p <pid> --counters System.Runtime
dotnet-trace collect -p <pid> --profile cpu-sampling
```

Three tells that identify the usual culprit:

1. The exception is `InvalidCastException` or `MissingMemberException` and there is no cast in the source line — it is late binding or an implicit conversion on a `Object`/`DataRow`/COM value, and `Option Strict On` will point at the exact line.
2. A value is "sometimes wrong, never an error" — narrowing conversion, `CInt` rounding, or `Option Compare Text` matching something it should not. No stack trace exists because nothing failed; audit conversions and comparisons, not control flow.
3. `System.Runtime.InteropServices.COMException` or `TargetInvocationException` in the stack — the failure is in the COM server or the reflected call, so check the bitness (x86 vs x64) and the registration, not your VB code.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `BC30512: Option Strict On disallows implicit conversions from 'Double' to 'Integer'.` | A narrowing conversion with no explicit cast | `CInt`/`Convert.ToInt32`/`Math.Round`, and decide the rounding mode |
| `BC30574: Option Strict On disallows late binding.` | Calling a member on an `Object` | Declare the real type; `DirectCast`/`TryCast` then call it |
| `BC30451: 'X' is not declared. It may be inaccessible due to its protection level.` | Typo, missing `Imports`, or a `Private` member | Check the `Imports`, then the access modifier; VB is case-insensitive, so it is not a casing problem |
| `BC30311: Value of type 'X' cannot be converted to 'Y'.` | No conversion exists at all (not merely narrowing) | Convert explicitly, or fix the declared type |
| `BC30002: Type 'X' is not defined.` | Missing reference/`Imports`, or a project reference not added | `dotnet add reference`, add the `Imports`, check the target framework |
| `BC42104: Variable 'x' is used before it has been assigned a value. A null reference exception could result at runtime.` | A local read on a path where it was never assigned | Assign at declaration; this is a warning, so it survives `-warnaserror` only if you promote it |
| `BC30616: Variable 'x' hides a variable in an enclosing block.` | Shadowing, common after a merge | Rename; `Shadows` is for members, not locals |
| `BC40056: Namespace or type specified in the Imports 'X' doesn't contain any public member` | Wrong `Imports` for the referenced assembly version | Fix the namespace; check the package version actually restored |
| `BC30516: Overload resolution failed because no accessible 'X' accepts this number of arguments.` | Wrong arity, or `Optional`/`ParamArray` mismatch | Check the signature; use named arguments to disambiguate |
| `System.InvalidCastException: Conversion from string "abc" to type 'Integer' is not valid.` | A runtime string-to-number conversion failed (implicit conversion or `CInt`) | `Integer.TryParse` and handle the failure |
| `System.NullReferenceException` on a `Nothing` | A reference was never set, or a lookup returned `Nothing` | `Is Nothing` checks; `?.` and `If(x, fallback)`; enable `Option Strict` |
| `System.MissingMemberException: Public member 'X' on type 'Y' not found.` | Late binding to a member that does not exist at runtime | Type the variable; the compiler then catches it |
| `System.InvalidOperationException: Timeout expired. The timeout period elapsed ... obtaining a connection from the pool` | Connections or readers leaked | `Using` for `SqlConnection` and `SqlDataReader`; check for a returned open reader |
| `System.Runtime.InteropServices.COMException (0x80040154): Class not registered` | COM component not registered, or bitness mismatch (x86 vs x64) | Register the component, or set `<PlatformTarget>` to match it |

## Performance

Cost concentrates in four places in VB code: late binding and reflection on hot paths (every `Object` member call goes through the binder), `&` string concatenation in loops, `ArrayList`/untyped `DataTable` access instead of `List(Of T)` and typed readers, and leaked connections or `DataReader`s that serialise the whole request behind pool waits. Measure first with `dotnet-counters monitor` for CPU, GC and thread-pool queue length, then `dotnet-trace --profile cpu-sampling`; on .NET Framework use PerfView and VS Diagnostic Tools instead.

Wins in the order they usually pay:

1. Turn on `Option Strict On`. Not for codegen — it does not meaningfully change the IL — but because it forces the late-binding call sites into the open, and those are the actual cost.
2. Remove late binding and reflection from hot paths: type the variables, cache `PropertyInfo`/`MethodInfo` lookups, avoid `CallByName` and `Object`-typed collections.
3. Fix connection and reader lifetime with `Using`. A leaked `DataReader` blocks the connection for the pool timeout, which looks like a slow query and is not one.
4. Replace `&` concatenation in loops with `StringBuilder` or `String.Join`; large exports and report builders are where this bites.
5. Move `ArrayList`/`Hashtable`/untyped `DataSet` access to `List(Of T)`, `Dictionary(Of TKey, TValue)` and typed readers — unboxing and `DirectCast` per element add up over 100k rows.
6. Batch database work: one set-based query instead of a query per row, and `CommandBehavior.SequentialAccess` for large blobs.
7. On .NET, use `Span(Of T)`/`ReadOnlySpan(Of Char)` only where VB supports it, and push genuinely allocation-critical code into a small C# library — VB cannot express ref returns or `stackalloc`.
8. Enable Server GC for multi-core services on modern .NET, and `gcServer` in `app.config` for .NET Framework.

The optimisation that is a waste of time: rewriting hot loops to "avoid function calls" or converting `List(Of T)` to arrays for speed. The JIT inlines small VB methods regardless of language, and the measured difference on real workloads is inside the noise — while the rewrite costs readability in a codebase that is already hard to change. Fix the late binding and the connection lifetime first; they are worth orders of magnitude more.

## Security

- **`Option Compare Text` as an authentication primitive.** Case-insensitive `=` on a username, role or token check means `"Admin"` matches `"admin"` and a token comparison ignores case, shrinking the search space. Fix: `Option Compare Binary` project-wide and `String.Equals(a, b, StringComparison.Ordinal)` for credentials and tokens, `OrdinalIgnoreCase` only where case truly does not matter.
- **SQL injection by concatenation.** `"SELECT * FROM Users WHERE Name = '" & txtName.Text & "'"` is the default shape of VB data code and is directly injectable. Fix: `SqlParameter`/`OleDbParameter` with typed parameters, or a stored procedure with parameters; never build a command from a string.
- **`On Error Resume Next` swallowing authorization failures.** An error in a permission check leaves the code path continuing with whatever state it had. Fix: delete `On Error` entirely; let exceptions propagate to a handler that logs and fails closed.
- **Secrets in `My.Settings` and `app.config`.** Connection strings and API keys end up plaintext in the user profile or in the repo. Fix: Windows Credential Manager or a vault for the secret, environment variables/configuration providers for the connection string, and `aspnet_regiis`/protected configuration only as a legacy stopgap.
- **Weak crypto inherited from VB6-era code.** `DES`, `RC2`, `MD5`, `Rnd()`/`Randomize` for tokens or salts. `Rnd` is a global, time-seeded PRNG shared process-wide. Fix: `Aes`, `SHA256`, `RandomNumberGenerator.GetBytes`, and `Rfc2898DeriveBytes.Pbkdf2` for password hashing.
- **`Shell`/`Interaction.Shell`/`Process.Start` with user input.** Command injection, and with `UseShellExecute = True` an arbitrary file association executes. Fix: `ProcessStartInfo` with `UseShellExecute = False`, an argument list, and a validated absolute executable path.
- **COM and late-bound automation.** `CreateObject("...")` instantiates whatever the registry maps that ProgID to, and runs with the app's identity. Fix: reference the interop assembly, use `DirectCast`, and never build a ProgID from input.
- **XXE through `XmlDocument.Load`/`DataSet.ReadXml`.** Both resolve external entities by default in older configurations. Fix: `XmlReaderSettings` with `DtdProcessing = DtdProcessing.Prohibit` and `XmlResolver = Nothing`, and do not use `DataSet.ReadXml` on untrusted input.

## Review checklist

1. Does the project file (or `Directory.Build.props`) set `OptionStrict`, `OptionExplicit`, `OptionInfer` and `OptionCompare` — and does the build pass with `-warnaserror`?
2. Any `On Error` statement, or a `Catch` block that neither logs nor rethrows?
3. `AndAlso`/`OrElse` throughout, with `And`/`Or` only where operands are integers?
4. Every narrowing conversion explicit, with a stated rounding mode; no `CInt` on a computed amount?
5. Every `IDisposable` in a `Using`, including `SqlDataReader`, and no reader returned from a method?
6. `Decimal` for money, `DateTimeOffset.UtcNow` for time, and no `Date.Now`/`Now`?
7. No new late binding: every variable is typed and every `Object` is `DirectCast`/`TryCast`-ed with a `Nothing` check?
8. String indexing consistent — `Substring`/`IndexOf`, no mixing in `Mid`/`InStr`, and no `Mid(...) = ...` assignment statements?
9. `Is`/`IsNot` for reference comparison, `Equals`/`=` for values, and `IsDBNull` before reading any column?
10. No `Return`/`Exit Sub` inside a `Finally`, and no assignment to a `ByRef` parameter that the caller did not expect?
11. No `My.Settings`/`My.Computer`/`Interaction.*` in anything outside the WinForms project?
12. `dotnet list package --vulnerable --include-transitive` clean, and no new package that only a legacy `packages.config` pins?

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://learn.microsoft.com/en-us/dotnet/visual-basic/](https://learn.microsoft.com/en-us/dotnet/visual-basic/)
