# Kotlin — A to Z (complete reference)

**एक नज़र में (हिंदी):** Kotlin में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 66 |
| Operators and punctuation | 14 |
| Number / literal forms | 15 |
| Data types | 14 |
| Built-ins listed | 18 |
| Official reference | https://kotlinlang.org/docs/keyword-reference.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Keyword | #569CD6 blue / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |
| Modifier / annotation | #569CD6 blue / #E06C75 red |

Kotlin has **hard keywords**, **soft keywords** (contextual) and **modifier keywords**. About 80 words in total; soft keywords are legal names elsewhere.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abstract` | Modifier / annotation | No implementation, must override | #569CD6 blue / #E06C75 red |
| `annotation` | Modifier / annotation | Declare an annotation class | #569CD6 blue / #E06C75 red |
| `as` | Operator | Cast or import alias | #D4D4D4 grey / #56B6C2 cyan |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit loop | #C586C0 mauve / #C678DD purple |
| `by` | Keyword | Property delegation | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `catch` | Control keyword | Handle exception | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |
| `companion` | Modifier / annotation | Singleton tied to a class | #569CD6 blue / #E06C75 red |
| `const` | Modifier / annotation | Compile-time constant | #569CD6 blue / #E06C75 red |
| `constructor` | Keyword | Declare a constructor | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |
| `crossinline` | Modifier / annotation | Inline lambda cannot return | #569CD6 blue / #E06C75 red |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `data` | Modifier / annotation | Generated equals, hashCode, copy | #569CD6 blue / #E06C75 red |
| `do` | Control keyword | Do-while loop | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Modifier / annotation | Enumeration class | #569CD6 blue / #E06C75 red |
| `expect` | Modifier / annotation | Multiplatform expected declaration | #569CD6 blue / #E06C75 red |
| `external` | Modifier / annotation | Implemented outside Kotlin | #569CD6 blue / #E06C75 red |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `field` | Keyword | Backing field inside a getter | #569CD6 blue / #C678DD purple |
| `final` | Modifier / annotation | Cannot be overridden | #569CD6 blue / #E06C75 red |
| `finally` | Control keyword | Always-run block | #C586C0 mauve / #C678DD purple |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `fun` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `get` | Keyword | Getter | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load declarations | #569CD6 blue / #C678DD purple |
| `in` | Operator | Membership, range or variance | #D4D4D4 grey / #56B6C2 cyan |
| `infix` | Modifier / annotation | Function callable without dot | #569CD6 blue / #E06C75 red |
| `init` | Keyword | Initialiser block | #569CD6 blue / #C678DD purple |
| `inline` | Modifier / annotation | Body copied into callers | #569CD6 blue / #E06C75 red |
| `inner` | Modifier / annotation | Nested class holds outer reference | #569CD6 blue / #E06C75 red |
| `interface` | Keyword | Behaviour contract | #569CD6 blue / #C678DD purple |
| `internal` | Modifier / annotation | Visible within the module | #569CD6 blue / #E06C75 red |
| `is` | Operator | Type check with smart cast | #D4D4D4 grey / #56B6C2 cyan |
| `it` | Keyword | Implicit single lambda parameter | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lateinit` | Modifier / annotation | Assigned later, non-null | #569CD6 blue / #E06C75 red |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `noinline` | Modifier / annotation | Lambda passed as a value | #569CD6 blue / #E06C75 red |
| `null` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `object` | Keyword | Singleton or anonymous object | #569CD6 blue / #C678DD purple |
| `open` | Modifier / annotation | Subclassable | #569CD6 blue / #E06C75 red |
| `operator` | Modifier / annotation | Enables operator syntax | #569CD6 blue / #E06C75 red |
| `out` | Modifier / annotation | Covariant type parameter | #569CD6 blue / #E06C75 red |
| `override` | Modifier / annotation | Replace an inherited member | #569CD6 blue / #E06C75 red |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `package` | Keyword | Declare the package | #569CD6 blue / #C678DD purple |
| `private` | Modifier / annotation | Visible in the class or file | #569CD6 blue / #E06C75 red |
| `protected` | Modifier / annotation | Visible to subclasses | #569CD6 blue / #E06C75 red |
| `public` | Modifier / annotation | Visible everywhere | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `reified` | Modifier / annotation | Type parameter available at run time | #569CD6 blue / #E06C75 red |
| `return` | Control keyword | Leave function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sealed` | Modifier / annotation | Closed hierarchy | #569CD6 blue / #E06C75 red |
| `set` | Keyword | Setter | #569CD6 blue / #C678DD purple |
| `super` | Keyword | Parent class access | #569CD6 blue / #C678DD purple |
| `suspend` | Modifier / annotation | Suspending function | #569CD6 blue / #E06C75 red |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `tailrec` | Modifier / annotation | Optimise tail recursion | #569CD6 blue / #E06C75 red |
| `this` | Keyword | Current receiver | #569CD6 blue / #C678DD purple |
| `throw` | Control keyword | Throw an exception | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |
| `typealias` | Keyword | Alias for an existing type | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `val` | Keyword | Read-only property | #569CD6 blue / #C678DD purple |
| `var` | Keyword | Mutable property | #569CD6 blue / #C678DD purple |
| `vararg` | Modifier / annotation | Variable number of arguments | #569CD6 blue / #E06C75 red |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Branch on value, type or condition | #C586C0 mauve / #C678DD purple |
| `where` | Keyword | Generic constraint | #569CD6 blue / #C678DD purple |
| `while` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `== !=` | Operator | Structural equality, calls equals | #D4D4D4 grey / #56B6C2 cyan |
| `=== !==` | Operator | Reference identity | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^` | Operator | Bitwise, on Int and Long | #D4D4D4 grey / #56B6C2 cyan |
| `shl shr ushr` | Operator | Bit shifts as named functions | #D4D4D4 grey / #56B6C2 cyan |
| `?:` | Operator | Elvis: fallback if null | #D4D4D4 grey / #56B6C2 cyan |
| `?.` | Operator | Safe call | #D4D4D4 grey / #56B6C2 cyan |
| `!!` | Operator | Force unwrap, throws if null | #D4D4D4 grey / #56B6C2 cyan |
| `as / as?` | Operator | Cast, safe cast | #D4D4D4 grey / #56B6C2 cyan |
| `.. / until / downTo` | Operator | Ranges | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Lambda parameter separator | #D4D4D4 grey / #56B6C2 cyan |
| `in / !in` | Operator | Range or collection membership | #D4D4D4 grey / #56B6C2 cyan |
| `is / !is` | Operator | Type check with smart cast | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Int, 32-bit | #569CD6 blue / #D19A66 orange |
| `42L` | Long, 64-bit | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary literal | #569CD6 blue / #D19A66 orange |
| `0xFF` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `1_000_000` | Underscore separator | #569CD6 blue / #D19A66 orange |
| `3.14` | Double | #569CD6 blue / #D19A66 orange |
| `3.14f` | Float | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `'A'` | Char | #569CD6 blue / #D19A66 orange |
| `"text"` | String, immutable | #569CD6 blue / #D19A66 orange |
| `"""text"""` | Raw multi-line string | #569CD6 blue / #D19A66 orange |
| `$x / ${x.y}` | String templates | #569CD6 blue / #D19A66 orange |
| `\n \t \\ \u00e9` | Escapes | #569CD6 blue / #D19A66 orange |
| `null` | No value, only for nullable types | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Byte / Short / Int / Long` | 8, 16, 32, 64-bit signed integers | #4EC9B0 teal / #E5C07B yellow |
| `UByte..ULong` | Unsigned variants | #4EC9B0 teal / #E5C07B yellow |
| `Float / Double` | IEEE-754 floats | #4EC9B0 teal / #E5C07B yellow |
| `Boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `Char` | UTF-16 code unit | #4EC9B0 teal / #E5C07B yellow |
| `String` | Immutable text | #4EC9B0 teal / #E5C07B yellow |
| `List<T>` | Read-only list | #4EC9B0 teal / #E5C07B yellow |
| `MutableList<T>` | Editable list | #4EC9B0 teal / #E5C07B yellow |
| `Map<K,V>` | Read-only map | #4EC9B0 teal / #E5C07B yellow |
| `Set<T>` | Unique values | #4EC9B0 teal / #E5C07B yellow |
| `Pair / Triple` | Small tuples | #4EC9B0 teal / #E5C07B yellow |
| `Any` | Root type | #4EC9B0 teal / #E5C07B yellow |
| `Unit` | No meaningful value | #4EC9B0 teal / #E5C07B yellow |
| `Nothing` | Never returns | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `also` | Built-in function | Side effect in a chain | #DCDCAA yellow / #61AFEF blue |
| `apply` | Built-in function | Configure an object | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `check` | Built-in function | Throw IllegalStateException | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `joinToString` | Built-in function | Build a string | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Built-in function | Run a block on a non-null value | #DCDCAA yellow / #61AFEF blue |
| `listOf` | Built-in function | Read-only list | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Transform a collection | #DCDCAA yellow / #61AFEF blue |
| `mapOf` | Built-in function | Read-only map | #DCDCAA yellow / #61AFEF blue |
| `mutableListOf` | Built-in function | Editable list | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `println` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `readLine` | Built-in function | Read a line from stdin | #DCDCAA yellow / #61AFEF blue |
| `require` | Built-in function | Throw if condition is false | #DCDCAA yellow / #61AFEF blue |
| `run` | Built-in function | Block with a receiver | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `setOf` | Built-in function | Read-only set | #DCDCAA yellow / #61AFEF blue |
| `sortedBy` | Built-in function | Sort by a selector | #DCDCAA yellow / #61AFEF blue |
| `sumOf` | Built-in function | Total a numeric selector | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `takeIf` | Built-in function | Keep the value if it matches | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.kt`, `.kts` for scripts |
| Source encoding | UTF-8 |
| Comment | `//`, `/* */`, `/** */` KDoc |
| Build | Gradle (Kotlin DSL), Maven |
| Entry point | `fun main()` |
| Targets | JVM, Android, Native, JS, WASM |

