# Java — A to Z (complete reference)

**एक नज़र में (हिंदी):** Java में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 71 |
| Operators and punctuation | 13 |
| Number / literal forms | 14 |
| Data types | 12 |
| Built-ins listed | 55 |
| Official reference | https://docs.oracle.com/javase/specs/jls/se21/html/jls-3.html#jls-3.9 |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |
| Operator | #D4D4D4 grey / #56B6C2 cyan |

Java 21 has **51 reserved keywords**, **17 contextual keywords** and 3 literals. `const` and `goto` are reserved but unused; `strictfp` has no effect since Java 17.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abstract` | Modifier / annotation | Class that cannot be instantiated | #569CD6 blue / #E06C75 red |
| `assert` | Keyword | Check an assumption | #569CD6 blue / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `boolean` | Type / class | true or false primitive | #4EC9B0 teal / #E5C07B yellow |
| `break` | Control keyword | Exit loop or switch | #C586C0 mauve / #C678DD purple |
| `byte` | Type / class | 8-bit signed integer | #4EC9B0 teal / #E5C07B yellow |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `catch` | Control keyword | Handle exception | #C586C0 mauve / #C678DD purple |
| `char` | Type / class | 16-bit UTF-16 unit | #4EC9B0 teal / #E5C07B yellow |
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |
| `const` | Keyword | Reserved, unused | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `default` | Control keyword | Switch fallback or interface method body | #C586C0 mauve / #C678DD purple |
| `do` | Control keyword | Do-while loop | #C586C0 mauve / #C678DD purple |
| `double` | Type / class | 64-bit floating point | #4EC9B0 teal / #E5C07B yellow |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Keyword | Declare an enumeration | #569CD6 blue / #C678DD purple |
| `exports` | Keyword | Contextual: exported package | #569CD6 blue / #C678DD purple |
| `extends` | Keyword | Inherit a class | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `final` | Modifier / annotation | Cannot be reassigned or overridden | #569CD6 blue / #E06C75 red |
| `finally` | Control keyword | Always-run block | #C586C0 mauve / #C678DD purple |
| `float` | Type / class | 32-bit floating point | #4EC9B0 teal / #E5C07B yellow |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `goto` | Keyword | Reserved, unused | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `implements` | Keyword | Implement an interface | #569CD6 blue / #C678DD purple |
| `import` | Keyword | Use a type from a package | #569CD6 blue / #C678DD purple |
| `instanceof` | Operator | Type test with pattern binding | #D4D4D4 grey / #56B6C2 cyan |
| `int` | Type / class | 32-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `interface` | Keyword | Declare an interface | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `long` | Type / class | 64-bit integer | #4EC9B0 teal / #E5C07B yellow |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `module` | Keyword | Contextual: module declaration | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `native` | Modifier / annotation | Implemented in platform code | #569CD6 blue / #E06C75 red |
| `new` | Operator | Create object or array | #D4D4D4 grey / #56B6C2 cyan |
| `non-sealed` | Keyword | Contextual: reopen a sealed class | #569CD6 blue / #C678DD purple |
| `null` | Literal / constant | The null literal | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `open` | Keyword | Contextual: open module | #569CD6 blue / #C678DD purple |
| `opens` | Keyword | Contextual: reflective access | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `package` | Keyword | Declare the file's package | #569CD6 blue / #C678DD purple |
| `permits` | Keyword | Contextual: allowed subclasses | #569CD6 blue / #C678DD purple |
| `private` | Modifier / annotation | Visible in the class only | #569CD6 blue / #E06C75 red |
| `protected` | Modifier / annotation | Visible to subclasses and package | #569CD6 blue / #E06C75 red |
| `provides` | Keyword | Contextual: service implementation | #569CD6 blue / #C678DD purple |
| `public` | Modifier / annotation | Visible everywhere | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `record` | Keyword | Contextual: immutable data class | #569CD6 blue / #C678DD purple |
| `requires` | Keyword | Contextual: module dependency | #569CD6 blue / #C678DD purple |
| `return` | Control keyword | Leave method with value | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sealed` | Keyword | Contextual: restricted hierarchy | #569CD6 blue / #C678DD purple |
| `short` | Type / class | 16-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `static` | Modifier / annotation | Belongs to the class | #569CD6 blue / #E06C75 red |
| `strictfp` | Modifier / annotation | Obsolete since Java 17 | #569CD6 blue / #E06C75 red |
| `super` | Keyword | Parent class access | #569CD6 blue / #C678DD purple |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `synchronized` | Modifier / annotation | Mutual exclusion on a lock | #569CD6 blue / #E06C75 red |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `this` | Keyword | Current instance | #569CD6 blue / #C678DD purple |
| `throw` | Control keyword | Throw an exception | #C586C0 mauve / #C678DD purple |
| `throws` | Keyword | Declare checked exceptions | #569CD6 blue / #C678DD purple |
| `to` | Keyword | Contextual: provides ... to | #569CD6 blue / #C678DD purple |
| `transient` | Modifier / annotation | Excluded from serialisation | #569CD6 blue / #E06C75 red |
| `transitive` | Keyword | Contextual: transitive module dependency | #569CD6 blue / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `uses` | Keyword | Contextual: service consumption | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Contextual: local type inference | #569CD6 blue / #C678DD purple |
| `void` | Type / class | No return value | #4EC9B0 teal / #E5C07B yellow |
| `volatile` | Modifier / annotation | Visible across threads | #569CD6 blue / #E06C75 red |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Keyword | Contextual: guard in pattern switch | #569CD6 blue / #C678DD purple |
| `while` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `with` | Keyword | Contextual: provides ... with | #569CD6 blue / #C678DD purple |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yield` | Keyword | Contextual: value from switch expression | #569CD6 blue / #C678DD purple |

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `_` | Keyword | Unnamed variable since Java 22 | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Value equality for primitives, identity for objects | #D4D4D4 grey / #56B6C2 cyan |
| `.equals()` | Operator | Value equality for objects | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Boolean operators | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise and non-short-circuit boolean | #D4D4D4 grey / #56B6C2 cyan |
| `<< >> >>>` | Operator | Shifts, `>>>` is unsigned | #D4D4D4 grey / #56B6C2 cyan |
| `++ --` | Operator | Increment and decrement | #D4D4D4 grey / #56B6C2 cyan |
| `?:` | Operator | Ternary conditional | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Lambda arrow | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Method reference | #D4D4D4 grey / #56B6C2 cyan |
| `instanceof` | Operator | Type test | #D4D4D4 grey / #56B6C2 cyan |
| `...` | Operator | Varargs | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Operator | Annotation | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int literal | #569CD6 blue / #D19A66 orange |
| `42L` | long literal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary literal | #569CD6 blue / #D19A66 orange |
| `0755` | Octal literal | #569CD6 blue / #D19A66 orange |
| `0xFF` | Hexadecimal literal | #569CD6 blue / #D19A66 orange |
| `1_000_000` | Underscores allowed | #569CD6 blue / #D19A66 orange |
| `3.14f / 3.14` | float and double | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific notation | #569CD6 blue / #D19A66 orange |
| `'A'` | char literal | #569CD6 blue / #D19A66 orange |
| `\n \t \u00e9` | Escapes; `\\` for a backslash | #569CD6 blue / #D19A66 orange |
| `"text"` | String, UTF-16, immutable | #569CD6 blue / #D19A66 orange |
| `"""text"""` | Text block, Java 15+ | #569CD6 blue / #D19A66 orange |
| `true/false` | Boolean literals | #569CD6 blue / #D19A66 orange |
| `null` | No reference | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `byte` | 8-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `short` | 16-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `int` | 32-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `long` | 64-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `float` | 32-bit IEEE-754 | #4EC9B0 teal / #E5C07B yellow |
| `double` | 64-bit IEEE-754 | #4EC9B0 teal / #E5C07B yellow |
| `char` | 16-bit UTF-16 unit | #4EC9B0 teal / #E5C07B yellow |
| `boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `String` | Immutable text object | #4EC9B0 teal / #E5C07B yellow |
| `var` | Inferred local type | #4EC9B0 teal / #E5C07B yellow |
| `record` | Immutable data carrier | #4EC9B0 teal / #E5C07B yellow |
| `Object` | Root of all reference types | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ArrayList` | Built-in function | Resizable array list | #DCDCAA yellow / #61AFEF blue |
| `Arrays` | Built-in function | Array utilities and sorting | #DCDCAA yellow / #61AFEF blue |
| `Arrays.sort` | Built-in function | Sort an array | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `BigDecimal` | Built-in function | Exact decimal, use for money | #DCDCAA yellow / #61AFEF blue |
| `BigInteger` | Built-in function | Arbitrary-precision integer | #DCDCAA yellow / #61AFEF blue |
| `Boolean` | Built-in function | Boxed boolean | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Character` | Built-in function | Boxed char with classification | #DCDCAA yellow / #61AFEF blue |
| `Class` | Built-in function | Runtime type information | #DCDCAA yellow / #61AFEF blue |
| `Collections` | Built-in function | Collection utilities | #DCDCAA yellow / #61AFEF blue |
| `Collectors` | Built-in function | Gather a stream into a collection | #DCDCAA yellow / #61AFEF blue |
| `Collectors.toList` | Built-in function | Collect a stream | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Double` | Built-in function | Boxed double | #DCDCAA yellow / #61AFEF blue |
| `Duration` | Built-in function | A length of time | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Exception` | Built-in function | Checked exception base | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Files` | Built-in function | Read and write files | #DCDCAA yellow / #61AFEF blue |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `HashMap` | Built-in function | Hash-based map | #DCDCAA yellow / #61AFEF blue |
| `HashSet` | Built-in function | Hash-based set | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `IllegalArgumentException` | Built-in function | Wrong argument passed | #DCDCAA yellow / #61AFEF blue |
| `IllegalStateException` | Built-in function | Object in the wrong state | #DCDCAA yellow / #61AFEF blue |
| `Instant` | Built-in function | A point on the timeline | #DCDCAA yellow / #61AFEF blue |
| `Instant.now` | Built-in function | Current timestamp | #DCDCAA yellow / #61AFEF blue |
| `Integer` | Built-in function | Boxed int with parsing | #DCDCAA yellow / #61AFEF blue |
| `Integer.parseInt` | Built-in function | Text to int | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `List` | Built-in function | Ordered collection interface | #DCDCAA yellow / #61AFEF blue |
| `List.of` | Built-in function | Immutable list | #DCDCAA yellow / #61AFEF blue |
| `LocalDate` | Built-in function | Date without a time | #DCDCAA yellow / #61AFEF blue |
| `LocalDate.now` | Built-in function | Current date | #DCDCAA yellow / #61AFEF blue |
| `LocalDateTime` | Built-in function | Date and time without a zone | #DCDCAA yellow / #61AFEF blue |
| `Long` | Built-in function | Boxed long | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Map` | Built-in function | Key-value interface | #DCDCAA yellow / #61AFEF blue |
| `Map.of` | Built-in function | Immutable map | #DCDCAA yellow / #61AFEF blue |
| `Matcher` | Built-in function | Matches a pattern against text | #DCDCAA yellow / #61AFEF blue |
| `Math` | Built-in function | Static maths functions | #DCDCAA yellow / #61AFEF blue |
| `Math.max` | Built-in function | Largest value | #DCDCAA yellow / #61AFEF blue |
| `Math.round` | Built-in function | Round to nearest | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `NullPointerException` | Built-in function | Dereferenced a null | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Object` | Built-in function | Root of all classes | #DCDCAA yellow / #61AFEF blue |
| `Objects.requireNonNull` | Built-in function | Fail fast on null | #DCDCAA yellow / #61AFEF blue |
| `Optional` | Built-in function | Value that may be absent | #DCDCAA yellow / #61AFEF blue |
| `Optional.ofNullable` | Built-in function | Wrap a possibly-null value | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Path / Paths` | Built-in function | Filesystem path objects | #DCDCAA yellow / #61AFEF blue |
| `Pattern` | Built-in function | Compiled regular expression | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Runnable` | Built-in function | Task that can be run | #DCDCAA yellow / #61AFEF blue |
| `RuntimeException` | Built-in function | Unchecked exception base | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Scanner` | Built-in function | Parse typed input from text | #DCDCAA yellow / #61AFEF blue |
| `Set` | Built-in function | Unique collection interface | #DCDCAA yellow / #61AFEF blue |
| `Stream` | Built-in function | Lazy sequence of values | #DCDCAA yellow / #61AFEF blue |
| `Stream.filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |
| `Stream.map` | Built-in function | Transform elements | #DCDCAA yellow / #61AFEF blue |
| `String.format` | Built-in function | Formatted string | #DCDCAA yellow / #61AFEF blue |
| `String.join` | Built-in function | Join with a separator | #DCDCAA yellow / #61AFEF blue |
| `StringBuilder` | Built-in function | Mutable text builder | #DCDCAA yellow / #61AFEF blue |
| `System` | Built-in function | Standard streams and utilities | #DCDCAA yellow / #61AFEF blue |
| `System.out.println` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Thread` | Built-in function | A thread of execution | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.java`, compiled to `.class` in a `.jar` |
| Source encoding | UTF-8 since Java 18 by default |
| Comment | `//`, `/* */`, `/** */` for Javadoc |
| One public class per file | The file name must match the class |
| Entry point | `public static void main(String[] args)` |
| Build | Maven, Gradle |

