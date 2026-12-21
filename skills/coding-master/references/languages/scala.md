# Scala

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm: functional-first with full object orientation. Statically typed, local inference, algebraic data types, higher-kinded types, type classes through `given`/`using` (Scala 3) or `implicit` (Scala 2). Nulls exist for Java interop but are not part of the style |
| Runtime or VM | JVM (HotSpot and OpenJDK builds); Scala.js compiles to JavaScript and Scala Native to LLVM for other targets |
| Package and build tool | sbt with `build.sbt` and `project/build.properties`; scala-cli for single files and small projects; Mill or Gradle in some organisations |
| Test runner | MUnit, ScalaTest, Specs2 or ZIO Test, launched by `sbt test`; `munit` is the common default for new Scala 3 projects |
| Linter | Compiler warnings with `-Werror` and `-Wunused:all`; Scalafix rules for semantic rewrites; WartRemover for banned constructs |
| Formatter | scalafmt, configured in `.scalafmt.conf`, enforced by `sbt scalafmtCheckAll` in CI |
| Debugger | IntelliJ IDEA or VS Code with Metals over JDWP; `sbt -jvm-debug 5005`, then attach a remote debugger |
| Profiler | JDK Flight Recorder and async-profiler for CPU and allocation; YourKit for lock analysis; JMH via sbt-jmh for microbenchmarks |
| Release cadence | Scala 3 ships frequent minor releases (3.10.x in late 2026) plus two LTS lines (3.3.x and 3.9.x); Scala 2.13 gets maintenance releases only. sbt has a 1.x line and a 2.x line |
| Where it is used | Apache Spark and Flink jobs, Kafka streaming services, fintech and trading backends, ad-tech bidding systems, and Play/tapir HTTP services; Scala.js for front ends |
| Two dialects | Scala 2.13 and Scala 3 are different enough at the syntax level (`implicit` versus `given`, `enum`, `extension`, significant indentation) that `scalaVersion` must be read before any code is written |
| Compatibility model | Scala 3 minor releases are backwards binary compatible within a line; Scala 2.13 and Scala 3 are binary incompatible but can cross-build from one source tree with the right plugins |

## Snapshot

Scala is a statically typed language with local type inference: you rarely annotate locals, but every public signature should be annotated, because an inferred type leaks the implementation into the API and can change the binary signature without anyone editing the method. The type system carries algebraic data types (`sealed trait` or Scala 3 `enum`, plus exhaustive `match`), higher-kinded abstraction (a type parameter that is itself generic, which is what makes `F[_]` libraries possible), and type classes encoded through implicits — `implicit`/`implicitly` in Scala 2, `given`/`using` in Scala 3.

That last point is why the two versions are meaningfully different languages rather than a version bump. Scala 3 also adds `enum`, `extension` methods, `opaque type`, `derives` for type-class derivation, union and intersection types, and optional significant indentation. Scala 2.13 remains the target of Spark, Flink and much of the big-data ecosystem, so a large share of real work is either Scala 2.13 or a cross-built codebase. Read `scalaVersion` in `build.sbt` before writing anything.

Memory is the JVM's: garbage-collected, with immutability as the default style, so the cost model is allocation rather than mutation. Concurrency comes in layers: `Future` on a caller-supplied `ExecutionContext`, actors (Akka, now Pekko after the licence change), and effect systems (Cats Effect, ZIO) that schedule lightweight fibers over a small fixed thread pool. Code is compiled by the sbt incremental compiler (Zinc) to JVM bytecode and packaged as jars; `scala-cli` does the same for single files and scripts.

Version reality as recorded on 2026-12-21: the current release line is 3.10.x (3.10.1, released 11 November 2026); the LTS lines are 3.9.0 (3 September 2026) and 3.3.9 (28 October 2026); Scala 2.13 is at 2.13.18 (24 November 2025) with 2.12.21 (11 December 2025) as the last 2.12 maintenance release. Note that the `lts` version tag now resolves to the 3.9 series — pin `3.3.lts` if you mean the older LTS. On the build side, sbt has both a 1.x line (1.13.2, 7 December 2026) and a 2.x line (2.1.3, 14 December 2026) which moved its metabuild to Scala 3.9 and dropped Apache Ivy. Check the current release before pinning anything.

