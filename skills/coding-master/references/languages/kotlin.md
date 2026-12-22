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
| Release cadence | Language releases roughly every four to six months on a `2.x` line, with the K2 compiler as the default since 2.0 (May 2024). 2.4.0 shipped in June 2026 and 2.5.0 in December 2026, so 2.5.x is the current line as of late 2026 — check the current release before bumping the plugin version |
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

## Java interop in detail

Java interop is not a feature you opt into; it is the ground the language stands on. Four things decide whether the boundary is pleasant or a source of production incidents.

**Platform types are the hole in null safety.** A Java method's return type is `String!` — assignable to both `String` and `String?`, with no check either way. The fix is on the Java side: `@Nullable`/`@NonNull` (JSpecify, JetBrains, AndroidX, or a `@NullMarked` package). Since 2.3.20 the compiler also honours Vert.x's `@Nullable` and Java's `@Unmodifiable`/`@UnmodifiableView` for collections. Where you cannot annotate, declare the Kotlin side nullable and validate once at the edge.

**Declaration-site variance replaces use-site wildcards.** `List<out T>` in Kotlin compiles to `List<? extends T>` for a Java caller; `Comparator<in T>` to `<? super T>`. When a Java signature needs a wildcard Kotlin would not generate, `@JvmSuppressWildcards` and `@JvmWildcard` are the override, and `MutableList<Foo>` in a parameter becomes invariant `List<Foo>` — which is the usual cause of "Java cannot call this method".

**Read-only is a Kotlin concept, not a runtime one.** `List<String>` is `java.util.List` at run time; Java code can `add` to it and get away with it until something else breaks. Public APIs that must not be mutated take `List` in Kotlin and defensively copy at the boundary when the caller is Java.

**Annotations decide what the Java caller sees.**

```kotlin
class Rates @JvmOverloads constructor(
    @JvmField val base: String,
    private val timeoutMs: Long = 2_000,
) {
    companion object {
        @JvmStatic fun default(): Rates = Rates("EUR")     // no Companion. indirection
        @JvmField val EMPTY = Rates("")
    }

    @Throws(IOException::class)                             // a real checked exception in Java
    @JvmName("fetchRate")                                   // avoid a clash after erasure
    fun fetch(pair: String): Double = 1.0
}

@JvmInline value class RateId(val raw: String)              // methods get name-mangled
```

From Java, `RateId` methods appear as `getRaw-<hash>()` because the compiler mangles names to avoid clashes with the underlying type. `@JvmInline value class` is free in Kotlin and awkward in Java, so keep value classes out of a Java-facing API surface, or accept the mangled names.

Two more: a `fun interface` is a SAM type, so `RateSource { pair -> ... }` works from Java as a lambda; and `-Xjvm-default=all` makes interface methods with bodies compile to real `default` methods instead of a `DefaultImpls` class — since 2.2 the equivalent is the default `-jvm-default=enable` mode, and the difference matters the day Java code implements your interface. Kotlin classes are `final` by default — a Java framework that subclasses or proxies them (Spring AOP, Hibernate) needs `all-open` or `open`, and that is a design decision, not a compiler setting.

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

A Multiplatform project replaces `src/main/kotlin` with source sets, and the platform folders hold only what differs:

```text
shared/
├── build.gradle.kts
└── src/
    ├── commonMain/kotlin/        code every target compiles; no java.*, no threads, no files
    ├── androidMain/kotlin/       actual implementations and Android-only dependencies
    ├── iosMain/kotlin/
    ├── jvmMain/kotlin/
    ├── jsMain/kotlin/
    ├── commonTest/kotlin/        runs on every target; keep it fast and platform-free
    └── jvmTest/kotlin/           JUnit, MockK, Testcontainers: the fast inner loop
```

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
        freeCompilerArgs.add("-jvm-default=enable")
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

**Two: never block the thread you are on.** A dispatcher has a fixed number of threads; a `Thread.sleep`, a blocking JDBC call or a `runBlocking` inside a coroutine occupies one of them while doing nothing. On `Dispatchers.Default` that is `max(2, cores)` threads, so a handful of blocked coroutines stops the pool, and the work they are waiting for never gets a thread. `withContext(Dispatchers.IO)` for anything blocking, a bounded `newFixedThreadPoolContext` for a downstream with its own limit, and `runBlocking` only at the outermost edge of `main` or a test.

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

