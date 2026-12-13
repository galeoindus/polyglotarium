# Roc — A to Z (complete reference)

**एक नज़र में (हिंदी):** Roc में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 24 |
| Operators and punctuation | 11 |
| Number / literal forms | 8 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://www.roc-lang.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Roc aims to combine Elm-style ergonomics with native performance: a pure functional core and platform hosts that provide effects.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `app` | Keyword | Declare a platform application | #569CD6 blue / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Bool` | Type / class | Boolean | #4EC9B0 teal / #E5C07B yellow |
| `Bool.false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `Bool.true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `crash` | Control keyword | Abort with a message | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `dbg` | Built-in function | Print a debug value | #DCDCAA yellow / #61AFEF blue |
| `Dec` | Type / class | Exact decimal | #4EC9B0 teal / #E5C07B yellow |
| `Dict` | Type / class | Hash map | #4EC9B0 teal / #E5C07B yellow |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `expect` | Keyword | Declare a test expectation | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `F32 / F64` | Type / class | Floating point | #4EC9B0 teal / #E5C07B yellow |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `I8 / I16 / I32 / I64` | Type / class | Signed integers | #4EC9B0 teal / #E5C07B yellow |
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `imports` | Keyword | List imported modules | #569CD6 blue / #C678DD purple |
| `interface` | Keyword | Declare what a module exposes | #569CD6 blue / #C678DD purple |
| `is` | Control keyword | Start the branches | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `List` | Type / class | Sequence of values | #4EC9B0 teal / #E5C07B yellow |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `package` | Keyword | Declare a package | #569CD6 blue / #C678DD purple |
| `provides` | Keyword | List provided types and functions | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `requires` | Keyword | List required platform capabilities | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Str` | Type / class | UTF-8 text | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `U8 / U16 / U32 / U64` | Type / class | Unsigned integers | #4EC9B0 teal / #E5C07B yellow |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Pattern match | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic; `/` is float division | #D4D4D4 grey / #56B6C2 cyan |
| `//` | Operator | Integer division | #D4D4D4 grey / #56B6C2 cyan |
| `%` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `\|>` | Operator | Pipe | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function type | #D4D4D4 grey / #56B6C2 cyan |
| `\x ->` | Operator | Lambda | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Cons onto a list | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | I64 by default | #569CD6 blue / #D19A66 orange |
| `42u8` | Explicitly sized unsigned | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | F64 | #569CD6 blue / #D19A66 orange |
| `0.18` | F64 | #569CD6 blue / #D19A66 orange |
| `1_000` | Digit separator | #569CD6 blue / #D19A66 orange |
| `"text"` | Str | #569CD6 blue / #D19A66 orange |
| `'A'` | Character code | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `I8..I64 / U8..U64` | Fixed-width integers | #4EC9B0 teal / #E5C07B yellow |
| `F32 / F64` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `Dec` | Exact decimal | #4EC9B0 teal / #E5C07B yellow |
| `Bool` | Bool.true or Bool.false | #4EC9B0 teal / #E5C07B yellow |
| `Str` | UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `List` | Immutable sequence | #4EC9B0 teal / #E5C07B yellow |
| `Dict / Set` | Key-value and unique collections | #4EC9B0 teal / #E5C07B yellow |
| `Result` | Ok or Err | #4EC9B0 teal / #E5C07B yellow |
| `Box` | Heap-allocated value | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `dbg` | Built-in function | Print a debug value | #DCDCAA yellow / #61AFEF blue |
| `Dict.get` | Built-in function | Read a map key | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `List.keep_if` | Built-in function | Filter a list | #DCDCAA yellow / #61AFEF blue |
| `List.map` | Built-in function | Transform a list | #DCDCAA yellow / #61AFEF blue |
| `List.sum` | Built-in function | Total of a list | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Num.to_str` | Built-in function | Number to text | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Str.concat` | Built-in function | Join strings | #DCDCAA yellow / #61AFEF blue |
| `Str.split` | Built-in function | Split text | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.roc` |
| Encoding | UTF-8 |
| Comment | `#` |
| Tooling | roc CLI, basic-cli platform |
| Status | Pre-1.0, API churn expected |

## Part 7 — What the machine actually runs

Roc compiles through LLVM to native machine code, with memory managed by reference counting that the compiler inserts. `I64` is two's complement and **panics on overflow** rather than wrapping, which is a deliberate safety choice; `Dec` is an exact decimal type for money. Effects come from the platform, so a pure function can never do I/O by accident.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Str` | String type with concat, split, count_utf8_bytes |
| `List` | map, keep_if, walk, sum, sort |
| `Dict` | Key-value map |
| `Set` | Unique values |
| `Result` | Ok or Err |
| `Num` | Numeric helpers: to_str, abs, compare |
| `Bool` | Boolean values |
| `Box` | Heap-allocated value |
| `Json` | JSON parsing and serialisation |
| `Path / File` | File access, from the basic-cli platform |
| `Cmd` | Command-line arguments and output |
| `Task` | Asynchronous effects |
