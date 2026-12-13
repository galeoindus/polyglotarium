# MATLAB — A to Z (complete reference)

**एक नज़र में (हिंदी):** MATLAB में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 26 |
| Operators and punctuation | 11 |
| Number / literal forms | 10 |
| Data types | 10 |
| Built-ins listed | 9 |
| Official reference | https://www.mathworks.com/help/matlab/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

MATLAB treats the matrix as the fundamental type: `A*B` is matrix multiplication and most operations are vectorised.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `catch` | Control keyword | Handle an error | #C586C0 mauve / #C678DD purple |
| `classdef` | Keyword | Define a class | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `elseif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close any block | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Logical false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Counted loop | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `global` | Keyword | Declare a global variable | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `Inf` | Literal / constant | Infinity | #569CD6 blue / #D19A66 orange |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `methods` | Keyword | Class methods | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `NaN` | Literal / constant | Not a number | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `otherwise` | Control keyword | Switch fallback | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `parfor` | Control keyword | Parallel loop | #C586C0 mauve / #C678DD purple |
| `persistent` | Keyword | Keep a variable between calls | #569CD6 blue / #C678DD purple |
| `properties` | Keyword | Class properties | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `spmd` | Control keyword | Single program, multiple data | #C586C0 mauve / #C678DD purple |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Logical true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic; `*` is matrix multiply | #D4D4D4 grey / #56B6C2 cyan |
| `.* ./ .^` | Operator | Elementwise operations | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `~=` | Operator | Not equal | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| ~` | Operator | Short-circuit logical and NOT | #D4D4D4 grey / #56B6C2 cyan |
| `& \|` | Operator | Elementwise logical | #D4D4D4 grey / #56B6C2 cyan |
| `'` | Operator | Transpose | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | All elements, or a range | #D4D4D4 grey / #56B6C2 cyan |
| `,` | Operator | Column separator in a matrix | #D4D4D4 grey / #56B6C2 cyan |
| `;` | Operator | Row separator, or suppress output | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Double by default, even for whole numbers | #569CD6 blue / #D19A66 orange |
| `42` | int32 via int32(42) | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Double, IEEE-754 | #569CD6 blue / #D19A66 orange |
| `0.18` | Double | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `1i` | Imaginary unit | #569CD6 blue / #D19A66 orange |
| `'A'` | char | #569CD6 blue / #D19A66 orange |
| `"text"` | String, double quotes | #569CD6 blue / #D19A66 orange |
| `true/false` | Logical values | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `double` | 64-bit float, the default | #4EC9B0 teal / #E5C07B yellow |
| `single` | 32-bit float | #4EC9B0 teal / #E5C07B yellow |
| `int8..int64` | Fixed-width integers | #4EC9B0 teal / #E5C07B yellow |
| `logical` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `char` | Character array | #4EC9B0 teal / #E5C07B yellow |
| `string` | String array | #4EC9B0 teal / #E5C07B yellow |
| `cell` | Heterogeneous container | #4EC9B0 teal / #E5C07B yellow |
| `struct` | Field-based record | #4EC9B0 teal / #E5C07B yellow |
| `table` | Tabular data | #4EC9B0 teal / #E5C07B yellow |
| `categorical` | Categorical data | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `disp` | Built-in function | Display a value | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `find` | Built-in function | Indices matching a condition | #DCDCAA yellow / #61AFEF blue |
| `fprintf` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `linspace` | Built-in function | Evenly spaced vector | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `max / min` | Built-in function | Largest and smallest | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `num2str / str2num` | Built-in function | Convert between text and number | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `size / length` | Built-in function | Dimensions of an array | #DCDCAA yellow / #61AFEF blue |
| `sum / mean / median` | Built-in function | Aggregates | #DCDCAA yellow / #61AFEF blue |

### Z

| Word | Category | What it does | Colour |
|---|---|---|---|
| `zeros / ones` | Built-in function | Arrays of zeros or ones | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.m`, `.mlx` live script, `.mat` data |
| Encoding | UTF-8 since R2020a |
| Comment | `%`, `%{ %}` blocks |
| Indexing | Starts at 1, uses parentheses |
| Toolboxes | Licensed separately |

## Part 7 — What the machine actually runs

MATLAB compiles to its own bytecode and JIT-compiles loops, while matrix operations call optimised BLAS and LAPACK routines. Everything numeric is a double unless you say otherwise, so `int32(42)` matters for memory and for exact integer work. Money in a double is a rounding error waiting to happen — use integer paise or a fixed-point type.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Elfun` | Elementary maths: sin, cos, exp, log, sqrt, abs |
| `Matfun` | Matrix functions: inv, det, eig, svd, rank, norm |
| `Datafun` | sort, max, min, mean, median, std, cumsum |
| `Polyfun` | Polynomial and interpolation functions |
| `Sparse` | Sparse matrix construction and operations |
| `Ops` | Arithmetic, logical and bitwise operators |
| `Strfun` | String and character manipulation |
| `Iofun` | File input and output, formatted printing |
| `Graphics` | plot, surf, imagesc, histogram, axes properties |
| `Datatypes` | Containers: cell, struct, table, timetable, categorical |
| `Timefun` | Dates, durations and calendars |
| `Randfun` | Random number generation with seeds |
| `App Designer` | Interactive application building |
| `Simulink` | Model-based design and simulation |
