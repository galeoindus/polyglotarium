# Wolfram Language — A to Z (complete reference)

**एक नज़र में (हिंदी):** Wolfram Language में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 26 |
| Operators and punctuation | 16 |
| Number / literal forms | 9 |
| Data types | 10 |
| Built-ins listed | 9 |
| Official reference | https://reference.wolfram.com/language/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Literal / constant | #569CD6 blue / #D19A66 orange |

The Wolfram Language treats everything as a symbolic expression rewritten by rules. It has the largest built-in knowledge base of any language.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Apply` | Built-in function | Replace the head of an expression | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Block` | Keyword | Dynamic scoping of variables | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Do` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `False` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `For` | Control keyword | C-style loop | #C586C0 mauve / #C678DD purple |
| `Function` | Keyword | Anonymous function, or # & | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `If` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Map` | Built-in function | Apply a function to each element | #DCDCAA yellow / #61AFEF blue |
| `Mean` | Built-in function | Average of a list | #DCDCAA yellow / #61AFEF blue |
| `Module` | Keyword | Localise variables in a block | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Null` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Pattern` | Operator | Pattern name, `_` | #D4D4D4 grey / #56B6C2 cyan |
| `Print` | Built-in function | Write output | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Rule` | Operator | Replacement rule, `->` | #D4D4D4 grey / #56B6C2 cyan |
| `RuleDelayed` | Operator | Delayed replacement, `:>` | #D4D4D4 grey / #56B6C2 cyan |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Select` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |
| `Set` | Operator | Assign a value | #D4D4D4 grey / #56B6C2 cyan |
| `SetDelayed` | Operator | Assign with delayed evaluation | #D4D4D4 grey / #56B6C2 cyan |
| `Sort` | Built-in function | Order a list | #DCDCAA yellow / #61AFEF blue |
| `Switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Table` | Built-in function | Build a list by iterating | #DCDCAA yellow / #61AFEF blue |
| `Total` | Built-in function | Sum a list | #DCDCAA yellow / #61AFEF blue |
| `True` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Which` | Control keyword | First true condition | #C586C0 mauve / #C678DD purple |
| `While` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |
| `With` | Keyword | Substitute values into an expression | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic, exact for rationals and integers | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Power | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality, symbolic | #D4D4D4 grey / #56B6C2 cyan |
| `= ` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Rule | #D4D4D4 grey / #56B6C2 cyan |
| `:>` | Operator | Delayed rule | #D4D4D4 grey / #56B6C2 cyan |
| `/.` | Operator | Replace all | #D4D4D4 grey / #56B6C2 cyan |
| `/;` | Operator | Condition on a pattern | #D4D4D4 grey / #56B6C2 cyan |
| `_` | Operator | Blank pattern, any expression | #D4D4D4 grey / #56B6C2 cyan |
| `__` | Operator | Sequence of one or more | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Operator | Apply a function, prefix form | #D4D4D4 grey / #56B6C2 cyan |
| `//` | Operator | Apply a function, postfix form | #D4D4D4 grey / #56B6C2 cyan |
| `/@` | Operator | Map | #D4D4D4 grey / #56B6C2 cyan |
| `@@` | Operator | Apply | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | End of a pure function | #D4D4D4 grey / #56B6C2 cyan |
| `#` | Operator | Slot in a pure function | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `1/3` | Exact rational | #569CD6 blue / #D19A66 orange |
| `3.14` | Real, arbitrary precision by default | #569CD6 blue / #D19A66 orange |
| `0.18` | Real | #569CD6 blue / #D19A66 orange |
| `1.5``20` | Real with 20 digits of precision | #569CD6 blue / #D19A66 orange |
| `42.5` | Machine-precision real | #569CD6 blue / #D19A66 orange |
| `Pi` | Exact constant, not 3.14159 | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `{1, 2, 3}` | List, the fundamental structure | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Integer` | Arbitrary-precision integer | #4EC9B0 teal / #E5C07B yellow |
| `Real` | Arbitrary-precision real | #4EC9B0 teal / #E5C07B yellow |
| `Rational` | Exact fraction | #4EC9B0 teal / #E5C07B yellow |
| `Complex` | Complex number | #4EC9B0 teal / #E5C07B yellow |
| `Symbol` | Named expression | #4EC9B0 teal / #E5C07B yellow |
| `String` | Text | #4EC9B0 teal / #E5C07B yellow |
| `List` | The fundamental structure | #4EC9B0 teal / #E5C07B yellow |
| `Association` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `Rule` | Pattern replacement | #4EC9B0 teal / #E5C07B yellow |
| `Image / Graphics` | Visual expressions | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Length` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Map` | Built-in function | Apply a function to each element | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `N` | Built-in function | Convert to a numeric approximation | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Print` | Built-in function | Write output | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Select` | Built-in function | Filter a list | #DCDCAA yellow / #61AFEF blue |
| `Sort` | Built-in function | Order a list | #DCDCAA yellow / #61AFEF blue |
| `StringJoin` | Built-in function | Join text | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Table` | Built-in function | Build a list by iterating | #DCDCAA yellow / #61AFEF blue |
| `Total` | Built-in function | Sum a list | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.wl`, `.nb` notebook, `.wls` script |
| Encoding | UTF-8 |
| Comment | `(* *)` nested |
| Tooling | Mathematica, Wolfram Engine, wolframscript |
| Model | Term rewriting over symbolic expressions |

## Part 7 — What the machine actually runs

The Wolfram Language is interpreted and compiles hot numeric code to machine code internally. Numbers are exact by default: `1/3` stays a rational and `0.18` is a real with arbitrary precision, so money arithmetic is exact unless you force machine precision. That is genuinely unusual, and the reason financial models written in it reconcile.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `List functions` | Table, Map, Select, Sort, Total, Tally, GatherBy |
| `Association` | Association, Lookup, KeyValueMap |
| `String functions` | StringSplit, StringJoin, StringReplace, StringCases |
| `Math` | Solve, NSolve, Integrate, D, Sum, Product, N |
| `Linear algebra` | Dot, Inverse, Eigenvalues, LinearSolve |
| `Statistics` | Mean, Median, StandardDeviation, LinearModelFit |
| `Plotting` | Plot, ListPlot, Plot3D, Histogram, Manipulate |
| `Import and export` | Import, Export, CloudImport |
| `Pattern matching` | Cases, ReplaceAll, Position, MatchQ |
| `Functional` | Apply, Fold, Nest, Composition, Through |
| `Date and time` | DateObject, DateDifference, Now |
| `Graphics` | Graphics, Graphics3D, Image, ImageResize |
| `Notebook` | Dynamic, Manipulate, NotebookWrite |
| `Parallel` | ParallelMap, ParallelTable, ParallelSubmit |
