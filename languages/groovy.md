# Groovy

**एक नज़र में (हिंदी):** JVM पर Java का लचीला रूप — Gradle, Jenkins और Spock इसी में लिखे हैं। scripting और DSL के लिए।

| | |
|---|---|
| पहला रिलीज़ | 2003 (1.0 in 2007) — James Strachan, Guillaume Laforge |
| Paradigm | Object-oriented, dynamic, functional features; Java-compatible |
| Typing | Dynamic with optional static compilation (@CompileStatic) |
| Memory | JVM garbage collection |
| File extension | `.groovy, .gvy, .gradle` |
| Current version | Groovy 4.x–5.x (2025–26) |
| TIOBE, Dec 2026 | not in top 50 |

## 1. What it is and where it is used

Groovy is a dynamic JVM language that reads like a concise Java: closures, optional semicolons, GStrings, and seamless Java interop. It is the language of Gradle build scripts, Jenkins pipelines and the Spock testing framework.

**Used for:** Gradle builds, Jenkins pipelines, Spock tests, scripting on the JVM, DSLs, legacy Grails apps.

## 2. Syntax foundations

```groovy
def gst = 0.18

def orders = [
  [id: 'A1', amount: 1000, status: 'paid'],
  [id: 'A2', amount: 500,  status: 'cancelled'],
]

def total = orders.findAll { it.status != 'cancelled' }.sum { it.amount } * (1 + gst)

println "Total: ${String.format('%.2f', total)}"
```

Optional semicolons and types. Closures use `{ }` with `it` as the default parameter. GStrings interpolate with `${}`. `def` means dynamic type.

## 3. Syntax highlighting — this language's tokens

How Groovy source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Groovy | Colour |
|---|---|---|
| Keyword | `def, class, trait, import` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, for, throw` | #C586C0 mauve / #C678DD purple |
| String | `'cancelled'` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `findAll` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `GString` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |
| Operator | `?.` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Closures and GString interpolation are the visual markers of Groovy; most Java-oriented themes colour Groovy almost identically to Java.

## 4. Strengths

- Very concise compared with Java, with closures and collection methods.
- Full Java interop and access to the JVM ecosystem.
- The language of Gradle and Jenkins — unavoidable in many pipelines.
- Spock is an excellent, expressive testing framework.
- Optional static compilation for performance.

## 5. Weaknesses and traps

- Dynamic typing by default, so errors appear at run time.
- Slower than Java unless statically compiled.
- Declining as Kotlin takes the JVM-modern-language role.
- Groovy DSLs can become unpredictable.
- Smaller community than a decade ago.

## 6. Common mistakes

- Relying on dynamic dispatch in performance-critical code.
- Using `==` expecting Java reference comparison (Groovy uses `equals`).
- Writing complex logic inside Gradle build scripts.
- Ignoring `@CompileStatic` on hot paths.
- Treating Groovy as a drop-in Java replacement.

## 7. Best practices in 2026

- Add `@CompileStatic` to production classes.
- Use Spock for readable, data-driven tests.
- Keep Gradle scripts declarative; move logic into buildSrc plugins.
- Prefer explicit types in public APIs.
- Format with Spotless; analyse with CodeNarc.
- Avoid string-eval (`evaluate`) in production code.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Build | Gradle |
| CI | Jenkins pipelines |
| Testing | Spock, Geb |
| Web | Grails |
| Lint | CodeNarc |
| Packages | Maven Central, Grape |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Groovy idiom: closures, collection methods and DSLs | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you write Gradle builds, Jenkins pipelines, or Spock tests, or need quick JVM scripting.
- **Avoid when:** new application code where Kotlin or Java gives type safety and performance.
- **Compared with:** more concise than Java, less safe by default; Kotlin has largely replaced it for applications.
