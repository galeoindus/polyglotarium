# Ballerina — A to Z (complete reference)

**एक नज़र में (हिंदी):** Ballerina में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 10 |
| Number / literal forms | 8 |
| Data types | 11 |
| Built-ins listed | 8 |
| Official reference | https://ballerina.io/learn/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Ballerina is built for integration: network clients, services and JSON/XML types are part of the language.

---

## Part 1 — Keywords, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `check` | Control keyword | Propagate an error | #C586C0 mauve / #C678DD purple |
| `const` | Keyword | Compile-time constant | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `error` | Type / class | Failure value | #4EC9B0 teal / #E5C07B yellow |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `final` | Modifier / annotation | Assignable once | #569CD6 blue / #E06C75 red |
| `foreach` | Control keyword | Iterate a collection | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load a module | #569CD6 blue / #C678DD purple |
| `isolated` | Modifier / annotation | Safe for concurrent access | #569CD6 blue / #E06C75 red |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Control keyword | Pattern-based branch | #C586C0 mauve / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `panic` | Control keyword | Abort with an error | #C586C0 mauve / #C678DD purple |
| `public` | Modifier / annotation | Exported symbol | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `record` | Type / class | Structural data type | #4EC9B0 teal / #E5C07B yellow |
| `remote` | Modifier / annotation | Client remote method | #569CD6 blue / #E06C75 red |
| `resource` | Keyword | HTTP resource method | #569CD6 blue / #C678DD purple |
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `service` | Keyword | Declare a network service | #569CD6 blue / #C678DD purple |
| `stream` | Type / class | Asynchronous event sequence | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `table` | Type / class | Keyed collection | #4EC9B0 teal / #E5C07B yellow |
| `transaction` | Keyword | Distributed transaction block | #569CD6 blue / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Inferred variable | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |
| `worker` | Keyword | Concurrent execution unit | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `===` | Operator | Reference equality | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `?:` | Operator | Ternary | #D4D4D4 grey / #56B6C2 cyan |
| `?.` | Operator | Optional field access | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Lambda arrow | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Union type | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 64-bit | #569CD6 blue / #D19A66 orange |
| `42d` | decimal, exact | #569CD6 blue / #D19A66 orange |
| `42f` | float, 32-bit | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | float by default | #569CD6 blue / #D19A66 orange |
| `0.18d` | Exact decimal, use for money | #569CD6 blue / #D19A66 orange |
| `"text"` | String, UTF-8 | #569CD6 blue / #D19A66 orange |
| `()` | Nil tuple | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | 64-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `float` | 64-bit IEEE-754 | #4EC9B0 teal / #E5C07B yellow |
| `decimal` | Exact decimal, use for money | #4EC9B0 teal / #E5C07B yellow |
| `boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `string` | UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `byte` | Unsigned 8-bit | #4EC9B0 teal / #E5C07B yellow |
| `json` | Arbitrary JSON value | #4EC9B0 teal / #E5C07B yellow |
| `xml` | XML value | #4EC9B0 teal / #E5C07B yellow |
| `record` | Structural type | #4EC9B0 teal / #E5C07B yellow |
| `map<T>` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `error` | Failure with detail | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `decimal:fromString` | Built-in function | Text to exact decimal | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `float:fromString` | Built-in function | Text to float | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `int:fromString` | Built-in function | Text to integer | #DCDCAA yellow / #61AFEF blue |
| `io:println` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |
| `io:readln` | Built-in function | Read a line of input | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lang.string:trim` | Built-in function | Remove surrounding spaces | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `string:join` | Built-in function | Join a list into text | #DCDCAA yellow / #61AFEF blue |
| `string:length` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.bal` |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Build | bal build, bal run |
| Entry point | `public function main()` or a service |

## Part 7 — What the machine actually runs

Ballerina compiles to JVM bytecode, and the tooling can also generate a sequence diagram from the code. `decimal` is exact, `float` is IEEE-754, and `int` is 64-bit two's complement — so the type you pick decides whether money arithmetic is safe.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `ballerina/io` | println, readln, file read and write |
| `ballerina/http` | HTTP client, service and listener |
| `ballerina/grpc` | gRPC client and service |
| `ballerina/graphql` | GraphQL service and client |
| `ballerina/kafka` | Kafka producer and consumer |
| `ballerina/sql` | Database access |
| `ballerina/jdbc / mysql / postgresql` | Database drivers |
| `ballerina/json / xml / data` | Data types and conversion |
| `ballerina/log` | Structured logging |
| `ballerina/time` | Dates, times and durations |
| `ballerina/crypto` | Hashing and encryption |
| `ballerina/regex` | Regular expressions |
| `ballerina/task / cache / observe` | Scheduling, caching and observability |
| `ballerina/test` | Test framework |
| `ballerina/lang.*` | Built-in language library modules |
