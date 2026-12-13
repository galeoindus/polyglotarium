# GraphQL — A to Z (complete reference)

**एक नज़र में (हिंदी):** GraphQL में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 18 |
| Operators and punctuation | 9 |
| Number / literal forms | 8 |
| Data types | 10 |
| Built-ins listed | 5 |
| Official reference | https://spec.graphql.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

GraphQL is a typed query language for APIs: the client asks for exactly the fields it needs and the server validates against a schema.

---

## Part 1 — Keywords, A to Z

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `directive` | Keyword | Declare a directive | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `enum` | Keyword | Named set of values | #569CD6 blue / #C678DD purple |
| `extend` | Keyword | Add to an existing type | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `fragment` | Keyword | Reusable field selection | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `implements` | Keyword | Type implements an interface | #569CD6 blue / #C678DD purple |
| `input` | Keyword | Input object type | #569CD6 blue / #C678DD purple |
| `interface` | Keyword | Shared field contract | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `mutation` | Keyword | Write operation | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `null` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `on` | Keyword | Type condition for a fragment | #569CD6 blue / #C678DD purple |

### Q

| Word | Category | What it does | Colour |
|---|---|---|---|
| `query` | Keyword | Read operation | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `scalar` | Keyword | Custom primitive | #569CD6 blue / #C678DD purple |
| `schema` | Keyword | Declare the API schema | #569CD6 blue / #C678DD purple |
| `subscription` | Keyword | Streaming operation | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `type` | Keyword | Object type | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `union` | Keyword | One of several types | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `!` | Operator | Non-null type modifier | #D4D4D4 grey / #56B6C2 cyan |
| `[ ]` | Operator | List type modifier | #D4D4D4 grey / #56B6C2 cyan |
| `$` | Operator | Variable reference | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Default value | #D4D4D4 grey / #56B6C2 cyan |
| `: ` | Operator | Field alias or argument type | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Operator | Directive application | #D4D4D4 grey / #56B6C2 cyan |
| `{ }` | Operator | Selection set | #D4D4D4 grey / #56B6C2 cyan |
| `...` | Operator | Fragment spread or inline fragment | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Union of types | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Int, signed 32-bit | #569CD6 blue / #D19A66 orange |
| `42.5` | Float, double precision | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `"""text"""` | Block string | #569CD6 blue / #D19A66 orange |
| `true/false` | Boolean | #569CD6 blue / #D19A66 orange |
| `null` | No value | #569CD6 blue / #D19A66 orange |
| `[1, 2]` | List value | #569CD6 blue / #D19A66 orange |
| `{a: 1}` | Input object | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Int` | Signed 32-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `Float` | Double-precision number | #4EC9B0 teal / #E5C07B yellow |
| `String` | UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `Boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `ID` | Unique identifier, serialised as a string | #4EC9B0 teal / #E5C07B yellow |
| `List` | Ordered sequence of a type | #4EC9B0 teal / #E5C07B yellow |
| `Object` | Named fields | #4EC9B0 teal / #E5C07B yellow |
| `Enum` | One of a fixed set | #4EC9B0 teal / #E5C07B yellow |
| `Input` | Object used as an argument | #4EC9B0 teal / #E5C07B yellow |
| `Interface / Union` | Shared or alternative types | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `include` | Built-in function | Directive to include a field conditionally | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `__schema` | Built-in function | Introspect the whole schema | #DCDCAA yellow / #61AFEF blue |
| `skip` | Built-in function | Directive to omit a field | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `__type` | Built-in function | Introspect one type | #DCDCAA yellow / #61AFEF blue |
| `__typename` | Built-in function | Name of the concrete type | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.graphql`, `.gql` |
| Encoding | UTF-8 |
| Comment | `#` |
| Transport | Usually HTTP POST with a JSON body |
| Introspection | The schema describes itself at run time |

## Part 7 — What the machine actually runs

GraphQL is not compiled to machine code: the server parses the document, validates it against the schema, then resolves each field with a resolver function. `Int` is defined as a signed 32-bit integer, which is why money should be a `Float`, a `String` or a custom `Decimal` scalar — never a plain `Int` of paise beyond two billion.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Scalars` | Int, Float, String, Boolean, ID |
| `Object types` | type with fields and arguments |
| `Interfaces and unions` | Shared fields and alternative types |
| `Enums and inputs` | Enum values and input objects |
| `Directives` | @include, @skip, @deprecated, custom directives |
| `Introspection` | __schema, __type for self-description |
| `Pagination` | Relay-style connections with edges and nodes |
| `Subscriptions` | Streaming updates over WebSocket |
