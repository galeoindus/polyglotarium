# VB.NET

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Static, nominally typed, class-based OO on the CLR; case-insensitive identifiers; `Option Strict` decides how much of the type system you actually use |
| Runtime or VM | CLR. .NET Framework 4.8 (Windows only, ships with the OS) or modern .NET (cross-platform, side-by-side) |
| Current runtime versions (Dec 2026) | .NET 10 LTS (10.0.16) and .NET 11 STS (11.0.1); .NET 9 left support on 10 November 2026 |
| Package and build tool | NuGet + MSBuild; `dotnet build` for SDK-style `.vbproj`, `msbuild` from VS Build Tools for legacy non-SDK projects |
| Test runner | MSTest, NUnit or xUnit through `dotnet test` (VSTest, or Microsoft.Testing.Platform on newer SDKs) |
| Linter | Roslyn analyzers: `BCxxxx` compiler diagnostics, `CAxxxx` code-quality rules, `IDExxxx` style rules; `dotnet build` surfaces all three |
| Formatter | `dotnet format` (whitespace and analyzer fixes); the Visual Studio editor is what most teams actually use |
| Debugger | Visual Studio with Edit and Continue; `vsdbg` in VS Code, which has no VB language service of its own |
| Profiler | `dotnet-counters` and `dotnet-trace` on modern .NET; VS Diagnostic Tools and PerfView on .NET Framework |
| Release cadence | A .NET major every November: even numbers LTS (3 years), odd numbers STS (2 years). The VB **language** has been frozen since March 2020 |
| Where it is used | WinForms and WPF line-of-business desktop, ASP.NET Web Forms and older Web API services, Office and COM automation, SSRS/SSIS script tasks, VBA-adjacent internal tooling |
| Source files | `.vb`, `.vbproj` (SDK-style or legacy); `Option` statements at the top of each file |

## Snapshot

VB.NET is C# wearing a different grammar. Both are Roslyn front ends, both emit IL against the same CLR, both see the same BCL, generics, `Task` and `Span(Of T)` overloads. What differs is the default posture and the surface area.

Three defaults matter more than anything else:

- `Option Strict` is **Off** in the compiler by default, so narrowing conversions and late binding are legal unless a project turns them on. The type checker is only as strong as the project file.
- `Option Compare` is **Binary** by default, but legacy ports routinely set `Text`, at which point `=` on strings is case-insensitive and `"Admin" = "admin"` is `True`.
- Identifiers are **case-insensitive**. `orderId` and `OrderID` are one variable. Wire names come from attributes (`<JsonProperty("order_id")>`), never from identifier casing.

The language stopped growing in March 2020, when Microsoft published a strategy that keeps VB "straightforward and approachable" and gives new runtime features a *consumption-only* treatment: VB can call APIs built on newer runtime features, but will not add syntax to define types that use them. No records, no nullable reference types, no `ref struct` declarations, no `init` accessors, no pattern-matching expressions, no top-level statements, no `unsafe`, no `stackalloc`, and source generators must be authored in C#. VB is a maintenance language for a large installed base of working systems; the interesting question is almost never "which feature" but "which project property is still Off".

Memory is GC-managed exactly as in C#: `Class` on the heap behind a reference, `Structure` inline and copied on assignment, `String` immutable. Concurrency is `Async`/`Await` over `Task`, `SyncLock` for monitors, `Using` for disposal. With no `ref` returns and no `unsafe`, allocation-sensitive inner loops are the one place where a small C# assembly in the same solution is the right answer rather than a compromise.

## History and versions

- **VB6 (1998)** was COM, 1-based, `On Error GoTo`, `Variant`. VB.NET kept the vocabulary (`Mid`, `InStr`, `Len`, `Nothing`, `On Error`) and moved the semantics onto the CLR — that is where the 1-based/0-based mixture comes from.
- **VB 14 / VS 2015**, the last feature-rich release: `NameOf`, interpolated strings, `?.`, multiline literals, `#Disable Warning`, property initializers. **VB 15.3** added tuples with named elements.
- **March 2020**: Microsoft commits VB on .NET 5 to Class Library, Console, Windows Forms, WPF, Worker Service and ASP.NET Core Web API, and states the language will not evolve.

Two runtime branches are in production and are not interchangeable. **.NET Framework 4.8** is a Windows component, supported as long as its OS, with `System.Web` (Web Forms, `HttpContext.Current`), `AppDomain`, `BinaryFormatter`, WCF server-side and full COM/`My` support. **.NET 10/11** is side-by-side, cross-platform and container-friendly, and missing exactly those things. The migration that matters is therefore not "VB to C#" but ".NET Framework to modern .NET, keeping VB" — a real option, with the cost in the framework-shaped parts rather than the syntax.

## Language tour

```vb
Option Strict On
Option Explicit On
Option Infer On
Option Compare Binary

Imports System
Imports System.Collections.Generic
Imports System.Globalization

Namespace Billing
    Public Enum InvoiceState
        Draft = 0
        Issued = 1
        Paid = 2
    End Enum

    Public MustInherit Class Document
        Public Property Id As Guid = Guid.NewGuid()
        Public ReadOnly Property CreatedAt As DateTimeOffset = DateTimeOffset.UtcNow
        Public MustOverride Function Describe() As String
    End Class

    Public NotInheritable Class Invoice
        Inherits Document

        Private ReadOnly _lines As New List(Of LineItem)()

        Public Sub Add(line As LineItem)
            If line Is Nothing Then Throw New ArgumentNullException(NameOf(line))
            _lines.Add(line)
        End Sub

        Public ReadOnly Property Total As Decimal
            Get
                Dim sum As Decimal = 0D
                For Each line In _lines
                    sum += line.Amount
                Next
                Return sum
            End Get
        End Property

        Public Overrides Function Describe() As String
            Return String.Format(CultureInfo.InvariantCulture, "invoice {0}: {1} line(s), total {2:N2}",
                                 Id, _lines.Count, Total)
        End Function
    End Class
End Namespace
```

What a C# reader trips on, all of it load-bearing:

- **Properties** have a verbose `Get`/`Set` form, an auto-implemented form, and a declaration-time initialiser. There is no `init` accessor; `ReadOnly` plus a constructor is the closest thing.
- **`Structure` versus `Class`** is value versus reference, and `Structure` cannot inherit. Every `Structure` gets a parameterless constructor you cannot remove, so all fields start zeroed.
- **`Module`** is a sealed class of `Shared` members the compiler imports project-wide. `Module Program` with `Sub Main` is the console entry point; there are no top-level statements.
- **`Select Case`** is the one construct VB does better than C# for readability — value lists, ranges, comparisons and type tests:

