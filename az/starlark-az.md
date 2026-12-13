# Starlark — A to Z (complete reference)

**एक नज़र में (हिंदी):** Starlark में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 15 |
| Operators and punctuation | 12 |
| Number / literal forms | 7 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://bazel.build/rules/language |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Starlark is a Python dialect for configuration: no I/O, no recursion, deterministic evaluation and a fixed API surface.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `and or not` | Operator | Logical operators | #D4D4D4 grey / #56B6C2 cyan |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `def` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `elif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `False` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop over an iterable | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `in` | Operator | Membership or iteration | #D4D4D4 grey / #56B6C2 cyan |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `load` | Keyword | Import symbols from another file | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `None` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `pass` | Keyword | Do nothing | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `True` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic; `/` is float division | #D4D4D4 grey / #56B6C2 cyan |
| `//` | Operator | Integer division | #D4D4D4 grey / #56B6C2 cyan |
| `%` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Union of sets or dicts | #D4D4D4 grey / #56B6C2 cyan |
| `in` | Operator | Membership | #D4D4D4 grey / #56B6C2 cyan |
| `[ ]` | Operator | List or index | #D4D4D4 grey / #56B6C2 cyan |
| `{ }` | Operator | Dict or set | #D4D4D4 grey / #56B6C2 cyan |
| `: ` | Operator | Type annotation in Bazel rules | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `3.14` | float | #569CD6 blue / #D19A66 orange |
| `0.18` | float | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `'''text'''` | Multi-line string | #569CD6 blue / #D19A66 orange |
| `True/False` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `None` | No value | #4EC9B0 teal / #E5C07B yellow |
| `bool` | True or False | #4EC9B0 teal / #E5C07B yellow |
| `int` | Arbitrary-precision integer | #4EC9B0 teal / #E5C07B yellow |
| `float` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `string` | Immutable text | #4EC9B0 teal / #E5C07B yellow |
| `list` | Mutable sequence | #4EC9B0 teal / #E5C07B yellow |
| `tuple` | Immutable sequence | #4EC9B0 teal / #E5C07B yellow |
| `dict` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `set` | Unique values, in Bazel | #4EC9B0 teal / #E5C07B yellow |
| `function` | Callable value | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `any / all` | Built-in function | Do any or all items satisfy a test | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `enumerate` | Built-in function | Index and value pairs | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fail` | Built-in function | Abort with a message | #DCDCAA yellow / #61AFEF blue |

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
| `sorted` | Built-in function | Return a sorted list | #DCDCAA yellow / #61AFEF blue |

### Z

| Word | Category | What it does | Colour |
|---|---|---|---|
| `zip` | Built-in function | Pair up two sequences | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.bzl`, `.star`, `BUILD`, `WORKSPACE` |
| Encoding | UTF-8 |
| Comment | `#` |
| Tooling | Bazel, Buck2, buildifier, starlark-go |
| Restrictions | No while loops, no recursion, no I/O |

## Part 7 — What the machine actually runs

Starlark is interpreted inside its host, and the restrictions are the point: no I/O, no recursion and no time or randomness means the same file always evaluates to the same result, so build outputs can be cached by hash. Integers are arbitrary precision, so a build rule cannot overflow.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Built-in types` | None, bool, int, string, list, tuple, dict, function |
| `string methods` | format, join, split, replace, startswith, strip |
| `list methods` | append, extend, index, insert, pop, remove |
| `dict methods` | get, items, keys, values, update |
| `set methods` | union, intersection, difference, issubset |
| `Core functions` | len, range, enumerate, zip, sorted, reversed, min, max, any, all |
| `print / fail` | Output and abort |
| `load` | Import symbols from another file |
| `struct` | Immutable record with typed fields |
