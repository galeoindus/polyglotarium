# Kotlin

**एक नज़र में (हिंदी):** Android की आधिकारिक आधुनिक भाषा — Java से कम लिखावट, null-safety और coroutines। JVM पर चलती है।

| | |
|---|---|
| पहला रिलीज़ | 2011 (1.0 in 2016) — JetBrains |
| Paradigm | Multi-paradigm: object-oriented and functional, with coroutines |
| Typing | Static, strong, with null safety baked into the type system |
| Memory | Garbage collected (JVM or Kotlin/Native) |
| File extension | `.kt, .kts` |
| Current version | Kotlin 2.x (2025–26), K2 compiler |
| TIOBE, Dec 2026 | 35 (0.35%) — the index undercounts Android work |

## 1. What it is and where it is used

Kotlin is a concise, null-safe language on the JVM that interoperates fully with Java. Google made it the preferred language for Android in 2019. Coroutines make async code read like sequential code, and multiplatform builds can target Android, iOS, web and native.

**Used for:** Android apps, JVM backends (Ktor, Spring Boot), Kotlin Multiplatform mobile, Gradle build scripts, serverless functions.

## 2. Syntax foundations

```kotlin
data class Order(val id: String, val amount: Double, val status: String)

const val GST = 0.18

fun total(orders: List<Order>): Double {
    require(orders.isNotEmpty()) { "no orders" }
    val sum = orders.filter { it.status != "cancelled" }.sumOf { it.amount }
    return ((sum * (1 + GST)) * 100).toInt() / 100.0
}

suspend fun main() {
    val orders = listOf(
        Order("A1", 1000.0, "paid"),
        Order("A2", 500.0, "cancelled"),
    )
    println("Total: ${total(orders)}")
}
```

`val` is immutable, `var` mutable. A nullable type is `String?` and you must use `?.`, `?:` or `!!` (avoid the last). `data class` generates equals/hashCode/toString. Extension functions add methods without inheritance.

## 3. Syntax highlighting — this language's tokens

How Kotlin source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Kotlin | Colour |
|---|---|---|
| Keyword | `fun, val, data class, object` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, when, suspend` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `?.` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: `?.` and `?:` operators are the visual signature of null-safe Kotlin; themes colour them as operators. Annotations (`@JvmStatic`) take the decorator colour.

## 4. Strengths

- Null safety removes the most common Android crash.
- Far less boilerplate than Java — data classes, default arguments, named parameters.
- Coroutines make concurrency readable and cancellable.
- 100% Java interoperability, so the whole JVM ecosystem is available.
- Multiplatform shares business logic across Android, iOS and web.

## 5. Weaknesses and traps

- Compile speed is slower than Java, especially with K2 and annotation processing.
- Android-only demand in many markets; backend adoption is smaller.
- Tooling outside IntelliJ/Android Studio is weaker.
- Multiplatform iOS side still needs a Mac to build.
- DSLs and scope functions can be overused until code is unreadable.

## 6. Common mistakes

- Using `!!` instead of handling null properly.
- Blocking inside a coroutine with `Thread.sleep` or `.blocking` calls.
- Launching coroutines in `GlobalScope`.
- Misusing `apply`/`also`/`run`/`let` so the intent disappears.
- Forgetting that `==` is structural but `===` is reference.

## 7. Best practices in 2026

- Prefer `val`, immutable data classes and expression-bodied functions.
- Use structured concurrency: `coroutineScope`, `supervisorScope`, and cancellable work.
- Model results with sealed classes or `Result` instead of exceptions everywhere.
- Use `require`/`check` for preconditions and fail early.
- Write tests with JUnit 5, Kotest and Turbine for flows.
- Format with ktfmt or ktlint; keep detekt in CI.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Build | Gradle (Kotlin DSL), Maven |
| Android | Jetpack Compose, AndroidX |
| Backend | Ktor, Spring Boot, http4k |
| Async | kotlinx.coroutines, Flow |
| Multiplatform | Kotlin Multiplatform, Compose Multiplatform |
| Test / lint | JUnit 5, Kotest, detekt, ktlint |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Kotlin idiom: null safety, data classes, extension functions and coroutines | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you build Android apps, JVM services with less boilerplate than Java, or share code across platforms.
- **Avoid when:** iOS-only or web-frontend-only work, or environments where only Java tooling is allowed.
- **Compared with:** more concise and safer than Java; less mature than Java in backend libraries; similar in spirit to Swift.
