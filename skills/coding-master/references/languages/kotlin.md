# Kotlin

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm (object-oriented plus functional), statically typed, nominal. Nullability is part of the type: `String` cannot hold null, `String?` cannot be dereferenced without a check. Smart casts, sealed hierarchies, inline functions with `reified` type parameters |
| Runtime or VM | JVM first-class (HotSpot), compiled to the same bytecode shape as Java. Also Kotlin/Native (LLVM, ahead-of-time), Kotlin/JS, and Kotlin/Wasm |
| Package and build tool | Gradle with the Kotlin DSL (`build.gradle.kts`), always invoked through `./gradlew`. Maven works but is rare in new projects. Dependencies published to Maven Central, resolved through a version catalog |
| Test runner | `kotlin.test` mapped onto JUnit 5; Kotest for richer assertions and property tests; `kotlinx-coroutines-test` (`runTest`, virtual time) for suspend code; Turbine for `Flow` |
| Linter | detekt (complexity, smells, formatting rules), plus Android Lint on Android. Compiler warnings with `allWarningsAsErrors` |
| Formatter | ktlint (or ktfmt). Neither is bundled; both run as Gradle tasks |
| Debugger | IntelliJ IDEA / Android Studio debugger over JDWP; `./gradlew run --debug-jvm` suspends before `main` on port 5005 |
| Profiler | JFR (`-XX:StartFlightRecording`), async-profiler, IntelliJ profiler for CPU and allocations. JMH through the `kotlinx-benchmark` plugin for microbenchmarks |
| Release cadence | Language releases roughly every four to six months on a `2.x` line, with the K2 compiler as the default since 2.0 (May 2024). Check the current release before bumping the plugin version |
| Where it is used | Android UI and infrastructure, backend services on Spring Boot and Ktor, Gradle build logic (Kotlin DSL), data pipelines, and shared business logic in Kotlin Multiplatform projects |
| File and entry point | `.kt` sources; `fun main()` at top level, compiled to a facade class named after the file (`MainKt`). `.kts` for scripts and Gradle build files |
| Interop | Two-way with Java on the JVM (annotations, generics, checked exceptions), with Objective-C/Swift on Apple targets, and with JavaScript/TypeScript on JS |

## Snapshot

Kotlin is statically and nominally typed like Java, but it folds nullability into the type system. `String` cannot hold null and `String?` cannot be dereferenced without a check; the compiler's smart casts track those checks through `if`, `?:`, `is`, `requireNotNull` and `checkNotNull`. That removes the largest single class of JVM runtime failure, provided the value did not arrive from Java — a Java method's return is a *platform type* `String!`, which accepts both and blows up at the use site.

On the JVM it compiles to the same bytecode contract as Java, which is why the ecosystem is free: any Java library is callable, Spring and JUnit work unchanged, and the JIT does not care which compiler produced the class file. Generics are erased exactly as in Java, with one exception: inside an `inline` function, a `reified` type parameter is substituted at the call site, so an `inline` function with a `reified` type parameter can see `T::class` — something Java cannot express without passing a `Class` object.

Memory is the JVM's: generational collectors, no manual free, `AutoCloseable` and `use {}` for anything holding an OS handle. Kotlin/Native is different — reference counting with a cycle collector, no JIT, and immutability rules across threads that used to be strict and are now relaxed by the new memory manager.

Concurrency is coroutines: `suspend` functions compiled to state machines with a `Continuation`, scheduled on dispatchers that sit on top of threads. Structured concurrency means a scope cannot complete before its children, so cancellation propagates downward and failure propagates upward. `Flow` is the cold-stream counterpart to `Sequence`, with backpressure and cancellation built in.

Today it is the default language for Android UI and much of Android infrastructure, a common choice for backend services, the language of Gradle build logic, and the shared-code layer in Kotlin Multiplatform projects that ship one `commonMain` to Android, iOS, web and desktop.

## Language tour

**Nullability is enforced, not annotated.** `?.`, `?:`, `?.let`, `requireNotNull` and `checkNotNull` are the tools; `!!` is the escape hatch that converts a compile-time guarantee into a runtime exception.