## History and versions

Scala 1 arrived in 2004, Scala 2 in 2006, and the 2.x line ran for fifteen years. Scala 3 (Dotty) shipped in May 2021 and is the same language with a rebuilt compiler, a new metaprogramming system, and a cleaner syntax. The 2.13/3 split is the single most consequential fact about working in Scala today.

- **2.13 and 3 are binary incompatible.** A jar compiled by 2.13 cannot be linked by a 3 compiler and vice versa, because the standard library and the pickled signatures differ. They are, however, close enough in source that one tree can cross-build both with `crossScalaVersions`.
- **Libraries publish for both.** The `%%` operator in sbt resolves the artifact for the current Scala binary version, so `"org.typelevel" %% "cats-core"` picks `_2.13` or `_3` automatically. A single `%` picks neither and is a common cause of `ClassNotFoundException: scala.collection.immutable.List` at runtime.
- **TASTy is the Scala 3 intermediate format.** It is stored in the class files, which is what lets Scala 3 consume a Scala 2.13 library without its sources (`CrossVersion.for3Use2_13`) and what makes separate compilation more robust.
- **Two LTS lines exist because migration is slow.** 3.3.x was the conservative choice from 2023; 3.9.x became the newer LTS in 2026, which is why libraries still publish for 3.3.
- **sbt 2 is a real change.** sbt 2.x runs its metabuild on Scala 3.9 and removed Ivy, and plugin compatibility is tied to the metabuild's Scala version — an sbt 2.1 plugin will not load on 2.0. The sbt version is a project decision recorded in `project/build.properties`.

Migration in practice: `-source:3.0-migration` on the Scala 3 compiler reports what needs to change, `-Xsource:3` on 2.13 flags code that will break later, `scala-collection-compat` smooths the 2.12 to 2.13 collection changes, and `scala3-migrate` rewrites syntax. Plan for a per-module migration with the two versions linked through the same build, not a big-bang rewrite.

## Language tour

A complete small program: an enum, a case class with a validation method, a `groupMapReduce` aggregation, and a `@main` entry point.

```scala
// src/main/scala/com/acme/Revenue.scala
package com.acme

enum Currency:
  case INR, USD

final case class Money(amountMinor: Long, currency: Currency):
  def +(other: Money): Either[String, Money] =
    if other.currency != currency then
      Left(s"currency mismatch: $currency vs ${other.currency}")
    else Right(Money(amountMinor + other.amountMinor, currency))

  def show: String = f"${amountMinor / 100.0}%.2f $currency"

final case class Order(id: Long, customer: String, total: Money)

def revenue(orders: List[Order]): Map[Currency, Long] =
  orders.groupMapReduce(_.total.currency)(_.total.amountMinor)(_ + _)

@main def run(): Unit =
  val orders = List(
    Order(1, "asha", Money(129900, Currency.INR)),
    Order(2, "ravi", Money(4999, Currency.INR)),
    Order(3, "dev", Money(2500, Currency.USD))
  )
  revenue(orders).toList.sortBy(_._1.toString).foreach { case (cur, minor) =>
    println(s"$cur: ${Money(minor, cur).show}")
  }
```

What to notice. `enum` with `case INR, USD` generates a sealed hierarchy with `values`, `valueOf` and exhaustive-match support. `Either[String, Money]` puts the failure in the type instead of throwing. `groupMapReduce` is the one-pass replacement for `groupBy(...).mapValues(_.map(...).sum)` and allocates a single map. `@main` generates the JVM entry point, so no `object Main extends App` is needed.

Type classes, which are how behaviour is added without touching the type:

