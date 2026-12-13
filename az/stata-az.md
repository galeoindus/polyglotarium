# Stata — A to Z (complete reference)

**एक नज़र में (हिंदी):** Stata में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 26 |
| Operators and punctuation | 11 |
| Number / literal forms | 6 |
| Data types | 6 |
| Built-ins listed | 8 |
| Official reference | https://www.stata.com/manuals/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Stata combines a command language with an interactive data environment: one dataset in memory, commands for cleaning and econometrics.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `append` | Built-in function | Stack datasets | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `by` | Keyword | Group processing | #569CD6 blue / #C678DD purple |
| `bysort` | Keyword | Sort then group | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `collapse` | Built-in function | Aggregate to a summary dataset | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `drop` | Keyword | Remove variables or observations | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `egen` | Keyword | Create with an aggregate function | #569CD6 blue / #C678DD purple |
| `export delimited` | Keyword | Write a CSV file | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `foreach` | Control keyword | Loop over a list | #C586C0 mauve / #C678DD purple |
| `forvalues` | Control keyword | Loop over a numeric range | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `gen` | Keyword | Abbreviation of generate | #569CD6 blue / #C678DD purple |
| `generate` | Keyword | Create a variable | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional filter | #C586C0 mauve / #C678DD purple |
| `import delimited` | Keyword | Read a CSV file | #569CD6 blue / #C678DD purple |
| `in` | Operator | Observation range filter | #D4D4D4 grey / #56B6C2 cyan |

### K

| Word | Category | What it does | Colour |
|---|---|---|---|
| `keep` | Keyword | Keep only these variables | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `label` | Keyword | Attach a label | #569CD6 blue / #C678DD purple |
| `list` | Built-in function | Display observations | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `merge` | Built-in function | Join datasets | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `regress` | Built-in function | Linear regression | #DCDCAA yellow / #61AFEF blue |
| `rename` | Keyword | Rename a variable | #569CD6 blue / #C678DD purple |
| `replace` | Keyword | Change values | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `save` | Keyword | Save the dataset | #569CD6 blue / #C678DD purple |
| `summarize` | Built-in function | Summary statistics | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `tabulate` | Built-in function | Cross-tabulation | #DCDCAA yellow / #61AFEF blue |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `use` | Keyword | Load a dataset | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | Logical AND | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Logical OR | #D4D4D4 grey / #56B6C2 cyan |
| `!` | Operator | Logical NOT | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Assignment in generate | #D4D4D4 grey / #56B6C2 cyan |
| `~=` | Operator | Not equal, alternative | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Range or factor-variable notation | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | byte, int or long depending on storage | #569CD6 blue / #D19A66 orange |
| `0.18` | double, the default numeric type | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `.` | Missing numeric value | #569CD6 blue / #D19A66 orange |
| `""` | Missing string value | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `byte / int / long` | Integer storage types | #4EC9B0 teal / #E5C07B yellow |
| `float / double` | Floating point, double is the default | #4EC9B0 teal / #E5C07B yellow |
| `str# / strL` | Fixed and long strings | #4EC9B0 teal / #E5C07B yellow |
| `numeric missing` | Dot, distinct from any number | #4EC9B0 teal / #E5C07B yellow |
| `string missing` | Empty string | #4EC9B0 teal / #E5C07B yellow |
| `date / datetime` | Encoded numeric time | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `assert` | Built-in function | Check a condition holds | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `display` | Built-in function | Print a value | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `generate` | Built-in function | Create a variable | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `list` | Built-in function | Display observations | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `regress` | Built-in function | Linear regression | #DCDCAA yellow / #61AFEF blue |
| `replace` | Built-in function | Change values | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `summarize` | Built-in function | Summary statistics | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `tabulate` | Built-in function | Cross-tabulation | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.do` scripts, `.ado` programs, `.dta` datasets |
| Encoding | UTF-8 |
| Comment | `*`, `//`, `/* */` |
| Tooling | Stata GUI, do-file editor, Mata for matrix work |
| Model | One dataset in memory, commands act on it |

## Part 7 — What the machine actually runs

Stata is interpreted, and all numerics are IEEE-754 doubles by default even when stored as byte or int — so a total accumulated over many small values can drift. Missing values are a distinct high value, not a null, which is why `x > 100` can be true for a missing observation and why `!missing(x)` guards matter.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Data management` | use, save, merge, append, reshape, collapse |
| `Variable creation` | generate, egen, replace, recode, encode |
| `Statistics` | summarize, tabulate, correlate, ttest, proportion |
| `Regression` | regress, logit, probit, ivregress, xtreg, areg |
| `Panel and time series` | xtset, tsset, arima, var |
| `Postestimation` | predict, margins, estimates, test |
| `Graphics` | twoway, histogram, graph export |
| `Programming` | program, foreach, forvalues, local, global |
| `Mata` | Matrix programming language inside Stata |
| `Survey` | svyset, svy: for weighted survey analysis |
| `Data frames` | frames for multiple datasets in memory |
