# Scala — A to Z (complete reference)

**एक नज़र में (हिंदी):** Scala में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 48 |
| Operators and punctuation | 14 |
| Number / literal forms | 14 |
| Data types | 13 |
| Built-ins listed | 14 |
| Official reference | https://docs.scala-lang.org/tour/basics.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Type / class | #4EC9B0 teal / #E5C07B yellow |

Scala 3 has about **40 keywords** plus soft keywords such as `given`, `using`, `enum` and `then`.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abstract` | Modifier / annotation | No implementation | #569CD6 blue / #E06C75 red |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Keyword | Pattern branch or case class | #569CD6 blue / #C678DD purple |
| `catch` | Control keyword | Handle exception | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `def` | Keyword | Declare a method | #569CD6 blue / #C678DD purple |
| `do` | Control keyword | Do-while loop | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `end` | Keyword | End a block, Scala 3 | #569CD6 blue / #C678DD purple |
| `enum` | Keyword | Sum type, Scala 3 | #569CD6 blue / #C678DD purple |
| `extends` | Keyword | Inherit or mix in | #569CD6 blue / #C678DD purple |
| `extension` | Keyword | Add methods to a type, Scala 3 | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `final` | Modifier / annotation | Cannot be overridden | #569CD6 blue / #E06C75 red |
| `finally` | Control keyword | Always-run block | #C586C0 mauve / #C678DD purple |
| `for` | Control keyword | Loop or for-comprehension | #C586C0 mauve / #C678DD purple |
| `forSome` | Keyword | Existential type, deprecated | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `given` | Keyword | Contextual instance, Scala 3 | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `implicit` | Modifier / annotation | Automatic parameter, Scala 2 | #569CD6 blue / #E06C75 red |
| `import` | Keyword | Bring names into scope | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lazy` | Modifier / annotation | Evaluate on first use | #569CD6 blue / #E06C75 red |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Control keyword | Pattern match | #C586C0 mauve / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `new` | Operator | Create an instance | #D4D4D4 grey / #56B6C2 cyan |
| `Nil` | Literal / constant | Empty list | #569CD6 blue / #D19A66 orange |
| `None` | Literal / constant | Empty Option | #569CD6 blue / #D19A66 orange |
| `null` | Literal / constant | Null reference, avoid | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `object` | Keyword | Singleton object | #569CD6 blue / #C678DD purple |
| `override` | Modifier / annotation | Replace an inherited member | #569CD6 blue / #E06C75 red |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `package` | Keyword | Declare a package | #569CD6 blue / #C678DD purple |
| `private` | Modifier / annotation | Restricted visibility | #569CD6 blue / #E06C75 red |
| `protected` | Modifier / annotation | Visible to subclasses | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the method | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sealed` | Modifier / annotation | Subclasses only in this file | #569CD6 blue / #E06C75 red |
| `Some` | Type / class | Present value in an Option | #4EC9B0 teal / #E5C07B yellow |
| `super` | Keyword | Parent access | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Keyword | If-then syntax, Scala 3 | #569CD6 blue / #C678DD purple |
| `this` | Keyword | Current instance | #569CD6 blue / #C678DD purple |
| `throw` | Control keyword | Throw an exception | #C586C0 mauve / #C678DD purple |
| `trait` | Keyword | Behaviour contract with implementation | #569CD6 blue / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |
| `type` | Keyword | Type alias or member type | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `using` | Keyword | Contextual parameter, Scala 3 | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `val` | Keyword | Immutable value | #569CD6 blue / #C678DD purple |
| `var` | Keyword | Mutable variable | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `with` | Keyword | Mixin, Scala 2 syntax | #569CD6 blue / #C678DD purple |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yield` | Control keyword | Produce from a for-comprehension | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `== !=` | Operator | Value equality via equals | #D4D4D4 grey / #56B6C2 cyan |
| `eq / ne` | Operator | Reference equality | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >> >>>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Lambda and function type arrow | #D4D4D4 grey / #56B6C2 cyan |
| `<-` | Operator | Generator in a for-comprehension | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Prepend to a list | #D4D4D4 grey / #56B6C2 cyan |
| `::: ` | Operator | Concatenate lists | #D4D4D4 grey / #56B6C2 cyan |
| `_` | Operator | Placeholder for a parameter | #D4D4D4 grey / #56B6C2 cyan |
| `=> (in match)` | Operator | Case body | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Operator | Pattern binder or annotation | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Pair constructor | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Int | #569CD6 blue / #D19A66 orange |
| `42L` | Long | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary literal | #569CD6 blue / #D19A66 orange |
| `0xFF` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `1_000_000` | Underscore separator | #569CD6 blue / #D19A66 orange |
| `3.14` | Double | #569CD6 blue / #D19A66 orange |
| `3.14f` | Float | #569CD6 blue / #D19A66 orange |
| `BigDecimal(3.14)` | Exact decimal, use for money | #569CD6 blue / #D19A66 orange |
| `'A'` | Char | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `"""text"""` | Multi-line string | #569CD6 blue / #D19A66 orange |
| `s"$x"` | Interpolated string | #569CD6 blue / #D19A66 orange |
| `null` | Avoid; use Option | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Int / Long / Short / Byte` | Fixed-width integers | #4EC9B0 teal / #E5C07B yellow |
| `Float / Double` | IEEE-754 floats | #4EC9B0 teal / #E5C07B yellow |
| `BigInt / BigDecimal` | Arbitrary precision | #4EC9B0 teal / #E5C07B yellow |
| `Boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `Char` | UTF-16 unit | #4EC9B0 teal / #E5C07B yellow |
| `String` | Immutable text | #4EC9B0 teal / #E5C07B yellow |
| `List / Vector` | Immutable sequences | #4EC9B0 teal / #E5C07B yellow |
| `Map / Set` | Immutable collections | #4EC9B0 teal / #E5C07B yellow |
| `Option[T]` | Some or None | #4EC9B0 teal / #E5C07B yellow |
| `Either[L,R]` | Left or Right | #4EC9B0 teal / #E5C07B yellow |
| `Future[T]` | Async result | #4EC9B0 teal / #E5C07B yellow |
| `Try[T]` | Success or Failure | #4EC9B0 teal / #E5C07B yellow |
| `Any / AnyRef / AnyVal` | Type hierarchy roots | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `collect` | Built-in function | Map with a partial function | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |
| `flatMap` | Built-in function | Chain computations | #DCDCAA yellow / #61AFEF blue |
| `foldLeft` | Built-in function | Fold from the left | #DCDCAA yellow / #61AFEF blue |
| `Future.successful` | Built-in function | Wrap a completed async value | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `List` | Built-in function | Build an immutable list | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Map` | Built-in function | Build a map | #DCDCAA yellow / #61AFEF blue |
| `map` | Built-in function | Transform inside a context | #DCDCAA yellow / #61AFEF blue |
| `mkString` | Built-in function | Join into text | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Option` | Built-in function | Safe optional handling | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `println` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `require` | Built-in function | Fail fast on a condition | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Some / None` | Built-in function | Wrap an optional value | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `toInt` | Built-in function | Parse an integer | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.scala`, `.sc` scripts, `.sbt` build |
| Source encoding | UTF-8 |
| Comment | `//`, `/* */`, `/** */` Scaladoc |
| Build | sbt, Mill, scala-cli |
| Entry point | `@main def run()` or an object with main |

