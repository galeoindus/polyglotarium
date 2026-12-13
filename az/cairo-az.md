# Cairo — A to Z (complete reference)

**एक नज़र में (हिंदी):** Cairo में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 28 |
| Operators and punctuation | 12 |
| Number / literal forms | 7 |
| Data types | 8 |
| Built-ins listed | 6 |
| Official reference | https://book.cairo-lang.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |

Cairo 1 resembles Rust and compiles to a provable instruction set for Starknet. Field elements (`felt252`) are the base type.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Array` | Type / class | Growable array | #4EC9B0 teal / #E5C07B yellow |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `constructor` | Keyword | Runs once at deployment | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Type / class | Define an enumeration | #4EC9B0 teal / #E5C07B yellow |
| `external` | Modifier / annotation | Callable from outside | #569CD6 blue / #E06C75 red |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `felt252` | Type / class | Field element, the base type | #4EC9B0 teal / #E5C07B yellow |
| `fn` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |
| `for` | Control keyword | Iterate a range | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `impl` | Keyword | Implementation block | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Bind a value | #569CD6 blue / #C678DD purple |
| `loop` | Control keyword | Infinite loop | #C586C0 mauve / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Control keyword | Pattern match | #C586C0 mauve / #C678DD purple |
| `mod` | Keyword | Declare a module | #569CD6 blue / #C678DD purple |
| `mut` | Modifier / annotation | Allow mutation | #569CD6 blue / #E06C75 red |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Option` | Type / class | Some or None | #4EC9B0 teal / #E5C07B yellow |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `pub` | Modifier / annotation | Public visibility | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Result` | Type / class | Ok or Err | #4EC9B0 teal / #E5C07B yellow |
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `storage` | Keyword | Contract storage declaration | #569CD6 blue / #C678DD purple |
| `struct` | Type / class | Define a structure | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `trait` | Keyword | Behaviour contract | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `u256` | Type / class | 256-bit unsigned integer | #4EC9B0 teal / #E5C07B yellow |
| `use` | Keyword | Bring a name into scope | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `view` | Modifier / annotation | Read-only function | #569CD6 blue / #E06C75 red |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic in the field | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Match arm or closure arrow | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Return type | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Path separator | #D4D4D4 grey / #56B6C2 cyan |
| `?.` | Operator | Error propagation in some versions | #D4D4D4 grey / #56B6C2 cyan |
| `!` | Operator | Macro marker | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | felt252 by default | #569CD6 blue / #D19A66 orange |
| `42_u256` | Explicitly typed integer | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0.18 (no)` | No floating point — use fixed-point integers | #569CD6 blue / #D19A66 orange |
| `'text'` | Short string, up to 31 bytes | #569CD6 blue / #D19A66 orange |
| `"long text"` | Byte array string | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `felt252` | Field element, the base type | #4EC9B0 teal / #E5C07B yellow |
| `u8..u256` | Bounded integers | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Growable array | #4EC9B0 teal / #E5C07B yellow |
| `Span` | Read-only view of an array | #4EC9B0 teal / #E5C07B yellow |
| `Option` | Some or None | #4EC9B0 teal / #E5C07B yellow |
| `Result` | Ok or Err | #4EC9B0 teal / #E5C07B yellow |
| `ContractAddress` | Starknet account address | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `array::append` | Built-in function | Add to an array | #DCDCAA yellow / #61AFEF blue |
| `array::len` | Built-in function | Length of an array | #DCDCAA yellow / #61AFEF blue |
| `array::new` | Built-in function | Create an empty array | #DCDCAA yellow / #61AFEF blue |
| `assert` | Built-in function | Fail if a condition is false | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `panic!` | Built-in function | Abort the transaction | #DCDCAA yellow / #61AFEF blue |
| `print!` | Built-in function | Debug output | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.cairo` |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Build | Scarb, Starknet Foundry |
| Entry point | Contract entry points or `fn main()` |

## Part 7 — What the machine actually runs

Cairo compiles to Cairo Assembly (CASM) and runs on a virtual machine whose execution can be proved with a STARK. Arithmetic happens in a prime field, not in 64-bit words, so `u256` is emulated with two field elements and there is no floating point at all — money is integer with explicit decimals.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `core` | felt252, arrays, dictionaries, option and result |
| `starknet` | Contract storage, events, external calls, execution info |
| `starknet::storage` | Storage variables and access |
| `starknet::contract` | Contract attribute and entry points |
| `integer` | u256 and bounded integer types |
| `array` | Array and Span types |
| `dict` | Dictionary type |
| `hash` | Poseidon and Pedersen hashes |
| `serde` | Serialisation for calldata and storage |
| `testing` | Test attributes and assertions |
| `traits` | Comparable, Default, Drop, Copy |
