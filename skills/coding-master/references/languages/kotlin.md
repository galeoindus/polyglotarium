# Kotlin

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm (OO + functional), statically typed; nullability is part of the type (`String?` vs `String`); smart casts; reified inline generics |
| Runtime or VM | JVM first-class (HotSpot); Kotlin/Native, Kotlin/JS and Kotlin/Wasm for other targets |
| Package and build tool | Gradle with the Kotlin DSL (`build.gradle.kts`), invoked via `./gradlew`; Maven works but is rare |
| Test runner | `kotlin.test` on JUnit 5 (Kotest for richer assertions); `kotlinx-coroutines-test` for suspend code |
| Linter | detekt, plus Android Lint on Android |
| Formatter | ktlint (or ktfmt) |
| Debugger | IntelliJ IDEA / Android Studio debugger over JDWP; `./gradlew run --debug-jvm` |
| Profiler | JFR and async-profiler; IntelliJ profiler for CPU and allocations |

## Snapshot

Kotlin is statically typed and nominally typed like Java, but it folds nullability into the type system: `String` cannot hold null and `String?` cannot be dereferenced without a check, and the compiler's smart casts track those checks through `if`, `?:`, `is` and `requireNotNull`. On the JVM it compiles to the same bytecode as Java, values of non-null generic types are still boxed, and generics are erased — except inside `inline` functions with `reified` type parameters, where the type is available at the call site. Memory is the JVM's: a generational garbage collector, no manual free, and `AutoCloseable`/`use {}` for anything holding an OS handle. Concurrency is coroutines — `suspend` functions scheduled on dispatchers, structured so a parent scope cannot complete before its children — layered on threads; `Flow` replaces callbacks for streams of values. It is built with Gradle (or `kotlinc`) into jars or Android artifacts and runs wherever a JVM runs, or compiled ahead of time to a native binary. Today it is the default language for Android UI and much of Android infrastructure, a common choice for backend services on Spring Boot and Ktor, and the shared-code layer in Kotlin Multiplatform projects.

## Project structure

```
app/
├── settings.gradle.kts             project name, included modules, repository declarations
├── build.gradle.kts                plugins, dependencies, compilerOptions
├── gradle/libs.versions.toml       version catalog: every dependency version in one place
├── gradle/wrapper/                 gradle-wrapper.properties pins the Gradle version
├── gradlew  gradlew.bat            wrapper scripts; always these, never a globally installed gradle
├── src/main/kotlin/com/acme/       production code; package matches the directory path
│   └── order/OrderService.kt
├── src/main/resources/             classpath resources (logback.xml, db/migration, templates)
├── src/test/kotlin/com/acme/       tests, mirroring the main package tree
├── src/test/resources/             fixtures visible only to tests
└── build/                          compiled output and reports; never committed
```

The four placements beginners get wrong: sources dropped into `src/main/java` — they compile, but detekt's and ktlint's default source sets look at `src/main/kotlin`, so the new file silently escapes linting; resources placed beside the `.kt` files, where they are not on the classpath and `getResource` returns null; a test helper put in `main` so it ships in the artifact and drags test-only dependencies into production; and in a Multiplatform project, a JVM-only API from `java.*` used in `commonMain`, which fails only when the JS or Native target compiles.

## Toolchain

```bash
# create
gradle init --type kotlin-application --dsl kotlin --test-framework junit-jupiter --package com.acme
# or generate at start.spring.io / start.ktor.io and unzip; commit ./gradlew either way
```

```kotlin
// build.gradle.kts, the parts that matter
plugins {
    kotlin("jvm") version "2.5.0"      // 2.x line; match the project before bumping
    application
}
kotlin { compilerOptions { allWarningsAsErrors.set(true) } }   // warnings are defects
application { mainClass.set("com.acme.AppKt") }
dependencies {
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-core:1.10.2")
    testImplementation(kotlin("test"))
}
```

```bash
# dependencies
./gradlew dependencies --configuration runtimeClasspath
./gradlew dependencyInsight --dependency kotlinx-coroutines-core --configuration runtimeClasspath
```

