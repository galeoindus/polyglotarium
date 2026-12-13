# Mercury — A to Z (complete reference)

**एक नज़र में (हिंदी):** Mercury में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 25 |
| Operators and punctuation | 12 |
| Number / literal forms | 6 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://mercurylang.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Mercury is a typed, pure logic language: modes and determinism declarations let the compiler check that predicates are correct and terminating.

---

## Part 1 — Keywords, A to Z

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `det` | Keyword | Exactly one solution | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fail` | Control keyword | Always fails | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `is` | Keyword | Mode: input | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `multi` | Keyword | At least one solution | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `no` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `nondet` | Keyword | Any number of solutions | #569CD6 blue / #C678DD purple |
| `not` | Control keyword | Negation | #C586C0 mauve / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `out` | Keyword | Mode: output | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `semidet` | Keyword | Zero or one solution | #569CD6 blue / #C678DD purple |
| `some` | Keyword | Existential quantification | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Always succeeds | #569CD6 blue / #D19A66 orange |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yes` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `:- module` | Keyword | Declare the module | #569CD6 blue / #C678DD purple |
| `:- interface` | Keyword | Public part of the module | #569CD6 blue / #C678DD purple |
| `:- implementation` | Keyword | Private part of the module | #569CD6 blue / #C678DD purple |
| `:- import_module` | Keyword | Import a module | #569CD6 blue / #C678DD purple |
| `:- pred` | Keyword | Declare a predicate | #569CD6 blue / #C678DD purple |
| `:- func` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |
| `:- type` | Keyword | Declare a type | #569CD6 blue / #C678DD purple |
| `:- mode` | Keyword | Declare argument modes | #569CD6 blue / #C678DD purple |
| `:- inst` | Keyword | Declare instantiation states | #569CD6 blue / #C678DD purple |
| `:- determinism` | Keyword | Declare determinism | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic on int and float | #D4D4D4 grey / #56B6C2 cyan |
| `//` | Operator | Integer division | #D4D4D4 grey / #56B6C2 cyan |
| `mod` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Unification | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality test | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `,` | Operator | Conjunction | #D4D4D4 grey / #56B6C2 cyan |
| `;` | Operator | Disjunction | #D4D4D4 grey / #56B6C2 cyan |
| `:-` | Operator | Rule or declaration | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | If-then | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Type class constraint | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Existential quantification | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, machine word | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | float, double | #569CD6 blue / #D19A66 orange |
| `0.18` | float | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `'A'` | character | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | Machine-sized integer | #4EC9B0 teal / #E5C07B yellow |
| `float` | Double-precision number | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `char` | One character | #4EC9B0 teal / #E5C07B yellow |
| `bool` | yes or no | #4EC9B0 teal / #E5C07B yellow |
| `list` | Linked list | #4EC9B0 teal / #E5C07B yellow |
| `map / set` | Ordered collections | #4EC9B0 teal / #E5C07B yellow |
| `maybe` | Present or absent | #4EC9B0 teal / #E5C07B yellow |
| `io.state` | Threaded state for input and output | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `error` | Built-in function | Abort with a message | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `int.to_string` | Built-in function | Integer to text | #DCDCAA yellow / #61AFEF blue |
| `io.nl` | Built-in function | Write a newline | #DCDCAA yellow / #61AFEF blue |
| `io.write_int` | Built-in function | Write an integer | #DCDCAA yellow / #61AFEF blue |
| `io.write_string` | Built-in function | Write text | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `list.foldl` | Built-in function | Fold a list | #DCDCAA yellow / #61AFEF blue |
| `list.map` | Built-in function | Apply a function to each element | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `string.length` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.m` |
| Encoding | UTF-8 |
| Comment | `%` |
| Build | mmc --make |
| Backends | C, Java, C#, Erlang |

## Part 7 — What the machine actually runs

Mercury compiles to C, then to machine code, with the compiler using modes and determinism to generate efficient code and to reject predicates that could fail unexpectedly. Integers are machine-sized and overflow wraps. Because purity is enforced, the generated code has no hidden state — which is why Mercury programs can be parallelised more safely than typical logic programs.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `mercury_builtin` | Core types: int, float, string, char, pred, func |
| `list` | List operations and predicates |
| `map` | Balanced tree map |
| `set` | Set operations |
| `string` | String manipulation |
| `io` | Input and output state |
| `require` | Assertions and error reporting |
| `exception` | Throw and catch exceptions |
| `dir / file` | Filesystem access |
| `float / int` | Numeric operations |
| `array` | Mutable arrays |
| `store` | Mutable references in a pure language |
| `benchmarking` | Timing helpers |
| `random` | Random numbers |
| `getopt` | Command-line option parsing |
