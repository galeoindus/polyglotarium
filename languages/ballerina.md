# Ballerina

**एक नज़र में (हिंदी):** क्लाउड integration की भाषा — API, gRPC, Kafka और डेटा को एक भाषा में जोड़ने के लिए बनी।

| | |
|---|---|
| पहला रिलीज़ | 2017 (1.0 in 2019) — WSO2 |
| Paradigm | Concurrent, integration-oriented, with a sequence-diagram view |
| Typing | Static, strong, structural with JSON/XML native types |
| File extension | `.bal` |

## 1. What it is

Ballerina is designed for integration work: network clients, services and data types are first-class, and code can be viewed as a sequence diagram. It targets the space usually filled by ESBs and low-code connectors.

**Used for:** API gateways and integration services, ETL between SaaS systems, gRPC and GraphQL services, event-driven pipelines.

## 2. Syntax at a glance

```ballerina
import ballerina/io;

const decimal GST = 0.18;

public function main() {
    decimal[] amounts = [1000, 500];
    decimal total = 0;
    foreach decimal a in amounts {
        total += a;
    }
    io:println("Total: ", total * (1 + GST));
}
```

Types like `json`, `xml` and `record` are built in. Services are declared with `service /path on new http:Listener(8080)`. Workers give concurrency.

## 3. Token colours

| Token | Example in Ballerina | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `import, public, function, const` | #569CD6 blue / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `println` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `decimal` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Network-aware types and built-in integration connectors; sequence diagrams from code.

**Weak at:** Very small community; commercial backing shapes the roadmap; niche hiring.

## 5. Use it when

- **Use it when:** the core problem is connecting many systems and APIs.
- **Avoid when:** general application development or teams needing a large ecosystem.

## 6. Ecosystem

Tools: Ballerina CLI, VS Code extension, Ballerina Central (packages).

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