- **`If()` is an operator, `IIf()` is a function.** `If(a, b)` is generic, short-circuits and returns a typed value. `Interaction.IIf(cond, a, b)` returns `Object`, evaluates *both* branches and boxes. Every `IIf` in a hot path is a cost and often a bug.
- **XML literals are VB-only**: `Dim doc = <order id=<%= id %>><line sku="A-1"/></order>`, read back with `doc.@id` (attribute axis) and `doc.<line>` (child axis).
- **`Like`** is a pattern operator (`*`, `?`, `#`, `[abc]`, `[!abc]`) whose case sensitivity follows `Option Compare`.
- **`Handles` and `WithEvents`** wire events declaratively; `AddHandler` is the imperative form and the only one that works for objects created at runtime.
- **`Nothing` is `default(T)`**: `0` for `Integer`, `False` for `Boolean`, a null reference otherwise. `IsNothing(someInteger)` is always `False`, and `If someDate = Nothing` never fires — use `Nullable(Of Date)` and `HasValue`.
- **Type characters** (`Dim s$`, `Dim i%`) still parse and still mean `String`, `Integer`. Legacy; delete on sight.

## Project structure

```text
Legacy.sln                        solution
Legacy.vbproj                     legacy project: <TargetFrameworkVersion>, <Compile Include> per file
src/Legacy.Tool/
  Legacy.Tool.vbproj              SDK-style: <TargetFramework>net10.0</TargetFramework>, <OptionStrict>On</OptionStrict>
  My Project/
    AssemblyInfo.vb               legacy only; SDK-style generates it
    Settings.settings             My.Settings store, Windows only, not for new code
  Program.vb                      Module Program with Sub Main
  Data/OrderRepository.vb         Class, one Using per connection, typed readers
  Forms/MainForm.vb               partial Class; layout and behaviour live here
  Forms/MainForm.Designer.vb      generated, never hand-edited
tests/Legacy.Tool.Tests/          <IsTestProject>true</IsTestProject>
Directory.Build.props             Option Strict/Explicit/Compare/Infer and analyzer severity, repo-wide
```

Four mistakes recur. Hand-editing `.Designer.vb` — the designer regenerates it on the next save and the edit vanishes. Putting `Option Strict On` at the top of one file and assuming the project is safe — it is a per-file statement *and* a project property, and the property is what new files inherit. Leaving `My.Settings`/`My.Computer` in a class library — the `My` namespace is generated for executables, is Windows-shaped and is largely absent on modern .NET.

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

# build: the safety switches, applied at the project level
dotnet build -c Release -warnaserror
dotnet build -c Release /p:OptionStrict=On /p:OptionExplicit=On /p:OptionInfer=On /p:OptionCompare=Binary
dotnet build -c Release -p:RemoveIntegerChecks=false        # overflow checks stay on (the default)
dotnet build -c Release -p:AnalysisLevel=latest-recommended -p:EnforceCodeStyleInBuild=true

# legacy .NET Framework solution: MSBuild from VS Build Tools on Windows
dotnet msbuild Legacy.sln /t:Rebuild /p:Configuration=Release /p:Platform="Any CPU"
nuget restore Legacy.sln

# run and test
dotnet run --project src/Legacy.Tool
dotnet test -c Release --logger "console;verbosity=normal"
dotnet test --filter "FullyQualifiedName~OrderRepositoryTests"
dotnet test --collect:"XPlat Code Coverage" --blame-hang-timeout 5m

# lint, format, type-check: vbc runs inside dotnet build and is the type checker
dotnet format
dotnet format --verify-no-changes
dotnet format analyzers --severity warn
dotnet list package --vulnerable --include-transitive
dotnet list package --outdated

# package and publish
dotnet pack src/Legacy.Core -c Release -o artifacts/nupkg
dotnet publish src/Legacy.Tool -c Release -o artifacts/publish
dotnet publish src/Legacy.Tool -c Release -r win-x64 --self-contained -p:PublishSingleFile=true

# diagnose
dotnet tool install -g dotnet-counters dotnet-trace dotnet-dump dotnet-stack
dotnet-counters monitor -p <pid> --counters System.Runtime
dotnet-trace collect -p <pid> --profile cpu-sampling
dotnet-dump collect -p <pid>
dotnet build-server shutdown
```

The project file is where the language is configured:

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net10.0</TargetFramework>
    <OptionStrict>On</OptionStrict>
    <OptionExplicit>On</OptionExplicit>
    <OptionInfer>On</OptionInfer>
    <OptionCompare>Binary</OptionCompare>
    <RemoveIntegerChecks>false</RemoveIntegerChecks>
    <TreatWarningsAsErrors>true</TreatWarningsAsErrors>
    <AnalysisLevel>latest-recommended</AnalysisLevel>
    <EnforceCodeStyleInBuild>true</EnforceCodeStyleInBuild>
  </PropertyGroup>
</Project>
```

Put those five properties in `Directory.Build.props` as well, so a file created tomorrow cannot be born permissive.

## Common tasks, with code

### A complete console program

`Module Program`, `Function Main(args() As String) As Integer`, an explicit culture on every parse, `Using` on the reader, `ex.ToString()` in the handler.

```vb
Option Strict On
Option Compare Binary
Imports System
Imports System.Globalization
Imports System.IO
Imports System.Text

Module Program
    Private Const MaxRows As Integer = 100000

    Function Main(args() As String) As Integer
        If args.Length <> 1 Then
            Console.Error.WriteLine("usage: Legacy.Tool <file.csv>")
            Return 2
        End If

        Dim path As String = Path.GetFullPath(args(0))
        Dim total As Decimal = 0D
        Dim rows As Integer = 0
        Dim problems As New StringBuilder()

        Try
            Using reader As New StreamReader(path, Encoding.UTF8, detectEncodingFromByteOrderMarks:=True)
                Dim line As String
                Do While (line = reader.ReadLine()) IsNot Nothing
                    rows += 1
                    If rows > MaxRows Then Throw New InvalidDataException($"over {MaxRows} rows")
                    Dim parts() As String = line.Split(","c)
                    If parts.Length < 2 Then Continue Do
                    Dim amount As Decimal
                    If Not Decimal.TryParse(parts(1), NumberStyles.Number,
                                            CultureInfo.InvariantCulture, amount) Then
                        problems.AppendLine($"line {rows}: bad amount '{parts(1)}'")
                        Continue Do
                    End If
                    total += amount
                Loop
            End Using
        Catch ex As IOException
            Console.Error.WriteLine(ex.ToString())
            Return 1
        End Try

        Console.Out.WriteLine($"rows={rows} total={total.ToString("N2", CultureInfo.InvariantCulture)}")
        If problems.Length > 0 Then Console.Error.Write(problems.ToString())
        Return 0
    End Function
End Module
```