## Ecosystem and libraries

The JVM ecosystem is inherited whole, so the interesting choice is which Kotlin-first library to put on top of it. The table is what a new service or app actually pulls in.

| Need | Library | Note |
|---|---|---|
| HTTP server | Ktor, Spring Boot, http4k, Javalin | Ktor is coroutine-native; Spring Boot has first-class Kotlin support but a blocking core |
| HTTP client | Ktor Client, OkHttp, Retrofit | Retrofit for typed Android APIs, Ktor Client when you already use Ktor |
| JSON | kotlinx-serialization, Moshi, Jackson | Serialization is compile-time and multiplatform; Jackson when a Java stack already uses it |
| Database | Exposed, jOOQ, JDBI, Hibernate/JPA | Exposed is a Kotlin DSL over JDBC; jOOQ gives type-safe SQL for a real schema |
| Connection pool | HikariCP | Still the default; size it to the database, not to the thread count |
| Functional data types | Arrow-kt | `Either`, `Raise`, typed error handling; adopt one style, not both Arrow and exceptions |
| Dates and time | kotlinx-datetime, java.time | `java.time` is correct on the JVM; `kotlinx-datetime` is the multiplatform answer |
| Testing | kotlin.test, JUnit 5, Kotest, MockK, Turbine | MockK handles `final` classes and coroutines where Mockito needs workarounds |
| DI | Koin, Dagger/Hilt, Kodein | Koin is runtime and simple; Hilt is compile-time and enforced |
| Build logic | Gradle Kotlin DSL, `buildSrc`, convention plugins | Build logic in Kotlin is the reason `build.gradle.kts` exists |
| Android UI | Compose, Coil, Room, Navigation | Compose compiler version must match the Kotlin version |
| Multiplatform | Compose Multiplatform, Ktor, SQLDelight, Koin | Check the target list before adding anything to `commonMain` |

Two ecosystem facts worth internalising. **Version alignment is the recurring failure**: Kotlin, `kotlinx-coroutines`, `kotlinx-serialization`, the Compose compiler and the Kotlin Gradle plugin are coupled, and the compatibility table in the release notes is the only reliable source. A mismatched Compose compiler fails with a message naming neither library. **Kotlin libraries are usually thin wrappers over Java ones**, which is good — you inherit the documentation, the security patches and the operational knowledge — but it also means the Kotlin wrapper's release cadence lags the Java library's, and the wrapper is what your build pins.

For a KMP library, the target list is part of its API. A dependency published only for JVM, Android and iOS cannot go in `commonMain` of a project that also builds `wasmJs`; the failure appears at link time on the target you test least. Check the published targets on the artifact page before adding the dependency, not after CI goes red.

## Serialization and data contracts

`kotlinx.serialization` is the default because it is compile-time: the plugin generates a serializer per class, there is no reflection at run time, and it works on Kotlin/Native and JS where reflection does not exist. The alternative, Jackson with `jackson-module-kotlin`, works but needs the module registered and a no-arg path or defaults for every property — a data class without defaults fails on a missing field, which is the trap that produces `MissingKotlinParameterException` in production but not in tests.

```kotlin
// build.gradle.kts
plugins { kotlin("jvm") version "2.3.20"; kotlin("plugin.serialization") version "2.3.20" }
dependencies { implementation("org.jetbrains.kotlinx:kotlinx-serialization-json:1.9.0") }  // check the current release
```

```kotlin
@Serializable
sealed interface Event {
    @Serializable @SerialName("trade") data class Trade(
        val pair: String, val qty: Double, val at: Long,
    ) : Event
    @Serializable @SerialName("heartbeat") data class Heartbeat(val at: Long) : Event
}

val json = Json {
    ignoreUnknownKeys = true      // forward compatibility: a new server field does not break you
    encodeDefaults = false        // keep the wire small; be explicit when you need the field
    explicitNulls = false         // omit nulls rather than writing "field": null
    classDiscriminator = "type"   // sealed polymorphism needs a discriminator key
}

fun parse(line: String): Event = json.decodeFromString(line)
fun render(e: Event): String = json.encodeToString(e)
```

