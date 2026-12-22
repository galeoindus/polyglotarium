# Java

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Nominal, statically typed OO with single class inheritance and multiple interface inheritance; generics are erased after checking; lambdas and streams give a functional subset; records and sealed types give algebraic data |
| Runtime or VM | JVM — HotSpot is the reference implementation (OpenJDK, Oracle JDK, Eclipse Temurin, Amazon Corretto, Azul, BellSoft all build it). JDK 27 is the current feature release and JDK 25 the current LTS as checked on 2026-12-21 |
| Package and build tool | Maven (`pom.xml`) or Gradle (`build.gradle.kts`), always invoked through the committed `./mvnw` or `./gradlew` wrapper |
| Test runner | JUnit 5 (Jupiter), executed by Maven Surefire/Failsafe or the Gradle `test` task; AssertJ for assertions, Testcontainers for real dependencies |
| Linter | Error Prone (compiler plugin), SpotBugs (bytecode analysis), Checkstyle (style rules), PMD (source analysis) |
| Formatter | google-java-format, normally driven by Spotless or the Maven formatter plugin |
| Debugger | JDWP over a socket: IDE remote attach, `jdb`, plus `jcmd`/`jstack` on a live process |
| Profiler | JDK Flight Recorder (`jfr`) plus `jcmd`, async-profiler for CPU and allocation flame graphs, JMH for honest microbenchmarks |
| Release cadence | A feature release every six months (March and September); every fourth release is an LTS, i.e. every two years — 17 in 2021, 21 in 2023, 25 in 2025, 29 in 2027 |
| Bytecode target | `--release N` sets both the class-file version and the API surface; a class file compiled for a newer JDK fails on an older runtime with `UnsupportedClassVersionError` |
| Where it is used | Server-side services and Android (different toolchain), data platforms (Kafka, Spark, Flink, Elasticsearch), build tooling (Gradle, Maven plugins), large enterprise systems |

## Snapshot

As checked on 2026-12-21, JDK 27 is the current feature release and JDK 25 is the current LTS. Structured Concurrency remains a preview API in JDK 27; preview APIs need `--enable-preview` on both `javac` and `java`, are locked to the exact JDK version, and may change or be withdrawn. Never ship a preview API without deciding, explicitly, that you will migrate it.

Java is nominally typed and statically checked. Generic type information is partly erased: a type variable is replaced by its erasure — its leftmost bound, or `Object` when unbounded — with compiler-inserted casts and bridge methods where needed. It is not accurate to say every generic becomes `Object`, and it is not accurate to say generics exist at runtime: `List<String>` and `List<Integer>` are the same class, so `new T[]` and `instanceof List<String>` are impossible.

The primitive/reference split is language semantics, not an optimisation detail. `int` is a value in a field or on the stack; `Integer` is a reference that may be `null` and may be cached. Autoboxing converts silently at the boundary, and the cache (`-128..127` for `Integer`, adjustable with `-XX:AutoBoxCacheMax`) is why `==` on boxed numbers works in a test and fails in production.

Objects are garbage-collected; external resources are not. Use `AutoCloseable` with try-with-resources and let the GC own only memory — finalization is deprecated for removal and must not be relied on.

Concurrency includes platform threads (one OS thread each) and `java.util.concurrent`. Virtual threads are standard since JDK 21: scheduled by the JVM onto a small pool of carrier threads, aimed at high-throughput blocking I/O rather than faster CPU execution, and they pin their carrier inside `synchronized` blocks (until that limitation is removed — check the release notes for the current JDK) and inside native calls.

`javac` compiles to class files whose major version sets the minimum runtime.

The class-file version is the one compatibility number worth memorising, because every "works here, not there" report reduces to it. Each feature release since 5 adds one: Java 8 is 52, 11 is 55, 17 is 61, 21 is 65, 25 is 69, 26 is 70, 27 is 71. A preview-compiled class uses the same major with minor version 65535, which is why the error text for a missing `--enable-preview` looks like `class file version 69.65535`.

```bash
java -version                      # what is actually running
javap -verbose -cp target/classes com.acme.App | grep -E 'major|minor'
javap -verbose target/classes/com/acme/App.class | head -3
```

`javap` on the artefact beats trusting the build file: a shaded jar built on a laptop with JDK 27 and deployed to a JDK 25 runtime produces `UnsupportedClassVersionError: com/acme/App has been compiled by a more recent version of the Java Runtime (class file version 71.0), this version ... recognizes class file versions up to 69.0` — and that message names both numbers, which is the whole diagnosis. `--release 25` in the compiler configuration is the only setting that prevents it, because it also restricts the API surface; `-source`/`-target` alone compile against the newer JDK's classes and fail at runtime instead of at build time.

## Release cadence and language features by version

Six-month feature releases, an LTS every two years, a class-file version that rises by one each time. Most "is this available?" questions are answered by the cadence; a library usually targets the oldest LTS in wide use, not the newest JDK.

