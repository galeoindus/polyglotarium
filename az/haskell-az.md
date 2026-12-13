# Haskell — A to Z (complete reference)

**एक नज़र में (हिंदी):** Haskell में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 33 |
| Operators and punctuation | 15 |
| Number / literal forms | 12 |
| Data types | 14 |
| Built-ins listed | 16 |
| Official reference | https://www.haskell.org/onlinereport/haskell2010/haskellch2.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Control keyword | #C586C0 mauve / #C678DD purple |
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Haskell has about **25 reserved words**. Almost everything else — `map`, `foldr`, `>>=` — is a function from the Prelude.

---

## Part 1 — Keywords, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Pattern match on an expression | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Type class declaration | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `data` | Type / class | Declare a new data type | #4EC9B0 teal / #E5C07B yellow |
| `default` | Keyword | Fallback numeric types | #569CD6 blue / #C678DD purple |
| `deriving` | Keyword | Auto-generate instances | #569CD6 blue / #C678DD purple |
| `do` | Keyword | Sequence monadic actions | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Either` | Type / class | One of two possible types | #4EC9B0 teal / #E5C07B yellow |
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `family` | Keyword | Type or data family | #569CD6 blue / #C678DD purple |
| `foldr` | Built-in function | Fold from the right | #DCDCAA yellow / #61AFEF blue |
| `forall` | Keyword | Explicit type quantification | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional expression | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load a module | #569CD6 blue / #C678DD purple |
| `in` | Keyword | Scope a let binding | #569CD6 blue / #C678DD purple |
| `infix` | Keyword | Operator fixity declaration | #569CD6 blue / #C678DD purple |
| `infixl` | Keyword | Left-associative operator | #569CD6 blue / #C678DD purple |
| `infixr` | Keyword | Right-associative operator | #569CD6 blue / #C678DD purple |
| `instance` | Keyword | Implement a type class | #569CD6 blue / #C678DD purple |
| `IO` | Type / class | Effect type for input and output | #4EC9B0 teal / #E5C07B yellow |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Local bindings | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Apply a function to every element | #DCDCAA yellow / #61AFEF blue |
| `Maybe` | Type / class | Optional value | #4EC9B0 teal / #E5C07B yellow |
| `module` | Keyword | Declare a module | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `newtype` | Type / class | Zero-cost wrapper type | #4EC9B0 teal / #E5C07B yellow |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `of` | Control keyword | Separates case pattern from body | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Output a value | #DCDCAA yellow / #61AFEF blue |
| `pure` | Built-in function | Lift a value into an effect | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Built-in function | Lift a value into a monad | #DCDCAA yellow / #61AFEF blue |
| `role` | Keyword | Type parameter role | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `String` | Type / class | List of characters | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | Conditional branch | #C586C0 mauve / #C678DD purple |
| `type` | Keyword | Type synonym | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `where` | Keyword | Local definitions after a clause | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality, needs Eq | #D4D4D4 grey / #56B6C2 cyan |
| `< > <= >=` | Operator | Ordering, needs Ord | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\|` | Operator | Lazy boolean operators | #D4D4D4 grey / #56B6C2 cyan |
| `$` | Operator | Apply a function, low precedence | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | Function composition | #D4D4D4 grey / #56B6C2 cyan |
| `>>= / >>` | Operator | Monadic bind and sequence | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | Semigroup append | #D4D4D4 grey / #56B6C2 cyan |
| `++` | Operator | Concatenate lists | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Prepend to a list | #D4D4D4 grey / #56B6C2 cyan |
| `!!` | Operator | Index into a list | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Guards, or data alternatives | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function type arrow | #D4D4D4 grey / #56B6C2 cyan |
| `<-` | Operator | Bind in do-notation | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Has type | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer or Int, inferred | #569CD6 blue / #D19A66 orange |
| `42 :: Int` | Explicitly Int | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0o755` | Octal | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `3.14` | Double by default | #569CD6 blue / #D19A66 orange |
| `1 % 3` | Rational, exact fraction | #569CD6 blue / #D19A66 orange |
| `'A'` | Char | #569CD6 blue / #D19A66 orange |
| `"text"` | String, a list of Char | #569CD6 blue / #D19A66 orange |
| `True/False` | Booleans | #569CD6 blue / #D19A66 orange |
| `Nothing` | Empty type, for failure | #569CD6 blue / #D19A66 orange |
| `()` | Unit, the empty value | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Int` | Fixed-width integer, machine word | #4EC9B0 teal / #E5C07B yellow |
| `Integer` | Arbitrary-precision integer | #4EC9B0 teal / #E5C07B yellow |
| `Float / Double` | IEEE-754 | #4EC9B0 teal / #E5C07B yellow |
| `Rational` | Exact fraction | #4EC9B0 teal / #E5C07B yellow |
| `Bool` | True or False | #4EC9B0 teal / #E5C07B yellow |
| `Char` | Unicode code point | #4EC9B0 teal / #E5C07B yellow |
| `String` | [Char] | #4EC9B0 teal / #E5C07B yellow |
| `Maybe a` | Just a or Nothing | #4EC9B0 teal / #E5C07B yellow |
| `Either a b` | Left or Right | #4EC9B0 teal / #E5C07B yellow |
| `List a` | Linked list | #4EC9B0 teal / #E5C07B yellow |
| `IO a` | Effectful action | #4EC9B0 teal / #E5C07B yellow |
| `Map k v` | Balanced tree map | #4EC9B0 teal / #E5C07B yellow |
| `data` | User-defined algebraic type | #4EC9B0 teal / #E5C07B yellow |
| `newtype` | Zero-cost wrapper | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |
| `foldr / foldl'` | Built-in function | Fold a list | #DCDCAA yellow / #61AFEF blue |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `head / tail` | Built-in function | First element and the rest | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |
| `lines / words` | Built-in function | Split text | #DCDCAA yellow / #61AFEF blue |
| `lookup` | Built-in function | Find a key in an association list | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Apply a function to every element | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Output a value | #DCDCAA yellow / #61AFEF blue |
| `putStrLn` | Built-in function | Output a line | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `read` | Built-in function | Parse from a string | #DCDCAA yellow / #61AFEF blue |
| `reverse` | Built-in function | Reverse a list | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `show` | Built-in function | Convert to a string | #DCDCAA yellow / #61AFEF blue |
| `sort / sortBy` | Built-in function | Sort a list | #DCDCAA yellow / #61AFEF blue |
| `sum / product` | Built-in function | Aggregate numbers | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `take / drop` | Built-in function | Prefix and remainder | #DCDCAA yellow / #61AFEF blue |

