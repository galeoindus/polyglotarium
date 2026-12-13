# PureScript — A to Z (complete reference)

**एक नज़र में (हिंदी):** PureScript में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 28 |
| Operators and punctuation | 13 |
| Number / literal forms | 8 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://book.purescript.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |

PureScript compiles to readable JavaScript with Haskell-style types: purity, type classes, algebraic data types and row polymorphism.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ado` | Keyword | Applicative do block | #569CD6 blue / #C678DD purple |
| `Aff` | Type / class | Asynchronous effects | #4EC9B0 teal / #E5C07B yellow |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Boolean` | Type / class | true or false | #4EC9B0 teal / #E5C07B yellow |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Pattern match | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Type class | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `data` | Type / class | Define an algebraic data type | #4EC9B0 teal / #E5C07B yellow |
| `derive` | Keyword | Auto-derive an instance | #569CD6 blue / #C678DD purple |
| `do` | Keyword | Sequence monadic actions | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Effect` | Type / class | Synchronous side effects | #4EC9B0 teal / #E5C07B yellow |
| `Either` | Type / class | One of two values | #4EC9B0 teal / #E5C07B yellow |
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `forall` | Keyword | Explicit type quantification | #569CD6 blue / #C678DD purple |
| `foreign` | Keyword | Import from JavaScript | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load a module | #569CD6 blue / #C678DD purple |
| `in` | Keyword | Start the body | #569CD6 blue / #C678DD purple |
| `instance` | Keyword | Provide an instance | #569CD6 blue / #C678DD purple |
| `Int` | Type / class | 32-bit integer | #4EC9B0 teal / #E5C07B yellow |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Local binding | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Maybe` | Type / class | Optional value | #4EC9B0 teal / #E5C07B yellow |
| `module` | Keyword | Declare the module | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `newtype` | Type / class | Zero-cost wrapper | #4EC9B0 teal / #E5C07B yellow |
| `Number` | Type / class | Double | #4EC9B0 teal / #E5C07B yellow |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `of` | Control keyword | Start the branches | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `String` | Type / class | Text | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `type` | Keyword | Type synonym | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `where` | Keyword | Start the definitions | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic, type-class based | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `/=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Ordering | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| ` | Operator | Boolean operators | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | Semigroup append | #D4D4D4 grey / #56B6C2 cyan |
| `$` | Operator | Low-precedence application | #D4D4D4 grey / #56B6C2 cyan |
| `<<<` | Operator | Function composition | #D4D4D4 grey / #56B6C2 cyan |
| `>>=` | Operator | Monadic bind | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function type | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |
| `<-` | Operator | Bind in do-notation | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Cons onto a list | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Int, 32-bit | #569CD6 blue / #D19A66 orange |
| `42.0` | Number, double | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0.18` | Number | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `'A'` | Char | #569CD6 blue / #D19A66 orange |
| `[1, 2]` | Array | #569CD6 blue / #D19A66 orange |
| `unit` | The single value of Unit | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Int` | 32-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `Number` | Double-precision number | #4EC9B0 teal / #E5C07B yellow |
| `String` | Text | #4EC9B0 teal / #E5C07B yellow |
| `Char` | One character | #4EC9B0 teal / #E5C07B yellow |
| `Boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Immutable array | #4EC9B0 teal / #E5C07B yellow |
| `Record` | Named fields with row types | #4EC9B0 teal / #E5C07B yellow |
| `Maybe / Either` | Optional and alternative | #4EC9B0 teal / #E5C07B yellow |
| `Effect / Aff` | Synchronous and asynchronous effects | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |
| `foldl` | Built-in function | Fold from the left | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `identity` | Built-in function | Return the value unchanged | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |
| `log` | Built-in function | Print to the console | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Apply a function to each element | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `pure` | Built-in function | Lift a value into an effect | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `show` | Built-in function | Convert to text | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.purs` |
| Encoding | UTF-8 |
| Comment | `--`, `{- -}` nested |
| Build | spago, purs compiler |
| Output | JavaScript modules |

## Part 7 — What the machine actually runs

PureScript compiles to JavaScript, so the runtime semantics are JavaScript's: `Int` is a 32-bit integer because the generated code uses `| 0` to force it, and `Number` is an IEEE-754 double. That deliberate mapping is why PureScript integer arithmetic wraps at 2^31 rather than being exact — a difference from Haskell worth remembering.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Prelude` | Core type classes and operators |
| `Data.Maybe / Data.Either` | Optional and sum types |
| `Data.Array` | Immutable arrays with efficient operations |
| `Data.List` | Linked lists |
| `Data.Map / Data.Set` | Ordered collections |
| `Data.String` | String manipulation |
| `Data.Int / Data.Number` | Integers and doubles |
| `Effect` | Synchronous side effects |
| `Effect.Aff` | Asynchronous effects |
| `Effect.Console` | Console output |
| `Control.Monad` | Monadic combinators |
| `Data.Traversable / Foldable` | Traverse and fold any structure |
| `Data.Argonaut` | JSON parsing and encoding |
| `Test.Assert / Test.Spec` | Testing |
