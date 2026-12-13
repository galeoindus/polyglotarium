# XQuery — A to Z (complete reference)

**एक नज़र में (हिंदी):** XQuery में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 25 |
| Operators and punctuation | 11 |
| Number / literal forms | 8 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://www.w3.org/TR/xquery-31/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Control keyword | #C586C0 mauve / #C678DD purple |
| Keyword | #569CD6 blue / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

XQuery queries XML and JSON: FLWOR expressions build new documents from existing ones. It is used in XML databases and publishing pipelines.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `attribute` | Keyword | Construct an attribute | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Type branch | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `declare` | Keyword | Declare a function or variable | #569CD6 blue / #C678DD purple |
| `default` | Control keyword | Fallback branch | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `element` | Keyword | Construct an element | #569CD6 blue / #C678DD purple |
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `empty-sequence` | Literal / constant | No items | #569CD6 blue / #D19A66 orange |
| `every` | Keyword | Universal quantifier | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Bind each item of a sequence | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `group by` | Keyword | Group the results | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Import a module | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Bind a value | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `namespace` | Keyword | Declare a namespace | #569CD6 blue / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `order by` | Keyword | Sort the results | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Build the output | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `satisfies` | Keyword | Condition for a quantifier | #569CD6 blue / #C678DD purple |
| `some` | Keyword | Existential quantifier | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `typeswitch` | Control keyword | Branch on the type of a value | #C586C0 mauve / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `variable` | Keyword | Declare a variable | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `where` | Control keyword | Filter | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | General comparison, value equality | #D4D4D4 grey / #56B6C2 cyan |
| `eq` | Operator | Value equality | #D4D4D4 grey / #56B6C2 cyan |
| `ne / lt / gt` | Operator | Value comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `\|\|` | Operator | String concatenation, XQuery 3.1 | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Union of node sequences | #D4D4D4 grey / #56B6C2 cyan |
| `to` | Operator | Range, as in 1 to 10 | #D4D4D4 grey / #56B6C2 cyan |
| `:= ` | Operator | Assignment in a declaration | #D4D4D4 grey / #56B6C2 cyan |
| `! ` | Operator | Simple map operator | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Arrow operator | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | xs:integer | #569CD6 blue / #D19A66 orange |
| `42.5` | xs:decimal, exact | #569CD6 blue / #D19A66 orange |
| `3.14e0` | xs:double | #569CD6 blue / #D19A66 orange |
| `0.18` | xs:decimal | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `<a>text</a>` | Direct element constructor | #569CD6 blue / #D19A66 orange |
| `@attr` | Attribute reference | #569CD6 blue / #D19A66 orange |
| `()` | Empty sequence | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `xs:integer` | Whole number | #4EC9B0 teal / #E5C07B yellow |
| `xs:decimal` | Exact decimal | #4EC9B0 teal / #E5C07B yellow |
| `xs:double / xs:float` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `xs:string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `xs:boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `xs:date / xs:dateTime` | Dates and times | #4EC9B0 teal / #E5C07B yellow |
| `node()` | Any XML node | #4EC9B0 teal / #E5C07B yellow |
| `element() / attribute()` | Typed node kinds | #4EC9B0 teal / #E5C07B yellow |
| `sequence` | Ordered collection, may be empty | #4EC9B0 teal / #E5C07B yellow |
| `map / array` | XQuery 3.1 maps and arrays | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `concat` | Built-in function | Join strings | #DCDCAA yellow / #61AFEF blue |
| `contains` | Built-in function | Substring test | #DCDCAA yellow / #61AFEF blue |
| `count` | Built-in function | Number of items | #DCDCAA yellow / #61AFEF blue |
| `current-dateTime` | Built-in function | Current date and time | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `distinct-values` | Built-in function | Unique values | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `string-join` | Built-in function | Join a sequence into text | #DCDCAA yellow / #61AFEF blue |
| `substring` | Built-in function | Part of a string | #DCDCAA yellow / #61AFEF blue |
| `sum / avg` | Built-in function | Total and mean | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.xq`, `.xqy`, `.xquery` |
| Encoding | UTF-8 |
| Comment | `(: :)` nested |
| Tooling | BaseX, Saxon, MarkLogic, eXist-db |
| Model | Sequences of items, no nulls |

## Part 7 — What the machine actually runs

XQuery is interpreted or compiled to bytecode by the processor, and the data model is a sequence of items rather than rows or objects — there is no null, only the empty sequence. `xs:decimal` is exact, so money is safe; `xs:double` is IEEE-754 and is not. Because the language is typed optionally, schema-aware processors can catch type errors before evaluation.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `FLWOR` | for, let, where, order by, group by, return |
| `Sequence functions` | count, sum, avg, min, max, distinct-values |
| `String functions` | concat, string-join, substring, contains, replace |
| `Node functions` | name, local-name, data, root, path |
| `Aggregation` | sum, avg, min, max over sequences |
| `Date and time` | current-date, current-dateTime, format-date |
| `Regular expressions` | matches, replace, tokenize, analyze-string |
| `Types` | instance of, cast as, castable as, treat as |
| `Higher-order` | function-lookup, fold-left, for-each, filter |
| `JSON (3.1)` | parse-json, json-to-xml, xml-to-json |
| `Full-text` | contains text with the full-text extension |
