# D — A to Z (complete reference)

**एक नज़र में (हिंदी):** D में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 11 |
| Number / literal forms | 11 |
| Data types | 8 |
| Built-ins listed | 8 |
| Official reference | https://dlang.org/spec/spec.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Literal / constant | #569CD6 blue / #D19A66 orange |

D is a cleaner C++ with modules instead of headers, built-in dynamic arrays and strings, and optional garbage collection.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `alias` | Keyword | Name for a type or symbol | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `class` | Keyword | Reference type | #569CD6 blue / #C678DD purple |
| `const` | Modifier / annotation | Read-only view | #569CD6 blue / #E06C75 red |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Keyword | Compile-time constant or enumeration | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `foreach` | Control keyword | Iterate a range | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `immutable` | Modifier / annotation | Cannot change after construction | #569CD6 blue / #E06C75 red |
| `import` | Keyword | Load a module | #569CD6 blue / #C678DD purple |
| `in / out / ref` | Modifier / annotation | Parameter direction | #569CD6 blue / #E06C75 red |
| `interface` | Keyword | Behaviour contract | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `mixin` | Keyword | Textual code inclusion | #569CD6 blue / #C678DD purple |
| `module` | Keyword | Declare the module | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `@nogc` | Modifier / annotation | No garbage collection | #569CD6 blue / #E06C75 red |
| `null` | Literal / constant | No reference | #569CD6 blue / #D19A66 orange |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `@safe` | Modifier / annotation | Memory-safe subset | #569CD6 blue / #E06C75 red |
| `scope` | Modifier / annotation | Cleanup at scope exit | #569CD6 blue / #E06C75 red |
| `shared` | Modifier / annotation | Safe across threads | #569CD6 blue / #E06C75 red |
| `static if` | Control keyword | Compile-time conditional | #C586C0 mauve / #C678DD purple |
| `struct` | Type / class | Value type | #4EC9B0 teal / #E5C07B yellow |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `template` | Keyword | Compile-time generic | #569CD6 blue / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `^^` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `is / !is` | Operator | Identity comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >> >>>` | Operator | Shifts, `>>>` unsigned | #D4D4D4 grey / #56B6C2 cyan |
| `~` | Operator | Array concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Lambda arrow | #D4D4D4 grey / #56B6C2 cyan |
| `..` | Operator | Range | #D4D4D4 grey / #56B6C2 cyan |
| `?:` | Operator | Ternary | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 32-bit | #569CD6 blue / #D19A66 orange |
| `42L` | long, 64-bit | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `3.14` | double | #569CD6 blue / #D19A66 orange |
| `3.14f` | float | #569CD6 blue / #D19A66 orange |
| `0.18` | double | #569CD6 blue / #D19A66 orange |
| `real` | 80-bit extended on x86 | #569CD6 blue / #D19A66 orange |
| `"text"` | Immutable string | #569CD6 blue / #D19A66 orange |
| ``raw`` | Wysiwyg string | #569CD6 blue / #D19A66 orange |
| `r"raw"` | Raw string | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `byte / ubyte` | 8-bit | #4EC9B0 teal / #E5C07B yellow |
| `short / int / long` | 16, 32, 64-bit signed | #4EC9B0 teal / #E5C07B yellow |
| `float / double / real` | Floating point, real is 80-bit on x86 | #4EC9B0 teal / #E5C07B yellow |
| `char / wchar / dchar` | UTF-8, UTF-16, UTF-32 code units | #4EC9B0 teal / #E5C07B yellow |
| `string` | Immutable array of char | #4EC9B0 teal / #E5C07B yellow |
| `array` | Slice, pointer plus length | #4EC9B0 teal / #E5C07B yellow |
| `class / struct` | Reference and value types | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `array / sort` | Built-in function | Copy to array and sort | #DCDCAA yellow / #61AFEF blue |
| `assert` | Built-in function | Fail if a condition is false | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `format` | Built-in function | Formatted string | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `min / max` | Built-in function | Smaller and larger value | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `readln` | Built-in function | Read a line of input | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `to!` | Built-in function | Convert between types | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `writefln` | Built-in function | Formatted print | #DCDCAA yellow / #61AFEF blue |
| `writeln` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.d`, `.di` interface files |
| Encoding | UTF-8 |
| Comment | `//`, `/* */`, `/+ +/` nested |
| Build | dmd, ldc, gdc; dub for packages |
| Entry point | `void main()` |

## Part 7 — What the machine actually runs

D compiles to machine code through the same back ends as C++. Integers are fixed-width two's complement; `real` is 80-bit extended precision on x86, which gives extra accuracy but breaks reproducibility across platforms. `@safe` code is checked at compile time for pointer misuse, and `@nogc` guarantees no allocation in a function.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `std.stdio` | writeln, writefln, readln, File |
| `std.algorithm` | map, filter, reduce, sort, find |
| `std.range` | Lazy ranges and composition |
| `std.array` | Array helpers: appender, join, split |
| `std.string` | format, split, strip, replace, toLower |
| `std.conv` | to! for conversions between types |
| `std.typecons` | Tuple, Nullable, RefCounted, Unique |
| `std.datetime` | SysTime, Duration, StopWatch |
| `std.file / std.path` | File and path operations |
| `std.json` | JSON parsing and serialisation |
| `std.regex` | Regular expressions |
| `std.concurrency` | Message-passing threads |
| `std.parallelism` | Parallel foreach and task pools |
| `std.random` | Random number generators |
| `std.math` | Maths functions |
| `std.traits` | Compile-time type introspection |
| `std.exception` | enforce, collectException |
| `std.getopt` | Command-line option parsing |
