# Groovy / Gradle

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm OO + functional scripting on the JVM; dynamic by default, opt-in static via `@CompileStatic` / `@TypeChecked` |
| Runtime or VM | JVM, compiled to bytecode with `invokedynamic` call sites; Groovy 5 needs JDK 11+, Groovy 6 needs JDK 17+; Gradle 9 needs JDK 17+ to run |
| Package and build tool | Gradle via the committed wrapper (`./gradlew`); artifacts from Maven Central; SDKMAN for the standalone `groovy` CLI |
| Test runner | JUnit 5 through the Gradle `test` task; Spock (`spock-core`) for Groovy-native specs; TestKit for build logic |
| Linter | CodeNarc, through the Gradle `codenarc` plugin |
| Formatter | No official formatter; Spotless with the Eclipse Groovy formatter, or npm-groovy-lint |
| Debugger | JDWP attach: `./gradlew run --debug-jvm` for the app, `-Dorg.gradle.debug=true` for the build; `jdb` or an IDE |
| Profiler | `./gradlew --profile` for the build; JFR or async-profiler for the application |

## Snapshot

Groovy is a dynamic JVM language with optional static compilation: every class compiles to ordinary bytecode, and `@CompileStatic` turns method calls into direct JVM invocations while leaving the default path going through the metaclass registry. Memory is the JVM's — heap generations, no manual control, and no value types, so a `def` holding an `Integer` is a boxed object like any other. Concurrency is Java's: threads, executors, `java.util.concurrent`, and on the build side Gradle's daemon plus worker processes and parallel task execution. It is built with `groovyc` (or `gradle compileGroovy`) and run on any JVM, and today its centre of gravity is Gradle build scripts and convention plugins, Jenkins pipeline definitions, Spock test suites, and DSLs layered over Java libraries. Plain application code in Groovy is mostly legacy or deliberately small glue — new application code on the JVM is usually Kotlin or Java.

## Project structure

```
my-lib/
├── settings.gradle.kts        # build name and included modules; the first file Gradle reads
├── build.gradle.kts           # plugins, dependencies, tasks (or build.gradle for the Groovy DSL)
├── gradle.properties          # build-wide flags: jvmargs, caching, parallel, configuration cache
├── gradle/
│   ├── libs.versions.toml     # version catalog — the single place a version number lives
│   └── wrapper/               # gradle-wrapper.properties pins the Gradle version + checksum
├── gradlew, gradlew.bat       # committed wrapper scripts (and gradle-wrapper.jar)
├── build-logic/               # included build holding convention plugins, for multi-module repos
│   └── src/main/kotlin/       # one plugin per convention, applied by id
├── src/
│   ├── main/
│   │   ├── groovy/            # production .groovy sources
│   │   └── resources/         # files resolved from the classpath
│   └── test/
│       ├── groovy/            # Spock Specs and JUnit tests
│       └── resources/
└── build/                     # generated output; never edited, never committed
```

Beginners put shared configuration in `allprojects { }` / `subprojects { }` blocks in the root script instead of a convention plugin under `build-logic/`, which makes every module depend on the root script. They put test fixtures and helpers under `src/main/groovy` so they ship inside the jar. And they put credentials in `gradle.properties` at the project root, which is committed — the user-level `~/.gradle/gradle.properties` and environment variables are the places for those.

## Toolchain