```scala
trait Show[A]:
  def show(a: A): String

object Show:
  def apply[A](using s: Show[A]): Show[A] = s
  given Show[Money] = m => m.show
  given [A](using s: Show[A]): Show[List[A]] =
    as => as.map(s.show).mkString("[", ", ", "]")

extension [A](a: A)(using s: Show[A]) def render: String = s.show(a)

@main def demo(): Unit =
  val xs = List(Money(100, Currency.INR), Money(250, Currency.USD))
  println(Show[List[Money]].show(xs))
  println(xs.render)                       // extension method, same instance
```

The Scala 2.13 spelling of the same idea, which you will meet in every Spark-adjacent codebase:

```scala
trait Show2[A] { def show(a: A): String }

object Show2 {
  implicit val moneyShow: Show2[Money] = (m: Money) => m.show
  implicit def listShow[A](implicit s: Show2[A]): Show2[List[A]] =
    (as: List[A]) => as.map(s.show).mkString("[", ", ", "]")

  def render[A](a: A)(implicit s: Show2[A]): String = s.show(a)
}
```

Pattern matching over a sealed hierarchy is the workhorse. The `match` is checked for exhaustiveness, so a new case is a build failure rather than a runtime `MatchError`:

```scala
sealed trait Event
case class Created(id: Long) extends Event
case class Paid(id: Long, minor: Long) extends Event
case object Cancelled extends Event

def describe(e: Event): String = e match
  case Created(id)    => s"created $id"
  case Paid(id, m)    => s"paid $id for $m minor units"
  case Cancelled      => "cancelled"
```

A `for`-comprehension is sugar for `flatMap`/`map`, and it works over anything with those methods — `Option`, `Either`, `List`, `Future`, or an effect type:

```scala
def price(order: Order, rates: Map[Currency, BigDecimal]): Either[String, BigDecimal] =
  for
    rate <- rates.get(order.total.currency).toRight(s"no rate for ${order.total.currency}")
    net  <- Money(order.total.amountMinor, order.total.currency) + order.total
  yield BigDecimal(net.amountMinor) * rate / 100
```

Two structural facts to keep in mind. Everything is an expression, including `if`, `match` and a block, so a method's value is its last expression and `return` is discouraged — a non-local return from inside a lambda throws in Scala 2 and is deprecated in Scala 3. And packages need not match directories, but they should, because tooling and human readers both assume it.

## Project structure

```text
project/
├── build.properties           sbt.version — pins sbt itself; the most consequential line
└── plugins.sbt                sbt-scalafmt, sbt-scalafix, sbt-assembly, sbt-native-packager
build.sbt                      scalaVersion, libraryDependencies, scalacOptions, subprojects
.scalafmt.conf                 formatter config; without it scalafmt applies its defaults
src/main/scala/com/acme/       production code
src/main/resources/            classpath resources (application.conf, logback.xml)
src/test/scala/com/acme/       tests
target/                        compiled classes, jars, reports; never committed
```

Where people lose hours: adding an sbt plugin to `build.sbt` instead of `project/plugins.sbt`, after which its commands simply do not exist; writing `"org.typelevel" % "cats-core"` with a single `%` instead of `%%`, which resolves the Scala 2.12 artifact and fails at runtime; putting a test framework in `Compile` scope instead of `% Test`, which ships the test library into the artifact; and treating a new directory under `src/main/scala` as a module — a second module needs its own `lazy val` and an `aggregate`, or it compiles into the main jar.

A multi-module build that behaves:

```scala
// build.sbt
ThisBuild / scalaVersion := "3.3.9"          // LTS line; 3.9.x is the newer LTS
ThisBuild / organization := "com.acme"
ThisBuild / scalacOptions ++= Seq(
  "-Werror",
  "-Wunused:imports",      // "-Wunused:all" needs 3.4+
  "-deprecation",
  "-release", "21"
)

lazy val core = (project in file("core"))
  .settings(
    libraryDependencies ++= Seq(
      "org.typelevel" %% "cats-core" % "2.12.0",
      "org.scalameta" %% "munit"     % "1.0.2" % Test
    )
  )

lazy val api = (project in file("api"))
  .dependsOn(core)
  .settings(libraryDependencies += "org.typelevel" %% "cats-effect" % "3.5.7")  // pin; check the current release

lazy val root = (project in file(".")).aggregate(core, api)
```

