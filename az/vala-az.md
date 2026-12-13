# Vala — A to Z (complete reference)

**एक नज़र में (हिंदी):** Vala में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 12 |
| Number / literal forms | 7 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://valadoc.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Vala gives GNOME developers a modern object-oriented language that compiles to plain C using GObject, with no runtime beyond GLib.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `async` | Modifier / annotation | Asynchronous method | #569CD6 blue / #E06C75 red |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `catch` | Control keyword | Handle an error | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Declare a reference type | #569CD6 blue / #C678DD purple |
| `const` | Keyword | Compile-time constant | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `delegate` | Type / class | Callback type | #4EC9B0 teal / #E5C07B yellow |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Type / class | Enumeration | #4EC9B0 teal / #E5C07B yellow |
| `errordomain` | Keyword | Declare an error domain | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `foreach` | Control keyword | Iterate a collection | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `interface` | Keyword | Behaviour contract | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `namespace` | Keyword | Group declarations | #569CD6 blue / #C678DD purple |
| `null` | Literal / constant | No reference | #569CD6 blue / #D19A66 orange |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the method | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `signal` | Keyword | Declare a signal | #569CD6 blue / #C678DD purple |
| `struct` | Type / class | Value type | #4EC9B0 teal / #E5C07B yellow |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `throw` | Control keyword | Throw an error | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `using` | Keyword | Import a namespace | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Inferred variable | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yield` | Control keyword | Suspend an async method | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Value equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Lambda arrow | #D4D4D4 grey / #56B6C2 cyan |
| `?.` | Operator | Safe access | #D4D4D4 grey / #56B6C2 cyan |
| `??` | Operator | Null coalescing | #D4D4D4 grey / #56B6C2 cyan |
| `: ` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 32-bit | #569CD6 blue / #D19A66 orange |
| `42L` | int64 | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | double | #569CD6 blue / #D19A66 orange |
| `0.18` | double | #569CD6 blue / #D19A66 orange |
| `"text"` | String, UTF-8 | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | 32-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `int64` | 64-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `uint` | Unsigned integer | #4EC9B0 teal / #E5C07B yellow |
| `double / float` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `char` | One character | #4EC9B0 teal / #E5C07B yellow |
| `string` | UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `Array / GLib.List` | Collections | #4EC9B0 teal / #E5C07B yellow |
| `Object` | GObject instance | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `double.parse` | Built-in function | Text to double | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `GLib.HashTable` | Built-in function | Key-value map | #DCDCAA yellow / #61AFEF blue |
| `GLib.List` | Built-in function | Generic linked list | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `int.parse` | Built-in function | Text to integer | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Math.sqrt` | Built-in function | Square root | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Write text | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `stdout.printf` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |
| `string.length` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.vala`, `.vapi` bindings |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Build | valac, Meson |
| Output | Plain C, compiled with GCC |

## Part 7 — What the machine actually runs

valac translates Vala to C, which GCC then compiles to machine code; the only runtime is GLib and GObject. That means `int` is 32-bit two's complement and `double` is IEEE-754. Reference counting handles object lifetime, so a reference cycle leaks — the same trade-off Swift makes.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `GLib` | Core types and utilities: List, HashTable, String, File |
| `GObject` | Object system: classes, properties, signals |
| `Gio` | Files, streams, networking, settings |
| `Gtk` | Widgets and windows |
| `GLib.Math` | Mathematical functions |
| `GLib.Regex` | Regular expressions |
| `GLib.DateTime` | Dates and times |
| `GLib.Json (JsonGlib)` | JSON parsing and generation |
| `GLib.KeyFile` | Configuration files |
| `Soup` | HTTP client and server |
| `Sqlite` | SQLite database access |
| `Posix` | POSIX system calls |
