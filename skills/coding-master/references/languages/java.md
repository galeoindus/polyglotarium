# Java

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Nominal, statically typed OO with single inheritance; generics are erased; lambdas and streams give a functional subset |
| Runtime or VM | JDK 27 is the latest Java SE release checked on 2026-12-21; JDK 25 is the latest LTS release; JVM implementations include HotSpot |
| Package and build tool | Maven (`pom.xml`) or Gradle (`build.gradle.kts`), always invoked through the committed `./mvnw` or `./gradlew` |
| Test runner | JUnit 5 (Jupiter), executed by Maven Surefire/Failsafe or the Gradle `test` task |
| Linter | Error Prone (compiler plugin), SpotBugs (bytecode), Checkstyle (style rules) |
| Formatter | google-java-format, normally driven by Spotless |
| Debugger | JDWP over a socket: IDE remote attach, `jdb`, plus `jcmd`/`jstack` on a live process |
| Profiler | JDK Flight Recorder (`jfr`) and async-profiler |

## Snapshot

As checked on 2026-12-21, JDK 27 is the current feature release and JDK 25 is the current LTS release. Structured Concurrency remains a seventh-preview API in JDK 27; preview APIs require explicit enablement and may change.

Java is nominally typed and statically checked. Generic type information is partly erased at compile time: a type variable is replaced by its erasure (often its leftmost bound, or `Object` when unbounded), with compiler-inserted casts and bridge methods where needed; it is not accurate to say every generic is simply replaced by `Object`. The distinction between primitives and boxed reference types is part of the language semantics. Objects are garbage-collected; code should release external resources explicitly with `AutoCloseable`/try-with-resources rather than relying on finalization. Concurrency includes platform threads and `java.util.concurrent`; virtual threads are standard since JDK 21 and are aimed at high-throughput workloads with many blocking tasks, not faster CPU execution. In JDK 27, structured concurrency remains a preview API (seventh preview), so production use needs an explicit preview-feature decision and matching runtime/compiler flags. As checked on 2026-12-21, JDK 27 is the latest Java SE release and JDK 25 is the latest LTS release. `javac` compiles to class files whose bytecode target affects the minimum compatible JVM; native-image tooling is an alternative deployment route with its own constraints.

## Project structure

```
app/
├── pom.xml                      build definition (or build.gradle.kts + settings.gradle.kts)
├── mvnw  mvnw.cmd  .mvn/        wrapper: pins the Maven version for every machine and CI
├── src/main/java/com/acme/      production code; package name must equal the directory path
│   ├── module-info.java         optional JPMS descriptor: requires / exports / opens
│   └── order/OrderService.java
├── src/main/resources/          files copied onto the runtime classpath (properties, logback.xml)
├── src/test/java/com/acme/      unit tests, mirroring the main package tree
├── src/test/resources/          fixtures visible to tests only, never shipped
└── target/                      compiled classes, jars, reports (Gradle: build/); never committed
```

The two placement errors that cost the most time: a class whose `package` declaration does not match its directory — the IDE may still resolve it, but `mvnw`/`gradlew` compile the tree and fail — and configuration files such as `application.properties` or `logback.xml` dropped next to the `.java` sources, where they are not on the classpath at all. Test-only fixtures belong in `src/test/resources`; putting them in `src/main/resources` ships megabytes of junk inside the artifact. In a multi-module build, a class that lives in the wrong module compiles in the IDE's flattened view and breaks `mvnw install` with a missing dependency.

## Toolchain

```bash
# create a project (no wrapper exists yet in an empty directory)
mvn archetype:generate -DgroupId=com.acme -DartifactId=app \
  -DarchetypeArtifactId=maven-archetype-quickstart -DinteractiveMode=false
cd app && mvn wrapper:wrapper                 # generates ./mvnw; commit it
gradle init --type java-application --dsl kotlin --test-framework junit-jupiter --package com.acme
```

```bash
# dependencies
./mvnw dependency:tree -Dincludes=com.google.guava:guava
./mvnw dependency:analyze                     # declared-but-unused, used-but-undeclared
./mvnw versions:display-dependency-updates    # needs the versions plugin in the POM
./gradlew dependencies --configuration runtimeClasspath
```

```bash
# build and type-check (javac is the type checker; there is no separate step)
./mvnw -q compile                             # compile only
./mvnw -q -DskipTests package                 # jar into target/
./gradlew compileJava
javac -Xlint:all -Werror -d out $(find src/main/java -name '*.java')   # outside a build tool
```

