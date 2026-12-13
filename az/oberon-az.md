# Oberon — A to Z (complete reference)

**एक नज़र में (हिंदी):** Oberon में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 28 |
| Operators and punctuation | 10 |
| Number / literal forms | 6 |
| Data types | 8 |
| Built-ins listed | 8 |
| Official reference | https://people.inf.ethz.ch/wirth/ProjectOberon/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |

Oberon was designed together with an operating system and a compiler as one coherent, minimal system.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ARRAY` | Type / class | Indexed collection | #4EC9B0 teal / #E5C07B yellow |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `BEGIN` | Control keyword | Start the executable part | #C586C0 mauve / #C678DD purple |
| `BY` | Control keyword | Loop increment | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CASE` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `CONST` | Keyword | Declare constants | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DO` | Control keyword | Start the loop body | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ELSE` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `ELSIF` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `END` | Control keyword | Close a module or block | #C586C0 mauve / #C678DD purple |
| `EXIT` | Control keyword | Leave the loop | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `FOR` | Control keyword | Counted loop | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `IF` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `IMPORT` | Keyword | Import a module | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `LOOP` | Control keyword | Infinite loop | #C586C0 mauve / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `MODULE` | Keyword | Declare a module | #569CD6 blue / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `OF` | Control keyword | Case branches | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `POINTER` | Type / class | Reference type | #4EC9B0 teal / #E5C07B yellow |
| `PROCEDURE` | Keyword | Declare a procedure | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `RECORD` | Type / class | Aggregate of fields | #4EC9B0 teal / #E5C07B yellow |
| `REPEAT` | Control keyword | Repeat-until loop | #C586C0 mauve / #C678DD purple |
| `RETURN` | Control keyword | Leave the procedure | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SET` | Type / class | Bit set | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `THEN` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `TO` | Control keyword | Loop bound | #C586C0 mauve / #C678DD purple |
| `TYPE` | Keyword | Declare a type | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `UNTIL` | Control keyword | Loop end condition | #C586C0 mauve / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `VAR` | Keyword | Declare variables | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `WHILE` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `DIV MOD` | Operator | Integer division and remainder | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `#` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | String concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `:=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Pointer dereference | #D4D4D4 grey / #56B6C2 cyan |
| `IN` | Operator | Set membership | #D4D4D4 grey / #56B6C2 cyan |
| `IS` | Operator | Type test | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | INTEGER, 32-bit | #569CD6 blue / #D19A66 orange |
| `0.18` | REAL, 32-bit float | #569CD6 blue / #D19A66 orange |
| `1.0E-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `0FFH` | Hexadecimal with H suffix | #569CD6 blue / #D19A66 orange |
| `7FFFH` | Largest 16-bit integer | #569CD6 blue / #D19A66 orange |
| `"text"` | String, an array of CHAR | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `INTEGER` | 32-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `REAL` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `BOOLEAN` | TRUE or FALSE | #4EC9B0 teal / #E5C07B yellow |
| `CHAR` | One character | #4EC9B0 teal / #E5C07B yellow |
| `ARRAY` | Indexed collection | #4EC9B0 teal / #E5C07B yellow |
| `RECORD` | Named fields | #4EC9B0 teal / #E5C07B yellow |
| `POINTER` | Reference to a record | #4EC9B0 teal / #E5C07B yellow |
| `SET` | Bit set | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `COPY` | Built-in function | Copy a string | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DISPOSE` | Built-in function | Free a record | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `In.Int` | Built-in function | Read an integer | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `LEN` | Built-in function | Length of an array | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `NEW` | Built-in function | Allocate a record | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Out.Int` | Built-in function | Write an integer | #DCDCAA yellow / #61AFEF blue |
| `Out.Ln` | Built-in function | Write a newline | #DCDCAA yellow / #61AFEF blue |
| `Out.String` | Built-in function | Write a string | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.Mod`, `.Ob2` |
| Encoding | ASCII |
| Comment | `(* *)` |
| Tooling | OBNC, Project Oberon compiler |
| Design | Minimal by principle |

## Part 7 — What the machine actually runs

The Oberon compiler generates machine code directly, in a few thousand lines. `INTEGER` is 32-bit two's complement and wraps. The project's point was that an entire system — compiler, OS, editor — could be understood by one person, which is why the language deliberately omits features rather than adding them.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `In` | Console input |
| `Out` | Console output: Int, Real, String, Ln |
| `Files` | File abstraction: Old, New, Register, Close |
| `Texts` | Text handling for the Gadgets system |
| `Modules` | Module loading and unloading |
| `Dates` | Date and time |
| `Math` | Mathematical functions |
| `Fonts` | Font loading |
| `Display` | Screen access |
| `Oberon` | The system module: NEW, DISPOSE, COPY |
