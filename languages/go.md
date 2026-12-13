# Go

**एक नज़र में (हिंदी):** सादगी और स्पीड — गूगल ने क्लाउड सर्विस के लिए बनाई। एक ही बाइनरी, तेज़ बिल्ड, आसान concurrency।

| | |
|---|---|
| पहला रिलीज़ | 2009 (design 2007) — Robert Griesemer, Rob Pike, Ken Thompson — Google |
| Paradigm | Procedural, concurrent (CSP), with interfaces instead of inheritance |
| Typing | Static, strong, structural interfaces; no generics until 1.18 |
| Memory | Garbage collected (low-latency concurrent collector) |
| File extension | `.go` |
| Current version | Go 1.25–1.26 (2025–26) |
| TIOBE, Dec 2026 | 13 (1.40%) |

## 1. What it is and where it is used

Go is a small, opinionated language built for large codebases and networked services: fast compilation, static binaries, built-in concurrency with goroutines and channels, and one official formatting style. It deliberately omits inheritance, exceptions and generics-heavy abstraction.

**Used for:** cloud services and APIs, DevOps tooling (Docker, Kubernetes, Terraform, Prometheus), CLIs, proxies and gateways, blockchain nodes, network servers.

## 2. Syntax foundations

```go
package main

import (
	"errors"
	"fmt"
)

type Order struct {
	ID     string
	Amount float64
	Status string
}

const GST = 0.18

func Total(orders []Order) (float64, error) {
	if len(orders) == 0 {
		return 0, errors.New("no orders")
	}
	var sum float64
	for _, o := range orders {
		if o.Status == "cancelled" {
			continue
		}
		sum += o.Amount
	}
	return sum * (1 + GST), nil
}

func main() {
	orders := []Order{{"A1", 1000, "paid"}, {"A2", 500, "cancelled"}}
	total, err := Total(orders)
	if err != nil {
		fmt.Println("error:", err)
		return
	}
	fmt.Printf("Total: %.2f\n", total)
}
```

Tabs, not spaces; the formatter decides. Errors are values returned and checked, not thrown. `go func()` starts a goroutine; channels pass data between them. Interfaces are satisfied implicitly — no `implements` keyword.

## 3. Syntax highlighting — this language's tokens

How Go source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Go | Colour |
|---|---|---|
| Keyword | `package, func, type, struct` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, for, defer` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `Total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `:=` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: `defer`, `go` and `chan` are keywords and get keyword colour. Struct tags inside backticks are strings. The `:=` short declaration is the token to look for when tracing where a variable is created.

## 4. Strengths

- Extremely fast builds and a single static binary — trivial deployment.
- Goroutines and channels make concurrent servers straightforward.
- Small language: a new team member is productive in days.
- Excellent standard library for HTTP, JSON, crypto and testing.
- Predictable performance and low memory use.

## 5. Weaknesses and traps

- Verbose error handling (`if err != nil` everywhere).
- Limited type-system expressiveness — no sum types, no pattern matching, modest generics.
- GC pauses matter for hard real-time work.
- Dependency management is fine but the ecosystem is thinner than npm or Maven.
- Easy to leak goroutines or forget to close bodies.

## 6. Common mistakes

- Ignoring `context` cancellation in HTTP handlers and database calls.
- Loop-variable capture bugs in goroutines (fixed in Go 1.22+, still common in old code).
- Forgetting `defer resp.Body.Close()`.
- Launching unbounded goroutines under load.
- Treating `nil` interface values as nil when they wrap a typed nil.

## 7. Best practices in 2026

- Run `gofmt`, `go vet` and `staticcheck` in CI; keep the code boring.
- Pass `context.Context` as the first argument of anything that does I/O.
- Return errors with `%w` wrapping and check with `errors.Is`/`errors.As`.
- Bound concurrency with a semaphore or worker pool; set timeouts everywhere.
- Use table-driven tests and `go test -race`.
- Keep packages small and named for what they provide.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Tooling | go build, go test, gofmt, go vet, staticcheck |
| Web | net/http, Gin, Echo, Chi, Fiber |
| RPC | gRPC, Connect |
| Database | database/sql, sqlc, pgx, GORM |
| Observability | OpenTelemetry, Prometheus client |
| Infra | Docker, Kubernetes, Terraform (all written in Go) |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Go idiom: errors as values, implicit interfaces, goroutines and channels | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you build APIs, CLIs, network services or infrastructure, and want simple code that deploys as one binary.
- **Avoid when:** data science, GUI apps, complex domain modelling where sum types and rich generics help, or hard real-time code.
- **Compared with:** simpler than Java or C++, safer than C, less expressive than Rust but much faster to learn and compile.
