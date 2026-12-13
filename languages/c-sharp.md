# C#

**एक नज़र में (हिंदी):** माइक्रोसॉफ्ट की आधुनिक भाषा — .NET पर चलती है, अब Linux और मैक पर भी। यूनिटी गेम्स और एंटरप्राइज़ ऐप्स की पहली पसंद।

| | |
|---|---|
| पहला रिलीज़ | 2000 (.NET, 2002) — Anders Hejlsberg, Microsoft |
| Paradigm | Object-oriented, with functional and generic features; async-first |
| Typing | Static, strong, nominal with inference |
| Memory | Garbage collected (generational); `struct` values on the stack |
| File extension | `.cs, .csx, .razor` |
| Current version | C# 14 / .NET 10 (2025–26) |
| TIOBE, Dec 2026 | 5 (2.99%) |

## 1. What it is and where it is used

C# is a modern, expressive language on the .NET runtime: properties, LINQ, async/await, pattern matching, records and nullable reference types. It is the main language for Windows desktop, Unity games and a large share of enterprise web APIs.

**Used for:** enterprise web APIs (ASP.NET Core), Windows desktop (WPF, WinUI), Unity games, Azure services, Blazor web apps, tooling.

## 2. Syntax foundations

```c#
using System;
using System.Linq;
using System.Collections.Generic;

public record Order(string Id, decimal Amount, string Status);

public static class Billing
{
    private const decimal Gst = 0.18m;

    public static decimal Total(IEnumerable<Order> orders) =>
        orders.Where(o => o.Status != "cancelled")
              .Sum(o => o.Amount) * (1 + Gst);

    public static void Main()
    {
        var orders = new List<Order> { new("A1", 1000m, "paid"), new("A2", 500m, "cancelled") };
        Console.WriteLine($"Total: {Total(orders):F2}");
    }
}
```

Properties, records and expression-bodied members cut boilerplate. LINQ turns queries into method chains. `async`/`await` is built into the language and the runtime. Nullable reference types (`string?`) make null a compile-time concern.

## 3. Syntax highlighting — this language's tokens

How C# source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in C# | Colour |
|---|---|---|
| Keyword | `class, record, public, using` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, await, if, yield` | #C586C0 mauve / #C678DD purple |
| String | `$"Total: {x}"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18m` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `Total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Billing` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `orders` | #9CDCFE light blue / #E06C75 red |
| Operator | `=>` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Interpolated-string holes are coloured as code inside a string in good themes. `var` is a contextual keyword; attributes in square brackets get a decorator colour.

## 4. Strengths

- Excellent language design: records, pattern matching, LINQ, async.
- One runtime for web, desktop, mobile, games and cloud.
- Superb tooling in Visual Studio and Rider, with a first-class debugger.
- Strong performance for a managed language, ahead-of-time compilation available.
- Nullability annotations catch a whole class of bugs at compile time.

## 5. Weaknesses and traps

- Historically Windows-centric; cross-platform works but the culture still leans Microsoft.
- Share of attention is falling — C# dropped below 3% on TIOBE in December 2026.
- Heavy frameworks and DI containers can obscure simple programs.
- Licensing and cloud tie-in concerns for some organisations.
- Fewer open-source libraries than JavaScript or Python.

## 6. Common mistakes

- Ignoring nullable warnings and dereferencing a null anyway.
- Using `async void` outside event handlers.
- Blocking on async with `.Result` or `.Wait()` — classic deadlock.
- Over-using `dynamic` or reflection where generics would do.
- Forgetting `decimal` for money and using `double`.

## 7. Best practices in 2026

- Enable nullable reference types and treat warnings as errors.
- Use records for DTOs, `readonly struct` for small values, `decimal` for money.
- Prefer `IReadOnlyList<T>` and immutable collections in public APIs.
- Use `HttpClientFactory`, `IAsyncEnumerable` and cancellation tokens properly.
- Test with xUnit and Testcontainers; run `dotnet format` and analyzers in CI.
- Keep up with the yearly release; the language improves fast.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Runtime | .NET 10, Mono, Unity |
| Web | ASP.NET Core, Blazor, Minimal APIs |
| Desktop | WPF, WinUI 3, MAUI, Avalonia |
| Testing | xUnit, NUnit, Moq, Testcontainers |
| Tooling | Visual Studio, Rider, `dotnet` CLI |
| Packages | NuGet |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the C# idiom: LINQ, async/await, records and nullable reference types | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you build enterprise APIs, Windows or cross-platform desktop apps, or Unity games, and want strong tooling.
- **Avoid when:** Linux-first infrastructure tooling or tiny scripts where Go, Python or Bash are simpler.
- **Compared with:** close to Java in role but more modern in features; less verbose than Java; slower to start than Go; more productive than C++ for application code.
