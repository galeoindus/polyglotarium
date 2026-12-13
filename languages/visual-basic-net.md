# Visual Basic (.NET)

**एक नज़र में (हिंदी):** पढ़ने में आसान, Windows और Office ऑटोमेशन में आज भी मज़बूत। VB6 से VB.NET तक का सफ़र।

| | |
|---|---|
| पहला रिलीज़ | 1991 (VB1); VB.NET in 2002 — Microsoft (Alan Cooper's prototype lineage) |
| Paradigm | Object-oriented (VB.NET), event-driven, RAD |
| Typing | Static with `Option Strict`; dynamic if disabled |
| Memory | Garbage collected (.NET) |
| File extension | `.vb, .vbproj, .bas (classic)` |
| Current version | VB.NET 16.x on .NET; Microsoft has frozen new features but supports it |
| TIOBE, Dec 2026 | 11 (1.57%) for the Visual Basic family |

## 1. What it is and where it is used

Visual Basic made Windows programming approachable: drag a form, double-click a button, write a line. VB.NET moved it onto the .NET runtime with real classes, but Microsoft has stopped adding features — it is a maintenance language now.

**Used for:** legacy Windows business apps, Office and Excel automation (VBA), internal tools, small desktop utilities, migration projects.

## 2. Syntax foundations

```visual-basic-net
Module Billing
    Const Gst As Double = 0.18

    Function Total(amounts As IEnumerable(Of Double)) As Double
        If Not amounts.Any() Then Throw New ArgumentException("no orders")
        Return amounts.Sum() * (1 + Gst)
    End Function

    Sub Main()
        Dim amounts = {1000.0, 500.0}
        Console.WriteLine($"Total: {Total(amounts):F2}")
    End Sub
End Module
```

`Dim` declares, `Sub`/`Function` define procedures, `End` closes blocks. VB is case-insensitive. `Option Strict On` should be set in every project to catch type errors.

## 3. Syntax highlighting — this language's tokens

How Visual Basic (.NET) source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Visual Basic (.NET) | Colour |
|---|---|---|
| Keyword | `Dim, Function, Sub, Const` | #569CD6 blue / #C678DD purple |
| Control keyword | `Return, If, Throw, For` | #C586C0 mauve / #C678DD purple |
| String | `"no orders"` | #CE9178 orange / #98C379 green |
| Comment | `' note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `Total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Module` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amounts` | #9CDCFE light blue / #E06C75 red |
| Operator | `&` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: VB is case-insensitive, so themes often colour keywords regardless of case — one reason it looks unusual beside C-family code. Comments use an apostrophe.

## 4. Strengths

- Very approachable syntax for beginners and non-programmers.
- Excellent for Windows desktop and Office automation (VBA).
- Full .NET library access.
- Large body of existing business applications.
- Good tooling in Visual Studio.

## 5. Weaknesses and traps

- Microsoft has frozen language development.
- Smaller community and fewer new libraries than C#.
- Legacy VB6 code is a migration burden.
- Case-insensitivity and old idioms encourage sloppy code.
- Rarely chosen for new projects.

## 6. Common mistakes

- Leaving `Option Strict Off` and losing type safety.
- Using `On Error Resume Next` and hiding failures.
- Mixing VB6 patterns into .NET code.
- Assuming `=` compares in all contexts (it assigns; `Is` compares references).
- Building new features on a language that will not evolve.

## 7. Best practices in 2026

- Set `Option Strict On` and `Option Explicit On` project-wide.
- Use `Try`/`Catch` and structured error handling.
- Write tests with xUnit or NUnit against the .NET assemblies.
- Plan migration to C# for anything long-lived.
- Keep Office macros small and clearly documented.
- Use `StringBuilder` and parameterised SQL, as in any .NET language.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| IDE | Visual Studio, VS Code |
| Runtime | .NET Framework, .NET 8+ |
| Office | VBA, VSTO, Office Scripts |
| Testing | xUnit, NUnit, MSTest |
| Migration | SharpDevelop converters, manual ports |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the VB idiom: event-driven forms and .NET library calls | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you maintain existing VB applications or automate Office with VBA.
- **Avoid when:** any new development — choose C# or TypeScript.
- **Compared with:** easier to read than C# but no longer evolving; VB6 is a different, dead-end dialect.
