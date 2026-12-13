# Unison — A to Z (complete reference)

**एक नज़र में (हिंदी):** Unison में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 23 |
| Operators and punctuation | 11 |
| Number / literal forms | 7 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://www.unison-lang.org/docs/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Literal / constant | #569CD6 blue / #D19A66 orange |

In Unison, code is identified by a hash of its content rather than a file path, so dependencies never break and versions coexist.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ability` | Keyword | Declare an effect | #569CD6 blue / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Boolean` | Type / class | true or false | #4EC9B0 teal / #E5C07B yellow |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do` | Keyword | Start a block | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Either` | Type / class | Left or Right | #4EC9B0 teal / #E5C07B yellow |
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Float` | Type / class | Double | #4EC9B0 teal / #E5C07B yellow |
| `forall` | Keyword | Explicit type quantification | #569CD6 blue / #C678DD purple |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `handle` | Control keyword | Handle an ability | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `Int` | Type / class | Integer | #4EC9B0 teal / #E5C07B yellow |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Local binding | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Control keyword | Pattern match | #C586C0 mauve / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `namespace` | Keyword | Group definitions | #569CD6 blue / #C678DD purple |
| `Nat` | Type / class | Natural number | #4EC9B0 teal / #E5C07B yellow |
| `None` | Literal / constant | Empty Optional | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Optional` | Type / class | Some or None | #4EC9B0 teal / #E5C07B yellow |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `structural` | Keyword | Declare a structural type | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Text` | Type / class | UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `type` | Keyword | Type alias | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unique` | Keyword | Declare a unique type | #569CD6 blue / #C678DD purple |
| `use` | Keyword | Bring names into scope | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `with` | Control keyword | Start the branches | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| ` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `++` | Operator | Text or list concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `\|>` | Operator | Pipe | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function type | #D4D4D4 grey / #56B6C2 cyan |
| `!` | Operator | Effect marker on a function type | #D4D4D4 grey / #56B6C2 cyan |
| `: ` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Definition | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Nat | #569CD6 blue / #D19A66 orange |
| `+42` | Int | #569CD6 blue / #D19A66 orange |
| `3.14` | Float | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `"text"` | Text | #569CD6 blue / #D19A66 orange |
| `[]` | Empty list | #569CD6 blue / #D19A66 orange |
| `()` | Unit | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Nat` | Natural number | #4EC9B0 teal / #E5C07B yellow |
| `Int` | Integer | #4EC9B0 teal / #E5C07B yellow |
| `Float` | Double-precision number | #4EC9B0 teal / #E5C07B yellow |
| `Text` | UTF-8 string | #4EC9B0 teal / #E5C07B yellow |
| `Boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `List` | Immutable sequence | #4EC9B0 teal / #E5C07B yellow |
| `Map / Set` | Persistent collections | #4EC9B0 teal / #E5C07B yellow |
| `Optional / Either` | Optional and alternative | #4EC9B0 teal / #E5C07B yellow |
| `Duration / Instant` | Time values | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Debug.trace` | Built-in function | Trace a value | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fail` | Built-in function | Abort with a message | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `List.filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |
| `List.fold-left` | Built-in function | Fold from the left | #DCDCAA yellow / #61AFEF blue |
| `List.map` | Built-in function | Transform a list | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Optional.getOrElse` | Built-in function | Fallback for an absent value | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `printLine` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Text.size` | Built-in function | Length of text | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | None — definitions live in the codebase, not files |
| Encoding | UTF-8 |
| Comment | `--`, `{- -}` |
| Tooling | ucm (Unison Codebase Manager) |
| Model | Content-addressed code, hash-identified |

## Part 7 — What the machine actually runs

Unison compiles to bytecode for its own runtime and can target the JVM or JavaScript. Because definitions are content-addressed, upgrading a library never breaks a caller — both versions coexist under different hashes. `Nat` is arbitrary precision; `Float` is IEEE-754 and should not hold money.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `base` | Core types and functions: Nat, Int, Text, List, Map |
| `List` | map, filter, fold, sort, size |
| `Map / Set` | Persistent key-value and unique collections |
| `Text` | split, join, replace, size, toUtf8 |
| `Optional / Either` | Absent and alternative values |
| `IO` | Console and file access through abilities |
| `FileSystem` | Read and write files |
| `Http` | HTTP client and server abilities |
| `Duration / Instant` | Time types |
| `Json` | JSON encoding and decoding |
| `Stream` | Streaming computations |
| `STM` | Software transactional memory |
| `Cloud` | Unison Cloud deployment abilities |