### Z

| Word | Category | What it does | Colour |
|---|---|---|---|
| `zip / unzip` | Built-in function | Pair up two lists | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.hs`, `.lhs` literate source |
| Source encoding | UTF-8 |
| Comment | `--`, `{- -}` nested blocks |
| Build | cabal or Stack; GHC compiler |
| Entry point | `main :: IO ()` |

## Part 7 — What the machine actually runs

GHC compiles to native code through Cmm and assembly, with a runtime that manages lazy thunks and garbage collection. Because evaluation is lazy, an expression is a graph of unevaluated thunks until something forces it — the source of both elegance and space leaks. `Int` is a machine word with silent overflow; `Integer` is arbitrary precision and slower.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Prelude` | Core types and functions, imported by default |
| `Data.List` | sort, nub, foldl', groupBy, intercalate |
| `Data.Map / Data.Set` | Balanced tree map and set |
| `Data.Maybe / Data.Either` | Optional and sum types with helpers |
| `Data.Char` | Character classification and conversion |
| `Data.Text` | Efficient Unicode text |
| `Data.ByteString` | Efficient byte strings |
| `Data.Vector` | Efficient indexed arrays |
| `Data.Time` | UTCTime, Day, diffUTCTime, formatting |
| `Control.Monad` | when, unless, forM, replicateM |
| `Control.Applicative` | Alternative, liftA2, optional |
| `Control.Concurrent` | forkIO, MVar, TChan, STM |
| `System.IO` | Handles, file operations, buffering |
| `System.Environment` | getArgs, getEnv, lookupEnv |
| `System.Process` | Run external commands |
| `System.FilePath` | Path manipulation |
| `Numeric` | showFFloat, readHex, floating formatting |
| `Data.Foldable / Data.Traversable` | Fold and traverse any structure |
| `Text.Printf` | Formatted output |
| `Debug.Trace` | Quick debug tracing |

## Reading tip

`::` reads as 'has type' and `$` applies a function; both dominate Haskell's visual texture. Type names and constructors are capitalised, which is a naming rule the compiler enforces.