```bash
# run
./mvnw -q exec:java -Dexec.mainClass=com.acme.App
java -jar target/app-1.0-SNAPSHOT.jar
./gradlew run --args="--port=8080"
jshell --class-path target/classes            # REPL against your compiled code
```

```bash
# test
./mvnw test
./mvnw -Dtest=OrderServiceTest#rejectsNegativeQuantity test
./mvnw -q verify                              # Surefire unit + Failsafe integration tests
./gradlew test --tests "com.acme.OrderServiceTest"
```

```bash
# lint and format
./mvnw checkstyle:check
./mvnw spotbugs:check
./gradlew spotlessCheck          # google-java-format check
./gradlew spotlessApply          # rewrite in place
```

```bash
# package and ship
./mvnw -q -DskipTests package                 # plain jar; use shade/assembly or spring-boot:repackage for a fat jar
jlink --add-modules java.base,java.sql --output runtime    # trimmed JRE to ship alongside it
jpackage --type app-image --input target --main-jar app-1.0-SNAPSHOT.jar --name App
```

```bash
# debug
java -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005 -jar target/app.jar
jdb -attach 5005
jcmd <pid> Thread.print                       # thread dump without jstack
jcmd <pid> GC.heap_info
jstack -l <pid> > threads-1.txt
jmap -dump:live,format=b,file=heap.hprof <pid>
java -XX:StartFlightRecording=filename=rec.jfr,duration=60s -jar target/app.jar
jfr print --events jdk.ObjectAllocationSample rec.jfr
```

## Idioms that matter

- Use `record` for data carriers: you get `equals`, `hashCode` and `toString` generated from the components, so the pair can never drift apart and the value is immutable unless a component is mutable.
- `final` on fields, parameters not reassigned, and no setters: immutability is what makes an object safe to share across threads without a lock, and it makes the compiler enforce your intent.
- `Optional<T>` as a return type only — never a field, never a parameter, never `get()` without checking. It documents absence in the signature; as a field it just adds an allocation and a second kind of null.
- Try-with-resources for everything `AutoCloseable`. It closes on the exception path too, and `try (var in = ...)` reads the same as a plain declaration.
- Streams for transforms without early exit; a `for` loop when you need `break`, an index, checked exceptions, or mutation. A stream that throws in the middle gives a stack trace through `ReferencePipeline` frames and no line number you care about.
- Unchecked exceptions for programming errors, checked exceptions for recoverable contract failures, and never `catch (Exception e) {}`. A swallowed exception converts a loud failure into corrupt data.
- `List.of` / `Map.of` for immutable literals, `new ArrayList<>(existing)` for a mutable copy. `Arrays.asList` and `List.of` are fixed-size: `add` throws `UnsupportedOperationException`.
- `BigDecimal` for money with an explicit `RoundingMode` and scale, or `long` minor units. `double` cannot represent 0.10 and the error compounds across arithmetic.
- `equals` and `hashCode` together or neither, built from the same fields, using `Objects.equals` and `Objects.hash`; a mutable field in either breaks every hash-based collection.
- `java.util.concurrent` over hand-rolled `synchronized`: `ConcurrentHashMap`, `ExecutorService`, `CompletableFuture`, `AtomicLong`, with locks held for the shortest possible region and no foreign calls inside them. For fan-out, virtual threads (JDK 21+) make blocking I/O per request affordable, while CPU-bound work belongs on a fixed pool of one thread per core; virtual threads do not speed up computation, and they pin their carrier thread inside `synchronized` blocks and native calls.
- Pattern matching for `switch` over a `sealed` hierarchy, so adding a subtype is a compile error rather than a silently missing branch.
- Log with a parameterised logger call (`log.debug("order {} failed", id)`), not string concatenation: the message is not built when the level is off, and the logger can escape the value.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| A method returns `null` on absence | `NullPointerException` far from the cause, at the call site that dereferences | Return `Optional` or an empty collection; fail fast in the producer |
| `==` on `String` or boxed numbers | Works in tests because of the `Integer` cache (-128..127) and string interning, fails in production | `equals`, or `Objects.equals` for nullable operands |
| `equals` without `hashCode` | Object goes into a `HashMap` and can never be found again; `contains` returns false | Override both, or use a `record` |
| Mutable object as a map key | Entry disappears after the key is modified; `get` returns null for a key that is visibly present | Immutable keys only |
| Unclosed resource | Connection pool exhaustion hours later; file handles leak on the exception path | Try-with-resources |
| Swallowed exception | Green logs, wrong data; the failure surfaces as a downstream symptom | Log with context and rethrow, or handle deliberately |
| `catch (Exception e)` around a broad block | Swallows `InterruptedException`, leaving the interrupt flag cleared and shutdown hanging | Catch narrowly; on `InterruptedException`, `Thread.currentThread().interrupt()` |
| `ConcurrentModificationException` | Iterating a collection while another path mutates it, often from a listener | Iterate a copy, use `Iterator.remove`, or a concurrent collection |
| `int` overflow | Negative totals and IDs past 2.1 billion; wraps silently, no exception | `long` or `Math.addExact`/`multiplyExact` |
| Integer division | `5 / 2 == 2`; percentages and averages quietly truncate | Convert to `double`/`BigDecimal` before dividing, and state the rounding |
| `BigDecimal.equals` | `1.0` and `1.00` compare unequal, so the guard never fires | `compareTo(...) == 0` for value equality; `equals` only for scale-exact comparison |
| `Arrays.asList` or `List.of` mutated | `UnsupportedOperationException` at `add`/`remove` | `new ArrayList<>(...)` for a mutable copy |
| `Collectors.toMap` with a duplicate key | `IllegalStateException: Duplicate key` on real data, never on the fixture | Pass a merge function: `toMap(k, v, (a, b) -> b)` |
| Autoboxing unboxing of a null | NPE on a `?:`/ternary or comparison that mixes `Integer` and `int` | Keep the type boxed, or `Objects.requireNonNullElse(value, 0)` |
| Shared mutable static or `SimpleDateFormat` | Wrong results only under concurrency; tests pass single-threaded | Instance state, `DateTimeFormatter` (immutable, thread-safe) |
| Comparator that violates the contract | `IllegalArgumentException: Comparison method violates its general contract!` from TimSort, non-deterministically | Make the comparator total and consistent; never subtract ints, use `Comparator.comparingInt` |
| `String` concatenation in a loop | Quadratic time and GC pressure in a hot path | `StringBuilder`, or a single `String.join`/`Collectors.joining` |
| Blocking inside a `CompletableFuture` default pool | Everything stalls at `ForkJoinPool.commonPool` parallelism | Supply an explicit executor sized for the work |