```bash
# build and type-check (no separate type-checker: the compiler is it)
./gradlew compileKotlin                # type-check main sources only
./gradlew compileTestKotlin
./gradlew build -x test                # assemble without running tests
kotlinc src/main/kotlin -include-runtime -d app.jar    # without Gradle
```

```bash
# run
./gradlew run --args="--port 8080"
./gradlew installDist && build/install/app/bin/app
java -jar app.jar
kotlin scratch.kts                     # run a script without a build
```

```bash
# test
./gradlew test
./gradlew test --tests "com.acme.OrderServiceTest"
./gradlew test --tests "com.acme.OrderServiceTest.rejectsNegativeQuantity"
./gradlew test --rerun-tasks           # when Gradle says UP-TO-DATE and you do not believe it
```

```bash
# lint and format
./gradlew detekt
./gradlew ktlintCheck
./gradlew ktlintFormat                 # rewrite in place
ktlint --format 'src/**/*.kt'          # standalone
detekt --input src/main/kotlin --config config/detekt/detekt.yml
```

```bash
# package and ship
./gradlew installDist                  # runnable distribution under build/install/
./gradlew shadowJar                    # fat jar, needs the shadow plugin
jpackage --type app-image --input build/libs --main-jar app.jar --name App
```

```bash
# debug
./gradlew run --debug-jvm              # waits for a debugger on port 5005
java -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005 -jar app.jar
java -Dkotlinx.coroutines.debug -jar app.jar     # coroutine names and ids in stack traces
jcmd <pid> Thread.print
```

## Idioms that matter

