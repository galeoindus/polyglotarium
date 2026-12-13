# Odin — A to Z (complete reference)

**एक नज़र में (हिंदी):** Odin में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 13 |
| Number / literal forms | 10 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://odin-lang.org/docs/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Odin is a C-like language for modern systems work: slices, maps, `defer`, explicit allocators and a very fast compiler.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `bit_set` | Type / class | Set of enum values | #4EC9B0 teal / #E5C07B yellow |
| `break` | Control keyword | Exit the loop or switch | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `defer` | Control keyword | Run at scope exit | #C586C0 mauve / #C678DD purple |
| `distinct` | Keyword | New type with the same representation | #569CD6 blue / #C678DD purple |
| `dynamic` | Type / class | Runtime-typed array | #4EC9B0 teal / #E5C07B yellow |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Type / class | Enumeration | #4EC9B0 teal / #E5C07B yellow |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fallthrough` | Control keyword | Run the next case | #C586C0 mauve / #C678DD purple |
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | The only loop | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load a package | #569CD6 blue / #C678DD purple |
| `in` | Operator | Iterate a container | #D4D4D4 grey / #56B6C2 cyan |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Type / class | Hash table | #4EC9B0 teal / #E5C07B yellow |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | Zero value for pointers | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `or_else` | Keyword | Fallback for a failed value | #569CD6 blue / #C678DD purple |
| `or_return` | Control keyword | Return early on failure | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `package` | Keyword | Declare the package | #569CD6 blue / #C678DD purple |
| `proc` | Keyword | Declare a procedure | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the procedure | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `struct` | Type / class | Aggregate type | #4EC9B0 teal / #E5C07B yellow |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `union` | Type / class | Tagged union | #4EC9B0 teal / #E5C07B yellow |
| `using` | Keyword | Embed fields of a struct | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | Address-of | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Dereference | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Return type | #D4D4D4 grey / #56B6C2 cyan |
| `: ` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |
| `:= ` | Operator | Declaration and assignment | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 64-bit | #569CD6 blue / #D19A66 orange |
| `42` | i32 via i32(42) | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `0o755` | Octal | #569CD6 blue / #D19A66 orange |
| `3.14` | f64 | #569CD6 blue / #D19A66 orange |
| `3.14` | f32 via f32(3.14) | #569CD6 blue / #D19A66 orange |
| `1_000` | Digit separator | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| ``raw`` | Raw string | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | 64-bit signed integer by default | #4EC9B0 teal / #E5C07B yellow |
| `i8..i64 / u8..u64` | Fixed-width integers | #4EC9B0 teal / #E5C07B yellow |
| `f16 / f32 / f64` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `rune` | Unicode code point | #4EC9B0 teal / #E5C07B yellow |
| `string` | Pointer and length, immutable | #4EC9B0 teal / #E5C07B yellow |
| `slice` | Pointer and length, growable view | #4EC9B0 teal / #E5C07B yellow |
| `map` | Hash table | #4EC9B0 teal / #E5C07B yellow |
| `struct / union` | Named fields and tagged alternatives | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `append` | Built-in function | Add to a slice | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `cap` | Built-in function | Capacity of a slice | #DCDCAA yellow / #61AFEF blue |
| `copy` | Built-in function | Copy between slices | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `delete` | Built-in function | Remove a map key | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fmt.println` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `len` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `make` | Built-in function | Create a slice, map or channel | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `panic` | Built-in function | Abort with a message | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.odin` |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Build | odin build, odin run |
| Entry point | `main :: proc()` |

## Part 7 — What the machine actually runs

Odin compiles with LLVM to native machine code with no runtime and no garbage collector: memory comes from explicit allocators. Integers are fixed-width two's complement and overflow wraps silently, so `i64` in paise is the safe choice for money. Strings are 16 bytes — pointer plus length — so no null terminator and no accidental buffer overrun.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `core:fmt` | println, printf, print |
| `core:strings` | split, join, contains, trim |
| `core:strconv` | parse_int, parse_f64, itoa, ftoa |
| `core:os` | Files, environment, processes |
| `core:mem` | Allocators and memory helpers |
| `core:slice` | sort, contains, reverse |
| `core:map` | Hash map operations |
| `core:math` | Mathematical functions |
| `core:time` | Timing and durations |
| `core:sync` | Mutex, WaitGroup, atomics |
| `core:thread` | Thread creation |
| `core:encoding/json` | JSON marshal and unmarshal |
| `core:net` | Sockets |
| `core:reflect` | Runtime type information |
| `vendor:raylib / vendor:OpenGL` | Graphics bindings |
