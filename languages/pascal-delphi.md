# Pascal / Delphi

**एक नज़र में (हिंदी):** सिखाने के लिए बनी, फिर Windows ऐप्स की रानी बनी (Delphi)। Object Pascal आज भी फास्ट नेटिव Windows ऐप्स देता है।

| | |
|---|---|
| पहला रिलीज़ | 1970 (Pascal); Delphi 1995; Free Pascal/Lazarus ongoing — Niklaus Wirth (Pascal); Borland (Delphi) |
| Paradigm | Imperative, structured, then object-oriented (Object Pascal) |
| Typing | Static, strong, with ranges and sets |
| Memory | Manual on classic Pascal; reference counting and manual in Delphi |
| File extension | `.pas, .pp, .dpr, .lpr` |
| Current version | Delphi 12–13 (2025–26); Free Pascal 3.2+ |
| TIOBE, Dec 2026 | 20 (0.88%) as Delphi/Object Pascal |

## 1. What it is and where it is used

Pascal was designed as a small, structured teaching language — `begin`/`end`, strong typing, no `goto` culture. Delphi extended it into a fast native Windows application builder with a visual designer, and Free Pascal/Lazarus keeps it alive cross-platform.

**Used for:** Windows desktop business apps, point-of-sale and industrial software, legacy enterprise tools, teaching structured programming, embedded (Free Pascal).

## 2. Syntax foundations

```pascal---delphi
program Billing;
{$mode objfpc}
uses SysUtils;

const GST = 0.18;

var
  Amounts: array[1..2] of Double = (1000.0, 500.0);
  Total, Sum: Double;
  i: Integer;
begin
  Sum := 0;
  for i := Low(Amounts) to High(Amounts) do
    Sum := Sum + Amounts[i];
  Total := Sum * (1 + GST);
  WriteLn(Format('Total: %.2f', [Total]));
end.
```

Blocks are `begin ... end`; statements end with semicolons. Declarations come before code in a `var`/`const` section. Assignment is `:=`, comparison is `=`. Arrays can be 1-based by declaration.

## 3. Syntax highlighting — this language's tokens

How Pascal / Delphi source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Pascal / Delphi | Colour |
|---|---|---|
| Keyword | `program, const, var, begin` | #569CD6 blue / #C678DD purple |
| Control keyword | `if, then, else, for` | #C586C0 mauve / #C678DD purple |
| String | `'Total: %.2f'` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `Format` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `TForm` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `Sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `:=` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: `:=` assignment versus `=` comparison is the token distinction that matters most in Pascal; `begin`/`end` pairs give the block structure its rhythm.

## 4. Strengths

- Very clear, structured syntax — excellent for teaching.
- Delphi compiles to fast native code with a rich visual designer.
- Free Pascal and Lazarus are open source and cross-platform.
- Strong typing with ranges and sets catches errors.
- Huge body of legacy business software still maintained.

## 5. Weaknesses and traps

- Small modern ecosystem and few new libraries.
- Delphi licensing is expensive.
- Not a web or cloud language.
- Legacy code often ignores modern practices.
- Limited hiring pool.

## 6. Common mistakes

- Confusing `:=` (assign) with `=` (compare).
- Mixing classic Pascal and Object Pascal dialects.
- Leaking objects — Delphi has no GC for classes.
- Ignoring range checks and overflowing integers.
- Porting code without checking 0-based vs 1-based arrays.

## 7. Best practices in 2026

- Use `try...finally`/`try...except` for resource safety.
- Enable range and overflow checking in debug builds.
- Use Free Pascal for new hobby or cross-platform work; Delphi for Windows commercial.
- Separate UI from logic in Delphi units.
- Write DUnit tests; keep units small.
- Keep third-party components pinned and licensed correctly.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Compilers | Delphi, Free Pascal, Lazarus IDE |
| Packages | GetIt, Lazarus packages |
| Testing | DUnit, DUnitX, FPCUnit |
| UI | VCL (Windows), LCL (cross-platform) |
| Docs | Free Pascal reference, Delphi docwiki |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Pascal idiom: begin/end blocks, strong types and unit structure | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you maintain Windows business software in Delphi, teach programming basics, or want a fast native desktop tool.
- **Avoid when:** web services, cross-platform mobile, or new projects needing modern libraries.
- **Compared with:** clearer than C for beginners; faster to build desktop UIs than Java; far smaller ecosystem than C# or Python.