## Part 7 — What the machine actually runs

`javac` compiles to **bytecode** (`.class`), a stack machine for the JVM: `iload`, `invokevirtual`, `iadd`. The JVM interprets first and JIT-compiles hot methods to machine code. `int` is two's-complement 32-bit; overflow wraps silently (use `Math.addExact` to catch it). `double` is IEEE-754, so money should be `BigDecimal`, never `double`.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `java.lang` | String, Object, Math, System, Thread, exceptions |
| `java.util` | List, Map, Set, Optional, Arrays, Collections |
| `java.util.stream` | Stream, Collectors, lazy pipelines |
| `java.util.function` | Function, Supplier, Consumer, Predicate |
| `java.util.concurrent` | Executor, CompletableFuture, locks, atomics |
| `java.time` | LocalDate, Instant, Duration, ZoneId, formatting |
| `java.math` | BigDecimal and BigInteger |
| `java.io` | Streams, Reader and Writer, File |
| `java.nio.file` | Path, Files, WatchService |
| `java.nio` | Buffers and channels |
| `java.net` | Sockets and URIs |
| `java.net.http` | Modern HTTP client |
| `java.sql` | JDBC: Connection, PreparedStatement, ResultSet |
| `java.text` | NumberFormat, DateFormat, MessageFormat |
| `java.util.regex` | Pattern and Matcher |
| `java.security` | Digests, signatures, key stores |
| `javax.crypto` | Ciphers and key generation |
| `java.util.logging` | Built-in logging |
| `java.lang.reflect` | Runtime introspection |
| `java.util.random` | Modern random generators |
| `java.lang.management` | JVM and memory metrics |
| `java.util.zip` | Zip and gzip streams |
| `java.util.Locale` | Language and region data |
| `java.util.Scanner` | Parsing input from text |

## Reading tip

Generics (`List<String>`) and annotations (`@Override`) have their own colours. Java is case-sensitive and very keyword-dense, so type names usually read as a distinct teal or yellow against blue keywords.
