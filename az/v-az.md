# V — A to Z (complete reference)

**एक नज़र में (हिंदी):** V में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 25 |
| Operators and punctuation | 12 |
| Number / literal forms | 8 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://docs.vlang.io/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Literal / constant | #569CD6 blue / #D19A66 orange |

V aims to be simple, fast and safe: immutable variables by default, no null, no exceptions, and very small binaries.

---

## Part 1 — Keywords, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `const` | Keyword | Compile-time constant | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `defer` | Control keyword | Run at scope exit | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Type / class | Enumeration | #4EC9B0 teal / #E5C07B yellow |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `fn` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |
| `for` | Control keyword | The main loop | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `go` | Control keyword | Start a concurrent task | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load a module | #569CD6 blue / #C678DD purple |
| `in` | Operator | Iterate a collection | #D4D4D4 grey / #56B6C2 cyan |
| `interface` | Type / class | Behaviour contract | #4EC9B0 teal / #E5C07B yellow |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Control keyword | Pattern branch | #C586C0 mauve / #C678DD purple |
| `module` | Keyword | Declare the module | #569CD6 blue / #C678DD purple |
| `mut` | Modifier / annotation | Allow mutation | #569CD6 blue / #E06C75 red |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `none` | Literal / constant | Absent optional value | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `or` | Keyword | Propagate an optional or error | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `pub` | Modifier / annotation | Public visibility | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `spawn` | Control keyword | Start a thread | #C586C0 mauve / #C678DD purple |
| `struct` | Type / class | Aggregate type | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `type` | Keyword | Type alias | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `union` | Type / class | Sum type | #4EC9B0 teal / #E5C07B yellow |
| `unsafe` | Modifier / annotation | Allow unsafe operations | #569CD6 blue / #E06C75 red |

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
| `:=` | Operator | Declaration with inference | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `?` | Operator | Optional type marker | #D4D4D4 grey / #56B6C2 cyan |
| `!` | Operator | Result type marker | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Return type | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 32-bit | #569CD6 blue / #D19A66 orange |
| `42` | i64 explicitly | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `3.14` | f64 | #569CD6 blue / #D19A66 orange |
| `0.18` | f64 | #569CD6 blue / #D19A66 orange |
| `"text"` | String, immutable | #569CD6 blue / #D19A66 orange |
| `'text'` | String in older syntax | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | 32-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `i64` | 64-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `u8..u64` | Unsigned integers | #4EC9B0 teal / #E5C07B yellow |
| `f32 / f64` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `string` | Immutable UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `array` | Fixed-size collection | #4EC9B0 teal / #E5C07B yellow |
| `map` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `struct` | Named fields | #4EC9B0 teal / #E5C07B yellow |
| `sum type` | Tagged alternatives | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `cap` | Built-in function | Capacity of an array | #DCDCAA yellow / #61AFEF blue |
| `copy` | Built-in function | Copy between arrays | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `eprintln` | Built-in function | Print to standard error | #DCDCAA yellow / #61AFEF blue |
| `exit` | Built-in function | End the program | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `len` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `panic` | Built-in function | Abort with a message | #DCDCAA yellow / #61AFEF blue |
| `println` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sizeof` | Built-in function | Size of a type in bytes | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.v`, `.vsh` scripts |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Build | v, vpm packages |
| Status | 0.x, pre-1.0 |

## Part 7 — What the machine actually runs

V compiles through its own C back end or directly to machine code, producing very small static binaries with no garbage collector by default. Integers are fixed-width and can be checked; `i64` in paise is the safe money type. Because there is no null, an absent value is an explicit `?T` optional that must be handled.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `builtin` | Core functions: println, eprintln, len, cap, copy |
| `strings` | split, join, contains, trim_space, replace |
| `strconv` | atoi, itoa, parse_int, format_float |
| `os` | Files, environment, arguments |
| `math` | Mathematical functions and constants |
| `time` | Time, durations and formatting |
| `arrays` | map, filter, sort, index, contains |
| `maps` | Key-value maps |
| `json` | JSON encode and decode |
| `net.http` | HTTP client and server |
| `sync` | Locks and wait groups |
| `flag` | Command-line flags |
| `rand` | Random numbers |
| `crypto.sha256` | Hashing |
| `term` | Terminal colours and control |
