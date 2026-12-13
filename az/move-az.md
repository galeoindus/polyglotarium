# Move — A to Z (complete reference)

**एक नज़र में (हिंदी):** Move में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 25 |
| Operators and punctuation | 11 |
| Number / literal forms | 7 |
| Data types | 6 |
| Built-ins listed | 8 |
| Official reference | https://move-language.github.io/move/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Move was designed for digital assets: a resource can be moved but not duplicated, so tokens cannot be double-spent by accident.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abort` | Control keyword | Abort the transaction | #C586C0 mauve / #C678DD purple |
| `acquires` | Modifier / annotation | Declares storage access | #569CD6 blue / #E06C75 red |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `borrow_global` | Built-in function | Read global storage | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `copy` | Operator | Copy a value, needs the ability | #D4D4D4 grey / #56B6C2 cyan |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `entry` | Modifier / annotation | Transaction entry point | #569CD6 blue / #E06C75 red |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `friend` | Modifier / annotation | Trusted module | #569CD6 blue / #E06C75 red |
| `fun` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Bind a value | #569CD6 blue / #C678DD purple |
| `loop` | Control keyword | Infinite loop | #C586C0 mauve / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `module` | Keyword | Declare a module | #569CD6 blue / #C678DD purple |
| `move` | Operator | Move a value | #D4D4D4 grey / #56B6C2 cyan |
| `move_to` | Built-in function | Write to global storage | #DCDCAA yellow / #61AFEF blue |
| `mut` | Modifier / annotation | Allow mutation | #569CD6 blue / #E06C75 red |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `native` | Modifier / annotation | Implemented by the runtime | #569CD6 blue / #E06C75 red |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `public` | Modifier / annotation | Externally callable | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `resource` | Type / class | Struct without copy or drop | #4EC9B0 teal / #E5C07B yellow |
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `script` | Keyword | Declare a transaction script | #569CD6 blue / #C678DD purple |
| `struct` | Type / class | Define a struct, with abilities | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `use` | Keyword | Import a module | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic, aborts on overflow | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Match arm | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Module path separator | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | Borrow a reference | #D4D4D4 grey / #56B6C2 cyan |
| `&mut` | Operator | Mutable borrow | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | u64 by default | #569CD6 blue / #D19A66 orange |
| `42u8` | Explicitly sized integer | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0.18 (no)` | No floating point | #569CD6 blue / #D19A66 orange |
| `"text"` | Byte string | #569CD6 blue / #D19A66 orange |
| `b"bytes"` | Hex byte string | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `u8 / u64 / u128 / u256` | Unsigned integers | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `address` | Account address | #4EC9B0 teal / #E5C07B yellow |
| `vector` | Growable sequence | #4EC9B0 teal / #E5C07B yellow |
| `struct` | Named fields with abilities | #4EC9B0 teal / #E5C07B yellow |
| `signer` | Authority to act for an address | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abort` | Built-in function | Abort the transaction | #DCDCAA yellow / #61AFEF blue |
| `assert` | Built-in function | Fail if a condition is false | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `borrow_global` | Built-in function | Read a resource from storage | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `exists` | Built-in function | Is a resource stored here | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `move_from` | Built-in function | Remove a resource from storage | #DCDCAA yellow / #61AFEF blue |
| `move_to` | Built-in function | Write a resource to storage | #DCDCAA yellow / #61AFEF blue |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `vector::length` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |
| `vector::push_back` | Built-in function | Add to a vector | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.move` |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Tooling | Aptos CLI, Sui Move, Move Prover |
| Chains | Aptos and Sui variants |

## Part 7 — What the machine actually runs

Move compiles to Move bytecode, which the chain verifies before execution. There is no floating point at all: amounts are integers in the smallest unit. Arithmetic aborts on overflow rather than wrapping, which is a deliberate choice — a silently wrapped balance is a security bug, not a rounding error.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `std::vector` | Growable vector operations |
| `std::option` | Option type |
| `std::signer` | Transaction sender capability |
| `std::string` | UTF-8 string |
| `std::ascii` | ASCII string |
| `std::fixed_point32` | Fixed-point arithmetic |
| `std::error` | Abort codes |
| `std::hash` | Hashing for table keys |
| `std::compare` | Comparison helpers |
| `aptos_std / sui::transfer` | Chain-specific asset transfer |
| `aptos_framework::coin` | Token standards on Aptos |
| `sui::object / sui::tx_context` | Object model on Sui |