```kotlin
fun describe(name: String?): String {
    val trimmed = name?.trim() ?: return "anonymous"
    return "hello, $trimmed"          // smart cast: trimmed is String here
}
```

**Data classes generate `equals`, `hashCode`, `toString`, `copy`, and `componentN`.** They are for carriers. Note that an `Array` property breaks `equals`, because arrays compare by identity.

**Sealed hierarchies plus exhaustive `when` turn a forgotten branch into a compile error.** This is the single most valuable pattern in the language for state.

```kotlin
sealed interface Payment {
    data class Card(val last4: String) : Payment
    data class Upi(val vpa: String) : Payment
    data object Cash : Payment
}

fun label(p: Payment): String = when (p) {          // no else: adding a subtype breaks the build
    is Payment.Card -> "card ****${p.last4}"
    is Payment.Upi -> "upi ${p.vpa}"
    Payment.Cash -> "cash"
}
```

**Extension functions are static dispatch with receiver syntax.** They do not add members, are resolved at compile time by the static type, and cannot be overridden. A member function with the same signature always wins, which is a common source of "my extension is not being called".

**Lambdas and higher-order functions are objects unless inlined.** `inline` removes the allocation and enables `reified` and non-local `return`; it also duplicates the body at every call site.

```kotlin
inline fun measure(block: () -> Unit): Long {
    val t0 = System.nanoTime()
    block()                            // non-local return is legal here
    return System.nanoTime() - t0
}
```

## Project structure

```text
app/
├── settings.gradle.kts             project name, included modules, pluginManagement repositories
├── build.gradle.kts                plugins, dependencies, compilerOptions
├── gradle/libs.versions.toml       version catalog: every dependency version in one place
├── gradle/wrapper/gradle-wrapper.properties   pins the Gradle version
├── gradlew  gradlew.bat            wrapper scripts; always these, never a global gradle
├── src/main/kotlin/com/acme/       production code; package matches the directory path
│   └── rates/RateService.kt
├── src/main/resources/             classpath resources (logback.xml, db/migration, templates)
├── src/test/kotlin/com/acme/       tests, mirroring the main package tree
├── src/test/resources/             fixtures visible only to tests
└── build/                          compiled output and reports; never committed
```

A Multiplatform project replaces `src/main/kotlin` with source sets:

The four placements beginners get wrong:

- Sources dropped into `src/main/java`. They compile, but detekt's and ktlint's default source sets look at `src/main/kotlin`, so the new file silently escapes linting.
- Resources placed beside the `.kt` files, where they are not on the classpath and `getResource` returns null.
- A test helper put in `main`, so it ships in the artifact and drags test-only dependencies into production.
- In a Multiplatform project, a JVM-only API from `java.*` used in `commonMain`, which fails only when the JS or Native target compiles — often in CI, hours later.

## Toolchain

```bash
 # create
gradle init --type kotlin-application --dsl kotlin --test-framework junit-jupiter --package com.acme
 # or generate at start.spring.io / start.ktor.io and unzip; commit ./gradlew either way
```

```kotlin
// build.gradle.kts - the parts that matter
plugins {
    kotlin("jvm") version "2.2.0"          // 2.2.x line; check the current release
    application
}

kotlin {
    jvmToolchain(21)                        // compiles and runs on 21, regardless of JAVA_HOME
    compilerOptions {
        allWarningsAsErrors.set(true)       // warnings are defects
        freeCompilerArgs.add("-Xjvm-default=all")
    }
}

application { mainClass.set("com.acme.rates.MainKt") }

dependencies {
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-core:1.10.2")
    testImplementation(kotlin("test"))
    testImplementation("org.jetbrains.kotlinx:kotlinx-coroutines-test:1.10.2")
}

tasks.test { useJUnitPlatform() }
```

