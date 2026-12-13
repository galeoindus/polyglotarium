# R — A to Z (complete reference)

**एक नज़र में (हिंदी):** R में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 32 |
| Operators and punctuation | 14 |
| Number / literal forms | 11 |
| Data types | 10 |
| Built-ins listed | 17 |
| Official reference | https://cran.r-project.org/manuals.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Control keyword | #C586C0 mauve / #C678DD purple |
| Keyword | #569CD6 blue / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Literal / constant | #569CD6 blue / #D19A66 orange |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

R has about **20 reserved words**. Almost everything else — `mean`, `sum`, `data.frame` — is a function or a package export.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit a loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `c` | Built-in function | Combine values into a vector | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `data.frame` | Built-in function | Create a data frame | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `factor` | Built-in function | Categorical variable | #DCDCAA yellow / #61AFEF blue |
| `FALSE` | Literal / constant | Logical false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop over a sequence | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Define a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `in` | Operator | Membership in a sequence | #D4D4D4 grey / #56B6C2 cyan |
| `Inf` | Literal / constant | Infinity | #569CD6 blue / #D19A66 orange |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `library` | Built-in function | Attach a package | #DCDCAA yellow / #61AFEF blue |
| `list` | Built-in function | Create a list | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `matrix` | Built-in function | Create a matrix | #DCDCAA yellow / #61AFEF blue |
| `mean` | Built-in function | Arithmetic mean | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `NA` | Literal / constant | Missing value | #569CD6 blue / #D19A66 orange |
| `NaN` | Literal / constant | Not a number | #569CD6 blue / #D19A66 orange |
| `next` | Control keyword | Skip to the next iteration | #C586C0 mauve / #C678DD purple |
| `NULL` | Literal / constant | Empty object | #569CD6 blue / #D19A66 orange |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `paste` | Built-in function | Concatenate strings | #DCDCAA yellow / #61AFEF blue |
| `print` | Built-in function | Print a value | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `repeat` | Control keyword | Loop forever until break | #C586C0 mauve / #C678DD purple |
| `require` | Built-in function | Load a package if available | #DCDCAA yellow / #61AFEF blue |
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `seq` | Built-in function | Generate a sequence | #DCDCAA yellow / #61AFEF blue |
| `sum` | Built-in function | Sum of values | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `TRUE` | Literal / constant | Logical true | #569CD6 blue / #D19A66 orange |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Loop while true | #C586C0 mauve / #C678DD purple |

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `<-` | Operator | Assignment operator | #D4D4D4 grey / #56B6C2 cyan |
| `\|>` | Operator | Native pipe, R 4.1+ | #D4D4D4 grey / #56B6C2 cyan |
| `%>%` | Operator | Magrittr pipe | #D4D4D4 grey / #56B6C2 cyan |
| `~` | Operator | Formula operator | #D4D4D4 grey / #56B6C2 cyan |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `<- / =` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Right assignment | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Not equal | #D4D4D4 grey / #56B6C2 cyan |
| `& \| !` | Operator | Elementwise logical | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\|` | Operator | Scalar short-circuit logical | #D4D4D4 grey / #56B6C2 cyan |
| `\|>` | Operator | Native pipe | #D4D4D4 grey / #56B6C2 cyan |
| `%>%` | Operator | Magrittr pipe | #D4D4D4 grey / #56B6C2 cyan |
| `%in%` | Operator | Membership | #D4D4D4 grey / #56B6C2 cyan |
| `~` | Operator | Formula operator | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Access a package export | #D4D4D4 grey / #56B6C2 cyan |
| `$ / @` | Operator | List and S4 slot access | #D4D4D4 grey / #56B6C2 cyan |
| `[ ] / [[ ]]` | Operator | Subset and extract | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Sequence operator | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Double by default, even for whole numbers | #569CD6 blue / #D19A66 orange |
| `42L` | Integer, needs the L suffix | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific notation | #569CD6 blue / #D19A66 orange |
| `Inf / -Inf` | Infinity | #569CD6 blue / #D19A66 orange |
| `NaN` | Not a number | #569CD6 blue / #D19A66 orange |
| `NA` | Missing value | #569CD6 blue / #D19A66 orange |
| `NA_integer_ / NA_real_` | Typed missing values | #569CD6 blue / #D19A66 orange |
| `"text"` | String, double or single quotes | #569CD6 blue / #D19A66 orange |
| `TRUE/FALSE` | Logical values | #569CD6 blue / #D19A66 orange |
| `NULL` | Absent object | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `numeric` | Double-precision by default | #4EC9B0 teal / #E5C07B yellow |
| `integer` | 32-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `character` | Text | #4EC9B0 teal / #E5C07B yellow |
| `logical` | TRUE, FALSE, NA | #4EC9B0 teal / #E5C07B yellow |
| `complex` | Complex numbers | #4EC9B0 teal / #E5C07B yellow |
| `factor` | Categorical variable | #4EC9B0 teal / #E5C07B yellow |
| `list` | Heterogeneous collection | #4EC9B0 teal / #E5C07B yellow |
| `data.frame` | Table of columns | #4EC9B0 teal / #E5C07B yellow |
| `matrix / array` | Multi-dimensional numeric | #4EC9B0 teal / #E5C07B yellow |
| `Date / POSIXct` | Dates and timestamps | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `aggregate` | Built-in function | Group and summarise | #DCDCAA yellow / #61AFEF blue |
| `apply / lapply / sapply` | Built-in function | Apply a function | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `c` | Built-in function | Combine values | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `data.frame` | Built-in function | Build a table | #DCDCAA yellow / #61AFEF blue |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `head / tail` | Built-in function | First and last rows | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `is.na` | Built-in function | Test for missing | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `list` | Built-in function | Build a list | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `mean / median` | Built-in function | Central tendency | #DCDCAA yellow / #61AFEF blue |
| `merge` | Built-in function | Join two tables | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `read.csv / write.csv` | Built-in function | Read and write CSV | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sd / var` | Built-in function | Spread | #DCDCAA yellow / #61AFEF blue |
| `seq / rep` | Built-in function | Generate sequences | #DCDCAA yellow / #61AFEF blue |
| `set.seed` | Built-in function | Make randomness reproducible | #DCDCAA yellow / #61AFEF blue |
| `str` | Built-in function | Show the structure of an object | #DCDCAA yellow / #61AFEF blue |
| `sum / prod` | Built-in function | Aggregate | #DCDCAA yellow / #61AFEF blue |
| `summary` | Built-in function | Summary statistics | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `table` | Built-in function | Count by category | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.R`, `.Rmd`, `.qmd`, `.Rproj` |
| Source encoding | UTF-8 |
| Comment | `#` |
| Entry point | Scripts run top to bottom; functions via `source()` |
| Packages | CRAN, install.packages(), renv for versions |

## Part 7 — What the machine actually runs

R is interpreted on top of a C and Fortran core; vectorised operations run in compiled code, which is why a loop is slow and `sum(x)` is fast. All numbers are doubles unless you write `L`, so `identical(1, 1L)` is FALSE. Missing data is a first-class value: `NA` propagates through arithmetic, and `is.na()` is the test you will write most.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `base` | Vector, list, data.frame, apply family, arithmetic |
| `stats` | lm, glm, t.test, aov, predict, distributions |
| `utils` | head, str, read.csv, install.packages, help |
| `methods` | S4 classes and generic functions |
| `graphics / grDevices` | Base plotting and device output |
| `datasets` | Built-in example datasets |
| `MASS` | Modern applied statistics: glm.nb, mvrnorm |
| `Matrix` | Sparse and dense matrix classes |
| `survival` | Survival analysis |
| `lattice` | Trellis graphics |
| `nlme` | Mixed-effects models |
| `parallel` | mclapply and cluster support |
| `splines` | Spline bases for models |
| `tools` | Package development helpers |

## Reading tip

Indexing starts at 1 and uses `[ ]`; `[[ ]]` extracts a single element. `<-` is the token to look for when tracing where a value comes from.
