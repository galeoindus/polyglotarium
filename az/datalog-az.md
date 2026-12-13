# Datalog — A to Z (complete reference)

**एक नज़र में (हिंदी):** Datalog में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 17 |
| Operators and punctuation | 6 |
| Number / literal forms | 5 |
| Data types | 5 |
| Built-ins listed | 5 |
| Official reference | https://souffle-lang.github.io/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Datalog is a restricted logic language: rules over relations, evaluated to a fixed point, so evaluation always terminates.

---

## Part 1 — Keywords, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `count :` | Built-in function | Aggregate count | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Never true | #569CD6 blue / #D19A66 orange |
| `float` | Type / class | Floating-point type | #4EC9B0 teal / #E5C07B yellow |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `input` | Keyword | Load a relation from outside, Souffle | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `max :` | Built-in function | Aggregate maximum | #DCDCAA yellow / #61AFEF blue |
| `min :` | Built-in function | Aggregate minimum | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `not` | Control keyword | Negation as failure | #C586C0 mauve / #C678DD purple |
| `number` | Type / class | Integer type | #4EC9B0 teal / #E5C07B yellow |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `output` | Keyword | Export a relation, Souffle | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `printsize` | Keyword | Print relation size, Souffle | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sum :` | Built-in function | Aggregate sum | #DCDCAA yellow / #61AFEF blue |
| `symbol` | Type / class | String type | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Always true | #569CD6 blue / #D19A66 orange |
| `type` | Keyword | Declare a type, Souffle | #569CD6 blue / #C678DD purple |

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `:-` | Operator | Rule: head if body | #D4D4D4 grey / #56B6C2 cyan |
| `,` | Operator | Conjunction of body literals | #D4D4D4 grey / #56B6C2 cyan |
| `;` | Operator | Disjunction in some dialects | #D4D4D4 grey / #56B6C2 cyan |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `:-` | Operator | Rule definition | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality constraint | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Arithmetic comparison | #D4D4D4 grey / #56B6C2 cyan |
| `+ - * /` | Operator | Arithmetic in constraints | #D4D4D4 grey / #56B6C2 cyan |
| `_` | Operator | Anonymous variable | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `"text"` | Symbol, a string | #569CD6 blue / #D19A66 orange |
| `(empty)` | Uninitialised variable, unifies with anything | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `number` | Integer values | #4EC9B0 teal / #E5C07B yellow |
| `symbol` | String values | #4EC9B0 teal / #E5C07B yellow |
| `float` | Floating-point values | #4EC9B0 teal / #E5C07B yellow |
| `unsigned` | Non-negative integers in Souffle | #4EC9B0 teal / #E5C07B yellow |
| `relation` | A set of tuples, the only structure | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `count` | Built-in function | Aggregate the number of matches | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `input` | Built-in function | Load a relation from outside | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `min / max` | Built-in function | Aggregate smallest and largest | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `output` | Built-in function | Export a relation | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sum` | Built-in function | Aggregate a numeric total | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.dl`, `.souffle` |
| Encoding | UTF-8 |
| Comment | `//`, `%` depending on dialect |
| Use | Program analysis, network policy, graph queries |

## Part 7 — What the machine actually runs

Datalog has no machine-code story of its own: the engine repeatedly applies rules until no new facts appear, then answers queries from the resulting relations. Souffle compiles that to C++ for speed. There is no floating-point arithmetic unless you declare it, which is why policy code written in Datalog behaves predictably.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Relations` | Declared input and output relations |
| `Rules` | Head :- body with conjunction and negation |
| `Aggregates` | count, sum, min, max over a subgoal |
| `Components` | Souffle .decl, .input, .output, .printsize |
| `Types` | number, symbol, float, unsigned, and records |
| `Preprocessor` | #include and .pragma for Souffle |