```bash
# create a project
gradle init --type groovy-application --dsl kotlin --project-name demo --package demo
./gradlew wrapper --gradle-version 9.9.4          # pin the wrapper; commit gradlew + the jar
sdk install groovy 5.1.4                          # standalone CLI only; Gradle brings its own Groovy

# dependencies
./gradlew dependencies --configuration runtimeClasspath
./gradlew dependencyInsight --dependency guava --configuration runtimeClasspath
./gradlew buildEnvironment                        # the buildscript/plugin classpath

# build and run
./gradlew build
./gradlew compileGroovy
./gradlew run                                     # application plugin
./gradlew installDist                             # runnable tree in build/install/<name>/bin

# test
./gradlew test
./gradlew test --tests 'demo.*Spec' --info
./gradlew test --rerun-tasks                      # ignore up-to-date checks

# lint, format, static check
./gradlew codenarcMain codenarcTest
./gradlew spotlessCheck
./gradlew spotlessApply
./gradlew compileGroovy                           # fails on @CompileStatic / @TypeChecked errors
./gradlew check                                   # test + codenarc + spotlessCheck
./gradlew build --warning-mode all                # every Gradle deprecation warning

# package
./gradlew jar
./gradlew distZip

# debug and measure
./gradlew run --debug-jvm                         # app suspends, waiting on port 5005
./gradlew help -Dorg.gradle.debug=true --no-daemon # debug the build script itself
./gradlew build --stacktrace --info
./gradlew build --profile                         # report in build/reports/profile
./gradlew build --scan                            # build scan; needs a scan endpoint
./gradlew build --configuration-cache-problems=fail

# Groovy without a build
groovy script.groovy
groovy -e 'println 1/2'
groovysh
groovyConsole
```

`--debug-jvm` comes from the `application` plugin and applies to `run`. `-Dorg.gradle.debug=true` starts the daemon under JDWP on port 5005 and suspends until a debugger attaches; add `--no-daemon` so you debug the build you are looking at, `-Dorg.gradle.debug.suspend=false` to not wait, and `-Dorg.gradle.debug.port=5006` to move it.

## Idioms that matter

- Use `def` for locals and real types on every public signature. `def` erases the contract, defeats `@CompileStatic`, and moves a compile error to production.
- Put `@CompileStatic` on anything in a hot path, anything large, and anything you want the compiler to check. Dynamic calls go through a metaclass cache lookup; static compilation emits a normal JVM call.
- Groovy truth is not null-checking: `0`, `0.0`, `''`, `[]`, `[:]`, `null` and `false` are all false. `if (!count)` therefore skips a legitimate zero — test `count == null` and `count == 0` separately.
- `==` is `equals()`, `is` is reference identity. This is inverted from Java and is the single most common misreading of Groovy code.
- `/` on two integers produces a `BigDecimal`: `1/2 == 0.5`. Use `intdiv` for integer division, and integer cents or `BigDecimal` for money — never `double`.
- A GString hashes differently from the String it renders to. Interpolated values used as map keys, set members, cache keys or annotation values must be `.toString()` first.
- `return` inside a closure returns from the closure, not the method. `list.each { if (it.bad) return }` does not stop the loop — use `any`, `every`, `find` or a real `for`.
- `?.` and the Elvis operator collapse null chains: `a?.b?.c ?: fallback` replaces three nested checks, and `?:` treats Groovy-false as missing, so do not use it on a count.
- In Gradle, declare and do not execute: `tasks.register` (lazy) over `task` (eager), `providers.gradleProperty` over reading a file, `doLast` for the work itself.
- Prefer `implementation` over `api`. `api` puts the dependency on consumers' compile classpath and defeats compile avoidance, so one change rebuilds everything downstream.
- Anything a task reads at execution time must come from a `Provider` or a task input. Touching `project`, `rootProject` or a build-script object inside a task action is what breaks the configuration cache.
- When writing a DSL, set `delegate`, set `resolveStrategy = Closure.DELEGATE_FIRST`, and annotate the closure parameter `@DelegatesTo` — otherwise methods resolve against the owner and `@CompileStatic` cannot see them.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| GString used as a map key or set member | Lookup returns null though the entry is visibly there | `.toString()` the key at the boundary; keep keys typed `String` |
| Groovy truth swallowing a zero or empty value | A branch never taken when the count is 0 or the list legitimately empty | Explicit `== null`, `isEmpty()`, or `!= 0` |
| Undeclared variable read | `MissingPropertyException: No such property: xyz` at runtime | Declare with `def` or a type; assign to a field, not a script binding |
| Dynamic dispatch hides a typo | `MissingMethodException: No signature of method` on a method that "exists" | `@CompileStatic` on the class; check argument types, not just names |
| Two versions of one library on the runtime classpath | Build green, `NoSuchMethodError` or `NoClassDefFoundError` at runtime | `dependencyInsight --dependency X --configuration runtimeClasspath`, then `resolutionStrategy` or a BOM |
| Work done at configuration time | Builds get slower as the project grows; cache never hits | Move into `doLast`/task actions; use lazy `Provider`s |
| `api` where `implementation` belongs | Every downstream module recompiles on an unrelated change | Switch to `implementation`; keep `api` for types in your public signatures |
| Floating dependency versions (`1.+`, `latest.release`, `-SNAPSHOT`) | Same commit builds differently on different days | Pin exact versions in `libs.versions.toml`; lockfiles for the rest |
| `list += item` or `String += s` in a loop | Quadratic time and heavy GC on large inputs | `addAll` on a pre-sized list; `StringBuilder` or `join` for strings |
| Mutating a collection inside `each` | `ConcurrentModificationException`, or silently skipped elements | `removeAll`, `retainAll`, or iterate a copy |
| Integer division and float money | Off-by-a-cent totals that never reconcile | `BigDecimal` with an explicit scale, or long cents |
| Jenkins CPS with a non-serializable object | `NotSerializableException` or a pipeline that resumes wrongly after a restart | Isolate the code in a `@NonCPS` method and return only serializable values |
| Custom task always out of date | Task reruns on every build with no input change | Declare `@Input`, `@InputFiles`, `@OutputDirectory` on the task class |
| Toolchain and JVM mismatch | `Unsupported class file major version 6x` | `java { toolchain { languageVersion = JavaLanguageVersion.of(21) } }` and a matching daemon JVM |
| Mixing Groovy and Kotlin DSL syntax | `build.gradle` with `=`-style Kotlin assignments, or `.kts` with Groovy `apply plugin:` | Match the file extension; migrate whole files, never lines |
| Closure resolving against the wrong object | A method inside a DSL block hits the enclosing class instead of the delegate | Set `resolveStrategy`, or call `delegate.method()` explicitly |

