# SAS — A to Z (complete reference)

**एक नज़र में (हिंदी):** SAS में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 28 |
| Operators and punctuation | 10 |
| Number / literal forms | 7 |
| Data types | 6 |
| Built-ins listed | 8 |
| Official reference | https://support.sas.com/documentation/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Preprocessor / macro | #C586C0 mauve / #C678DD purple |

SAS is a statistical analysis system built around data steps and procedures. It dominates regulated statistics.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `by` | Keyword | Group processing | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `data` | Keyword | Start a data step | #569CD6 blue / #C678DD purple |
| `datalines` | Keyword | Inline data | #569CD6 blue / #C678DD purple |
| `do` | Control keyword | Start a block or loop | #C586C0 mauve / #C678DD purple |
| `%do` | Preprocessor / macro | Macro loop | #C586C0 mauve / #C678DD purple |
| `drop` | Keyword | Exclude a variable | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close a block | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `format` | Keyword | Display format | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `%if` | Preprocessor / macro | Macro conditional | #C586C0 mauve / #C678DD purple |
| `informat` | Keyword | Input format | #569CD6 blue / #C678DD purple |
| `input` | Keyword | Read raw input | #569CD6 blue / #C678DD purple |

### K

| Word | Category | What it does | Colour |
|---|---|---|---|
| `keep` | Keyword | Include only these variables | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Keyword | Set variable length | #569CD6 blue / #C678DD purple |
| `%let` | Preprocessor / macro | Assign a macro variable | #C586C0 mauve / #C678DD purple |
| `libname` | Keyword | Assign a library | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `%macro` | Preprocessor / macro | Start a macro | #C586C0 mauve / #C678DD purple |
| `%mend` | Preprocessor / macro | End a macro | #C586C0 mauve / #C678DD purple |
| `merge` | Keyword | Join datasets | #569CD6 blue / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `output` | Keyword | Write the current row | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `proc` | Keyword | Start a procedure | #569CD6 blue / #C678DD purple |

### Q

| Word | Category | What it does | Colour |
|---|---|---|---|
| `quit` | Control keyword | End a procedure that needs it | #C586C0 mauve / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `retain` | Keyword | Keep a value across rows | #569CD6 blue / #C678DD purple |
| `run` | Control keyword | Execute the step | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set` | Keyword | Read an existing dataset | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `where` | Control keyword | Filter rows | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality or assignment | #D4D4D4 grey / #56B6C2 cyan |
| `^= / ne` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | Logical AND, also macro variable prefix | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Logical OR | #D4D4D4 grey / #56B6C2 cyan |
| `\|\|` | Operator | String concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Prefix comparison, as in 'A': | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Numeric, stored as a double | #569CD6 blue / #D19A66 orange |
| `0.18` | Numeric, double | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `'text'` | Character string | #569CD6 blue / #D19A66 orange |
| `'01JAN2026'd` | Date literal | #569CD6 blue / #D19A66 orange |
| `.` | Missing numeric value | #569CD6 blue / #D19A66 orange |
| `''` | Missing character value | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `numeric` | IEEE-754 double, the only numeric type | #4EC9B0 teal / #E5C07B yellow |
| `character` | Fixed-length text | #4EC9B0 teal / #E5C07B yellow |
| `date` | Days since 1 January 1960 | #4EC9B0 teal / #E5C07B yellow |
| `datetime` | Seconds since 1 January 1960 | #4EC9B0 teal / #E5C07B yellow |
| `dataset` | Table of variables and observations | #4EC9B0 teal / #E5C07B yellow |
| `format / informat` | Display and input rules | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `INPUT` | Built-in function | Read a value with an informat | #DCDCAA yellow / #61AFEF blue |
| `INTCK` | Built-in function | Number of intervals between dates | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `PUT` | Built-in function | Write a value with a format | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SCAN` | Built-in function | Split text into words | #DCDCAA yellow / #61AFEF blue |
| `SUBSTR` | Built-in function | Part of a string | #DCDCAA yellow / #61AFEF blue |
| `SUM / MEAN` | Built-in function | Aggregate functions | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `TODAY` | Built-in function | Current date | #DCDCAA yellow / #61AFEF blue |
| `TRIM / STRIP` | Built-in function | Remove trailing or all spaces | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.sas`, `.sas7bdat` datasets |
| Encoding | Session encoding, UTF-8 on modern installs |
| Comment | `/* */` and `* ... ;` |
| Tooling | SAS Studio, Enterprise Guide, Viya |
| Model | Data step row by row, procedures on whole datasets |

## Part 7 — What the machine actually runs

SAS compiles data steps and procedures into its own internal machine and runs them, storing datasets in a proprietary binary format with fixed-width numerics. All numbers are IEEE-754 doubles, so money should be handled with formats and explicit rounding — which is why regulated SAS code writes `round(x, 0.01)` everywhere.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Base SAS` | Data step, procedures, formats and informats |
| `PROC MEANS / FREQ / SORT` | Summary statistics, counts, ordering |
| `PROC SQL` | SQL access to SAS datasets |
| `PROC REG / LOGISTIC / GLM` | Regression and modelling |
| `PROC TRANSPOSE / IMPORT / EXPORT` | Data reshaping and file exchange |
| `SAS macro` | %macro, %let, %if, %do for code generation |
| `SAS functions` | substr, scan, put, input, today, intck |
| `Formats and informats` | Display and read values with formats |
| `ODS` | Output delivery: HTML, PDF, RTF |
| `SAS/STAT` | Statistical modelling procedures |
| `SAS/GRAPH` | Graphics and plotting |
| `SAS/ACCESS` | Read external databases |
