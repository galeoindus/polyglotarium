# Chapel — A to Z (complete reference)

**एक नज़र में (हिंदी):** Chapel में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 28 |
| Operators and punctuation | 11 |
| Number / literal forms | 7 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://chapel-lang.org/docs/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |

Chapel targets productive parallel programming: `forall` loops and distributed arrays replace MPI boilerplate.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `begin` | Control keyword | Start a task | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `class` | Type / class | Reference type | #4EC9B0 teal / #E5C07B yellow |
| `cobegin` | Control keyword | Run statements concurrently | #C586C0 mauve / #C678DD purple |
| `coforall` | Control keyword | Parallel loop over tasks | #C586C0 mauve / #C678DD purple |
| `config` | Modifier / annotation | Value overridable at run time | #569CD6 blue / #E06C75 red |
| `const` | Modifier / annotation | Immutable value | #569CD6 blue / #E06C75 red |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `domain` | Type / class | Index set for arrays | #4EC9B0 teal / #E5C07B yellow |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `for` | Control keyword | Serial loop | #C586C0 mauve / #C678DD purple |
| `forall` | Control keyword | Parallel loop | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load specific symbols | #569CD6 blue / #C678DD purple |
| `iter` | Keyword | Declare an iterator | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `locale` | Type / class | A compute node | #4EC9B0 teal / #E5C07B yellow |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `module` | Keyword | Declare a module | #569CD6 blue / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `on` | Control keyword | Run on a specific locale | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `param` | Modifier / annotation | Compile-time constant | #569CD6 blue / #E06C75 red |
| `proc` | Keyword | Declare a procedure | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `range` | Type / class | Sequence of indices | #4EC9B0 teal / #E5C07B yellow |
| `record` | Type / class | Value type | #4EC9B0 teal / #E5C07B yellow |
| `return` | Control keyword | Leave the procedure | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `serial` | Control keyword | Force serial execution | #C586C0 mauve / #C678DD purple |
| `sync` | Control keyword | Wait for tasks | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `type` | Keyword | Type alias | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `use` | Keyword | Bring a module into scope | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Mutable variable | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yield` | Control keyword | Produce from an iterator | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `reduce / scan` | Operator | Parallel aggregation keywords | #D4D4D4 grey / #56B6C2 cyan |
| `.. / #` | Operator | Range construction and count | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Association in a domain | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 64-bit | #569CD6 blue / #D19A66 orange |
| `42:uint(8)` | Explicitly sized integer | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | real, 64-bit | #569CD6 blue / #D19A66 orange |
| `0.18` | real | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | 64-bit signed integer by default | #4EC9B0 teal / #E5C07B yellow |
| `uint` | Unsigned integer | #4EC9B0 teal / #E5C07B yellow |
| `real` | 64-bit floating point | #4EC9B0 teal / #E5C07B yellow |
| `complex` | Complex numbers | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `string` | UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `range` | Sequence of indices | #4EC9B0 teal / #E5C07B yellow |
| `domain` | Index set for an array | #4EC9B0 teal / #E5C07B yellow |
| `array` | Dense or distributed array | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abs` | Built-in function | Absolute value | #DCDCAA yellow / #61AFEF blue |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `halt` | Built-in function | Stop the program | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `max reduce` | Built-in function | Largest value | #DCDCAA yellow / #61AFEF blue |
| `min / max` | Built-in function | Smaller and larger value | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `readln` | Built-in function | Read a line | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sum reduce` | Built-in function | Sum a parallel iterator | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `writeln` | Built-in function | Write a line | #DCDCAA yellow / #61AFEF blue |

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ reduce` | Built-in function | Reduce with addition | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.chpl` |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Build | chpl compiler, mason package manager |
| Entry point | `proc main()` |

## Part 7 — What the machine actually runs

Chapel compiles to C or through LLVM to machine code, with the runtime mapping `forall` loops onto threads and locales. Integers are fixed-width two's complement, reals are IEEE-754, and the compiler flags a mixed-type arithmetic expression rather than silently converting — which matters in scientific code where a stray int division loses a fraction.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Standard modules` | IO, Math, Time, Random, Sort, Search, Path, FileSystem |
| `IO` | Formatted input and output, file access |
| `Math` | Mathematical functions and constants |
| `Time` | Clocks, timers, dates |
| `Random` | Random number generation |
| `Sort / Search` | Parallel and serial sorting and searching |
| `LinearAlgebra` | Dense and sparse matrix operations |
| `BlockDist / CyclicDist` | Distributed array distributions |
| `Barriers / Atomics / Sync` | Synchronisation primitives |
| `List / Map / Set` | Standard collections |
| `Communication / GMP` | Inter-locale communication and big integers |
| `UnitTest` | Test framework |
