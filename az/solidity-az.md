# Solidity — A to Z (complete reference)

**एक नज़र में (हिंदी):** Solidity में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 45 |
| Operators and punctuation | 12 |
| Number / literal forms | 12 |
| Data types | 12 |
| Built-ins listed | 16 |
| Official reference | https://docs.soliditylang.org/en/latest/cheatsheet.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Preprocessor / macro | #C586C0 mauve / #C678DD purple |
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Variable / register | #9CDCFE light blue / #E06C75 red |

Solidity has about **90 keywords**. Types are fixed-width because the EVM works in 256-bit words and every operation costs gas.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `address` | Type / class | 20-byte account address | #4EC9B0 teal / #E5C07B yellow |
| `assert` | Built-in function | Check an invariant | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `block.timestamp` | Variable / register | Current block time | #9CDCFE light blue / #E06C75 red |
| `bool` | Type / class | Boolean | #4EC9B0 teal / #E5C07B yellow |
| `bytes` | Type / class | Byte array | #4EC9B0 teal / #E5C07B yellow |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `calldata` | Modifier / annotation | Read-only call data | #569CD6 blue / #E06C75 red |
| `constructor` | Keyword | Runs once at deployment | #569CD6 blue / #C678DD purple |
| `contract` | Keyword | Declare a contract | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `emit` | Keyword | Emit an event | #569CD6 blue / #C678DD purple |
| `enum` | Type / class | Named set of integers | #4EC9B0 teal / #E5C07B yellow |
| `error` | Keyword | Custom revert reason | #569CD6 blue / #C678DD purple |
| `event` | Keyword | Log entry for off-chain listeners | #569CD6 blue / #C678DD purple |
| `external` | Modifier / annotation | Only callable from outside | #569CD6 blue / #E06C75 red |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `gasleft` | Built-in function | Remaining gas | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Include another source file | #569CD6 blue / #C678DD purple |
| `int` | Type / class | Signed integer | #4EC9B0 teal / #E5C07B yellow |
| `interface` | Keyword | Declare an interface | #569CD6 blue / #C678DD purple |
| `internal` | Modifier / annotation | Visible to derived contracts | #569CD6 blue / #E06C75 red |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `library` | Keyword | Reusable code without storage | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `mapping` | Type / class | Key-value store in storage | #4EC9B0 teal / #E5C07B yellow |
| `memory` | Modifier / annotation | Temporary data location | #569CD6 blue / #E06C75 red |
| `modifier` | Keyword | Reusable precondition | #569CD6 blue / #C678DD purple |
| `msg.sender` | Variable / register | Caller address | #9CDCFE light blue / #E06C75 red |
| `msg.value` | Variable / register | Ether sent with the call | #9CDCFE light blue / #E06C75 red |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `new` | Operator | Deploy a contract | #D4D4D4 grey / #56B6C2 cyan |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `payable` | Modifier / annotation | Can receive ether | #569CD6 blue / #E06C75 red |
| `pragma` | Preprocessor / macro | Compiler version or feature directive | #C586C0 mauve / #C678DD purple |
| `private` | Modifier / annotation | Not visible outside the contract | #569CD6 blue / #E06C75 red |
| `public` | Modifier / annotation | Accessible from outside | #569CD6 blue / #E06C75 red |
| `pure` | Modifier / annotation | Does not read or write state | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `require` | Built-in function | Check a condition or revert | #DCDCAA yellow / #61AFEF blue |
| `return` | Control keyword | Leave the function with a value | #C586C0 mauve / #C678DD purple |
| `returns` | Keyword | Declare return types | #569CD6 blue / #C678DD purple |
| `revert` | Control keyword | Abort and refund remaining gas | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `storage` | Modifier / annotation | Persistent data location | #569CD6 blue / #E06C75 red |
| `string` | Type / class | UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `struct` | Type / class | Group of fields | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `this` | Keyword | The current contract | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `uint` | Type / class | Unsigned integer, 256-bit by default | #4EC9B0 teal / #E5C07B yellow |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `view` | Modifier / annotation | Reads state, does not write | #569CD6 blue / #E06C75 red |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic, checked by default since 0.8 | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `== !=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Mapping or function type arrow | #D4D4D4 grey / #56B6C2 cyan |
| `-> (no)` | Operator | Not used | #D4D4D4 grey / #56B6C2 cyan |
| `?. (no)` | Operator | Not used | #D4D4D4 grey / #56B6C2 cyan |
| `: ` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | uint256 by default | #569CD6 blue / #D19A66 orange |
| `42 wei` | Smallest ether unit | #569CD6 blue / #D19A66 orange |
| `1 ether` | 10^18 wei | #569CD6 blue / #D19A66 orange |
| `1 gwei` | 10^9 wei, a gas price unit | #569CD6 blue / #D19A66 orange |
| `0xFF` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `1_000_000` | Underscore separator | #569CD6 blue / #D19A66 orange |
| `3.14 (no)` | No floating point in Solidity | #569CD6 blue / #D19A66 orange |
| `0.18 ether` | Literal with a unit | #569CD6 blue / #D19A66 orange |
| `"text"` | String literal | #569CD6 blue / #D19A66 orange |
| `hex"1F"` | Hex string literal | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |
| `address(0)` | The zero address | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `uint256 / uint8..uint248` | Unsigned integers, 256-bit default | #4EC9B0 teal / #E5C07B yellow |
| `int256 / int8..int248` | Signed integers | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `address` | 20-byte account address | #4EC9B0 teal / #E5C07B yellow |
| `address payable` | Address that can receive ether | #4EC9B0 teal / #E5C07B yellow |
| `bytes32 / bytes` | Fixed and dynamic byte arrays | #4EC9B0 teal / #E5C07B yellow |
| `string` | UTF-8 text, expensive to store | #4EC9B0 teal / #E5C07B yellow |
| `mapping(K => V)` | Storage key-value map | #4EC9B0 teal / #E5C07B yellow |
| `array / T[]` | Fixed and dynamic arrays | #4EC9B0 teal / #E5C07B yellow |
| `struct` | Grouped fields | #4EC9B0 teal / #E5C07B yellow |
| `enum` | Small named integers | #4EC9B0 teal / #E5C07B yellow |
| `function` | Function type | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abi.decode` | Built-in function | Decode return data | #DCDCAA yellow / #61AFEF blue |
| `abi.encode` | Built-in function | Encode arguments for a call | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `block.chainid` | Built-in function | Chain identifier | #DCDCAA yellow / #61AFEF blue |
| `block.number` | Built-in function | Current block number | #DCDCAA yellow / #61AFEF blue |
| `block.timestamp` | Built-in function | Current block time in seconds | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `gasleft()` | Built-in function | Remaining gas | #DCDCAA yellow / #61AFEF blue |

### K

| Word | Category | What it does | Colour |
|---|---|---|---|
| `keccak256` | Built-in function | Hash, used for ids and signatures | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `msg.data` | Built-in function | Raw calldata | #DCDCAA yellow / #61AFEF blue |
| `msg.sender` | Built-in function | Address that called the function | #DCDCAA yellow / #61AFEF blue |
| `msg.value` | Built-in function | Ether sent with the call | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `payable` | Built-in function | Mark an address or function as ether-receiving | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `require` | Built-in function | Check a condition or revert | #DCDCAA yellow / #61AFEF blue |
| `revert` | Built-in function | Abort and return the remaining gas | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `selfdestruct` | Built-in function | Send balance and delete the contract | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `tx.origin` | Built-in function | Original transaction sender, avoid for auth | #DCDCAA yellow / #61AFEF blue |
| `type(uint256).max` | Built-in function | Largest value of a type | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.sol` |
| Encoding | UTF-8 source; strings stored as UTF-8 bytes |
| Comment | `//`, `/* */`, `///` NatSpec |
| Pragma | `pragma solidity ^0.8.24;` pins the compiler range |
| Toolchain | Foundry, Hardhat, solc |
| Units | wei, gwei, ether; seconds, minutes, days |

## Part 7 — What the machine actually runs

Solidity compiles to **EVM bytecode**, which runs on a 256-bit stack machine — every integer is a 256-bit word, which is why `uint256` is the default and why `uint8` arithmetic still costs a full word. There is no floating point at all: money is integer wei, and percentages are done in basis points. Arithmetic is checked since 0.8 and reverts on overflow; before that, overflow wrapped silently and caused real losses.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Built-in functions` | require, assert, revert, keccak256, ecrecover |
| `Global objects` | msg, block, tx, address, type |
| `ABI encoding` | abi.encode, abi.decode, abi.encodePacked |
| `Address methods` | call, staticcall, delegatecall, balance, transfer |
| `Cryptography` | keccak256, sha256, ripemd160, ecrecover |
| `Units` | wei, gwei, ether, seconds, minutes, days |
| `OpenZeppelin (de facto)` | ERC20, ERC721, Ownable, ReentrancyGuard |
| `Math` | SafeMath historically; checked arithmetic since 0.8 |

## Reading tip

`memory`, `storage` and `calldata` change both cost and correctness — misreading them is a classic Solidity bug. Function visibility keywords are the second thing to check in any audit.
