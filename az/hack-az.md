# Hack — A to Z (complete reference)

**एक नज़र में (हिंदी):** Hack में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 31 |
| Operators and punctuation | 13 |
| Number / literal forms | 9 |
| Data types | 12 |
| Built-ins listed | 8 |
| Official reference | https://docs.hhvm.com/hack/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Hack is a typed dialect of PHP running on HHVM. It interoperates with existing PHP and adds generics, shapes and async.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abstract` | Modifier / annotation | No implementation | #569CD6 blue / #E06C75 red |
| `async` | Modifier / annotation | Asynchronous function | #569CD6 blue / #E06C75 red |
| `await` | Control keyword | Wait for an async result | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `catch` | Control keyword | Handle an exception | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |
| `const` | Keyword | Declare a constant | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Keyword | Declare an enumeration | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `final` | Modifier / annotation | Cannot be extended | #569CD6 blue / #E06C75 red |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `foreach` | Control keyword | Iterate a collection | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `interface` | Keyword | Declare an interface | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `namespace` | Keyword | Declare a namespace | #569CD6 blue / #C678DD purple |
| `newtype` | Keyword | Opaque type alias | #569CD6 blue / #C678DD purple |
| `null` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `private` | Modifier / annotation | Visible in the class | #569CD6 blue / #E06C75 red |
| `protected` | Modifier / annotation | Visible to subclasses | #569CD6 blue / #E06C75 red |
| `public` | Modifier / annotation | Visible everywhere | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `static` | Modifier / annotation | Class-level member | #569CD6 blue / #E06C75 red |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `throw` | Control keyword | Throw an exception | #C586C0 mauve / #C678DD purple |
| `trait` | Keyword | Reusable method set | #569CD6 blue / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |
| `type` | Keyword | Type alias | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `use` | Keyword | Import a name | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Value equality | #D4D4D4 grey / #56B6C2 cyan |
| `===` | Operator | Strict equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= !==` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Lambda arrow | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Key-value pair | #D4D4D4 grey / #56B6C2 cyan |
| `?? ??=` | Operator | Null coalescing | #D4D4D4 grey / #56B6C2 cyan |
| `?.` | Operator | Nullsafe access | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Static member access | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 64-bit | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `3.14` | float, double | #569CD6 blue / #D19A66 orange |
| `0.18` | float | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `'text'` | Also a string | #569CD6 blue / #D19A66 orange |
| `vec[1, 2]` | Immutable vector | #569CD6 blue / #D19A66 orange |
| `dict['a' => 1]` | Immutable dictionary | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | 64-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `float` | Double precision | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `num` | int or float | #4EC9B0 teal / #E5C07B yellow |
| `array` | Legacy PHP array | #4EC9B0 teal / #E5C07B yellow |
| `vec` | Immutable vector | #4EC9B0 teal / #E5C07B yellow |
| `dict` | Immutable dictionary | #4EC9B0 teal / #E5C07B yellow |
| `keyset` | Immutable set | #4EC9B0 teal / #E5C07B yellow |
| `shape` | Fixed-field record | #4EC9B0 teal / #E5C07B yellow |
| `?T` | Nullable T | #4EC9B0 teal / #E5C07B yellow |
| `nonnull` | Non-null variant | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `count` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `idx` | Built-in function | Safe nested array access | #DCDCAA yellow / #61AFEF blue |
| `invariant` | Built-in function | Fail if a condition is false | #DCDCAA yellow / #61AFEF blue |
| `invariant_violation` | Built-in function | Raise an invariant error | #DCDCAA yellow / #61AFEF blue |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `json_decode` | Built-in function | JSON to value | #DCDCAA yellow / #61AFEF blue |
| `json_encode` | Built-in function | Value to JSON | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `printf` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `strlen` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.hack`, `.php` (partial mode) |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Tooling | HHVM, hh_client, Hack VS Code extension |
| Entry point | Top-level statements or a controller class |

## Part 7 — What the machine actually runs

Hack compiles to HHVM bytecode, and HHVM JIT-compiles hot code to machine code. Integers are 64-bit two's complement and overflow silently. The type checker runs as a separate server, so types are checked continuously while you edit — but they are erased at run time, which is why boundary validation is still needed.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `HH\Lib` | Vec, Dict, Keyset, Str, C, Math, Json, Regex, File |
| `HH\Lib\Vec` | Immutable vector operations |
| `HH\Lib\Dict` | Immutable dictionary operations |
| `HH\Lib\Str` | String manipulation |
| `HH\Lib\Math` | Numeric helpers |
| `HH\Lib\Json` | JSON encoding and decoding |
| `HH\Lib\Regex` | Regular expressions |
| `HH\Lib\File` | File access |
| `HH\Async` | Async functions with Awaitable |
| `HH\Shapes` | Shape types for structured arrays |
| `HH\Autoload` | Runtime type information |
| `HH\Client / HH\Server` | Request and response objects |