That listing is the review in miniature: `Decimal` for money, `TryParse` with an explicit culture instead of `CInt`/`CDbl`, and `ex.ToString()` rather than `ex.Message`.

### An idiom, before and after

```vb
' before: compiles only under Option Strict Off; late-binds, boxes, and is off by one
Function AverageOfTopRows(dt As DataTable, count As Integer) As Double
    Dim total
    For i = 0 To count
        total = total + dt.Rows(i)("Amount")
    Next
    Return total / count
End Function

' after: typed, bounds-checked, null-safe, and Decimal
Function AverageOfTopRows(dt As DataTable, count As Integer) As Decimal
    If dt Is Nothing Then Throw New ArgumentNullException(NameOf(dt))
    If count <= 0 OrElse count > dt.Rows.Count Then Throw New ArgumentOutOfRangeException(NameOf(count))
    Dim total As Decimal = 0D
    For i As Integer = 0 To count - 1
        Dim row As DataRow = dt.Rows(i)
        If row.IsNull("Amount") Then Continue For
        total += row.Field(Of Decimal)("Amount")
    Next
    Return total / count
End Function
```

`Field(Of T)` is the typed `DataRow` accessor: null-safe per column, no boxing, and a compile error when the column name is wrong. Parameterised SQL follows the same shape — `SqlParameter` with an explicit `SqlDbType`, typed getters (`reader.GetDecimal(1)`) rather than `CInt(reader("Total"))`, the reader closed inside a `Using` before the connection returns to the pool, and never a `DataReader` returned from a method.

### A test

```vb
Imports Xunit

Public Class OrderRepositoryTests
    <Fact>
    Public Sub LoadOrders_returns_empty_for_unknown_customer()
        Assert.Empty(New FakeOrderRepository().LoadOrders(12345))
    End Sub

    <Theory>
    <InlineData("1,000.00", 1000D)>
    <InlineData("  12.5 ", 12.5D)>
    Public Sub ParseAmount_accepts_invariant_number(input As String, expected As Decimal)
        Dim actual As Decimal
        Assert.True(Decimal.TryParse(input, Globalization.NumberStyles.Number,
                                     Globalization.CultureInfo.InvariantCulture, actual))
        Assert.Equal(expected, actual)
    End Sub

    <Fact>
    Public Sub LoadOrders_wraps_sql_errors()
        Dim repo = New FakeOrderRepository(failWith:=New DataException("boom"))
        Dim ex = Assert.Throws(Of OrderLoadException)(Sub() repo.LoadOrders(1))
        Assert.IsType(Of DataException)(ex.InnerException)
    End Sub
End Class
```

## Idioms that matter

- **`Option Strict On`, `Option Explicit On`, `Option Infer On`, `Option Compare Binary` in `Directory.Build.props`.** Not for codegen — the IL barely changes — but because every late-bound call site and silent narrowing conversion becomes a compile error visible in a diff.
- **`AndAlso`/`OrElse` for Boolean logic; `And`/`Or` only for bitwise integer work.** `And` evaluates both operands, so `If x IsNot Nothing And x.Foo` dereferences `x` anyway. This is the most common `NullReferenceException` in VB.
- **`Is`/`IsNot` for reference identity, `Equals`/`=` for value equality.** Under `Option Strict Off`, `=` on two `Object` variables compiles and quietly does reference comparison.
- **`CInt` rounds to even.** `CInt(2.5)` is 2 and `CInt(3.5)` is 4. `Int()` truncates toward negative infinity, `Fix()` toward zero. For schoolbook rounding say `Math.Round(x, MidpointRounding.AwayFromZero)`; for truncation say `Math.Truncate`.
- **The operators are not the C-family ones.** `\` is integer division, `/` is floating division even on two `Integer`s (`10 / 4` is 2.5), `Mod` is remainder, `^` is exponentiation, `Xor` is XOR. `2 ^ 10` is 1024.
- **Culture is explicit or it is a bug.** `CInt("1,234")`, `CDbl("1.5")` and `CStr(1.5)` all go through `CurrentCulture`: `1234` under en-US, `1.234` under de-DE, and `CStr` produces `"1,5"`. Parse with `TryParse(..., CultureInfo.InvariantCulture, ...)`, format with an explicit culture.
- **Strings: `Substring`/`IndexOf` (0-based) or `Mid`/`InStr` (1-based) — one per file.** Mixing them is an off-by-one generator. `Mid(s, 1, 2) = "xy"` is a *statement* that mutates `s`; it has no C# equivalent and no place in new code.
- **`Using` for every `IDisposable`, `SyncLock` on a private object field, `Catch ex As SqlException When ex.Number = 2627` filters.** `On Error Resume Next` is error concealment: the next statement runs on garbage state and `Err` is cleared by the next success.
- **`ByVal` is the default and is what you want.** `ByRef` lets the callee reassign the caller's variable. And a `Structure` is copied on assignment, so `list(0).Field = x` does not compile and `Dim s = list(0) : s.Field = x` mutates the copy. Use `Class` for mutable state.
- **Arrays are `0 To n-1`, but `Dim a(10)` declares eleven elements.** The declaration takes the upper bound. `ReDim` without `Preserve` zeroes the array, and `Preserve` only works on the last dimension.
- **`Select Case` for anything dispatching on one variable.** Ranges, comparisons, lists and `Case TypeOf o Is String` turn a 40-line `ElseIf` chain into a table a reviewer can check. No fallthrough; `Case Else` is what makes it exhaustive.
- **Identifier case does not matter, wire names do.** Set `<JsonProperty("order_id")>`, `<XmlElement("order-id")>`, `Field(Of T)("AMOUNT")` explicitly; never rely on a serialiser's default casing.
- **`If(x, fallback)` and `?.` for null handling.** `If(value, 0)` is typed and short-circuits; `value?.Trim()?.Length` chains safely.
- **`Debug.Assert` for invariants, `Throw` for contracts — never both for the same condition.** `Debug.Assert` disappears in Release, so anything that must hold in production has to be a real check.

## Testing and CI

xUnit, NUnit and MSTest all have VB templates and near-identical assertion APIs; pick what the org already uses. xUnit is the default for new code: class isolation, no `[SetUp]` inheritance trap, and `Assert.Throws(Of T)` reads cleanly in VB lambdas.

```yaml
name: ci
on: [push, pull_request]
jobs:
  build:
    runs-on: windows-latest        # ubuntu-latest works for SDK-style projects only
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-dotnet@v4
        with:
          dotnet-version: |
            10.0.x
            11.0.x
      - run: dotnet restore --locked-mode
      - run: dotnet build -c Release -warnaserror --no-restore
      - run: dotnet format --verify-no-changes --no-restore
      - run: dotnet test -c Release --no-build --logger "trx;LogFileName=results.trx"
      - run: dotnet list package --vulnerable --include-transitive