```toml
 # gradle/libs.versions.toml
[versions]
kotlin = "2.2.0"
coroutines = "1.10.2"

[libraries]
coroutines-core = { module = "org.jetbrains.kotlinx:kotlinx-coroutines-core", version.ref = "coroutines" }
coroutines-test = { module = "org.jetbrains.kotlinx:kotlinx-coroutines-test", version.ref = "coroutines" }

[plugins]
kotlin-jvm = { id = "org.jetbrains.kotlin.jvm", version.ref = "kotlin" }
```

The catalog is worth the five minutes: it puts every version in one file, makes `libs.coroutines.core` autocomplete in the IDE, and turns "which version of coroutines are we on" into a single grep.

```bash
 # dependencies
./gradlew dependencies --configuration runtimeClasspath
./gradlew dependencyInsight --dependency kotlinx-coroutines-core --configuration runtimeClasspath

 # build and type-check (there is no separate type-checker: the compiler is it)
./gradlew compileKotlin                # main sources only
./gradlew compileTestKotlin
./gradlew build -x test                # assemble without running tests
kotlinc src/main/kotlin -include-runtime -d app.jar    # without Gradle

 # run
./gradlew run --args="--port 8080"
./gradlew installDist && build/install/app/bin/app
java -jar app.jar
kotlin scratch.kts                     # script, no build

 # test
./gradlew test
./gradlew test --tests "com.acme.RateServiceTest"
./gradlew test --tests "com.acme.RateServiceTest.caches a successful fetch"
./gradlew test --rerun-tasks           # when Gradle says UP-TO-DATE and you do not believe it

 # lint and format
./gradlew detekt
./gradlew ktlintCheck
./gradlew ktlintFormat                 # rewrite in place
ktlint --format 'src/**/*.kt'          # standalone
detekt --input src/main/kotlin --config config/detekt/detekt.yml

 # debug
./gradlew run --debug-jvm              # waits for a debugger on port 5005
java -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005 -jar app.jar
java -Dkotlinx.coroutines.debug -jar app.jar     # coroutine names and ids in stack traces
jcmd $PID Thread.print
```

Two Gradle habits that save hours. `--rerun-tasks` when a test result looks stale, because Gradle's up-to-date checks are per-task and a changed resource can leave a test task marked current. `./gradlew build --scan` (or `--info` on a single task) when a dependency resolution error names three versions and no obvious culprit.

## Idioms that matter

- **`val` by default, `var` only where reassignment is the point.** A `val` reference cannot be rebound, which removes a whole class of "who changed this" bugs.
- **`data class` for carriers, `sealed interface` plus exhaustive `when` for state.** The sealed hierarchy turns a forgotten branch into a compile error; without it, `when` falls through to `else` silently.
- **Never `!!`.** It converts a compile-time guarantee into a runtime `NullPointerException`. Use `?:` with a fallback, `?.let`, or `requireNotNull(x) { "context" }` so the failure names its cause.
- **Treat every Java return value as nullable.** Kotlin cannot see Java nullability unless the Java side is annotated (`@Nullable`, `@NonNull`, or a JSpecify `@NullMarked` package), so a platform type accepts both and fails at the use site.
- **Structured concurrency: create coroutines inside a scope that owns them** (`coroutineScope`, `viewModelScope`, `supervisorScope`). `GlobalScope.launch` has no owner, so nothing awaits it, nothing cancels it, and its exceptions go nowhere.
- **`withContext(Dispatchers.IO)` around blocking calls**, never a blocking call on `Dispatchers.Default` or `Main`: a dispatcher has a fixed number of threads, and one blocked thread is one fewer for every other coroutine.
- **Rethrow `CancellationException`.** `catch (e: Exception)` in a coroutine swallows cancellation, and the coroutine then keeps running after its parent has given up.
- **`supervisorScope` when one child's failure must not cancel its siblings**, plain `coroutineScope` when the work is all-or-nothing.
- **`Mutex` and `StateFlow`/`SharedFlow` for shared mutable state between coroutines.** `synchronized` blocks a thread and cannot contain a suspension point.
- **`@JvmStatic`, `@JvmOverloads`, `@JvmField`, `@Throws`, `@JvmName` at a Java-facing boundary.** Without them a Java caller sees companion-object indirection, no default-argument overloads, and no checked-exception signature.