## Debugging

Attach a debugger two ways. For application code, `./gradlew run --debug-jvm` starts the app suspended on port 5005; point an IDE remote configuration or `jdb -attach 5005` at it. For build logic, `./gradlew <task> -Dorg.gradle.debug=true --no-daemon` does the same for the daemon process, which is the only way to step through a `build.gradle` or a convention plugin.

A Gradle stack trace has three layers: the `What went wrong` summary, a `Try:` hint, and then the `Caused by:` chain. The summary is almost always a wrapper — `Execution failed for task ':compileGroovy'` says nothing, and the actual compiler error is printed above it. Read from the last `Caused by:` upward, and use `--full-stacktrace` when a plugin swallows the cause. A `Groovy` stack trace is a Java trace with `<script>`-style and `Script1.run` frames, so the interesting line is the first frame in your own package.

```bash
./gradlew build --stacktrace                    # full cause chain
./gradlew build --info                          # task outcomes: UP-TO-DATE, FROM-CACHE, executed
./gradlew build --debug > build.log 2>&1        # last resort; grep, never read it whole
./gradlew build --dry-run                       # task graph and order, nothing executed
./gradlew dependencyInsight --dependency guava --configuration runtimeClasspath
./gradlew build --rerun-tasks --no-build-cache  # rule out caching before believing a repro
./gradlew --stop                                # kill a wedged daemon or a stale lock
groovy -e 'println [1,2,3].collect { it * 2 }'  # test an expression without a build
```

Inside a closure that "does nothing", print `owner`, `delegate`, `thisObject` and `getResolveStrategy()`. In a Jenkins pipeline, wrap shell steps in `sh 'set -x; ...'` and read the stage log rather than the build summary.

