# Scala

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm, functional-first with full OO; statically typed, local inference, ADTs, higher-kinded types, implicits (Scala 2) / `given`+`using` (Scala 3) |
| Runtime or VM | JVM (HotSpot); Scala.js and Scala Native for other targets |
| Package and build tool | sbt (`build.sbt`); scala-cli or Mill for smaller builds; Gradle and Maven possible |
| Test runner | MUnit, ScalaTest, Specs2 or ZIO Test, run by `sbt test` |
| Linter | Scala 3 compiler warnings (`-Werror`, `-Wunused`), scalafix rules, WartRemover |
| Formatter | scalafmt |
| Debugger | IntelliJ IDEA or VS Code Metals over JDWP; `sbt -jvm-debug 5005` |
| Profiler | JFR and async-profiler; YourKit for allocation and lock analysis |

## Snapshot

Scala is statically typed with local type inference: you rarely annotate locals, but every public signature should be annotated because inferred types leak implementation details into the API. The type system carries algebraic data types (`sealed trait`/`enum` plus exhaustive `match`), higher-kinded abstraction, and type classes encoded through implicits — `implicit`/`implicitly` in Scala 2, `given`/`using` in Scala 3 — which makes the two versions meaningfully different languages at the syntax level, so check `scalaVersion` before writing anything. Memory is the JVM's: garbage-collected, with immutability as the default style, so the cost model is allocation rather than mutation. Concurrency comes in layers: `Future` on a caller-supplied `ExecutionContext`, actors (Akka/Pekko), and effect systems (Cats Effect, ZIO) that schedule lightweight fibers over a small fixed thread pool. Code is compiled by the sbt incremental compiler (Zinc) to JVM bytecode and packaged as jars; `scala-cli` does the same for single files and scripts. It is used mostly where data volumes and correctness demands are high: Spark and Flink jobs, Kafka streaming services, fintech and trading backends, and Scala.js front-ends.

## Project structure

```
project/
├── build.properties           sbt.version — pins sbt itself; the most consequential line in the build
└── plugins.sbt                sbt plugins (sbt-scalafmt, sbt-scalafix, sbt-assembly, native-packager)
build.sbt                      scalaVersion, libraryDependencies, scalacOptions, subprojects
.scalafmt.conf                 formatter config; without it scalafmt applies its defaults
src/main/scala/com/acme/       production code (package need not match the directory, but should)
src/main/resources/            classpath resources (application.conf, logback.xml, migrations)
src/test/scala/com/acme/       tests
target/                        compiled classes, jars, reports; never committed
```

Where beginners lose hours: adding an sbt plugin to `build.sbt` instead of `project/plugins.sbt`, after which its commands simply do not exist; writing `"org.typelevel" % "cats-core"` with a single `%` instead of `%%`, which resolves the Scala 2.12 artifact and fails at runtime with a missing `scala.collection` class; putting a test framework in `Compile` scope instead of `% Test`, which ships the test library into the artifact; and treating a new top-level directory under `src/main/scala` as a module — a real second module needs its own `lazy val` subproject and an `aggregate`, or it silently compiles into the main jar.

## Toolchain

```bash
# create
sbt new scala/scala3.g8            # official Scala 3 seed template
sbt new scala/scala3-cross.g8      # cross-build against Scala 2
sbt new scala/hello-world.g8       # minimal hello-world
sbt new                            # interactive list of templates (toolkit, Play, tapir, ...)
```

```scala
// build.sbt — the shape that matters
ThisBuild / scalaVersion := "3.3.9"        // 3.3.x LTS line (3.9.x is the newer LTS); match the project, never bump casually
ThisBuild / scalacOptions ++= Seq(
  "-Werror",            // warnings are defects: non-exhaustive match, unused imports
  "-Wunused:all",       // 3.4+; on the 3.3 LTS line use "-Wunused:imports"
  "-deprecation",
  "-release", "21"
)
libraryDependencies ++= Seq(
  "org.typelevel" %% "cats-core" % "2.12.0",
  "org.scalameta" %% "munit"     % "1.0.2" % Test
)
```