Four rules that keep a schema stable across releases:

- **Add, never repurpose.** A new property with a default value is backward and forward compatible; changing the meaning of an existing name is not, and no serializer setting saves you.
- **Rename with `@SerialName`, not by editing the class.** `@SerialName("qty") val quantity: Double` lets the Kotlin name improve while the wire format stays put.
- **Make a newly required field optional in the decoder first.** Deploy the reader with a default, then start writing the field.
- **Reuse the `Json` instance.** Constructing one per call re-reads configuration; a `Json` is immutable and thread-safe, so a single `val` at the top of the module is correct and cheaper.

`decodeFromStream`/`encodeToStream` avoid materialising the whole document for large payloads, and `JsonElement` is the escape hatch when the shape is genuinely unknown — parse to a tree, inspect, then decode the parts you recognise. A test that feeds a payload with an extra unknown field and asserts it still decodes is the single most valuable test in a service that talks to someone else's API.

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

### A debugging session: the request that never returns

Symptom: `POST /rates` hangs under load, no error, no log line, and a restart clears it for an hour. The service is Ktor with a `Dispatchers.IO` call to a slow upstream.

```bash
$ jcmd 4812 Thread.print > threads.txt
$ grep -A3 'DefaultDispatcher-worker' threads.txt | head -40
"DefaultDispatcher-worker-7" #31 daemon prio=5 os_prio=0 cpu=12.41ms
   java.lang.Thread.State: TIMED_WAITING (parking)
        at kotlinx.coroutines.BlockingCoroutine.joinBlocking(BlockingCoroutine.java:88)
        at kotlinx.coroutines.BuildersKt__BuildersKt.runBlocking(BuildersKt.java:59)
        at com.acme.rates.RateService.load(RateService.kt:41)
```

`runBlocking` inside a `suspend` function, on a dispatcher thread, waiting for a child coroutine that is queued behind it on the same pool. `Dispatchers.Default` has `max(2, cores)` threads; every hung request holds one, and once they are all held nothing else runs — including the coroutines the blocked threads are waiting for. The pool is deadlocked against itself, which is why restarting helps and why the load test that ran with one request at a time never caught it.

```kotlin
// before: blocks a dispatcher thread waiting for a coroutine on that same dispatcher
suspend fun load(pair: String): Double = runBlocking {
    withContext(Dispatchers.Default) { upstream.get(pair) }
}

// after: no bridge, no extra thread, cancellation propagates
suspend fun load(pair: String): Double = withContext(Dispatchers.IO) { upstream.get(pair) }
```

The rest of the session is confirming there is no second cause. `-Dkotlinx.coroutines.debug` puts `@coroutine#N` in every frame so you can tell the 200 live requests apart; a JFR recording (`jcmd $PID JFR.start duration=60s filename=rec.jfr`) shows the pool pinned at 100% of its threads with almost no CPU — blocked, not busy. `jstack -l` confirms no lock ownership, so it is not a `synchronized` deadlock. Adding a `CoroutineName("rate-$pair")` at the entry point and logging `job.children.count()` when a request exceeds its SLA turns the next occurrence into one grep.

The regression test is the important artefact: fire 64 concurrent requests through `runTest` with a `StandardTestDispatcher` and assert all complete within a virtual-time budget. It fails in milliseconds against the old code, which is what a load test in staging never did.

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

### Before and after: the shape that makes it fast

Two refactors that recur in Kotlin code review. Neither is a micro-optimisation; both change the structure.

**Numeric loops over boxed collections.** `List<Int>` is a `List<Integer>` at run time, so every element is an object, every read is an unboxing, and the list itself is a chain of nodes.

```kotlin
// before: boxed, allocating, cache-hostile
fun total(values: List<Int>): Long = values.fold(0L) { acc, v -> acc + v }

// after: primitive array, no boxing, no iterator
fun total(values: IntArray): Long {
    var acc = 0L
    for (v in values) acc += v
    return acc
}
```

The signature change is the whole point: an `IntArray` cannot be boxed, and the compiler emits a counted loop. On a million elements this is a several-fold difference in time and a large one in allocation, which is what shows up as GC pressure in a service rather than as a slow function.

