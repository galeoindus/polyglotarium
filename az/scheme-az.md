# Scheme — A to Z (complete reference)

**एक नज़र में (हिंदी):** Scheme में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 22 |
| Operators and punctuation | 9 |
| Number / literal forms | 9 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://standards.scheme.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Scheme is a minimalist Lisp: a tiny core, lexical scoping, proper tail calls and first-class continuations.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `and or not` | Operator | Logical forms | #D4D4D4 grey / #56B6C2 cyan |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `begin` | Keyword | Sequence expressions | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `call-with-current-continuation` | Built-in function | Full name of call/cc | #DCDCAA yellow / #61AFEF blue |
| `call/cc` | Built-in function | Capture the current continuation | #DCDCAA yellow / #61AFEF blue |
| `case` | Control keyword | Branch on a value | #C586C0 mauve / #C678DD purple |
| `cond` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `define` | Keyword | Bind a value or function | #569CD6 blue / #C678DD purple |
| `delay` | Keyword | Lazy evaluation | #569CD6 blue / #C678DD purple |
| `do` | Control keyword | Iterative construct | #C586C0 mauve / #C678DD purple |
| `dynamic-wind` | Built-in function | Setup and cleanup around a body | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Fallback branch | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lambda` | Keyword | Anonymous function | #569CD6 blue / #C678DD purple |
| `let` | Keyword | Local bindings | #569CD6 blue / #C678DD purple |
| `let*` | Keyword | Sequential bindings | #569CD6 blue / #C678DD purple |
| `letrec` | Keyword | Recursive bindings | #569CD6 blue / #C678DD purple |

### Q

| Word | Category | What it does | Colour |
|---|---|---|---|
| `quasiquote` | Keyword | Template construction | #569CD6 blue / #C678DD purple |
| `quote` | Keyword | Return a form as data | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set!` | Operator | Mutate a binding | #D4D4D4 grey / #56B6C2 cyan |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unless` | Control keyword | Body if false | #C586C0 mauve / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `values` | Built-in function | Return multiple values | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Body if true | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic, exact for rationals | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Numeric equality | #D4D4D4 grey / #56B6C2 cyan |
| `eq? / eqv? / equal?` | Operator | Identity, number and structural equality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Ordering | #D4D4D4 grey / #56B6C2 cyan |
| `set!` | Operator | Mutation | #D4D4D4 grey / #56B6C2 cyan |
| `'` | Operator | Quote | #D4D4D4 grey / #56B6C2 cyan |
| ``` | Operator | Quasiquote | #D4D4D4 grey / #56B6C2 cyan |
| `,` | Operator | Unquote | #D4D4D4 grey / #56B6C2 cyan |
| `,@` | Operator | Unquote splicing | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Exact integer, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `#x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `#b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `3.14` | Inexact real | #569CD6 blue / #D19A66 orange |
| `1/3` | Exact rational | #569CD6 blue / #D19A66 orange |
| `0.18` | Inexact real | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `#\A` | Character | #569CD6 blue / #D19A66 orange |
| `#t / #f` | True and false | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `number` | Exact integers and rationals, inexact reals | #4EC9B0 teal / #E5C07B yellow |
| `boolean` | #t or #f | #4EC9B0 teal / #E5C07B yellow |
| `character` | One character | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `symbol` | Interned name | #4EC9B0 teal / #E5C07B yellow |
| `pair / list` | Cons cells | #4EC9B0 teal / #E5C07B yellow |
| `vector` | Fixed-size array | #4EC9B0 teal / #E5C07B yellow |
| `procedure` | Callable value | #4EC9B0 teal / #E5C07B yellow |
| `port` | Input or output channel | #4EC9B0 teal / #E5C07B yellow |
| `continuation` | Captured rest of the computation | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `apply` | Built-in function | Call a function with a list of arguments | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `display` | Built-in function | Print a value | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `error` | Built-in function | Raise an error | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Apply a function to each element | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `newline` | Built-in function | Print a line break | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `string-append` | Built-in function | Join strings | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.scm`, `.ss`, `.sls` |
| Encoding | UTF-8 |
| Comment | `;`, `#\| \|#` blocks |
| Implementations | Guile, Chez, Chicken, Racket, MIT/GNU Scheme |
| Standard | R7RS small and large |

## Part 7 — What the machine actually runs

Scheme implementations compile to bytecode or native code (Chez compiles to machine code). Integers are exact and arbitrary precision by default, and a decimal literal is inexact. Proper tail calls are guaranteed, so a recursive loop runs in constant stack — which is why recursion replaces iteration in idiomatic Scheme.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `base` | Core forms: define, lambda, if, set!, let |
| `list` | car, cdr, cons, map, filter, append, length |
| `string` | string-append, substring, string->list, format |
| `vector` | Fixed-size arrays with vector-ref and vector-set! |
| `char` | Character predicates and conversion |
| `number` | Arithmetic, exact and inexact numbers |
| `port` | Input and output ports |
| `file` | File operations |
| `hash-table` | Hash tables, R6RS and later |
| `control` | call/cc, dynamic-wind, values |
| `process-context` | Command line and environment |
| `read / write` | Reading and printing Scheme data |
| `syntax-rules` | Macro definitions |
