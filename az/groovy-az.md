# Groovy — A to Z (complete reference)

**एक नज़र में (हिंदी):** Groovy में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 13 |
| Number / literal forms | 9 |
| Data types | 8 |
| Built-ins listed | 8 |
| Official reference | https://groovy-lang.org/documentation.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Groovy is a dynamic JVM language that reads like concise Java. It is the language of Gradle, Jenkins and Spock.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `catch` | Control keyword | Handle an exception | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `def` | Keyword | Declare with inferred or dynamic type | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Keyword | Enumeration | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `finally` | Control keyword | Always-run block | #C586C0 mauve / #C678DD purple |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load a class | #569CD6 blue / #C678DD purple |
| `interface` | Keyword | Declare an interface | #569CD6 blue / #C678DD purple |
| `it` | Keyword | Implicit single closure parameter | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `new` | Operator | Create an instance | #D4D4D4 grey / #56B6C2 cyan |
| `null` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `package` | Keyword | Declare the package | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the method | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `super` | Keyword | Parent class access | #569CD6 blue / #C678DD purple |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `this` | Keyword | Current instance | #569CD6 blue / #C678DD purple |
| `throw` | Control keyword | Throw an exception | #C586C0 mauve / #C678DD purple |
| `trait` | Keyword | Reusable method set | #569CD6 blue / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Value equality, calls equals | #D4D4D4 grey / #56B6C2 cyan |
| `===` | Operator | Reference identity | #D4D4D4 grey / #56B6C2 cyan |
| `<=>` | Operator | Spaceship comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `?.` | Operator | Safe navigation | #D4D4D4 grey / #56B6C2 cyan |
| `?:` | Operator | Elvis operator, fallback | #D4D4D4 grey / #56B6C2 cyan |
| `*.` | Operator | Spread, call on each element | #D4D4D4 grey / #56B6C2 cyan |
| `=~` | Operator | Regex find | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Lambda arrow | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `42L` | Long | #569CD6 blue / #D19A66 orange |
| `42.0` | BigDecimal by default for decimals | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `1_000` | Digit separator | #569CD6 blue / #D19A66 orange |
| `"text"` | Interpolated string | #569CD6 blue / #D19A66 orange |
| `'text'` | Literal string | #569CD6 blue / #D19A66 orange |
| `${x}` | Interpolation | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int / long` | Fixed-width integers | #4EC9B0 teal / #E5C07B yellow |
| `BigInteger` | Arbitrary-precision integer | #4EC9B0 teal / #E5C07B yellow |
| `BigDecimal` | Exact decimal, the default for literals | #4EC9B0 teal / #E5C07B yellow |
| `double` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `String / GString` | Text, interpolated when double-quoted | #4EC9B0 teal / #E5C07B yellow |
| `List / Map / Set` | Collections with closure methods | #4EC9B0 teal / #E5C07B yellow |
| `Range` | Sequence between two values | #4EC9B0 teal / #E5C07B yellow |
| `Closure` | Callable block | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `collect` | Built-in function | Transform elements | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `each` | Built-in function | Iterate a collection | #DCDCAA yellow / #61AFEF blue |
| `evaluate` | Built-in function | Evaluate a string as code | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `findAll` | Built-in function | Filter elements | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `inject` | Built-in function | Fold a collection | #DCDCAA yellow / #61AFEF blue |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `JsonOutput.toJson` | Built-in function | Build JSON | #DCDCAA yellow / #61AFEF blue |
| `JsonSlurper().parseText` | Built-in function | Parse JSON | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `println` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.groovy`, `.gvy`, `.gradle` |
| Encoding | UTF-8 |
| Comment | `//`, `/* */`, `/** */` |
| Build | Gradle, Maven with the GMaven plugin |
| Entry point | Script top level, or `static void main` |

## Part 7 — What the machine actually runs

Groovy compiles to JVM bytecode, dynamically by default through a call-site cache; `@CompileStatic` generates direct Java-style calls and runs at Java speed. Decimal literals are `BigDecimal`, which is why Groovy money arithmetic is exact by default — a genuinely better default than JavaScript's.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Groovy JDK` | Extra methods on JDK classes: each, collect, findAll |
| `JsonSlurper / JsonOutput` | JSON parsing and generation |
| `XmlSlurper / MarkupBuilder` | XML parsing and generation |
| `Sql` | Groovy SQL with closures |
| `AntBuilder / File` | File and build automation |
| `TemplateEngine` | Simple templating |
| `Grape` | Dependency management in scripts |
| `Spock` | Testing framework, from a separate jar |
| `ConfigSlurper` | Configuration from Groovy scripts |
| `Date / TimeCategory` | Date arithmetic through operators |
| `Metaprogramming` | MetaClass, methodMissing, propertyMissing |
