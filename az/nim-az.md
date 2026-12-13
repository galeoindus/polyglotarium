# Nim — A to Z (complete reference)

**एक नज़र में (हिंदी):** Nim में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 11 |
| Number / literal forms | 9 |
| Data types | 12 |
| Built-ins listed | 8 |
| Official reference | https://nim-lang.org/docs/manual.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Nim compiles to C, C++ or JavaScript, giving native performance with Python-like syntax and compile-time macros.

---

## Part 1 — Keywords, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Pattern branch | #C586C0 mauve / #C678DD purple |
| `const` | Keyword | Compile-time constant | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `discard` | Keyword | Ignore a returned value | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `elif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Type / class | Enumeration | #4EC9B0 teal / #E5C07B yellow |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop over an iterable | #C586C0 mauve / #C678DD purple |
| `func` | Keyword | Declare a side-effect-free function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `iterator` | Keyword | Declare an iterator | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Immutable binding | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `macro` | Keyword | Compile-time code generation | #569CD6 blue / #C678DD purple |
| `method` | Keyword | Declare a dynamic-dispatch method | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | No reference | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `object` | Type / class | Value type with fields | #4EC9B0 teal / #E5C07B yellow |
| `of` | Control keyword | Case branch | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `proc` | Keyword | Declare a procedure | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ref object` | Type / class | Reference type | #4EC9B0 teal / #E5C07B yellow |
| `return` | Control keyword | Leave the procedure | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `template` | Keyword | Compile-time textual substitution | #569CD6 blue / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `tuple` | Type / class | Fixed group | #4EC9B0 teal / #E5C07B yellow |
| `type` | Keyword | Declare a type | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Mutable variable | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yield` | Control keyword | Produce from an iterator | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `div mod` | Operator | Integer division and remainder | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not xor` | Operator | Logical, word forms | #D4D4D4 grey / #56B6C2 cyan |
| `& \| !` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `shl shr` | Operator | Bit shifts | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Return type | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |
| `..` | Operator | Range | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 64-bit on 64-bit platforms | #569CD6 blue / #D19A66 orange |
| `42'i32` | Explicitly sized integer | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `3.14` | float, 64-bit | #569CD6 blue / #D19A66 orange |
| `0.18` | float | #569CD6 blue / #D19A66 orange |
| `1_000` | Digit separator | #569CD6 blue / #D19A66 orange |
| `"text"` | String, UTF-8 | #569CD6 blue / #D19A66 orange |
| `r"raw"` | Raw string | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | 64-bit signed integer by default | #4EC9B0 teal / #E5C07B yellow |
| `int8..int64` | Fixed-width integers | #4EC9B0 teal / #E5C07B yellow |
| `uint` | Unsigned integers | #4EC9B0 teal / #E5C07B yellow |
| `float` | 64-bit floating point | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `char` | One character | #4EC9B0 teal / #E5C07B yellow |
| `string` | UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `seq` | Growable sequence | #4EC9B0 teal / #E5C07B yellow |
| `array` | Fixed-size array | #4EC9B0 teal / #E5C07B yellow |
| `tuple / object` | Grouped values | #4EC9B0 teal / #E5C07B yellow |
| `ref` | Reference type | #4EC9B0 teal / #E5C07B yellow |
| `Option` | Present or absent | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `add` | Built-in function | Append to a sequence | #DCDCAA yellow / #61AFEF blue |
| `assert` | Built-in function | Fail if a condition is false | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `echo` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `len` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map / filter` | Built-in function | Transform and filter | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `newSeq` | Built-in function | Allocate a sequence | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `parseInt` | Built-in function | Text to integer | #DCDCAA yellow / #61AFEF blue |

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `$` | Built-in function | Convert to text | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.nim`, `.nims` scripts, `.nimble` package |
| Encoding | UTF-8 |
| Comment | `#`, `#[ ]#` blocks |
| Build | nim c, nimble |
| Targets | C, C++, JavaScript, and through C many platforms |

## Part 7 — What the machine actually runs

Nim compiles to C, C++ or JavaScript, and the C output is then compiled by GCC or Clang to machine code. Integers are fixed-width and raise `OverflowDefect` in debug builds; release builds can wrap. Strings are length-prefixed byte sequences, so `len` counts bytes — use `unicode.runeLen` for characters.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `system` | Core types and procedures, echo, len, newSeq |
| `std/strutils` | split, join, replace, strip, formatFloat |
| `std/sequtils` | map, filter, foldl, keepIf |
| `std/tables` | Table and OrderedTable |
| `std/sets` | HashSet and OrderedSet |
| `std/json` | JSON parsing and building |
| `std/os` | Environment, paths, processes |
| `std/osproc` | Run external commands |
| `std/times` | Dates, times and durations |
| `std/math` | Mathematical functions |
| `std/re` | Regular expressions |
| `std/asyncdispatch` | Asynchronous IO |
| `std/threadpool` | Parallel work |
| `std/httpclient` | HTTP client |
| `std/asynchttpserver` | HTTP server |
| `std/logging` | Structured logging |
| `std/parseopt` | Command-line parsing |
| `std/unicode` | Unicode handling |
| `std/sugar` | Syntactic sugar macros |
| `std/unittest` | Test framework |
