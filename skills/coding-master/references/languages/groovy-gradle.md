# Groovy / Gradle

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm OO plus functional scripting on the JVM; dynamic by default, opt-in static through `@CompileStatic` / `@TypeChecked`; optional records, sealed types and closures-as-values |
| Runtime or VM | JVM bytecode with `invokedynamic` call sites; Groovy 5 builds on JDK 17 and runs on JDK 11+ (tested through 25); Groovy 6 requires JDK 17; Gradle 9 requires JDK 17+ to start the daemon |
| Package and build tool | Gradle through the committed wrapper (`./gradlew`); artefacts from Maven Central; SDKMAN for the standalone `groovy` CLI |
| Test runner | JUnit 5 through the Gradle `test` task; Spock (`spock-core`) for Groovy-native specifications; Gradle TestKit for build logic |
| Linter | CodeNarc through the `org.codenarc` plugin; `groovy-lint` (npm) as an editor-time alternative |
| Formatter | No official formatter; Spotless with the Eclipse Groovy formatter, or `npm-groovy-lint --format` |
| Debugger | JDWP attach: `./gradlew run --debug-jvm` for the application, `-Dorg.gradle.debug=true` for the build itself; `jdb` or an IDE remote configuration |
| Profiler | `./gradlew --profile` for the build; JFR or async-profiler for the application; build scans for a timeline |
| Release cadence | Groovy: a minor roughly yearly (5.0 in Aug 2025, 5.1.x the current patch line); Gradle: SemVer since 9.0, patch releases every couple of weeks (9.9.0 on 2026-11-06, 9.9.4 on 2026-12-10) |
| Where it is used | Gradle build scripts and convention plugins, Jenkins pipeline definitions, Spock suites, Geb browser tests, Grails and Micronaut applications, internal DSLs over Java libraries |
| Concurrency model | Java threads, executors and `java.util.concurrent` in code; Gradle daemon plus worker processes and parallel task execution in builds |
| Versions worth pinning | Groovy 5.1.4 stable (JDK 11+), Groovy 6.0 in progress (JDK 17), Gradle 9.9.4 latest, Spock 2.5 (2026-10-06) |

## Snapshot

Groovy is a dynamic JVM language with optional static compilation: every class compiles to ordinary bytecode, and `@CompileStatic` turns method calls into direct JVM invocations while the default path routes through the metaclass registry. Memory is the JVM's — heap generations, no manual control, no value types, so a `def` holding an `Integer` is a boxed object like any other. Concurrency is Java's: threads, executors, `java.util.concurrent`, plus Gradle's daemon and worker processes on the build side.

Its centre of gravity today is Gradle: build scripts, convention plugins, and the Groovy DSL that every `build.gradle` in the world still uses. After that come Jenkins pipeline definitions (CPS-transformed Groovy), Spock test suites, Geb browser tests, and DSLs layered over Java libraries. Plain application code in Groovy is mostly legacy or deliberately small glue; new JVM application code is usually Kotlin or Java.

## Language tour

Groovy reads like Java with the punctuation removed. The pieces that change how you write code:

```groovy
package demo

import groovy.transform.CompileStatic
import java.math.RoundingMode

@CompileStatic
class Invoice {
    private final List<BigDecimal> lines = []

    Invoice addLine(String amount) {
        lines << new BigDecimal(amount).setScale(2, RoundingMode.HALF_UP)
        return this                       // fluent, and the last expression returns anyway
    }

    BigDecimal total() {
        lines.inject(BigDecimal.ZERO) { BigDecimal acc, BigDecimal v -> acc + v }
    }
}
```

`lines << x` is `add`; `inject` is `foldl`; a method body's last expression is its return value; `@CompileStatic` on the class means the compiler resolves `<<`, `inject` and `+` against real JVM signatures instead of the metaclass. A complete runnable program is smaller than the class above:

```groovy
// src/main/groovy/demo/Main.groovy
package demo

import groovy.transform.CompileStatic
import java.math.RoundingMode

@CompileStatic
class Main {
    static void main(String[] args) {
        BigDecimal total = args
            .collect { new BigDecimal(it) }
            .inject(BigDecimal.ZERO) { acc, v -> acc + v }
        println "total=${total.setScale(2, RoundingMode.HALF_UP)}"
    }
}
```

```bash
./gradlew run --args='10.00 2.50 0.99'      # total=13.49
```

The language surface you actually meet:

- **Closures.** `{ it * 2 }` has an implicit `it`; `{ x -> x * 2 }` names it; `{ -> 42 }` takes nothing. Closures are objects (`Closure`), so they can be stored, curried (`curry`, `rcurry`), memoised (`memoize()`) and composed (`>>`).
- **GDK methods.** Collections gained `each`, `collect`, `find`, `findAll`, `groupBy`, `inject`, `sum`, `sort`, `unique`; strings gained `tokenize`, `readLines`, `padLeft`; files gained `text` and `eachLine`. `println new File('/etc/hostname').text` is a legal one-liner.
- **GStrings.** `"hello $name"` or `"hello ${a + b}"` produce a `GString`, not a `String`. `toString()` materialises it; `==` works against a `String`; `hashCode()` does not.
- **Properties.** `person.name` compiles to `getName()`/`setName()`. A field declared without a modifier becomes a private field plus a property. `@Immutable`, `@Canonical`, `@Builder`, `@Sortable`, `@Memoized`, `@TailRecursive` and `@DelegatesTo` come from `groovy.transform`.
- **Safe navigation and Elvis.** `a?.b?.c ?: 'fallback'` collapses three null checks and one branch. `?:` fires on Groovy-false, which includes `0` and `''`.
- **Truth.** `0`, `0.0`, `''`, `[]`, `[:]`, `null`, `false` and an empty iterator are all false in a condition. This is the language's most useful and most dangerous feature.
- **Equality.** `==` calls `equals`; `is` is identity; `<=>` is `compareTo`. The reverse of Java, and the single most common misreading of Groovy code.
- **Switch.** `switch` accepts any type and any predicate case (`case ~/^\d+$/:`, `case Integer:`). Groovy 4 added `instanceof` patterns.
- **Traits and scripts.** `trait Named { String name }` gives default methods plus state where Java would need a mixin. A `.groovy` file with no class declaration is a script: its statements land in `run()` of a generated `Script` subclass and top-level `def` names live in the script's binding.

## Groovy versus Kotlin DSL