Three tells identify the usual culprit. A failure that only happens in CI points at build cache, toolchain JVM or `~/.gradle` state — verify with `--no-build-cache`, `--offline` and `java -version`. A runtime `NoSuchMethodError` with a green build means two versions of one library on the runtime classpath, which `dependencyInsight` names in one command. A `MissingPropertyException` or `MissingMethodException` on a name that plainly exists means dynamic dispatch landed on the wrong object: a typo in a `Map` key, a closure with the wrong delegate, or a map being treated as a bean.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Could not resolve all files for configuration ':runtimeClasspath'` | One or more coordinates failed to download | Read the nested `Could not find x:y:z` line: wrong version, missing repository, or bad credentials |
| `Could not find method implementation() for arguments [...]` | The java/groovy plugin is not applied where you used the block | Apply the plugin first; `implementation` does not exist in `buildscript {}` or `settings.gradle` |
| `A problem occurred evaluating root project` | A script-level error, usually an expression or a missing property | The real cause is the `Caused by:` below; `--stacktrace` shows the script line |
| `Execution failed for task ':compileGroovy'` | The Groovy compiler failed | The compiler diagnostic is printed above this line, with file and column |
| `Unsupported class file major version 65` | A JVM older than the bytecode it must load | Set a `toolchain` matching the dependency, or run Gradle on a newer JDK |
| `No matching variant of project :x was found` | A requested attribute (Java version, platform) has no matching variant | Align `java.toolchain` and the `org.gradle.jvm.version` attribute between producer and consumer |
| `NoSuchMethodError: 'void com.acme.Foo.bar()'` at runtime | Two versions of the same library; the older one won | `dependencyInsight` to find the edge, then exclude or constrain |
| `MissingPropertyException: No such property: foo for class: Bar` | Typo, undeclared variable, or a GString key that never matched | Check the spelling and the key type; `@CompileStatic` turns this into a compile error |
| `MissingMethodException: No signature of method ... is applicable for argument types` | Right name, wrong argument types or arity | Print `args.getClass()` / `args*.getClass()` at the call site |
| `Configuration cache problems found in this build` | A task action touched `project` or another build-script object at execution time | Pass values through `Property`/`Provider`, or read inputs via the task's fields |
| `Task ':jar' uses this output of task ':x' without declaring an explicit or implicit dependency` | A task consumed a file another task produces, with no declared relationship | Add `dependsOn`, or wire `inputs.files(otherTask)` |
| `Plugin [id: 'x', version: 'y'] was not found` | Plugin resolution failed | Add `pluginManagement { repositories { gradlePluginPortal() } }` in `settings.gradle`, or fix the version |
| `OutOfMemoryError: Metaspace` in the daemon | Too many plugins/classes for the default JVM sizing | Raise `org.gradle.jvmargs=-Xmx4g -XX:MaxMetaspaceSize=1g` in `gradle.properties` |
| `NotSerializableException` in a Jenkinsfile | CPS-transformed code holds a non-serializable object | Move the logic into a `@NonCPS` method and return plain values |

## Performance

The cost in a Gradle build is almost never your Groovy code. It is, in order: the configuration phase (evaluating scripts, resolving plugins), dependency resolution and metadata, task execution that cannot be skipped, and only then bytecode compilation. In a running Groovy application the cost is metaclass dispatch, boxing, and allocation of closures and intermediate collections.

Measure first: `--profile` gives per-phase timings and a task breakdown; a build scan gives the timeline and cache-miss reasons; `--info` tells you which tasks ran versus were `UP-TO-DATE` or `FROM-CACHE`. Never tune before you have one of those three in front of you.

1. Turn on the configuration cache (`org.gradle.configuration-cache=true`). It is the preferred execution mode since Gradle 9 and skips the whole configuration phase on repeat builds.
2. Turn on the build cache (`org.gradle.caching=true`) and share it in CI. Local wins are modest; the CI win is large.
3. Enable `org.gradle.parallel=true` and size `org.gradle.workers.max` — real wins only in multi-module builds.
4. Use `implementation` over `api` so compile avoidance holds and downstream modules are not recompiled for a change they cannot see.
5. Stop doing work at configuration time: lazy `tasks.register`, `Provider`-based values, no `afterEvaluate`, no file IO while configuring.
6. Pin a toolchain and size the daemon once (`org.gradle.jvmargs`); a mis-sized daemon shows up as Metaspace or GC pauses, not as a slow task.
7. On the Groovy side, `@CompileStatic` on hot classes, primitives instead of boxed `def`, `StringBuilder` for accumulation, and no closure allocation inside the inner loop.
8. Keep the build declarative — a `build.gradle` that reads files, calls a REST API or loops over directories is a build that cannot be cached.

The common optimisation that wastes time is sprinkling `@CompileStatic` across the codebase to fix a slow build. Build time is dominated by configuration, resolution and compilation; static compilation makes *compilation* slower and only helps runtime dispatch, so it is a runtime fix applied to a build problem. Equally wasted: `--parallel` on a single-module project, which has nothing to run in parallel.

## Security

- `GroovyShell`, `Eval` and `evaluate()` on request data are remote code execution, not templating. Fix: never evaluate untrusted input; if a DSL is genuinely required, restrict it with `SecureASTCustomizer` plus a `SandboxTransformer` allowlist, and treat that as defence in depth, not a guarantee.
- Building an untrusted repository executes its code. A `build.gradle` or a plugin runs arbitrary JVM code at configuration time, before any test gate. Fix: never run `./gradlew` from a fork on a runner holding secrets; isolate, require review, and use a read-only token.
- Wrapper and distribution tampering. A modified `gradle-wrapper.jar` or an unpinned distribution URL gives an attacker the whole build. Fix: commit the wrapper, set `distributionSha256Sum` in `gradle-wrapper.properties`, and pass `--gradle-distribution-sha256-sum` on upgrades.
- Dependency substitution through repositories. `mavenLocal()`, plain-HTTP repositories and no verification let a local or MITM artifact win. Fix: HTTPS only, `dependencyVerification { verify(...) }` with checksums, and repository content filters.
- Secrets in `gradle.properties`, build scripts or `-P` arguments end up in git, in CI logs and in build scans. Fix: environment variables or the user-level `~/.gradle/gradle.properties`, injected by the CI secret store, and scrub `--info` output before pasting it.
- Shell injection in Jenkins pipelines: `sh "deploy.sh ${params.branch}"` interpolates a parameter straight into a shell. Fix: pass values through `withEnv` and reference `"$BRANCH"` from a single-quoted script body.
- XXE in `XmlSlurper` / `XmlParser` when parsing uploaded XML. Fix: disallow DOCTYPE — `parser.setFeature('http://apache.org/xml/features/disallow-doctype-decl', true)` — and set `external-general-entities`/`external-parameter-entities` to false.
- Java deserialization of untrusted bytes (`ObjectInputStream`, session replication, RMI) is a gadget-chain RCE. Fix: do not deserialize untrusted data; use a data format, and a serialization filter where you cannot avoid it.

## Review checklist

1. Every public method and field has an explicit type; `def` is confined to locals.
2. `@CompileStatic` is present on classes with hot paths or wide call surfaces, and its absence is a decision, not an oversight.
3. No `if (x)` where `x` can legitimately be `0`, `''` or an empty collection.
4. Every interpolated value used as a key, in a set, or in a cache is `.toString()`-ed.
5. No `+=` on a list or string inside a loop.
6. New dependencies use exact versions from the version catalog, declared as `implementation` unless a public signature exposes the type.
7. No new work at configuration time: no `println` debugging left in, no file reads, no `afterEvaluate`, `tasks.register` not `task`.
8. Task actions read inputs from `Property`/`Provider` fields, not from `project`, and custom tasks declare `@Input`/`@Output`.
9. `./gradlew build` passes from a clean checkout with an empty `~/.gradle` cache.
10. `./gradlew check` is green, including CodeNarc and `spotlessCheck`.
11. No credentials, tokens or internal hostnames in any script, properties file or test resource.
12. Every `!`/`return` inside a closure was checked for the "returns from the closure" semantics, and exceptions in pipeline steps fail the stage and log their cause.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://groovy-lang.org/documentation.html](https://groovy-lang.org/documentation.html)
- [https://docs.gradle.org/current/userguide/userguide.html](https://docs.gradle.org/current/userguide/userguide.html)