## Part 7 — What the machine actually runs

Scala compiles to **JVM bytecode** (or JavaScript and native via Scala.js and Scala Native). Because it runs on the JVM, `Int` is 32-bit two's complement with silent overflow and `Double` is IEEE-754 — `BigDecimal` is the correct type for currency. Immutable collections and pattern matching are compile-time features; at run time they are ordinary classes and `instanceof` checks.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `scala.collection` | List, Vector, Map, Set and transformations |
| `scala.Option` | Some or None |
| `scala.Either` | Left or Right |
| `scala.util.Try` | Success or Failure |
| `scala.util` | Using, Random, control abstractions |
| `scala.concurrent` | Future, Promise, ExecutionContext |
| `scala.concurrent.duration` | Finite and infinite durations |
| `scala.math` | Numeric functions and constants |
| `scala.io` | Source for reading text |
| `scala.sys` | Process and environment |
| `scala.collection.immutable` | Persistent collections |
| `scala.collection.mutable` | Mutable collections |
| `scala.util.matching` | Regex |
| `scala.util.control` | NonFatal, breakable |
| `scala.jdk` | Collection converters between Scala and Java |
| `java.* (JVM)` | Full Java library through interop |

## Reading tip

`=>` is both a lambda arrow and a type mapping; `<-` is used in for-comprehensions. Scala 3's significant indentation means block structure is visible only through indentation and `end`.