## Toolchain

```bash
# create
sbt new scala/scala3.g8            # official Scala 3 seed template
sbt new scala/scala3-cross.g8      # cross-build against Scala 2
sbt new                            # interactive list of templates
```

```bash
# dependencies
sbt dependencyTree                 # built in since sbt 1.4
sbt evicted                        # version conflicts, and who asked for them
sbt update                         # resolve only
sbt dependencyCheck                # OWASP CVE scan; needs sbt-dependency-check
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
```

```bash
# test
sbt test
sbt "testOnly com.acme.OrderSuite"
sbt "testOnly com.acme.OrderSuite -- -z rejects"   # ScalaTest argument filtering
sbt "Test/testOnly *OrderSuite"
sbt "last testOnly com.acme.OrderSuite"            # reprint the last failure output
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
sbt package                        # library jar under target/scala-3.3.9/
sbt assembly                       # fat jar; needs sbt-assembly
sbt stage                          # runnable dir under target/universal/stage; needs sbt-native-packager
```

```bash
# scala-cli, for single files and small projects (no build file)
scala-cli compile .
scala-cli run . -- --port 8080
scala-cli test .
scala-cli fmt .
scala-cli repl .
scala-cli --power package . -o app --assembly      # package needs --power
```

```bash
# debug and diagnose a running JVM
sbt -jvm-debug 5005 run            # JDWP listener on 5005, then attach
jcmd <pid> Thread.print            # which pool threads are blocked
jstack -l <pid> > t.txt            # plus lock ownership, for hangs
java -XX:StartFlightRecording=filename=rec.jfr,duration=60s -jar app.jar
```

One warning about sbt 2: the version in `project/build.properties` decides which plugin API is available, and plugins built against sbt 2.0's metabuild (Scala 3.8) do not load on 2.1 (Scala 3.9). Upgrading sbt is a project-level change with a plugin audit attached, not a patch bump.
## Idioms that matter

- **`val` over `var`, immutable collections over mutable ones.** An immutable value is safe to share between threads and futures with no lock and no copy.
- **`case class` for data, `sealed trait` or `enum` plus exhaustive `match` for state.** The sealed hierarchy plus `-Werror` turns a forgotten case into a build failure instead of a runtime `MatchError`.
- **`Option` instead of `null`, `Either[E, A]` for expected failures, `Try` only at a Java interop boundary.** `Option` makes absence visible in the signature; `.get` throws that away.
- **Never `.get`, `head`, `last`, `reduce` or `min` on a collection you have not proven non-empty.** `headOption`, `fold`, `getOrElse` and `reduceOption` cost nothing and remove a whole exception class.
- **A `for`-comprehension over `Option`/`Either`/`Future`/`List` is sugar for `flatMap`/`map`.** It reads better, but each step allocates a closure, so a numeric inner loop should be a `while` over an `Array`.
- **Pattern matching over `isInstanceOf` plus cast.** The match is checked for exhaustiveness and cannot drift from the type, and extractors (`case Order(id, _) =>`) document shape.
- **`Future` needs an `ExecutionContext`, and every blocking call inside one starves that pool.** Pass a dedicated blocking pool, wrap in `blocking { }` for the default fork-join pool, or use the project's effect system rather than mixing both.
- **Keep givens/implicits next to the type they belong to**, in its companion object, so resolution is automatic and predictable. A wildcard import of implicit scope is how the wrong instance gets chosen.
- **`lazy val` initialisation is thread-safe but its order across traits and objects is not obvious**, and a cycle hangs rather than failing. Prefer constructor parameters where order matters.
- **Type classes for ad-hoc polymorphism instead of deep inheritance:** behaviour is added by a `given`/`implicit` at the call site, so a type need not be modified to gain a capability.
- **`@tailrec` on any self-recursive function meant to loop.** It makes the compiler prove the call is in tail position, so a stack overflow is caught at build time.
- **In Scala 3: `extension` instead of `implicit class`, `enum` plus `derives` for ADTs, and no `return`** — a non-local return from inside a lambda throws in Scala 2 and is deprecated in Scala 3.