## Debugging

Attach with `-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005` and a remote-debug configuration pointing at that port; `suspend=y` when you need to break before `main` runs. For containers, publish 5005 and bind to `*:5005` — the old `address=5005` form only listens on localhost on modern JDKs.

A Java stack trace reads bottom-up for causality and top-down for the symptom: the topmost frame is where it broke, and the frames below it are how you got there. The first line is the exception type plus message; the `Caused by:` chain below it is the real story, and the *deepest* `Caused by` is usually the root. Filter to frames in your own packages — the useful frame is rarely the first one when reflection, proxies or stream pipelines are involved. From JDK 15 the helpful NPE message is on by default and names the null expression, so `Cannot invoke "com.acme.Order.getId()" because "order" is null` is literal information, not a guess.

```bash
jcmd <pid> Thread.print                          # one dump
jstack -l <pid> > t1.txt; sleep 5; jstack -l <pid> > t2.txt   # two dumps, five seconds apart
jcmd <pid> GC.heap_info                          # live heap and collector state
jcmd <pid> VM.native_memory summary              # needs -XX:NativeMemoryTracking=summary at start
java -Xlog:gc*:file=gc.log:time,uptime -jar app.jar
jcmd <pid> JFR.start name=prof duration=60s filename=rec.jfr
```

For a hang, take two thread dumps and look for threads parked in the same frame across both; a `BLOCKED` thread's dump line names the lock owner (`waiting to lock <0x...>` and `locked by`), which is the actual culprit. For memory, take a heap dump with `-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/tmp` already set in production, then read the dominator tree rather than the histogram — the biggest retained set, not the biggest class count, is what will kill you. For CPU, JFR or async-profiler, not sampling `top`.

