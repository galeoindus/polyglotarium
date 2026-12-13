# Standard ML — A to Z (complete reference)

**एक नज़र में (हिंदी):** Standard ML में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 12 |
| Number / literal forms | 8 |
| Data types | 12 |
| Built-ins listed | 8 |
| Official reference | https://www.smlnj.org/doc/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Standard ML formalised ML's type inference and added a rigorous module system with signatures and functors.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abstype` | Type / class | Abstract type with hidden representation | #4EC9B0 teal / #E5C07B yellow |
| `andalso` | Operator | Short-circuit AND | #D4D4D4 grey / #56B6C2 cyan |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Pattern match | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `datatype` | Type / class | Define an algebraic data type | #4EC9B0 teal / #E5C07B yellow |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close a construct | #C586C0 mauve / #C678DD purple |
| `exception` | Keyword | Declare an exception | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `fn` | Keyword | Anonymous function | #569CD6 blue / #C678DD purple |
| `fun` | Keyword | Define a function | #569CD6 blue / #C678DD purple |
| `functor` | Keyword | Module parameterised by another module | #569CD6 blue / #C678DD purple |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `handle` | Control keyword | Handle an exception | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `in` | Keyword | Start the body | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Local bindings | #569CD6 blue / #C678DD purple |
| `local` | Keyword | Local declarations | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | Empty list | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `of` | Control keyword | Start the branches | #C586C0 mauve / #C678DD purple |
| `open` | Keyword | Bring structure contents into scope | #569CD6 blue / #C678DD purple |
| `orelse` | Operator | Short-circuit OR | #D4D4D4 grey / #56B6C2 cyan |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `raise` | Control keyword | Raise an exception | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `signature` | Keyword | Define a module signature | #569CD6 blue / #C678DD purple |
| `structure` | Keyword | Define a module | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `type` | Keyword | Type synonym | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `val` | Keyword | Bind a value | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic; `/` is real division | #D4D4D4 grey / #56B6C2 cyan |
| `div mod` | Operator | Integer division and remainder | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality, needs an equality type | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `andalso orelse not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | String concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Cons onto a list | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Operator | List concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Match arm | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function type | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Constructor or match alternative | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 32-bit on most implementations | #569CD6 blue / #D19A66 orange |
| `42` | IntInf.int for arbitrary precision | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | real, 64-bit | #569CD6 blue / #D19A66 orange |
| `0.18` | real | #569CD6 blue / #D19A66 orange |
| `1.0E-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `#"A"` | Character | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | Fixed-width integer | #4EC9B0 teal / #E5C07B yellow |
| `real` | Double-precision number | #4EC9B0 teal / #E5C07B yellow |
| `word` | Unsigned word | #4EC9B0 teal / #E5C07B yellow |
| `char` | One character | #4EC9B0 teal / #E5C07B yellow |
| `string` | Immutable text | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `list` | Linked list | #4EC9B0 teal / #E5C07B yellow |
| `tuple` | Fixed group | #4EC9B0 teal / #E5C07B yellow |
| `record` | Named fields | #4EC9B0 teal / #E5C07B yellow |
| `datatype` | Algebraic data type | #4EC9B0 teal / #E5C07B yellow |
| `ref` | Mutable cell | #4EC9B0 teal / #E5C07B yellow |
| `array` | Mutable fixed-size array | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Array.length` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Int.toString` | Built-in function | Integer to text | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `List.filter` | Built-in function | Filter a list | #DCDCAA yellow / #61AFEF blue |
| `List.foldl` | Built-in function | Fold from the left | #DCDCAA yellow / #61AFEF blue |
| `List.map` | Built-in function | Transform a list | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Write text | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `raise` | Built-in function | Raise an exception | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `String.size` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.sml`, `.sig`, `.fun` |
| Encoding | ASCII source |
| Comment | `(* *)` nested |
| Tooling | MLton, SML/NJ, MLKit |
| Entry point | Top-level declarations |

## Part 7 — What the machine actually runs

MLton compiles whole programs to machine code with aggressive optimisation; SML/NJ compiles to bytecode with a JIT. Integers are fixed-width and wrap. Type inference happens at compile time, so no type information exists at run time — the cost of polymorphism is paid by the compiler, not by every call.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `ListPair / List` | List operations: map, foldl, filter, zip |
| `Array / Vector` | Mutable and immutable arrays |
| `String / Substring / Char` | Text handling |
| `Int / IntInf / Real / Math` | Numeric types and functions |
| `TextIO` | File and stream input and output |
| `OS.Process / OS.FileSys` | Process and filesystem access |
| `Timer` | Timing and CPU measurement |
| `Option` | SOME and NONE |
| `General` | Exceptions, comparison and output |
| `SMLofNJ` | SML/NJ specific: heap export, continuations |
| `Unix` | POSIX bindings in SML/NJ |
