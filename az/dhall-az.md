# Dhall — A to Z (complete reference)

**एक नज़र में (हिंदी):** Dhall में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 16 |
| Operators and punctuation | 12 |
| Number / literal forms | 8 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://docs.dhall-lang.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Dhall is a typed, total configuration language: every program terminates, and imports can be hash-pinned.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `as` | Keyword | Import type, as Text or as Location | #569CD6 blue / #C678DD purple |
| `assert` | Keyword | Equality assertion | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `env:` | Keyword | Read an environment variable | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `False` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `in` | Keyword | Start the body | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Bind a value | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `merge` | Keyword | Combine a union value | #569CD6 blue / #C678DD purple |
| `missing` | Keyword | Deliberately missing import | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `None` | Literal / constant | Empty Optional | #569CD6 blue / #D19A66 orange |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `some` | Keyword | Present value of an Optional | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `toMap` | Keyword | Convert a record to a map | #569CD6 blue / #C678DD purple |
| `True` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `using` | Keyword | Import headers | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic, Natural or Integer | #D4D4D4 grey / #56B6C2 cyan |
| `++` | Operator | Text concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `#` | Operator | List concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| ` | Operator | Logical, only for Bool | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function type | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |
| `//` | Operator | Right-biased record merge | #D4D4D4 grey / #56B6C2 cyan |
| `//\\` | Operator | Recursive record merge | #D4D4D4 grey / #56B6C2 cyan |
| `?=` | Operator | Import with a fallback | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Operator | Import integrity hash | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Natural, non-negative | #569CD6 blue / #D19A66 orange |
| `-42` | Integer, may be negative | #569CD6 blue / #D19A66 orange |
| `3.14` | Double | #569CD6 blue / #D19A66 orange |
| `0.18` | Double | #569CD6 blue / #D19A66 orange |
| `"text"` | Text | #569CD6 blue / #D19A66 orange |
| `''text''` | Multi-line text | #569CD6 blue / #D19A66 orange |
| `True/False` | Bool | #569CD6 blue / #D19A66 orange |
| `{=}` | Empty record | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `Natural` | Non-negative integer | #4EC9B0 teal / #E5C07B yellow |
| `Integer` | Signed integer | #4EC9B0 teal / #E5C07B yellow |
| `Double` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `Text` | UTF-8 string | #4EC9B0 teal / #E5C07B yellow |
| `List` | Homogeneous sequence | #4EC9B0 teal / #E5C07B yellow |
| `Optional` | Present or absent | #4EC9B0 teal / #E5C07B yellow |
| `Record` | Named fields | #4EC9B0 teal / #E5C07B yellow |
| `Union` | One of several alternatives | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `List/fold` | Built-in function | Fold a list into a value | #DCDCAA yellow / #61AFEF blue |
| `List/length` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |
| `List/map` | Built-in function | Apply a function to each element | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `merge` | Built-in function | Handle a union value | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Optional/fold` | Built-in function | Handle a present or absent value | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Text/concat` | Built-in function | Join text | #DCDCAA yellow / #61AFEF blue |
| `Text/replace` | Built-in function | Replace a substring | #DCDCAA yellow / #61AFEF blue |
| `toMap` | Built-in function | Convert a record to a map | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.dhall` |
| Encoding | UTF-8 |
| Comment | `--`, `{- -}` nested blocks |
| Tooling | dhall CLI, dhall-to-json, dhall-to-yaml |

## Part 7 — What the machine actually runs

Dhall is interpreted, and deliberately has no I/O beyond imports: a program is evaluated to a normal form and then rendered as JSON or YAML. Because evaluation always terminates and imports are content-hashed, the same file produces byte-identical configuration on every machine — which is the whole point.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Built-in types` | Bool, Natural, Integer, Double, Text, List, Optional |
| `Record operators` | //, //\, toMap, with |
| `Text functions` | Text/concat, Text/replace, Text/show |
| `List functions` | List/map, List/filter, List/fold, List/length |
| `Optional functions` | Optional/fold, Optional/build |
| `Imports` | Local paths, env:, missing, and hash-pinned URLs |
| `Merge` | merge and toMap for unions |
| `Prelude` | The official Dhall Prelude of helper functions |