Both DSLs drive the same Gradle API, and both are first-class. The choice is per file, not per project, but mixing them badly is the most common migration accident.

| Aspect | Groovy DSL (`build.gradle`) | Kotlin DSL (`build.gradle.kts`) |
|---|---|---|
| Assignment | `version '1.0'` or `version = '1.0'` | `version = "1.0"` only |
| Strings | single or double quotes; `"$version"` interpolates | double quotes only; `"${version}"`; a literal `$` needs `\$` |
| Type checking | none until execution; errors surface at configuration time | full Kotlin compile; errors surface when the script compiles |
| IDE support | completion is inferred, sometimes wrong | navigation, refactoring and completion against the real API |
| Script compile cost | cheap | slower on a cold cache; incremental since 9.9.4, which the release notes put at up to 65% faster script recompilation in large builds |
| Typed task access | `tasks.named('jar')` returns a loose type | `tasks.named<Jar>("jar")`, fully typed |
| `gradle init` default | no longer the default | yes, the default for new builds |
| Best for | short scripts, Jenkins-adjacent tooling, dynamic DSL work | anything with a convention plugin, an IDE, or a reviewer |

The migration rule that saves time: convert a whole file, never a line. `build.gradle` with `=`-style Kotlin assignments and `.kts` with `apply plugin: 'java'` both exist in the wild and both confuse the next reader.

The mechanical translation is small: `id 'groovy'` becomes `groovy`, `testImplementation 'x:y:1'` becomes `testImplementation("x:y:1")`, `test { }` becomes `tasks.test { }`, and every single-quoted string becomes double-quoted. Two details matter more than the syntax. `tasks.test { }` in Kotlin DSL is a generated accessor for the `test` task, so it fails to compile if the task does not exist — the Groovy `test { }` block silently configures nothing in that case. And the Spock artefact suffix names the Groovy line it was built against (`-groovy-5.0`); pick the pair from Spock's release notes rather than guessing, because a mismatch produces `NoSuchMethodError` inside the runner rather than a resolution failure.

## Build script lifecycle

Every Gradle invocation is three phases, and almost every confusing error is a phase error.

1. **Initialization.** Gradle finds `settings.gradle` / `settings.gradle.kts`, evaluates it, and from it learns the project tree, `pluginManagement` repositories, `dependencyResolutionManagement`, and any `includeBuild`. Nothing else exists yet: no project, no task, no dependency configuration. A failure here reads `A problem occurred evaluating settings file`.
2. **Configuration.** Each project's build script is evaluated in dependency order. Plugins apply, extensions are configured, and tasks are *registered* — never executed. `afterEvaluate` hooks run at the end of each project's configuration; `gradle.projectsEvaluated` runs after all of them.
3. **Execution.** Gradle builds the task graph from the requested tasks plus their declared dependencies, then runs tasks in order, skipping any whose inputs and outputs are unchanged (`UP-TO-DATE`) or whose outputs are in the build cache (`FROM-CACHE`).

The configuration cache changes the shape of this. After configuration, Gradle serialises the task graph and the resolved inputs to disk; the next build with the same inputs replays the graph and skips phase 2 entirely. Gradle 9 makes it the preferred execution mode. The price is a hard rule: nothing at execution time may touch `project`, `rootProject`, `buildDir`, or any other build-script object, because those objects do not exist during a cache hit. Values must arrive through task `Property`/`Provider` fields.

`buildSrc` is a separate build whose output is injected into every build script's classpath; because it is implicit, any change to it invalidates all script compilation. An included build under `build-logic/` is the modern replacement: same power, explicit dependency, better caching. Gradle 9's incremental Kotlin DSL script compilation is what makes this affordable in a large repository.

Two hooks are worth knowing and one is worth banning. `gradle.taskGraph.whenReady { }` is legitimate for wiring that depends on which tasks were requested; `tasks.configureEach { }` replaces most `allprojects { }` loops; `afterEvaluate { }` is the one to ban, because it exists only because a value was not lazy enough.

## Dependency management and resolution

Gradle's model has three moving parts: a **configuration** (a named bucket such as `implementation` or `testRuntimeClasspath`), a **component** (a module coordinate), and a **variant** (which artefact of that module you get). Resolution walks the graph, picks one version per module — highest wins unless something constrains it — then maps every edge onto the variant whose attributes match the consumer's: `org.gradle.usage=java-api` for the compile classpath, `java-runtime` for the runtime classpath. Almost every "wrong jar" bug is a variant mismatch, not a version mismatch.

The buckets, and what each one actually does:

| Configuration | Compile classpath | Runtime classpath | Visible to consumers | Use for |
|---|---|---|---|---|
| `implementation` | yes | yes | no | the default; internal dependencies |
| `api` | yes | yes | yes | types in public signatures (needs `java-library`) |
| `compileOnly` | yes | no | no | annotations, servlet APIs, processors you only reference |
| `runtimeOnly` | no | yes | no | JDBC drivers, SLF4J bindings, log4j cores |
| `testImplementation` | test compile | test runtime | no | JUnit, Spock, TestKit |
| `annotationProcessor` | processor path only | no | no | Micronaut and other compile-time codegen |

`api` is the one that costs money. It puts the dependency on every consumer's compile classpath, which defeats compile avoidance: touch that dependency and every downstream module recompiles. The rule is mechanical — `implementation` unless a public signature names a type from it.

Versions and constraints, in the order you should reach for them:

```kotlin
dependencies {
    // a BOM pins a whole family; `platform` imports its constraints only
    implementation(platform("com.fasterxml.jackson:jackson-bom:2.19.0"))
    implementation("com.fasterxml.jackson.core:jackson-databind")

    constraints {
        implementation("com.google.guava:guava") {
            version { strictly("33.5.0-jre") }
            because("CVE-2023-2976 and friends; 32.0.0 is the floor")
        }
    }
}
```

`strictly` fails the build when another edge asks for something incompatible, which is the point: a silent downgrade of a security fix is worse than a red build. `require` sets a floor, `prefer` a suggestion, `reject` a blocklist. `because(...)` is not decoration — `dependencyInsight` prints it next to the selected version, which is the only place the next engineer will look.

When the conflict is structural rather than numeric, reach for a resolution strategy or a metadata rule:

```kotlin
configurations.all {
    resolutionStrategy {
        failOnVersionConflict()                 // CI only: forces an explicit decision
        force("org.slf4j:slf4j-api:2.0.16")     // blunt; prefer constraints
        eachDependency {
            if (requested.group == "commons-logging") {
                useTarget("org.slf4j:jcl-over-slf4j:2.0.16")
            }
        }
    }
}

dependencies {
    components {
        withModule("com.acme:legacy") {
            allVariants {
                withDependencies { deps -> deps.removeAll { it.group == "log4j" } }
            }
        }
    }
}
```

`exclude` on a single dependency is the tool everyone reaches for and the one that ages worst: it is invisible to the module that actually needed the excluded thing, and the failure appears three releases later. A `components { withModule { ... } }` rule lives in one place and applies to every consumer.

Reproducibility needs two separate mechanisms, and plenty of teams ship with neither:

```bash
# 1. lock the resolved graph per project -> gradle.lockfile, committed
./gradlew dependencies --write-locks
./gradlew build --update-locks com.acme:core      # move one coordinate deliberately

# 2. verify the bytes -> gradle/verification-metadata.xml, committed
./gradlew --write-verification-metadata sha256 help
./gradlew build --dependency-verification=strict
```

```kotlin
dependencyLocking { lockAllConfigurations() }
```

Locking pins versions; verification pins checksums and signatures. Locking alone does not stop a republished artefact under the same version, and verification alone does not stop a new transitive dependency appearing in a patch release. Both, plus `repositories { mavenCentral() }` over HTTPS with no `mavenLocal()`, is the baseline.

Dynamic versions (`1.+`, `latest.release`, `[1.0,2.0)`) and `SNAPSHOT` dependencies are the two things that make a build non-reproducible on purpose. If you must consume a snapshot, declare it as changing so the cache expires:

```kotlin
configurations.all {
    resolutionStrategy.cacheChangingModulesFor(0, "seconds")
}
```

Reading `dependencyInsight` is a skill worth having, because it answers "why is this version here" in one command:

```bash
./gradlew :core:dependencyInsight --dependency guava --configuration runtimeClasspath
```

The output is a tree of *why* edges plus a `Selection reasons` block: `By conflict resolution`, `By constraint`, `By rule`, `Was requested by ...`. `By conflict resolution` with no constraint above it means nobody chose that version — the graph did, and you should make the choice explicit before it drifts again.

## Project structure

```text
my-lib/
├── settings.gradle.kts        # build name, included builds and modules; the first file Gradle reads
├── build.gradle.kts           # plugins, dependencies, tasks (build.gradle for the Groovy DSL)
├── gradle.properties          # build-wide flags: jvmargs, caching, parallel, configuration cache
├── gradle/
│   ├── libs.versions.toml     # version catalog — the single place a version number lives
│   └── wrapper/               # gradle-wrapper.properties pins the Gradle version + sha256
├── gradlew, gradlew.bat       # committed wrapper scripts (and gradle-wrapper.jar)
├── build-logic/               # included build holding convention plugins
│   ├── settings.gradle.kts
│   └── src/main/kotlin/
│       └── demo.groovy-conventions.gradle.kts
├── src/
│   ├── main/
│   │   ├── groovy/            # production .groovy sources
│   │   └── resources/         # files resolved from the classpath
│   └── test/
│       ├── groovy/            # Spock specifications and JUnit tests
│       └── resources/
└── build/                     # generated output; never edited, never committed
```

Beginners put shared configuration in `allprojects { }` / `subprojects { }` in the root script instead of a convention plugin, which makes every module depend on the root script and defeats parallel configuration. And they put credentials in the project `gradle.properties`, which is committed; the user-level `~/.gradle/gradle.properties` and environment variables are the places for those.

## Toolchain

```bash
# create a project
gradle init --type groovy-application --dsl kotlin --project-name demo --package demo
./gradlew wrapper --gradle-version <current>   # pin it; commit gradlew + gradle-wrapper.jar
sdk install groovy                              # standalone CLI only; Gradle brings its own Groovy

# dependencies
# dependencies
./gradlew dependencyInsight --dependency guava --configuration runtimeClasspath

# build and run
./gradlew build
./gradlew compileGroovy
./gradlew run --args='10.00 2.50'
./gradlew tasks --all                           # every task, including registered-but-unrealised

# test
./gradlew test
./gradlew test --tests 'demo.*Spec' --info
./gradlew test --rerun-tasks                    # ignore up-to-date checks

# lint, format, static check
./gradlew codenarcMain codenarcTest
./gradlew spotlessCheck
./gradlew spotlessApply
./gradlew compileGroovy                         # fails on @CompileStatic / @TypeChecked errors
./gradlew check                                 # test + codenarc + spotlessCheck
./gradlew build --warning-mode all              # every deprecation warning Gradle knows about

# debug and measure
./gradlew run --debug-jvm                       # app suspends, waiting on port 5005
./gradlew help -Dorg.gradle.debug=true --no-daemon   # debug the build script itself
./gradlew build --stacktrace --info
./gradlew build --profile                       # report in build/reports/profile
./gradlew build --scan                          # build scan; needs a scan endpoint
./gradlew build --configuration-cache-problems=fail

# Groovy without a build
groovy script.groovy
groovy -e 'println 1/2'
```

`--debug-jvm` comes from the `application` plugin and applies to `run`. `-Dorg.gradle.debug=true` starts the daemon under JDWP on port 5005 and suspends until a debugger attaches; add `--no-daemon` so you debug the build you are looking at, `-Dorg.gradle.debug.suspend=false` to not wait, and `-Dorg.gradle.debug.port=5006` to move it. Gradle 9.9.4's `wrapper` task preserves customised wrapper properties when you regenerate, but the `distributionUrl` is regenerated for the new version, so a mirror host has to be re-applied.

## Idioms that matter