| Version | Released | What landed that changes how you write code |
|---|---|---|
| 8 | Mar 2014 | Lambdas, streams, `Optional`, default interface methods, `java.time` |
| 9 | Sep 2017 | JPMS modules, `List.of`/`Map.of`, JShell, G1 becomes the default collector |
| 10-11 | 2018 (LTS) | `var` for locals; `java.net.http.HttpClient`, `String.isBlank/lines/strip`, single-file launch (`java Hello.java`) |
| 12-13 | 2019 | Switch expressions and text blocks (both preview), `Collectors.teeing`, dynamic CDS archives |
| 14 | Mar 2020 | Switch expressions final, records (preview), helpful NullPointerException messages |
| 15-16 | 2020-21 | Text blocks, records and pattern matching for `instanceof` final; `Stream.toList()`; `jpackage`; JDK internals encapsulated |
| 17 | Sep 2021 (LTS) | Sealed classes final, `RandomGenerator` API, deserialization filters, Security Manager deprecated |
| 18-19 | 2022 | UTF-8 default charset (JEP 400), `jwebserver`; virtual threads, record patterns and FFM API as preview |
| 20-21 | 2023 (LTS) | Record patterns final; virtual threads and pattern matching for `switch` final; sequenced collections; generational ZGC |
| 22 | Mar 2024 | Unnamed variables final, FFM API final, string templates (preview, later withdrawn — do not build on it) |
| 23-24 | 2024-25 | Primitive types in patterns (preview), Markdown doc comments, `sun.misc.Unsafe` memory access deprecated; stream gatherers and class-file API final, Security Manager permanently disabled, ahead-of-time class loading |
| 25 | Sep 2025 (LTS) | Compact source files and instance `main` methods, flexible constructor bodies, scoped values, module import declarations final |
| 26, 27 | Mar 2026, Sep 2026 | Current feature releases; structured concurrency is still preview in JDK 27 — check the release notes for each |

Two practical consequences. `var` is local-variable only — no fields, parameters or return types — and a `var` initialised from a diamond or a lambda can infer something you did not expect. Records plus sealed interfaces are the modern way to model a closed set of cases, and `switch` over a sealed hierarchy is exhaustive-checked, so adding a variant breaks the build at every switch that must handle it, which is the point.

Which JDK to pick, given the cadence: the oldest LTS that your dependencies support, and the newest LTS if you control the whole stack. Libraries usually target the oldest LTS still in wide use, so a library published for JDK 17 runs on 17 through 27 but cannot use 21's virtual threads internally without dropping older consumers. Applications should run the newest LTS — 25 since September 2025 — because the collector, JFR and startup work all lands there first, and an application is not a library.

The upgrade that costs nothing is staying current within an LTS's patch stream; the one that costs a quarter is skipping two LTS cycles, because `--add-opens` workarounds accumulate silently. Read the release notes for the versions you skipped in one sitting — `jdeprscan --release 25 target/app.jar` lists every deprecated API the artefact actually uses, which turns an open-ended migration into a finite list. On the JVM side the two removals that broke real codebases were the Security Manager (permanently disabled in JDK 24) and the encapsulation of JDK internals (JDK 16), so a codebase still passing `--illegal-access=permit` has been running on borrowed time since.

## Generics and type erasure in practice

Erasure is not a footnote; it decides which designs are possible. A type variable is replaced by its erasure at compile time — its leftmost bound, `Object` when unbounded — and the compiler inserts casts at use sites and bridge methods where an override narrows a parameter or return type. Everything below follows from that.

**Wildcards are about who may put what in.** The mnemonic is PECS: producer `extends`, consumer `super`.

```java
void copy(List<? extends Number> src, List<? super Number> dst) {
    for (Number n : src) dst.add(n);     // reading from src, writing to dst
}
List<Integer> ints = List.of(1, 2);
List<Number> nums = new ArrayList<>();
copy(ints, nums);
```

`List<Integer>` is not a `List<Number>`, so `copy(ints, nums)` does not compile without the wildcards — and with them it does, because the method never writes to `src`. A wildcard on a parameter you both read and write is a design smell: you wanted a type parameter.

**What erasure makes impossible**, and the workaround that is actually used:

```java
// T[] arr = new T[10];              // cannot: the component type is erased
T[] arr = (T[]) new Object[10];      // compiles with an unchecked warning, heap pollution risk
List<T> list = new ArrayList<>();    // the normal answer: collections, not arrays

// if (obj instanceof List<String>)   // cannot: no runtime type argument
if (obj instanceof List<?> l) { }    // can: unchecked but legal, and usually the right shape

// new Generic<String>()             // cannot: the argument is erased
static <T> Generic<T> make(Class<T> type) { ... }   // pass the Class token instead
```

The last one is the `TypeToken`/`Class<T>` idiom every JSON library exposes, and the reason `jackson` needs `new TypeReference<List<Order>>() {}` — an anonymous subclass keeps the generic supertype in its signature, which reflection can still read.

**Bridge methods** explain a stack trace you will meet: a class implementing `Comparable<Foo>` gets a synthetic `compareTo(Object)` that casts and delegates, so a `ClassCastException` can appear inside `compareTo` with a frame you never wrote. `javap -c -p` shows it as `ACC_BRIDGE`.

**Raw types** are only for interop with pre-2004 APIs; mixing raw and parameterised types is where unchecked warnings turn into `ClassCastException` at a distance. Compile with `-Xlint:all -Werror` and a `@SuppressWarnings("unchecked")` needs a comment saying which invariant makes it safe — usually "this array is private and only ever assigned `T[]` from the same erasure".

Two modern conveniences worth knowing: the diamond works with anonymous classes since JDK 9 (`new Handler<>() { ... }`), and a `record` can be generic (`record Pair<A, B>(A first, B second) {}`), which is often a better answer than a wildcard-heavy signature.

## Project structure

