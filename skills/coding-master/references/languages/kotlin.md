# Kotlin

## Snapshot
Statically typed on the JVM (also Native/JS), null-safety in the type system (`String?` vs `String`), coroutines for async, data classes, sealed classes, extension functions. Interoperates with Java, which means Java's nullability is invisible unless annotated — treat every Java return value as nullable.

## Layout and commands
```
build.gradle.kts            build (or pom.xml)
src/main/kotlin/...         code
src/test/kotlin/...         tests
gradle/wrapper/             use ./gradlew, never a global gradle
```
```bash
./gradlew build
./gradlew test
./gradlew ktlintFormat detekt
./gradlew dependencies
./gradlew run --args="..."
./gradlew installDist
```

## Idioms that matter
- `val` by default, `var` when needed. Immutable collections (`listOf`, `mapOf`) unless mutation is required.
- `data class` for carriers; `sealed interface`/`sealed class` + exhaustive `when` for state.
- Nullability: `?.`, `?:`, `?.let`, `requireNotNull` at boundaries. `!!` is a defect marker — every `!!` needs a reason it cannot be null.
- Scope functions: `let` (transform/nullable), `apply` (configure), `also` (side effect), `run` (compute), `with` (grouped calls). Do not nest them.
- Coroutines: `suspend` functions, `coroutineScope`, structured concurrency. Never `GlobalScope`; never block inside a coroutine (`withContext(Dispatchers.IO)`).
- Extension functions for utility, but not to hide a bad design in another module.
- `Sequence` for lazy chains over large collections; `List` for small ones.
- `Result`/sealed error types or exceptions — pick one per layer and be consistent.
- `@JvmStatic`, `@JvmOverloads` when the Java side must call it comfortably.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `!!` on a nullable | `NullPointerException` at runtime | `?:`, `?.let`, or fail with `requireNotNull` and a message |
| Platform type from Java | silent NPE | annotate the Java side, or treat as nullable |
| `GlobalScope.launch` | work outlives its scope, lost errors | `viewModelScope`/`coroutineScope`, structured |
| Blocking in a coroutine | stalled dispatcher | `withContext(Dispatchers.IO)` |
| `runBlocking` in production | thread starvation | suspend all the way |
| Mutable shared state in a coroutine | race | `Mutex`, `StateFlow`, confinement |
| `==` on `Float`/`Double` | false negatives | tolerance compare |
| `BigDecimal` equality | scale-sensitive | `compareTo` |
| Lateinit uninitialised | `UninitializedPropertyAccessException` | `by lazy`, nullable, or constructor |
| Java interop generics | `ClassCastException` | explicit types at the boundary |
| `listOf` mutated via cast | `UnsupportedOperationException` | `toMutableList()` |
| Non-exhaustive `when` after adding a subtype | compile error or wrong branch | sealed + `when` without `else` |

## Debugging
IDE debugger with coroutine-aware stepping; `kotlinx-coroutines-debug` (`-Dkotlinx.coroutines.debug`) prints coroutine names in stack traces. `jstack` for a hang. A coroutine that never completes is usually a missing `join`/`await`, a dispatcher with one thread, or an exception swallowed by a `launch` (use `CoroutineExceptionHandler` or `async` + `await`). `./gradlew test --tests "pkg.Class.method"` for one test.

## Error decoder
`NullPointerException` with `!!` in the trace → the assertion you wrote. `UninitializedPropertyAccessException` → `lateinit`. `Unresolved reference` → missing import/dependency. Gradle `Could not resolve` → repository/auth/network. Full table: `../core/error-message-decoder.md`.

## Performance
JVM rules apply: warm up, JMH for microbenchmarks. Wins: sequences for large lazy chains, avoid boxing (`IntArray` over `List<Int>` in hot loops), `inline` for higher-order hot functions, `StringBuilder`, coroutines instead of thread-per-request, connection pooling, `Dispatchers.IO` sized for the workload.

## Review checklist
1. No `!!` without a comment proving non-nullness.
2. Coroutines scoped and structured; no `GlobalScope`, no `runBlocking` in production.
3. `sealed` + exhaustive `when` for state, no silent `else`.
4. Immutable data by default; mutable only where justified.
5. `val` over `var`; no public mutable collections.
6. Money as `BigDecimal` (or `Long` minor units) compared with `compareTo`.
7. Java interop boundaries annotated and tested.
8. ktlint + detekt clean.