- Use `def` for locals and real types on every public signature. `def` erases the contract, defeats `@CompileStatic`, and moves a compile error into production.
- Put `@CompileStatic` on anything in a hot path, anything large, and anything you want the compiler to check. Dynamic calls go through a metaclass cache lookup; static compilation emits a normal JVM call.
- Groovy truth is not null-checking: `0`, `0.0`, `''`, `[]`, `[:]`, `null` and `false` are all false. `if (!count)` therefore skips a legitimate zero — test `count == null` and `count == 0` separately.
- `==` is `equals()`, `is` is reference identity. Inverted from Java.
- `/` on two integers produces a `BigDecimal`: `1/2 == 0.5`. Use `intdiv` for integer division, and integer paise or `BigDecimal` for money — never `double`.
- A GString hashes differently from the `String` it renders to. Interpolated values used as map keys, set members, cache keys or annotation values must be `.toString()` first.
- `return` inside a closure returns from the closure, not the enclosing method. `list.each { if (it.bad) return }` does not stop the loop — use `any`, `every`, `find` or a real `for`.
- `?.` and `?:` collapse null chains: `a?.b?.c ?: fallback` replaces three nested checks. Because `?:` treats Groovy-false as missing, do not use it on a count or an empty collection.
- In Gradle, declare and do not execute: `tasks.register` (lazy) over `task` (eager), `providers.gradleProperty` over reading a file, `doLast` for the work itself.
- Prefer `implementation` over `api`. `api` puts the dependency on consumers' compile classpath and defeats compile avoidance, so one change rebuilds everything downstream.
- Anything a task reads at execution time must come from a `Provider` or a task input. Touching `project`, `rootProject` or a build-script object inside a task action is what breaks the configuration cache.
- When writing a DSL, set `delegate`, set `resolveStrategy = Closure.DELEGATE_FIRST`, and annotate the closure parameter `@DelegatesTo` — otherwise methods resolve against the owner and `@CompileStatic` cannot see them.

## Concurrency, parallelism and virtual threads

Groovy adds nothing to Java's concurrency model and takes nothing away: `Thread`, `ExecutorService`, `CompletableFuture`, the `java.util.concurrent` atomics and collections, `synchronized`, `ReentrantLock`. What it does add is one way to write a race condition in four characters, so start there.

The trap: closures capture *variables*, not values, and the body reads whatever the variable holds when it runs.

```groovy
// bug: every task prints 3, because all the closures share the same `i`
def pool = Executors.newFixedThreadPool(4)
for (i in 0..<3) {
    pool.submit { println i }
}
pool.shutdown()

// fix: bind the value inside the loop body
for (i in 0..<3) {
    final int n = i
    pool.submit { println n }
}
```

The pattern that replaced most hand-rolled pooling on JDK 21+ is one virtual thread per task:

```groovy
import java.util.concurrent.*

@CompileStatic
class Fanout {
    static List<String> fetchAll(List<String> urls) {
        def exec = Executors.newVirtualThreadPerTaskExecutor()
        try {
            List<Future<String>> futures = urls.collect { String u ->
                exec.submit({ -> fetch(u) } as Callable<String>)
            }
            return futures.collect { it.get(30, TimeUnit.SECONDS) }
        } finally {
            exec.close()          // close() waits for the submitted tasks
        }
    }

    static String fetch(String url) {
        new URL(url).openStream().withCloseable { it.getText('UTF-8') }
    }
}
```

Three details carry the weight. The executor is closed in a `finally`, and `close()` is what makes it wait for its tasks; the `as Callable<String>` cast pins the return type under `@CompileStatic`; and `get` carries a timeout, because a virtual thread that blocks forever still holds a task. `Executors.newVirtualThreadPerTaskExecutor()` is final API on JDK 21. Structured concurrency (`StructuredTaskScope`) is still a preview API on current JDKs — check the status before planning production code around it.

Shared mutable state is unchanged: `AtomicInteger` for counters, `ConcurrentHashMap.computeIfAbsent` rather than `get`-then-`put`, `synchronized` on the smallest possible block. `@CompileStatic` matters more here than anywhere else, because an unsynchronised dynamic call inside a hot loop is a hash lookup on the metaclass registry under a lock you did not choose.

The build side is a different concurrency model, and conflating the two wastes afternoons:

| Lever | What it parallelises | Where it goes |
|---|---|---|
| `--parallel` (`org.gradle.parallel=true`) | projects, not tasks within a project | `gradle.properties` |
| `--max-workers=N` (`org.gradle.workers.max`) | tasks and workers inside one project | `gradle.properties` |
| `WorkerExecutor` | work items inside a single task | task class, injected |
| `--configuration-cache` | nothing — it deletes configuration work | `gradle.properties` |
| `org.gradle.unsafe.isolated-projects=true` | project configuration without shared state | `gradle.properties`; incubating, so check the release notes for the current property name |

`--parallel` on a single-module project does nothing at all, and "parallel did not help" is almost always that. Worker isolation has a price: `processIsolation` forks a JVM per work item (correct for anything touching global state, slow otherwise), `classLoaderIsolation` shares the daemon but not the classloader, `noIsolation` shares everything — fastest and most dangerous.

```groovy
abstract class CompileAssets extends DefaultTask {
    @Inject abstract WorkerExecutor getWorkers()

    @TaskAction
    void run() {
        def sources = inputs.files      // read at execution time, from the task itself
        workers.noIsolation().submit(AssetWork) { spec ->
            spec.assets.from(sources)
        }
    }
}
```

## Common tasks, with code

**A convention plugin**, applied by id from every module, so shared configuration is compiled, cached and testable:

```kotlin
// build-logic/src/main/kotlin/demo.groovy-conventions.gradle.kts
plugins {
    groovy
}

java {
    toolchain { languageVersion = JavaLanguageVersion.of(21) }
}

tasks.withType<GroovyCompile>().configureEach {
    options.encoding = "UTF-8"
    groovyOptions.parameters = true
}

tasks.withType<Test>().configureEach {
    useJUnitPlatform()
    testLogging { events("passed", "skipped", "failed") }
}
```

```kotlin
// core/build.gradle.kts
plugins { id("demo.groovy-conventions") }

dependencies {
    implementation(libs.groovy.core)
    testImplementation(platform(libs.spock.bom))
    testImplementation(libs.spock.core)
}
```

**A typed custom task** that the configuration cache accepts, because every input and output is declared:

```groovy
// build-logic/src/main/groovy/demo/RenderTask.groovy
package demo

import org.gradle.api.DefaultTask
import org.gradle.api.file.RegularFileProperty
import org.gradle.api.provider.Property
import org.gradle.api.tasks.*

abstract class RenderTask extends DefaultTask {

    @Input
    abstract Property<String> getTitle()

    @InputFile
    @PathSensitive(PathSensitivity.RELATIVE)
    abstract RegularFileProperty getSource()

    @OutputFile
    abstract RegularFileProperty getTarget()

    @TaskAction
    void render() {
        def body = source.get().asFile.getText('UTF-8')
        target.get().asFile.with {
            parentFile.mkdirs()
            setText("# ${title.get()}\n\n$body", 'UTF-8')
        }
    }
}
```