```text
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

The placement errors that cost the most time: a class whose `package` declaration does not match its directory (the IDE may resolve it, `mvnw` will not); configuration such as `application.properties` or `logback.xml` dropped next to the `.java` sources, where it is not on the classpath at all; test fixtures in `src/main/resources`, which ships them inside the artifact; and, in a multi-module build, a class in the wrong module that compiles in the IDE's flattened view and breaks `mvnw install`.

One structural rule that pays for itself: keep the framework out of the domain. A package of plain records and functions that imports nothing from Spring, JPA or Jackson is testable without a context, compiles in milliseconds, and survives the next framework migration.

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
./gradlew dependencyInsight --dependency jackson-databind --configuration runtimeClasspath

# build and type-check (javac is the type checker; there is no separate step)
./mvnw -q compile                             # compile only
./mvnw -q -DskipTests package                 # jar into target/
javac --release 21 -Xlint:all -Werror -d out $(find src/main/java -name '*.java')   # outside a build tool

# run
./mvnw -q exec:java -Dexec.mainClass=com.acme.App
java -jar target/app-1.0-SNAPSHOT.jar
jshell --class-path target/classes            # REPL against your compiled code

# test
./mvnw test
./mvnw -Dtest=OrderServiceTest#rejectsNegativeQuantity test
./mvnw -q verify                              # Surefire unit + Failsafe integration tests
./mvnw -q test -DargLine="-XX:TieredStopAtLevel=1"   # faster JVM start for a big suite

# lint and format
./mvnw checkstyle:check
./mvnw spotbugs:check
./gradlew spotlessCheck          # google-java-format check
./gradlew spotlessApply          # rewrite in place

# package and ship
jlink --add-modules java.base,java.sql --output runtime    # trimmed JRE to ship alongside it
jpackage --type app-image --input target --main-jar app-1.0-SNAPSHOT.jar --name App
jarsigner -verify -verbose target/app.jar     # is the artifact signed and intact

# debug
java -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005 -jar target/app.jar
jdb -attach 5005
jcmd <pid> Thread.print                       # thread dump without jstack
jmap -dump:live,format=b,file=heap.hprof <pid>
jfr print --events jdk.ObjectAllocationSample rec.jfr
```

The build as a sequence, because the order is the part that gets copied wrong. Fast checks first, slow ones last, and every step runnable on a laptop with the same command CI uses:

```bash
./mvnw -B -q -DskipTests compile          # 5-15s: does it compile at all
./mvnw -B -q -DskipTests verify           # static analysis, javadoc, packaging
./mvnw -B -q test                         # unit tests (Surefire)
./mvnw -B -q verify -DskipUnitTests       # integration tests (Failsafe), real containers
./mvnw -B org.owasp:dependency-check-maven:check -DfailBuildOnCVSS=7
```

Two build-tool facts that decide arguments. Maven is declarative and reproducible by construction — a plugin version that is not pinned is a build that changes under you, so pin every plugin. Gradle is faster on incremental builds and lets you write logic, which is exactly why a Gradle build grows a 400-line `build.gradle.kts` that nobody can debug; keep the custom logic in a `buildSrc` plugin with a test.

Reproducibility, checked rather than assumed:

```bash
./mvnw -q clean package
unzip -p target/app-1.0-SNAPSHOT.jar META-INF/MANIFEST.MF | grep -iE 'created-by|build-jdk'
jar tf target/app-1.0-SNAPSHOT.jar | grep -c '\.class$'      # is anything unexpected shaded in
./mvnw -q dependency:tree -Dscope=runtime | sort | uniq -d   # duplicate artefacts at different versions
```

`project.build.outputTimestamp` (Maven) makes the jar byte-identical across machines, which is what lets you compare a released artefact against a rebuild when an incident report says "the jar we shipped is not the jar in git". For a container image, put `jlink` or a CDS archive in the image build, not at startup, and remember the image needs the same glibc/musl flavour the JDK was built for.

## JVM flags that matter

Grouped by what you are trying to fix, because a flag without a diagnosis is a guess.

```bash
# memory: in a container, size by percentage, not by -Xmx from a tutorial
java -XX:MaxRAMPercentage=75 -XX:InitialRAMPercentage=75 -XX:MaxMetaspaceSize=256m \
     -XX:+ExitOnOutOfMemoryError -XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/tmp app.jar

# collectors: pick by workload, then verify with logs, not by reputation
java -XX:+UseG1GC -XX:MaxGCPauseMillis=200 app.jar     # default since JDK 9; right for most services
java -XX:+UseZGC app.jar                               # very large heaps, low pause; generational by default since 23
java -XX:+UseParallelGC app.jar                        # batch throughput, pauses acceptable
java -XX:+UseSerialGC app.jar                          # single-CPU containers and tiny heaps
java -Xlog:gc*:file=/var/log/app/gc.log:time,uptime:filecount=5,filesize=20m app.jar

# diagnostics you should already have on in production
java -XX:StartFlightRecording=settings=profile,dumponexit=true,filename=/tmp/app.jfr app.jar
java -XX:NativeMemoryTracking=summary app.jar     # then: jcmd <pid> VM.native_memory summary
java -XshowSettings:vm -version                   # resolved memory settings in one line

# startup and preview flags
java -XX:TieredStopAtLevel=1 app.jar              # C1 only; faster start, slower steady state
java -XX:SharedArchiveFile=app.jsa -XX:+AutoCreateSharedArchive app.jar   # CDS/AOT archive, JDK 19+
java --enable-preview --release 27 app.jar        # preview features need both flags, same JDK version
java --enable-native-access=ALL-UNNAMED app.jar   # required for FFM/JNI on recent JDKs
```

`-Xms` equal to `-Xmx` avoids heap resizing pauses at the cost of resident memory; `-XX:+AlwaysPreTouch` commits it up front, which shortens the first GC but makes the process look fat to the kernel. `-XX:MaxDirectMemorySize` bounds off-heap buffers, which `-Xmx` does not cover and which is a common cause of a container OOM-kill with a healthy-looking heap. `-XX:+PrintFlagsFinal -version | grep MaxHeapSize` tells you what the JVM actually chose, which is often not what the script said. `--add-opens java.base/java.lang=ALL-UNNAMED` in someone else's start script is a reflection workaround, usually a library that has not caught up.

## Idioms that matter

