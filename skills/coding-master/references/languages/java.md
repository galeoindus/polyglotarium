# Java

## Snapshot
Statically typed, JVM, GC'd, reference semantics, nominal typing, checked exceptions. `int` is always 32-bit, `long` 64-bit. Values are boxed (`Integer`) when in collections — identity and null become traps. Modern Java (17+) has records, sealed types, pattern matching and text blocks; use them.

## Layout and commands
```
pom.xml | build.gradle(.kts)     build
src/main/java/...                code (package = directory)
src/test/java/...                tests
target/ | build/                 output
```
```bash
./mvnw test                      # or ./gradlew test  — always the wrapper
./mvnw -q compile
./mvnw dependency:tree           # duplicate / conflicting versions
./mvnw -U clean install -DskipTests
java -jar target/app.jar
javac -Xlint:all -Werror src/...  # all warnings, as errors
java -XX:+ShowCodeDetailsInExceptionMessages -jar app.jar   # helpful NPEs
jstack <pid>                     # thread dump (deadlock / hang)
jmap -dump:live,format=b,file=heap.hprof <pid>
jcmd <pid> GC.heap_info
java -XX:StartFlightRecording=filename=rec.jfr app.jar      # JFR profiling
```

## Idioms that matter
- `record` for data carriers; `final` fields; immutable objects.
- `Optional<T>` for a return that may be absent — never as a field, never as a parameter, never `.get()` without `isPresent`.
- Try-with-resources for anything `AutoCloseable`; it closes on the exception path too.
- Streams for collection transforms; a plain `for` loop when there is side effects, early exit, or an index.
- `List.of` / `Map.of` for immutable literals; `new ArrayList<>(existing)` for a mutable copy.
- Exceptions: unchecked for programming errors, checked for recoverable contract failures. Never `catch (Exception e) {}`.
- `StringBuilder` in loops; `String.format` or a logger's `{}` placeholders, not `+` in a hot path.
- Concurrency: `java.util.concurrent` (`ExecutorService`, `ConcurrentHashMap`, `CompletableFuture`), not raw `synchronized` blocks scattered around. Virtual threads (21+) for blocking I/O at scale.
- `equals` and `hashCode` together, or neither; `Objects.equals`/`Objects.hash`.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| NPE at a use site | the cause is a method returning null | `Optional`, or fail fast in the producer |
| `==` on boxed types / Strings | works for small ints and interned strings only | `.equals` |
| `equals` without `hashCode` | object lost in a `HashMap`/`HashSet` | override both, or use a record |
| Mutable key in a map | entry cannot be found after mutation | immutable keys |
| `ConcurrentModificationException` | mutation during iteration | iterate a copy, or `Iterator.remove` |
| Unclosed resource | connection pool exhaustion | try-with-resources |
| Swallowed exception | silent failure, green logs | log + rethrow with context |
| Integer division | `5/2 == 2` | `double` or explicit rounding |
| `int` overflow on money/IDs | negative totals | `long` or `BigDecimal` |
| `BigDecimal.equals` vs `compareTo` | `1.0` != `1.00` | `compareTo(...) == 0` for values |
| String concat in a loop | O(n²) | `StringBuilder` |
| Static mutable state | tests interfere, thread-unsafe | instance state, or a proper singleton |
| `System.out.println` in production | no levels, no context | a logger (`slf4j`) |
| Catching `Throwable` | swallows `OutOfMemoryError` | catch what you can handle |

## Debugging
`jdb` or IDE remote debug (`-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005`). For a hang: `jstack` twice, a few seconds apart, and look for threads stuck in the same frame. For memory: heap dump + Eclipse MAT dominator tree. For CPU: JFR or `async-profiler` (`-e cpu`). `-XX:+HeapDumpOnOutOfMemoryError` should be on in production. Read the *deepest* application frame in the stack, and remember the NPE line tells you what was null only if you enable detailed messages.

## Error decoder
`NoSuchMethodError`/`NoClassDefFoundError` → two versions of one library on the classpath: `dependency:tree`. `UnsupportedClassVersionError` → compiled for a newer JDK. `OutOfMemoryError: Metaspace` → classloader leak. `Could not resolve dependencies` → registry/auth/network. Full table: `../core/error-message-decoder.md`.

## Performance
Warm up before measuring; JMH for microbenchmarks (never `System.nanoTime` in a loop). Wins: fix the N+1, add the index, cache with a bounded cache, avoid boxing in hot loops, size collections, use `StringBuilder`, stream large results instead of loading a list, raise `-Xmx` only after a heap analysis. GC tuning is the last step: pick the collector for the workload (G1 default, ZGC for huge heaps and low pause) and measure with GC logs (`-Xlog:gc*`).

## Review checklist
1. Every resource in try-with-resources.
2. No `Optional.get()`, no `null` returned from a public method without a documented reason.
3. `equals`/`hashCode` consistent; records where possible.
4. No mutable statics; no shared mutable state without a concurrent structure.
5. Exceptions logged with context and either handled or propagated.
6. `-Xlint:all` clean; no raw types, no unchecked casts without a reason.
7. Money in `BigDecimal` or `long` minor units, never `double`.
8. Tests cover the failure branch of every external call (use a fake, not a mock of the class under test).
