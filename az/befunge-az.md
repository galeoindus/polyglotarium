# Befunge — A to Z (complete reference)

**एक नज़र में (हिंदी):** Befunge में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 5 |
| Number / literal forms | 4 |
| Data types | 3 |
| Built-ins listed | 6 |
| Official reference | https://en.wikipedia.org/wiki/Befunge |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Befunge is two-dimensional: the instruction pointer moves right, left, up or down through the grid. It is an esoteric language for puzzles, not products.

---

## Part 1 — Keywords, A to Z

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `g` | Operator | Get a cell from the playfield | #D4D4D4 grey / #56B6C2 cyan |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `p` | Operator | Put a value into the playfield | #D4D4D4 grey / #56B6C2 cyan |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `v` | Operator | Move the instruction pointer down | #D4D4D4 grey / #56B6C2 cyan |

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `>` | Operator | Move the instruction pointer right | #D4D4D4 grey / #56B6C2 cyan |
| `<` | Operator | Move the instruction pointer left | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Move the instruction pointer up | #D4D4D4 grey / #56B6C2 cyan |
| `?` | Operator | Move in a random direction | #D4D4D4 grey / #56B6C2 cyan |
| `_` | Operator | Go right if zero, left otherwise | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Go down if zero, up otherwise | #D4D4D4 grey / #56B6C2 cyan |
| `+` | Operator | Add the top two stack values | #D4D4D4 grey / #56B6C2 cyan |
| `-` | Operator | Subtract | #D4D4D4 grey / #56B6C2 cyan |
| `*` | Operator | Multiply | #D4D4D4 grey / #56B6C2 cyan |
| `/` | Operator | Integer divide | #D4D4D4 grey / #56B6C2 cyan |
| `%` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |
| `!` | Operator | Logical not | #D4D4D4 grey / #56B6C2 cyan |
| ``` | Operator | Greater than | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Duplicate the top value | #D4D4D4 grey / #56B6C2 cyan |
| `\\` | Operator | Swap the top two values | #D4D4D4 grey / #56B6C2 cyan |
| `$` | Operator | Discard the top value | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | Output an integer | #D4D4D4 grey / #56B6C2 cyan |
| `,` | Operator | Output a character | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | Read an integer | #D4D4D4 grey / #56B6C2 cyan |
| `~` | Operator | Read a character | #D4D4D4 grey / #56B6C2 cyan |
| `#` | Operator | Trampoline, skip one cell | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Control keyword | End the program | #C586C0 mauve / #C678DD purple |
| `0-9` | Literal / constant | Push that digit | #569CD6 blue / #D19A66 orange |
| `"` | Literal / constant | Toggle string mode | #569CD6 blue / #D19A66 orange |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic on the stack | #D4D4D4 grey / #56B6C2 cyan |
| `! `` | Operator | Logical not and greater-than | #D4D4D4 grey / #56B6C2 cyan |
| `: \\ $` | Operator | Stack manipulation | #D4D4D4 grey / #56B6C2 cyan |
| `> < ^ v ?` | Operator | Direction control | #D4D4D4 grey / #56B6C2 cyan |
| `_ \|` | Operator | Conditional direction | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `0-9` | Single digit, pushed onto the stack | #569CD6 blue / #D19A66 orange |
| `"text"` | String mode pushes each character code | #569CD6 blue / #D19A66 orange |
| `32` | Space character code | #569CD6 blue / #D19A66 orange |
| `10` | Newline character code | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `integer` | Stack cell, the only type | #4EC9B0 teal / #E5C07B yellow |
| `character` | Pushed as its code point in string mode | #4EC9B0 teal / #E5C07B yellow |
| `playfield cell` | One byte of the 2D grid | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `.` | Built-in function | Output an integer | #DCDCAA yellow / #61AFEF blue |
| `,` | Built-in function | Output a character | #DCDCAA yellow / #61AFEF blue |
| `&` | Built-in function | Read an integer | #DCDCAA yellow / #61AFEF blue |
| `~` | Built-in function | Read a character | #DCDCAA yellow / #61AFEF blue |
| `:` | Built-in function | Duplicate the top value | #DCDCAA yellow / #61AFEF blue |
| `\` | Built-in function | Swap the top two values | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.bf`, `.befunge` |
| Encoding | ASCII |
| Comment | None — every character is code |
| Implementations | Befunge-93 and Befunge-98 interpreters |

## Part 7 — What the machine actually runs

Befunge is interpreted over a 80x25 grid of characters with an instruction pointer that can travel in four directions. The stack holds integers, so every value is effectively a machine word — and because the program can rewrite its own playfield with `p`, self-modifying code is the normal style.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Direction commands` | >, <, ^, v, ? for pointer movement |
| `Stack commands` | + - * / % ! ` : \ $ for arithmetic and stack control |
| `I/O commands` | . , & ~ for integer and character input and output |
| `Flow commands` | _ \| # @ for conditional movement and termination |
| `Self-modification` | g and p to read and write the playfield |
| `String mode` | " to push character codes |
