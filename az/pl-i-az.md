# PL/I — A to Z (complete reference)

**एक नज़र में (हिंदी):** PL/I में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 30 |
| Operators and punctuation | 10 |
| Number / literal forms | 6 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://www.ibm.com/docs/en/pli |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |

PL/I tried to be everything for everyone: scientific computing, business data, strings and multitasking. Substantial financial systems still run it.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ALLOCATE` | Keyword | Reserve storage | #569CD6 blue / #C678DD purple |
| `AUTOMATIC` | Modifier / annotation | Storage per invocation | #569CD6 blue / #E06C75 red |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `BASED` | Modifier / annotation | Storage addressed by a pointer | #569CD6 blue / #E06C75 red |
| `BINARY` | Modifier / annotation | Binary storage for a number | #569CD6 blue / #E06C75 red |
| `BIT` | Type / class | Bit string | #4EC9B0 teal / #E5C07B yellow |
| `BY` | Control keyword | Loop increment | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CHARACTER` | Type / class | Text string | #4EC9B0 teal / #E5C07B yellow |
| `CONTROLLED` | Modifier / annotation | Storage managed by ALLOCATE | #569CD6 blue / #E06C75 red |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DCL` | Keyword | Abbreviation of DECLARE | #569CD6 blue / #C678DD purple |
| `DECIMAL` | Modifier / annotation | Decimal storage for a number | #569CD6 blue / #E06C75 red |
| `DECLARE` | Keyword | Declare a variable | #569CD6 blue / #C678DD purple |
| `DO` | Control keyword | Start a block or loop | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ELSE` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `END` | Control keyword | Close a block | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `FIXED` | Type / class | Exact decimal or binary number | #4EC9B0 teal / #E5C07B yellow |
| `FLOAT` | Type / class | Floating-point number | #4EC9B0 teal / #E5C07B yellow |
| `FREE` | Keyword | Release storage | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `GET` | Keyword | Read input | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `IF` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `OPTIONS(MAIN)` | Keyword | Mark the main procedure | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `POINTER` | Type / class | Reference to storage | #4EC9B0 teal / #E5C07B yellow |
| `PROCEDURE` | Keyword | Start a procedure | #569CD6 blue / #C678DD purple |
| `PUT` | Keyword | Write output | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `RETURN` | Control keyword | Leave the procedure | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SELECT` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `STATIC` | Modifier / annotation | Storage that persists | #569CD6 blue / #E06C75 red |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `THEN` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `TO` | Control keyword | Loop bound | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `WHEN` | Control keyword | Select branch | #C586C0 mauve / #C678DD purple |
| `WHILE` | Control keyword | Loop condition | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Assignment or equality, depending on context | #D4D4D4 grey / #56B6C2 cyan |
| `\u00ac=` | Operator | Not equal | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | And, or string concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Or | #D4D4D4 grey / #56B6C2 cyan |
| `\u00ac` | Operator | Not | #D4D4D4 grey / #56B6C2 cyan |
| `\|\|` | Operator | Concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Pointer dereference | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | FIXED BINARY, exact integer | #569CD6 blue / #D19A66 orange |
| `42.5` | FIXED DECIMAL, exact | #569CD6 blue / #D19A66 orange |
| `1.5E-9` | FLOAT DECIMAL | #569CD6 blue / #D19A66 orange |
| `'1F'B` | Bit string | #569CD6 blue / #D19A66 orange |
| `'text'` | Character string | #569CD6 blue / #D19A66 orange |
| `0.18` | FIXED DECIMAL(4,2) when declared so | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `FIXED DECIMAL` | Exact decimal number | #4EC9B0 teal / #E5C07B yellow |
| `FIXED BINARY` | Exact binary integer | #4EC9B0 teal / #E5C07B yellow |
| `FLOAT DECIMAL / BINARY` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `CHARACTER` | Text string | #4EC9B0 teal / #E5C07B yellow |
| `BIT` | Bit string | #4EC9B0 teal / #E5C07B yellow |
| `POINTER` | Reference to storage | #4EC9B0 teal / #E5C07B yellow |
| `AREA` | Storage area for ALLOCATE | #4EC9B0 teal / #E5C07B yellow |
| `ENTRY` | Procedure reference | #4EC9B0 teal / #E5C07B yellow |
| `LABEL` | Label variable | #4EC9B0 teal / #E5C07B yellow |
| `FILE` | File control block | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ABS` | Built-in function | Absolute value | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `INDEX` | Built-in function | Position of a substring | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `LENGTH` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `MAX / MIN` | Built-in function | Largest and smallest | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `PUT EDIT` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ROUND` | Built-in function | Round a number | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SUBSTR` | Built-in function | Part of a string | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `TRIM` | Built-in function | Remove trailing spaces | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.pli`, `.pl1` |
| Encoding | EBCDIC on mainframes, ASCII elsewhere |
| Comment | `/* */` |
| Tooling | IBM Enterprise PL/I, Iron Spring PL/I |
| Entry point | A procedure with OPTIONS(MAIN) |

## Part 7 — What the machine actually runs

PL/I compiles to machine code and its `FIXED DECIMAL` type is exact, stored as packed decimal — which is why 1960s banking code still reconciles perfectly. `FLOAT` is IEEE-754 or IBM hexadecimal floating point depending on the platform, a genuine source of cross-system differences when data moves between mainframe and modern systems.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Built-in functions` | ABS, MAX, MIN, MOD, ROUND, TRUNC, SQRT, SUBSTR, LENGTH |
| `String functions` | INDEX, TRANSLATE, VERIFY, REPEAT, TRIM |
| `Conversion` | BINARY, DECIMAL, CHARACTER, BIT, PUT/GET DATA |
| `Storage control` | ALLOCATE, FREE, RELEASE, BASED, CONTROLLED |
| `File I/O` | OPEN, CLOSE, READ, WRITE, REWRITE, DELETE |
| `Stream I/O` | PUT, GET, PUT SKIP, PUT EDIT |
| `Condition handling` | ON units, SIGNAL, REVERT |
| `Multitasking` | EVENT, WAIT, TASK, CALL with TASK |
| `List processing` | BEGINLOC, LOCATE, ALLOCATE for list items |
| `Preprocessor` | %INCLUDE, %DECLARE, %REPLACE, %IF |
