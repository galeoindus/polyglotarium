# Scala

**एक नज़र में (हिंदी):** JVM पर functional + object-oriented का मेल। बड़े डेटा (Spark) और high-throughput बैकएंड की भाषा।

| | |
|---|---|
| पहला रिलीज़ | 2003 (design 2001) — Martin Odersky, EPFL |
| Paradigm | Hybrid: functional and object-oriented, with a very strong type system |
| Typing | Static, strong, with inference, implicits/givens and pattern matching |
| Memory | JVM garbage collection |
| File extension | `.scala, .sc, .sbt` |
| Current version | Scala 3.x (2025–26) |
| TIOBE, Dec 2026 | 37 (0.32%) |

## 1. What it is and where it is used

Scala fuses functional programming with the JVM: immutable data, pattern matching, algebraic data types and a type system that can encode business rules. It is the language of Apache Spark and much large-scale data engineering.

**Used for:** big-data pipelines (Spark, Flink), high-throughput backends (Akka/Pekko, http4s), streaming, financial systems, DSLs.

## 2. Syntax foundations

```scala
case class Order(id: String, amount: BigDecimal, status: String)

object Billing:
  private val Gst = BigDecimal("0.18")

  def total(orders: List[Order]): Either[String, BigDecimal] =
    if orders.isEmpty then Left("no orders")
    else
      val sum = orders.filter(_.status != "cancelled").map(_.amount).sum
      Right(sum * (1 + Gst))

@main def run(): Unit =
  val orders = List(Order("A1", 1000, "paid"), Order("A2", 500, "cancelled"))
  println(Billing.total(orders))
```

`case class` gives immutability, equality and pattern matching for free. `val` is immutable. Scala 3 uses significant indentation, `given`/`using` for type classes, and `enum` for sum types.

## 3. Syntax highlighting — this language's tokens

How Scala source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Scala | Colour |
|---|---|---|
| Keyword | `case class, object, def, val` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, match, then` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `=>` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Type parameters (`[A]`) and `=>` lambdas are the tokens that make Scala look unfamiliar; most themes colour types and operators distinctly.

## 4. Strengths

- Powerful type system catches business-rule errors at compile time.
- Immutable-by-default with excellent collection libraries.
- Runs on the JVM with full Java interop and mature concurrency tooling.
- Pattern matching and ADTs make complex logic readable.
- The standard choice for Spark data engineering.

## 5. Weaknesses and traps

- Complex: many ways to express the same thing.
- Slow compile times, especially with heavy implicits.
- Smaller talent pool; harder onboarding than Java.
- Library churn (Scala 2 to 3 migration).
- Type-level programming can become unreadable.

## 6. Common mistakes

- Using `var` and mutable collections by habit.
- Throwing exceptions instead of returning `Either`/`Option`.
- Ignoring implicit/given resolution errors until they cascade.
- Blocking threads inside Akka actors.
- Mixing Spark DataFrame and Dataset APIs without understanding the plan.

## 7. Best practices in 2026

- Model with case classes and sealed traits; make illegal states unrepresentable.
- Keep the effect system consistent (cats-effect or ZIO), not mixed.
- Use sbt with pinned versions and Scala 3 where possible.
- Test with ScalaTest or MUnit; property-test with ScalaCheck.
- Run `scalafmt` and `-Xfatal-warnings` in CI.
- For data work, prefer Spark SQL with typed boundaries.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Build | sbt, Mill |
| Effects | cats-effect, ZIO |
| HTTP | http4s, Tapir, Play |
| Data | Apache Spark, Flink |
| Testing | ScalaTest, MUnit, ScalaCheck |
| Format / lint | scalafmt, scalafix, WartRemover |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Scala idiom: immutable data, pattern matching and typed errors | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you need JVM-scale data processing, streaming, or a strongly typed functional backend.
- **Avoid when:** small teams without FP experience, or simple CRUD services where Java or Kotlin is cheaper.
- **Compared with:** more expressive and stricter than Java; harder than Kotlin; less mainstream than either but stronger for data engineering.
