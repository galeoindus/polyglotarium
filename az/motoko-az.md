# Motoko — A to Z (complete reference)

**एक नज़र में (हिंदी):** Motoko में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 11 |
| Number / literal forms | 7 |
| Data types | 11 |
| Built-ins listed | 8 |
| Official reference | https://internetcomputer.org/docs/current/motoko/main/motoko |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Motoko runs on the Internet Computer: every contract is an actor with persistent state that survives upgrades.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `actor` | Keyword | Define a canister, an actor | #569CD6 blue / #C678DD purple |
| `async` | Modifier / annotation | Asynchronous function | #569CD6 blue / #E06C75 red |
| `await` | Control keyword | Wait for an async result | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Define a class | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop over an iterator | #C586C0 mauve / #C678DD purple |
| `func` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load a module | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Immutable binding | #569CD6 blue / #C678DD purple |
| `loop` | Control keyword | Infinite loop | #C586C0 mauve / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `module` | Keyword | Define a module | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `null` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `public` | Modifier / annotation | Externally callable | #569CD6 blue / #E06C75 red |

### Q

| Word | Category | What it does | Colour |
|---|---|---|---|
| `query` | Modifier / annotation | Read-only, fast call | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `shared` | Modifier / annotation | Inter-canister callable | #569CD6 blue / #E06C75 red |
| `stable` | Modifier / annotation | State that survives upgrades | #569CD6 blue / #E06C75 red |
| `switch` | Control keyword | Pattern branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `throw` | Control keyword | Trap with an error | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Catch a trap | #C586C0 mauve / #C678DD purple |
| `type` | Keyword | Type alias | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Mutable variable | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function type | #D4D4D4 grey / #56B6C2 cyan |
| `: ` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |
| `:= ` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Nat, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `42 : Int` | Int, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `3.14` | Float, double | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `"text"` | Text, UTF-8 | #569CD6 blue / #D19A66 orange |
| `true/false` | Bool | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Nat` | Arbitrary-precision natural number | #4EC9B0 teal / #E5C07B yellow |
| `Int` | Arbitrary-precision integer | #4EC9B0 teal / #E5C07B yellow |
| `Float` | Double-precision number | #4EC9B0 teal / #E5C07B yellow |
| `Bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `Text` | UTF-8 string | #4EC9B0 teal / #E5C07B yellow |
| `Blob` | Binary data | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Immutable fixed-size array | #4EC9B0 teal / #E5C07B yellow |
| `Buffer` | Growable buffer | #4EC9B0 teal / #E5C07B yellow |
| `List` | Linked list | #4EC9B0 teal / #E5C07B yellow |
| `Principal` | Identity of a canister or user | #4EC9B0 teal / #E5C07B yellow |
| `Option / Result` | Optional and fallible | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Array.size` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Debug.print` | Built-in function | Print for debugging | #DCDCAA yellow / #61AFEF blue |
| `Debug.trap` | Built-in function | Abort the canister | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Int.toText` | Built-in function | Integer to text | #DCDCAA yellow / #61AFEF blue |
| `Iter.toArray` | Built-in function | Collect an iterator | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Nat.toText` | Built-in function | Natural number to text | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Text.concat` | Built-in function | Join strings | #DCDCAA yellow / #61AFEF blue |
| `Text.size` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.mo` |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Build | dfx, moc compiler |
| State | Persistent by default, no database needed |

## Part 7 — What the machine actually runs

Motoko compiles to WebAssembly, which the Internet Computer executes on every replica and agrees on the result by consensus. `Nat` and `Int` are arbitrary precision, so totals never overflow — but they cost cycles. `Float` is IEEE-754 and should never hold money on-chain; use integer amounts in the smallest unit.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `mo:base/Array` | Fixed and dynamic arrays |
| `mo:base/List` | Immutable linked lists |
| `mo:base/Buffer` | Growable buffer |
| `mo:base/HashMap` | Hash map |
| `mo:base/TrieMap` | Persistent hash map |
| `mo:base/Text` | String operations |
| `mo:base/Nat / Int` | Arbitrary-precision integers |
| `mo:base/Float` | Floating point |
| `mo:base/Blob` | Binary data |
| `mo:base/Principal` | Identity principals |
| `mo:base/Time` | Timestamps and durations |
| `mo:base/Iter` | Iterator protocol |
| `mo:base/Result / Option` | Success or failure, present or absent |
| `mo:base/Debug` | Debug printing and traps |
| `mo:base/ExperimentalInternetComputer` | Low-level canister calls |
