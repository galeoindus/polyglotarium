# Io — A to Z (complete reference)

**एक नज़र में (हिंदी):** Io में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 24 |
| Operators and punctuation | 10 |
| Number / literal forms | 6 |
| Data types | 6 |
| Built-ins listed | 6 |
| Official reference | https://iolanguage.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |
| Variable / register | #9CDCFE light blue / #E06C75 red |

Io is a minimal prototype-based language: everything is a message send, and objects are cloned rather than instantiated.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `block` | Keyword | Define a block, a closure | #569CD6 blue / #C678DD purple |
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `clone` | Built-in function | Copy an object | #DCDCAA yellow / #61AFEF blue |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do` | Control keyword | Evaluate a block | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop over a range | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional message | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `list` | Built-in function | Create a list | #DCDCAA yellow / #61AFEF blue |
| `Lobby` | Variable / register | Global namespace object | #9CDCFE light blue / #E06C75 red |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Create a map | #DCDCAA yellow / #61AFEF blue |
| `method` | Keyword | Define a method | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Object` | Type / class | Root object | #4EC9B0 teal / #E5C07B yellow |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `println` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the method | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `self` | Keyword | Current object | #569CD6 blue / #C678DD purple |
| `slot` | Keyword | Named property of an object | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `wait` | Control keyword | Suspend a coroutine | #C586C0 mauve / #C678DD purple |
| `while` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yield` | Control keyword | Resume a coroutine | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic messages | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `:= ` | Operator | Assignment to a slot | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Update an existing slot | #D4D4D4 grey / #56B6C2 cyan |
| `.. ` | Operator | Range | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Namespace separator | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Double | #569CD6 blue / #D19A66 orange |
| `0.18` | Double | #569CD6 blue / #D19A66 orange |
| `"text"` | String, immutable | #569CD6 blue / #D19A66 orange |
| `Sequence` | String builder | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Number` | Integer or double | #4EC9B0 teal / #E5C07B yellow |
| `Sequence` | Immutable string | #4EC9B0 teal / #E5C07B yellow |
| `List` | Ordered collection | #4EC9B0 teal / #E5C07B yellow |
| `Map` | Key-value collection | #4EC9B0 teal / #E5C07B yellow |
| `Block` | Closure | #4EC9B0 teal / #E5C07B yellow |
| `Object` | Everything, by cloning | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `clone` | Built-in function | Copy an object | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `list` | Built-in function | Create a list | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Map clone` | Built-in function | Create a map | #DCDCAA yellow / #61AFEF blue |
| `method` | Built-in function | Define a method on an object | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Write a value | #DCDCAA yellow / #61AFEF blue |
| `println` | Built-in function | Write a value with a newline | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.io` |
| Encoding | UTF-8 |
| Comment | `//`, `#` |
| Runtime | Io VM, largely unmaintained |
| Model | Prototype-based, message passing |

## Part 7 — What the machine actually runs

Io runs on a small bytecode virtual machine and pioneered the idea of compiling message sends to inline caches, which later appeared in JavaScript engines. Numbers are arbitrary precision integers or doubles. Because everything is a message send, a simple arithmetic expression is several dynamic lookups — elegant, and slow compared with a native language.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Object` | Root of all objects |
| `Lobby` | Global namespace |
| `List / Map` | Collections with map, select, detect |
| `Sequence` | Mutable string builder |
| `Number` | Arithmetic and conversion methods |
| `File` | File reading and writing |
| `Directory` | Directory listing and creation |
| `Coroutine` | Lightweight cooperative tasks |
| `Socket` | Network sockets |
| `UnitTest` | Built-in testing |
