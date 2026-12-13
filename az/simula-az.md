# Simula — A to Z (complete reference)

**एक नज़र में (हिंदी):** Simula में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 26 |
| Operators and punctuation | 10 |
| Number / literal forms | 6 |
| Data types | 8 |
| Built-ins listed | 8 |
| Official reference | https://portablesimula.github.io/github.io/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Control keyword | #C586C0 mauve / #C678DD purple |
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Simula introduced classes, objects, inheritance and coroutines for discrete-event simulation. Every OOP language descends from its ideas.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Array` | Type / class | Indexed collection | #4EC9B0 teal / #E5C07B yellow |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `begin` | Control keyword | Start a block | #C586C0 mauve / #C678DD purple |
| `Boolean` | Type / class | true or false | #4EC9B0 teal / #E5C07B yellow |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Character` | Type / class | Single character | #4EC9B0 teal / #E5C07B yellow |
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do` | Control keyword | Start the loop body | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close a block | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Counted loop | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `goto` | Control keyword | Jump to a label | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `inner` | Keyword | Call the prefixed class body | #569CD6 blue / #C678DD purple |
| `inspect` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `Integer` | Type / class | Whole number | #4EC9B0 teal / #E5C07B yellow |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Name` | Type / class | Reference, like a pointer | #4EC9B0 teal / #E5C07B yellow |
| `new` | Operator | Create an object | #D4D4D4 grey / #56B6C2 cyan |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `prefixed` | Keyword | Inherit from a class | #569CD6 blue / #C678DD purple |
| `procedure` | Keyword | Declare a procedure | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Real` | Type / class | Floating point | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Text` | Type / class | String | #4EC9B0 teal / #E5C07B yellow |
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `this` | Keyword | The current object | #569CD6 blue / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Inspect branch | #C586C0 mauve / #C678DD purple |
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `/=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical, word forms | #D4D4D4 grey / #56B6C2 cyan |
| `:=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `:-` | Operator | Object reference assignment | #D4D4D4 grey / #56B6C2 cyan |
| `!!` | Operator | Reference comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | Text concatenation | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer | #569CD6 blue / #D19A66 orange |
| `0.18` | Real, floating point | #569CD6 blue / #D19A66 orange |
| `1.0&8` | Real with an exponent | #569CD6 blue / #D19A66 orange |
| `'A'` | Character | #569CD6 blue / #D19A66 orange |
| `"text"` | Text | #569CD6 blue / #D19A66 orange |
| `true/false` | Boolean | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Integer` | Whole number | #4EC9B0 teal / #E5C07B yellow |
| `Real` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `Boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `Character` | One character | #4EC9B0 teal / #E5C07B yellow |
| `Text` | String, growable | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Multi-dimensional collection | #4EC9B0 teal / #E5C07B yellow |
| `Name` | Reference to an object | #4EC9B0 teal / #E5C07B yellow |
| `Class` | Object template | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `blanks` | Built-in function | Generate spaces | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `copy` | Built-in function | Copy text | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `inint` | Built-in function | Read an integer | #DCDCAA yellow / #61AFEF blue |
| `inreal` | Built-in function | Read a real number | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `outimage` | Built-in function | Write a newline | #DCDCAA yellow / #61AFEF blue |
| `outint` | Built-in function | Write an integer | #DCDCAA yellow / #61AFEF blue |
| `outreal` | Built-in function | Write a real number | #DCDCAA yellow / #61AFEF blue |
| `outtext` | Built-in function | Write text | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.sim`, `.cls` |
| Encoding | ASCII |
| Comment | `!` and `comment ... ;` |
| Tooling | GNU Simula, Portable Simula |
| Status | Historical; the origin of OOP |

## Part 7 — What the machine actually runs

Simula compiles to machine code through its own compiler. Its lasting contribution is not performance but structure: classes, objects, inheritance and the `inner` mechanism that made subclass behaviour composable. Coroutines, used for simulation, are the direct ancestor of modern async and generators.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Standard classes` | Simulation, Process, Link, Linkage, Head |
| `Simulation` | Discrete-event scheduling with hold and activate |
| `Text` | Text variables and string operations |
| `Infile / Outfile` | File input and output |
| `Sysout` | Console output |
| `Basic types` | Integer, Real, Boolean, Character, Name |
| `Arrays` | Multi-dimensional arrays with bounds checking |
