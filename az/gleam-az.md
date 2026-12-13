# Gleam — A to Z (complete reference)

**एक नज़र में (हिंदी):** Gleam में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 18 |
| Operators and punctuation | 10 |
| Number / literal forms | 8 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://gleam.run/documentation/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Gleam is a small statically typed language on the Erlang VM and JavaScript. There is no null and no exception: errors are values.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `as` | Keyword | Rename an import | #569CD6 blue / #C678DD purple |
| `assert` | Keyword | Bind or crash on a pattern | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Pattern match | #C586C0 mauve / #C678DD purple |
| `const` | Keyword | Declare a constant | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `external` | Keyword | Bind to a target-language function | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `False` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `fn` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Not a keyword — use case | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load a module | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Bind a value | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Nil` | Literal / constant | The unit value | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `opaque` | Modifier / annotation | Type with hidden internals | #569CD6 blue / #E06C75 red |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `panic` | Control keyword | Crash deliberately | #C586C0 mauve / #C678DD purple |
| `pub` | Modifier / annotation | Public visibility | #569CD6 blue / #E06C75 red |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `todo` | Keyword | Placeholder that crashes | #569CD6 blue / #C678DD purple |
| `True` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `type` | Keyword | Declare a type | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `use` | Keyword | Callback sugar for a function | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic; `/.` is float division | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Structural equality | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\|` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `\|>` | Operator | Pipe a value into a function | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | String concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function type | #D4D4D4 grey / #56B6C2 cyan |
| `<-` | Operator | Pattern binding in use | #D4D4D4 grey / #56B6C2 cyan |
| `..` | Operator | List spread in a pattern | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Int, arbitrary precision on Erlang | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Float | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `1_000` | Digit separator | #569CD6 blue / #D19A66 orange |
| `"text"` | UTF-8 binary string | #569CD6 blue / #D19A66 orange |
| `#(1, 2)` | Tuple | #569CD6 blue / #D19A66 orange |
| `[1, 2]` | List | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Int` | Whole number | #4EC9B0 teal / #E5C07B yellow |
| `Float` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `Bool` | True or False | #4EC9B0 teal / #E5C07B yellow |
| `String` | UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `List` | Linked list | #4EC9B0 teal / #E5C07B yellow |
| `Tuple` | Fixed group | #4EC9B0 teal / #E5C07B yellow |
| `Result(a, e)` | Ok or Error | #4EC9B0 teal / #E5C07B yellow |
| `BitArray` | Raw bytes | #4EC9B0 teal / #E5C07B yellow |
| `Nil` | No value | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `int.parse` | Built-in function | Text to integer | #DCDCAA yellow / #61AFEF blue |
| `int.to_string` | Built-in function | Integer to text | #DCDCAA yellow / #61AFEF blue |
| `io.println` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `list.filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |
| `list.map` | Built-in function | Transform a list | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `panic` | Built-in function | Abort with a message | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `result.map` | Built-in function | Transform a successful value | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `string.concat` | Built-in function | Join strings | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.gleam` |
| Encoding | UTF-8 |
| Comment | `//`, `////` for docs |
| Build | gleam build, gleam run, hex packages |
| Targets | Erlang and JavaScript |

## Part 7 — What the machine actually runs

Gleam compiles to Erlang source (then BEAM bytecode) or to JavaScript. On the Erlang target, integers are arbitrary precision, so they never overflow — a real advantage for money. On the JavaScript target, integers are doubles, so very large values lose precision; Gleam's types do not hide that difference, which is why the same code can behave differently across targets.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `gleam/bool` | Boolean helpers |
| `gleam/int` | parse, to_string, compare, min, max, absolute_value |
| `gleam/float` | parse, to_string, compare, ceiling, floor |
| `gleam/string` | split, join, trim, replace, length, uppercase |
| `gleam/list` | map, filter, fold, find, sort, zip |
| `gleam/result` | map, try, unwrap, or, then |
| `gleam/option` | map, unwrap, or, then |
| `gleam/dict` | Key-value map operations |
| `gleam/set` | Set operations |
| `gleam/io` | println, debug, read_line |
| `gleam/iterator` | Lazy sequences |
| `gleam/function` | identity, constant, flip, compose |
| `gleam/bit_array` | Binary data manipulation |
| `gleam/uri` | URL parsing |
| `gleam/http` | HTTP request and response types |
