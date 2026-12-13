# Raku — A to Z (complete reference)

**एक नज़र में (हिंदी):** Raku में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 30 |
| Operators and punctuation | 14 |
| Number / literal forms | 9 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://docs.raku.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Raku is a large, expressive language with built-in grammars, junctions and lazy lists. It never replaced Perl 5.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Any` | Literal / constant | Undefined value | #569CD6 blue / #D19A66 orange |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `die` | Control keyword | Abort with an error | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `elsif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `False` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop over a list | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `given` | Control keyword | Topic-based branch | #C586C0 mauve / #C678DD purple |
| `grammar` | Keyword | Declare a grammar | #569CD6 blue / #C678DD purple |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `has` | Keyword | Declare an attribute | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `loop` | Control keyword | C-style loop | #C586C0 mauve / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `method` | Keyword | Declare a method | #569CD6 blue / #C678DD purple |
| `multi` | Modifier / annotation | Multiple dispatch | #569CD6 blue / #E06C75 red |
| `my` | Keyword | Declare a lexical variable | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Nil` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `our` | Keyword | Declare a package variable | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `proto` | Keyword | Declare a dispatch prototype | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `regex` | Keyword | Declare a regex | #569CD6 blue / #C678DD purple |
| `return` | Control keyword | Leave the subroutine | #C586C0 mauve / #C678DD purple |
| `role` | Keyword | Reusable behaviour, like a trait | #569CD6 blue / #C678DD purple |
| `rule` | Keyword | Declare a rule with whitespace significance | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `state` | Keyword | Variable that persists in a sub | #569CD6 blue / #C678DD purple |
| `sub` | Keyword | Declare a subroutine | #569CD6 blue / #C678DD purple |
| `submethod` | Keyword | Method not inherited | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `token` | Keyword | Declare a token in a grammar | #569CD6 blue / #C678DD purple |
| `True` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unless` | Control keyword | Negated conditional | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Given branch | #C586C0 mauve / #C678DD purple |
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Numeric equality | #D4D4D4 grey / #56B6C2 cyan |
| `eq` | Operator | String equality | #D4D4D4 grey / #56B6C2 cyan |
| `~~` | Operator | Smart match | #D4D4D4 grey / #56B6C2 cyan |
| `<=>` | Operator | Numeric comparison | #D4D4D4 grey / #56B6C2 cyan |
| `leg` | Operator | String comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `~` | Operator | String concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Pair constructor | #D4D4D4 grey / #56B6C2 cyan |
| `..` | Operator | Range | #D4D4D4 grey / #56B6C2 cyan |
| `=~ / !~` | Operator | Regex match | #D4D4D4 grey / #56B6C2 cyan |
| `xx` | Operator | String repetition | #D4D4D4 grey / #56B6C2 cyan |
| `Z` | Operator | Zip operator | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Int, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `3.14` | Rat, exact rational by default | #569CD6 blue / #D19A66 orange |
| `0.18` | Rat, exact | #569CD6 blue / #D19A66 orange |
| `1/3` | Rat | #569CD6 blue / #D19A66 orange |
| `1e-9` | Num, floating point | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `:sym` | Pair key | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Int` | Arbitrary-precision integer | #4EC9B0 teal / #E5C07B yellow |
| `Rat` | Exact rational, the default for decimals | #4EC9B0 teal / #E5C07B yellow |
| `Num` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `Str` | Text | #4EC9B0 teal / #E5C07B yellow |
| `Bool` | True or False | #4EC9B0 teal / #E5C07B yellow |
| `Array / Hash / Set` | Collections | #4EC9B0 teal / #E5C07B yellow |
| `Junction` | Any, all, one or none | #4EC9B0 teal / #E5C07B yellow |
| `Supply` | Asynchronous stream | #4EC9B0 teal / #E5C07B yellow |
| `Promise` | Asynchronous result | #4EC9B0 teal / #E5C07B yellow |
| `Grammar` | Parser definition | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `elems` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `grep` | Built-in function | Filter a list | #DCDCAA yellow / #61AFEF blue |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `join` | Built-in function | Join a list into text | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Transform a list | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Print a value | #DCDCAA yellow / #61AFEF blue |
| `put` | Built-in function | Print with a newline | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `say` | Built-in function | Print a value with a newline | #DCDCAA yellow / #61AFEF blue |
| `sort` | Built-in function | Order a list | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.raku`, `.rakumod`, `.p6` |
| Encoding | UTF-8 |
| Comment | `#`, `#\` ( embed ) for blocks |
| Tooling | Rakudo, zef packages, Comma IDE |
| Entry point | Top-level code in the main file |

## Part 7 — What the machine actually runs

Raku runs on the MoarVM or the JVM; MoarVM compiles to bytecode and JIT-compiles hot paths. Decimal literals are exact rationals by default, so `0.1 + 0.2 == 0.3` is true — a genuine improvement over IEEE-754 for money, at a performance cost. Grammars are first-class objects, which makes parsing a language feature rather than a library.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `CORE` | Built-in functions and operators on all types |
| `Grammar` | grammar, token, rule, regex for parsing |
| `Regex` | Regex syntax with named captures and grammars |
| `Supply / Channel` | Reactive and concurrent streams |
| `Promise` | Asynchronous results |
| `IO::Path` | File and directory objects |
| `DateTime` | Dates, times and durations |
| `Hash / Array / Set` | Collection types and operations |
| `Str / Int / Rat / Num` | Numeric and string types |
| `Junction` | Any, all, one, none for set-like comparisons |
| `NativeCall` | Bind to C libraries |
| `Test` | Built-in test functions |
| `Telemetry / Log` | Instrumentation |