## Coroutines in practice

A `suspend` function is a function that may pause; the compiler rewrites it into a state machine with a `Continuation`, so there is no thread blocked while it waits. Three rules cover most production incidents.

**One: a coroutine needs an owner.** `launch` inside a `CoroutineScope` returns a `Job`; the scope does not complete until its children do, and cancelling the scope cancels them.

```kotlin
class PriceCache(private val client: HttpClient, private val scope: CoroutineScope) {
    private val _prices = MutableStateFlow<Map<String, Double>>(emptyMap())
    val prices: StateFlow<Map<String, Double>> = _prices.asStateFlow()

    fun start(symbols: List<String>) {
        scope.launch {
            symbols.forEach { s ->
                val p = withContext(Dispatchers.IO) { client.getDouble(s) }
                _prices.update { it + (s to p) }
            }
        }
    }
}
```

`StateFlow.update {}` is atomic and takes a lambda, so two coroutines updating concurrently cannot lose a write the way `value = value + x` can.

**Three: timeouts and failures are part of the type of the work.** `withTimeout` throws `TimeoutCancellationException` (a `CancellationException`, so it propagates like cancellation), while `withTimeoutOrNull` returns null — pick deliberately, because the first one cancels siblings in a `coroutineScope` and the second does not.

```kotlin
suspend fun fetchOrNull(call: suspend () -> String): String? =
    withTimeoutOrNull(2_000) {
        try { call() } catch (e: CancellationException) { throw e } catch (e: Exception) { null }
    }
```

`Flow` is the streaming counterpart: cold, sequential, cancellable, with `flowOn` moving upstream work to another dispatcher and `buffer`/`conflate` controlling backpressure.

```kotlin
fun poll(client: HttpClient, symbol: String): Flow<Double> = flow {
    while (true) {
        emit(client.getDouble(symbol))
        delay(5_000)
    }
}.flowOn(Dispatchers.IO).conflate()
```

`conflate` keeps only the newest value when the collector is slow, which is right for a price ticker and wrong for an audit log. For the audit log, use `buffer(64)` and accept the memory, or write to a `Channel` with a bounded capacity and a documented overflow policy.

## Multiplatform targets

Kotlin Multiplatform compiles one `commonMain` source set for several targets. The mechanism is `expect`/`actual`: `commonMain` declares a function, each platform source set provides the implementation.

```kotlin
// commonMain
expect fun platformName(): String
expect class Clock() { fun nowMillis(): Long }

// jvmMain
actual fun platformName(): String = "JVM ${System.getProperty("java.version")}"
actual class Clock actual constructor() { actual fun nowMillis(): Long = System.currentTimeMillis() }

// iosMain
actual fun platformName(): String = "iOS"
actual class Clock actual constructor() { actual fun nowMillis(): Long = kotlinx.datetime.Clock.System.now().toEpochMilliseconds() }
```

The target matrix in the build file:

```kotlin
kotlin {
    jvmToolchain(17)
    androidTarget()
    listOf(iosArm64(), iosSimulatorArm64(), iosX64()).forEach {
        it.binaries.framework { baseName = "shared"; isStatic = true }
    }
    js(IR) { browser(); nodejs() }
    wasmJs { browser() }
    linuxX64()
    sourceSets {
        commonMain.dependencies { implementation(libs.coroutines.core) }
        commonTest.dependencies { implementation(kotlin("test")) }
    }
}
```

What actually bites on a multiplatform project:

- **The dependency must support every target.** A JVM-only library in `commonMain` compiles on the JVM and fails on `iosArm64` with an unresolved-reference error that names no useful cause. Check a library's target list before adding it.
- **`commonMain` cannot use `java.*`, `kotlin.jvm.*`, threads, or file I/O.** Use `kotlinx-datetime` for dates, `kotlinx-io` or okio for files, `kotlinx-coroutines` for concurrency, and `expect`/`actual` for the rest.
- **Tests split by need.** `commonTest` runs everywhere and is slow to iterate; `jvmTest` is fast and can use JUnit and MockK. Put behaviour in `commonTest`, platform quirks in the platform test set.

