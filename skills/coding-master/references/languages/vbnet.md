# VB.NET

## Snapshot
Statically typed .NET language with verbose syntax, `Option Strict`/`Option Explicit` controlling how much safety you get, `On Error` legacy versus `Try/Catch` modern, arrays are 0-based but `LBound`/`UBound` habits linger. Almost always legacy business code on .NET Framework or a ported .NET app.

## Commands
```bash
dotnet build -warnaserror
dotnet test
dotnet format
vbc /optionstrict+ /optionexplicit+ /warnaserror+ File.vb
```

## The three project settings that prevent most bugs
```vb
Option Strict On        ' no implicit narrowing conversions
Option Explicit On      ' no undeclared variables
Option Compare Binary   ' not Text (case-insensitive string compare)
```
Put them in the `.vbproj` (`<OptionStrict>On</OptionStrict>`) so they apply to every file.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `Option Strict Off` implicit conversion | silent data loss (`Double` → `Integer`) | turn it on |
| `Option Compare Text` | `"a" = "A"` is True | `Option Compare Binary`, explicit `StringComparer` |
| `On Error Resume Next` | errors silently skipped | `Try/Catch` with logging |
| `Nothing` vs `DBNull` | `NullReferenceException` / wrong comparisons | `IsNothing`, `IsDBNull` |
| `=` vs `Is` for objects | reference comparison surprise | `Is` for objects, `Equals` for values |
| `And`/`Or` vs `AndAlso`/`OrElse` | both sides always evaluated (null deref) | `AndAlso`/`OrElse` |
| 1-based `Mid`/`InStr` vs 0-based `Substring` | off-by-one | use the .NET string methods consistently |
| Late binding (`Object` variables) | runtime `MissingMemberException` | type the variables |
| `Exit Sub` inside a `Try` with a `Finally` | surprising control flow | restructure |
| Unclosed `SqlConnection` | pool exhaustion | `Using` blocks |
| `Date.Now` | timezone bugs | `DateTimeOffset.UtcNow` |
| `Double` for money | rounding | `Decimal` |

## Debugging
Visual Studio debugger with Edit-and-Continue; `Debug.WriteLine` for output. `Try/Catch` with `ex.ToString()` for the full stack including inner exceptions. `Option Strict On` first — most "impossible" VB bugs are implicit conversions or late binding. Watch window on the actual runtime types, not the declared ones.

## Error decoder
`NullReferenceException` → a `Nothing` deref. `InvalidCastException` with `Option Strict Off` → an implicit conversion that was not valid. `MissingMemberException` → late binding to a wrong member. `System.DBNull cannot be cast` → reading a null column without `IsDBNull`. Full table: `../core/error-message-decoder.md`.

## Performance
`dotnet-trace`/`dotnet-counters`. Wins: `StringBuilder` over `&` concatenation in loops, `List(Of T)` over `ArrayList`, `Using` for connections, avoid late binding in hot paths, `AsNoTracking` in EF queries, and `Option Strict On` (it also enables better codegen).

## Review checklist
1. `Option Strict On`, `Option Explicit On`, `Option Compare Binary` in the project file.
2. `Try/Catch` with logging; no `On Error Resume Next`.
3. `AndAlso`/`OrElse` everywhere; `And`/`Or` only for bitwise.
4. `Using` for every `IDisposable`.
5. `Decimal` for money; `DateTimeOffset` for time.
6. Typed variables, no late binding in new code.
7. String indexing consistent (no mixing `Mid` and `Substring`).
8. Build with `-warnaserror` clean.
