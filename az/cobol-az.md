# COBOL — A to Z (complete reference)

**एक नज़र में (हिंदी):** COBOL में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 36 |
| Operators and punctuation | 13 |
| Number / literal forms | 10 |
| Data types | 9 |
| Built-ins listed | 12 |
| Official reference | https://www.ibm.com/docs/en/cobol-zos |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |

COBOL has over 300 reserved words, all uppercase in classic style. This list covers the divisions, data clauses and statements you meet in almost every program.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ACCEPT` | Keyword | Read from standard input | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CALL` | Keyword | Invoke a subprogram | #569CD6 blue / #C678DD purple |
| `CLOSE` | Keyword | Close a file | #569CD6 blue / #C678DD purple |
| `COMP` | Modifier / annotation | Binary storage, faster arithmetic | #569CD6 blue / #E06C75 red |
| `COMPUTE` | Keyword | Arithmetic assignment | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DATA` | Keyword | Third division: data description | #569CD6 blue / #C678DD purple |
| `DISPLAY` | Keyword | Write to standard output | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ELSE` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `END-IF` | Control keyword | Close an if | #C586C0 mauve / #C678DD purple |
| `ENVIRONMENT` | Keyword | Second division: machine and files | #569CD6 blue / #C678DD purple |
| `EVALUATE` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `GO` | Control keyword | Jump, as in GO TO | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `IDENTIFICATION` | Keyword | First division: program identity | #569CD6 blue / #C678DD purple |
| `IF` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `INITIALIZE` | Keyword | Reset a group to defaults | #569CD6 blue / #C678DD purple |
| `INSPECT` | Keyword | Count or replace characters | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `LINKAGE` | Keyword | Parameters passed in | #569CD6 blue / #C678DD purple |
| `LOCAL-STORAGE` | Keyword | Variables reset on each call | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `MOVE` | Keyword | Copy a value | #569CD6 blue / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `OCCURS` | Keyword | Array declaration | #569CD6 blue / #C678DD purple |
| `OPEN` | Keyword | Open a file | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `PERFORM` | Control keyword | Call a paragraph or loop | #C586C0 mauve / #C678DD purple |
| `PIC` | Keyword | Picture clause: exact storage layout | #569CD6 blue / #C678DD purple |
| `PROCEDURE` | Keyword | Fourth division: the code | #569CD6 blue / #C678DD purple |
| `PROGRAM-ID` | Keyword | Names the program | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `READ` | Keyword | Read the next record | #569CD6 blue / #C678DD purple |
| `REDEFINES` | Keyword | Overlay another field | #569CD6 blue / #C678DD purple |
| `RUN` | Control keyword | Part of STOP RUN | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SECTION` | Keyword | Named group of paragraphs | #569CD6 blue / #C678DD purple |
| `STOP` | Control keyword | End the program | #C586C0 mauve / #C678DD purple |
| `STRING` | Keyword | Concatenate into one field | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `TO` | Keyword | Target of a move | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `VALUE` | Keyword | Initial value | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `WHEN` | Control keyword | Evaluate branch | #C586C0 mauve / #C678DD purple |
| `WORKING-STORAGE` | Keyword | Variables that persist between calls | #569CD6 blue / #C678DD purple |
| `WRITE` | Keyword | Write a record | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `ADD` | Operator | Add values into a target field | #D4D4D4 grey / #56B6C2 cyan |
| `SUBTRACT` | Operator | Subtract values | #D4D4D4 grey / #56B6C2 cyan |
| `MULTIPLY` | Operator | Multiply values | #D4D4D4 grey / #56B6C2 cyan |
| `DIVIDE` | Operator | Divide values | #D4D4D4 grey / #56B6C2 cyan |
| `COMPUTE` | Operator | Evaluate an arithmetic expression | #D4D4D4 grey / #56B6C2 cyan |
| `MOVE` | Operator | Copy data between fields | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality in a condition | #D4D4D4 grey / #56B6C2 cyan |
| `NOT = / NOT EQUAL` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< > <= >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `AND OR NOT` | Operator | Logical conditions | #D4D4D4 grey / #56B6C2 cyan |
| `(` | Operator | Start a subexpression | #D4D4D4 grey / #56B6C2 cyan |
| `*` | Operator | Multiplication inside COMPUTE | #D4D4D4 grey / #56B6C2 cyan |
| `/` | Operator | Division inside COMPUTE | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `PIC 9(5)` | Five digits, no sign | #569CD6 blue / #D19A66 orange |
| `PIC S9(7)V99` | Signed, seven digits, two decimals | #569CD6 blue / #D19A66 orange |
| `PIC 9(3)V9(4)` | Implied decimal point | #569CD6 blue / #D19A66 orange |
| `PIC X(20)` | Twenty characters of text | #569CD6 blue / #D19A66 orange |
| `PIC 9 COMP` | Binary integer | #569CD6 blue / #D19A66 orange |
| `VALUE 0.18` | Initial value, exact decimal | #569CD6 blue / #D19A66 orange |
| `ZERO / ZEROS` | Zero in any numeric form | #569CD6 blue / #D19A66 orange |
| `SPACE / SPACES` | Blank characters | #569CD6 blue / #D19A66 orange |
| `HIGH-VALUE` | Highest character value | #569CD6 blue / #D19A66 orange |
| `LOW-VALUE` | Lowest character value | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `PIC 9` | Numeric display field | #4EC9B0 teal / #E5C07B yellow |
| `PIC S9` | Signed numeric field | #4EC9B0 teal / #E5C07B yellow |
| `PIC X` | Alphanumeric field | #4EC9B0 teal / #E5C07B yellow |
| `PIC A` | Alphabetic field | #4EC9B0 teal / #E5C07B yellow |
| `COMP / COMP-3` | Binary and packed decimal | #4EC9B0 teal / #E5C07B yellow |
| `01 level` | Group or record item | #4EC9B0 teal / #E5C07B yellow |
| `88 level` | Condition name | #4EC9B0 teal / #E5C07B yellow |
| `OCCURS` | Array of items | #4EC9B0 teal / #E5C07B yellow |
| `REDEFINES` | Overlay the same storage | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ACCEPT` | Built-in function | Read from the console | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CALL` | Built-in function | Invoke a subprogram | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DISPLAY` | Built-in function | Write to the console | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `EVALUATE` | Built-in function | Multi-way branch | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `INITIALIZE` | Built-in function | Reset fields to defaults | #DCDCAA yellow / #61AFEF blue |
| `INSPECT` | Built-in function | Count, replace or convert characters | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `OPEN / CLOSE` | Built-in function | Manage files | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `PERFORM VARYING` | Built-in function | Loop with a counter | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `READ / WRITE` | Built-in function | Record input and output | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SEARCH` | Built-in function | Look through a table | #DCDCAA yellow / #61AFEF blue |
| `STRING` | Built-in function | Concatenate into a field | #DCDCAA yellow / #61AFEF blue |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `UNSTRING` | Built-in function | Split a field on a delimiter | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.cob`, `.cbl`, `.cpy` copybooks |
| Encoding | EBCDIC on mainframes, ASCII elsewhere |
| Comment | `*` in column 7 for fixed format |
| Format | Columns 1–6 sequence, 7 indicator, 8–72 code |
| Entry point | The first paragraph of PROCEDURE DIVISION |

## Part 7 — What the machine actually runs

COBOL compiles to machine code, and its numbers are stored exactly as declared: `PIC S9(7)V99 COMP-3` is packed decimal, two digits per byte — which is why money in COBOL never suffers floating-point drift. Character data is EBCDIC on IBM mainframes, not ASCII, so a byte-for-byte copy between systems needs an explicit conversion.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Intrinsic functions` | FUNCTION UPPER-CASE, LENGTH, TRIM, NUMVAL, CURRENT-DATE |
| `String handling` | STRING, UNSTRING, INSPECT, TALLYING, REPLACING |
| `Arithmetic` | ADD, SUBTRACT, MULTIPLY, DIVIDE, COMPUTE, ROUNDED |
| `File I/O` | OPEN, CLOSE, READ, WRITE, REWRITE, DELETE, START |
| `Sorting` | SORT and MERGE with input and output procedures |
| `Table handling` | OCCURS, SEARCH, SEARCH ALL, INDEXED BY |
| `Report Writer` | REPORT SECTION, RD, CONTROL, SUM |
| `Screen handling` | SCREEN SECTION for interactive programs |
| `Call interface` | CALL with BY REFERENCE, BY CONTENT, BY VALUE |
| `CICS commands` | EXEC CICS for transactional online programs |
| `SQL` | EXEC SQL for embedded database access |
| `JSON / XML (newer)` | JSON GENERATE, JSON PARSE, XML PARSE |

## Reading tip

Level numbers (`01`, `05`, `88`) start every data declaration and colour like numbers. Column 7 is the comment marker in fixed-format source — a classic source of compile errors.
