# XSLT — A to Z (complete reference)

**एक नज़र में (हिंदी):** XSLT में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 21 |
| Operators and punctuation | 12 |
| Number / literal forms | 6 |
| Data types | 8 |
| Built-ins listed | 8 |
| Official reference | https://www.w3.org/TR/xslt-30/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |

XSLT transforms XML into XML, HTML or text by matching templates to nodes. It is declarative and side-effect free.

---

## Part 1 — Keywords, A to Z

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Keyword | Pattern selecting the nodes | #569CD6 blue / #C678DD purple |
| `mode` | Keyword | Template mode for different processing | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `select` | Keyword | XPath expression to evaluate | #569CD6 blue / #C678DD purple |

### X

| Word | Category | What it does | Colour |
|---|---|---|---|
| `xsl:apply-templates` | Keyword | Process child nodes | #569CD6 blue / #C678DD purple |
| `xsl:call-template` | Keyword | Call a named template | #569CD6 blue / #C678DD purple |
| `xsl:choose` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `xsl:for-each` | Control keyword | Iterate a node set | #C586C0 mauve / #C678DD purple |
| `xsl:function` | Keyword | Declare a function, XSLT 2.0+ | #569CD6 blue / #C678DD purple |
| `xsl:if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `xsl:import` | Keyword | Import a stylesheet | #569CD6 blue / #C678DD purple |
| `xsl:key` | Keyword | Declare a lookup key | #569CD6 blue / #C678DD purple |
| `xsl:otherwise` | Control keyword | Choose fallback | #C586C0 mauve / #C678DD purple |
| `xsl:output` | Keyword | Set the output method | #569CD6 blue / #C678DD purple |
| `xsl:param` | Keyword | Declare a parameter | #569CD6 blue / #C678DD purple |
| `xsl:sort` | Keyword | Sort the processed nodes | #569CD6 blue / #C678DD purple |
| `xsl:stylesheet` | Keyword | Root element of a transform | #569CD6 blue / #C678DD purple |
| `xsl:template` | Keyword | Define a rule for matching nodes | #569CD6 blue / #C678DD purple |
| `xsl:transform` | Keyword | Alternative root element | #569CD6 blue / #C678DD purple |
| `xsl:value-of` | Keyword | Output the value of an expression | #569CD6 blue / #C678DD purple |
| `xsl:variable` | Keyword | Bind a variable | #569CD6 blue / #C678DD purple |
| `xsl:when` | Control keyword | Choose branch | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `/` | Operator | Child path step | #D4D4D4 grey / #56B6C2 cyan |
| `//` | Operator | Descendant path step | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Operator | Attribute step | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality in a predicate | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Union of node sets | #D4D4D4 grey / #56B6C2 cyan |
| `$` | Operator | Variable reference | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Axis separator | #D4D4D4 grey / #56B6C2 cyan |
| `[ ]` | Operator | Predicate | #D4D4D4 grey / #56B6C2 cyan |
| `*` | Operator | Wildcard or multiplication | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | xs:integer | #569CD6 blue / #D19A66 orange |
| `0.18` | xs:decimal, exact | #569CD6 blue / #D19A66 orange |
| `3.14` | xs:double | #569CD6 blue / #D19A66 orange |
| `1` | Position in a predicate | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `'text'` | String, single quotes | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `node()` | Any node in the source tree | #4EC9B0 teal / #E5C07B yellow |
| `element() / attribute()` | Typed node kinds | #4EC9B0 teal / #E5C07B yellow |
| `xs:string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `xs:integer / xs:decimal` | Exact numbers | #4EC9B0 teal / #E5C07B yellow |
| `xs:double` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `xs:date / xs:dateTime` | Dates and times | #4EC9B0 teal / #E5C07B yellow |
| `sequence` | Ordered values, may be empty | #4EC9B0 teal / #E5C07B yellow |
| `map / array` | XSLT 3.0 maps and arrays | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `count` | Built-in function | Number of nodes | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `format-number` | Built-in function | Format a number with a pattern | #DCDCAA yellow / #61AFEF blue |

### K

| Word | Category | What it does | Colour |
|---|---|---|---|
| `key` | Built-in function | Look up nodes by a declared key | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sum` | Built-in function | Total of a node set | #DCDCAA yellow / #61AFEF blue |

### X

| Word | Category | What it does | Colour |
|---|---|---|---|
| `xsl:apply-templates` | Built-in function | Process child nodes | #DCDCAA yellow / #61AFEF blue |
| `xsl:for-each` | Built-in function | Iterate a node set | #DCDCAA yellow / #61AFEF blue |
| `xsl:if / xsl:choose` | Built-in function | Conditional processing | #DCDCAA yellow / #61AFEF blue |
| `xsl:value-of` | Built-in function | Output the value of an expression | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.xsl`, `.xslt` |
| Encoding | UTF-8 |
| Comment | `<!-- -->` |
| Tooling | Saxon, xsltproc, Oxygen XML, Altova |
| Model | Template matching over an XML tree |

## Part 7 — What the machine actually runs

XSLT is compiled by the processor into an execution plan over the XML tree, and the output is serialised as XML, HTML or text. `xs:decimal` is exact and `xs:double` is IEEE-754, so price calculations should use decimal. There is no assignment and no loop counter in the imperative sense — position and recursion replace them, which is why the language feels unlike anything procedural.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `XSLT elements` | template, apply-templates, for-each, choose, value-of |
| `XPath functions` | count, sum, substring, contains, concat, position |
| `Sequence types` | xsl:sequence, xsl:function, xsl:accumulator |
| `Grouping` | xsl:for-each-group with group-by and group-adjacent |
| `Output control` | xsl:output, xsl:strip-space, xsl:preserve-space |
| `Keys and lookup` | xsl:key and key() for efficient joins |
| `Import and include` | xsl:import, xsl:include, xsl:apply-imports |
| `Formatting` | format-number, format-date, xsl:number |
| `Text handling` | xsl:text, xsl:analyze-string, xsl:character-map |
| `JSON (3.0)` | xsl:map, xsl:array, json-to-xml |
