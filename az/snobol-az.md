# SNOBOL — A to Z (complete reference)

**एक नज़र में (हिंदी):** SNOBOL में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 24 |
| Operators and punctuation | 10 |
| Number / literal forms | 6 |
| Data types | 5 |
| Built-ins listed | 8 |
| Official reference | https://www.regressive.org/snobol4/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Variable / register | #9CDCFE light blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Keyword | #569CD6 blue / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

SNOBOL made pattern matching the central language construct, decades before regular expressions became standard.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ANY` | Built-in function | Match any one of a set | #DCDCAA yellow / #61AFEF blue |
| `ARB` | Built-in function | Match any characters, shortest | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `BREAK` | Built-in function | Match up to a character set | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DATA` | Keyword | Declare data for a pattern | #569CD6 blue / #C678DD purple |
| `DEFINE` | Keyword | Define a function | #569CD6 blue / #C678DD purple |
| `DUMP` | Keyword | Print program state | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `END` | Control keyword | End the program | #C586C0 mauve / #C678DD purple |
| `EQ` | Built-in function | Numeric equality test | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `FAIL` | Control keyword | Force the statement to fail | #C586C0 mauve / #C678DD purple |
| `FRETURN` | Control keyword | Return failure from a function | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `IDENT` | Built-in function | String identity test | #DCDCAA yellow / #61AFEF blue |
| `INPUT` | Variable / register | Standard input | #9CDCFE light blue / #E06C75 red |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `LEN` | Built-in function | Match a fixed number of characters | #DCDCAA yellow / #61AFEF blue |
| `LT / GT` | Built-in function | Numeric comparison | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `NE` | Built-in function | Numeric inequality | #DCDCAA yellow / #61AFEF blue |
| `NRETURN` | Control keyword | Return null from a function | #C586C0 mauve / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `OUTPUT` | Variable / register | Standard output | #9CDCFE light blue / #E06C75 red |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `POS` | Built-in function | Match at a position | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `RETURN` | Control keyword | Return from a function | #C586C0 mauve / #C678DD purple |
| `RPOS` | Built-in function | Match at a position from the end | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SIZE` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |
| `SPAN` | Built-in function | Match a run of characters | #DCDCAA yellow / #61AFEF blue |
| `SUCCEED` | Control keyword | Force success | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `TRACE` | Keyword | Trace execution | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality test | #D4D4D4 grey / #56B6C2 cyan |
| `?` | Operator | Pattern match | #D4D4D4 grey / #56B6C2 cyan |
| `$` | Operator | Immediate value of a variable | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | Concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `,` | Operator | Pattern alternation | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | Pattern concatenation in some dialects | #D4D4D4 grey / #56B6C2 cyan |
| `*` | Operator | Indirect reference, or a comment in column 1 | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer | #569CD6 blue / #D19A66 orange |
| `3.14` | Real | #569CD6 blue / #D19A66 orange |
| `0.18` | Real | #569CD6 blue / #D19A66 orange |
| `'text'` | String, single quotes | #569CD6 blue / #D19A66 orange |
| `"text"` | String, double quotes | #569CD6 blue / #D19A66 orange |
| `&ANCHOR` | Pattern anchor control | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `integer` | Whole number | #4EC9B0 teal / #E5C07B yellow |
| `real` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text, the primary type | #4EC9B0 teal / #E5C07B yellow |
| `pattern` | A first-class matching expression | #4EC9B0 teal / #E5C07B yellow |
| `array / table` | Indexed and associative collections | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CHAR` | Built-in function | Character from a code | #DCDCAA yellow / #61AFEF blue |
| `CODE` | Built-in function | Code of a character | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DUPL` | Built-in function | Repeat a string | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `EVAL` | Built-in function | Evaluate a string as a number | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `INTEGER` | Built-in function | Convert to an integer | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `REPLACE` | Built-in function | Replace characters | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SIZE` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `TRIM` | Built-in function | Remove trailing blanks | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.sno`, `.sno4` |
| Encoding | ASCII |
| Comment | `*` in column 1 |
| Tooling | CSNOBOL4, SPITBOL, SNOBOL4+ |
| Status | Historical; influential on parsing |

## Part 7 — What the machine actually runs

SNOBOL is interpreted, with patterns as first-class values evaluated by a backtracking matcher — the direct ancestor of the regex engines you use today. Strings are the primary type and numbers are secondary, which is why it reads as a text language rather than a numeric one.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Pattern primitives` | ARB, BAL, BREAK, FAIL, FENCE, LEN, POS, RPOS, SPAN |
| `String functions` | SIZE, DUPL, REPLACE, TRIM, SUBSTR |
| `Conversion` | CHAR, CODE, EVAL, INTEGER, REAL |
| `Input and output` | INPUT, OUTPUT, TERMINAL |
| `Arrays` | TABLE and ARRAY for structured data |
| `Program control` | DEFINE, RETURN, FRETURN, NRETURN, FAIL, SUCCEED |
| `Debugging` | TRACE, DUMP |
