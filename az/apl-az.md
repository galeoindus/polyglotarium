# APL — A to Z (complete reference)

**एक नज़र में (हिंदी):** APL में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 20 |
| Operators and punctuation | 7 |
| Number / literal forms | 7 |
| Data types | 5 |
| Built-ins listed | 7 |
| Official reference | https://www.dyalog.com/documentation.htm |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Operator | #D4D4D4 grey / #56B6C2 cyan |

APL evaluates right to left with no operator precedence, and works on whole arrays. Symbols need an input method or a special keyboard.

---

## Part 1 — Keywords, A to Z

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `\u2374` | Operator | Shape of an array, or reshape | #D4D4D4 grey / #56B6C2 cyan |
| `\u2373` | Operator | Generate indices | #D4D4D4 grey / #56B6C2 cyan |
| `\u220a` | Operator | Membership test | #D4D4D4 grey / #56B6C2 cyan |
| `\u2191` | Operator | Take or mix | #D4D4D4 grey / #56B6C2 cyan |
| `\u2193` | Operator | Drop or split | #D4D4D4 grey / #56B6C2 cyan |
| `\u2308` | Operator | Ceiling | #D4D4D4 grey / #56B6C2 cyan |
| `\u230a` | Operator | Floor | #D4D4D4 grey / #56B6C2 cyan |
| `\u2260` | Operator | Not equal | #D4D4D4 grey / #56B6C2 cyan |
| `\u2264` | Operator | Less than or equal | #D4D4D4 grey / #56B6C2 cyan |
| `\u2265` | Operator | Greater than or equal | #D4D4D4 grey / #56B6C2 cyan |
| `\u2223` | Operator | Absolute value or remainder | #D4D4D4 grey / #56B6C2 cyan |
| `\u00d7` | Operator | Multiply or sign | #D4D4D4 grey / #56B6C2 cyan |
| `\u00f7` | Operator | Divide or reciprocal | #D4D4D4 grey / #56B6C2 cyan |
| `\u2218.` | Operator | Inner product | #D4D4D4 grey / #56B6C2 cyan |
| `\u2218` | Operator | Outer product | #D4D4D4 grey / #56B6C2 cyan |
| `\u2372` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `\u233d` | Operator | Reverse or rotate | #D4D4D4 grey / #56B6C2 cyan |
| `\u2349` | Operator | Transpose | #D4D4D4 grey / #56B6C2 cyan |
| `\u2190` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `\u2355` | Operator | Comment symbol | #D4D4D4 grey / #56B6C2 cyan |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `/` | Operator | Reduce, as in +/ for sum | #D4D4D4 grey / #56B6C2 cyan |
| `\\` | Operator | Scan, running totals | #D4D4D4 grey / #56B6C2 cyan |
| `\u00a8` | Operator | Each, apply to every element | #D4D4D4 grey / #56B6C2 cyan |
| `\u2361` | Operator | Rank operator | #D4D4D4 grey / #56B6C2 cyan |
| `\u233d` | Operator | Reverse the order | #D4D4D4 grey / #56B6C2 cyan |
| `\u22a2` | Operator | Right argument of a function | #D4D4D4 grey / #56B6C2 cyan |
| `\u22a3` | Operator | Left argument of a function | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Scalar number | #569CD6 blue / #D19A66 orange |
| `1 2 3` | Vector, written with spaces | #569CD6 blue / #D19A66 orange |
| `3 2\u2374\u23730` | Matrix via reshape | #569CD6 blue / #D19A66 orange |
| `0.18` | Floating point | #569CD6 blue / #D19A66 orange |
| `1E9` | Scientific | #569CD6 blue / #D19A66 orange |
| `'text'` | Character vector | #569CD6 blue / #D19A66 orange |
| `\u2372` | Exponentiation symbol, not a number | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `numeric array` | Numbers of any rank, complex allowed | #4EC9B0 teal / #E5C07B yellow |
| `character array` | Text vectors and matrices | #4EC9B0 teal / #E5C07B yellow |
| `nested array` | Arrays containing arrays | #4EC9B0 teal / #E5C07B yellow |
| `boxed array` | Any value inside a uniform array | #4EC9B0 teal / #E5C07B yellow |
| `namespace` | Grouping of names and functions | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `⍴` | Built-in function | Shape of an array, or reshape | #DCDCAA yellow / #61AFEF blue |
| `⍳` | Built-in function | Generate indices | #DCDCAA yellow / #61AFEF blue |
| `⍋ / ⍒` | Built-in function | Grade up and down for sorting | #DCDCAA yellow / #61AFEF blue |
| `⌈ / ⌊` | Built-in function | Ceiling and floor | #DCDCAA yellow / #61AFEF blue |
| `+/` | Built-in function | Sum of a vector | #DCDCAA yellow / #61AFEF blue |
| `⍕` | Built-in function | Format a number as text | #DCDCAA yellow / #61AFEF blue |
| `⍎` | Built-in function | Execute a character vector as code | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.apl`, `.dyalog`, `.aplf` |
| Encoding | UTF-8 for modern APL symbols |
| Comment | `\u2355` at the start of a line |
| Implementations | Dyalog APL, GNU APL, April |

## Part 7 — What the machine actually runs

APL compiles to machine code in modern interpreters, but its defining feature is that whole-array primitives are implemented as tight loops in C or assembly. That is why `+/\u23731000000` sums a million numbers faster than any hand-written loop you would write in a general-purpose language.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Primitives` | Arithmetic, comparison, structural and selection functions |
| `Indexing` | Indexing, indexing with axes, squad and reach |
| `Take / drop` | Take and drop along an axis |
| `Grade` | Grade up and down for sorting |
| `Encode / decode` | Base conversion between representations |
| `Format` | Number formatting and parsing |
| `Execute` | Execute a character vector as APL code |
| `File I/O` | Component files and native files |
| `Namespaces` | Grouping of names and functions |
| `System commands` | )load, )save, )copy, )off |
| `⎕IO / ⎕ML` | Index origin and migration level settings |
| `⎕NS` | Namespace creation |
| `⎕DQ` | Process the event queue in GUI applications |