## Common tasks, with code

A complete small program: fetch rates through a caching service, with a timeout and an exhaustive result type.

```kotlin
// src/main/kotlin/com/acme/rates/RateService.kt
package com.acme.rates

import kotlinx.coroutines.*
import kotlinx.coroutines.flow.*
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock

data class Rate(val pair: String, val value: Double, val asOf: Long)

sealed interface RateResult {
    data class Ok(val rate: Rate) : RateResult
    data class Failed(val reason: String) : RateResult
}

fun interface RateSource {
    suspend fun fetch(pair: String): Rate
}

class RateService(
    private val source: RateSource,
    private val timeoutMs: Long = 2_000,
) {
    private val cache = mutableMapOf<String, Rate>()
    private val mutex = Mutex()

    suspend fun rate(pair: String): RateResult {
        mutex.withLock { cache[pair] }?.let { return RateResult.Ok(it) }

        val fetched = try {
            withTimeoutOrNull(timeoutMs) { source.fetch(pair) }
        } catch (e: CancellationException) {
            throw e                                   // never swallow cancellation
        } catch (e: Exception) {
            return RateResult.Failed("fetch failed: ${e.message}")
        } ?: return RateResult.Failed("timeout after ${timeoutMs}ms")

        mutex.withLock { cache[pair] = fetched }
        return RateResult.Ok(fetched)
    }

    fun rates(pairs: List<String>): Flow<Pair<String, RateResult>> = flow {
        for (p in pairs) emit(p to rate(p))
    }.flowOn(Dispatchers.IO)
}

fun main() = runBlocking {
    val source = RateSource { pair -> Rate(pair, 1.0850, System.currentTimeMillis()) }
    val svc = RateService(source)

    svc.rates(listOf("EURUSD", "GBPUSD")).collect { (pair, result) ->
        when (result) {
            is RateResult.Ok -> println("%-7s %.5f".format(pair, result.rate.value))
            is RateResult.Failed -> println("$pair failed: ${result.reason}")
        }
    }
}
```

`fun interface` makes `RateSource` a SAM type, so the lambda in `main` is legal. The `when` over the sealed `RateResult` has no `else`, so adding a subtype is a compile error rather than a silent fall-through.

## Testing and CI

```kotlin
// src/test/kotlin/com/acme/rates/RateServiceTest.kt
package com.acme.rates

import kotlinx.coroutines.delay
import kotlinx.coroutines.test.runTest
import kotlin.test.*

class RateServiceTest {
    @Test
    fun `caches a successful fetch`() = runTest {
        var calls = 0
        val source = RateSource { pair -> calls++; Rate(pair, 1.0850, 0L) }
        val svc = RateService(source)

        assertEquals(RateResult.Ok(Rate("EURUSD", 1.0850, 0L)), svc.rate("EURUSD"))
        assertIs<RateResult.Ok>(svc.rate("EURUSD"))
        assertEquals(1, calls)                       // second call hit the cache
    }

    @Test
    fun `slow source becomes a failure, not a hang`() = runTest {
        val slow = RateSource { pair -> delay(10_000); Rate(pair, 0.0, 0L) }
        val svc = RateService(slow, timeoutMs = 500)

        val result = svc.rate("EURUSD")
        assertIs<RateResult.Failed>(result)          // virtual time: this returns instantly
    }
}
```

`runTest` skips delays by advancing virtual time, so a test for a 10-second timeout finishes in microseconds. That only works if the code under test uses `delay`/`withTimeout` and not `Thread.sleep` — a `Thread.sleep` in a coroutine blocks the test dispatcher and the suite takes the full ten seconds.

```yaml
 # .github/workflows/ci.yml
name: CI
on: [push, pull_request]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '21'
      - uses: gradle/actions/setup-gradle@v4
      - run: ./gradlew build ktlintCheck detekt
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: test-report
          path: build/reports/tests
```