The same function, before and after:

```scala
// Before: throws on the empty case, boxes through a partial function, and
// silently truncates on a missing rate.
def priceBefore(o: Order, rates: Map[Currency, BigDecimal]): BigDecimal =
  rates(o.total.currency) * BigDecimal(o.total.amountMinor) / 100

// After: absence is in the type, one traversal, and the caller must decide.
def priceAfter(o: Order, rates: Map[Currency, BigDecimal]): Either[String, BigDecimal] =
  rates.get(o.total.currency)
    .toRight(s"no rate for ${o.total.currency}")
    .map(rate => BigDecimal(o.total.amountMinor) * rate / 100)
```

And the numeric loop, where the idiomatic version is the slow one:

```scala
// Before: boxes every element into java.lang.Integer, allocates a closure.
def sumBefore(xs: List[Int]): Long = xs.map(_.toLong).sum

// After: no boxing, no closure, predictable bounds checks.
def sumAfter(xs: Array[Int]): Long =
  var i = 0
  var acc = 0L
  while i < xs.length do { acc += xs(i); i += 1 }
  acc
```

## Common tasks, with code

**Decode JSON with an explicit schema.** On Scala 3, `derives` removes most of the boilerplate; on 2.13 the equivalent is a manual `Reads`/`Decoder` in the companion.

```scala
import io.circe.{Decoder, Encoder}
import io.circe.generic.semiauto.{deriveDecoder, deriveEncoder}
import io.circe.parser.decode

final case class Payment(id: Long, minor: Long, currency: String)

object Payment:
  given Encoder[Payment] = deriveEncoder
  given Decoder[Payment] = deriveDecoder

def parse(body: String): Either[String, Payment] =
  decode[Payment](body).left.map(_.getMessage)
```

**Run a bounded parallel fan-out without starving the pool**, which is the shape that survives load:

```scala
import scala.concurrent.{ExecutionContext, Future}

def fetchAll(ids: List[Long])(fetch: Long => Future[String])
            (using ec: ExecutionContext): Future[List[String]] =
  val batches = ids.grouped(16).toList          // bound concurrency by batching
  batches.foldLeft(Future.successful(List.empty[String])) { (acc, batch) =>
    acc.flatMap(done => Future.sequence(batch.map(fetch)).map(done ++ _))
  }
```

**Give blocking work its own pool**, so a slow JDBC call cannot take the CPU pool with it:

```scala
import java.util.concurrent.Executors
import scala.concurrent.ExecutionContext

given blockingEc: ExecutionContext =
  ExecutionContext.fromExecutor(Executors.newFixedThreadPool(32))

val slow: Future[Int] = Future(legacyJdbcCall())(using blockingEc)
```

**Parse and validate, accumulating errors instead of short-circuiting.** `Either` stops at the first failure; `Validated` collects them, which is what a form needs:

```scala
import cats.data.Validated
import cats.syntax.all.*

final case class Signup(email: String, age: Int)

def validate(email: String, age: Int): Validated[List[String], Signup] =
  val e: Validated[List[String], String] =
    if email.contains("@") then Validated.valid(email)
    else Validated.invalid(List("email must contain @"))
  val a: Validated[List[String], Int] =
    if age >= 18 then Validated.valid(age)
    else Validated.invalid(List("must be 18 or over"))
  (e, a).mapN(Signup.apply)      // List has a Semigroup, so both errors survive
```

**A test with MUnit**, which is the least ceremony available:

```scala
class RevenueSuite extends munit.FunSuite:
  test("sums per currency") {
    val got = revenue(List(
      Order(1, "a", Money(100, Currency.INR)),
      Order(2, "b", Money(250, Currency.INR))
    ))
    assertEquals(got, Map(Currency.INR -> 350L))
  }

  test("currency mismatch is a Left") {
    val r = Money(100, Currency.INR) + Money(1, Currency.USD)
    assert(r.isLeft, s"expected Left, got $r")
  }
```