- `val` by default and `var` only where reassignment is the point: a `val` reference cannot be rebound, which removes a whole class of "who changed this" bugs and makes the intent readable at a glance.
- `data class` for carriers, `sealed interface` plus exhaustive `when` for state. The sealed hierarchy turns a forgotten branch into a compile error when a new subtype is added; without it, `when` silently falls through to `else`.
- Never `!!`. It converts a compile-time guarantee into a runtime `NullPointerException`; use `?:` with a fallback, `?.let`, or `requireNotNull(x) { "context" }` so the failure names its cause.
- Treat every Java return value as nullable. Kotlin cannot see Java's nullability unless the Java side is annotated (`@Nullable`, `@NonNull`, or a JSpecify/`@NullMarked` package), so a "platform type" `String!` accepts both and blows up at the use site.
- Structured concurrency: create coroutines inside a scope that owns them (`coroutineScope`, `viewModelScope`, `supervisorScope`). `GlobalScope.launch` has no owner, so nothing awaits it, nothing cancels it, and its exceptions go nowhere.
- `withContext(Dispatchers.IO)` around blocking calls, never a blocking call on `Dispatchers.Default` or `Main`: a dispatcher has a fixed number of threads, and one blocked thread is one fewer for every other coroutine.
- Rethrow `CancellationException`. `catch (e: Exception)` in a coroutine swallows cancellation, and the coroutine then keeps running after its parent has given up — catch specific exceptions, or rethrow if `e is CancellationException`.
- `supervisorScope` when one child's failure must not cancel its siblings (independent fan-out); plain `coroutineScope` when it must (all-or-nothing).
- `Mutex` and `StateFlow`/`SharedFlow` for shared mutable state between coroutines; `synchronized` blocks a thread and cannot contain a suspension point.
- `Sequence` for long lazy chains over large or infinite data, `List` for small collections: `Sequence` avoids intermediate lists but adds a lambda indirection per element, so it loses on small inputs.
- Scope functions by role, one level deep: `let` for a nullable transform, `apply` to configure an object, `also` for a side effect, `run` to compute from a receiver, `with` for grouped calls. Nested scope functions with implicit `it` are unreadable.
- `@JvmStatic`, `@JvmOverloads`, `@JvmField`, `@Throws` and `@JvmName` at a Java-facing boundary: without them the Java caller sees companion-object indirection, no default-argument overloads, and no checked-exception signature.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `!!` on a nullable from outside the module | `NullPointerException` with no message at the use site | `?:`, `?.let`, or `requireNotNull(x) { "reason" }` |
| Java platform type treated as non-null | NPE deep inside a call that "obviously" returned a value | Annotate the Java side, or declare the Kotlin type nullable and handle it |
| `GlobalScope.launch` | Work survives screen or request teardown; failures vanish | A scope tied to the caller: `coroutineScope`, `viewModelScope`, `SupervisorJob` |
| `runBlocking` in application code | Thread starvation and deadlock under load; fine in `main` and tests only | Suspend all the way up, or `runBlocking` only at the outermost edge |
| Blocking call on `Dispatchers.Default`/`Main` | The whole dispatcher stalls; unrelated coroutines time out | `withContext(Dispatchers.IO)`; never `Thread.sleep` in a coroutine |
| `catch (e: Exception)` inside a coroutine | Cancellation is swallowed; work continues after the parent is gone | Rethrow `CancellationException`; catch only what you handle |
| Mutable shared state across coroutines | Lost updates that only appear under concurrency | `Mutex`, `StateFlow.update {}`, `AtomicInteger`, or confine to one dispatcher |
| `lateinit` never assigned | `UninitializedPropertyAccessException` on first read | Constructor parameter, `by lazy`, or a nullable with an explicit check |
| `data class` with an `Array` property | `equals`/`hashCode` compare arrays by identity, so two equal values differ and map lookups fail | Use `List`, or write `equals`/`hashCode` with `contentEquals` |
| `==` on `Double`/`Float` | Comparisons that fail for values that should be equal | Epsilon comparison, or `BigDecimal`/integer minor units |
| `BigDecimal` compared with `==` | `1.0` and `1.00` are unequal; the guard never fires | `compareTo(...) == 0` |
| `Int` arithmetic on money or large ids | Silent wraparound at 2.1 billion; truncated division (`5 / 2 == 2`) | `Long`, `BigDecimal`, or `Math.addExact` |
| Immutable collection mutated | `UnsupportedOperationException` from `listOf`/`mapOf` | `toMutableList()`, `mutableListOf()` |
| Non-exhaustive `when` with an `else` | A new sealed subtype silently takes the `else` branch | Drop the `else` so the compiler enforces coverage |
| JVM signature clash | `Platform declaration clash: ... have the same JVM signature` | `@JvmName` on one of them |
| `by lazy` assumed cheap | A synchronised lazy on a hot path serialises every reader | `lazy(LazyThreadSafetyMode.NONE)` when confinement is proven |
| Suspend call inside `synchronized` | Compiler warning about a suspension point in a critical section; deadlock at runtime | `Mutex` with `withLock` |
| `Flow` collected in `init` with an external scope | Duplicate collectors, leaks, work after cancellation | Collect in the caller's scope, or `stateIn(scope)` |

## Debugging

Attach with `./gradlew run --debug-jvm` (suspends before `main` on port 5005) or a remote JDWP configuration against a running JVM; IntelliJ steps through `suspend` functions and shows the coroutine panel with each live coroutine's state. Add `-Dkotlinx.coroutines.debug` to get `at com.acme.Repo.fetch(Repo.kt:22) [Dispatchers.IO @coroutine#3]` in traces — the coroutine id is what lets you tell two concurrent requests apart in one log.

A Kotlin stack trace carries the same frames as Java plus generated classes: `AppKt` is the file facade, `AppKt$main$1` is a lambda, and `OrderService$fetch$2.invokeSuspend` is the continuation of a suspend function. Read the first frame in your own package, not the first frame overall. When the trace shows `invokeSuspend` inside `resumeWith`, the exception was thrown inside a coroutine and rethrown on whichever thread resumed it — the useful information is the `Caused by` and the coroutine id, not the resumption frames.

