# Fortran — A to Z (complete reference)

**एक नज़र में (हिंदी):** Fortran में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 40 |
| Operators and punctuation | 11 |
| Number / literal forms | 12 |
| Data types | 8 |
| Built-ins listed | 13 |
| Official reference | https://fortran-lang.org/learn/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Modern Fortran has about **50 keywords**. Column position matters only in fixed-form `.f` files; always write free-form `.f90`.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `allocatable` | Modifier / annotation | Allocated at run time | #569CD6 blue / #E06C75 red |
| `allocate` | Built-in function | Reserve memory for an array | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `call` | Keyword | Invoke a subroutine | #569CD6 blue / #C678DD purple |
| `case` | Control keyword | Select branch | #C586C0 mauve / #C678DD purple |
| `character` | Type / class | String type | #4EC9B0 teal / #E5C07B yellow |
| `complex` | Type / class | Complex number type | #4EC9B0 teal / #E5C07B yellow |
| `contains` | Keyword | Begin contained procedures | #569CD6 blue / #C678DD purple |
| `cycle` | Control keyword | Skip to the next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `elseif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close a construct | #C586C0 mauve / #C678DD purple |
| `exit` | Control keyword | Leave a loop | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `function` | Keyword | Define a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `implicit` | Keyword | Implicit typing control | #569CD6 blue / #C678DD purple |
| `integer` | Type / class | Integer type | #4EC9B0 teal / #E5C07B yellow |
| `intent` | Modifier / annotation | Argument direction: in, out, inout | #569CD6 blue / #E06C75 red |
| `interface` | Keyword | Explicit procedure interface | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `logical` | Type / class | Boolean type | #4EC9B0 teal / #E5C07B yellow |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `module` | Keyword | Group related procedures and data | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `none` | Keyword | Turn implicit typing off | #569CD6 blue / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `only` | Keyword | Limit what is imported | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `parameter` | Modifier / annotation | Named constant | #569CD6 blue / #E06C75 red |
| `pointer` | Modifier / annotation | Pointer attribute | #569CD6 blue / #E06C75 red |
| `print` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |
| `program` | Keyword | Start the main program | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `read` | Built-in function | Read from a unit | #DCDCAA yellow / #61AFEF blue |
| `real` | Type / class | Floating-point type | #4EC9B0 teal / #E5C07B yellow |
| `return` | Control keyword | Leave the procedure | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `save` | Modifier / annotation | Preserve between calls | #569CD6 blue / #E06C75 red |
| `select` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `size` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |
| `stop` | Control keyword | Terminate the program | #C586C0 mauve / #C678DD purple |
| `subroutine` | Keyword | Define a subroutine | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | Start a conditional block | #C586C0 mauve / #C678DD purple |
| `type` | Keyword | Derived type definition | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `use` | Keyword | Import a module | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Loop while true | #C586C0 mauve / #C678DD purple |
| `write` | Built-in function | Write to a unit | #DCDCAA yellow / #61AFEF blue |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic; `**` is power | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `/=` | Operator | Not equal | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `.and. .or. .not.` | Operator | Logical operators, dot-delimited | #D4D4D4 grey / #56B6C2 cyan |
| `.eqv. .neqv.` | Operator | Logical equivalence | #D4D4D4 grey / #56B6C2 cyan |
| `//` | Operator | String concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Separates attributes from names | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Pointer association | #D4D4D4 grey / #56B6C2 cyan |
| `(:)` | Operator | Array section | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, usually 32-bit | #569CD6 blue / #D19A66 orange |
| `42_8` | Kind-8 integer, 64-bit | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary, Fortran 2008+ | #569CD6 blue / #D19A66 orange |
| `0o755` | Octal | #569CD6 blue / #D19A66 orange |
| `Z'FF'` | Hexadecimal with a base prefix | #569CD6 blue / #D19A66 orange |
| `3.14` | Real, usually 32-bit | #569CD6 blue / #D19A66 orange |
| `3.14d0` | Double precision | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `(1.0, 2.0)` | Complex literal | #569CD6 blue / #D19A66 orange |
| `'text'` | Character string | #569CD6 blue / #D19A66 orange |
| `"text"` | Also a string | #569CD6 blue / #D19A66 orange |
| `.true. / .false.` | Logical literals | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `integer` | Whole numbers, kind decides width | #4EC9B0 teal / #E5C07B yellow |
| `real` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `double precision` | 64-bit float | #4EC9B0 teal / #E5C07B yellow |
| `complex` | Complex numbers | #4EC9B0 teal / #E5C07B yellow |
| `logical` | Booleans | #4EC9B0 teal / #E5C07B yellow |
| `character` | Fixed or variable strings | #4EC9B0 teal / #E5C07B yellow |
| `type` | Derived type, a struct | #4EC9B0 teal / #E5C07B yellow |
| `dimension` | Array attribute | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `allocate / deallocate` | Built-in function | Manage dynamic memory | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `cpu_time` | Built-in function | CPU time used | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `dot_product` | Built-in function | Vector dot product | #DCDCAA yellow / #61AFEF blue |

### K

| Word | Category | What it does | Colour |
|---|---|---|---|
| `kind` | Built-in function | Numeric kind of a value | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `len_trim` | Built-in function | Length without trailing blanks | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `matmul` | Built-in function | Matrix multiplication | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `present` | Built-in function | Is an optional argument supplied | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `random_number` | Built-in function | Fill with random values | #DCDCAA yellow / #61AFEF blue |
| `real / int` | Built-in function | Convert between types | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `shape` | Built-in function | Dimensions | #DCDCAA yellow / #61AFEF blue |
| `size` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |
| `sum` | Built-in function | Total of an array | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `trim / adjustl` | Built-in function | String trimming and alignment | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.f90`, `.f03`, `.f08` free form; `.f` fixed form |
| Encoding | ASCII source; UTF-8 strings in practice |
| Comment | `!` |
| Free vs fixed form | Fixed form cares about columns 1–6 and 7 |
| Build | gfortran, ifx, nvfortran; CMake or fpm |

## Part 7 — What the machine actually runs

Fortran compiles to machine code with heavily optimised array loops — that is its whole point. Arrays are column-major, so `a(i,j)` walks memory down columns first. `integer` is typically 32-bit and wraps silently; `real` is typically 32-bit IEEE-754, which is why scientific code declares kinds explicitly (`real(dp)`) before trusting a number.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Intrinsic procedures` | SUM, SIZE, MATMUL, MAXVAL, MINVAL, TRANSPOSE |
| `Array intrinsics` | SHAPE, RESHAPE, SPREAD, PACK, UNPACK, CSHIFT |
| `String intrinsics` | LEN_TRIM, TRIM, ADJUSTL, INDEX, REPEAT |
| `Math intrinsics` | SQRT, SIN, COS, EXP, LOG, ABS, MODULO |
| `Kind intrinsics` | KIND, SELECTED_REAL_KIND, EPSILON, HUGE |
| `iso_fortran_env` | Real and integer kinds, input and output units |
| `iso_c_binding` | Interoperate with C types and functions |
| `ieee_arithmetic` | IEEE rounding modes, NaN and infinity handling |
| `omp_lib` | OpenMP parallel directives |
| `mpi / mpi_f08` | Message passing for clusters |
| `BLAS / LAPACK` | Linear algebra libraries |
| `random_number` | Random values with a seed |
| `cpu_time / system_clock` | Timing and wall clock |
| `execute_command_line` | Run a shell command |

## Reading tip

`implicit none` is not a keyword pair to skip: without it, variables starting with i–n silently become integers. Array operations (`a = b * c`) need no loop.