```bash
# dependencies
sbt dependencyTree                 # built in since sbt 1.4
sbt evicted                        # version conflicts and who asked for them
sbt update                         # resolve only
sbt dependencyCheck                # OWASP CVE scan; needs sbt-dependency-check in plugins.sbt
```

```bash
# build and type-check (scalac is the type checker)
sbt compile
sbt Test/compile
sbt ~compile                       # recompile on every save
sbt clean test
sbt -J-Xmx4G compile               # bigger compiler heap for large builds
```

```bash
# run
sbt run
sbt "runMain com.acme.Main --port 8080"
sbt console                        # REPL with the project classpath
sbt "show discoveredMainClasses"
```

```bash
# test
sbt test
sbt "testOnly com.acme.OrderSpec"
sbt "testOnly com.acme.OrderSpec -- -z rejects"    # ScalaTest argument filtering
sbt "Test/testOnly *OrderSpec"
```

```bash
# lint and format
sbt scalafmtAll                    # format main and test sources
sbt scalafmtCheckAll               # fail if unformatted (CI)
sbt scalafixAll                    # apply configured rewrites
sbt "scalafixAll --check"          # fail instead of rewriting
```

```bash
# package and ship
sbt package                        # library jar in target/scala-3.3.6/
sbt assembly                       # fat jar; needs sbt-assembly in plugins.sbt
sbt stage                          # runnable directory under target/universal/stage; needs sbt-native-packager
```

```bash
# scala-cli, for single files and small projects (no build file)
scala-cli compile .
scala-cli run . -- --port 8080
scala-cli test .
scala-cli test . --test-only 'com.acme.*'
scala-cli fmt .
scala-cli repl .
scala-cli --power package . -o app --assembly      # package needs --power
```

```bash
# debug
sbt -jvm-debug 5005 run            # opens a JDWP listener on 5005, then runs
sbt -jvm-debug 5005 "testOnly com.acme.OrderSpec"
jcmd <pid> Thread.print
jstack -l <pid> > t.txt
java -XX:StartFlightRecording=filename=rec.jfr,duration=60s -jar app.jar
```

## Idioms that matter