- Use `record` for data carriers: `equals`, `hashCode` and `toString` are generated from the components, so they can never drift apart. A record with a `List` component is only shallowly immutable — copy in the canonical constructor.
- `final` on fields, no setters: immutability is what makes an object safe to share across threads without a lock, and it makes the compiler enforce your intent.
- `Optional<T>` as a return type only — never a field, never a parameter, never `get()` without checking. It documents absence in the signature; as a field it adds an allocation and a second kind of null.
- Try-with-resources for everything `AutoCloseable`. It closes on the exception path too, and suppressed exceptions from `close()` are attached to the primary one, not lost.
- Streams for transforms without early exit; a `for` loop when you need `break`, an index, checked exceptions, or mutation. A stream that throws in the middle gives a stack trace through `ReferencePipeline` frames and no line number you care about.
- Unchecked exceptions for programming errors, checked exceptions for recoverable contract failures, and never `catch (Exception e) {}`. A swallowed exception converts a loud failure into corrupt data.
- `List.of` / `Map.of` for immutable literals, `new ArrayList<>(existing)` for a mutable copy. `Arrays.asList` and `List.of` are fixed-size: `add` throws `UnsupportedOperationException`.
- `BigDecimal` for money with an explicit `RoundingMode` and scale, or `long` minor units. `double` cannot represent 0.10 and the error compounds across arithmetic.
- `equals` and `hashCode` together or neither, built from the same immutable fields; a mutable field in either breaks every hash-based collection.
- `java.util.concurrent` over hand-rolled `synchronized`: `ConcurrentHashMap`, `ExecutorService`, `CompletableFuture`, with locks held for the shortest possible region and no foreign calls inside them.
- Virtual threads (JDK 21+) make blocking I/O per request affordable; CPU-bound work belongs on a fixed pool of one thread per core. A *pool* of virtual threads is a mistake — create one per task and bound concurrency with a `Semaphore`.
- Pattern matching for `switch` over a `sealed` hierarchy, so adding a subtype is a compile error rather than a silently missing branch. Add `default` only when the hierarchy is open.
- Log with a parameterised call (`log.debug("order {} failed", id)`), not concatenation: the message is not built when the level is off, and the logger escapes the value. Use `EnumMap`/`EnumSet` when the key is an enum — array-backed, no hashing, iteration in declaration order.
- Fail fast in constructors with `Objects.requireNonNull(x, "x")` and explicit range checks; a `null` that enters the object graph surfaces three layers away.

A before/after for the change that touched the most lines in most codebases, the data class:

```java
// before: 60 lines, and equals/hashCode drift the first time a field is added
public final class Point {
    private final int x;
    private final int y;
    public Point(int x, int y) { this.x = x; this.y = y; }
    public int getX() { return x; }
    public int getY() { return y; }
    @Override public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Point)) return false;
        Point p = (Point) o;
        return x == p.x && y == p.y;
    }
    @Override public int hashCode() { return Objects.hash(x, y); }
    @Override public String toString() { return "Point[x=" + x + ", y=" + y + "]"; }
}
```

```java
// after: the compiler writes all of it, and cannot forget a component
public record Point(int x, int y) {}
```

And the same shift in control flow, where a `switch` over a sealed type replaces a visitor plus a default that throws:

```java
// before
if (payment instanceof Card c) {
    fee = "amex".equalsIgnoreCase(c.network()) ? new BigDecimal("2.9") : new BigDecimal("1.8");
} else if (payment instanceof Upi) {
    fee = BigDecimal.ZERO;
} else {
    throw new IllegalStateException("unhandled: " + payment.getClass());
}

// after — exhaustive, no default, adding a variant is a compile error
BigDecimal fee = switch (payment) {
    case Card c when "amex".equalsIgnoreCase(c.network()) -> new BigDecimal("2.9");
    case Card c -> new BigDecimal("1.8");
    case Upi u -> BigDecimal.ZERO;
    case BankTransfer b -> new BigDecimal("0.5");
};
```

The pattern that survives every framework migration is the same in both: put the data in a `record`, the closed set in a `sealed` interface, and the decision in a `switch` that the compiler proves total.

## Common tasks, with code

A closed set of cases with exhaustive matching — the shape most business rules want:

```java
public sealed interface Payment
        permits Card, Upi, BankTransfer {}

public record Card(String last4, String network) implements Payment {}
public record Upi(String vpa) implements Payment {}
public record BankTransfer(String ifsc, String account) implements Payment {}

public final class Fees {
    public static BigDecimal feeFor(Payment payment) {
        return switch (payment) {
            case Card c when "amex".equalsIgnoreCase(c.network()) ->
                    BigDecimal.valueOf(2.9);
            case Card c -> BigDecimal.valueOf(1.8);
            case Upi u -> BigDecimal.ZERO;
            case BankTransfer b -> BigDecimal.valueOf(0.5);
        };   // no default: adding a variant is a compile error here
    }
}
```

Records give the accessors (`c.network()`), the pattern gives the binding, and the compiler proves the switch covers the sealed hierarchy. Before records and sealed types this was an abstract class, three subclasses, a visitor, and a `default: throw new IllegalStateException()` that fired in production.

Resource handling that survives the exception path:

```java
public String firstLine(Path path) throws IOException {
    try (var lines = Files.lines(path, StandardCharsets.UTF_8)) {
        return lines.findFirst().orElse("");
    }
}
```

`Files.lines` holds an open file handle; without try-with-resources it leaks until the finalizer runs, which on a modern JDK may be never.

Fan-out with virtual threads, bounded by a semaphore rather than a pool:

```java
try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
    var limit = new Semaphore(64);
    List<Future<Report>> futures = ids.stream()
        .map(id -> executor.submit(() -> {
            limit.acquire();
            try { return fetchReport(id); }
            finally { limit.release(); }
        }))
        .toList();
    for (var future : futures) {
        results.add(future.get());
    }
}
```

