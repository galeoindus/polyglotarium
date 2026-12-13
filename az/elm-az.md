# Elm — A to Z (complete reference)

**एक नज़र में (हिंदी):** Elm में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 13 |
| Number / literal forms | 7 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://guide.elm-lang.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Elm is purely functional and compiles to JavaScript. There are no run-time exceptions in application code and no null.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `alias` | Keyword | Record alias | #569CD6 blue / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Bool` | Type / class | Boolean | #4EC9B0 teal / #E5C07B yellow |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Pattern match | #C586C0 mauve / #C678DD purple |
| `Cmd` | Type / class | Side-effect command | #4EC9B0 teal / #E5C07B yellow |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `exposing` | Keyword | List what is public | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Float` | Type / class | IEEE-754 double | #4EC9B0 teal / #E5C07B yellow |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load a module | #569CD6 blue / #C678DD purple |
| `in` | Keyword | Start the body | #569CD6 blue / #C678DD purple |
| `init` | Keyword | Initial model | #569CD6 blue / #C678DD purple |
| `Int` | Type / class | 64-bit integer | #4EC9B0 teal / #E5C07B yellow |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Local bindings | #569CD6 blue / #C678DD purple |
| `List` | Type / class | Linked list | #4EC9B0 teal / #E5C07B yellow |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Maybe` | Type / class | Just a value or Nothing | #4EC9B0 teal / #E5C07B yellow |
| `module` | Keyword | Declare the module | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Nothing` | Literal / constant | Empty Maybe | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `of` | Control keyword | Start the branches | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `port` | Keyword | JavaScript interop boundary | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Result` | Type / class | Ok or Err | #4EC9B0 teal / #E5C07B yellow |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `String` | Type / class | Text | #4EC9B0 teal / #E5C07B yellow |
| `Sub` | Type / class | Subscription | #4EC9B0 teal / #E5C07B yellow |
| `subscriptions` | Keyword | Listen to external events | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `type` | Keyword | Define a type | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `update` | Keyword | State transition function | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `view` | Keyword | Render the model | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic; `/` is float division | #D4D4D4 grey / #56B6C2 cyan |
| `//` | Operator | Integer division | #D4D4D4 grey / #56B6C2 cyan |
| `++` | Operator | List or string concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Structural equality | #D4D4D4 grey / #56B6C2 cyan |
| `/=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison, comparable types only | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| ` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `\|>` | Operator | Forward pipe | #D4D4D4 grey / #56B6C2 cyan |
| `<\|` | Operator | Backward pipe | #D4D4D4 grey / #56B6C2 cyan |
| `>>` | Operator | Function composition | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function type | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Prepend to a list | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Definition | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Int | #569CD6 blue / #D19A66 orange |
| `3.14` | Float | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `"""text"""` | Multi-line string | #569CD6 blue / #D19A66 orange |
| `True/False` | Bool | #569CD6 blue / #D19A66 orange |
| `()` | Unit | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Int` | 64-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `Float` | IEEE-754 double | #4EC9B0 teal / #E5C07B yellow |
| `Bool` | True or False | #4EC9B0 teal / #E5C07B yellow |
| `Char` | One Unicode character | #4EC9B0 teal / #E5C07B yellow |
| `String` | Text | #4EC9B0 teal / #E5C07B yellow |
| `List` | Linked list | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Indexed, for fast random access | #4EC9B0 teal / #E5C07B yellow |
| `Dict / Set` | Key-value and unique collections | #4EC9B0 teal / #E5C07B yellow |
| `Maybe / Result` | Optional and fallible | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Debug.log` | Built-in function | Print a value during development | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `List.filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |
| `List.foldl` | Built-in function | Fold from the left | #DCDCAA yellow / #61AFEF blue |
| `List.map` | Built-in function | Apply a function to each element | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Maybe.withDefault` | Built-in function | Fallback for an absent value | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `String.join` | Built-in function | Join text | #DCDCAA yellow / #61AFEF blue |
| `String.split` | Built-in function | Split text | #DCDCAA yellow / #61AFEF blue |
| `String.toInt` | Built-in function | Parse an integer | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.elm` |
| Encoding | UTF-8 |
| Comment | `--`, `{- -}` blocks |
| Build | elm make, elm reactor |
| Compiles to | JavaScript |

## Part 7 — What the machine actually runs

Elm compiles to JavaScript with an optimised, dead-code-eliminated output, so the browser runs JavaScript semantics underneath: numbers are IEEE-754 doubles. Elm hides that by giving you `Int` and `Float` as separate types, so an integer operation never silently becomes a float. Runtime exceptions are eliminated by making every failure a value (`Maybe`, `Result`).

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Basics` | Int, Float, String, Bool, arithmetic, comparison |
| `List` | map, filter, foldl, sortBy, head, length |
| `Dict / Set` | Key-value and unique collections |
| `Maybe / Result` | Optional and fallible values |
| `String` | split, join, toInt, fromInt, replace |
| `Char` | Character tests and conversion |
| `Tuple` | Pairs and triples |
| `Debug` | log and toString for development |
| `Cmd / Sub` | Effects and subscriptions in the Elm Architecture |
| `Platform` | Program construction: sandbox, element, document |
| `Html / Html.Attributes` | HTML rendering |
| `Json.Decode / Json.Encode` | JSON parsing and building |
| `Time / Task` | Time values and side-effect tasks |
| `Random` | Random value generators |
| `Browser` | Navigation, history and URLs |