```

Notes that save an afternoon each. `--locked-mode` needs a committed `packages.lock.json` (`<RestorePackagesWithLockFile>true</RestorePackagesWithLockFile>`), otherwise a floating version changes the build between runs. `dotnet format --verify-no-changes` fails on day one in a legacy solution with hundreds of whitespace diffs — run it once, commit whitespace-only, add the SHA to `.git-blame-ignore-revs`, then gate on it. A test project referencing WinForms needs `net10.0-windows` and will not run on Linux, so put testable logic in a `net10.0` class library.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `Option Strict Off` implicit narrowing | A `Double` silently truncated to `Integer`, an `Object` converted at runtime, wrong totals with no error | `<OptionStrict>On</OptionStrict>` project-wide; convert with `CInt`/`Convert.ToInt32` explicitly |
| `Option Compare Text` | `"Admin" = "admin"` is `True`; a role, username or path comparison is case-insensitive | `Option Compare Binary`; `String.Equals(a, b, StringComparison.Ordinal)` |
| Late binding on an `Object` | `MissingMemberException`/`InvalidCastException` only in production, on one code path | Type the variable; `DirectCast`/`TryCast` plus a `Nothing` check |
| `On Error Resume Next` | The next statement runs on garbage state; `Err` is cleared by the next success | `Try`/`Catch` with logging; delete `On Error` |
| `And`/`Or` on Booleans | `NullReferenceException` on `If x IsNot Nothing And x.Foo` | `AndAlso`/`OrElse` |
| `Nothing` versus `DBNull` | `InvalidCastException` reading an empty column; `IsNothing(reader("x"))` is `False` for `DBNull` | `IsDBNull` first, then `IsNothing`; `Field(Of T)` or `Nullable(Of T)` |
| Culture-dependent conversion | Parses on the developer's machine, fails in a German locale; `"1,5"` versus `"1.5"` | `TryParse` with `InvariantCulture`; explicit format strings |
| `CInt` banker's rounding | Money rounds the "wrong" way at .5; off-by-one in pagination and tax | `Math.Truncate`, `Int()`, or `Math.Round` with `AwayFromZero` |
| `ByRef` parameter reassigned in the callee | The caller's variable changes after a call that looked pure | `ByVal` by default; return a value |
| `Structure` mutated through a copy | `list(0).Field = x` does not compile; a local copy changes and the original does not | `Class` for mutable state; keep `Structure` immutable |
| `Double`/`Single` for money | Cent-level drift; failed reconciliation against the ledger | `Decimal` with an explicit rounding mode |
| `My.Settings`/`My.Computer` in a library | Cannot port to modern .NET; blocks in a service; secrets in a user-profile file | Configuration + `ILogger`; keep `My` in the WinForms project |
| Unclosed `SqlConnection`/`DataReader` | Pool exhaustion: `Timeout expired ... obtaining a connection from the pool` | `Using` for both; never return a reader |

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `BC30512: Option Strict On disallows implicit conversions from 'Double' to 'Integer'.` | A narrowing conversion with no explicit cast | `CInt`/`Convert.ToInt32`/`Math.Round`, and decide the rounding mode |
| `BC30574: Option Strict On disallows late binding.` | Calling a member on an `Object` | Declare the real type; `DirectCast`/`TryCast`, then call it |
| `BC30451: 'X' is not declared. It may be inaccessible due to its protection level.` | Typo, missing `Imports`, or a `Private` member | Check `Imports`, then the access modifier. VB is case-insensitive, so it is never casing |
| `BC30002: Type 'X' is not defined.` | Missing reference or `Imports`, or a project reference not added | `dotnet add reference`, add the `Imports`, check the target framework |
| `BC42104: Variable 'x' is used before it has been assigned a value.` | A local read on a path where it was never assigned | Assign at declaration; it is a warning, so it only fails the build if promoted |
| `BC40056: Namespace or type specified in the Imports 'X' doesn't contain any public member` | Wrong `Imports` for the referenced assembly version | Fix the namespace; check which package version restored |
| `System.InvalidCastException: Conversion from string "abc" to type 'Integer' is not valid.` | A runtime string-to-number conversion failed, implicit or `CInt` | `Integer.TryParse` and handle the failure |
| `System.NullReferenceException` on a `Nothing` | A reference was never set, or a lookup returned `Nothing` | `Is Nothing` checks; `?.`; `If(x, fallback)`; `Option Strict On` |
| `System.MissingMemberException: Public member 'X' on type 'Y' not found.` | Late binding to a member that does not exist at runtime | Type the variable so the compiler catches it |
| `System.Runtime.InteropServices.COMException (0x80040154): Class not registered` | A COM component is unregistered, or the bitness is wrong | Register it, or set `<PlatformTarget>` to match |

## Debugging

Attach with Visual Studio (Debug > Attach to Process). Edit and Continue works for VB on .NET Framework and is the fastest loop for a form or a business rule; on modern .NET it is more limited, so expect to restart. VS Code attaches through `vsdbg` with `"type": "coreclr"`, but there is no VB language service, so you get debugging and no IntelliSense.

Read the innermost frame that is in your assembly, not the outermost. `ex.ToString()` concatenates the message, the stack and every `InnerException`, which is why you log it and never `ex.Message`. A `TargetInvocationException` or `RuntimeBinderException` means the failure is one frame down in reflection or late binding — unwrap `InnerException` first.

```bash
dotnet run --project src/Legacy.Tool
dotnet-stack report -p <pid>          # every managed thread's stack, no dump needed
dotnet-dump collect -p <pid>          # then: clrstack -a, dumpheap -stat, pe, dumpasync
dotnet-counters monitor -p <pid> --counters System.Runtime
dotnet-trace collect -p <pid> --profile cpu-sampling
```

Three tells:

