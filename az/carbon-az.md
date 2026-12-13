# Carbon — A to Z (complete reference)

**एक नज़र में (हिंदी):** Carbon में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 26 |
| Operators and punctuation | 11 |
| Number / literal forms | 7 |
| Data types | 8 |
| Built-ins listed | 5 |
| Official reference | https://docs.carbon-lang.dev/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Carbon is an experimental successor to C++, not production-ready in 2026. Its design centre is bidirectional C++ interop.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `alias` | Keyword | Type alias | #569CD6 blue / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `base` | Keyword | Base class in a class definition | #569CD6 blue / #C678DD purple |
| `bool` | Type / class | Boolean | #4EC9B0 teal / #E5C07B yellow |
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `choice` | Type / class | Sum type, like an enum with data | #4EC9B0 teal / #E5C07B yellow |
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `extends` | Keyword | Inherit or extend | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `f64` | Type / class | 64-bit floating point | #4EC9B0 teal / #E5C07B yellow |
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `fn` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `i32 / i64` | Type / class | Fixed-width signed integers | #4EC9B0 teal / #E5C07B yellow |
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `impl` | Keyword | Implement an interface | #569CD6 blue / #C678DD purple |
| `import` | Keyword | Load a library | #569CD6 blue / #C678DD purple |
| `interface` | Keyword | Declare an interface | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Immutable binding | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Control keyword | Pattern match | #C586C0 mauve / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `namespace` | Keyword | Named scope | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `String` | Type / class | Text type | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Mutable binding | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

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
| `->` | Operator | Return type | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Match arm | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Namespace separator | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | Member access | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | i32 by default | #569CD6 blue / #D19A66 orange |
| `42 as i64` | Explicit type conversion | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `3.14` | f64 | #569CD6 blue / #D19A66 orange |
| `0.18` | f64 | #569CD6 blue / #D19A66 orange |
| `"text"` | String literal | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `i8..i128` | Signed integers of fixed width | #4EC9B0 teal / #E5C07B yellow |
| `u8..u128` | Unsigned integers | #4EC9B0 teal / #E5C07B yellow |
| `f16 / f32 / f64` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `String` | Text type | #4EC9B0 teal / #E5C07B yellow |
| `array / slice` | Fixed and dynamic sequences | #4EC9B0 teal / #E5C07B yellow |
| `Optional` | Present or absent value | #4EC9B0 teal / #E5C07B yellow |
| `choice` | Sum type with payloads | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abs` | Built-in function | Absolute value | #DCDCAA yellow / #61AFEF blue |
| `Allocator.New` | Built-in function | Allocate memory | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `min / max` | Built-in function | Smaller and larger of two values | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Print` | Built-in function | Write to standard output | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ReadInt` | Built-in function | Read an integer from input | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.carbon` |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Status | Experimental; not for production |

## Part 7 — What the machine actually runs

Carbon compiles through LLVM to machine code and links against C++ through the same ABI, so a Carbon function can call a C++ one directly. Integers are fixed-width two's complement; floats are IEEE-754 — the same rules as C++, deliberately, so migrating code does not change numeric behaviour.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Core` | Print, assert, and basic integer and float types |
| `Allocator` | Memory allocation interfaces |
| `Containers` | Vector, hash map, string |
| `String` | Text type and formatting |
| `Math` | Integer and floating-point helpers |
| `IO` | Console input and output |
| `Optional / Result` | Sum types for absence and failure |
| `C++ interop` | Direct use of C++ headers and types |
