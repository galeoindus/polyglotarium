# F# — A to Z (complete reference)

**एक नज़र में (हिंदी):** F# में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 30 |
| Operators and punctuation | 13 |
| Number / literal forms | 10 |
| Data types | 11 |
| Built-ins listed | 9 |
| Official reference | https://learn.microsoft.com/en-us/dotnet/fsharp/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Literal / constant | #569CD6 blue / #D19A66 orange |

F# is functional-first on .NET: immutable by default, pipelines with `|>`, discriminated unions and type inference.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `async` | Keyword | Asynchronous workflow | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do` | Control keyword | Start a loop body | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `elif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `finally` | Control keyword | Always-run block | #C586C0 mauve / #C678DD purple |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Match-based function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `inline` | Modifier / annotation | Copy the body into the caller | #569CD6 blue / #E06C75 red |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Bind a value or function | #569CD6 blue / #C678DD purple |
| `let mutable` | Keyword | Mutable binding | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Control keyword | Pattern match | #C586C0 mauve / #C678DD purple |
| `member` | Keyword | Member of a type | #569CD6 blue / #C678DD purple |
| `module` | Keyword | Group definitions | #569CD6 blue / #C678DD purple |
| `mutable` | Modifier / annotation | Allow mutation | #569CD6 blue / #E06C75 red |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `namespace` | Keyword | Named scope | #569CD6 blue / #C678DD purple |
| `None` | Literal / constant | Empty option | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `open` | Keyword | Bring names into scope | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `raise` | Control keyword | Raise an exception | #C586C0 mauve / #C678DD purple |
| `rec` | Modifier / annotation | Allow recursion | #569CD6 blue / #E06C75 red |
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Some` | Literal / constant | Present value of an option | #569CD6 blue / #D19A66 orange |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |
| `type` | Keyword | Define a type | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `use` | Keyword | Dispose at scope exit | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |
| `with` | Control keyword | Start the match branches | #C586C0 mauve / #C678DD purple |
| `with (exception)` | Control keyword | Handle an exception | #C586C0 mauve / #C678DD purple |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yield` | Control keyword | Produce from a sequence expression | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic; `m` suffix makes a decimal | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Structural equality | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `\|>` | Operator | Forward pipe | #D4D4D4 grey / #56B6C2 cyan |
| `<\|` | Operator | Backward pipe | #D4D4D4 grey / #56B6C2 cyan |
| `>>` | Operator | Composition | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function type | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Pattern alternatives or union cases | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Prepend to a list | #D4D4D4 grey / #56B6C2 cyan |
| `<-` | Operator | Assignment to a mutable | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Definition or equality in patterns | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 32-bit | #569CD6 blue / #D19A66 orange |
| `42L` | int64 | #569CD6 blue / #D19A66 orange |
| `42.0` | float, 64-bit | #569CD6 blue / #D19A66 orange |
| `0.18m` | decimal, exact — use for money | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `1_000` | Digit separator | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `"""text"""` | Triple-quoted string | #569CD6 blue / #D19A66 orange |
| `()` | Unit | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | 32-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `int64` | 64-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `float` | 64-bit floating point | #4EC9B0 teal / #E5C07B yellow |
| `decimal` | Exact decimal, use for money | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `char / string` | Character and text | #4EC9B0 teal / #E5C07B yellow |
| `list` | Immutable linked list | #4EC9B0 teal / #E5C07B yellow |
| `array` | Mutable fixed-size array | #4EC9B0 teal / #E5C07B yellow |
| `seq` | Lazy sequence | #4EC9B0 teal / #E5C07B yellow |
| `option / result` | Optional and fallible | #4EC9B0 teal / #E5C07B yellow |
| `record / union` | Named fields and alternatives | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `failwith` | Built-in function | Raise an exception | #DCDCAA yellow / #61AFEF blue |
| `fst / snd` | Built-in function | First and second of a pair | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `id` | Built-in function | Identity function | #DCDCAA yellow / #61AFEF blue |
| `ignore` | Built-in function | Discard a returned value | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `List.map` | Built-in function | Transform a list | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `printfn` | Built-in function | Formatted print with a newline | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Seq.filter` | Built-in function | Filter a sequence | #DCDCAA yellow / #61AFEF blue |
| `sprintf` | Built-in function | Build a formatted string | #DCDCAA yellow / #61AFEF blue |
| `string` | Built-in function | Convert to text | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.fs`, `.fsx` scripts, `.fsi` signatures |
| Encoding | UTF-8 |
| Comment | `//`, `(* *)` nested |
| Build | dotnet CLI, FAKE, paket |
| Entry point | Top-level code or `[<EntryPoint>]` |

## Part 7 — What the machine actually runs

F# compiles to .NET IL and is JIT-compiled by the CLR, so it runs at the same speed as C# for the same algorithms. `int` is 32-bit two's complement with silent overflow; `int64` is 64-bit. `decimal` is the exact 128-bit type and is the only safe choice for currency. Discriminated unions compile down to classes with a tag.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Microsoft.FSharp.Core` | Operators, Option, Result, Choice, tuples |
| `FSharp.Collections` | List, Array, Seq, Map, Set |
| `FSharp.Control` | Async, Task, Lazy, event handling |
| `FSharp.Core.Printf` | printfn, sprintf, formatted output |
| `System` | Core .NET types through interop |
| `System.IO` | Files, directories, streams |
| `System.Net.Http` | HTTP client |
| `System.Text.Json` | JSON serialisation |
| `System.Collections.Generic` | List, Dictionary, HashSet |
| `System.Threading.Tasks` | Task-based async interop |
| `FSharp.Data` | CSV, JSON, XML, HTML type providers |
| `FSharp.Charting / Plotly.NET` | Charting |
| `Expecto / xUnit` | Testing frameworks |
