# Zig — A to Z (complete reference)

**एक नज़र में (हिंदी):** Zig में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 28 |
| Operators and punctuation | 14 |
| Number / literal forms | 10 |
| Data types | 11 |
| Built-ins listed | 8 |
| Official reference | https://ziglang.org/documentation/master/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Zig is a systems language that aims to replace C: no hidden control flow, no hidden allocations, and direct C header import.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit the loop or block | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `catch` | Control keyword | Handle an error | #C586C0 mauve / #C678DD purple |
| `comptime` | Keyword | Evaluate at compile time | #569CD6 blue / #C678DD purple |
| `const` | Keyword | Immutable binding or constant | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `defer` | Control keyword | Run at scope exit | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Type / class | Enumeration | #4EC9B0 teal / #E5C07B yellow |
| `errdefer` | Control keyword | Run at scope exit on error | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `fn` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |
| `for` | Control keyword | Loop over a slice | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `inline` | Modifier / annotation | Inline the function or loop | #569CD6 blue / #E06C75 red |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `null` | Literal / constant | No pointer | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `opaque` | Type / class | Type with unknown layout | #4EC9B0 teal / #E5C07B yellow |
| `orelse` | Control keyword | Fallback for an optional | #C586C0 mauve / #C678DD purple |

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
| `struct` | Type / class | Aggregate type | #4EC9B0 teal / #E5C07B yellow |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Propagate an error | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `undefined` | Literal / constant | Uninitialised memory | #569CD6 blue / #D19A66 orange |
| `union` | Type / class | Tagged union | #4EC9B0 teal / #E5C07B yellow |
| `unreachable` | Control keyword | Assert this point is never reached | #C586C0 mauve / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Mutable variable | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic, overflow is a safety-checked error in debug | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or !` | Operator | Logical, spelled as words | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | Address-of | #D4D4D4 grey / #56B6C2 cyan |
| `.*` | Operator | Dereference | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Return type | #D4D4D4 grey / #56B6C2 cyan |
| `: ` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `!` | Operator | Error union in a return type | #D4D4D4 grey / #56B6C2 cyan |
| `?` | Operator | Optional type | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | comptime_int, coerced to the required type | #569CD6 blue / #D19A66 orange |
| `42` | u8 via @as(u8, 42) | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `0o755` | Octal | #569CD6 blue / #D19A66 orange |
| `3.14` | f64 | #569CD6 blue / #D19A66 orange |
| `0.18` | f64 | #569CD6 blue / #D19A66 orange |
| `1_000` | Digit separator | #569CD6 blue / #D19A66 orange |
| `"text"` | String literal, a pointer to bytes | #569CD6 blue / #D19A66 orange |
| `'A'` | Character | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `i8..i128` | Signed integers | #4EC9B0 teal / #E5C07B yellow |
| `u8..u128` | Unsigned integers | #4EC9B0 teal / #E5C07B yellow |
| `usize / isize` | Pointer-sized integers | #4EC9B0 teal / #E5C07B yellow |
| `f16 / f32 / f64 / f128` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `[]u8` | Slice of bytes, a string | #4EC9B0 teal / #E5C07B yellow |
| `[]T` | Slice, pointer plus length | #4EC9B0 teal / #E5C07B yellow |
| `[N]T` | Fixed-size array | #4EC9B0 teal / #E5C07B yellow |
| `?T` | Optional value | #4EC9B0 teal / #E5C07B yellow |
| `!T` | Error union | #4EC9B0 teal / #E5C07B yellow |
| `anyerror` | Any error value | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `@as` | Built-in function | Coerce to a type | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `@compileError` | Built-in function | Fail the build with a message | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `@import` | Built-in function | Load the standard library or a file | #DCDCAA yellow / #61AFEF blue |
| `@intCast` | Built-in function | Convert between integer widths | #DCDCAA yellow / #61AFEF blue |
| `@intFromFloat` | Built-in function | Float to integer | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `@panic` | Built-in function | Abort with a message | #DCDCAA yellow / #61AFEF blue |
| `@ptrCast` | Built-in function | Reinterpret a pointer | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `@sizeOf` | Built-in function | Size of a type in bytes | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.zig` |
| Encoding | UTF-8 |
| Comment | `//`, `///` docs |
| Build | zig build, build.zig |
| Interop | @cImport for C headers, C ABI output |

## Part 7 — What the machine actually runs

Zig compiles through LLVM to machine code with no runtime, no garbage collector and no hidden allocations: every allocator is passed explicitly. Integer overflow is a checked error in debug and release-safe builds, and wraps only in the fastest release mode — a deliberate, documented choice. Strings are slices (pointer plus length), so there is no null terminator and no `strlen`.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `std` | The whole standard library, imported as @import("std") |
| `std.mem` | Slices, search, split, copy, equality, zeroes |
| `std.fmt` | format, parseInt, parseFloat, allocPrint |
| `std.fs` | Files, directories, paths, File and Dir |
| `std.io` | Reader and Writer interfaces |
| `std.ArrayList` | Growable array, unmanaged and managed variants |
| `std.AutoHashMap / StringHashMap` | Hash maps keyed by any type or by string |
| `std.heap` | page_allocator, GeneralPurposeAllocator, ArenaAllocator |
| `std.Thread` | Threads, mutexes, condition variables |
| `std.atomic` | Atomic integers and ordering |
| `std.time` | Timers, timestamps, sleep |
| `std.json` | Parse and stringify JSON |
| `std.http` | HTTP client and server |
| `std.net` | TCP and address types |
| `std.crypto` | Hashes, HMAC, signatures, random bytes |
| `std.math` | Integer and float maths, overflow-checked helpers |
| `std.sort` | Insertion, block and pdq sort |
| `std.ascii / std.unicode` | Character classification and UTF-8 handling |
| `std.process` | Arguments, environment, child processes |
| `std.debug` | print, assert, stack traces |
| `std.testing` | expect, expectEqual, allocator for tests |
| `std.Build` | Build system API in build.zig |
| `std.Random` | Random number generation with explicit state |
| `std.compress` | gzip, zlib and deflate |
| `std.os` | Low-level operating system interfaces |