```groovy
// build.gradle
tasks.register('render', demo.RenderTask) {
    title = 'Release notes'
    source = layout.projectDirectory.file('NOTES.md')
    target = layout.buildDirectory.file('release/NOTES.md')
}
```

**A version catalog** keeps every coordinate in one file, which is the only reliable way to stop a multi-module build drifting:

```toml
# gradle/libs.versions.toml
[versions]
groovy = "5.1.4"
spock = "2.5-groovy-5.0"      # suffix names the Groovy line; verify against Spock release notes

[libraries]
groovy-core = { module = "org.apache.groovy:groovy", version.ref = "groovy" }
spock-bom = { module = "org.spockframework:spock-bom", version.ref = "spock" }
spock-core = { module = "org.spockframework:spock-core" }

[plugins]
codenarc = { id = "org.codenarc", version = "<current>" }   # check the plugin portal
```

## Testing and CI

Spock is the reason most people still write Groovy. A specification is a class extending `spock.lang.Specification`; feature methods are `def 'text'()`; blocks are `given:`, `when:`, `then:`, `expect:`, `where:`, `cleanup:`.

```groovy
package demo

import spock.lang.Specification
import spock.lang.Unroll
import java.math.RoundingMode

class InvoiceSpec extends Specification {

    def 'total adds every line'() {
        given: 'an invoice with two lines'
        def inv = new Invoice().addLine('10.00').addLine('2.50')

        expect:
        inv.total() == 12.50G
    }

    @Unroll
    def 'rounding #input gives #expected'(String input, BigDecimal expected) {
        expect:
        new BigDecimal(input).setScale(2, RoundingMode.HALF_UP) == expected

        where:
        input   | expected
        '1.005' | 1.01G
        '1.004' | 1.00G
    }
}
```

`12.50G` is a `BigDecimal` literal; the `where:` table reruns the feature once per row and `@Unroll` names each iteration after the values. Two Spock 2.5 changes worth knowing before you upgrade: declaring an interaction on a `null` target now throws `InvalidSpecException` instead of being ignored, and interactions declared outside a `then:` block remain active inside `cleanup` methods.

Functional tests for build logic use TestKit, which runs a real Gradle build in a temporary directory. The shape is always the same: write a fixture `settings.gradle` and `build.gradle` into a temp directory, then `GradleRunner.create().withProjectDir(dir).withPluginClasspath().withArguments('render', '--stacktrace').build()`, and assert on `result.task(':render').outcome == TaskOutcome.SUCCESS` plus the file the task wrote. `withPluginClasspath()` comes from the `java-gradle-plugin` plugin, which is the only reason to apply it.

A CI job that stays fast does five things: runs `./gradlew` (never a globally installed Gradle), sets a fresh `GRADLE_USER_HOME` cache keyed on the wrapper properties plus the catalogs, passes `--no-daemon` because the CI machine is ephemeral anyway, publishes a build scan or the HTML test report on failure, and runs `./gradlew build --configuration-cache-problems=fail` so cache regressions fail the pull request instead of silently slowing the build.

## Ecosystem and libraries

- **Spock** — the BDD test framework: data tables, mocks in `then:`, `@Unroll`, `@Timeout`, `@Retry`. The reason a Java shop tolerates a Groovy source set.
- **Geb** — browser automation DSL over Selenium/WebDriver; page objects are Groovy classes and selectors are `$('div.item')`.
- **Grails** — full-stack framework on Spring Boot; still maintained, still Groovy-first.
- **Micronaut** — annotation-driven JVM framework with first-class Groovy support and compile-time DI, so no reflection at startup.
- **Jenkins shared libraries** — `vars/*.groovy` global steps and `src/` classes, all CPS-transformed, which is why the `@NonCPS` rules matter.
- **`groovy-json`, `groovy-xml`, `groovy-sql`, `groovy-templates`** — modular `org.apache.groovy` artefacts: `JsonSlurper`, `XmlSlurper`, `MarkupBuilder` and the template engines cover a lot of glue work with no third-party dependency.
- **Gradle plugins worth knowing**: `com.diffplug.spotless`, `org.codenarc`, `com.github.johnrengelman.shadow` (fat jars), `org.gradle.test-retry`, `com.gradle.develocity` (build scans and remote cache).

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| GString used as a map key or set member | Lookup returns `null` though the entry is visibly there | `.toString()` the key at the boundary; keep keys typed `String` |
| Groovy truth swallowing a zero or an empty value | A branch never taken when the count is 0 or the list is legitimately empty | Explicit `== null`, `isEmpty()`, or `!= 0` |
| Dynamic dispatch hiding a typo | `MissingMethodException: No signature of method` on a method that "exists" | `@CompileStatic` on the class; check argument types, not just names |
| Two versions of one library on the runtime classpath | Build green, `NoSuchMethodError` or `NoClassDefFoundError` at runtime | `dependencyInsight --dependency X --configuration runtimeClasspath`, then `resolutionStrategy` or a BOM |
| `list += item` or `String += s` in a loop | Quadratic time and heavy GC on large inputs | `addAll` on a pre-sized list; `StringBuilder` or `join` for strings |
| Jenkins CPS with a non-serializable object | `NotSerializableException`, or a pipeline that resumes wrongly after a restart | Isolate the code in a `@NonCPS` method and return only serializable values |
| Mixing Groovy and Kotlin DSL syntax | `build.gradle` with `=`-style Kotlin assignments, or `.kts` with Groovy `apply plugin:` | Match the file extension; migrate whole files, never lines |
| `@Immutable` combined with a mutable field type | `readOnlyProperty` violations, or mutation that succeeds anyway | Use immutable field types (`List` copy, `BigDecimal`, `String`) |

## Debugging

Attach a debugger two ways. For application code, `./gradlew run --debug-jvm` starts the app suspended on port 5005; point an IDE remote configuration or `jdb -attach 5005` at it. For build logic, `./gradlew <task> -Dorg.gradle.debug=true --no-daemon` does the same for the daemon process, which is the only way to step through a `build.gradle` or a convention plugin.

A Gradle stack trace has three layers: the `What went wrong` summary, a `Try:` hint, and the `Caused by:` chain. The summary is almost always a wrapper — `Execution failed for task ':compileGroovy'` says nothing, and the actual compiler error is printed above it. Read from the last `Caused by:` upward, and use `--full-stacktrace` when a plugin swallows the cause. A Groovy stack trace is a Java trace with `Script1.run` and `<script>` frames, so the interesting line is the first frame in your own package.

