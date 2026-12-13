# J — A to Z (complete reference)

**एक नज़र में (हिंदी):** J में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 26 |
| Operators and punctuation | 9 |
| Number / literal forms | 8 |
| Data types | 6 |
| Built-ins listed | 9 |
| Official reference | https://www.jsoftware.com/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

J is APL's ASCII descendant: array operations written as short, right-to-left expressions.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `A.` | Built-in function | Anagram index | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `e.` | Built-in function | Membership | #DCDCAA yellow / #61AFEF blue |
| `E.` | Built-in function | Find a substring | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `i.` | Built-in function | Integers from zero | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `o.` | Built-in function | Pi times, or circle functions | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `p.` | Built-in function | Polynomial | #DCDCAA yellow / #61AFEF blue |

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `=.` | Operator | Local assignment | #D4D4D4 grey / #56B6C2 cyan |
| `=:` | Operator | Global assignment | #D4D4D4 grey / #56B6C2 cyan |
| `+/` | Built-in function | Sum of a list | #DCDCAA yellow / #61AFEF blue |
| `*/` | Built-in function | Product of a list | #DCDCAA yellow / #61AFEF blue |
| `+/ % #` | Built-in function | Mean, the classic J idiom | #DCDCAA yellow / #61AFEF blue |
| `#` | Built-in function | Length or shape count | #DCDCAA yellow / #61AFEF blue |
| `$` | Built-in function | Shape of an array, or reshape | #DCDCAA yellow / #61AFEF blue |
| `\|.` | Built-in function | Reverse or rotate | #DCDCAA yellow / #61AFEF blue |
| `\|:` | Built-in function | Transpose | #DCDCAA yellow / #61AFEF blue |
| `{` | Built-in function | Index or select | #DCDCAA yellow / #61AFEF blue |
| `}` | Built-in function | Amend an array | #DCDCAA yellow / #61AFEF blue |
| `,` | Built-in function | Append or ravel | #DCDCAA yellow / #61AFEF blue |
| `~.` | Built-in function | Unique values | #DCDCAA yellow / #61AFEF blue |
| `~:` | Built-in function | Not equal, or nub sieve | #DCDCAA yellow / #61AFEF blue |
| `>` | Built-in function | Greater than, or open a box | #DCDCAA yellow / #61AFEF blue |
| `<` | Built-in function | Less than, or box a value | #DCDCAA yellow / #61AFEF blue |
| `^` | Built-in function | Power or exponential | #DCDCAA yellow / #61AFEF blue |
| `%` | Built-in function | Divide or reciprocal | #DCDCAA yellow / #61AFEF blue |
| `-` | Built-in function | Negate or subtract | #DCDCAA yellow / #61AFEF blue |
| `!` | Built-in function | Factorial or out of | #DCDCAA yellow / #61AFEF blue |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * %` | Operator | Arithmetic verbs | #D4D4D4 grey / #56B6C2 cyan |
| `= ~: < >` | Operator | Comparison verbs | #D4D4D4 grey / #56B6C2 cyan |
| `& &.` | Operator | Compose and bond | #D4D4D4 grey / #56B6C2 cyan |
| `@ @:` | Operator | Atop and compose | #D4D4D4 grey / #56B6C2 cyan |
| `/` | Operator | Insert, a reduction adverb | #D4D4D4 grey / #56B6C2 cyan |
| `\\` | Operator | Prefix, a scan adverb | #D4D4D4 grey / #56B6C2 cyan |
| `"` | Operator | Rank conjunction | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Explicit definition marker | #D4D4D4 grey / #56B6C2 cyan |
| `( )` | Operator | Grouping, evaluation is right to left | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer | #569CD6 blue / #D19A66 orange |
| `1 2 3` | Vector written with spaces | #569CD6 blue / #D19A66 orange |
| `3 2 $ i. 6` | Matrix via reshape | #569CD6 blue / #D19A66 orange |
| `0.18` | Floating point | #569CD6 blue / #D19A66 orange |
| `1e9` | Scientific | #569CD6 blue / #D19A66 orange |
| `_42` | Negative number, underscore not minus | #569CD6 blue / #D19A66 orange |
| `'text'` | Character vector | #569CD6 blue / #D19A66 orange |
| `a. ` | Alphabet, all byte values | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `noun` | Array of any rank | #4EC9B0 teal / #E5C07B yellow |
| `verb` | Function on arrays | #4EC9B0 teal / #E5C07B yellow |
| `adverb` | Modifier of a verb | #4EC9B0 teal / #E5C07B yellow |
| `conjunction` | Combines two verbs | #4EC9B0 teal / #E5C07B yellow |
| `box` | Array holding any value | #4EC9B0 teal / #E5C07B yellow |
| `character` | Text as a character array | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `i.` | Built-in function | Integers from zero | #DCDCAA yellow / #61AFEF blue |

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+/` | Built-in function | Sum a list | #DCDCAA yellow / #61AFEF blue |
| `*/` | Built-in function | Product of a list | #DCDCAA yellow / #61AFEF blue |
| `+/ % #` | Built-in function | Mean, the classic idiom | #DCDCAA yellow / #61AFEF blue |
| `#` | Built-in function | Count items or shape | #DCDCAA yellow / #61AFEF blue |
| `\|.` | Built-in function | Reverse | #DCDCAA yellow / #61AFEF blue |
| `~.` | Built-in function | Unique values | #DCDCAA yellow / #61AFEF blue |
| `{` | Built-in function | Index or select | #DCDCAA yellow / #61AFEF blue |
| `;` | Built-in function | Link boxed values | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.ijs` |
| Encoding | ASCII source, UTF-8 for output |
| Comment | `NB.` |
| Runtime | J interpreter with a Qt IDE |
| Evaluation | Right to left, no precedence |

## Part 7 — What the machine actually runs

J is interpreted and vectorised: primitives are implemented in C and operate on whole arrays, so `+/` over ten million numbers runs at memory speed. Numbers are machine integers or IEEE-754 doubles, with extended precision available. Evaluation is right to left, so `2 * 3 + 4` is 14, not 10 — the single biggest adjustment for newcomers.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Primitives` | + - * % ^ $ # ~ \| . : for arithmetic and structure |
| `Verbs` | Monadic and dyadic functions applied to arrays |
| `Adverbs` | / \ ~ for insert, prefix and reflex |
| `Conjunctions` | " @ & for rank, atop and bond |
| `Nouns` | Arrays of any rank, boxed and unboxed |
| `Scripts` | .ijs files with definitions and execution |
| `Libraries` | stdlib.ijs with utility verbs |
| `Foreigns` | 15!: and 1!: for file and system access |
