# ALGOL — A to Z (complete reference)

**एक नज़र में (हिंदी):** ALGOL में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 20 |
| Operators and punctuation | 7 |
| Number / literal forms | 5 |
| Data types | 6 |
| Built-ins listed | 6 |
| Official reference | https://www.algol60.org/report1960.htm |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Control keyword | #C586C0 mauve / #C678DD purple |
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Modifier / annotation | #569CD6 blue / #E06C75 red |

ALGOL 60 is historical but every modern block structure descends from it: `begin`/`end`, `if`/`then`/`else`, and BNF grammar notation.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `array` | Type / class | Indexed collection | #4EC9B0 teal / #E5C07B yellow |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `begin` | Control keyword | Start a block | #C586C0 mauve / #C678DD purple |
| `Boolean` | Type / class | true or false | #4EC9B0 teal / #E5C07B yellow |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `comment` | Keyword | Inline comment keyword | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do` | Control keyword | Start the loop body | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close a block | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `goto` | Control keyword | Jump to a label | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `integer` | Type / class | Whole-number type | #4EC9B0 teal / #E5C07B yellow |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `own` | Modifier / annotation | Persistent local variable | #569CD6 blue / #E06C75 red |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `procedure` | Keyword | Declare a procedure | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `real` | Type / class | Floating-point type | #4EC9B0 teal / #E5C07B yellow |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `step` | Control keyword | Loop increment | #C586C0 mauve / #C678DD purple |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | Start the true branch | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `until` | Control keyword | Loop bound | #C586C0 mauve / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `value` | Keyword | Call by value parameter | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Loop condition | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic, `/` is real division | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Exponentiation in ALGOL 60 | #D4D4D4 grey / #56B6C2 cyan |
| `:=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality, also the definition symbol | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical operators | #D4D4D4 grey / #56B6C2 cyan |
| `\u2282 / \u2283` | Operator | Set membership operators in ALGOL 68 | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer | #569CD6 blue / #D19A66 orange |
| `10` | Decimal integer, base 10 prefix | #569CD6 blue / #D19A66 orange |
| `2.5` | Real, decimal exponent form | #569CD6 blue / #D19A66 orange |
| `0.18` | Real | #569CD6 blue / #D19A66 orange |
| `'A' (no)` | ALGOL 60 has no character type | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `integer` | Whole numbers | #4EC9B0 teal / #E5C07B yellow |
| `real` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `Boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `array` | Indexed collection | #4EC9B0 teal / #E5C07B yellow |
| `procedure` | Callable routine | #4EC9B0 teal / #E5C07B yellow |
| `string` | Character array in ALGOL 68 | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abs` | Built-in function | Absolute value | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `entier` | Built-in function | Largest integer not greater than a real | #DCDCAA yellow / #61AFEF blue |
| `exp / ln` | Built-in function | Exponential and logarithm | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sign` | Built-in function | Sign of a number | #DCDCAA yellow / #61AFEF blue |
| `sin / cos / arctan` | Built-in function | Trigonometric functions | #DCDCAA yellow / #61AFEF blue |
| `sqrt` | Built-in function | Square root | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.alg`, `.algol` |
| Encoding | ASCII |
| Comment | `comment ... ;` or `%` in some dialects |
| Status | Historical; no production use |

## Part 7 — What the machine actually runs

ALGOL compilers produced machine code, and the language introduced the idea that a compiler could be specified formally in BNF. Its call-by-name parameter passing was implemented as a thunk — code that re-evaluates the argument each time it is used, an idea that survives in modern lazy evaluation.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Standard functions` | abs, sign, sqrt, sin, cos, exp, ln |
| `Standard I/O` | print and read procedures, implementation specific |
| `Standard types` | integer, real, Boolean, array, string |
