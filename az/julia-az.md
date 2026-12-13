# Julia — A to Z (complete reference)

**एक नज़र में (हिंदी):** Julia में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 38 |
| Operators and punctuation | 14 |
| Number / literal forms | 15 |
| Data types | 13 |
| Built-ins listed | 17 |
| Official reference | https://docs.julialang.org/en/v1/base/base/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Literal / constant | #569CD6 blue / #D19A66 orange |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Julia has about **35 keywords**. Multiple dispatch means most behaviour lives in functions, not keywords.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abstract` | Type / class | Abstract type for dispatch | #4EC9B0 teal / #E5C07B yellow |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `begin` | Control keyword | Group statements | #C586C0 mauve / #C678DD purple |
| `break` | Control keyword | Exit a loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `catch` | Control keyword | Handle an exception | #C586C0 mauve / #C678DD purple |
| `const` | Modifier / annotation | Constant binding | #569CD6 blue / #E06C75 red |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do` | Keyword | Pass an anonymous function | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `elseif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close any block | #C586C0 mauve / #C678DD purple |
| `export` | Keyword | Make names public | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `finally` | Control keyword | Always-run block | #C586C0 mauve / #C678DD purple |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `global` | Keyword | Global scope | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load names explicitly | #569CD6 blue / #C678DD purple |
| `in` | Operator | Membership | #D4D4D4 grey / #56B6C2 cyan |
| `isa` | Operator | Type test | #D4D4D4 grey / #56B6C2 cyan |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Introduce local bindings | #569CD6 blue / #C678DD purple |
| `local` | Keyword | Local scope | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `macro` | Keyword | Code that rewrites code | #569CD6 blue / #C678DD purple |
| `missing` | Literal / constant | Missing data value | #569CD6 blue / #D19A66 orange |
| `module` | Keyword | Declare a module | #569CD6 blue / #C678DD purple |
| `mutable` | Modifier / annotation | Mutable struct | #569CD6 blue / #E06C75 red |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nothing` | Literal / constant | Absent value | #569CD6 blue / #D19A66 orange |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `primitive` | Type / class | Bitstype declaration | #4EC9B0 teal / #E5C07B yellow |
| `println` | Built-in function | Print with a newline | #DCDCAA yellow / #61AFEF blue |

### Q

