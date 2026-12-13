# Janet — A to Z (complete reference)

**एक नज़र में (हिंदी):** Janet में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 28 |
| Operators and punctuation | 10 |
| Number / literal forms | 7 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://janet-lang.org/docs/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Janet is a small Lisp built for embedding: fast start-up, a single binary, PEG parsers and no dependencies.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `array` | Built-in function | Create an array | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Branch on constants | #C586C0 mauve / #C678DD purple |
| `cond` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `def` | Keyword | Bind a value | #569CD6 blue / #C678DD purple |
| `defglobal` | Keyword | Define a global | #569CD6 blue / #C678DD purple |
| `defmacro` | Keyword | Define a macro | #569CD6 blue / #C678DD purple |
| `defn` | Keyword | Define a function | #569CD6 blue / #C678DD purple |
| `do` | Keyword | Sequence of forms | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `each` | Control keyword | Iterate a collection | #C586C0 mauve / #C678DD purple |
| `error` | Built-in function | Raise an error | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `fn` | Keyword | Anonymous function | #569CD6 blue / #C678DD purple |
| `for` | Control keyword | Numeric loop | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Local bindings | #569CD6 blue / #C678DD purple |
| `loop` | Control keyword | Loop with bindings | #C586C0 mauve / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Print a value | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `string` | Built-in function | Build a string | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `table` | Built-in function | Create a table | #DCDCAA yellow / #61AFEF blue |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unless` | Control keyword | Body if false | #C586C0 mauve / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Define a mutable variable | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Body if true | #C586C0 mauve / #C678DD purple |
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Thread first | #D4D4D4 grey / #56B6C2 cyan |
| `->>` | Operator | Thread last | #D4D4D4 grey / #56B6C2 cyan |
| `..` | Operator | Range | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, 64-bit signed | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Double | #569CD6 blue / #D19A66 orange |
| `0.18` | Double | #569CD6 blue / #D19A66 orange |
| `"text"` | String, immutable | #569CD6 blue / #D19A66 orange |
| `@[1 2]` | Mutable array | #569CD6 blue / #D19A66 orange |
| `{:a 1}` | Table | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `number` | 64-bit integer or double | #4EC9B0 teal / #E5C07B yellow |
| `string` | Immutable byte string | #4EC9B0 teal / #E5C07B yellow |
| `symbol / keyword` | Interned names | #4EC9B0 teal / #E5C07B yellow |
| `array` | Mutable sequence | #4EC9B0 teal / #E5C07B yellow |
| `tuple` | Immutable sequence | #4EC9B0 teal / #E5C07B yellow |
| `table` | Mutable hash map | #4EC9B0 teal / #E5C07B yellow |
| `struct` | Immutable hash map | #4EC9B0 teal / #E5C07B yellow |
| `buffer` | Mutable byte buffer | #4EC9B0 teal / #E5C07B yellow |
| `fiber` | Coroutine | #4EC9B0 teal / #E5C07B yellow |
| `function` | Callable value | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `error` | Built-in function | Raise an error | #DCDCAA yellow / #61AFEF blue |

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
| `map` | Built-in function | Transform a sequence | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Write a value | #DCDCAA yellow / #61AFEF blue |
| `printf` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `string/format` | Built-in function | Build a formatted string | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `table/get` | Built-in function | Read a table key | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.janet` |
| Encoding | UTF-8 |
| Comment | `#` |
| Tooling | janet CLI, jpm packages |

## Part 7 — What the machine actually runs

Janet compiles each form to bytecode and runs it on a small register VM, with an optional native compiler for release builds. Numbers are 64-bit signed integers or doubles, so integer overflow wraps — use floats or check bounds when totalling money.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `core` | Arrays, tables, strings, buffers, tuples |
| `math` | Arithmetic and trigonometry |
| `string` | format, split, replace, find |
| `os` | Environment, processes, files |
| `file` | File reading and writing |
| `net` | TCP connections |
| `peg` | Parsing expression grammars |
| `fiber` | Coroutines and scheduling |
| `ev` | Event loop for async IO |
| `marshal` | Serialise and deserialise values |
| `json` | JSON encode and decode |
| `test` | Test framework |
| `compile` | Compile Janet code at run time |