`ExecutorService` became `AutoCloseable` in JDK 19, so the block waits for tasks and shuts down. `fetchReport` may block on HTTP or JDBC freely — that is the workload virtual threads are for. `limit.acquire()` throws `InterruptedException`, which the lambda must handle: one reason to keep this in a small helper rather than inline.

Grouping with an explicit merge function, the fix for the duplicate-key crash, and money with the rounding stated rather than inherited:

```java
Map<String, BigDecimal> totals = lines.stream()
    .collect(Collectors.toMap(Line::sku, Line::amount,
        BigDecimal::add,                    // merge duplicates instead of throwing
        LinkedHashMap::new));               // keep input order for stable output

BigDecimal withTax = total.multiply(new BigDecimal("0.18"))
    .setScale(2, RoundingMode.HALF_UP);
```

A test that exercises the branch that matters:

```java
@ParameterizedTest
@CsvSource({"amex,2.9", "visa,1.8", "mastercard,1.8"})
void cardFeeByNetwork(String network, String expected) {
    assertThat(Fees.feeFor(new Card("0005", network)))
        .isEqualByComparingTo(expected);   // not isEqualTo: BigDecimal.equals compares scale
}
```

## Choosing a collection

The default answer is `ArrayList`, `HashMap`, `ArrayDeque` and `HashSet`, and the interesting work is knowing the four cases where that is wrong.

| Need | Use | Why not the default |
|---|---|---|
| Queue or stack | `ArrayDeque` | `LinkedList` allocates a node per element, has terrible cache locality, and `Stack` is synchronised legacy |
| Insertion order matters | `LinkedHashMap` | `HashMap` iteration order is unspecified and changes between runs in ways that hide bugs |
| Sorted keys, range queries | `TreeMap` / `TreeSet` | `HashMap` cannot do `subMap` or `floorEntry`; a sort after every insert is worse |
| Concurrent reads and writes | `ConcurrentHashMap` | `Collections.synchronizedMap` locks the whole map on every read |
| Enum keys | `EnumMap` / `EnumSet` | array-backed, no hashing, iteration in declaration order, no boxing |
| Immutable literal | `List.of` / `Map.of` / `List.copyOf` | `Arrays.asList` is fixed-size but mutable per element |

Capacity arithmetic that is worth doing once: `HashMap` resizes at load factor 0.75 and rounds capacity up to a power of two, so `new HashMap<>(1000)` allocates 1024 buckets and resizes at 768 entries — size it as `(int) (expected / 0.75f) + 1` if the map is built once and never grows. `ArrayList` grows by 50% per resize, so `new ArrayList<>(n)` for a known count avoids log2(n) array copies.

Three traps. `ConcurrentHashMap` rejects null keys and values — `get` returning null is unambiguous, which is the point, and a `computeIfAbsent` whose mapping function returns null silently stores nothing. `List.of(...)` rejects nulls and is immutable, so passing it to code that sorts throws `UnsupportedOperationException` at the call site, not at construction. And a `HashMap` with a mutable key is a map that loses entries: `equals`/`hashCode` must be built from immutable state, which a `record` gives you for free.

Since JDK 21 the `SequencedCollection` interface puts `getFirst()`, `getLast()`, `addFirst()`, `reversed()` on `List`, `Deque` and `LinkedHashSet` uniformly — `list.get(0)` and `list.get(list.size() - 1)` now have a name, and `reversed()` is a view, not a copy.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| A method returns `null` on absence | `NullPointerException` far from the cause, at the call site that dereferences | Return `Optional` or an empty collection; fail fast in the producer |
| `==` on `String` or boxed numbers | Works in tests because of the `Integer` cache (-128..127) and string interning, fails in production | `equals`, or `Objects.equals` for nullable operands |
| `equals` without `hashCode`, or a mutable map key | The entry can never be found again; `get` returns null for a key that is visibly present | Override both, or use a `record`; immutable keys only |
| Unclosed resource | Connection pool exhaustion hours later; file handles leak on the exception path | Try-with-resources |
| Swallowed exception, or `catch (Exception e)` around a broad block | Green logs and wrong data; `InterruptedException` cleared so shutdown hangs | Catch narrowly, log with context; restore the interrupt flag |
| `ConcurrentModificationException` | Iterating a collection while another path mutates it, often from a listener | Iterate a copy, use `Iterator.remove`, or a concurrent collection |
| `int` overflow, or integer division | Negative totals past 2.1 billion; `5 / 2 == 2` and averages truncate silently | `long` or `Math.addExact`; convert to `BigDecimal` before dividing |
| `BigDecimal.equals` | `1.0` and `1.00` compare unequal, so the guard never fires | `compareTo(...) == 0` for value equality |
| Comparator that violates the contract | `IllegalArgumentException: Comparison method violates its general contract!` from TimSort, non-deterministically | Make the comparator total; never subtract ints, use `Comparator.comparingInt` |
| `String` concatenation in a loop | Quadratic time and GC pressure in a hot path | `StringBuilder`, or a single `String.join` |

## Debugging

Attach with `-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005` and a remote-debug configuration pointing at that port; `suspend=y` when you need to break before `main` runs. For containers, publish 5005 and bind to `*:5005` — the old `address=5005` form only listens on localhost on modern JDKs.

A stack trace reads bottom-up for causality and top-down for the symptom: the topmost frame is where it broke, the frames below are how you got there. The `Caused by:` chain is the real story and the *deepest* `Caused by` is usually the root. Filter to frames in your own packages — the useful frame is rarely the first one when reflection, proxies or stream pipelines are involved. From JDK 15 the helpful NPE message is on by default and names the null expression, so `Cannot invoke "com.acme.Order.getId()" because "order" is null` is literal information, not a guess.