## Part 7 — What the machine actually runs

On the JVM, Kotlin compiles to the same bytecode as Java and runs on the same virtual machine; Kotlin/Native compiles with LLVM to machine code. Null safety exists only in the type system — `String?` versus `String` is checked at compile time, and `!!` is the escape hatch that reintroduces a possible NullPointerException. `Int` is 32-bit two's complement with silent overflow; use `Long` for money in paise.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `kotlin.collections` | List, Map, Set and their builders |
| `kotlin.sequences` | Lazy sequences and generators |
| `kotlin.ranges` | Ranges and progressions |
| `kotlin.text` | String, StringBuilder, regex |
| `kotlin.io` | File and stream extensions, readText, useLines |
| `kotlin.math` | sqrt, abs, round, floor, PI |
| `kotlin.random` | Random with seeds |
| `kotlin.time` | Duration and measureTimedValue |
| `kotlin.system` | exitProcess, measureTimeMillis |
| `kotlin.concurrent` | thread, synchronized, locks |
| `kotlin.properties` | Delegates: lazy, observable, vetoable |
| `kotlin.Result` | Success or failure value |
| `kotlinx.coroutines` | launch, async, Flow, channels, delay |
| `kotlinx.serialization` | JSON and other formats |
| `kotlin.test` | assertEquals and annotations |
| `java.lang (JVM)` | Java core classes through interop |
| `java.util (JVM)` | Collections and utilities |
| `java.time (JVM)` | Dates, times and durations |
| `java.nio.file (JVM)` | Modern file API |

## Reading tip

`?.`, `?:` and `!!` are the operators that define null-safe Kotlin; themes colour them as operators. Annotations (`@JvmStatic`) take the decorator colour.
