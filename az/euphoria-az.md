# Euphoria — A to Z (complete reference)

**एक नज़र में (हिंदी):** Euphoria में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 26 |
| Operators and punctuation | 7 |
| Number / literal forms | 7 |
| Data types | 4 |
| Built-ins listed | 8 |
| Official reference | https://openeuphoria.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |

Euphoria has one compound type (the sequence) and an atom, with optional type checking and an interpreter that compiles to C for speed.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `atom` | Type / class | Single number | #4EC9B0 teal / #E5C07B yellow |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Break out of a switch | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `constant` | Keyword | Define a constant | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do` | Control keyword | Start the loop body | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `elsif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `end for` | Control keyword | Close a for loop | #C586C0 mauve / #C678DD purple |
| `end if` | Control keyword | Close a conditional | #C586C0 mauve / #C678DD purple |
| `end while` | Control keyword | Close a while loop | #C586C0 mauve / #C678DD purple |
| `exit` | Control keyword | Leave the loop | #C586C0 mauve / #C678DD purple |
| `export` | Keyword | Export a symbol | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `for` | Control keyword | Counted loop | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `include` | Keyword | Include a file | #569CD6 blue / #C678DD purple |
| `integer` | Type / class | Whole number | #4EC9B0 teal / #E5C07B yellow |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `namespace` | Keyword | Named scope | #569CD6 blue / #C678DD purple |
| `not` | Operator | Logical negation | #D4D4D4 grey / #56B6C2 cyan |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `object` | Type / class | Atom or sequence | #4EC9B0 teal / #E5C07B yellow |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `procedure` | Keyword | Declare a procedure | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the routine | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sequence` | Type / class | Array of atoms | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `type` | Keyword | Define a user type | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |
| `with` | Keyword | Scoped include | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | String or sequence concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or xor` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& (bitwise)` | Operator | Bitwise AND on integers | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, 32-bit | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Atom, floating point | #569CD6 blue / #D19A66 orange |
| `0.18` | Atom | #569CD6 blue / #D19A66 orange |
| `"text"` | Sequence of character codes | #569CD6 blue / #D19A66 orange |
| `{1, 2, 3}` | Sequence literal | #569CD6 blue / #D19A66 orange |
| `{}` | Empty sequence | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `atom` | A single number | #4EC9B0 teal / #E5C07B yellow |
| `sequence` | Array of atoms or nested sequences | #4EC9B0 teal / #E5C07B yellow |
| `integer` | Whole number, 32-bit | #4EC9B0 teal / #E5C07B yellow |
| `object` | Either an atom or a sequence | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `append` | Built-in function | Add to a sequence | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `find` | Built-in function | Position of a value | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `gets` | Built-in function | Read a line of input | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `printf` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |
| `puts` | Built-in function | Write a string | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `repeat` | Built-in function | Build a repeated sequence | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sprintf` | Built-in function | Build a formatted string | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.ex`, `.exw`, `.e` |
| Encoding | ASCII source; strings are sequences of codes |
| Comment | `--` |
| Tooling | eui interpreter, euc translator to C |

## Part 7 — What the machine actually runs

The Euphoria interpreter parses to an internal form and runs it; the `euc` translator converts the program to C and compiles that to machine code for speed. Integers are 32-bit and overflow raises an error rather than wrapping — unusual, and useful. Sequences carry their own length, so bounds are checked on every access.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Standard library` | sequence, atom, map, string, math, io, os, regex |
| `sequence.e` | Sequence operations: append, prepend, slice, find |
| `map.e` | Hash map implementation |
| `math.e` | Trigonometric, logarithmic and rounding functions |
| `io.e` | Formatted input and output, file handling |
| `os.e` | Environment, paths, process control |
| `regex.e` | Regular expressions |
| `datetime.e` | Dates and times |
| `sort.e` | Sorting routines |
| `pretty.e` | Pretty-print data structures |
| `rand.e` | Random numbers |
| `console.e` | Coloured console output and prompts |
