# Liquid — A to Z (complete reference)

**एक नज़र में (हिंदी):** Liquid में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 24 |
| Operators and punctuation | 9 |
| Number / literal forms | 6 |
| Data types | 0 |
| Built-ins listed | 0 |
| Official reference | https://shopify.github.io/liquid/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Liquid is a safe template language: no arbitrary code, only tags and filters. It powers Shopify themes and Jekyll.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `assign` | Keyword | Create a variable | #569CD6 blue / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `blank` | Literal / constant | Empty or whitespace only | #569CD6 blue / #D19A66 orange |
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `capture` | Keyword | Capture output into a variable | #569CD6 blue / #C678DD purple |
| `case` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `comment` | Keyword | Ignored block | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |
| `cycle` | Keyword | Rotate through values | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `echo` | Keyword | Output a value | #569CD6 blue / #C678DD purple |
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `elsif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `empty` | Literal / constant | Empty string or collection | #569CD6 blue / #D19A66 orange |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop over a collection | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `include` | Keyword | Insert another template | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `liquid` | Keyword | Multi-line tag block | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `raw` | Keyword | Output without processing | #569CD6 blue / #C678DD purple |
| `render` | Keyword | Render a snippet with its own scope | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `tablerow` | Keyword | Generate table rows | #569CD6 blue / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unless` | Control keyword | Negated conditional | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Case branch | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `contains` | Operator | Substring or membership test | #D4D4D4 grey / #56B6C2 cyan |
| `\| ` | Operator | Filter pipeline | #D4D4D4 grey / #56B6C2 cyan |
| `: ` | Operator | Filter argument | #D4D4D4 grey / #56B6C2 cyan |
| `. ` | Operator | Property access | #D4D4D4 grey / #56B6C2 cyan |
| `[ ]` | Operator | Index access | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `1000.50` | Float with decimals | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `'text'` | String, single quotes | #569CD6 blue / #D19A66 orange |
| `money` | Shopify filter for currency, use it | #569CD6 blue / #D19A66 orange |

## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.liquid`, `.md` with front matter |
| Encoding | UTF-8 |
| Comment | `{% comment %} ... {% endcomment %}` |
| Output | `{{ }}` prints, `{% %}` runs logic |
| Runtime | Shopify, Jekyll, many Ruby and Node hosts |

## Part 7 — What the machine actually runs

Liquid is interpreted on the server to produce HTML; there is no compilation and no arithmetic beyond basic filters. Numbers are host-language numbers, so currency should go through the `money` filter rather than `| times: 1.18`, which reintroduces floating-point drift into prices.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Tags` | assign, capture, if, unless, case, for, cycle |
| `Filters — string` | append, prepend, upcase, downcase, capitalize, strip, split, truncate |
| `Filters — number` | plus, minus, times, divided_by, modulo, round, ceil, floor, abs |
| `Filters — array` | join, first, last, map, sort, uniq, where, size |
| `Filters — date` | date: format strings |
| `Filters — money` | money, money_with_currency, money_without_trailing_zeros |
| `Objects` | shop, product, collection, cart, customer, order |
| `Whitespace control` | {%- -%} to trim surrounding whitespace |
| `Section and block tags` | Theme architecture for reusable sections |