```bash
jcmd <pid> Thread.print                          # one dump
jstack -l <pid> > t1.txt; sleep 5; jstack -l <pid> > t2.txt   # two dumps, five seconds apart
jcmd <pid> GC.heap_info                          # live heap and collector state
jcmd <pid> VM.classloader_stats                  # Metaspace growth, usually a redeploy leak
jcmd <pid> JFR.start name=prof duration=60s filename=rec.jfr
```

For a hang, take two dumps and look for threads parked in the same frame across both; a `BLOCKED` thread's line names the lock owner (`waiting to lock` and `locked by`), which is the culprit. For memory, take a heap dump with `-XX:+HeapDumpOnOutOfMemoryError` already set in production, then read the dominator tree rather than the histogram — the biggest retained set, not the biggest class count, is what will kill you. For CPU, JFR or async-profiler, not sampling `top`.

The three tells. A `NullPointerException` whose message names a value returned by exactly one call — the defect is in that producer, not the line that threw. A thread dump where every worker is `WAITING` on the same pool — a leaked resource or an undersized pool, not slow code. A `Caused by` chain ending in a driver frame you did not write — you are probably passing it invalid input or a stale version, so check the arguments and `dependency:tree` before reading its source.

A session, because the order of the steps is what transfers. The report: "checkout hangs for some users, then the pod is killed."

1. Establish which failure it is before touching a flag. A hang and a memory kill look identical to a user and have nothing in common. `jcmd <pid> GC.heap_info` answers the memory question in one line:

```text
garbage-first heap   total 4194304K, used 4021233K [0x0000000700000000, ...)
  region size 2048K, 1 young (2048K), 0 survivors (0K)
Metaspace       used 148213K, committed 151552K, reserved 1245184K
```

97% used with a full old generation is a memory problem; a healthy heap and a hung request is a lock or a pool problem. Two different investigations.

2. For the hang, two thread dumps five seconds apart, then diff the `java.lang.Thread.State` lines rather than reading 400 frames:

```bash
jcmd <pid> Thread.print > t1.txt
sleep 5
jcmd <pid> Thread.print > t2.txt
grep -A3 '"http-nio-8080-exec-' t1.txt | grep -E 'http-nio|State|at com.acme' | head -40
```

The tell is a run of worker threads in `BLOCKED` on the same monitor. The dump names the owner:

```text
"http-nio-8080-exec-42" #142 [..] BLOCKED
  waiting to lock monitor 0x00007f2c4c00a3e8 (object 0x00000007c1a2b3c0, a com.acme.RateLimiter),
  which is held by "scheduler-1"
"scheduler-1" #98 [..] RUNNABLE
  at com.acme.RateLimiter.refill(RateLimiter.java:88)
  - locked <0x00000007c1a2b3c0> (a com.acme.RateLimiter)
  at com.acme.Metrics.flush(Metrics.java:212)
```

`scheduler-1` holds the lock while doing I/O in `Metrics.flush` — a foreign call inside a critical section, which is exactly the mistake the idioms section warns about. Every request queues behind one HTTP call. The fix is to compute under the lock and flush outside it, not to raise the pool size.

3. If it had been the memory case, the dump is already there (`-XX:+HeapDumpOnOutOfMemoryError` is set in production, or it is not), and the analysis is dominator tree, not histogram: `jcmd <pid> GC.class_histogram` tells you `byte[]` is 60% of the heap, which is true of every Java process and useless. The retained set under the biggest dominator names the cache or the collection that grew.

4. For "slow, not hung", stop guessing and record: `-XX:StartFlightRecording=settings=profile,duration=120s` under real traffic, then `jfr print --events jdk.ExecutionSample rec.jfr | grep -A2 'stackTrace' | head -60`. The hottest frame in a flame graph beats any amount of reading code.

5. Verify the fix by reproducing the condition, not by watching the dashboard for a day: a test that holds the lock and asserts the other path completes within a timeout, or a JMH benchmark for a throughput claim. A fix nobody can reproduce is a fix that will regress.

The transferable parts: classify the failure before instrumenting, take two samples rather than one, let the JVM name the lock owner, and read the retained set rather than the class counts.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `java.lang.NoSuchMethodError` | A method existed at compile time and is gone at runtime — two versions of one library on the classpath | `./mvnw dependency:tree`, find the duplicate, pin it in `dependencyManagement` |
| `java.lang.NoClassDefFoundError` | The class was present at compile time, absent at runtime, or its static initialiser threw | Check the runtime classpath and any static block that failed |
| `UnsupportedClassVersionError: ... class file version 69.0` | Bytecode compiled for a newer JDK than the one running it | Raise the runtime JDK, or set `--release` to the target |
| `OutOfMemoryError: Java heap space` | Live objects exceed `-Xmx` | Heap dump, find the retained set; raise `-Xmx` only after you know why |
| `OutOfMemoryError: Metaspace` | Classes are being created without bound — usually a classloader leak on redeploy | `jcmd <pid> VM.classloader_stats`, then fix the leak |
| `java.lang.StackOverflowError` | Unbounded recursion, often from `toString`/`equals` on a cyclic graph or a bad regex | Fix the cycle before raising `-Xss` |
| `IllegalArgumentException: Comparison method violates its general contract!` | A comparator is not transitive or not antisymmetric | Rewrite with `Comparator.comparing`/`thenComparing` |
| `Preview features are not enabled for ... (class file version 69.65535)` | Compiled with `--enable-preview` and run without it | Add `--enable-preview` to `java` too, on the same JDK version |

## Performance

Cost sits in four places: allocation rate (young-gen churn that becomes GC pauses), I/O round trips including the N+1 query, lock contention and pool starvation, and boxing inside hot loops. The JIT makes naive measurement worthless — the first thousands of iterations run interpreted, then C1, then C2, so a timing loop measures the compiler, not your code.

