# Choosing a language

Taste is the last input, not the first. Work down this list; stop at the first hard constraint.

## 1. The constraint ladder

| Order | Question | What it eliminates |
|---|---|---|
| 1 | Where does this run? Browser, phone, server, chip, database, spreadsheet | Everything that cannot target it |
| 2 | What must it never do? Lose money, lose data, crash, block | Languages whose defaults make that likely |
| 3 | Who maintains it in two years? | Languages nobody on the team knows |
| 4 | What must it talk to? | Ecosystems with poor bindings for it |
| 5 | What is the performance ceiling? | Interpreted languages in a hot loop |
| 6 | What does the team already know? | Everything else |
| 7 | What is fashionable? | Nothing. This is the tie-breaker at most |

If steps 1–6 leave two candidates, choose the one the team can debug at 2 a.m.

## 2. By task

| Task | First choice | Also good | Avoid |
|---|---|---|---|
| Web front end | TypeScript | JavaScript, Svelte | Anything that needs a plugin |
| Web back end | Python (FastAPI), Go, TypeScript | Java, C#, PHP, Ruby | Client-side languages for server logic |
| Data science / ML | Python | R, Julia | Java for research iteration |
| Statistics, reporting | R, Python | Stata, SAS | Spreadsheets beyond a page |
| Android | Kotlin | Java, Flutter | — |
| iOS / macOS | Swift | Objective-C (legacy) | — |
| Cross-platform mobile | Dart (Flutter) | Kotlin Multiplatform | — |
| Systems, drivers, kernels | C, Rust | C++, Zig, Ada | Python, JavaScript |
| Firmware | C, C++ | Rust, MicroPython | — |
| Cloud services, DevOps | Go | Python, Rust | — |
| Scripts, automation | Bash, Python | PowerShell on Windows | Bash beyond 200 lines |
| Data engineering | Python, SQL | Scala + Spark | — |
| Databases | SQL | PL/pgSQL, T-SQL | Application-side joins at scale |
| Games | C# (Unity), C++ (Unreal) | GDScript, Rust | — |
| Desktop | C# (.NET), TypeScript (Tauri) | Java, Python, Rust | — |
| HPC | C++, Fortran, Rust | Julia, CUDA | Python except as glue |
| LLM apps, agents | Python, TypeScript | Go | — |
| Smart contracts | Solidity, Rust | Move, Vyper, Cairo | — |
| Hardware design | Verilog, SystemVerilog | VHDL, Chisel | — |
| Teaching beginners | Scratch, Python | Blockly | Pointers on day one |
| Formal verification | Lean, Coq, TLA+ | Agda, Idris | — |

## 3. Migration: when you move between languages

Moving code between languages is not translation; it is re-deciding every type. Check these six before writing a line.

| Question | What changes |
|---|---|
| Integer width and overflow | C wraps silently, Rust panics in debug, Python never overflows |
| Decimal exactness | Java `BigDecimal`, C# `decimal`, SQL `NUMERIC`, Raku `Rat` are exact; most `float`/`double` are not |
| String encoding | Go counts bytes, Swift counts grapheme clusters, Java counts UTF-16 units |
| Error mechanism | Exceptions, error values, result types, panics — pick the target's, not the source's |
| Null | Optional types, nullable types, `nil`, `undefined`, `None` — four different meanings |
| Concurrency model | Threads, goroutines, actors, async/await change the shape of the code, not just the syntax |

`python3 scripts/lookup.py --lang <target> --part 7` gives the target's numeric truth in one screen.

## 4. Signals that a language choice is wrong

- You are writing a framework on day one.
- The first dependency list is longer than the first module.
- Nobody on the team can name the language's debugger.
- You are choosing it because a blog post benchmarked it.
- The answer to "how do we hire for this" is "we will figure it out".

## 5. Signals that it is right

- A working prototype exists in a day.
- The standard library covers the first three features (check Part 8).
- The failure mode of the language matches the failure you cannot afford.
- Someone on the team has shipped and maintained it before.
