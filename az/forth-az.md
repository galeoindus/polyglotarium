# Forth — A to Z (complete reference)

**एक नज़र में (हिंदी):** Forth में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 30 |
| Operators and punctuation | 8 |
| Number / literal forms | 7 |
| Data types | 5 |
| Built-ins listed | 8 |
| Official reference | https://forth-standard.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Forth is a stack machine you program by defining words. The compiler is part of the language, so you extend it as you work.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `BEGIN` | Control keyword | Start a loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CONSTANT` | Keyword | Create a constant | #569CD6 blue / #C678DD purple |
| `CREATE` | Keyword | Create a defining word | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DO` | Control keyword | Counted loop | #C586C0 mauve / #C678DD purple |
| `DOES>` | Keyword | Define run-time behaviour | #569CD6 blue / #C678DD purple |
| `DROP` | Built-in function | Discard the top value | #DCDCAA yellow / #61AFEF blue |
| `DUP` | Built-in function | Duplicate the top value | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ELSE` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `EMIT` | Built-in function | Print one character | #DCDCAA yellow / #61AFEF blue |
| `EXIT` | Control keyword | Leave the word | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `I` | Built-in function | Loop index | #DCDCAA yellow / #61AFEF blue |
| `IF` | Control keyword | Conditional, consumes a flag | #C586C0 mauve / #C678DD purple |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `J` | Built-in function | Outer loop index | #DCDCAA yellow / #61AFEF blue |

### K

| Word | Category | What it does | Colour |
|---|---|---|---|
| `KEY` | Built-in function | Read one character | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `LOOP` | Control keyword | Close a counted loop | #C586C0 mauve / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `OVER` | Built-in function | Copy the second value | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `REPEAT` | Control keyword | Close a begin-while loop | #C586C0 mauve / #C678DD purple |
| `ROT` | Built-in function | Rotate the top three | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SWAP` | Built-in function | Exchange the top two | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `THEN` | Control keyword | Close a conditional | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `UNTIL` | Control keyword | Loop until true | #C586C0 mauve / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `VARIABLE` | Keyword | Create a variable | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `WHILE` | Control keyword | Loop while true | #C586C0 mauve / #C678DD purple |

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `:` | Keyword | Start a new word definition | #569CD6 blue / #C678DD purple |
| `;` | Control keyword | End the definition and compile it | #C586C0 mauve / #C678DD purple |
| `.` | Built-in function | Print the top value | #DCDCAA yellow / #61AFEF blue |
| `."` | Built-in function | Print a string | #DCDCAA yellow / #61AFEF blue |
| `@` | Built-in function | Fetch from an address | #DCDCAA yellow / #61AFEF blue |
| `!` | Built-in function | Store to an address | #DCDCAA yellow / #61AFEF blue |
| `+!` | Built-in function | Add to a stored value | #DCDCAA yellow / #61AFEF blue |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic on the stack | #D4D4D4 grey / #56B6C2 cyan |
| `MOD / MOD` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `< > ` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `AND OR XOR INVERT` | Operator | Bitwise, word forms | #D4D4D4 grey / #56B6C2 cyan |
| `1+ 1-` | Operator | Increment and decrement | #D4D4D4 grey / #56B6C2 cyan |
| `( )` | Operator | Comment in classic Forth | #D4D4D4 grey / #56B6C2 cyan |
| `\` | Operator | Line comment | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Cell, usually 64-bit | #569CD6 blue / #D19A66 orange |
| `$1F` | Hexadecimal, dialect dependent | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal in modern dialects | #569CD6 blue / #D19A66 orange |
| `-1` | All bits set, true in many Forths | #569CD6 blue / #D19A66 orange |
| `TRUE / FALSE` | Flag values, often -1 and 0 | #569CD6 blue / #D19A66 orange |
| `." text"` | Printed string | #569CD6 blue / #D19A66 orange |
| `S" text"` | String pushed as an address and length | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `cell` | One machine word, usually 64-bit | #4EC9B0 teal / #E5C07B yellow |
| `double cell` | Two cells for wide values | #4EC9B0 teal / #E5C07B yellow |
| `flag` | Cell holding true (often -1) or false (0) | #4EC9B0 teal / #E5C07B yellow |
| `address` | Pointer into memory | #4EC9B0 teal / #E5C07B yellow |
| `string` | Address plus length on the stack | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ALLOT` | Built-in function | Reserve memory | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DUP / DROP` | Built-in function | Duplicate or discard the top value | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `EMIT` | Built-in function | Print one character | #DCDCAA yellow / #61AFEF blue |

### K

| Word | Category | What it does | Colour |
|---|---|---|---|
| `KEY` | Built-in function | Read one character | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SWAP / OVER` | Built-in function | Reorder the stack | #DCDCAA yellow / #61AFEF blue |

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `."` | Built-in function | Print a string | #DCDCAA yellow / #61AFEF blue |
| `.` | Built-in function | Print a number | #DCDCAA yellow / #61AFEF blue |
| `@ / !` | Built-in function | Fetch from and store to memory | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.fth`, `.fs`, `.4th` |
| Encoding | ASCII; bytes |
| Comment | `( ... )` or `\` to end of line |
| Tooling | gforth, SwiftForth, Mecrisp for microcontrollers |

## Part 7 — What the machine actually runs

Forth compiles each word to a short sequence of machine-code addresses, threaded together — the classic indirect-threaded implementation. A whole system, compiler included, fits in a few kilobytes, which is why it survives in firmware and boot loaders. Numbers are cell-sized, so on a 64-bit build a cell is 8 bytes.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Core words` | DUP DROP SWAP OVER ROT + - * / = < > AND OR XOR |
| `Stack words` | .S DEPTH 2DUP 2DROP NIP TUCK |
| `Memory words` | @ ! +! ALLOT HERE C@ C! MOVE FILL |
| `Defining words` | : ; VARIABLE CONSTANT CREATE DOES> IMMEDIATE |
| `Control words` | IF ELSE THEN BEGIN UNTIL WHILE REPEAT DO LOOP +LOOP |
| `String words` | ." S" TYPE EMIT KEY ACCEPT |
| `Number words` | NUMBER> . U. BASE HEX DECIMAL |
| `Compiler words` | ' ['] LITERAL POSTPONE STATE |
| `Exceptions` | CATCH THROW ABORT ABORT" |
| `Files` | OPEN-FILE READ-FILE WRITE-FILE CLOSE-FILE |
