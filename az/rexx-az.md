# Rexx — A to Z (complete reference)

**एक नज़र में (हिंदी):** Rexx में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 29 |
| Operators and punctuation | 12 |
| Number / literal forms | 6 |
| Data types | 3 |
| Built-ins listed | 8 |
| Official reference | https://www.ibm.com/docs/en/zos/3.1.0?topic=rexx-restructured-extended-executor |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Rexx was designed so non-programmers could write useful scripts: everything is a string and `PARSE` handles text elegantly.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ARG` | Keyword | Read the script arguments | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CALL` | Keyword | Invoke a routine | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DO` | Control keyword | Start a block or loop | #C586C0 mauve / #C678DD purple |
| `DO i = 1 TO n` | Control keyword | Counted loop | #C586C0 mauve / #C678DD purple |
| `DO UNTIL` | Control keyword | Loop until true | #C586C0 mauve / #C678DD purple |
| `DO WHILE` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |
| `DROP` | Keyword | Remove a variable | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ELSE` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `END` | Control keyword | Close a block | #C586C0 mauve / #C678DD purple |
| `EXIT` | Control keyword | Leave the program | #C586C0 mauve / #C678DD purple |
| `EXPOSE` | Keyword | Make variables visible to a procedure | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `IF` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `ITERATE` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `LEAVE` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |
| `LENGTH` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `OTHERWISE` | Control keyword | Select fallback | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `PARSE` | Keyword | Split a string into variables | #569CD6 blue / #C678DD purple |
| `POS` | Built-in function | Position of a substring | #DCDCAA yellow / #61AFEF blue |
| `PROCEDURE` | Keyword | Start a procedure | #569CD6 blue / #C678DD purple |
| `PULL` | Keyword | Read a line of input | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `RETURN` | Control keyword | Leave the procedure | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SAY` | Keyword | Write a line of output | #569CD6 blue / #C678DD purple |
| `SELECT` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `SIGNAL` | Control keyword | Raise an error or condition | #C586C0 mauve / #C678DD purple |
| `SUBSTR` | Built-in function | Part of a string | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `THEN` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `UPPER / LOWER` | Built-in function | Change case | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `WHEN` | Control keyword | Select branch | #C586C0 mauve / #C678DD purple |
| `WORD` | Built-in function | The nth word of a string | #DCDCAA yellow / #61AFEF blue |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic, decimal, arbitrary precision | #D4D4D4 grey / #56B6C2 cyan |
| `//` | Operator | Integer division | #D4D4D4 grey / #56B6C2 cyan |
| `%` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `\=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | Logical AND | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Logical OR | #D4D4D4 grey / #56B6C2 cyan |
| `\u00ac` | Operator | Logical NOT | #D4D4D4 grey / #56B6C2 cyan |
| `\|\|` | Operator | String concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `= (assignment)` | Operator | Assignment, no separate operator | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Decimal, arbitrary precision by default | #569CD6 blue / #D19A66 orange |
| `0.18` | Decimal, exact | #569CD6 blue / #D19A66 orange |
| `1e-9` | Exponential notation | #569CD6 blue / #D19A66 orange |
| `'text'` | String, single or double quotes | #569CD6 blue / #D19A66 orange |
| `'00'x` | Hexadecimal string | #569CD6 blue / #D19A66 orange |
| `NUMERIC DIGITS 20` | Set arithmetic precision | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `string` | The only type; numbers are strings evaluated as needed | #4EC9B0 teal / #E5C07B yellow |
| `decimal` | Arbitrary-precision decimal arithmetic | #4EC9B0 teal / #E5C07B yellow |
| `stem` | Array-like variable with compound names | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `FORMAT` | Built-in function | Format a number | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `LENGTH` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `POS` | Built-in function | Position of a substring | #DCDCAA yellow / #61AFEF blue |
| `PULL` | Built-in function | Read a line of input | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SAY` | Built-in function | Write a line of output | #DCDCAA yellow / #61AFEF blue |
| `SUBSTR` | Built-in function | Part of a string | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `TRANSLATE` | Built-in function | Replace characters | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `WORDS` | Built-in function | Number of words | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.rexx`, `.cmd`, `.exec` |
| Encoding | EBCDIC on z/OS, ASCII elsewhere |
| Comment | `/* */` |
| Tooling | TSO/E REXX, Regina, ooRexx |
| Entry point | Top-level statements |

## Part 7 — What the machine actually runs

Rexx is interpreted, and its numbers are decimal strings evaluated to arbitrary precision — so `0.1 + 0.2` is exactly `0.3`, which makes it unusually safe for money. `NUMERIC DIGITS` controls precision and rounding. On z/OS it is the standard automation language, driving batch jobs and system commands.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `String functions` | LENGTH, SUBSTR, POS, WORDS, WORD, TRANSLATE, UPPER |
| `Arithmetic functions` | ABS, MAX, MIN, TRUNC, FORMAT |
| `Conversion` | C2D, D2C, C2X, X2C, B2X, X2B |
| `PARSE` | Template-based string splitting |
| `File I/O` | LINEIN, LINEOUT, CHARIN, CHAROUT, STREAM |
| `System` | ADDRESS, SYSCALL, SYSTEM, VALUE |
| `Date and time` | DATE, TIME |
| `Variable functions` | VALUE, SYMBOL, DROP, PROCEDURE, EXPOSE |
| `Error handling` | SIGNAL, CALL ON ERROR, TRACE |
| `Stack` | PUSH, QUEUE, PULL, MAKEBUF |