| Word | Category | What it does | Colour |
|---|---|---|---|
| `quote` | Keyword | Turn code into data | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `struct` | Type / class | Immutable composite type | #4EC9B0 teal / #E5C07B yellow |
| `sum` | Built-in function | Total of a collection | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `using` | Keyword | Bring a package's exports into scope | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `where` | Keyword | Type parameter clause | #569CD6 blue / #C678DD purple |
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / % ^` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `== !=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `===` | Operator | Egal, identity plus value | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Short-circuit logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| xor ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >> >>>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `.+ .- .* ./` | Operator | Broadcasting, elementwise | #D4D4D4 grey / #56B6C2 cyan |
| `'` | Operator | Adjoint or transpose | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Range and slicing | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Anonymous function | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |
| `where` | Operator | Type parameter clause | #D4D4D4 grey / #56B6C2 cyan |
| `∈ / in` | Operator | Membership | #D4D4D4 grey / #56B6C2 cyan |
| `\` | Operator | Left division, solve a system | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Int64 on 64-bit machines | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary literal | #569CD6 blue / #D19A66 orange |
| `0o755` | Octal literal | #569CD6 blue / #D19A66 orange |
| `0xFF` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `1_000_000` | Underscore separator | #569CD6 blue / #D19A66 orange |
| `3.14` | Float64 | #569CD6 blue / #D19A66 orange |
| `3.14f0` | Float32 | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `2//3` | Rational number | #569CD6 blue / #D19A66 orange |
| `1 + 2im` | Complex number | #569CD6 blue / #D19A66 orange |
| `'A'` | Char | #569CD6 blue / #D19A66 orange |
| `"text"` | String, UTF-8 | #569CD6 blue / #D19A66 orange |
| `"""text"""` | Multi-line string | #569CD6 blue / #D19A66 orange |
| `missing` | Missing value | #569CD6 blue / #D19A66 orange |
| `nothing` | No value | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Int8..Int128` | Signed integers | #4EC9B0 teal / #E5C07B yellow |
| `UInt8..UInt128` | Unsigned integers | #4EC9B0 teal / #E5C07B yellow |
| `Float16/32/64` | IEEE-754 floats | #4EC9B0 teal / #E5C07B yellow |
| `Bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `Char` | Unicode scalar value | #4EC9B0 teal / #E5C07B yellow |
| `String` | UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `Array{T,N}` | N-dimensional array | #4EC9B0 teal / #E5C07B yellow |
| `Tuple` | Fixed heterogeneous group | #4EC9B0 teal / #E5C07B yellow |
| `NamedTuple` | Named fields | #4EC9B0 teal / #E5C07B yellow |
| `Dict` | Hash map | #4EC9B0 teal / #E5C07B yellow |
| `Set` | Unique values | #4EC9B0 teal / #E5C07B yellow |
| `Union{Int,String}` | Sum of types | #4EC9B0 teal / #E5C07B yellow |
| `Nothing / Missing` | Absent values | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Dict` | Built-in function | Build a dictionary | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Apply a function | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `parse` | Built-in function | Text to a value | #DCDCAA yellow / #61AFEF blue |
| `pop!` | Built-in function | Remove and return | #DCDCAA yellow / #61AFEF blue |
| `print` | Built-in function | Print without one | #DCDCAA yellow / #61AFEF blue |
| `println` | Built-in function | Print with a newline | #DCDCAA yellow / #61AFEF blue |
| `push!` | Built-in function | Add to a collection | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `range / 1:n` | Built-in function | Sequences | #DCDCAA yellow / #61AFEF blue |
| `reduce` | Built-in function | Fold a collection | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `show` | Built-in function | Display a value | #DCDCAA yellow / #61AFEF blue |
| `size` | Built-in function | Dimensions of an array | #DCDCAA yellow / #61AFEF blue |
| `sort / sort!` | Built-in function | Sorted copy or in place | #DCDCAA yellow / #61AFEF blue |
| `string` | Built-in function | Convert to text | #DCDCAA yellow / #61AFEF blue |
| `sum / prod` | Built-in function | Aggregate | #DCDCAA yellow / #61AFEF blue |

### Z

| Word | Category | What it does | Colour |
|---|---|---|---|
| `zeros / ones` | Built-in function | Arrays of zeros or ones | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.jl` |
| Source encoding | UTF-8 |
| Comment | `#`, `#= =#` for blocks |
| Entry point | Top-level code; `julia file.jl` |
| Packages | Pkg, Project.toml, Project.toml with Manifest.toml |

## Part 7 — What the machine actually runs

Julia is JIT compiled through LLVM: the first call to a function compiles a specialised version for the argument types, which is why warm-up matters and why type instability is expensive. Integers are fixed-width two's complement and overflow wraps. `Float64` is IEEE-754. Arrays are column-major, so looping down columns is much faster than across rows.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Base` | Core types, collections, strings, I/O, maths |
| `Core` | Compiler primitives and built-in types |
| `LinearAlgebra` | Matrix multiply, factorisations, eigen |
| `Statistics` | mean, median, std, var, cor |
| `Random` | Random numbers and seeds |
| `Dates` | Date, DateTime, Period arithmetic |
| `Printf` | C-style formatted output |
| `Sockets` | TCP and UDP networking |
| `Distributed` | Remote processes and pmap |
| `SparseArrays` | Sparse matrices and vectors |
| `Test` | @test and test sets |
| `Pkg` | Package management and environments |
| `Logging` | Structured log messages |
| `Serialization` | Persist and reload values |
| `Unicode` | Normalisation and category tests |
| `Markdown` | Build documentation strings |
| `Profile` | Sampling and allocation profiling |
| `Threads` | Thread control and atomic operations |
| `Downloads` | File downloads over HTTP |
| `TOML` | Parse TOML configuration |

## Reading tip

Broadcasting dots (`.+`, `.*`) are operators that change the meaning of an expression — worth watching when reading Julia. Type annotations after `::` colour as types.