```bash
./gradlew test --tests "com.acme.OrderServiceTest" -i        # stdout and stack traces, not just the summary
./gradlew test --rerun-tasks                                 # defeat UP-TO-DATE when a test "did not change"
jcmd <pid> Thread.print                                      # thread dump: which dispatcher threads are blocked
jstack -l <pid> > t.txt                                      # same, plus lock ownership
java -Dkotlinx.coroutines.debug -jar app.jar                 # name coroutines in traces
./gradlew dependencies --configuration runtimeClasspath | rg kotlin   # mixed stdlib/coroutines versions
```

The three tells that identify the usual culprit: a coroutine that never completes usually has no `join`/`await` on its `Job`, or runs on a single-threaded dispatcher that something else is blocking; a trace full of `invokeSuspend`/`resumeWith` with no frame of yours means the exception came from a `launch` whose parent is not watching — switch to `async` and `await` it, or add a `CoroutineExceptionHandler` to see it; and an NPE with no message in Kotlin code is almost always `!!` or a platform type, so search the file for `!!` before reading the logic.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `NullPointerException: Parameter specified as non-null is null` | A Java or reflection call passed null into a non-null Kotlin parameter | Fix the caller, or accept `String?` and validate at the boundary |
| `NullPointerException` at a line containing `!!` | Your own assertion fired; the value really was null | Replace `!!` with `?:`/`requireNotNull` and a message |
| `UninitializedPropertyAccessException: lateinit property x has not been initialized` | A `lateinit` field was read before assignment (often a lifecycle ordering bug) | Constructor injection, `by lazy`, or nullable with a check |
| `Unresolved reference: x` | Missing import, missing dependency, or a typo in the receiver | Add the import/dependency; check `./gradlew dependencies` |
| `Type mismatch: inferred type is String? but String was expected` | A nullable flowed into a non-null position | Handle it with `?:`/`?.let`, or change the parameter to nullable |
| `Smart cast to 'X' is impossible, because 'v' is a mutable property` | The compiler cannot prove the value did not change between check and use | Copy to a local `val`, then check and use the local |
| `Platform declaration clash: The following declarations have the same JVM signature` | Two functions differ only by generic type or nullability, which erase to the same signature | `@JvmName("other")` on one |
| `Cannot inline bytecode built with JVM target 17 into bytecode that is being built with JVM target 1.8` | Kotlin and Java targets differ across modules | Set both to the same `jvmTarget` / `-Xjdk-release` |
| `ClassCastException: class X cannot be cast to class Y` | A generic or platform type lied — usually Java raw types or unchecked casts | Make the type explicit at the boundary; avoid raw Java collections |
| `IllegalStateException: Module with the Main dispatcher had failed to initialize` | `Dispatchers.Main` used off Android or without `kotlinx-coroutines-test` | Use `runTest` in tests; provide the main dispatcher |
| `kotlinx.coroutines.JobCancellationException` with `Parent job is Cancelling` | A sibling or parent failed and cancelled the scope | Use `supervisorScope` for independent work; find the original failure |
| `UnsupportedOperationException` on `add`/`remove` | Mutation of `listOf`/`mapOf`/`setOf` | `toMutableList()` or `mutableListOf()` |
| `Could not resolve org.jetbrains.kotlinx:...` | Wrong repository, wrong version, or no network/auth for the registry | Check `repositories {}`, the version, and proxy credentials |

## Performance

Cost on the JVM concentrates in allocation and GC churn, boxing of primitives in generic and functional code, blocking calls that hold dispatcher threads, and I/O round trips. Kotlin adds its own taxes: every non-`inline` lambda is an object, a `Sequence` chain allocates a state machine per element, and `List<Int>` is a `List<Integer>`.

Measure first: a JFR recording or an async-profiler flame graph of a realistic run, plus allocation profiling. Microbenchmarks need JMH through the `kotlinx-benchmark` plugin — a `measureTimeMillis` loop measures JIT warm-up.

Wins, in order:

1. Fix the N+1 query or per-item remote call; batch it. Nothing else competes with this.
2. Take blocking work off the coroutine dispatchers (`Dispatchers.IO`, or a bounded dispatcher sized to the downstream limit) so latency stops queueing behind a saturated pool.
3. Replace `List<Int>`/`List<Long>` with `IntArray`/`LongArray` in numeric hot loops — this removes boxing on every element.
4. Make hot higher-order functions `inline` so the lambda is inlined away and `reified` types become usable; do not inline large functions, since it duplicates bytecode.
5. Use `Sequence` or `iterator`-style processing for large or streaming data instead of building intermediate `List`s at each step.
6. Bound every cache and every buffer; an unbounded `Map` or `Channel` is a memory leak with a delay fuse.
7. Build strings with `buildString {}`/`StringBuilder`, and use a parameterised logger call rather than interpolation in a hot path.
8. Only then tune the JVM (collector choice, heap sizing), confirmed against GC logs.

The common waste of time: adding `inline` to every function "for speed" and micro-benchmarking without JMH. Inlining mostly helps small higher-order functions; elsewhere it increases bytecode size and hurts the JIT's inlining budget.

## Security

- **SQL built with string templates.** `"SELECT * FROM users WHERE id = $id"` is injection — Kotlin makes it look like safe interpolation. Fix: parameterised queries (`?`/`:id` bindings, Exposed's parameterised DSL), never interpolate identifiers.
- **Hardcoded secrets in `build.gradle.kts`, `BuildConfig` or `gradle.properties`.** They end up in the APK, the jar and git history. Fix: environment variables or a secrets manager injected at build/run time; rotate anything already committed.
- **Android components exported without need.** `android:exported="true"` on an activity, service or receiver lets any app on the device invoke it; intent redirection then reaches internal screens. Fix: `exported="false"` unless a documented external contract requires it, and validate every incoming intent.
- **WebView bridges.** `addJavascriptInterface` exposes Kotlin objects to page JavaScript; with untrusted content that is arbitrary code execution. Fix: load only first-party or allowlisted origins, avoid the bridge, and never expose reflection or file access through it.
- **Java deserialisation through interop.** Kotlin code calling `ObjectInputStream` inherits Java's gadget-chain RCE. Fix: JSON with an explicit schema; never deserialise untrusted bytes.
- **`java.util.Random` for tokens, salts or ids.** It is a predictable LCG. Fix: `SecureRandom` (or `kotlin.random.Random` only for non-security purposes — and know that it is not cryptographic).
- **Trust-all TLS.** A `X509TrustManager` that does nothing, or `HostnameVerifier { true }`, disables the only defence against interception. Fix: delete it; use the platform trust store and pin only with a rotation plan.
- **Personal data in logs.** Interpolated request bodies and tokens in log lines are a compliance incident waiting to happen. Fix: log identifiers, not payloads; add a redaction step at the logging boundary.

## Review checklist

1. No `!!` in the diff without a comment proving non-nullness, and none at all on values that came from outside the process.
2. Coroutines are launched in a scope with a lifetime: no `GlobalScope`, no `runBlocking` in application code, no `launch` whose failure nobody observes.
3. No blocking call on `Dispatchers.Default` or `Main`; suspension points are not inside `synchronized` blocks.
4. `catch` blocks either handle, or rethrow; `CancellationException` is never swallowed.
5. `when` over a sealed type has no `else`, so adding a subtype breaks the build instead of the logic.
6. Immutable data by default: `val`, read-only collections in public signatures, `data class` properties that are not `var` unless mutation is intended.
7. Money is `BigDecimal` (compared with `compareTo`) or `Long` minor units; no `Double` arithmetic on currency or timestamps.
8. Every Java-facing class carries the interop annotations it needs (`@JvmStatic`, `@JvmOverloads`, `@Throws`) and is covered by a test that calls it from the boundary.
9. No secrets in the build files or in `BuildConfig`; no secrets logged.
10. detekt and ktlint are clean, and warnings are errors in the build.
11. New dependencies are pinned in the version catalog and come from `mavenCentral`/`google()`, not an ad-hoc repository.
12. Tests cover the failure path (timeout, null, empty, cancellation), not just the happy path.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://kotlinlang.org/docs/home.html](https://kotlinlang.org/docs/home.html)
