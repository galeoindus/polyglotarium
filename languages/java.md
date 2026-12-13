# Java

**एक नज़र में (हिंदी):** एंटरप्राइज़ की भाषा — JVM पर चलती है, एक बार लिखो कहीं चलाओ। 2026 में भी बैंकों, बीमा और बड़े बैकएंड का दिल।

| | |
|---|---|
| पहला रिलीज़ | 1995 (Sun Microsystems) — James Gosling and team, Sun Microsystems |
| Paradigm | Object-oriented (class-based), with functional features since Java 8 |
| Typing | Static, nominal, strong |
| Memory | Garbage collected (multiple collectors: G1, ZGC, Shenandoah) |
| File extension | `.java (compiled to .class bytecode, packaged as .jar)` |
| Current version | Java 25 LTS (2025); new release every six months |
| TIOBE, Dec 2026 | 3 (9.39%) |

## 1. What it is and where it is used

Java is a statically typed, class-based language that runs on the JVM. Its promise is portability and long-term stability: the same bytecode runs on any platform, and twenty-year-old code still compiles. It is verbose on purpose and extremely well tooled.

**Used for:** enterprise backends (Spring Boot), Android (legacy), big-data platforms (Hadoop, Spark, Kafka), financial systems, search (Elasticsearch), trading platforms.

## 2. Syntax foundations

```java
import java.util.List;

public record Order(String id, double amount, String status) {}

public class Billing {
    private static final double GST = 0.18;

    public static double total(List<Order> orders) {
        return orders.stream()
                .filter(o -> !o.status().equals("cancelled"))
                .mapToDouble(Order::amount)
                .sum() * (1 + GST);
    }

    public static void main(String[] args) {
        var orders = List.of(
                new Order("A1", 1000, "paid"),
                new Order("A2", 500, "cancelled"));
        System.out.printf("Total: %.2f%n", total(orders));
    }
}
```

Everything lives in a class. `record` (Java 16+) removes boilerplate for data carriers; `var` gives local type inference; streams replace most loops; `Optional` replaces null returns in new code.

## 3. Syntax highlighting — this language's tokens

How Java source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Java | Colour |
|---|---|---|
| Keyword | `public, class, record, import` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, throw` | #C586C0 mauve / #C678DD purple |
| String | `"paid"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Billing` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `orders` | #9CDCFE light blue / #E06C75 red |
| Operator | `->` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Annotations (`@Override`) get a decorator colour; `record`, `var` and `sealed` are contextual keywords and some older themes miss them.

## 4. Strengths

- Enormous, stable ecosystem and a twenty-year hiring pool.
- JVM performance is excellent after warm-up, with world-class GC options.
- Strong tooling: IntelliJ, debuggers, profilers, build systems.
- Backwards compatibility is a genuine engineering commitment.
- Virtual threads (Java 21+) make high-concurrency servers much simpler.

## 5. Weaknesses and traps

- Verbose: a lot of ceremony for small programs.
- Slower start-up and higher memory than Go or Rust.
- Checked exceptions and old libraries make APIs awkward.
- Language evolution is deliberately slow.
- Framework gravity: Spring is powerful and easy to over-configure.

## 6. Common mistakes

- Ignoring `equals`/`hashCode` contracts when using objects as map keys.
- String concatenation in loops instead of `StringBuilder`.
- Catching `Exception` and swallowing it.
- Using raw types instead of generics.
- Assuming `==` compares strings by value.

## 7. Best practices in 2026

- Use records for data, sealed interfaces for closed hierarchies, and pattern matching for switches.
- Prefer immutable objects and `final` fields.
- Use virtual threads for I/O-bound concurrency; keep pools for CPU work.
- Build with Maven or Gradle, and pin the JDK version in CI.
- Add JUnit 5, AssertJ and Testcontainers for real integration tests.
- Keep dependencies current — most Java security incidents are old library versions.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Build | Maven, Gradle |
| Framework | Spring Boot, Quarkus, Micronaut, Jakarta EE |
| Testing | JUnit 5, AssertJ, Testcontainers, Mockito |
| Runtime | OpenJDK (Temurin), GraalVM |
| Observability | Micrometer, OpenTelemetry |
| Lint | Checkstyle, SpotBugs, Error Prone |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Java idiom: records, streams, Optional and the JVM's memory model | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you need a long-lived enterprise system, a large team, mature libraries, or JVM-scale throughput.
- **Avoid when:** tiny scripts, CLI tools, or latency-critical services where start-up time matters and Go would be simpler.
- **Compared with:** more verbose than Kotlin or C#; faster and more mature than Python at scale; less modern than Go but with a far larger library base.
