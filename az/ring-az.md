# Ring — A to Z (complete reference)

**एक नज़र में (हिंदी):** Ring में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 28 |
| Operators and punctuation | 11 |
| Number / literal forms | 7 |
| Data types | 5 |
| Built-ins listed | 8 |
| Official reference | https://ring-lang.github.io/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Ring aims to be small and practical: one language for console, GUI, web and mobile, with a gentle syntax.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `add` | Built-in function | Add to a list | #DCDCAA yellow / #61AFEF blue |
| `again` | Control keyword | Close a do loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `del` | Built-in function | Delete from a list | #DCDCAA yellow / #61AFEF blue |
| `do` | Control keyword | Start a loop body | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `elseif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `endif` | Control keyword | Close an if | #C586C0 mauve / #C678DD purple |
| `endwhile` | Control keyword | Close a while loop | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `func` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `give` | Built-in function | Read input | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `len` | Built-in function | Length of a string or list | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `new` | Operator | Create an object | #D4D4D4 grey / #56B6C2 cyan |
| `next` | Control keyword | Close a for loop | #C586C0 mauve / #C678DD purple |
| `NULL` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `off` | Control keyword | Close a switch | #C586C0 mauve / #C678DD purple |
| `on` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `other` | Control keyword | Switch fallback | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `package` | Keyword | Group code | #569CD6 blue / #C678DD purple |
| `put` | Built-in function | Print with a newline | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `see` | Built-in function | Print output | #DCDCAA yellow / #61AFEF blue |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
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
| `=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `+=` | Operator | Add and assign | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Object attribute access in some contexts | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Range | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, 64-bit | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Double | #569CD6 blue / #D19A66 orange |
| `0.18` | Double | #569CD6 blue / #D19A66 orange |
| `"text"` | String, double quotes | #569CD6 blue / #D19A66 orange |
| `'text'` | String, single quotes | #569CD6 blue / #D19A66 orange |
| `[1, 2]` | List | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `number` | Integer or double | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `list` | Ordered collection | #4EC9B0 teal / #E5C07B yellow |
| `object` | Instance of a class | #4EC9B0 teal / #E5C07B yellow |
| `pointer` | Reference to a variable | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `add` | Built-in function | Add to a list | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `find` | Built-in function | Position of a value | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `give` | Built-in function | Read input | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `len` | Built-in function | Length of a string or list | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `put` | Built-in function | Write with a newline | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `see` | Built-in function | Write output | #DCDCAA yellow / #61AFEF blue |
| `sort` | Built-in function | Sort a list | #DCDCAA yellow / #61AFEF blue |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `upper / lower` | Built-in function | Change case | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.ring` |
| Encoding | UTF-8 |
| Comment | `#`, `//` |
| Tooling | Ring IDE, Ring2EXE, Ring web library |
| Targets | Windows, Linux, macOS, Android, web |

## Part 7 — What the machine actually runs

Ring compiles the source to bytecode and runs it on its own small VM, with an option to generate a standalone executable. Numbers are 64-bit integers or doubles. The language's design goal is a short learning curve and a tiny footprint, not speed — heavy computation belongs elsewhere.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Core functions` | see, put, give, len, add, del, find, sort |
| `String functions` | upper, lower, left, right, substr, strcmp |
| `Math functions` | sin, cos, tan, sqrt, pow, random, ceil, floor |
| `List functions` | add, del, find, min, max, sum, sort |
| `File functions` | fopen, fread, fwrite, fclose, read, write |
| `Object system` | new, class, package, this |
| `GUI library` | window, button, textbox, listbox, event loop |
| `Web library` | Ring web server and MVC |
| `Database` | ODBC and SQLite access |
| `Serial port` | Serial communication functions |
