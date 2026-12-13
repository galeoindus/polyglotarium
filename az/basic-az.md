# BASIC — A to Z (complete reference)

**एक नज़र में (हिंदी):** BASIC में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 8 |
| Number / literal forms | 6 |
| Data types | 5 |
| Built-ins listed | 8 |
| Official reference | https://en.wikipedia.org/wiki/BASIC |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |

Classic BASIC used line numbers and `GOTO`. Modern dialects (FreeBASIC, QB64, BBC BASIC) add structured control flow.

---

## Part 1 — Keywords, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CLS` | Keyword | Clear the screen | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DATA` | Keyword | Inline data for READ | #569CD6 blue / #C678DD purple |
| `DEF FN` | Keyword | Define a function | #569CD6 blue / #C678DD purple |
| `DIM` | Keyword | Declare an array | #569CD6 blue / #C678DD purple |
| `DO` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ELSE` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `END` | Control keyword | End the program | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `FOR` | Control keyword | Counted loop | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `GOSUB` | Control keyword | Call a subroutine at a line | #C586C0 mauve / #C678DD purple |
| `GOTO` | Control keyword | Jump to a line number | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `IF` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `INPUT` | Keyword | Read input from the user | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `LET` | Keyword | Assign a value, often optional | #569CD6 blue / #C678DD purple |
| `LOOP` | Control keyword | End of a do loop | #C586C0 mauve / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `NEXT` | Control keyword | End of the for loop | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `PRINT` | Keyword | Write output | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `RANDOMIZE` | Keyword | Seed the random generator | #569CD6 blue / #C678DD purple |
| `READ` | Keyword | Read the next DATA item | #569CD6 blue / #C678DD purple |
| `REM` | Keyword | Comment | #569CD6 blue / #C678DD purple |
| `RETURN` | Control keyword | Return from a subroutine | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `STEP` | Control keyword | Loop increment | #C586C0 mauve / #C678DD purple |
| `STOP` | Control keyword | Pause execution | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `THEN` | Control keyword | Start the true branch | #C586C0 mauve / #C678DD purple |
| `TO` | Control keyword | Loop bound | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `UNTIL` | Control keyword | Loop until true | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `WEND` | Control keyword | End of the while loop | #C586C0 mauve / #C678DD purple |
| `WHILE` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `MOD` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Assignment or comparison, depending on context | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | Not equal | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `AND OR NOT` | Operator | Logical, word forms | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | String concatenation in many dialects | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `10` | Line number in classic BASIC | #569CD6 blue / #D19A66 orange |
| `42` | Integer or float, dialect dependent | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal in later dialects | #569CD6 blue / #D19A66 orange |
| `3.14` | Floating point | #569CD6 blue / #D19A66 orange |
| `0.18` | Floating point | #569CD6 blue / #D19A66 orange |
| `"text"` | String, double quotes | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `INTEGER` | Whole numbers, dialect dependent width | #4EC9B0 teal / #E5C07B yellow |
| `SINGLE / DOUBLE` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `STRING` | Text | #4EC9B0 teal / #E5C07B yellow |
| `ARRAY` | Indexed collection | #4EC9B0 teal / #E5C07B yellow |
| `VARIANT` | Any type, in later dialects | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ABS / SQR` | Built-in function | Absolute value and square root | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CHR$ / ASC` | Built-in function | Character and code point | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `INT / FIX` | Built-in function | Round down and truncate | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `LEFT$ / RIGHT$` | Built-in function | Substring from either end | #DCDCAA yellow / #61AFEF blue |
| `LEN` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `MID$` | Built-in function | Substring from a position | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `RND` | Built-in function | Pseudo-random number | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `STR$ / VAL` | Built-in function | Number to text and back | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.bas`, `.bb`, `.frm` |
| Encoding | ASCII historically |
| Comment | `REM` or `'` |
| Dialects | FreeBASIC, QB64, BBC BASIC, PureBasic, Small Basic |

## Part 7 — What the machine actually runs

Classic BASIC was tokenised line by line: keywords became single bytes, which is why 8-bit machines could fit a whole interpreter in 8 KB. Numbers were often Microsoft Binary Format or 5-byte floats rather than IEEE-754, so results differed between machines — a real portability trap in the 1980s.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `PRINT / INPUT` | Console output and input |
| `String functions` | LEFT$, RIGHT$, MID$, LEN, CHR$, ASC, STR$, VAL |
| `Math functions` | ABS, INT, SQR, SIN, COS, RND, SGN |
| `File I/O` | OPEN, CLOSE, PRINT#, INPUT# |
| `DATA / READ` | Inline data statements |
| `Error handling` | ON ERROR GOTO, RESUME, ERR |
| `Graphics (dialects)` | SCREEN, PSET, LINE, CIRCLE, PAINT |
| `Sound (dialects)` | SOUND, BEEP, PLAY |
