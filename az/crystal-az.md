# Crystal — A to Z (complete reference)

**एक नज़र में (हिंदी):** Crystal में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 28 |
| Operators and punctuation | 12 |
| Number / literal forms | 9 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://crystal-lang.org/reference/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Crystal is Ruby-like syntax with global type inference and native compilation. Union types force you to handle nil.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `alias` | Keyword | Type alias | #569CD6 blue / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `begin` | Control keyword | Start a protected block | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Pattern branch | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `def` | Keyword | Declare a method | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `elsif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `ensure` | Control keyword | Always-run block | #C586C0 mauve / #C678DD purple |
| `extend` | Keyword | Add class-level methods | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `fun` | Keyword | Declare a C function binding | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `include` | Keyword | Mix a module into a type | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lib` | Keyword | Bind to a C library | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `macro` | Keyword | Compile-time code generation | #569CD6 blue / #C678DD purple |
| `module` | Keyword | Declare a module | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `raise` | Control keyword | Raise an exception | #C586C0 mauve / #C678DD purple |
| `rescue` | Control keyword | Handle an exception | #C586C0 mauve / #C678DD purple |
| `return` | Control keyword | Leave the method | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `self` | Keyword | Current object | #569CD6 blue / #C678DD purple |
| `struct` | Type / class | Value type | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unless` | Control keyword | Negated conditional | #C586C0 mauve / #C678DD purple |
| `until` | Control keyword | Loop until true | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Case branch | #C586C0 mauve / #C678DD purple |
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yield` | Control keyword | Call the block given | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Value equality | #D4D4D4 grey / #56B6C2 cyan |
| `=~` | Operator | Regex match | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `<=>` | Operator | Spaceship comparison | #D4D4D4 grey / #56B6C2 cyan |
| `?.` | Operator | Safe call | #D4D4D4 grey / #56B6C2 cyan |
| `\|\|=` | Operator | Assign if nil | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Return type | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Int32 by default | #569CD6 blue / #D19A66 orange |
| `42_i64` | Explicitly sized integer | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `3.14` | Float64 | #569CD6 blue / #D19A66 orange |
| `0.18` | Float64 | #569CD6 blue / #D19A66 orange |
| `"text"` | Interpolated string | #569CD6 blue / #D19A66 orange |
| `'A'` | Char | #569CD6 blue / #D19A66 orange |
| `#{x}` | Interpolation | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Int32 / Int64` | Signed integers | #4EC9B0 teal / #E5C07B yellow |
| `UInt8..UInt64` | Unsigned integers | #4EC9B0 teal / #E5C07B yellow |
| `Float32 / Float64` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `Bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `String` | UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `Symbol` | Interned name | #4EC9B0 teal / #E5C07B yellow |
| `Array / Hash / Set` | Collections | #4EC9B0 teal / #E5C07B yellow |
| `Tuple / NamedTuple` | Fixed groups | #4EC9B0 teal / #E5C07B yellow |
| `Nil` | Absence, part of a union | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `exit` | Built-in function | End the program | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `gets` | Built-in function | Read a line of input | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `puts` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `raise` | Built-in function | Raise an exception | #DCDCAA yellow / #61AFEF blue |
| `rand` | Built-in function | Random number | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sleep` | Built-in function | Pause execution | #DCDCAA yellow / #61AFEF blue |
| `spawn` | Built-in function | Run a fiber concurrently | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `typeof` | Built-in function | Compile-time type of an expression | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.cr` |
| Encoding | UTF-8 |
| Comment | `#` |
| Build | crystal build, shards for packages |
| Entry point | Top-level code |

## Part 7 — What the machine actually runs

Crystal compiles through LLVM to a native binary, resolving all types at compile time with global inference. Integers are fixed-width and raise `OverflowError` on overflow rather than wrapping — a deliberate difference from C. Floats are IEEE-754, and `Float64` is the default for a decimal literal.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Crystal standard library` | Predule: Array, Hash, String, Int, Float, Tuple, Range |
| `String` | UTF-8 aware string methods, formatting, regex |
| `Array / Hash / Set` | Collections with blocks and iteration |
| `IO / File` | Files, streams, buffered IO, Path |
| `JSON` | JSON.parse and to_json |
| `YAML` | YAML parsing and emitting |
| `HTTP::Client / HTTP::Server` | HTTP client and server |
| `TCPSocket / UDPSocket` | Raw network sockets |
| `Log` | Structured logging |
| `Time` | Dates, times and formatting |
| `Random` | Random numbers with seeds |
| `Process` | Run and inspect processes |
| `Fiber / Channel` | Lightweight concurrency |
| `Spec` | Built-in test framework |
| `Crypto` | Digests and HMAC |
| `Compress` | Gzip and deflate |
