# Brainfuck — A to Z (complete reference)

**एक नज़र में (हिंदी):** Brainfuck में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 8 |
| Operators and punctuation | 3 |
| Number / literal forms | 4 |
| Data types | 2 |
| Built-ins listed | 3 |
| Official reference | https://en.wikipedia.org/wiki/Brainfuck |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Control keyword | #C586C0 mauve / #C678DD purple |

Brainfuck has exactly eight commands and is Turing complete. It is used to teach what a machine model actually requires.

---

## Part 1 — Keywords, A to Z

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `>` | Operator | Move the data pointer right | #D4D4D4 grey / #56B6C2 cyan |
| `<` | Operator | Move the data pointer left | #D4D4D4 grey / #56B6C2 cyan |
| `+` | Operator | Increment the current cell | #D4D4D4 grey / #56B6C2 cyan |
| `-` | Operator | Decrement the current cell | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | Output the current cell as a character | #D4D4D4 grey / #56B6C2 cyan |
| `,` | Operator | Read a character into the current cell | #D4D4D4 grey / #56B6C2 cyan |
| `[` | Control keyword | Jump forward past ] if the cell is zero | #C586C0 mauve / #C678DD purple |
| `]` | Control keyword | Jump back to [ if the cell is non-zero | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `> <` | Operator | Pointer movement | #D4D4D4 grey / #56B6C2 cyan |
| `+ -` | Operator | Cell arithmetic, modulo 256 | #D4D4D4 grey / #56B6C2 cyan |
| `[ ]` | Operator | Loop constructs | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `0` | Initial value of every cell | #569CD6 blue / #D19A66 orange |
| `255` | Maximum value before wrapping to 0 | #569CD6 blue / #D19A66 orange |
| `10` | Newline character, printed with a loop | #569CD6 blue / #D19A66 orange |
| `256` | Cells are bytes, so values wrap modulo 256 | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `byte cell` | 8-bit value, wraps modulo 256 | #4EC9B0 teal / #E5C07B yellow |
| `tape` | Array of cells, the only structure | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `.` | Built-in function | Output the current cell | #DCDCAA yellow / #61AFEF blue |
| `,` | Built-in function | Read a character into the cell | #DCDCAA yellow / #61AFEF blue |
| `[ ]` | Built-in function | Loop while the cell is non-zero | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.bf`, `.b` |
| Encoding | Any bytes; ASCII by convention |
| Comment | Any character that is not one of the eight commands is ignored |
| Implementations | Dozens, from 100-byte interpreters to compilers |

## Part 7 — What the machine actually runs

The whole model is a tape of byte cells and a pointer: eight instructions, each mapping to a handful of machine instructions. That is the point of the language — it shows the minimum needed for Turing completeness, and why real languages add types, names and structure on top.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `> <` | Move the data pointer |
| `+ -` | Increment and decrement the current cell |
| `. ,` | Output and input one character |
| `[ ]` | Loop while the current cell is non-zero |