```bash
./gradlew build --stacktrace                    # full cause chain
./gradlew build --info                          # task outcomes: UP-TO-DATE, FROM-CACHE, executed
./gradlew build --debug > build.log 2>&1        # last resort; grep it, never read it whole
./gradlew build --dry-run                       # task graph and order, nothing executed
./gradlew dependencyInsight --dependency guava --configuration runtimeClasspath
./gradlew build --rerun-tasks --no-build-cache  # rule out caching before believing a repro
./gradlew --stop                                # kill a wedged daemon or a stale lock
groovy -e 'println [1,2,3].collect { it * 2 }'  # test an expression without a build
```

Inside a closure that "does nothing", print `owner`, `delegate`, `thisObject` and `getResolveStrategy()`.

Three tells identify the usual culprit. A failure that only happens in CI points at build cache, toolchain JVM or `~/.gradle` state — verify with `--no-build-cache`, `--offline` and `java -version`. A runtime `NoSuchMethodError` with a green build means two versions of one library on the runtime classpath, which `dependencyInsight` names in one command. A `MissingPropertyException` or `MissingMethodException` on a name that plainly exists means dynamic dispatch landed on the wrong object: a typo in a `Map` key, a closure with the wrong delegate, or a map being treated as a bean.

A worked session, because the shape teaches more than the command list. Symptom: `./gradlew build` is green locally and fails in CI on `:api:compileGroovy`.

```text
$ ./gradlew :api:compileGroovy --stacktrace
> Task :api:compileGroovy FAILED

FAILURE: Build failed with an exception.

* What went wrong:
Execution failed for task ':api:compileGroovy'.
> Compilation failed; see the compiler error output for details.

* Try:
> Run with --info option to get more log output.

* Exception is:
org.gradle.api.tasks.TaskExecutionException: Execution failed for task ':api:compileGroovy'.
        at org.gradle.api.internal.tasks.execution.ExecuteActionsTaskExecuter.lambda$executeIfValid$1(ExecuteActionsTaskExecuter.java:148)
        ...
Caused by: org.gradle.api.internal.tasks.compile.CompilationFailedException: Compilation failed; see the compiler error output for details.
```

That `Caused by` carries no information, because the compiler diagnostic was printed *before* the failure block, above the `> Task` line. The first move is to scroll up, not to read the trace. Suppose it says:

```text
startup failed:
/home/ci/api/src/main/groovy/api/Route.groovy: 42: unexpected token: } @ line 42, column 1.
   @CompileStatic
   ^
1 error
```

`startup failed` means the parser died, not the type checker, so `@CompileStatic` is not involved yet and no annotation will help. Line 42, column 1, a stray `}` almost always means an unbalanced brace earlier in the file — and a GString is the usual cause, because `{` inside an interpolation confuses naive brace counting and a missing quote hides the opening:

```groovy
// the unclosed quote is invisible at a glance; the parser reports the brace at the end
logger.info("payload ${body.toString() }
```

The next iteration, after fixing the quote:

```text
/home/ci/api/src/main/groovy/api/Route.groovy: 45: Apparent variable 'body' was found in a static scope but doesn't refer to a local variable, static field or class.
```

That is `@CompileStatic` doing its job: a name the dynamic path would have resolved through the script binding at runtime. Fix it with a real field or drop to `@TypeChecked` where the binding is deliberate. The mapping generalises — `startup failed` is syntax, `Apparent variable ... static scope` is a dynamic name under static compilation, and `Execution failed for task` with an empty cause means look above the failure block.

When a failure reproduces only in CI, bisect the environment instead of the code:

```bash
./gradlew :api:compileGroovy --no-build-cache --rerun-tasks         # caching out of the picture
./gradlew :api:compileGroovy --offline                              # resolution out of the picture
./gradlew :api:compileGroovy -Dorg.gradle.java.home=/opt/jdk-21     # the JDK CI actually uses
java -version && ./gradlew --version                                # what really ran
```