**Eager pipelines over streaming data.** `map`/`filter` on a `List` builds a list per step; `Sequence` builds one object per element and nothing per step. For a 10-element list, the list version is faster. For a 10-million-row CSV it is the difference between 2 GB of retained garbage and a few hundred kilobytes of live data.

```kotlin
// before: three intermediate lists
val ids = rows.map { it.id }.filter { it.startsWith("A") }.distinct()

// after: one pass, one element in flight
val ids = rows.asSequence().map { it.id }.filter { it.startsWith("A") }.distinct().toList()
```

Two caveats keep this honest. `Sequence` costs an object allocation and a virtual call per element, so on small collections it is slower — measure before converting a hot path that is not actually large. And `inline` collection functions (`forEach`, `map` on arrays, `use`) already avoid the lambda allocation, which is why "make everything `inline`" is not the win people expect: the win is removing boxing and intermediate collections, not the lambda object.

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

## History and versions

| Version | Date | What changed practice |
|---|---|---|
| 1.0 | Feb 2016 | First stable release; Android adoption starts here |
| 1.1 | Mar 2016 | Coroutines arrive as an experimental feature with a compiler flag |
| 1.3 | Oct 2018 | Coroutines stable; `Flow` and structured concurrency become usable in production |
| 1.4 | Aug 2020 | `fun interface` SAM conversion, `@JvmInline value class` (experimental), trailing commas |
| 1.5 | May 2021 | Value classes and `@JvmRecord` stable; unsigned integer types stable |
| 1.6 | Jun 2022 | New Kotlin/Native memory manager (no more freezing), K2 compiler available as an alpha |
| 1.9 | Jul 2023 | K2 beta; the compiler frontend rewrite that made 2.0 possible |
| 2.0 | May 2024 | K2 is the default compiler; the Compose compiler moves into the Kotlin repository |
| 2.1 | Nov 2024 | K2-only language features start shipping; `when` guards previewed |
| 2.3 | Dec 2025 | Unused return value checker, explicit backing fields, Kotlin/JVM support for Java 25, Gradle 9 compatibility |

The versioning model is worth knowing because it constrains upgrades more than the compiler does. `languageVersion` and `apiVersion` are set per module, so a library can keep emitting 1.9-compatible metadata while the project compiles with 2.3 — that is how the ecosystem migrated to K2 without a flag day. Features move Experimental → Beta → Stable over several releases, and a feature marked `@ExperimentalStdlibApi` or `-X…` opt-in is a promise that its shape may change, not that it is unsafe.

Practical rules: pin the Kotlin Gradle plugin version in the catalog and bump it deliberately, one release at a time, reading the "what's new" page for the target version; run `./gradlew build` with `allWarningsAsErrors` before bumping, because deprecations become errors two releases later; and treat the Compose compiler, coroutines and serialization versions as part of the same upgrade unit. As of late 2026 the 2.3.x line is current — check the current release before pinning, and check the compatibility table for the Compose compiler rather than assuming it tracks the language.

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

Most Kotlin incidents that look like language bugs are version skew, so check versions before debugging behaviour: the Kotlin Gradle plugin version in `gradle/libs.versions.toml`, the compiler your IDE is using (a separate setting in IntelliJ and Android Studio), the coroutines and serialization versions, and the Compose compiler. The compatibility table in the release notes is the authority for the last two. Everything here was checked against the documentation in late 2026; where a behaviour arrived in a specific release, the text names it.

- [Kotlin documentation home](https://kotlinlang.org/docs/home.html)
- [Kotlin releases and what's new](https://kotlinlang.org/docs/releases.html)
- [Coroutines guide](https://kotlinlang.org/docs/coroutines-guide.html)
- [Kotlin Multiplatform documentation](https://kotlinlang.org/docs/multiplatform.html)
- [Configure a Gradle project](https://kotlinlang.org/docs/gradle-configure-project.html)
- [Kotlin coding conventions](https://kotlinlang.org/docs/coding-conventions.html)
- [Kotlin API guidelines for library authors](https://kotlinlang.org/docs/api-guidelines-introduction.html)
- [Kotlin releases on GitHub](https://github.com/JetBrains/kotlin/releases)
- [kotlinx.coroutines releases](https://github.com/Kotlin/kotlinx.coroutines/releases)