- `val` over `var`, immutable collections over mutable ones: an immutable value is safe to share between threads and between futures with no lock and no defensive copy.
- `case class` for data, `sealed trait`/`enum` plus exhaustive `match` for state. The sealed hierarchy plus `-Werror` turns a forgotten case into a build failure instead of a runtime `MatchError`.
- `Option` instead of `null`, `Either[E, A]` for expected failures, `Try` only at a Java interop boundary. `Option` makes absence visible in the signature; `.get` throws it away.
- Never `.get`, `head`, `last`, `reduce` or `min` on a collection you have not proven non-empty: `headOption`, `fold`, `getOrElse`, `reduceOption` cost nothing and remove a whole exception class.
- A `for`-comprehension over `Option`/`Either`/`Future`/`List` is sugar for `flatMap`/`map`; it reads better, but each step allocates a closure, so a numeric inner loop should be a `while` over an array.
- Pattern matching over `isInstanceOf` plus cast: the match is checked for exhaustiveness and cannot drift from the type, and extractors (`case Order(id, _) =>`) document shape.
- `Future` needs an `ExecutionContext`; every blocking call inside one starves that pool. Pass a dedicated blocking pool, wrap in `blocking { }` for the default fork-join pool, or use the project's effect system rather than mixing both.
- Keep givens/implicits next to the type they belong to (companion object) so resolution is automatic and predictable, and pass them explicitly with `using` when the call site matters. A wildcard import of implicit scope is how the wrong instance gets chosen.
- `lazy val` for expensive initialisation is thread-safe by default, but initialisation order across traits and objects is not obvious and cycles hang rather than fail — prefer constructor parameters where the order matters.
- Type classes for ad-hoc polymorphism instead of deep inheritance: behaviour is added by a `given`/`implicit` instance at the call site, so a type does not have to be modified or subclassed to gain a capability.
- `@tailrec` on any self-recursive function that is meant to loop: it makes the compiler prove the call is in tail position, so a stack overflow is caught at build time rather than under load.
- In Scala 3, `extension` methods instead of `implicit class`, `enum` plus `derives` for ADTs and type-class derivation, and avoid `return` — non-local return from inside a lambda throws in Scala 2 and is deprecated in Scala 3.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `.get` on `None` | `NoSuchElementException: None.get` in production, never in the test fixture | `getOrElse`, `fold`, `map`, or a `match` |
| `head`/`reduce` on an empty collection | `NoSuchElementException: head of empty list` | `headOption`, `reduceOption`, or check once at the boundary |
| Non-exhaustive `match` | `MatchError: <value> (of class ...)` at runtime when a new subtype appears | `sealed`/`enum` plus `-Werror`; drop the catch-all `case _` |
| `null` from Java interop | NPE inside a `map`/`flatMap` chain, far from the call | `Option(javaCall())` or `Option(javaCall()).toRight(err)` at the boundary |
| Blocking inside the default `ExecutionContext` | Everything slows down together; `TimeoutException` under load | `blocking { }`, a dedicated fixed pool, or the effect system's blocking construct |
| `Future` failure never observed | Silent wrong result; the log shows nothing because nobody logged the failure | `.recover`, `.failed.foreach(log)`, or an `onComplete` that handles `Failure` |
| `Await.result` in application code | Blocks a thread and can deadlock a pool that the awaited future also needs | Return the `Future`/`IO`; `Await` only in tests and `main` |
| Shared `var` across threads or futures | Lost updates, visible only under load | Immutable state, `AtomicReference`, `Ref`, or `synchronized` around the smallest region |
| `==` on `Array` | Two equal arrays compare false; the dedupe or guard silently fails | `sameElements`, or use `Vector`/`List` |
| `case class` with an `Array` field | `equals`/`hashCode` use reference identity for the array | Use `List`/`Vector`, or override both with `java.util.Arrays` |
| `Double` for money | Rounding drift; totals off by cents | `BigDecimal` with explicit scale, or `Long` minor units |
| Implicit resolution surprise | The wrong instance is chosen and behaviour is subtly wrong, with no error | Pass explicitly with `using`, narrow imports, keep instances in companions |
| `map`/`groupBy` over a huge collection | Heap pressure, then `OutOfMemoryError` in the middle of a batch | `.iterator`, `.view`, streaming, or paginate at the source |
| `lazy val` initialisation cycle | Hang or `null` on first access, no exception | Break the cycle; prefer constructor injection |
| Scala 2/Scala 3 syntax mixed | `given` in a Scala 2 build, or `implicit` where `-source:future` expects otherwise | Check `scalaVersion` and `-source`; keep one dialect per module |
| Implicit conversion hiding a bug | A value silently converts and the wrong overload runs | Use `extension`/`Conversion` sparingly, and never for numeric widening |

## Debugging

Attach with `sbt -jvm-debug 5005 run` (or the same flag before `testOnly`), then a remote-debug configuration on port 5005; IntelliJ and VS Code with Metals both step into lambdas and for-comprehension bodies. For a service already running, use the standard JDWP agent and `jcmd`.

A Scala stack trace is long because each lambda and each `Future`/`IO` step adds frames: `com.acme.Repo$.fetch$1`, `scala.collection.immutable.List.foreach`, `scala.concurrent.impl.Promise$Transformation`. Read the first frame whose package is yours; everything below it is usually library plumbing that tells you the shape of the call (a `Future` callback, an iterator, a fold) but not the bug. `MatchError: Order(id=0, ...) (of class com.acme.Order)` names the unmatched value, which is usually enough to see the missing case. `ExceptionInInitializerError` with a `Caused by` points at object or `lazy val` initialisation, and the fix is almost always ordering, not the initialiser itself.

```bash
sbt "testOnly com.acme.OrderSpec"                  # one suite, no full build
sbt -jvm-debug 5005 "testOnly com.acme.OrderSpec"  # break into it
sbt "last testOnly com.acme.OrderSpec"             # reprint the last failure output
sbt "show Test/fullClasspath"                      # what is actually on the test classpath
sbt evicted                                        # the usual cause of odd runtime errors
jcmd <pid> Thread.print                            # which pool threads are blocked
jstack -l <pid> > t.txt                            # plus lock ownership, for hangs
```