Three of those four have ended more "CI-only" investigations than any debugger session.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Could not find method implementation() for arguments [...]` | The `java`/`groovy` plugin is not applied where you used the block | Apply the plugin first; `implementation` does not exist in `buildscript {}` or `settings.gradle` |
| `A problem occurred evaluating root project` | A script-level error, usually an expression or a missing property | The real cause is the `Caused by:` below; `--stacktrace` shows the script line |
| `Execution failed for task ':compileGroovy'` | The Groovy compiler failed | The compiler diagnostic is printed above this line, with file and column |
| `Unsupported class file major version 65` | A JVM older than the bytecode it must load | Set a `toolchain` matching the dependency, or run Gradle on a newer JDK |
| `NoSuchMethodError: 'void com.acme.Foo.bar()'` at runtime | Two versions of the same library; the older one won | `dependencyInsight` to find the edge, then exclude or constrain |
| `Configuration cache problems found in this build` | A task action touched `project` or another build-script object at execution time | Pass values through `Property`/`Provider`, or read inputs from the task's fields |
| `Task ':jar' uses this output of task ':x' without declaring an explicit or implicit dependency` | A task consumed a file another task produces, with no declared relationship | Add `dependsOn`, or wire `inputs.files(otherTask)` |
| `Plugin [id: 'x', version: 'y'] was not found` | Plugin resolution failed | Add `pluginManagement { repositories { gradlePluginPortal() } }` in `settings.gradle`, or fix the version |
| `OutOfMemoryError: Metaspace` in the daemon | Too many plugins and classes for the default JVM sizing | Raise `org.gradle.jvmargs=-Xmx4g -XX:MaxMetaspaceSize=1g` in `gradle.properties` |
| `NotSerializableException` in a Jenkinsfile | CPS-transformed code holds a non-serializable object | Move the logic into a `@NonCPS` method and return plain values |

## Where it hurts at scale

**Configuration time is the tax on every build.** A 200-module repository that evaluates every build script spends 40–90 seconds before a single task runs, and pays it on `./gradlew :core:test` too. The fixes are cumulative and each one is measurable with `--profile`: configuration cache on, convention plugins instead of root-script `allprojects`, `tasks.register` instead of `task`, no file IO at configuration time, and version catalogs so a version number is read from one place instead of parsed out of five scripts. Gradle 9 makes the configuration cache the preferred execution mode, so a codebase that cannot enable it has a growing problem rather than a fixed one.

**Dynamic Groovy in build logic scales in neither direction.** Every untyped call in a convention plugin is a metaclass lookup at configuration time, on the critical path of every build. A `buildSrc` with a few hundred Groovy classes costs seconds of compilation whenever any of them changes, and because `buildSrc` is implicit that invalidates every compiled script. The migration that pays: move logic into `build-logic/` as an included build, convert the hot convention plugins to Kotlin, and keep Groovy for task bodies where its syntax genuinely is shorter.

**Isolated projects is the next cliff.** Parallel configuration requires that a project's configuration reads nothing from another project. The offenders are always the same: `rootProject.version`, `project(":other").tasks.named(...)`, and a `subprojects { }` block reaching into children. Each is a two-line fix and there are usually dozens, which is why the flag still sits behind an incubating property — check the current release notes for its status before planning around it.

**Tests become the long pole.** Once configuration and compilation are cached, wall clock is tests. Split by tag rather than by module (`useJUnitPlatform { excludeTags("slow") }` plus a separate `slowTest` task on CI), and shard across machines with `--tests` filters generated from a matrix. A suite that takes 25 minutes on one runner and 6 on four is cheaper than any amount of build tuning.

**Daemon memory is a global setting with local consequences.** `org.gradle.jvmargs=-Xmx4g -XX:MaxMetaspaceSize=1g` is fine for one build; ten concurrent CI jobs each reserving 4 GB is how an agent starts OOM-killing. Size from the profile, and remember the daemon heap is separate from the `Test` task's heap — a test JVM needs its own `maxHeapSize`, and a suite that OOMs in CI but not locally is usually that difference.

**Jenkins CPS is the other wall.** Pipeline scripts are transformed into a serialisable state machine, so any construct that cannot be serialised fails or, worse, resumes wrongly after a controller restart. At a hundred pipelines the shape that survives is `vars/` for a handful of global steps, `src/` for logic, `@NonCPS` on anything iterating a non-serialisable object, and no `GroovyShell` anywhere. A shared library that catches its own exceptions and logs them hides failures for years — let them propagate.

**Dependency sprawl, measured.** `./gradlew buildEnvironment` and `dependencies --configuration runtimeClasspath` grow monotonically unless something removes edges. A quarterly pass over every `By conflict resolution` entry in `dependencyInsight`, plus `--write-locks` after each bump, keeps the graph reviewable. The failure mode is not a broken build; it is a 900-line lockfile diff that nobody reads.

## Performance

The cost in a Gradle build is almost never your Groovy code. It is, in order: the configuration phase (evaluating scripts, resolving plugins), dependency resolution and metadata, task execution that cannot be skipped, and only then bytecode compilation. In a running Groovy application the cost is metaclass dispatch, boxing, and the allocation of closures and intermediate collections.

Measure first: `--profile` gives per-phase timings and a task breakdown; a build scan gives the timeline and cache-miss reasons; `--info` tells you which tasks ran versus were `UP-TO-DATE` or `FROM-CACHE`. Never tune before you have one of those three in front of you.

1. Turn on the configuration cache (`org.gradle.configuration-cache=true`). It is the preferred execution mode since Gradle 9 and skips the whole configuration phase on repeat builds.
2. Turn on the build cache (`org.gradle.caching=true`) and share it in CI. Local wins are modest; the CI win is large.
3. Enable `org.gradle.parallel=true` and size `org.gradle.workers.max` — real wins only in multi-module builds.
5. Stop doing work at configuration time: lazy `tasks.register`, `Provider`-based values, no `afterEvaluate`, no file IO while configuring.
6. Pin a toolchain and size the daemon once (`org.gradle.jvmargs`); a mis-sized daemon shows up as Metaspace exhaustion or GC pauses, not as a slow task.
7. On the Groovy side, `@CompileStatic` on hot classes, primitives instead of boxed `def`, `StringBuilder` for accumulation, and no closure allocation inside the inner loop.

The common optimisation that wastes time is sprinkling `@CompileStatic` across the codebase to fix a slow build. Build time is dominated by configuration, resolution and compilation; static compilation makes *compilation* slower and only helps runtime dispatch, so it is a runtime fix applied to a build problem. Equally wasted: `--parallel` on a single-module project, and `-Xmx` tuning before anyone has looked at a profile.

Calibrate against a real distribution rather than a feeling. A 120-module JVM repository on a 16-core runner, measured with `--profile`: configuration ~35 s cold and ~2 s with the configuration cache; dependency resolution ~8 s cold and ~1 s warm; `compileGroovy` ~90 s incremental and ~4 minutes clean; tests 12 minutes. That shape is why "make the build faster" nearly always means "stop configuring", not "compile faster". A single `println` inside a `subprojects { }` block, evaluated on every invocation, costs more over a week than the entire incremental compile of one module.

## Security

- `GroovyShell`, `Eval` and `evaluate()` on request data are remote code execution, not templating. Fix: never evaluate untrusted input; if a DSL is genuinely required, restrict it with `SecureASTCustomizer` plus a `SandboxTransformer` allowlist, and treat that as defence in depth, not a guarantee.
- Building an untrusted repository executes its code. A `build.gradle` or a plugin runs arbitrary JVM code at configuration time, before any test gate. Fix: never run `./gradlew` from a fork on a runner holding secrets; isolate, require review, and use a read-only token.
- Wrapper and distribution tampering. A modified `gradle-wrapper.jar` or an unpinned distribution URL gives an attacker the whole build. Fix: commit the wrapper, set `distributionSha256Sum` in `gradle-wrapper.properties`, and pass `--gradle-distribution-sha256-sum` on upgrades.
- Dependency substitution through repositories. `mavenLocal()`, plain-HTTP repositories and no verification let a local or machine-in-the-middle artefact win. Fix: HTTPS only, dependency verification (`gradle/verification-metadata.xml`) with checksums, and repository content filters.
- Secrets in `gradle.properties`, build scripts or `-P` arguments end up in git, in CI logs and in build scans. Fix: environment variables or the user-level `~/.gradle/gradle.properties`, injected by the CI secret store, and scrub `--info` output before pasting it.
- XXE in `XmlSlurper` / `XmlParser` when parsing uploaded XML. Fix: disallow DOCTYPE — `parser.setFeature('http://apache.org/xml/features/disallow-doctype-decl', true)` — and set `external-general-entities`/`external-parameter-entities` to false.

## Review checklist

1. Every public method and field has an explicit type; `def` is confined to locals.
2. `@CompileStatic` is present on classes with hot paths or wide call surfaces, and its absence is a decision, not an oversight.
3. No `if (x)` where `x` can legitimately be `0`, `''` or an empty collection.
4. Every interpolated value used as a key, in a set, or in a cache is `.toString()`-ed.
5. No `+=` on a list or string inside a loop.
6. New dependencies use exact versions from the version catalog, declared as `implementation` unless a public signature exposes the type.
7. No new work at configuration time: no leftover `println`, no file reads, no `afterEvaluate`, `tasks.register` not `task`.
8. Task actions read inputs from `Property`/`Provider` fields, not from `project`, and custom tasks declare `@Input`/`@Output`.
9. `./gradlew build` passes from a clean checkout with an empty `~/.gradle` cache.
10. `./gradlew check` is green, including CodeNarc and `spotlessCheck`, and `--configuration-cache-problems=fail` does not add a new problem.
11. No credentials, tokens or internal hostnames in any script, properties file or test resource.
12. Every `!`/`return` inside a closure was checked against the "returns from the closure" semantics, and exceptions in pipeline steps fail the stage and log their cause.
13. Groovy and Kotlin DSL are not mixed inside one file, and a migrated file compiles with the same task names as before.

## Style and conventions

Groovy has an official style guide and most shops follow about seventy per cent of it. The parts worth enforcing with a tool:

- **Two spaces, no tabs.** Groovy's convention, and the only one Spotless will not fight you on.
- **No semicolons**, except between two statements on one line, which you should not write anyway.
- **Single quotes for plain strings, double quotes only when interpolating.** Not cosmetic: it makes the presence of a `GString` visible at a glance, and it is the cheapest defence against the GString-as-map-key bug.
- **One public class per file, filename matching the class.** Groovy tolerates more; every IDE, CodeNarc rule and reviewer does not.
- **Explicit types on public signatures, `def` for locals.** The highest-value rule in this file.
- **`@CompileStatic` on new classes by default**, with `@TypeChecked` or nothing where dynamic dispatch is the point — DSLs, builders, `JsonSlurper` output.
- **Explicit imports**, no wildcards except `java.util.concurrent.*` and `groovy.transform.*`. A wildcard makes `Map` ambiguous in a file that also touches `groovy.json`, and costs compile time on large trees.

CodeNarc's default ruleset is reasonable but noisy. The rules that catch real Groovy bugs: `UnnecessaryGString`, `GStringExpressionWithinString`, `UnnecessarySemicolon`, `ExplicitCallToEqualsMethod`, `UnsafeImplementationAsMap`, and `DuplicateStringLiteral` (off by default — turn it on for message catalogues). A minimal ruleset:

```xml
<ruleset xmlns="http://codenarc.org/ruleset/1.0">
    <ruleset-ref path="rulesets/imports.xml"/>
    <ruleset-ref path="rulesets/unused.xml"/>
    <ruleset-ref path="rulesets/exceptions.xml"/>
    <rule class="org.codenarc.rule.naming.ClassNameSameAsFilenameRule"/>
    <rule class="org.codenarc.rule.dry.DuplicateStringLiteralRule">
        <property name="doNotApplyToFilesMatching" value=".*Spec\.groovy"/>
    </rule>