**Read a large file without materialising it:** `Source.fromFile(path).getLines()` is lazy, so folding over it counts lines in constant memory — and `close()` in a `finally`, because `Source` holds a file handle. `os-lib` or `better-files` are the usual alternatives.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `.get` on `None` | `NoSuchElementException: None.get` in production, never in the test fixture | `getOrElse`, `fold`, `map`, or a `match` |
| `head`/`reduce` on an empty collection | `NoSuchElementException: head of empty list` | `headOption`, `reduceOption`, or check once at the boundary |
| Non-exhaustive `match` | `MatchError: <value> (of class ...)` when a new subtype appears | `sealed`/`enum` plus `-Werror`; drop the catch-all `case _` |
| `null` from Java interop | NPE inside a `map`/`flatMap` chain, far from the call | `Option(javaCall())` or `Option(javaCall()).toRight(err)` at the boundary |
| Blocking inside the default `ExecutionContext` | Everything slows together; `TimeoutException` under load | `blocking { }`, a dedicated fixed pool, or the effect system's blocking construct |
| `Future` failure never observed | Silent wrong result; nothing in the log | `.recover`, `.failed.foreach(log)`, or an `onComplete` handling `Failure` |
| Shared `var` across threads | Lost updates, visible only under load | Immutable state, `AtomicReference`, `Ref`, or a narrow `synchronized` |
| `==` on `Array` | Two equal arrays compare false; the dedupe or guard silently fails | `sameElements`, or use `Vector`/`List` |
| Implicit resolution surprise | The wrong instance is chosen, subtly wrong, no error | Pass explicitly with `using`, narrow imports, instances in companions |
| `map`/`groupBy` over a huge collection | Heap pressure, then `OutOfMemoryError` mid-batch | `.iterator`, `.view`, streaming, or paginate at the source |
| `lazy val` initialisation cycle | Hang or `null` on first access, no exception | Break the cycle; prefer constructor injection |
| Scala 2 and 3 syntax mixed | `given` in a Scala 2 build, or `implicit` where `-source:future` expects otherwise | Check `scalaVersion` and `-source`; one dialect per module |

## Debugging

Attach with `sbt -jvm-debug 5005 run` (or the same flag before `testOnly`), then a remote-debug configuration on port 5005; IntelliJ and VS Code with Metals both step into lambdas and for-comprehension bodies. For a service already running, use the standard JDWP agent and `jcmd`.

A Scala stack trace is long because every lambda and every `Future`/`IO` step adds frames: `com.acme.Repo$.fetch$1`, `List.foreach`, `scala.concurrent.impl.Promise$Transformation`. Read the first frame whose package is yours; everything below is library plumbing that shows the shape of the call but not the bug. `MatchError: Order(id=0, ...)` names the unmatched value, usually enough to see the missing case. `ExceptionInInitializerError` with a `Caused by` points at object or `lazy val` initialisation, and the fix is almost always ordering.

```bash
sbt "testOnly com.acme.OrderSuite"                  # one suite, no full build
sbt -jvm-debug 5005 "testOnly com.acme.OrderSuite"  # break into it
sbt "last testOnly com.acme.OrderSuite"             # reprint the last failure output
sbt "show Test/fullClasspath"                       # what is actually on the test classpath
sbt evicted                                         # the usual cause of odd runtime errors
jcmd <pid> Thread.print                             # which pool threads are blocked
jstack -l <pid> > t.txt                             # plus lock ownership, for hangs
```

