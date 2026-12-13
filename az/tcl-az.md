# Tcl — A to Z (complete reference)

**एक नज़र में (हिंदी):** Tcl में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 28 |
| Operators and punctuation | 13 |
| Number / literal forms | 7 |
| Data types | 7 |
| Built-ins listed | 8 |
| Official reference | https://www.tcl-lang.org/man/tcl8.6/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Tcl is a small scripting language where every command is a string and every value is a string. It embeds easily in C applications.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `catch` | Control keyword | Trap an error | #C586C0 mauve / #C678DD purple |
| `close` | Built-in function | Close a channel | #DCDCAA yellow / #61AFEF blue |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `elseif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `error` | Control keyword | Raise an error | #C586C0 mauve / #C678DD purple |
| `expr` | Built-in function | Evaluate an expression | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `for` | Control keyword | C-style loop | #C586C0 mauve / #C678DD purple |
| `foreach` | Control keyword | Iterate a list | #C586C0 mauve / #C678DD purple |
| `format` | Built-in function | Formatted string | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `incr` | Built-in function | Increment a variable | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lappend` | Built-in function | Append to a list | #DCDCAA yellow / #61AFEF blue |
| `lindex` | Built-in function | Element of a list | #DCDCAA yellow / #61AFEF blue |
| `llength` | Built-in function | Length of a list | #DCDCAA yellow / #61AFEF blue |
| `lsearch` | Built-in function | Find in a list | #DCDCAA yellow / #61AFEF blue |
| `lsort` | Built-in function | Sort a list | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `open` | Built-in function | Open a file or channel | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `proc` | Keyword | Define a procedure | #569CD6 blue / #C678DD purple |
| `puts` | Built-in function | Write output | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the procedure | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set` | Keyword | Assign a value | #569CD6 blue / #C678DD purple |
| `source` | Built-in function | Evaluate a file | #DCDCAA yellow / #61AFEF blue |
| `string` | Built-in function | String operations | #DCDCAA yellow / #61AFEF blue |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic inside expr | #D4D4D4 grey / #56B6C2 cyan |
| `%` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality inside expr | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `eq / ne` | Operator | String comparison | #D4D4D4 grey / #56B6C2 cyan |
| `in / ni` | Operator | List membership | #D4D4D4 grey / #56B6C2 cyan |
| `[ ]` | Operator | Command substitution | #D4D4D4 grey / #56B6C2 cyan |
| `{ }` | Operator | Literal grouping, no substitution | #D4D4D4 grey / #56B6C2 cyan |
| `" "` | Operator | Grouping with substitution | #D4D4D4 grey / #56B6C2 cyan |
| `$` | Operator | Variable substitution | #D4D4D4 grey / #56B6C2 cyan |
| `\` | Operator | Escape | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, arbitrary precision in expr | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Double inside expr | #569CD6 blue / #D19A66 orange |
| `0.18` | Double | #569CD6 blue / #D19A66 orange |
| `"text"` | String with substitution | #569CD6 blue / #D19A66 orange |
| `{text}` | Literal string | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans in expr | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `string` | The only value type at the language level | #4EC9B0 teal / #E5C07B yellow |
| `integer` | Arbitrary precision inside expr | #4EC9B0 teal / #E5C07B yellow |
| `double` | Floating point inside expr | #4EC9B0 teal / #E5C07B yellow |
| `list` | String interpreted as a list | #4EC9B0 teal / #E5C07B yellow |
| `dictionary` | Key-value store | #4EC9B0 teal / #E5C07B yellow |
| `array` | Variable with string keys | #4EC9B0 teal / #E5C07B yellow |
| `channel` | Open file or socket | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `expr` | Built-in function | Evaluate an expression | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `format` | Built-in function | Build a formatted string | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lindex` | Built-in function | Element of a list | #DCDCAA yellow / #61AFEF blue |
| `llength` | Built-in function | Length of a list | #DCDCAA yellow / #61AFEF blue |
| `lsort` | Built-in function | Sort a list | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `puts` | Built-in function | Write a line | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set` | Built-in function | Assign a value | #DCDCAA yellow / #61AFEF blue |
| `string length` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.tcl`, `.tk` |
| Encoding | UTF-8 in Tcl 8.1+ |
| Comment | `#` at command start |
| Tooling | tclsh, wish, Expect, Tcllib |
| Embedding | C API, widely used inside EDA tools |

## Part 7 — What the machine actually runs

Tcl is interpreted: every command is a string, parsed into words, and dispatched to a C function. Numbers become integers or doubles inside `expr`, and integers are arbitrary precision, so totals never overflow. Because everything is a string, there is no type checking — which is why `if {$x == 1}` needs braces, or the comparison happens before `expr` sees it.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Core commands` | set, expr, if, while, for, foreach, proc, return |
| `String commands` | string length, range, index, map, match, trim |
| `List commands` | list, lappend, lindex, llength, lsearch, lsort, lrange |
| `Dictionary commands` | dict create, set, get, keys, values, for |
| `File commands` | open, close, read, gets, puts, file, glob |
| `Channel commands` | fconfigure, flush, eof, seek, tell |
| `Process commands` | exec, pid, wait, open with a pipe |
| `Time and clock` | clock seconds, format, scan, clicks |
| `Regular expressions` | regexp, regsub |
| `Namespaces` | namespace eval, variable, export, import |
| `OO system` | oo::class, oo::object, method, constructor |
| `Safe interpreter` | interp create -safe for sandboxing |
