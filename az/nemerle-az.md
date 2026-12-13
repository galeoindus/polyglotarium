# Nemerle — A to Z (complete reference)

**एक नज़र में (हिंदी):** Nemerle में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 24 |
| Operators and punctuation | 11 |
| Number / literal forms | 8 |
| Data types | 10 |
| Built-ins listed | 6 |
| Official reference | https://github.com/rsdn/nemerle |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Nemerle brought pattern matching, variants and macros to .NET before C# had them. Development has largely stalled.

---

## Part 1 — Keywords, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `catch` | Control keyword | Handle an exception | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `def` | Keyword | Bind a value or function | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `foreach` | Control keyword | Iterate a collection | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `interface` | Keyword | Behaviour contract | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `macro` | Keyword | Compile-time code generation | #569CD6 blue / #C678DD purple |
| `match` | Control keyword | Pattern match | #C586C0 mauve / #C678DD purple |
| `module` | Keyword | Group definitions | #569CD6 blue / #C678DD purple |
| `mutable` | Modifier / annotation | Allow mutation | #569CD6 blue / #E06C75 red |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `namespace` | Keyword | Named scope | #569CD6 blue / #C678DD purple |
| `null` | Literal / constant | No reference | #569CD6 blue / #D19A66 orange |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `struct` | Type / class | Value type | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `throw` | Control keyword | Throw an exception | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `using` | Keyword | Import names | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `variant` | Type / class | Algebraic data type | #4EC9B0 teal / #E5C07B yellow |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |
| `with` | Control keyword | Start the branches | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Lambda arrow | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Match arm | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Variant case separator | #D4D4D4 grey / #56B6C2 cyan |
| `: ` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 32-bit | #569CD6 blue / #D19A66 orange |
| `42L` | long | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | double | #569CD6 blue / #D19A66 orange |
| `0.18` | double | #569CD6 blue / #D19A66 orange |
| `0.18m` | decimal, exact | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `$var` | String interpolation | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | 32-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `long` | 64-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `float / double` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `decimal` | Exact decimal | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `list / array` | Immutable list and fixed array | #4EC9B0 teal / #E5C07B yellow |
| `tuple` | Fixed group | #4EC9B0 teal / #E5C07B yellow |
| `variant` | Algebraic data type | #4EC9B0 teal / #E5C07B yellow |
| `option` | Some or None | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `assert` | Built-in function | Fail if a condition is false | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ignore` | Built-in function | Discard a returned value | #DCDCAA yellow / #61AFEF blue |
| `int.Parse` | Built-in function | Text to integer | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `printf` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |
| `printfn` | Built-in function | Formatted output with a newline | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `string.Format` | Built-in function | Build a formatted string | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.n` |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Runtime | .NET and Mono |
| Status | Dormant |

## Part 7 — What the machine actually runs

Nemerle compiles to .NET IL and is JIT-compiled by the CLR, so it runs at C# speed. Macros expand at compile time into ordinary IL. `int` is 32-bit two's complement with silent overflow; `decimal` is the exact 128-bit type and the correct one for money.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Nemerle.Core` | Core types and functions |
| `Nemerle.Collections` | List, Map, Set |
| `Nemerle.IO` | printf and formatted output |
| `Nemerle.Linq` | LINQ expressions |
| `Nemerle.Imperative` | Loops and mutable helpers |
| `Nemerle.Text` | String helpers |
| `Nemerle.Macros` | Macro definitions |
| `System.*` | .NET base class library through interop |
