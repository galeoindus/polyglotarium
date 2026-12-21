# Scala

## Snapshot
Statically typed on the JVM, functional-first with OO support, immutability by default, pattern matching, implicits/givens for type classes, lazy evaluation. Scala 2 vs Scala 3 differ meaningfully (implicits vs `given`/`using`, `enum`, indentation syntax) — check the `scalaVersion` before writing code.

## Layout and commands
```
build.sbt                   build (sbt)
project/plugins.sbt
src/main/scala/...          code
src/test/scala/...          tests (ScalaTest / MUnit / Specs2)
```
```bash
sbt compile
sbt test
sbt "testOnly com.acme.MySpec"
sbt run
sbt scalafmtAll
sbt "scalafix All"
sbt dependencyTree
sbt dependencyCheck          # OWASP
```

## Idioms that matter
- `val` over `var`; immutable collections (`List`, `Vector`, `Map`) over mutable ones.
- `case class` for data; `sealed trait`/`enum` + exhaustive `match` for state.
- `Option` instead of null; `Either[Error, A]` for expected failures; `Try` at Java interop boundaries. Never `.get` on an `Option`.
- For-comprehensions for chained `flatMap`/`map` — readable, but each step is a closure; a hot loop may want a `while`.
- Pattern matching over `isInstanceOf`+cast.
- `Future` needs an implicit `ExecutionContext`; blocking inside it starves the pool. Prefer a dedicated blocking pool or a modern effect system if the project has one.
- Implicits/givens: keep them near the type, never global magic. In Scala 3, `given`/`using`.
- `lazy val` for expensive initialisation — but beware initialisation order and thread-safety expectations.
- Type classes for ad-hoc polymorphism; avoid inheritance hierarchies for behaviour.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `Option.get` / `head` on empty | `NoSuchElementException` | `getOrElse`, `fold`, `headOption`, pattern match |
| `null` from Java interop | NPE | wrap in `Option(javaCall())` |
| Non-exhaustive match | `MatchError` at runtime | sealed + compiler warning as error |
| Blocking in the default EC | thread starvation | `blocking { }` or a separate pool |
| `Future` failure swallowed | silent wrong result | `.recover`, log the failure |
| `var` shared across threads | race | immutable + `Atomic`/`Ref`/`synchronized` |
| Implicit resolution surprise | wrong instance chosen | explicit `using`, narrow the scope |
| `==` on `Array` | reference equality | `sameElements`, or use a `Vector`/`List` |
| Float money | rounding | `BigDecimal` |
| Lazy val deadlock | hang on first access | avoid cycles in lazy init |
| `map` over a huge collection | memory blowup | `iterator`/`view` for lazy chains |
| `toList` on a large result | OOM | stream or paginate |

## Debugging
`sbt -debug`, IDE debugger (IntelliJ/Metals) with breakpoints in lambdas. Stack traces are long because of the JVM + closures: read the first frame in your package. `MatchError: <value> (of class ...)` names the unmatched value — the fix is usually a missing case. For a hang, `jstack` and look for `Future`/`Await` frames. `Await.result(f, 5.seconds)` in a test is a legitimate way to find which future never completes.

## Error decoder
`NoSuchElementException: None.get` → an `Option` that was empty. `MatchError` → non-exhaustive match. `java.lang.NullPointerException` → usually Java interop. `Implicit not found` → a missing `given`/import. `sbt: not a valid command` → wrong sbt version for the build. Full table: `../core/error-message-decoder.md`.

## Performance
JVM warm-up applies; use JMH. Wins: avoid boxing (`@specialized` or primitive arrays), `Vector` for random access, `Array`/`ArrayBuffer` for hot numeric loops, `iterator` to avoid intermediate collections, `view` for chained lazy transforms, avoid `groupBy` on huge data (stream it), tune the JVM and the EC pool for the workload. Effect systems (Cats Effect, ZIO) add structure, not free speed.

## Review checklist
1. No `.get`, `head`, `reduce` on possibly-empty collections.
2. Sealed hierarchies matched exhaustively; compiler warnings as errors.
3. Futures have an `ExecutionContext` that is appropriate, and failures are handled.
4. Immutability by default; no shared `var` without synchronisation.
5. Money in `BigDecimal`; time in `java.time` with an explicit zone.
6. Implicits/givens are scoped and discoverable.
7. `scalafmt`/`scalafix` clean; `dependencyCheck` clean.
8. Tests cover the `Left`/`Failure` branches.
