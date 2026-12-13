# Racket — A to Z (complete reference)

**एक नज़र में (हिंदी):** Racket में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 28 |
| Operators and punctuation | 12 |
| Number / literal forms | 9 |
| Data types | 11 |
| Built-ins listed | 8 |
| Official reference | https://docs.racket-lang.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Racket is built for language creation: `#lang` chooses a dialect and macros let you define new languages with their own syntax.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `begin` | Keyword | Sequence expressions | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Branch on a value | #C586C0 mauve / #C678DD purple |
| `cond` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `define` | Keyword | Bind a value or function | #569CD6 blue / #C678DD purple |
| `define-struct` | Keyword | Define a structure type | #569CD6 blue / #C678DD purple |
| `define-values` | Keyword | Bind several values | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Fallback branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Iterate a sequence | #C586C0 mauve / #C678DD purple |
| `for/fold` | Control keyword | Fold while iterating | #C586C0 mauve / #C678DD purple |
| `for/list` | Control keyword | Build a list by iterating | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lambda` | Keyword | Anonymous function | #569CD6 blue / #C678DD purple |
| `lambda (no)` | Keyword | Not a type | #569CD6 blue / #C678DD purple |
| `#lang` | Keyword | Select the language of the file | #569CD6 blue / #C678DD purple |
| `let` | Keyword | Local bindings | #569CD6 blue / #C678DD purple |
| `let*` | Keyword | Sequential bindings | #569CD6 blue / #C678DD purple |
| `letrec` | Keyword | Recursive bindings | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Control keyword | Pattern match | #C586C0 mauve / #C678DD purple |
| `module` | Keyword | Declare a module | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `null` | Literal / constant | Empty list | #569CD6 blue / #D19A66 orange |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `provide` | Keyword | Export names | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `require` | Keyword | Load a module | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `struct` | Type / class | Define a structure | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unless` | Control keyword | Body if false | #C586C0 mauve / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `void` | Literal / constant | No useful value | #569CD6 blue / #D19A66 orange |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Body if true | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic, exact for rationals | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Numeric equality | #D4D4D4 grey / #56B6C2 cyan |
| `equal?` | Operator | Structural equality | #D4D4D4 grey / #56B6C2 cyan |
| `eq?` | Operator | Identity | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Ordering | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical forms | #D4D4D4 grey / #56B6C2 cyan |
| `set!` | Operator | Mutate a binding | #D4D4D4 grey / #56B6C2 cyan |
| `'` | Operator | Quote | #D4D4D4 grey / #56B6C2 cyan |
| ``` | Operator | Quasiquote | #D4D4D4 grey / #56B6C2 cyan |
| `,` | Operator | Unquote | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Contract arrow | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Not used | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Exact integer, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `#x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `#b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `3.14` | Inexact real, double | #569CD6 blue / #D19A66 orange |
| `1/3` | Exact rational | #569CD6 blue / #D19A66 orange |
| `0.18` | Inexact real | #569CD6 blue / #D19A66 orange |
| `(sqrt -1)` | Complex number | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `#\A` | Character | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `integer` | Exact, arbitrary precision | #4EC9B0 teal / #E5C07B yellow |
| `rational` | Exact fraction | #4EC9B0 teal / #E5C07B yellow |
| `real` | Inexact floating point | #4EC9B0 teal / #E5C07B yellow |
| `complex` | Complex number | #4EC9B0 teal / #E5C07B yellow |
| `string` | Mutable text | #4EC9B0 teal / #E5C07B yellow |
| `symbol` | Interned name | #4EC9B0 teal / #E5C07B yellow |
| `list / pair` | Linked structure | #4EC9B0 teal / #E5C07B yellow |
| `vector` | Fixed-size mutable array | #4EC9B0 teal / #E5C07B yellow |
| `hash` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `struct` | Named fields | #4EC9B0 teal / #E5C07B yellow |
| `procedure` | Callable value | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `displayln` | Built-in function | Print a value with a newline | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `error` | Built-in function | Raise an error | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |
| `foldl` | Built-in function | Fold from the left | #DCDCAA yellow / #61AFEF blue |
| `format` | Built-in function | Build a formatted string | #DCDCAA yellow / #61AFEF blue |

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
| `printf` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.rkt`, `.rktl`, `.scrbl` for docs |
| Encoding | UTF-8 |
| Comment | `;`, `#\| \|#` blocks |
| Tooling | DrRacket, raco, Scribble |
| Entry point | Top-level forms, or `(module+ main ...)` |

## Part 7 — What the machine actually runs

Racket compiles to bytecode and JIT-compiles hot code to machine code. Integers are exact and arbitrary precision; a decimal literal like `3.14` is an inexact double, which is why Racket money code writes `#e3.14` or uses integers. Contracts can guard module boundaries and are checked at run time, catching errors that other languages leave to production.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `racket/base` | Core language: define, lambda, cond, struct |
| `racket/list` | map, filter, foldl, sort, remove-duplicates |
| `racket/string` | split, join, trim, replace, format |
| `racket/hash` | Hash tables |
| `racket/set` | Sets |
| `racket/match` | Pattern matching with match |
| `racket/contract` | Contracts on functions and modules |
| `racket/class` | Object system |
| `racket/port` | Input and output ports |
| `racket/file` | File and directory operations |
| `racket/path` | Path manipulation |
| `racket/system` | Processes and environment |
| `racket/json` | JSON parsing and writing |
| `racket/cmdline` | Command-line parsing |
| `racket/async-channel` | Async channels |
| `racket/place` | Parallel places |