1. **`InvalidCastException`/`MissingMemberException` with no cast on the source line** — late binding or an implicit conversion on an `Object`, `DataRow` or COM value. Turn on `Option Strict On` and the compiler points at the line.
2. **A value that is "sometimes wrong, never an error"** — nothing threw, so there is no stack trace. Audit conversions, comparisons and cultures, not control flow.
3. **`COMException`/`TargetInvocationException` in the stack** — the failure is in the COM server or the reflected call. Check bitness (x86 versus x64), registration and the interop assembly version.

## Performance

Cost concentrates in five places: late binding and reflection on hot paths (every `Object` member call goes through the binder), `&` concatenation in loops, untyped `ArrayList`/`DataTable` access instead of `List(Of T)` and typed readers, leaked connections or readers that serialise requests behind pool waits, and the `Microsoft.VisualBasic` runtime helpers (`Strings.*`, `Like`, `IIf`, `My.*`) which appear as `Microsoft.VisualBasic.CompilerServices` frames.

Measure first: `dotnet-counters monitor -p <pid> --counters System.Runtime` for CPU, GC heap and thread-pool queue length, then `dotnet-trace collect --profile cpu-sampling` and open the `.nettrace` in Visual Studio or convert it with `--format speedscope`. On .NET Framework, use PerfView.

Wins, in the order they usually pay:

1. **Turn on `Option Strict On`** — not for codegen but to force late-binding call sites into the open, which is where the cost is.
2. **Remove late binding and reflection from hot paths**: type the variables, cache `PropertyInfo`/`MethodInfo`, drop `CallByName` and `Object`-typed collections.
3. **Fix connection and reader lifetime with `Using`.** A leaked `DataReader` blocks the connection for the pool timeout and presents as a slow query.
4. **Replace `&` in loops with `StringBuilder` or `String.Join`.** Report builders and CSV exports are where this bites.
5. **Move `ArrayList`/`Hashtable`/untyped `DataSet` to `List(Of T)` and typed readers.** Unboxing adds up over 100k rows.
6. **Use `Span(Of T)` only where VB supports it**, and push allocation-critical code into a small C# library. VB cannot express `ref` returns, `stackalloc` or `ref struct`.

The optimisation that is a waste of time: rewriting hot loops to "avoid function calls", or converting `List(Of T)` to arrays. The JIT inlines small VB methods regardless of language and the difference is inside the noise. The one genuine exception is `IIf` in a million-iteration loop: it boxes and evaluates both branches, and `If()` is worth the diff.

## Security

- **`Option Compare Text` as an authentication primitive.** Case-insensitive `=` on a username, role or token check means `"Admin"` matches `"admin"` and a hex token comparison ignores case, halving the search space per character. Fix: `Option Compare Binary` plus `String.Equals(a, b, StringComparison.Ordinal)` for credentials and tokens.
- **SQL injection by concatenation.** `"SELECT * FROM Users WHERE Name = '" & txtName.Text & "'"` is the default shape of VB data code. Fix: `SqlParameter` with typed parameters. Never build a command from a string, including a `CommandText` assigned at startup from config.
- **`On Error Resume Next` swallowing authorisation failures.** An error in a permission check leaves execution continuing with whatever state it had. Fix: delete `On Error`; let exceptions reach a handler that logs and fails closed.
- **Secrets in `My.Settings` and `app.config`.** Connection strings and keys end up plaintext in the user profile or committed. Fix: Credential Manager or a vault for the secret, a configuration provider for the connection string, protected configuration only as a legacy stopgap.
- **Weak crypto inherited from VB6-era code.** `DES`, `RC2`, `MD5`, `Rnd()`/`Randomize` for tokens or salts — `Rnd` is a process-wide, time-seeded PRNG shared by every caller. Fix: `Aes`, `SHA256`, `RandomNumberGenerator.GetBytes`, `Rfc2898DeriveBytes.Pbkdf2` or a vetted Argon2/bcrypt package for passwords.
- **`Shell`, `Interaction.Shell`, `Process.Start` with user input.** Command injection; with `UseShellExecute = True` an arbitrary file association executes. Fix: `ProcessStartInfo` with `UseShellExecute = False`, an argument list, and a validated absolute path.
- **COM and late-bound automation.** `CreateObject("...")` instantiates whatever the registry maps that ProgID to, with the app's identity. Fix: reference the interop assembly, use `DirectCast`, never build a ProgID from input.
- **XXE through `XmlDocument.Load` and `DataSet.ReadXml`.** Both resolve external entities in older configurations. Fix: `XmlReaderSettings` with `DtdProcessing = DtdProcessing.Prohibit` and `XmlResolver = Nothing`; do not call `DataSet.ReadXml` on untrusted input.

## Interop and FFI

**Same-runtime C#.** Both languages emit IL into the same assembly set, so a mixed solution needs no marshalling. Practical rules: keep the public surface in C# if outsiders will read it (docs and samples are C#-only); use `<assembly: InternalsVisibleTo("Legacy.Tool.Tests")>` for test access; a custom C# indexer is the property `Item` in VB.

**P/Invoke.** VB has the classic `Declare` statement and the attribute form:

```vb
Imports System.Runtime.InteropServices

Public Module NativeMethods
    <DllImport("kernel32.dll", CharSet:=CharSet.Unicode, SetLastError:=True)>
    Friend Function GetComputerNameW(<Out> buffer As StringBuilder, ByRef size As Integer) As Boolean
    End Function

    <DllImport("libc", EntryPoint:="getpid", SetLastError:=True)>
    Friend Function GetPid() As Integer
    End Function
End Module
```

Rules that prevent the usual crashes: declare the exact width (`Integer` for `int`, `Long` for `long`/pointer-sized, `IntPtr` for handles); mark output buffers `<Out>`; use `StringBuilder` for `wchar_t*` out-buffers and `String` for `const wchar_t*` in-parameters; set `SetLastError:=True` and read `Marshal.GetLastWin32Error()` immediately; and pin any buffer passed as a raw pointer with `GCHandle.Alloc(buf, GCHandleType.Pinned)` inside a `Try`/`Finally`. `<MarshalAs(UnmanagedType.U1)>` is required when the native side has a one-byte `bool`, because VB `Boolean` marshals as a 4-byte `BOOL`.

**COM.** Three levels, ascending pain: a generated interop assembly (`<ComImport>`, `DirectCast`, no late binding); `CreateObject`/`GetObject` late binding (needs `Option Strict Off`, fails at runtime, unverifiable); and `IDispatch` by hand with `Type.GetTypeFromProgID`. Office automation belongs at level one and in a separate process at all times — an out-of-process `Excel.Application` that hangs takes your service with it.

