# Idris — A to Z (complete reference)

**एक नज़र में (हिंदी):** Idris में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 26 |
| Operators and punctuation | 10 |
| Number / literal forms | 7 |
| Data types | 11 |
| Built-ins listed | 8 |
| Official reference | https://idris2.readthedocs.io/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Idris has dependent types: a type can depend on a value, so the compiler can prove that a vector's length matches its content.

---

## Part 1 — Keywords, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Pattern match | #C586C0 mauve / #C678DD purple |
| `covering` | Modifier / annotation | Function covers all cases | #569CD6 blue / #E06C75 red |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `data` | Type / class | Define an inductive type | #4EC9B0 teal / #E5C07B yellow |
| `Double` | Type / class | IEEE-754 double | #4EC9B0 teal / #E5C07B yellow |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `implementation` | Keyword | Implement an interface | #569CD6 blue / #C678DD purple |
| `import` | Keyword | Load a module | #569CD6 blue / #C678DD purple |
| `in` | Keyword | Start the body | #569CD6 blue / #C678DD purple |
| `Int` | Type / class | Fixed-width integer | #4EC9B0 teal / #E5C07B yellow |
| `interface` | Keyword | Type class contract | #569CD6 blue / #C678DD purple |
| `IO` | Type / class | Effectful computation | #4EC9B0 teal / #E5C07B yellow |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Local binding | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `module` | Keyword | Declare the module | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Nat` | Type / class | Natural numbers | #4EC9B0 teal / #E5C07B yellow |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `of` | Control keyword | Start the branches | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `partial` | Modifier / annotation | Function may not terminate | #569CD6 blue / #E06C75 red |
| `pure` | Built-in function | Lift a value into a monad | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `record` | Type / class | Define a record | #4EC9B0 teal / #E5C07B yellow |
| `rewrite` | Control keyword | Rewrite with an equality proof | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `String` | Type / class | Text | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `total` | Modifier / annotation | Function must terminate on all inputs | #569CD6 blue / #E06C75 red |
| `True/False` | Literal / constant | Booleans | #569CD6 blue / #D19A66 orange |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `where` | Keyword | Local definitions | #569CD6 blue / #C678DD purple |
| `with` | Control keyword | Match on an intermediate value | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic, interface-based | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality, needs DecEq for decision | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Ordering | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| ` | Operator | Logical on Bool | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function type | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Interface constraint | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Alternative in a data declaration | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Cons for a list | #D4D4D4 grey / #56B6C2 cyan |
| `= ` | Operator | Definition | #D4D4D4 grey / #56B6C2 cyan |
| `$` | Operator | Low-precedence application | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `42 : Int` | Fixed-width integer | #569CD6 blue / #D19A66 orange |
| `3.14` | Double | #569CD6 blue / #D19A66 orange |
| `0.18` | Double | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `'A'` | Char | #569CD6 blue / #D19A66 orange |
| `Z` | Integer type from Data.ZZ | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Int` | Fixed-width integer | #4EC9B0 teal / #E5C07B yellow |
| `Integer` | Arbitrary-precision integer | #4EC9B0 teal / #E5C07B yellow |
| `Nat` | Natural numbers | #4EC9B0 teal / #E5C07B yellow |
| `Double` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `String` | Text | #4EC9B0 teal / #E5C07B yellow |
| `Char` | One character | #4EC9B0 teal / #E5C07B yellow |
| `Bool` | True or False | #4EC9B0 teal / #E5C07B yellow |
| `List` | Linked list | #4EC9B0 teal / #E5C07B yellow |
| `Vect` | Length-indexed vector | #4EC9B0 teal / #E5C07B yellow |
| `Maybe / Either` | Optional and alternative | #4EC9B0 teal / #E5C07B yellow |
| `IO` | Effectful computation | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `believe_me` | Built-in function | Unsafe cast, for proofs you cannot state | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `cast` | Built-in function | Convert between numeric types | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Length of a list or vector | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Apply a function to each element | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `printLn` | Built-in function | Print a value with a newline | #DCDCAA yellow / #61AFEF blue |
| `putStrLn` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `show` | Built-in function | Convert to text | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `the` | Built-in function | Give an explicit type to an expression | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.idr` |
| Encoding | UTF-8 |
| Comment | `--`, `{- -}` nested |
| Build | idris2, pack package manager |
| Entry point | `main : IO ()` |

## Part 7 — What the machine actually runs

Idris 2 compiles through Chez Scheme to native code, and the dependent types are erased once checked — they exist to convince the compiler, not to run. Integers are arbitrary precision by default. Because types can contain values, a function's signature can state `Vect n a` and the length is then guaranteed at compile time rather than tested at run time.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Prelude` | Core types and functions |
| `Data.List` | List operations and proofs about them |
| `Data.Vect` | Length-indexed vectors |
| `Data.String` | String operations |
| `Data.Nat / Data.Fin` | Natural numbers and bounded integers |
| `Data.Maybe / Data.Either` | Optional and sum types |
| `Data.SortedMap / SortedSet` | Ordered collections |
| `Data.IOArray` | Mutable arrays in IO |
| `Control.Monad` | Monadic combinators |
| `System.File` | File access |
| `System.Info` | Platform information |
| `Decidable.Equality` | Decision procedures for equality |
| `Test.DepTyCheck` | Dependent type checking tests |