Cache is handled by `setup-gradle`, which keys on the wrapper checksum and the catalog. Add `--configuration-cache` to CI builds once the build is clean; it makes repeat builds markedly faster and fails loudly on tasks that read the environment.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `!!` on a nullable from outside the module | `NullPointerException` with no message at the use site | `?:`, `?.let`, or `requireNotNull(x) { "reason" }` |
| Java platform type treated as non-null | NPE deep inside a call that "obviously" returned a value | Annotate the Java side, or declare the Kotlin type nullable and handle it |
| `GlobalScope.launch` | Work survives screen or request teardown; failures vanish | A scope tied to the caller: `coroutineScope`, `viewModelScope`, `SupervisorJob` |
| `runBlocking` in application code | Thread starvation and deadlock under load; fine in `main` and tests only | Suspend all the way up, or `runBlocking` only at the outermost edge |
| Blocking call on `Dispatchers.Default`/`Main` | The whole dispatcher stalls; unrelated coroutines time out | `withContext(Dispatchers.IO)`; never `Thread.sleep` in a coroutine |
| `catch (e: Exception)` inside a coroutine | Cancellation is swallowed; work continues after the parent is gone | Rethrow `CancellationException`; catch only what you handle |
| Mutable shared state across coroutines | Lost updates that appear only under concurrency | `Mutex`, `StateFlow.update {}`, `AtomicInteger`, or confine to one dispatcher |
| `lateinit` never assigned | `UninitializedPropertyAccessException` on first read | Constructor parameter, `by lazy`, or a nullable with an explicit check |
| `data class` with an `Array` property | `equals`/`hashCode` compare arrays by identity, so map lookups fail | Use `List`, or write `equals`/`hashCode` with `contentEquals` |
| `==` on `Double`/`Float` | Comparisons that fail for values that should be equal | Epsilon comparison, or `BigDecimal`/integer minor units |
| Immutable collection mutated | `UnsupportedOperationException` from `listOf`/`mapOf` | `toMutableList()`, `mutableListOf()` |
| JVM signature clash | `Platform declaration clash: ... have the same JVM signature` | `@JvmName` on one of them |

## Debugging

Attach with `./gradlew run --debug-jvm` (suspends before `main` on port 5005) or a remote JDWP configuration against a running JVM. IntelliJ steps through `suspend` functions and shows the coroutine panel with each live coroutine's state. Add `-Dkotlinx.coroutines.debug` to get `at com.acme.Repo.fetch(Repo.kt:22) [Dispatchers.IO @coroutine#3]` in traces — the coroutine id is what lets you tell two concurrent requests apart in one log.

A Kotlin stack trace carries the same frames as Java plus generated classes: `MainKt` is the file facade, `MainKt$main$1` is a lambda, and `RateService$rate$2.invokeSuspend` is the continuation of a suspend function. Read the first frame in your own package, not the first frame overall. When the trace shows `invokeSuspend` inside `resumeWith`, the exception was thrown inside a coroutine and rethrown on whichever thread resumed it — the useful information is the `Caused by` and the coroutine id, not the resumption frames.

```bash
./gradlew test --tests "com.acme.RateServiceTest" -i      # stdout and stack traces, not just the summary
./gradlew test --rerun-tasks                              # defeat UP-TO-DATE
jcmd $PID Thread.print                                   # which dispatcher threads are blocked
jstack -l $PID > t.txt                                   # same, plus lock ownership
java -Dkotlinx.coroutines.debug -jar app.jar              # name coroutines in traces
jcmd $PID JFR.start duration=60s filename=rec.jfr        # then open in JMC or IntelliJ
```

Three tells that identify the usual culprit:

- A coroutine that never completes usually has no `join`/`await` on its `Job`, or runs on a single-threaded dispatcher that something else is blocking.
- A trace full of `invokeSuspend`/`resumeWith` with no frame of yours means the exception came from a `launch` whose parent is not watching. Switch to `async` and `await` it, or add a `CoroutineExceptionHandler` so you can see it.
- An NPE with no message in Kotlin code is almost always `!!` or a platform type. Search the file for `!!` before reading the logic.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `NullPointerException: Parameter specified as non-null is null` | A Java or reflection call passed null into a non-null Kotlin parameter | Fix the caller, or accept `String?` and validate at the boundary |
| `NullPointerException` at a line containing `!!` | Your own assertion fired; the value really was null | Replace `!!` with `?:`/`requireNotNull` and a message |
| `UninitializedPropertyAccessException: lateinit property x has not been initialized` | A `lateinit` field read before assignment (often a lifecycle ordering bug) | Constructor injection, `by lazy`, or a nullable with a check |
| `Unresolved reference: x` | Missing import, missing dependency, or a typo in the receiver | Add the import or dependency; check `./gradlew dependencies` |
| `Smart cast to 'X' is impossible, because 'v' is a mutable property` | The compiler cannot prove the value did not change between check and use | Copy to a local `val`, then check and use the local |
| `Platform declaration clash: The following declarations have the same JVM signature` | Two functions differ only by generic type or nullability, which erase to one signature | `@JvmName("other")` on one |
| `Cannot inline bytecode built with JVM target 17 into bytecode that is being built with JVM target 1.8` | Kotlin and Java targets differ across modules | Set both to the same `jvmTarget`, or use `jvmToolchain` everywhere |
| `IllegalStateException: Module with the Main dispatcher had failed to initialize` | `Dispatchers.Main` used off Android or without the test module | Use `runTest`; provide the main dispatcher with `Dispatchers.setMain` |
| `JobCancellationException` with `Parent job is Cancelling` | A sibling or parent failed and cancelled the scope | Use `supervisorScope` for independent work; find the original failure |
| `UnsupportedOperationException` on `add`/`remove` | Mutation of `listOf`/`mapOf`/`setOf` | `toMutableList()` or `mutableListOf()` |

## Performance

Cost on the JVM concentrates in allocation and GC churn, boxing of primitives in generic and functional code, blocking calls that hold dispatcher threads, and I/O round trips. Kotlin adds its own taxes: every non-`inline` lambda is an object, a `Sequence` chain allocates a state machine per element, and a `List` of `Int` is a list of boxed `Integer`.

Measure first: a JFR recording or an async-profiler flame graph of a realistic run, plus allocation profiling. Microbenchmarks need JMH through the `kotlinx-benchmark` plugin — a `measureTimeMillis` loop measures JIT warm-up and dead-code elimination.

Wins, in order:

1. Fix the N+1 query or the per-item remote call; batch it. Nothing else competes with this.
2. Take blocking work off the dispatchers (`Dispatchers.IO`, or a bounded dispatcher sized to the downstream limit) so latency stops queueing behind a saturated pool.
3. Replace boxed collections with primitive arrays in numeric hot loops: `IntArray`, `LongArray`, `DoubleArray` remove boxing on every element.
4. Make hot higher-order functions `inline` so the lambda is inlined away and `reified` becomes usable; do not inline large functions, since it duplicates bytecode and hurts the JIT's inlining budget.
5. Use `Sequence` or iterator-style processing for large or streaming data instead of building an intermediate list per step.
6. Bound every cache and every buffer; an unbounded `Map` or `Channel` is a memory leak with a delay fuse.
7. Build strings with `buildString {}`, and use a parameterised logger call rather than interpolation in a hot path.
8. Only then tune the JVM (collector choice, heap sizing), confirmed against GC logs.

The common waste of time: adding `inline` to every function "for speed" and micro-benchmarking without JMH. Inlining mostly helps small higher-order functions; elsewhere it increases bytecode size and can make things slower.

## Where it hurts at scale

