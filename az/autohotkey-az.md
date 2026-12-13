# AutoHotkey — A to Z (complete reference)

**एक नज़र में (हिंदी):** AutoHotkey में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 21 |
| Operators and punctuation | 12 |
| Number / literal forms | 8 |
| Data types | 8 |
| Built-ins listed | 9 |
| Official reference | https://www.autohotkey.com/docs/v2/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Control keyword | #C586C0 mauve / #C678DD purple |
| Keyword | #569CD6 blue / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Literal / constant | #569CD6 blue / #D19A66 orange |

AutoHotkey v2 is a modern expression-based language; v1 scripts are not compatible. Hotkey definitions use `^`, `!`, `+`, `#` for Ctrl, Alt, Shift and Win.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `catch` | Control keyword | Handle an error | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `finally` | Control keyword | Always-run block | #C586C0 mauve / #C678DD purple |
| `for` | Control keyword | Iterate a collection | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `global` | Keyword | Global variable | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `local` | Keyword | Local variable | #569CD6 blue / #C678DD purple |
| `loop` | Control keyword | Repeat a block | #C586C0 mauve / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave a function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `static` | Modifier / annotation | Class-level member | #569CD6 blue / #E06C75 red |
| `super` | Keyword | Parent class access | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `this` | Keyword | Current instance | #569CD6 blue / #C678DD purple |
| `throw` | Control keyword | Throw an error | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unset` | Literal / constant | Variable has no value | #569CD6 blue / #D19A66 orange |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `//` | Operator | Integer division | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Assignment, or comparison inside an expression | #D4D4D4 grey / #56B6C2 cyan |
| `== !=` | Operator | Case-insensitive comparison | #D4D4D4 grey / #56B6C2 cyan |
| `=== !==` | Operator | Case-sensitive comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Word forms of the logical operators | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | Concatenate strings | #D4D4D4 grey / #56B6C2 cyan |
| `??` | Operator | Null-coalescing | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Fat arrow function | #D4D4D4 grey / #56B6C2 cyan |
| `^ ! + #` | Operator | Ctrl, Alt, Shift, Win modifiers | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, 64-bit | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Floating point | #569CD6 blue / #D19A66 orange |
| `0.18` | Floating point | #569CD6 blue / #D19A66 orange |
| `"text"` | String, double quotes | #569CD6 blue / #D19A66 orange |
| `'text'` | String, single quotes | #569CD6 blue / #D19A66 orange |
| `{a: 1}` | Object literal | #569CD6 blue / #D19A66 orange |
| `[1, 2]` | Array literal | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Integer` | 64-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `Float` | Double-precision number | #4EC9B0 teal / #E5C07B yellow |
| `String` | Text, UTF-16 internally | #4EC9B0 teal / #E5C07B yellow |
| `Object` | Associative array or class instance | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Integer-keyed object | #4EC9B0 teal / #E5C07B yellow |
| `Map` | Key-value object | #4EC9B0 teal / #E5C07B yellow |
| `Buffer` | Raw memory block | #4EC9B0 teal / #E5C07B yellow |
| `VarRef` | Reference to another variable | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Format` | Built-in function | Formatted string | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `InputBox` | Built-in function | Prompt for text | #DCDCAA yellow / #61AFEF blue |
| `InStr` | Built-in function | Find a substring | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `MsgBox` | Built-in function | Show a message box | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Round` | Built-in function | Round a number | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Sleep` | Built-in function | Pause execution | #DCDCAA yellow / #61AFEF blue |
| `StrLen` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |
| `StrReplace` | Built-in function | Replace text | #DCDCAA yellow / #61AFEF blue |
| `SubStr` | Built-in function | Part of a string | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.ahk` |
| Encoding | UTF-8 with BOM for reliable Unicode |
| Comment | `;` line, `/* */` block |
| Entry point | Top-level code plus hotkey definitions |

## Part 7 — What the machine actually runs

AutoHotkey v2 is an interpreter written in C++ that parses the script and executes it directly, calling the Win32 API for input hooks, window management and GUI. Numbers are 64-bit integers or doubles, and `SetFormat` controls how they print — which is why currency formatting in AHK needs explicit rounding.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Hotkeys` | Key combinations and remapping |
| `Hotstrings` | Text expansion |
| `Send / SendInput` | Simulate keystrokes |
| `Mouse functions` | Click, move, get position |
| `Window functions` | Activate, close, move, query windows |
| `Control functions` | Read and set control values in other programs |
| `Gui` | Build windows and controls |
| `File functions` | Read, write, copy, delete, list files |
| `String functions` | SubStr, StrReplace, RegExMatch, Format |
| `Math functions` | Round, Floor, Ceil, Abs, Mod |
| `Process functions` | Run, RunWait, ExitApp |
| `Clipboard` | Read and set clipboard content |
| `Registry` | Read and write registry keys |
| `ComObj` | Automate COM objects such as Excel |