The three tells that identify the usual culprit: a `NullPointerException` whose message names a value returned by exactly one call — the defect is in that producer, not the line that threw; a thread dump where every worker is `WAITING` on the same pool or connection pool — the bug is a leaked resource or an undersized pool, not slow code; and a `Caused by` chain that ends in a driver or library frame you did not write — you are probably passing it invalid input or a stale version, so check the arguments and `dependency:tree` before reading its source.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `java.lang.NoSuchMethodError` | A method existed at compile time and is gone at runtime — two versions of one library on the classpath | `./mvnw dependency:tree`, find the duplicate, pin it in `dependencyManagement` |
| `java.lang.NoClassDefFoundError` | The class was present at compile time, absent or failed to initialise at runtime | Check the runtime classpath and any static initialiser that threw |
| `java.lang.ClassNotFoundException` | The name is wrong or the jar is not on the classpath (often a missing driver at runtime scope) | Fix the artifact or scope; check `java -cp` and the fat-jar contents |
| `UnsupportedClassVersionError: ... class file version 65.0` | Bytecode compiled for a newer JDK than the one running it | Raise the runtime JDK, or set `--release` to the target |
| `OutOfMemoryError: Java heap space` | Live objects exceed `-Xmx` | Heap dump, find the retained set; raise `-Xmx` only after you know why |
| `OutOfMemoryError: Metaspace` | Classes are being created without bound — usually a classloader leak on redeploy | Dump and inspect classloaders; `jcmd <pid> VM.classloader_stats` |
| `java.lang.StackOverflowError` | Unbounded recursion, frequently from `toString`/`equals` on a cyclic object graph or a bad regex | Fix the cycle; check `@ToString`/`hashCode` recursion before raising `-Xss` |
| `ConcurrentModificationException` | A collection was structurally modified during iteration | Iterate a copy, `Iterator.remove`, or use a concurrent collection |
| `IllegalArgumentException: Comparison method violates its general contract!` | A comparator is not transitive or not antisymmetric | Rewrite with `Comparator.comparing`/`thenComparing` |
| `UnsupportedOperationException` | Mutation attempted on an immutable or fixed-size view (`List.of`, `Arrays.asList`, `Collections.unmodifiable*`) | Copy into a mutable collection first |
| `IllegalStateException: Duplicate key` | `Collectors.toMap` met two equal keys | Add a merge function |
| `Address already in use` | Something is listening on the port, often a previous run | `lsof -i :8080` or `ss -ltnp`; kill it or change the port |
| `no main manifest attribute, in app.jar` | The jar has no `Main-Class`, so `java -jar` cannot start it | Configure the jar plugin, or run `java -cp app.jar com.acme.App` |
| `Could not find or load main class` | Wrong class name, wrong directory, or a `CLASSPATH`/`-cp` that does not contain it | Use the fully qualified name and check the classpath separator |

## Performance

Cost in Java sits in four places: allocation rate (young-gen churn that turns into GC pauses), I/O round trips including the N+1 query, lock contention and pool starvation, and boxing inside hot loops. The JIT also makes naive measurement worthless — the first thousands of iterations run interpreted, then C1, then C2, so a timing loop measures the compiler, not your code.

Measure first: a JFR recording or async-profiler flame graph under realistic load tells you which of the four it is in minutes. Never start from `-Xmx` or GC flags.

Wins, in the order they usually pay:

1. Remove the N+1 query or the per-item remote call; batch or join. This dominates everything else by an order of magnitude.
2. Add the missing index, or stop selecting columns you do not use.
3. Cache the expensive immutable result in a bounded cache (Caffeine) with an explicit size and TTL, not an unbounded `HashMap`.
4. Stream large result sets — `Stream`, `Iterator`, JDBC fetch size — instead of materialising a `List` of everything.
5. Kill boxing in the hot path: primitive arrays, `IntStream`, `Map<Integer, V>` replaced by a domain object where the profiler points.
6. Size collections up front (`new ArrayList<>(n)`, `HashMap` initial capacity) and use `StringBuilder` instead of `+` in loops.
7. Reduce lock scope, or replace a global lock with `ConcurrentHashMap.computeIfAbsent` or striping.
8. Only then tune the JVM: pick the collector for the workload (G1 is the default and is right for most; ZGC for very large heaps with low-pause requirements), and confirm with `-Xlog:gc*` that pauses are actually the problem.