- **Build times.** Gradle plus the Kotlin compiler is slow on large multi-module builds, and annotation processors (kapt) make it much worse. Use KSP instead of kapt, enable the configuration cache and build cache, and keep module count deliberate — more modules help parallelism up to a point and then the configuration phase dominates.
- **Binary compatibility.** A Kotlin library's ABI includes generated `$default` methods, companion accessors and `@Metadata`; changing a default parameter value or the nullability of a parameter breaks binary compatibility without breaking source compatibility. Use `binary-compatibility-validator` and commit the `.api` dump.
- **Coroutine debugging at scale.** A production trace with thousands of coroutines is unreadable without names; set `CoroutineName("request-$id")` at the entry point and log the job hierarchy when something hangs.
- **Multiplatform build matrix.** Each target multiplies CI time. Publish only the targets you support, cache the Kotlin/Native toolchain (it downloads a compiler and a sysroot), and keep `commonTest` small enough to run everywhere.
- **Version skew.** Kotlin, coroutines, serialization and the Compose compiler must be compatible. The catalog plus the Kotlin release notes' compatibility table is the only reliable source; a mismatched Compose compiler produces an error that names neither library.

## Security

- **SQL built with string templates.** `"SELECT * FROM users WHERE id = $id"` is injection; Kotlin makes it look like safe interpolation. Use parameterised queries (`?`/`:id` bindings, Exposed's parameterised DSL), never interpolate identifiers.
- **Hardcoded secrets in `build.gradle.kts`, `BuildConfig` or `gradle.properties`.** They end up in the APK, the jar and git history. Use environment variables or a secrets manager injected at build or run time, and rotate anything already committed.
- **Android components exported without need.** `android:exported="true"` on an activity, service or receiver lets any app on the device invoke it, and intent redirection then reaches internal screens. Keep `exported="false"` unless a documented contract requires it, and validate every incoming intent.
- **WebView bridges.** `addJavascriptInterface` exposes Kotlin objects to page JavaScript; with untrusted content that is arbitrary code execution. Load only first-party or allowlisted origins and avoid the bridge.
- **Java deserialisation through interop.** Kotlin calling `ObjectInputStream` inherits Java's gadget-chain RCE. Use JSON with an explicit schema; never deserialise untrusted bytes.

## Review checklist

1. No `!!` in the diff without a comment proving non-nullness, and none at all on values from outside the process.
2. Coroutines are launched in a scope with a lifetime: no `GlobalScope`, no `runBlocking` in application code, no `launch` whose failure nobody observes.
3. No blocking call on `Dispatchers.Default` or `Main`; no suspension point inside a `synchronized` block.
4. `catch` blocks either handle or rethrow; `CancellationException` is never swallowed.
5. `when` over a sealed type has no `else`, so adding a subtype breaks the build instead of the logic.
6. Immutable data by default: `val`, read-only collections in public signatures, no `var` properties in a `data class` unless mutation is intended.
7. Money is `BigDecimal` (compared with `compareTo`) or `Long` minor units; no `Double` arithmetic on currency or timestamps.
8. Every Java-facing class carries the interop annotations it needs (`@JvmStatic`, `@JvmOverloads`, `@Throws`) and is covered by a test that calls it from the boundary.
9. No secrets in build files or `BuildConfig`; no secrets logged.
10. detekt and ktlint are clean, and warnings are errors in the build.
11. New dependencies are pinned in the version catalog, come from `mavenCentral`/`google()`, and support every configured target.
12. Tests cover the failure path — timeout, null, empty, cancellation — not just the happy path.

## Primary sources and version checks

- [Kotlin documentation home](https://kotlinlang.org/docs/home.html)
- [Kotlin releases and what's new](https://kotlinlang.org/docs/releases.html)
- [Coroutines guide](https://kotlinlang.org/docs/coroutines-guide.html)
- [Kotlin Multiplatform documentation](https://kotlinlang.org/docs/multiplatform.html)
- [Configure a Gradle project](https://kotlinlang.org/docs/gradle-configure-project.html)
- [Kotlin coding conventions](https://kotlinlang.org/docs/coding-conventions.html)
- [Kotlin API guidelines for library authors](https://kotlinlang.org/docs/api-guidelines.html)
- [Kotlin releases on GitHub](https://github.com/JetBrains/kotlin/releases)
- [kotlinx.coroutines releases](https://github.com/Kotlin/kotlinx.coroutines/releases)