The three tells that identify the usual culprit: `NoSuchElementException` with `None.get` or `head of empty list` in the trace means the empty case was never modelled, so fix the type at the source rather than adding a guard at the throw site; a stack trace full of `scala.concurrent.impl.Promise` and `Future` frames around your exception means the failure happened inside a callback and was rethrown on a different thread — the `ExecutionContext` is the context you are missing; and an error that appears only in the assembled jar but not in `sbt run` is a scope or version problem, so run `sbt evicted` and check `Compile` versus `Provided` before reading any code.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `java.util.NoSuchElementException: None.get` | An `Option` was empty where the code assumed a value | Handle absence with `getOrElse`/`fold`/`match`; make the caller's type reflect it |
| `java.util.NoSuchElementException: head of empty list` | `head`/`last`/`reduce` on an empty collection | `headOption`/`reduceOption`, or prove non-emptiness once |
| `scala.MatchError: X (of class Y)` | The value matched none of the cases | Add the missing case; make the hierarchy `sealed` and enable `-Werror` |
| `No given instance of type ... was found` / `could not find implicit value for parameter ...` | A type class instance is missing, or not imported into scope | Import the instance, add it to the companion object, or pass it with `using` |
| `value map is not a member of ...` | The type is not what you think — often a missing import that would add a syntax/extension | Check the inferred type; add the import for the syntax module |
| `type mismatch; found: A, required: B` | Usually `Option[A]` where `A` is expected, or a Scala 2/3 collection mismatch | Inspect the inferred type at the point of failure; annotate the intermediate |
| `java.lang.ClassNotFoundException: scala.collection.immutable.List` | A Scala 2.12 artifact resolved into a 2.13 build (single `%` instead of `%%`) | Fix the dependency to `%%`; `sbt evicted` |
| `java.lang.NoClassDefFoundError: scala/Serializable` | Same class of problem: a Scala library version mismatch at runtime | Align `scalaVersion` across subprojects and dependencies |
| `Scala signature ... contains version numbers that do not match` / `bad constant pool index` | Binary incompatibility between Scala 2.13 minors or a stale incremental cache | `sbt clean compile`; align `scalaVersion` |
| `unresolved dependency: org.x#y;z: not found` | Wrong version string, wrong resolver, or the artifact does not exist for this Scala version | Check the version and the `%%` cross-version; add the resolver |
| `java.util.concurrent.TimeoutException: Futures timed out after [5 seconds]` | `Await.result` gave up — the future never completed, often a starved pool or a lost failure | Find the blocking call; check the `ExecutionContext` size |
| `ExceptionInInitializerError` with a `Caused by` | An `object` or `lazy val` failed during initialisation, or two depend on each other | Break the cycle; make the dependency a constructor parameter |
| `java.lang.StackOverflowError` in a recursive function | The recursion is not in tail position, so `@tailrec` was never applicable | Rewrite as a loop or accumulate; verify with `@tailrec` |
| `sbt: <name> is not a valid command` | A plugin command that was never added to `project/plugins.sbt` | Add the plugin, reload, then run the command |

## Performance

Cost in Scala is allocation first: every `map` allocates, every closure is an object, `List` prepends and then reverses, and boxing happens wherever a primitive meets a generic type (`List[Int]` is `List[Integer]`). The second cost is thread-pool sizing — an `ExecutionContext` too small for the blocking work makes latency look like a CPU problem. The third is data volume: `groupBy`, `toList` and `sortBy` on a large dataset materialise everything before you see the first result.

Measure first: JFR or async-profiler under realistic load, plus allocation profiling, and JMH (via sbt-jmh) for any microbenchmark. `System.nanoTime` around a Scala collection pipeline measures JIT warm-up and dead-code elimination.

Wins, in order:

1. Fix the N+1 query or per-record remote call; batch or join at the source.
2. Stream instead of materialising: `.iterator` on the collection, `Iterator`/`LazyList`/fs2 for pipelines, so intermediates are never allocated.
3. Replace `List[Int]`/`List[Double]` with `Array[Int]` in numeric hot loops, and use `while` rather than `foreach` there — no boxing, no closure.
4. Use `.view` for chained transforms that would otherwise build one collection per step; drop it when the chain is short, since each element pays a dispatch.
5. Choose the collection for the access pattern: `Vector` for indexed access, `List` for head/tail recursion, `Map`/`Set` for membership — `List.apply(n)` is O(n) and is a common accidental quadratic.
6. Size and dedicate the `ExecutionContext`: one pool per kind of work (CPU, blocking I/O), bounded queue, named threads so a thread dump is readable.
7. Bound caches and buffers; an unbounded `memoize` or `TrieMap` is a leak on a timer.
8. Only then tune the JVM — heap, collector, `-Xss` for deep recursion — confirmed against GC logs.

The common waste of time: sprinkling `@specialized` on numeric methods to avoid boxing. It multiplies the generated bytecode for a handful of primitive types, is unreliable for multi-parameter methods, and usually loses to simply using an `Array` and a `while` loop where the profiler says it matters.

## Security

- **SQL built with the `s` interpolator.** `sql"SELECT * FROM users WHERE id = $id"` looks like a binding but, in most plain JDBC or string contexts, is concatenation and therefore injection. Fix: use the library's parameterised form (Slick/Doobie `sql` with bound parameters, `?` in `PreparedStatement`), and never interpolate identifiers.
- **Unescaped HTML in Twirl/Play templates.** `@Html(userInput)` bypasses escaping and is a direct XSS. Fix: interpolate as text (the default), and allowlist the few places that need raw markup.
- **Java deserialisation through interop or an actor serializer.** `ObjectInputStream`, Java serialization in Akka/Pekko, or a permissive Jackson default-typing setup gives gadget-chain RCE. Fix: JSON with an explicit schema, no default typing, and never deserialise untrusted bytes.
- **Command injection via `scala.sys.process`.** `s"ls $dir".!` runs a shell string. Fix: the `Seq` form (`Seq("ls", dir).!`), which does not invoke a shell, plus argument allowlisting.
- **SSRF through `scala.io.Source.fromURL`.** A user-supplied URL fetches internal metadata endpoints. Fix: allowlist schemes and hosts, block link-local and private ranges, and set timeouts.
- **Predictable randomness for tokens.** `scala.util.Random` is a seeded PRNG. Fix: `java.security.SecureRandom`, or the effect system's crypto-backed generator.
- **Default or committed Play secrets.** `play.http.secret.key` from the dev config, or `application.secret` in the repo, forges session cookies and signed tokens. Fix: inject from the environment or a secrets manager per environment, and fail startup when it is absent.
- **Trust-all TLS.** A custom `TrustManager` or `HostnameVerifier` that accepts anything removes the only protection against interception. Fix: remove it; pin only with a rotation plan.

## Review checklist

1. No `.get`, `head`, `last`, `reduce` or `min` on a collection or `Option` that is not provably non-empty.
2. Every `match` on a sealed type is exhaustive, the hierarchy is `sealed`/`enum`, and `-Werror` is on so a new case breaks the build.
3. Futures and effects have an explicit, appropriately sized `ExecutionContext`, and every failure path is handled or logged.
4. No `Await` outside tests and `main`; no blocking call on the default pool without `blocking { }` or a dedicated pool.
5. Immutability by default: `val`, immutable collections in public signatures, no shared `var` without an atomic or a `Ref`.
6. Money is `BigDecimal` with an explicit scale or `Long` minor units; time is `java.time` with an explicit zone, not `System.currentTimeMillis`.
7. Implicits/givens live next to their type, are imported narrowly, and the diff adds no new wildcard implicit import.
8. Public signatures are explicitly typed — no inferred return types on public methods, which leak implementation and break binary compatibility.
9. `scalafmt` and `scalafix` are clean, and no new compiler warning is suppressed without a comment.
10. Tests cover the `Left`/`Failure`/`None` branches, not only the happy path.
11. `sbt evicted` shows no unexpected version conflict, and every new dependency is pinned and CVE-checked.
12. Any `null` crossing from Java is wrapped in `Option` at the boundary, and the boundary has a test.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://docs.scala-lang.org/](https://docs.scala-lang.org/)