The classic waste of time: microbenchmarking with `System.nanoTime` in a loop, and GC flag tuning before a heap or allocation analysis. Both produce numbers that look authoritative and describe the JIT rather than the application; use JMH, and only after the profiler has named a suspect.

## Security

- **Java deserialisation of untrusted bytes.** `ObjectInputStream.readObject` on data an attacker controls is remote code execution via gadget chains — the root of a long line of CVEs. Fix: never deserialise untrusted input; use JSON with an explicit schema, or a deserialisation filter (`ObjectInputFilter`) if the format is unavoidable.
- **SQL built by concatenation.** `"SELECT * FROM t WHERE id = " + id` is injection regardless of type. Fix: `PreparedStatement` with bound parameters, or a query builder that binds; never interpolate identifiers either — allowlist table and column names.
- **XXE in XML parsers.** `DocumentBuilderFactory`, `SAXParserFactory` and `XMLInputFactory` resolve external entities by default. Fix: disable `http://apache.org/xml/features/disallow-doctype-decl`, external general/parameter entities and `XMLConstants.ACCESS_EXTERNAL_DTD` on every factory you create.
- **Zip-slip on archive extraction.** An entry named `../../etc/cron.d/x` escapes the target directory when joined naively. Fix: normalise the resolved path and verify it still starts with the destination directory before writing.
- **Log injection and log4j-style lookups.** Unescaped user input in a log line forges entries, and JNDI lookup features in logging libraries have been RCE vectors. Fix: keep logging libraries current, never enable message lookups on untrusted input, and strip CR/LF from logged values.
- **Weak or misused crypto.** `MD5`/`SHA-1` for passwords, AES in ECB mode, a static IV, `java.util.Random` for tokens. Fix: bcrypt/argon2/PBKDF2 for passwords, AES-GCM with a random per-message IV, `SecureRandom` for anything security-relevant.
- **Command injection via `Runtime.exec`/`ProcessBuilder`.** A shell string built from input executes whatever the input says. Fix: pass an argument array with no shell, and validate arguments against an allowlist.
- **Disabled TLS verification.** A custom `X509TrustManager` that returns without checking, or `HostnameVerifier` returning `true`, silently removes the only defence against a man in the middle. Fix: delete it; pin certificates only if you can rotate them.

## Review checklist

1. Every `AutoCloseable` is in try-with-resources, including streams, `Files.lines`, and JDBC objects.
2. No public method returns `null` for "absent" without a documented reason; no `Optional.get()` or `orElse(null)`.
3. `equals`/`hashCode` are consistent and built from the same immutable fields — or the type is a `record`.
4. No mutable statics, no shared mutable state outside a `java.util.concurrent` structure, no `SimpleDateFormat` fields.
5. Every caught exception is either handled meaningfully or rethrown with context; `InterruptedException` restores the interrupt flag.
6. Money is `BigDecimal` with an explicit scale and `RoundingMode`, or `long` minor units; no `double` arithmetic on currency.
7. `-Xlint:all` is clean: no raw types, no unchecked casts without a comment explaining why they are safe.
8. Collections crossing a module boundary are immutable or defensively copied; no `List` handed out that callers can mutate.
9. Executors, thread pools and `CompletableFuture`s have an owner and a shutdown path; no `new Thread(...)` per request.
10. Log lines carry the identifiers needed to trace the request and contain no secrets, tokens, card numbers or full personal records.
11. New dependencies are justified, pinned, and free of known CVEs (checked, not assumed).
12. Tests cover the failure branch of every external call, using a fake at the boundary rather than mocking the class under test.

## Primary sources and version checks

The release/standard statements and core language/runtime semantics in this reference were checked against the official sources below on 2026-12-21. Third-party tool recommendations are workflow choices, not normative language requirements; confirm their current CLI options and supported compiler/runtime matrix against the versions pinned by the project. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record it in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [Oracle Java SE downloads and release status](https://www.oracle.com/java/technologies/downloads/)
- [JDK 27 migration guide and feature status](https://docs.oracle.com/en/java/javase/27/migrate/significant-changes-jdk-27-release.html)
- [Java 27 virtual threads](https://docs.oracle.com/en/java/javase/27/core/virtual-threads.html)
- [Java 27 structured concurrency — preview](https://docs.oracle.com/en/java/javase/27/core/structured-concurrency.html)
- [Java Language Specification, Java SE 27](https://docs.oracle.com/javase/specs/jls/se27/html/index.html)