## Review checklist

1. Does the project file or `Directory.Build.props` set `OptionStrict`, `OptionExplicit`, `OptionInfer` and `OptionCompare`, and does the build pass with `-warnaserror`?
2. Any `On Error` statement, or a `Catch` block that neither logs nor rethrows?
3. `AndAlso`/`OrElse` throughout, with `And`/`Or` only on integers?
4. Every narrowing conversion explicit with a stated rounding mode; no `CInt` on a computed amount?
5. Every parse and format call names a culture, and money is `Decimal`?
6. Every `IDisposable` in a `Using`, including `SqlDataReader`, and no reader returned from a method?
7. `DateTimeOffset.UtcNow` for instants, no `Date.Now`/`Now`, and time injected for testability?
8. No new late binding: every variable typed, every `Object` cast with `DirectCast`/`TryCast` and checked for `Nothing`?
9. String indexing consistent — `Substring`/`IndexOf`, no `Mid`/`InStr` mixing, no `Mid(...) = ...` statements?
10. `Is`/`IsNot` for reference comparison, `Equals`/`=` for values, and `IsDBNull`/`Field(Of T)` before reading a column?
11. No `Return`/`Exit Sub` inside a `Finally`; no assignment to a `ByRef` parameter the caller did not expect?
12. No `My.Settings`/`My.Computer`/`Interaction.*` outside the WinForms project?

## Async, threading and cancellation

`Async`/`Await` compiles to the same state machine C# emits, so the pitfalls are identical. Three surface differences do the damage: `Async Sub` exists and is easy to reach for, `Await` is a compile error inside `Catch`, `Finally` and `SyncLock`, and VB has no async iterators.

```vb
Option Strict On
Option Infer On
Imports System
Imports System.Collections.Generic
Imports System.Net.Http
Imports System.Threading
Imports System.Threading.Tasks

Module Program
    Async Function FetchAllAsync(urls As IReadOnlyList(Of String),
                                 ct As CancellationToken) As Task(Of String())
        Using handler As New SocketsHttpHandler() With {.PooledConnectionLifetime = TimeSpan.FromMinutes(5)}
            Using client As New HttpClient(handler)
                client.Timeout = TimeSpan.FromSeconds(30)
                Dim running As New List(Of Task(Of String))(urls.Count)
                For Each url As String In urls
                    running.Add(FetchOneAsync(client, url, ct))
                Next
                Return Await Task.WhenAll(running).ConfigureAwait(False)
            End Using
        End Using
    End Function

    Async Function FetchOneAsync(client As HttpClient, url As String,
                                 ct As CancellationToken) As Task(Of String)
        ct.ThrowIfCancellationRequested()
        Using response As HttpResponseMessage = Await client.GetAsync(url, ct).ConfigureAwait(False)
            response.EnsureSuccessStatusCode()
            Return Await response.Content.ReadAsStringAsync(ct).ConfigureAwait(False)
        End Using
    End Function
End Module
```

Rules, in the order they cost people a day:

- **`Async Function ... As Task(Of T)` is the signature; `Async Sub` exists only for event handlers.** An exception thrown inside an `Async Sub` is rethrown on the `SynchronizationContext` (or the thread pool) and terminates the process. `Private Async Sub Button1_Click(...) Handles Button1.Click` is the one legitimate use.
- **Call `ConfigureAwait(False)` on every await in library code.** Without it the continuation is posted back to the captured context, and the WinForms/WPF deadlock is one line: `Dim s = FetchAsync().Result` blocks the UI thread while the continuation queues behind it. There is no statement-level form; you call the method on the task.
- **`Await` inside `Catch`, `Finally` or `SyncLock` does not compile.** `SyncLock` is `Monitor.Enter`/`Exit`, a thread-affine lock the compiler will not let you hold across a thread switch. Restructure: capture what you need, leave the block, await outside it, or replace the lock with `SemaphoreSlim.WaitAsync`.
- **There is no `Async Iterator Function`.** `Iterator Function` with `Yield` and `Async Function` are separate features that cannot be combined, and VB has no `Await For Each`. To consume an `IAsyncEnumerable(Of T)` you drive `GetAsyncEnumerator` by hand — `While Await e.MoveNextAsync() : Use(e.Current) : End While` — or write that one consumer in C#.
- **Cancellation is a trailing `CancellationToken` parameter named `ct`**, checked with `ThrowIfCancellationRequested` at each stage boundary and forwarded to every async BCL call that accepts one. A token that is never checked is decoration.
- **`Task.WhenAll` surfaces the first exception only.** The others sit on the faulted tasks, unobserved. To log them all: `For Each t As Task In running : If t.IsFaulted Then For Each e In t.Exception.InnerExceptions : Log(e) : Next : End If : Next`.
- **`Task.Run`, `Thread`, `ThreadPool.QueueUserWorkItem` and `Parallel.For` are for CPU-bound work.** `Task.Run(Function() SomeBlockingCall())` moves a blocked thread, it does not make it concurrent.
- **Shared state has a concurrent type or a lock, never a bare `List(Of T)`.** `ConcurrentDictionary(Of TKey, TValue)`, `ConcurrentQueue(Of T)`, `BlockingCollection(Of T)` for producer/consumer, `Interlocked.Increment` for counters. Two threads adding to a `List(Of T)` produces a lost write or a corrupted internal array, and neither throws.
- **`ValueTask` is rarely worth it from VB.** You cannot implement `IValueTaskSource` in a language without `ref struct`, and a BCL `ValueTask` may be awaited once and only once.

Threading that is not async: `SyncLock` on a private `ReadOnly` object field (never on `Me`, never on a `String` or a `Type`), `ReaderWriterLockSlim` for read-mostly caches, `ManualResetEventSlim` for start gates, and `ThreadStatic` or `AsyncLocal(Of T)` for per-request state. `Thread.Abort` throws `PlatformNotSupportedException` on modern .NET — cooperative cancellation is the only shutdown mechanism that exists.

## Data access patterns

Almost every VB application in production is a database client, and almost every one of them was written with string concatenation and `CInt(reader("Total"))`. The corrected shape is short enough to copy.