The three tells. `NoSuchElementException` with `None.get` or `head of empty list` means the empty case was never modelled — fix the type at the source rather than adding a guard at the throw site. A trace full of `scala.concurrent.impl.Promise` frames around your exception means the failure happened inside a callback and was rethrown on a different thread, so the `ExecutionContext` is the context you are missing. And an error that appears only in the assembled jar but not under `sbt run` is a scope or version problem: run `sbt evicted` and check `Compile` versus `Provided` before reading any code.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `java.util.NoSuchElementException: None.get` | An `Option` was empty where the code assumed a value | `getOrElse`/`fold`/`match`; make the caller's type reflect absence |
| `java.util.NoSuchElementException: head of empty list` | `head`/`last`/`reduce` on an empty collection | `headOption`/`reduceOption`, or prove non-emptiness once |
| `scala.MatchError: X (of class Y)` | The value matched none of the cases | Add the missing case; make the hierarchy `sealed` and enable `-Werror` |
| `No given instance of type ... was found` / `could not find implicit value for parameter ...` | A type-class instance is missing or not in scope | Import the instance, put it in the companion, or pass it with `using` |
| `value map is not a member of ...` | The type is not what you think — often a missing syntax import | Check the inferred type; add the syntax module import |
| `java.lang.ClassNotFoundException: scala.collection.immutable.List` | A Scala 2.12 artifact resolved into a 2.13/3 build (single `%`) | Fix to `%%`; `sbt evicted` |
| `Scala signature ... contains version numbers that do not match` / `bad constant pool index` | Binary incompatibility between Scala minors, or a stale incremental cache | `sbt clean compile`; align `scalaVersion` |
| `ExceptionInInitializerError` with a `Caused by` | An `object` or `lazy val` failed during initialisation, or two depend on each other | Break the cycle; make the dependency a constructor parameter |
| `java.lang.StackOverflowError` in a recursive function | The recursion is not in tail position, so `@tailrec` never applied | Rewrite as a loop or accumulate; verify with `@tailrec` |
| `sbt: <name> is not a valid command` | A plugin command never added to `project/plugins.sbt` | Add the plugin, reload, rerun |

## Performance

Cost in Scala is allocation first: every `map` allocates, every closure is an object, `List` prepends and then reverses, and boxing happens wherever a primitive meets a generic type (`List[Int]` is a list of `java.lang.Integer`). Second is thread-pool sizing — an `ExecutionContext` too small for the blocking work makes latency look like a CPU problem. Third is data volume: `groupBy`, `toList` and `sortBy` materialise everything before you see the first result.

Measure first: JFR or async-profiler under realistic load, plus allocation profiling, and JMH via sbt-jmh for any microbenchmark. `System.nanoTime` around a collection pipeline measures JIT warm-up and dead-code elimination, not your code.

Wins, in order:

1. Fix the N+1 query or per-record remote call; batch or join at the source.
2. Stream instead of materialising: `.iterator`, `LazyList`, fs2, or Akka/Pekko Streams, so intermediates are never allocated.
3. Replace `List[Int]` with `Array[Int]` in numeric hot loops and use `while` there — no boxing, no closure.
4. Use `.view` for chained transforms that would otherwise build one collection per step; drop it when the chain is short, since each element pays a dispatch.
5. Choose the collection for the access pattern: `Vector` for indexed access, `List` for head/tail recursion, `Map`/`Set` for membership. `List.apply(n)` is O(n) — a common accidental quadratic.
6. Size and dedicate the `ExecutionContext`: one pool per kind of work, bounded queue, named threads so a thread dump is readable.
7. Bound caches and buffers; an unbounded `memoize` or `TrieMap` is a leak on a timer.
8. Only then tune the JVM — heap, collector, `-Xss` — confirmed against GC logs.

The common waste of time: `@specialized` on numeric methods to avoid boxing. It multiplies the generated bytecode for a handful of primitive types and usually loses to an `Array` and a `while` loop where the profiler says it matters.

## Testing and CI

MUnit for new code (minimal ceremony, good failure output), ScalaTest where the organisation already uses it, ScalaCheck for properties, and `munit-cats-effect` or `zio-test` when the code returns `IO`/`ZIO` rather than `Future`. The rule that matters: test the `Left`, `Failure` and `None` branches, not only the happy path, because those are the branches that compile fine and are never exercised by a fixture.

```yaml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: "21" }
      - uses: sbt/setup-sbt@v1
      - run: sbt scalafmtCheckAll "scalafixAll --check"
      - run: sbt -J-Xmx3G Test/compile test
      - run: sbt evicted
```

