# Mojo — A to Z (complete reference)

**एक नज़र में (हिंदी):** Mojo में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 23 |
| Operators and punctuation | 14 |
| Number / literal forms | 8 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://docs.modular.com/mojo/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Mojo aims to be a superset of Python that is fast enough for AI kernels: `fn` for typed compiled code, `struct` for value types.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `alias` | Keyword | Compile-time alias | #569CD6 blue / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `borrowed` | Modifier / annotation | Borrows a value | #569CD6 blue / #E06C75 red |
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `def` | Keyword | Declare a Python-semantics function | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `False` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `fn` | Keyword | Declare a compiled, typed function | #569CD6 blue / #C678DD purple |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `from` | Keyword | Import specific names | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load a module | #569CD6 blue / #C678DD purple |
| `inout` | Modifier / annotation | Mutates the caller's value | #569CD6 blue / #E06C75 red |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Immutable binding | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `None` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `owned` | Modifier / annotation | Takes ownership of a value | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `raises` | Modifier / annotation | Function may raise | #569CD6 blue / #E06C75 red |
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `struct` | Type / class | Value type with explicit fields | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `trait` | Keyword | Behaviour contract | #569CD6 blue / #C678DD purple |
| `True` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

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
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `//` | Operator | Floor division | #D4D4D4 grey / #56B6C2 cyan |
| `%` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Return type | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Not equal | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Int, 64-bit | #569CD6 blue / #D19A66 orange |
| `3.14` | Float64 | #569CD6 blue / #D19A66 orange |
| `0.18` | Float64 | #569CD6 blue / #D19A66 orange |
| `Float32(0.18)` | 32-bit float | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `DType.float32` | Vector element type | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Int` | 64-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `Float64` | 64-bit IEEE-754 | #4EC9B0 teal / #E5C07B yellow |
| `Float32` | 32-bit IEEE-754 | #4EC9B0 teal / #E5C07B yellow |
| `Bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `String` | UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `SIMD` | Vector of hardware lanes | #4EC9B0 teal / #E5C07B yellow |
| `List` | Dynamic array | #4EC9B0 teal / #E5C07B yellow |
| `Optional` | Value or None | #4EC9B0 teal / #E5C07B yellow |
| `DType` | Tensor element type | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abs / min / max` | Built-in function | Numeric helpers | #DCDCAA yellow / #61AFEF blue |
| `assert` | Built-in function | Fail if a condition is false | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `enumerate` | Built-in function | Index and value pairs | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `int / float` | Built-in function | Convert numbers | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `len` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Write a line | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `range` | Built-in function | Generate a sequence | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `str` | Built-in function | Convert to text | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.mojo`, `.🔥` |
| Encoding | UTF-8 |
| Comment | `#` |
| Build | mojo build, mojo run |
| Interop | Imports Python packages |

## Part 7 — What the machine actually runs

Mojo compiles through MLIR and LLVM to native machine code, with explicit SIMD and GPU offload. Integers are fixed-width two's complement and overflow wraps, unlike Python. `Float64` is IEEE-754. The point of the language is that a kernel written in Mojo can run at C speed while still importing NumPy — the numeric semantics are C's, not Python's, which is exactly what changes when you move code into `fn`.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `sys` | Platform, argv, exit, size_of |
| `os` | Environment, files, paths |
| `math` | Mathematical constants and functions |
| `algorithm` | sort, reverse, min, max, copy |
| `builtin` | Core types: Int, Float64, String, List, Dict, Optional |
| `collections` | Optional, Variant, Tuple and other containers |
| `memory` | UnsafePointer, allocators, ownership helpers |
| `io` | File and stream input and output |
| `time` | Timing and benchmarking |
| `random` | Random numbers |
| `pathlib` | Filesystem paths |
| `python` | Interoperability with Python modules |
| `testing` | Test framework |
| `tensor` | Tensor type and SIMD operations |