</ruleset>
```

Formatting is the one place Groovy has no official answer. `spotless { groovy { greclipse() } }` uses the Eclipse Groovy formatter and handles everything except long GStrings; `npm-groovy-lint --format` is the alternative with slightly different output. Pick one, run it in CI as a check rather than an apply, and commit `.editorconfig` so editors agree on the basics.

Build-script conventions that survive review:

1. `plugins { }` first, with `id("...")` — no `apply plugin:` in new files.
2. Repositories in `settings.gradle`'s `dependencyResolutionManagement`, not repeated per project.
3. Versions only from `gradle/libs.versions.toml`; a literal version string in a `build.gradle` is a review comment.
4. Task registration grouped at the bottom, configuration at the top, no `println` — `logger.lifecycle`, and only when the output is genuinely wanted.
5. Convention plugins named `<org>.<language>-conventions`, applied by id, so every module reads `plugins { id("demo.groovy-conventions") }`.
6. No `afterEvaluate`, no `project.` prefix inside a `build.gradle`, no `rootProject` from a subproject.

Jenkins shared libraries are stricter: `vars/` filenames are lowercase and become global step names, `src/` holds classes under package paths, `@NonCPS` goes on every method that uses an iterator, and the `Jenkinsfile` itself contains sequencing and nothing else.

## History and versions

Groovy 1.0 arrived in 2007 as a JVM scripting language with closures and builders. 2.0 (2012) brought `@CompileStatic`, `invokedynamic` and a much faster runtime; 3.0 (2020) was mostly a parity-and-performance release; 4.0 (2022) moved the artefacts to the `org.apache.groovy` group, dropped the ancient `groovy.util` baggage, and required Java 8+; 5.0 (August 2025) requires JDK 17 to build with JDK 11 as the minimum runtime, supports records and sealed types properly, and was tested on JDK 11 through 25. 6.0 is in progress and requires JDK 17, with the arrow-`switch` expression change (GROOVY-12255) as the migration hazard most likely to bite a test suite.

Gradle 1.0 (2012) replaced Maven XML with a Groovy DSL and a task graph; 4.0 (2017) introduced the Kotlin DSL; 7.0 (2021) introduced version catalogs; 8.0 (2023) made the Kotlin DSL the default for `gradle init`; 9.0 (2025-07-31) requires Java 17+, adopts SemVer, uses Kotlin 2 and Groovy 4 internally, and makes the configuration cache the preferred execution mode. Patch releases are frequent — 9.9.0 on 2026-11-06, 9.9.4 on 2026-12-10 — and several are security fixes, so a pinned wrapper needs a scheduled bump rather than an "it works" policy.

## Primary sources and version checks

- [Groovy 5.0 release notes](https://groovy-lang.org/releasenotes/groovy-5.0.html)
- [Groovy documentation](https://groovy-lang.org/documentation.html)
- [Groovy downloads and JVM requirements](https://groovy.apache.org/download.html)
- [Gradle user manual](https://docs.gradle.org/current/userguide/userguide.html)
- [Gradle release notes](https://docs.gradle.org/current/release-notes.html)
- [Upgrading to Gradle 9](https://docs.gradle.org/current/userguide/upgrading_major_version_9.html)
- [Configuration cache](https://docs.gradle.org/current/userguide/configuration_cache.html)
- [Spock Framework reference documentation](https://spockframework.org/spock/docs/2.5/index.html)