Measure first: a JFR recording or async-profiler flame graph under realistic load names the culprit in minutes. Never start from `-Xmx` or GC flags.

Wins, in the order they usually pay:

1. Remove the N+1 query or the per-item remote call; batch or join. This dominates everything else by an order of magnitude.
2. Add the missing index, or stop selecting columns you do not use.
3. Cache the expensive immutable result in a bounded cache (Caffeine) with an explicit size and TTL, not an unbounded `HashMap`.
4. Stream large result sets — `Stream`, `Iterator`, JDBC fetch size — instead of materialising a `List` of everything.
5. Kill boxing in the hot path: primitive arrays, `IntStream`, `Map<Integer, V>` replaced by a domain object where the profiler points.
6. Size collections up front (`new ArrayList<>(n)`, `HashMap` initial capacity) and use `StringBuilder` instead of `+` in loops.
7. Reduce lock scope, or replace a global lock with `ConcurrentHashMap.computeIfAbsent` or striping.
8. Only then tune the JVM: pick the collector for the workload and confirm with `-Xlog:gc*` that pauses are actually the problem.

The classic waste of time: microbenchmarking with `System.nanoTime` in a loop, and GC flag tuning before a heap or allocation analysis. Both describe the JIT rather than the application. Use JMH — `@BenchmarkMode(Mode.AverageTime)`, `@OutputTimeUnit(NANOSECONDS)`, three warmup and five measurement iterations, and `@Fork(2)` so the second benchmark does not inherit the first one's profile pollution — and only after the profiler has named a suspect.

## Logging, metrics and observability

The three signals, and the one rule that makes them usable: every log line, metric and span in a request carries the same correlation id, and that id is generated once at the edge.

**Logging.** SLF4J is the facade; Logback or Log4j2 is the implementation. Parameterised calls, one line per event, and a machine-readable format in production:

```java
private static final Logger log = LoggerFactory.getLogger(OrderService.class);

try (var ignored = MDC.putCloseable("orderId", order.id())) {
    log.info("order accepted lines={} totalPaise={}", lines, totalPaise);   // no concatenation
    log.debug("pricing detail {}", detail);                                 // cheap when off
}
```

JSON output is a one-line config change and the difference between a grep and a query: Logback's `LogstashEncoder`, or Log4j2's `JsonTemplateLayout`. Never log a token, a card number, a full request body or a personal identifier; log the id and join later. `MDC` is thread-local, so it does not follow work onto a virtual thread or an executor task — pass the context explicitly, or use a task decorator, or the trace id vanishes exactly where the bug is.

**Metrics.** Four instrument types cover almost everything: a counter for events, a gauge for a current value, a timer for latency, a distribution summary for sizes. Name them for the question — `http_server_requests_seconds` with a `status` and `route` tag, not `requests2` — and never put a user id, a raw URL or an exception message in a tag, because tag cardinality is what kills a metrics backend. Micrometer is the facade if you are on Spring; otherwise the OpenTelemetry SDK with a Prometheus exporter is the same amount of code.

Percentiles, not averages: an average latency of 40 ms with a p99 of 4 s is a service that is failing one user in a hundred. Histogram buckets must bracket your SLO, or the number is a decoration.

**Traces.** One span per outbound call and per significant unit of work, with the trace id propagated in `traceparent`. The OpenTelemetry Java agent does this for JDBC, HTTP clients and Kafka with `-javaagent:opentelemetry-javaagent.jar` and no code change; hand-rolled spans are for the domain steps you actually want to see on the waterfall.

**Runtime signals nobody enables until an incident.** `-XX:StartFlightRecording=settings=profile` in production with a bounded file, `-Xlog:gc*` to a rotating file, and a `/health` that reports readiness (dependencies reachable) separately from liveness (process alive) — a liveness probe that checks the database restarts a healthy pod during a database blip, which turns a partial outage into a full one.

The failure mode to design against: logs at INFO for every request, a metric per user, and no trace context, so the only debugging tool left is a support ticket.

## Testing and CI

