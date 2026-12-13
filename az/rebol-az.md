# REBOL — A to Z (complete reference)

**एक नज़र में (हिंदी):** REBOL में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 25 |
| Operators and punctuation | 12 |
| Number / literal forms | 7 |
| Data types | 11 |
| Built-ins listed | 8 |
| Official reference | https://www.rebol.com/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Literal / constant | #569CD6 blue / #D19A66 orange |

REBOL is built on the idea that code and data share one block structure, with many small dialects for specific tasks.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `append` | Built-in function | Add to a series | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `copy` | Built-in function | Copy a series | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `does` | Keyword | Define a function with no arguments | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `either` | Control keyword | Conditional with both branches | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `forall` | Control keyword | Iterate with an index | #C586C0 mauve / #C678DD purple |
| `foreach` | Control keyword | Iterate a series | #C586C0 mauve / #C678DD purple |
| `func` | Keyword | Define a function | #569CD6 blue / #C678DD purple |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `has` | Keyword | Define a function with locals | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `loop` | Control keyword | Repeat n times | #C586C0 mauve / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `make` | Built-in function | Construct a value of a type | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `none` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Write a line | #DCDCAA yellow / #61AFEF blue |
| `probe` | Built-in function | Print a value and return it | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `rebol` | Keyword | Start a script header | #569CD6 blue / #C678DD purple |
| `repeat` | Control keyword | Counted loop | #C586C0 mauve / #C678DD purple |
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `switch` | Control keyword | Branch on a value | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unless` | Control keyword | Negated conditional | #C586C0 mauve / #C678DD purple |
| `until` | Control keyword | Loop until true | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or xor` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Set a word | #D4D4D4 grey / #56B6C2 cyan |
| `:word` | Operator | Get a word's value | #D4D4D4 grey / #56B6C2 cyan |
| `'word` | Operator | Quote a word | #D4D4D4 grey / #56B6C2 cyan |
| `/` | Operator | Refinement in a function call | #D4D4D4 grey / #56B6C2 cyan |
| `[ ]` | Operator | Block, code and data | #D4D4D4 grey / #56B6C2 cyan |
| `( )` | Operator | Grouping | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer | #569CD6 blue / #D19A66 orange |
| `0.18` | Decimal, exact in REBOL | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `%1.5` | Percent value | #569CD6 blue / #D19A66 orange |
| `1.2.3` | Tuple, used for versions | #569CD6 blue / #D19A66 orange |
| `$1,180.00` | Money value, a native type | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `integer` | Whole number | #4EC9B0 teal / #E5C07B yellow |
| `decimal` | Exact decimal number | #4EC9B0 teal / #E5C07B yellow |
| `money` | Currency with exact arithmetic | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `char` | One character | #4EC9B0 teal / #E5C07B yellow |
| `block` | Ordered values, code and data | #4EC9B0 teal / #E5C07B yellow |
| `word` | Symbol | #4EC9B0 teal / #E5C07B yellow |
| `object` | Named fields | #4EC9B0 teal / #E5C07B yellow |
| `file` | Filesystem path | #4EC9B0 teal / #E5C07B yellow |
| `url` | Network address | #4EC9B0 teal / #E5C07B yellow |
| `date` | Date and time | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `append` | Built-in function | Add to a series | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `copy` | Built-in function | Copy a series | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `find` | Built-in function | Search a series | #DCDCAA yellow / #61AFEF blue |
| `form` | Built-in function | Convert to text | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length?` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |
| `load` | Built-in function | Parse text into values | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Write a line | #DCDCAA yellow / #61AFEF blue |
| `probe` | Built-in function | Print a value and return it | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.r`, `.reb` |
| Encoding | UTF-8 in REBOL 3 |
| Comment | `;` |
| Tooling | REBOL 3, Red (its descendant) |
| Model | Dialects: many small languages on one block structure |

## Part 7 — What the machine actually runs

REBOL is interpreted and famously self-contained: the whole runtime, GUI included, fitted in about a megabyte. It has a native money type with exact decimal arithmetic, which is rare and genuinely useful — `$1,180.00 * 2` stays exact rather than drifting the way a float would.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Series functions` | append, insert, remove, find, copy, sort |
| `String functions` | uppercase, lowercase, trim, replace, split |
| `Block functions` | foreach, repeat, loop, while, forall |
| `Math functions` | add, subtract, multiply, divide, power, random |
| `File functions` | read, write, exists?, delete, make-dir |
| `Network functions` | read http://, write, open for ports |
| `GUI dialect` | view with VID layout dialect |
| `Parse dialect` | parse for grammar-based matching |
| `Object functions` | make object!, context, in, bind |