```vb
Option Strict On
Option Infer On
Imports System
Imports System.Collections.Generic
Imports System.Data
Imports System.Threading
Imports System.Threading.Tasks
Imports Microsoft.Data.SqlClient

Public NotInheritable Class OrderRepository
    Private ReadOnly _cs As String

    Public Sub New(connectionString As String)
        If connectionString Is Nothing Then Throw New ArgumentNullException(NameOf(connectionString))
        _cs = connectionString
    End Sub

    Public Async Function LoadPageAsync(customerId As Integer, offset As Integer,
                                        pageSize As Integer, ct As CancellationToken) _
                                        As Task(Of List(Of Order))
        If offset < 0 Then Throw New ArgumentOutOfRangeException(NameOf(offset))
        If pageSize <= 0 OrElse pageSize > 500 Then Throw New ArgumentOutOfRangeException(NameOf(pageSize))

        Const sql As String =
            "SELECT OrderId, Total, Currency, PlacedAt FROM dbo.Orders " &
            "WHERE CustomerId = @cid ORDER BY PlacedAt DESC, OrderId DESC " &
            "OFFSET @offset ROWS FETCH NEXT @take ROWS ONLY;"

        Dim results As New List(Of Order)(pageSize)
        Using conn As New SqlConnection(_cs)
            Await conn.OpenAsync(ct).ConfigureAwait(False)
            Using cmd As SqlCommand = conn.CreateCommand()
                cmd.CommandText = sql
                cmd.CommandTimeout = 15
                cmd.Parameters.Add("@cid", SqlDbType.Int).Value = customerId
                cmd.Parameters.Add("@offset", SqlDbType.Int).Value = offset
                cmd.Parameters.Add("@take", SqlDbType.Int).Value = pageSize
                Using reader As SqlDataReader = Await cmd.ExecuteReaderAsync(ct).ConfigureAwait(False)
                    While Await reader.ReadAsync(ct).ConfigureAwait(False)
                        results.Add(New Order With {
                            .Id = reader.GetInt64(0),
                            .Total = reader.GetDecimal(1),
                            .Currency = reader.GetString(2),
                            .PlacedAt = reader.GetDateTimeOffset(3)
                        })
                    End While
                End Using
            End Using
        End Using
        Return results
    End Function
End Class
```

Points that separate this from the legacy version it replaces:

- **`Microsoft.Data.SqlClient` for anything new.** `System.Data.SqlClient` is frozen, has no TLS 1.3 story worth relying on, and is not the package that receives fixes. Keep it only where a dependency pins it.
- **`AddWithValue` is banned.** It infers `SqlDbType` from the CLR type, so `nvarchar(4000)` versus `varchar(20)` produces a different plan per call and fills the plan cache with one-offs. Always `Add("@name", SqlDbType.X)` and set `Size`, `Precision` and `Scale` where they matter.
- **Typed getters, never indexers.** `reader.GetDecimal(1)` throws a clear `InvalidCastException` at the read; `CDec(reader("Total"))` goes through `Object`, boxes, and converts under `CurrentCulture`.
- **Order the projection to match the query.** Ordinal access is the fast path; `reader("Total")` does a name lookup per row per column.
- **`CommandBehavior.SequentialAccess`** when a row carries a `varbinary(max)` or `varchar(max)`; read the blob with `reader.GetStream(3)` and never materialise it in a `String`.
- **Transactions wrap both statements or neither.** `Using tx As SqlTransaction = conn.BeginTransaction(IsolationLevel.ReadCommitted)`, every `SqlCommand` in scope gets `.Transaction = tx`, `tx.Commit()` at the end, and a `Catch` that calls `tx.Rollback()` and rethrows. A `Using` alone does not roll back — it disposes, which rolls back only if nothing was committed.
- **Do the guard in the `WHERE` clause, not in code.** `UPDATE ... WHERE Id = @id AND Balance >= @amt` plus a rowcount check is atomic; a `SELECT` followed by an `UPDATE` is a lost update under concurrency.
- **`SqlBulkCopy` for loads over a few thousand rows**, with `BatchSize`, `BulkCopyTimeout` and a `DataTable` or `IDataReader` source; row-by-row `INSERT` in a loop is minutes instead of seconds.
- **`DataSet`/`DataAdapter` only where the app already speaks them.** They are a client-side cache with its own concurrency model and a 1990s change-tracking story; new code uses typed objects and a reader.
- **EF Core and Dapper both work from VB**, with one caveat each: EF Core's tooling (`dotnet ef migrations add`) generates C#, so migrations and `DbContext` scaffolding end up in a small C# project in the same solution — check the current release for the state of VB design-time support. Dapper has no tooling at all and takes VB lambdas and anonymous types without complaint.
- **`MultipleActiveResultSets=True` in a connection string is a smell**, usually papering over a reader left open while another command runs on the same connection.

## Migration: .NET Framework to modern .NET

The migration that matters is not "VB to C#", it is `.NET Framework 4.8` to `net10.0`, keeping VB. Both are supported paths; the second is cheaper and the work is in the framework-shaped parts.

Inventory first, with grep, because the cost is entirely in what you find:

```bash
rg -n --stats 'System\.Web|HttpContext\.Current|AppDomain|BinaryFormatter|System\.Runtime\.Remoting' src/
rg -n 'ConfigurationManager|My\.Settings|My\.Computer|Application\.DoEvents' src/
rg -n 'System\.Data\.SqlClient|System\.Web\.Services|WCF|ServiceHost' src/
rg -n 'Microsoft\.VisualBasic\.Compatibility|Interaction\.Shell|CreateObject' src/
rg -n 'Thread\.Abort|CodeAccessPermission|SecurityPermission' src/
```

Then the mechanical pass, in this order — each step must build before the next starts:

1. **Convert project files to SDK style.** `dotnet tool install -g try-convert` then `try-convert -w Legacy.sln`, or `dotnet tool install -g upgrade-assistant` and `upgrade-assistant upgrade Legacy.sln`, which handles both the project format and a first slice of the API changes. `Packages.config` becomes `PackageReference`; `packages.lock.json` gets committed.
2. **Retarget to `net10.0`**, or multi-target `<TargetFrameworks>net48;net10.0</TargetFrameworks>` while both must ship. `net10.0-windows` if WinForms/WPF is in the graph; `net10.0-windows` is still Windows-only but is the modern runtime.
3. **Turn on the switches** — `OptionStrict`, `OptionExplicit`, `OptionInfer`, `OptionCompare`, `TreatWarningsAsErrors` — because the compiler is now your inventory tool and every late-bound call site becomes a line in a diff.
4. **Replace the framework-shaped APIs**, one class at a time, with tests around each.

