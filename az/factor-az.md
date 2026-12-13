# Factor — A to Z (complete reference)

**एक नज़र में (हिंदी):** Factor में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 26 |
| Operators and punctuation | 8 |
| Number / literal forms | 7 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://docs.factorcode.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Factor is a stack language: words consume and produce values on a stack, and quotations (`[ ]`) are function literals.

---

## Part 1 — Keywords, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `C` | Keyword | Define a C library binding | #569CD6 blue / #C678DD purple |
| `CONSTANT` | Keyword | Define a constant | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `drop` | Built-in function | Discard the top value | #DCDCAA yellow / #61AFEF blue |
| `dup` | Built-in function | Duplicate the top value | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `each` | Control keyword | Apply a quotation to each element | #C586C0 mauve / #C678DD purple |
| `ERROR` | Keyword | Define an error class | #569CD6 blue / #C678DD purple |
| `exclude` | Keyword | Exclude specific words | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |
| `from` | Keyword | Import specific words | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `GENERIC` | Keyword | Define a generic word | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional, consumes a boolean | #C586C0 mauve / #C678DD purple |
| `IN` | Keyword | Set the current vocabulary | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Transform each element | #DCDCAA yellow / #61AFEF blue |
| `MATH` | Keyword | Define a method by type | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nip` | Built-in function | Remove the second value | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `over` | Built-in function | Copy the second value to the top | #DCDCAA yellow / #61AFEF blue |

### Q

| Word | Category | What it does | Colour |
|---|---|---|---|
| `qualified` | Keyword | Use qualified names | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `reduce` | Built-in function | Fold a sequence | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `swap` | Built-in function | Exchange the top two values | #DCDCAA yellow / #61AFEF blue |
| `SYMBOL` | Keyword | Define a symbol | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `TUPLE` | Keyword | Define a tuple class | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `UNION` | Keyword | Define a union type | #569CD6 blue / #C678DD purple |
| `unless` | Control keyword | Run a quotation if false | #C586C0 mauve / #C678DD purple |
| `USING` | Keyword | Declare required vocabularies | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Run a quotation if true | #C586C0 mauve / #C678DD purple |
| `while` | Control keyword | Loop while true | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic on the stack | #D4D4D4 grey / #56B6C2 cyan |
| `mod` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `>` | Operator | Greater than | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `[ ]` | Operator | Quotation, a function literal | #D4D4D4 grey / #56B6C2 cyan |
| `{ }` | Operator | Array literal | #D4D4D4 grey / #56B6C2 cyan |
| `\u2192 (no)` | Operator | Not used; data flows by stack | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Float, double | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `f` | Float literal suffix | #569CD6 blue / #D19A66 orange |
| `t / f` | True and false | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `fixnum / bignum` | Integers, arbitrary precision | #4EC9B0 teal / #E5C07B yellow |
| `float` | Double-precision number | #4EC9B0 teal / #E5C07B yellow |
| `ratio` | Exact fraction | #4EC9B0 teal / #E5C07B yellow |
| `complex` | Complex number | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `array / vector` | Fixed and growable sequences | #4EC9B0 teal / #E5C07B yellow |
| `quotation` | Function literal | #4EC9B0 teal / #E5C07B yellow |
| `tuple` | Fixed group of values | #4EC9B0 teal / #E5C07B yellow |
| `hashtable` | Key-value map | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `drop` | Built-in function | Discard the top value | #DCDCAA yellow / #61AFEF blue |
| `dup` | Built-in function | Duplicate the top value | #DCDCAA yellow / #61AFEF blue |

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
| `map` | Built-in function | Apply a quotation to each element | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Print a value | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `reduce` | Built-in function | Fold a sequence | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `swap` | Built-in function | Exchange the top two values | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.factor` |
| Encoding | UTF-8 |
| Comment | `!` line, `#!` shebang |
| Tooling | Factor listener, `factor -run` |
| Packages | Vocabulary system, `require` |

## Part 7 — What the machine actually runs

Factor compiles words to native code through a JIT and keeps an image with all loaded vocabularies, which is why start-up is instant after the first build. Integers are arbitrary precision. The stack is the calling convention: a word's effect is described in a stack effect declaration such as `( x y -- z )`, which the compiler checks.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `kernel` | Core words: dup, drop, swap, call, if, quotations |
| `sequences` | map, filter, reduce, sort, group |
| `math` | Arithmetic, trigonometry, complex numbers |
| `strings` | String manipulation and formatting |
| `io` | Files, streams, console |
| `prettyprint` | Print values in a readable form |
| `vocabs` | Package and vocabulary management |
| `tools` | Inspector, profiler, test tools |
| `ui` | Graphical user interface toolkit |
| `http.server / http.client` | Web server and client |
| `db` | Database access layer |
| `regexp` | Regular expressions |
| `calendar` | Dates and times |
