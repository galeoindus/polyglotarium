# Koka — A to Z (complete reference)

**एक नज़र में (हिंदी):** Koka में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 23 |
| Operators and punctuation | 9 |
| Number / literal forms | 7 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://koka-lang.github.io/koka/doc/index.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Koka tracks effects in types: a function declares whether it throws, reads state or does I/O, and handlers reinterpret those effects.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `alias` | Keyword | Type alias | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `effect` | Keyword | Declare an effect | #569CD6 blue / #C678DD purple |
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `extern` | Keyword | Bind to C | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `False` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `finally` | Control keyword | Always-run cleanup | #C586C0 mauve / #C678DD purple |
| `foreach` | Control keyword | Iterate a collection | #C586C0 mauve / #C678DD purple |
| `fun` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `handler` | Keyword | Implement effect operations | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load a module | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Control keyword | Pattern match | #C586C0 mauve / #C678DD purple |
| `module` | Keyword | Group definitions | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `struct` | Type / class | Product type | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `throw` | Control keyword | Raise an exception | #C586C0 mauve / #C678DD purple |
| `True` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `type` | Keyword | Define a type | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `val` | Keyword | Immutable binding | #569CD6 blue / #C678DD purple |
| `var` | Keyword | Mutable binding | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |
| `with` | Control keyword | Install a handler | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `++` | Operator | List or string concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function type with effects | #D4D4D4 grey / #56B6C2 cyan |
| `\|>` | Operator | Pipe | #D4D4D4 grey / #56B6C2 cyan |
| `: ` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Int, arbitrary precision on the JS backend | #569CD6 blue / #D19A66 orange |
| `3.14` | Float, double | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `[1, 2]` | List | #569CD6 blue / #D19A66 orange |
| `Nil` | Unit value | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | Whole number | #4EC9B0 teal / #E5C07B yellow |
| `float` | Double-precision number | #4EC9B0 teal / #E5C07B yellow |
| `bool` | True or False | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `list` | Immutable sequence | #4EC9B0 teal / #E5C07B yellow |
| `vector` | Immutable indexed array | #4EC9B0 teal / #E5C07B yellow |
| `maybe` | Present or absent | #4EC9B0 teal / #E5C07B yellow |
| `either` | Left or Right | #4EC9B0 teal / #E5C07B yellow |
| `effect` | A declared capability | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `catch` | Built-in function | Handle an exception | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `foldl` | Built-in function | Fold from the left | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `int/parse` | Built-in function | Text to integer | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Apply a function to each element | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `println` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `show` | Built-in function | Convert to text | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `throw` | Built-in function | Raise an exception | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.kk` |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Build | koka compiler, emits C |
| Backends | C and JavaScript |

## Part 7 — What the machine actually runs

Koka compiles through C to machine code, or to JavaScript. Because effects are in the type, the compiler knows when a function cannot throw or allocate, and can optimise accordingly. On the C backend integers are machine-sized and can overflow; on the JavaScript backend they are doubles, which is a real portability difference worth knowing.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `std/core` | Core types, lists, strings, integers |
| `std/num` | Integer and float operations |
| `std/text` | String and text handling |
| `std/vector` | Immutable vectors |
| `std/dict` | Dictionaries |
| `std/set` | Sets |
| `std/path` | Path manipulation |
| `std/time` | Dates, times and durations |
| `std/json` | JSON parsing and generation |
| `std/console` | Console input and output |
| `std/file` | File access |
| `std/test` | Test framework |