Add, in proportion to risk: `sbt +test` to run the whole `crossScalaVersions` matrix (this is the only reliable check that a cross-built library actually compiles on both), `sbt dependencyCheck` or a dependency scanner for CVEs, and a coverage gate if the team has agreed on one. Keep `Test/compile` separate from `test` in the log so a compile failure is distinguishable from a test failure.

## Where it hurts at scale

- **Compile times.** Implicit/given search, macro expansion and large type-class hierarchies make incremental compiles slower than most JVM languages. Mitigations: keep modules small, avoid deep `given` chains, use `sbt ~compile` locally, and watch `sbt -J-Xmx4G` memory rather than adding cores.
- **Binary compatibility.** Scala 3 minor releases are backwards binary compatible within a line, but a library built for 3.3 may not link under 3.10 in every case, and 2.13 versus 3 never links. Pin the library versions and the compiler version together, and publish with `crossScalaVersions` if you ship a library.
- **The Spark constraint.** Spark pins its own Scala binary version, so a Spark job cannot simply choose 3.x because the team prefers it — check the Spark release's supported Scala version before designing a project around Scala 3. This single fact keeps more code on 2.13 than anything else.
- **Implicit/given complexity.** A large codebase can accumulate instance resolution that no one can explain from the call site. The controls are: instances in companions, explicit `using` at important call sites, `-Werror` so unused implicits fail, and a ban on wildcard implicit imports in review.
- **Effect-system lock-in.** Cats Effect and ZIO are both good and neither is cheap to leave; choose once per organisation, because `IO[A]` or `ZIO[R, E, A]` spreads through every layer.

## Security

- **SQL built with the `s` interpolator.** `sql"SELECT * FROM users WHERE id = $id"` looks like a binding but, in plain JDBC or string contexts, is concatenation and therefore injection. Fix: use the library's parameterised form (Slick/Doobie `sql` with bound parameters, `?` in `PreparedStatement`), and never interpolate identifiers.
- **Unescaped HTML in Twirl/Play templates.** `@Html(userInput)` bypasses escaping and is a direct XSS. Fix: interpolate as text, and allowlist the few places that need raw markup.
- **Java deserialisation through interop or an actor serializer.** `ObjectInputStream`, Java serialization in Akka/Pekko, or permissive Jackson default typing gives gadget-chain RCE. Fix: JSON with an explicit schema, no default typing, never deserialise untrusted bytes.
- **Command injection via `scala.sys.process`.** `s"ls $dir".!` runs a shell string. Fix: the `Seq` form (`Seq("ls", dir).!`), which does not invoke a shell, plus argument allowlisting.
- **SSRF through `scala.io.Source.fromURL`.** A user-supplied URL fetches internal metadata endpoints. Fix: allowlist schemes and hosts, block private ranges, set timeouts.
- **Predictable randomness for tokens.** `scala.util.Random` is a seeded PRNG. Fix: `java.security.SecureRandom`.
- **Default or committed Play secrets.** `play.http.secret.key` from dev config, or `application.secret` in the repo, forges session cookies and signed tokens. Fix: inject from the environment or a secrets manager per environment, and fail startup when absent.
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
13. `scalaVersion`, `crossScalaVersions` and the sbt version in `project/build.properties` are consistent, and CI runs the matrix if the project publishes a library.

## Primary sources and version checks

These are primary documentation and release-listing entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag or security behaviour, check the exact `scalaVersion`, sbt version and JDK the target project uses, and record them in the review. If an official source moves, locate its current canonical replacement rather than substituting a third-party summary.

- [Scala documentation](https://docs.scala-lang.org/)
- [Scala 3 language reference](https://docs.scala-lang.org/scala3/reference/)
- [All Scala releases, with dates](https://www.scala-lang.org/download/all.html)
- [Scala 3 compatibility and migration guide](https://docs.scala-lang.org/scala3/guides/migration/compatibility-intro.html)
- [sbt 1.x documentation](https://www.scala-sbt.org/1.x/docs/)
- [scalafmt configuration reference](https://scalameta.org/scalafmt/docs/configuration.html)