JUnit 5 is the baseline (JUnit 6 exists — check the current release for your build tool's compatibility). The naming convention is what makes Maven run the right tests in the right phase: Surefire runs `*Test`, `Test*`, `*Tests`, `*TestCase`; Failsafe runs `*IT` and is bound to `verify`. A slow integration test named `...Test` sits in the unit phase and runs on every save.

- Unit tests: no Spring context, no database, no network. A record and a pure function need nothing but the classpath, and the suite should finish in seconds.
- AssertJ over `assertEquals` for readable failures; `isEqualByComparingTo` for `BigDecimal`.
- Mockito at the boundary only, and prefer a hand-written fake for a repository interface — it survives refactoring.
- Testcontainers for anything needing a real Postgres, Kafka or Redis: the test then exercises your SQL, not your mock.
- `@Timeout(2)` on anything that can hang, `@TempDir` for filesystem tests, never a hardcoded `/tmp/x`.
- Parallel execution (`junit.jupiter.execution.parallel.enabled=true`) finds shared-static defects in code that has passed for years.

```xml
<plugin><artifactId>maven-surefire-plugin</artifactId>
  <configuration><argLine>-XX:TieredStopAtLevel=1</argLine></configuration></plugin>
<plugin><artifactId>maven-failsafe-plugin</artifactId>
  <executions><execution><goals><goal>integration-test</goal><goal>verify</goal></goals></execution></executions></plugin>
```

CI, in the order that fails fastest: `./mvnw -B -q verify -DskipTests` (compile plus static analysis, about 30 seconds), then `./mvnw -B -q test`, then `./mvnw -B -q verify -DskipUnitTests`, then `dependency:analyze` and `org.owasp:dependency-check-maven:check`. Pin the JDK in CI with a toolchain file rather than relying on the image default; a build that works on the developer's JDK 27 and fails on CI's JDK 21 is a toolchain bug, not a code bug, and `--release` in the compiler config makes it impossible to get wrong.

## Security

- **Java deserialisation of untrusted bytes.** `ObjectInputStream.readObject` on attacker-controlled data is remote code execution via gadget chains. Fix: never deserialise untrusted input; use JSON with an explicit schema, or an `ObjectInputFilter` if the format is unavoidable.
- **Polymorphic JSON typing.** Jackson default typing (a `@class` property honoured on input) turns a JSON field into a class name to instantiate. Fix: no default typing on external input, an allowlist of subtypes, `FAIL_ON_UNKNOWN_PROPERTIES` on.
- **SQL built by concatenation.** `"SELECT * FROM t WHERE id = " + id` is injection regardless of type. Fix: `PreparedStatement` with bound parameters; never interpolate identifiers either — allowlist table and column names.
- **XXE in XML parsers.** `DocumentBuilderFactory`, `SAXParserFactory` and `XMLInputFactory` resolve external entities by default. Fix: disable `http://apache.org/xml/features/disallow-doctype-decl`, external general and parameter entities, and set `XMLConstants.ACCESS_EXTERNAL_DTD` to `""` on every factory you create.
- **Zip-slip on archive extraction.** An entry named `../../etc/cron.d/x` escapes the target directory when joined naively. Fix: resolve, normalise, and verify the result still starts with the destination path.
- **Log injection and JNDI lookups.** Unescaped user input in a log line forges entries, and message-lookup features in logging libraries have been RCE vectors (Log4Shell). Fix: keep logging libraries current, never enable lookups on untrusted input, strip CR/LF from logged values.
- **Weak or misused crypto, and disabled TLS verification.** `MD5`/`SHA-1` for passwords, AES in ECB mode, a static IV, `java.util.Random` for tokens; a `X509TrustManager` that returns without checking, or a `HostnameVerifier` returning `true`, removes the only defence against a man in the middle. Fix: bcrypt/argon2/PBKDF2 for passwords, AES-GCM with a random per-message IV, `SecureRandom` for anything security-relevant, and delete the custom verifier.
- **Command injection and secrets in the artifact.** A shell string built from input executes whatever the input says; a password in `application.properties` inside the jar is extractable by anyone with the jar. Fix: an argument array with no shell, and environment or a secret manager at runtime, plus a scan of the built artifact in CI.

## Interop and FFI

Four routes off the JVM, in the order you should consider them.

**Process boundary** — `ProcessBuilder` plus JSON, or a message queue. Slowest, safest, language-agnostic, and the only one that isolates a crash. For a Python model or a Rust binary this is usually the right answer.

**Foreign Function and Memory API (Panama)** — final since JDK 22, in `java.lang.foreign`: downcall handles, `MemorySegment`, and `Arena` for deterministic lifetime. It replaces JNI for calling C and is far safer — no header generation, no `JNIEnv` pointer arithmetic, and the arena frees memory without a finalizer.

```java
try (Arena arena = Arena.ofConfined()) {
    Linker linker = Linker.nativeLinker();
    MethodHandle strlen = linker.downcallHandle(
        linker.defaultLookup().find("strlen").orElseThrow(),
        FunctionDescriptor.of(ValueLayout.JAVA_LONG, ValueLayout.ADDRESS));
    System.out.println((long) strlen.invoke(arena.allocateFrom("hello")));   // 5
}
```

Native access is restricted by default on recent JDKs: the process warns, then refuses without `--enable-native-access=ALL-UNNAMED` (or a named module in `module-info`). Treat that flag as a security decision, not a formality.

**JNI** — still required for callbacks into Java from native code, for instrumentation agents, and for libraries that ship a JNI binding. It is also where a segfault kills the whole process and a local reference leak becomes an OOM; generate bindings with `jextract` rather than writing JNI by hand.

**GraalVM native-image** — ahead-of-time compilation to an executable: fast start, low memory, no warm-up, at the cost of configuration for reflection and resources, lower peak throughput than a warmed JIT, and minute-long builds. Worth it for CLIs, serverless and short-lived batch jobs, not for a service under steady load.

For data interchange prefer text (JSON, Avro, Protobuf) over Java serialisation in every direction, including between two JVMs — the format is tied to class names and `serialVersionUID`s, and it is the classic deserialisation RCE vector.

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
13. `--release` is set to the oldest supported JDK, and no preview feature is used without a written migration plan.
14. Time is stored as `Instant`/`OffsetDateTime` with an explicit zone at the edges, never as a `long` with an assumed epoch or a `Date`.

## Primary sources and version checks

The release and standard statements, and the core language and runtime semantics, in this reference were checked against the official sources below on 2026-12-21. Third-party tool recommendations are workflow choices, not normative language requirements; confirm their current CLI options and supported compiler/runtime matrix against the versions pinned by the project. Before relying on a version-sensitive command, API, compiler flag or runtime guarantee, check the exact version used by the target project and record it in the review. If an official source moves, locate its current canonical replacement rather than substituting a third-party summary.

- [OpenJDK JDK 25 project page](https://openjdk.org/projects/jdk/25/)
- [OpenJDK JEP index](https://openjdk.org/jeps/0)
- [Java Language Specification, Java SE 25](https://docs.oracle.com/javase/specs/jls/se25/html/index.html)
- [Oracle Java SE 25 documentation](https://docs.oracle.com/en/java/javase/25/)
- [Oracle Java SE downloads and release status](https://www.oracle.com/java/technologies/downloads/)
- [JDK 27 significant changes and migration guide](https://docs.oracle.com/en/java/javase/27/migrate/significant-changes-jdk-27-release.html)
