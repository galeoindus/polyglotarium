# K — A to Z (complete reference)

**एक नज़र में (हिंदी):** K में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 18 |
| Operators and punctuation | 9 |
| Number / literal forms | 7 |
| Data types | 7 |
| Built-ins listed | 8 |
| Official reference | https://en.wikipedia.org/wiki/K_(programming_language) |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Literal / constant | #569CD6 blue / #D19A66 orange |

K is an extremely terse array language built for speed on in-memory data. Its descendant q runs kdb+ at banks.

---

## Part 1 — Keywords, A to Z

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `:` | Operator | Assignment, or return | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Global assignment | #D4D4D4 grey / #56B6C2 cyan |
| `+/` | Built-in function | Sum | #DCDCAA yellow / #61AFEF blue |
| `*/` | Built-in function | Product | #DCDCAA yellow / #61AFEF blue |
| `#` | Built-in function | Count | #DCDCAA yellow / #61AFEF blue |
| `$` | Built-in function | Format or string | #DCDCAA yellow / #61AFEF blue |
| `!` | Built-in function | Enumerate or key | #DCDCAA yellow / #61AFEF blue |
| `?` | Built-in function | Distinct or find | #DCDCAA yellow / #61AFEF blue |
| `@` | Built-in function | Index or apply | #DCDCAA yellow / #61AFEF blue |
| `.` | Built-in function | Apply or value | #DCDCAA yellow / #61AFEF blue |
| `_` | Built-in function | Drop or floor | #DCDCAA yellow / #61AFEF blue |
| `\|` | Built-in function | Reverse or max | #DCDCAA yellow / #61AFEF blue |
| `&` | Built-in function | Where or min | #DCDCAA yellow / #61AFEF blue |
| `,` | Built-in function | Join | #DCDCAA yellow / #61AFEF blue |
| `^` | Built-in function | Fill or power | #DCDCAA yellow / #61AFEF blue |
| `0N` | Literal / constant | Null integer | #569CD6 blue / #D19A66 orange |
| `0n` | Literal / constant | Null float | #569CD6 blue / #D19A66 orange |
| ``sym` | Literal / constant | Symbol constant | #569CD6 blue / #D19A66 orange |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * %` | Operator | Arithmetic, right to left | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality, elementwise | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | Not equal | #D4D4D4 grey / #56B6C2 cyan |
| `< >` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `& \|` | Operator | Min and max, also AND and OR | #D4D4D4 grey / #56B6C2 cyan |
| `'` | Operator | Each adverb | #D4D4D4 grey / #56B6C2 cyan |
| `/` | Operator | Over adverb, a fold | #D4D4D4 grey / #56B6C2 cyan |
| `\` | Operator | Scan adverb | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, 64-bit | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Float | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `0N` | Null integer | #569CD6 blue / #D19A66 orange |
| ``a`b`c` | Symbol vector | #569CD6 blue / #D19A66 orange |
| `"text"` | Character vector | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `integer` | 64-bit whole number | #4EC9B0 teal / #E5C07B yellow |
| `float` | Double-precision number | #4EC9B0 teal / #E5C07B yellow |
| `character` | One character | #4EC9B0 teal / #E5C07B yellow |
| `symbol` | Interned name, backtick prefixed | #4EC9B0 teal / #E5C07B yellow |
| `list` | Ordered vector of one type | #4EC9B0 teal / #E5C07B yellow |
| `dictionary` | Keys mapped to values | #4EC9B0 teal / #E5C07B yellow |
| `table` | Columnar dictionary of vectors | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+/` | Built-in function | Sum a list | #DCDCAA yellow / #61AFEF blue |
| `#` | Built-in function | Count items | #DCDCAA yellow / #61AFEF blue |
| `!` | Built-in function | Enumerate | #DCDCAA yellow / #61AFEF blue |
| `?` | Built-in function | Distinct values | #DCDCAA yellow / #61AFEF blue |
| `_` | Built-in function | Drop items or floor a number | #DCDCAA yellow / #61AFEF blue |
| `$` | Built-in function | Format a value as text | #DCDCAA yellow / #61AFEF blue |
| `\|` | Built-in function | Reverse | #DCDCAA yellow / #61AFEF blue |
| `,` | Built-in function | Join lists | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.k` |
| Encoding | ASCII source |
| Comment | `/` at line start |
| Runtime | kdb+ (commercial), Shakti, open-source K implementations |

## Part 7 — What the machine actually runs

K is interpreted with primitives written in C that operate on whole vectors, which is why a one-line aggregation over a billion rows finishes in milliseconds. Integers are 64-bit and floats are IEEE-754. Right-to-left evaluation and adverbs instead of loops are the two habits that make K readable to its users and unreadable to everyone else.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Verbs` | + - * % & \| < > = for arithmetic and comparison |
| `Adverbs` | ' / \ for each, over and scan |
| `Nouns` | Lists, dictionaries and tables |
| `IO` | . 0: 1: for evaluation and file access |
| `System` | \t for timing, \l for loading scripts |
| `Namespaces` | .k namespace for internal definitions |