| .NET Framework | Modern .NET | Note |
|---|---|---|
| `System.Web`, Web Forms | ASP.NET Core minimal APIs or MVC | No drop-in path; Web Forms has no successor, the pages get rewritten |
| `HttpContext.Current` | `IHttpContextAccessor` injected | Global ambient state is gone by design |
| `ConfigurationManager.AppSettings` | `IConfiguration`, `appsettings.json`, options pattern | `app.config` transforms become environment variables and JSON |
| `BinaryFormatter` | `System.Text.Json` or a vetted serializer | Removed in .NET 9; it throws `PlatformNotSupportedException` and no switch brings it back |
| `AppDomain.CurrentDomain.SetData`, `GetData` | DI container, `AsyncLocal(Of T)` | There is one `AppDomain`; per-domain state has no meaning |
| `.NET Remoting`, WCF server | gRPC, or CoreWCF for a like-for-like port | Remoting has no replacement; WCF clients exist via `System.ServiceModel.*` packages |
| Code Access Security | none | Removed. Sandboxing is now a process or container boundary |
| `Thread.Abort` | `CancellationToken` | Cooperative only |
| `My.Computer`, `My.Settings` | `IConfiguration`, `Environment`, `ILogger` | `My` is generated for executables only, and is thin on modern .NET |
| `Microsoft.VisualBasic.Compatibility` | rewrite | VB6 shim, unsupported since .NET Framework |
| COM server (`<ComVisible>`) | `EnableComHosting` + `comhost.dll` | Windows only; the registration-free manifest changes shape |

Two VB-specific traps during the port. `Application.DoEvents` re-enters the message loop and is not available in a service — replace it with `Await`. And `Microsoft.VisualBasic.FileIO.TextFieldParser` survives on modern .NET, so CSV parsing code does not have to be rewritten; `Strings.*` helpers also survive but route through `Microsoft.VisualBasic` runtime frames, which is where profile time goes if they are in a loop.

A before/after for the configuration pattern, which is the single most common diff in these ports:

```vb
' before (.NET Framework, app.config)
Dim cs = ConfigurationManager.ConnectionStrings("Orders").ConnectionString
Dim timeout = Integer.Parse(ConfigurationManager.AppSettings("TimeoutSeconds"))

' after (modern .NET, appsettings.json + options)
Public Class OrdersOptions
    Public Property ConnectionString As String = ""
    Public Property TimeoutSeconds As Integer = 15
End Class

' in Program.Main / the host builder
builder.Services.Configure(Of OrdersOptions)(builder.Configuration.GetSection("Orders"))

' in the consumer
Public Sub New(options As IOptions(Of OrdersOptions), logger As ILogger(Of OrderRepository))
    _cs = options.Value.ConnectionString
    _timeout = options.Value.TimeoutSeconds
    _logger = logger
End Sub
```

The payoff is testability: an `IOptions(Of T)` is a value you can construct in a test, where `ConfigurationManager` reads a file that does not exist in CI.

## Style and conventions

VB's community conventions are old and consistent, and a legacy codebase will already have them. Match the file you are editing rather than importing a style guide.

- **PascalCase** for types, methods, properties, events, constants and enum members. **camelCase** for parameters and locals. **`_camelCase`** for private fields — this is the one place VB differs from the older `m_` prefix habit, and `dotnet format` can enforce it via `dotnet_naming_rule` in `.editorconfig`.
- **Interfaces get `I`**: `IOrderRepository`. **Async methods get `Async`**: `LoadOrdersAsync`. **Generic parameters get `T`**: `TKey`, `TValue`. **Attributes drop the suffix**: `<Serializable>`, not `<SerializableAttribute>`.
- **No Hungarian notation and no type characters.** `Dim sName$` and `Dim iCount%` parse and are legacy; delete them on sight. `strName` and `intCount` are the same mistake spelled out.
- **One `Imports` per namespace, alphabetised, project-level imports in the `.vbproj`** (`<Import Include="System.Threading.Tasks" />` for legacy projects). No aliasing unless two `Timer` types genuinely collide.
- **Implicit line continuation** is fine — the `_` at the end of a line is only needed before `As`, in a few attribute positions, and inside older XML literals. Do not sprinkle it.
- **`Region` blocks are not structure.** A 900-line class with `#Region "Helpers"` hides the fact that the helpers should be a separate file. Use partial classes for generated code, and nothing else.
- **XML doc comments on public API**: `''' <summary>` above the member, with `<param>`, `<returns>` and `<exception>` where they carry information. The compiler emits them into the XML doc file and the IDE shows them; a comment that restates the name is noise.
- **`Directory.Build.props` holds the settings, `.editorconfig` holds the style.** The first controls the compiler; the second controls the IDE and `dotnet format`. Put `dotnet_diagnostic.BC40000.severity = error` style promotions there so a rule cannot be quietly downgraded per-file.
- **`Select Case` over `ElseIf` chains**, `Using` over manual `Try`/`Finally`, `String.Format` or interpolation over `&` in a loop, and one blank line between members. The shape of a VB file is its readability argument.

```ini
# .editorconfig — the parts that change diffs
[*.vb]
indent_style = space
indent_size = 4
end_of_line = crlf
dotnet_sort_system_directives_first = true
dotnet_naming_rule.private_fields_underscore.severity = suggestion
dotnet_naming_rule.private_fields_underscore.symbols = private_fields
dotnet_naming_rule.private_fields_underscore.style = underscore_camel
dotnet_naming_symbols.private_fields.applicable_kinds = field
dotnet_naming_symbols.private_fields.applicable_accessibilities = private
dotnet_naming_style.underscore_camel.required_prefix = _
dotnet_naming_style.underscore_camel.capitalization = camel_case
dotnet_diagnostic.IDE0055.severity = warning
```

Line endings are `CRLF` on the Windows half of the ecosystem and `.gitattributes` should say so explicitly (`*.vb text eol=crlf`); a repo that flips between LF and CRLF shows every file as modified in `git diff` and buries the real change.

## Primary sources and version checks

- [Visual Basic documentation](https://learn.microsoft.com/en-us/dotnet/visual-basic/)
- [Annotated Visual Basic language strategy](https://learn.microsoft.com/en-us/dotnet/visual-basic/getting-started/strategy)
- [Visual Basic language reference](https://learn.microsoft.com/en-us/dotnet/visual-basic/language-reference/)
- [Visual Basic command-line compiler options](https://learn.microsoft.com/en-us/dotnet/visual-basic/reference/command-line-compiler/)
- [Overview of .NET source code analysis](https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/overview)
- [.NET releases, patches and support](https://learn.microsoft.com/en-us/dotnet/core/releases-and-support)
