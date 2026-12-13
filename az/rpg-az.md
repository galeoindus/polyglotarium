# RPG — A to Z (complete reference)

**एक नज़र में (हिंदी):** RPG में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 29 |
| Operators and punctuation | 9 |
| Number / literal forms | 6 |
| Data types | 8 |
| Built-ins listed | 8 |
| Official reference | https://www.ibm.com/docs/en/i/7.5?topic=rpg-iv |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |

RPG is IBM's report program generator for business data on midrange systems. Free-form RPG IV reads like a modern procedural language.

---

## Part 1 — Keywords, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `chain` | Keyword | Random-access read by key | #569CD6 blue / #C678DD purple |
| `ctl-opt` | Keyword | Set compile options | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `dcl-c` | Keyword | Declare a constant | #569CD6 blue / #C678DD purple |
| `dcl-ds` | Keyword | Declare a data structure | #569CD6 blue / #C678DD purple |
| `dcl-f` | Keyword | Declare a file | #569CD6 blue / #C678DD purple |
| `dcl-pi` | Keyword | Declare a procedure interface | #569CD6 blue / #C678DD purple |
| `dcl-pr` | Keyword | Declare a procedure prototype | #569CD6 blue / #C678DD purple |
| `dcl-s` | Keyword | Declare a standalone field | #569CD6 blue / #C678DD purple |
| `dou` | Control keyword | Do-until loop | #C586C0 mauve / #C678DD purple |
| `dow` | Control keyword | Do-while loop | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `elseif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `enddo` | Control keyword | Close a loop | #C586C0 mauve / #C678DD purple |
| `endif` | Control keyword | Close an if | #C586C0 mauve / #C678DD purple |
| `endmon` | Control keyword | Close a monitor | #C586C0 mauve / #C678DD purple |
| `endsl` | Control keyword | Close a select | #C586C0 mauve / #C678DD purple |
| `eval` | Keyword | Assign a value, optional | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `for` | Control keyword | Counted loop | #C586C0 mauve / #C678DD purple |
| `**free` | Keyword | Switch the source to free form | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `iter` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `leave` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `monitor` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `on-error` | Control keyword | Handle an error | #C586C0 mauve / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `read` | Keyword | Read a record | #569CD6 blue / #C678DD purple |
| `return` | Control keyword | Leave the procedure | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `select` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Select branch | #C586C0 mauve / #C678DD purple |
| `write` | Keyword | Write a record | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality or assignment | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | Not equal | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | Logical AND, word form | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Logical OR, word form | #D4D4D4 grey / #56B6C2 cyan |
| `+` | Operator | String concatenation, same as arithmetic | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, packed or zoned decimal | #569CD6 blue / #D19A66 orange |
| `0.18` | Packed decimal, exact | #569CD6 blue / #D19A66 orange |
| `'text'` | Character literal | #569CD6 blue / #D19A66 orange |
| `x'1F'` | Hexadecimal literal | #569CD6 blue / #D19A66 orange |
| `(*HIVAL)` | Highest key value | #569CD6 blue / #D19A66 orange |
| `(*LOVAL)` | Lowest key value | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `packed decimal` | Exact decimal, the business default | #4EC9B0 teal / #E5C07B yellow |
| `zoned decimal` | Decimal stored one digit per byte | #4EC9B0 teal / #E5C07B yellow |
| `integer` | Binary integer | #4EC9B0 teal / #E5C07B yellow |
| `float` | Floating point, rarely used | #4EC9B0 teal / #E5C07B yellow |
| `character` | Fixed-length text | #4EC9B0 teal / #E5C07B yellow |
| `indicator` | One-bit true or false | #4EC9B0 teal / #E5C07B yellow |
| `data structure` | Grouped fields, with overlays | #4EC9B0 teal / #E5C07B yellow |
| `pointer` | Reference to storage | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `%CHAR` | Built-in function | Convert a value to text | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `%DATE` | Built-in function | Current date | #DCDCAA yellow / #61AFEF blue |
| `%DEC` | Built-in function | Convert text to a number | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `%EOF` | Built-in function | End of file reached | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `%FOUND` | Built-in function | Was the last file operation successful | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `%LEN` | Built-in function | Length of a field | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `%SUBST` | Built-in function | Part of a string | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `%TRIM` | Built-in function | Remove trailing spaces | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.rpgle`, `.sqlrpgle` |
| Encoding | EBCDIC in source files, ASCII via IFS |
| Comment | `//` in free form |
| Tooling | RDi, ACS, VS Code with Code for IBM i |
| Model | Record-oriented business processing |

## Part 7 — What the machine actually runs

RPG compiles to machine code on IBM i (or to Java on the JVM in some modes). Packed decimal arithmetic is exact, which is why RPG financial code reconciles to the paisa. Character data is EBCDIC on the system, so moving data to a modern database requires an explicit conversion.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Built-in functions` | %CHAR, %DEC, %TRIM, %SUBST, %LEN, %FOUND, %EOF |
| `String operations` | %SCAN, %CHECK, %REPLACE, %XLATE |
| `Date functions` | %DATE, %DAYS, %MONTHS, %DIFF, %TIMESTAMP |
| `File operations` | READ, CHAIN, WRITE, UPDATE, DELETE, SETLL, READE |
| `Data structures` | dcl-ds with overlays and qualified fields |
| `Subprocedures` | dcl-proc, dcl-pi, return values |
| `Error handling` | monitor, on-error, endmon |
| `Program calls` | CALLP and CALLB for procedures |
| `Embedded SQL` | EXEC SQL for set-based database access |
| `Printer files` | report layout with O-specs or DDS |
