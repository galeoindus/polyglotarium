# Go

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Compiled, statically typed; nominal structs, structural interfaces, embedding instead of inheritance; generics since 1.18, generic methods since 1.27 |
| Runtime or VM | No VM: one static native binary plus a runtime (goroutine scheduler, concurrent GC, stack growth). Green Tea GC is the default since 1.26 |
| Package and build tool | Go modules (`go.mod`/`go.sum`) driven by the `go` command; no separate build system needed |
| Test runner | `go test`: tests, benchmarks, fuzzing, `-race`, coverage, `-shuffle` |
| Linter | `go vet` built in; staticcheck or golangci-lint in CI; `govulncheck` for known CVEs |
| Formatter | `gofmt` (also `go fmt`); goimports or gofumpt for import grouping and stricter style |
| Debugger | Delve: `dlv debug`, `dlv test`, `dlv attach`, `dlv exec` |
| Profiler | `go tool pprof` (cpu, heap, block, mutex, goroutineleak) and `go tool trace` |
| Release cadence | Every six months, February and August (1.26 in February 2026, 1.27 in August 2026); the two most recent majors are supported with security fixes |
| Where it is used | Network services and gRPC/HTTP backends, CLIs, and most of the cloud-native infrastructure layer — Docker, Kubernetes, Terraform, Prometheus, etcd |
| Module path convention | A repo path (`example.com/myapp`), never a local directory name; it is the import prefix, not a location |
| Binary story | `CGO_ENABLED=0 go build` gives a static binary with no runtime dependency; cross-compilation is a `GOOS`/`GOARCH` pair |

## Snapshot

Go is a statically typed, garbage-collected, compiled language with a deliberately small feature set: no exceptions, no inheritance, no operator overloading, no macros. Interfaces are satisfied implicitly — a type declares nothing to implement an interface; the consumer defines the interface it needs and any type with those methods fits.

Memory is managed by a concurrent mark-and-sweep collector, with the Green Tea collector the default since Go 1.26: it scans whole pages rather than chasing individual objects, which the release notes put at a 10-40% reduction in GC overhead for allocation-heavy programs. Value semantics dominate: structs and arrays are copied on assignment, while slices, maps and channels are small descriptors pointing at shared backing storage.

Concurrency is CSP-flavoured. Goroutines are growable stacks multiplexed by the runtime scheduler onto OS threads; channels carry values between them, and `sync` covers shared state. `go build` produces one statically linked binary, cross-compilation is a `GOOS`/`GOARCH` pair, and `go test` is the only test tool you need.

## History and versions

- 2009: announced at Google. 2012: Go 1.0, with the compatibility promise that still holds — almost all programs continue to compile and run as before.
- 2015-2017: `internal/` and vendoring, then modules (`go.mod`) arrive in 1.11, retiring `GOPATH`.
- 2020-2021: `errors.Is`/`As`/`%w` (1.13), `embed` (1.16), fuzzing (1.18), generics (1.18), `slices`/`maps`/`cmp` and the `min`/`max` builtins (1.21).
- 2022-2023: loop variables become per-iteration (1.22), `ServeMux` gains method-and-path patterns (1.22).
- 2024-2025: `go get -tool` and `go tool` for tool dependencies, `b.Loop()` in benchmarks, `os.Root` (1.24); `GOMAXPROCS` becomes cgroup-aware (1.25); Green Tea GC available as `GOEXPERIMENT=greenteagc` (1.25).
- 2026: Go 1.26 (February) makes Green Tea the default and cuts baseline cgo call overhead by about 30%. Go 1.27 (August) adds generic methods, `encoding/json/v2` with `encoding/json/jsontext`, `crypto/mldsa` (FIPS 204), a `uuid` package, size-specialised allocation for small objects, the `goroutineleak` profile as generally available, and a `stdversion` vet check that `go test` now runs by default. Go 1.27 requires macOS 13 or later.

Practical consequence of the cadence: the `go` directive in `go.mod` is a language-and-semantics switch, not a formality. `GODEBUG` defaults are pinned to the version in that directive, which is why a module that upgrades the directive can change runtime behaviour without a code change.

## Language tour

Declarations read left to right, and types come after names. There are no default arguments, no overloading, and no implicit conversions — an `int` is not an `int64`.

```go
package main

import "fmt"

type Account struct {
	ID      string
	Balance int64 // paise
}

func (a *Account) Deposit(paise int64) error {
	if paise <= 0 {
		return fmt.Errorf("deposit must be positive, got %d", paise)
	}
	a.Balance += paise
	return nil
}

func main() {
	a := &Account{ID: "acct_1"}
	if err := a.Deposit(500_00); err != nil {
		fmt.Println("failed:", err)
		return
	}
	fmt.Println(a.Balance)
}
```

Interfaces are structural and small. `io.Reader` is one method; anything with `Read([]byte) (int, error)` satisfies it, including types written years earlier in another module.

```go
type Store interface {
	Get(ctx context.Context, id string) (Account, error)
}
```

Slices are a pointer, a length and a capacity. `append` may reallocate, so the result must be assigned back; passing a slice to a function passes the header, not the array.

```go
xs := make([]int, 0, 8) // length 0, capacity 8: no reallocation for the first 8
xs = append(xs, 1)
sub := xs[1:3] // shares the backing array with xs
```

Errors are values, returned last, and checked immediately. There is no `try`, no `?`, and no automatic propagation.

```go
f, err := os.Open(path)
if err != nil {
	return fmt.Errorf("open %s: %w", path, err)
}
defer f.Close()
```

Maps are reference types with a zero value of `nil`; reading from a `nil` map is fine, writing panics. Channels are first-class values with a direction in the type (`chan<- T`, `<-chan T`), and `select` chooses among ready cases.

## Project structure

```text
go.mod                          module path, go directive, requirements, tool deps
go.sum                          checksums of every module in the build graph (commit it)
cmd/<app>/main.go               one directory per binary; main() only parses flags and wires
internal/<pkg>/                 importable only inside this module (compiler-enforced)
internal/<pkg>/<file>.go        one package per directory, files split by topic
pkg/<pkg>/                      optional: API you promise to other modules
<domain>/<pkg>/*_test.go        tests live next to the code they test
<domain>/<pkg>/testdata/        fixtures; the go tool ignores this directory
<domain>/<pkg>/export_test.go   test-only exported helpers (compiled only for tests)
api/, migrations/, web/         non-Go assets, kept outside package directories
Makefile or Taskfile           thin wrapper over go commands, nothing clever
```

A minimal `go.mod` after `go mod init example.com/myapp` and two `go get`s:

```text
module example.com/myapp

go 1.27

require (
	github.com/redis/go-redis/v9 v9.7.0
	golang.org/x/sync v0.10.0
)

tool golang.org/x/tools/cmd/stringer
```

`go.sum` holds hashes for every module in the build graph, including transitive ones; it is committed and never edited by hand. `go mod tidy` adds what is missing, removes what is unused, and rewrites both files — run it before every commit that touches imports.

Beginners put `main.go` at the repo root and grow one `package main` holding everything; that blocks `internal/` and makes tests import the binary. The second mistake is `pkg/` for code that is actually private, or `utils/` as a package name, which becomes an import-cycle magnet. The third is a `tests/` directory: Go tests must sit in the package directory to reach unexported identifiers.

## Toolchain

```bash
  # create a project
mkdir -p myapp/cmd/myapp && cd myapp
go mod init example.com/myapp

  # dependencies
go get github.com/redis/go-redis/v9@latest
go get -tool golang.org/x/tools/cmd/stringer   # tool dependency recorded in go.mod (1.24+)
go tool stringer ./...                          # run a tool dependency by name
go mod tidy      # add missing, drop unused, refresh go.sum
go mod verify
go mod vendor    # optional: copy deps into vendor/ for hermetic builds

  # build and run
go build ./...
go build -trimpath -ldflags="-s -w -X main.version=$(git describe --tags)" -o bin/app ./cmd/myapp
GOOS=linux GOARCH=arm64 CGO_ENABLED=0 go build -o bin/app-arm64 ./cmd/myapp
go run ./cmd/myapp -config ./config.yaml
go install ./cmd/myapp                          # into GOBIN / GOPATH/bin

  # test
go test ./...
go test -race -shuffle=on -count=1 ./...
go test -run 'TestParse/empty_input' -v ./internal/parse
go test -bench=. -benchmem -count=10 ./internal/parse
go test -fuzz=FuzzParse -fuzztime=60s ./internal/parse
go test -coverprofile=cover.out ./... && go tool cover -func=cover.out
go test -timeout 90s ./...                      # default is 10m per package

  # format, lint, type-check
gofmt -l .        # list files that need formatting
gofmt -w .
go vet ./...
staticcheck ./...
golangci-lint run ./...
govulncheck ./...
go build ./...    # the compiler is the type checker; there is no separate pass
gopls check ./internal/parse/*.go

  # package and ship
go build -o dist/app ./cmd/myapp && tar -czf dist/app.tgz dist/app
go version -m dist/app            # module versions baked into the binary

  # debug and profile
dlv debug ./cmd/myapp -- -config ./config.yaml
dlv test ./internal/parse
GOTRACEBACK=all go test -run TestCheckout ./...
go test -cpuprofile cpu.out -memprofile mem.out -bench=. ./internal/parse
go tool pprof -http=:8080 cpu.out
go tool trace trace.out
go build -gcflags='-m' ./...      # escape analysis: what moves to the heap
GODEBUG=gctrace=1 ./bin/app
```

Three facts about the toolchain that surprise people. `go test` caches successful results keyed on the test binary, its inputs and the environment — `-count=1` is how you force a real run. `go vet` runs a subset of its checks automatically inside `go test`, so a test run that passes has already been vetted; as of 1.27 that subset includes `stdversion`, which flags standard-library symbols newer than the `go` directive. And `go build` caches aggressively in `GOCACHE`, so a build that "did nothing" is a cache hit, not a broken build — `go clean -cache` is the sledgehammer, not the first move.

## Idioms that matter

- Wrap every error with context: `return fmt.Errorf("loading config: %w", err)`, then match with `errors.Is`/`errors.As`. Wrapping with `%v` breaks the chain and the caller can no longer classify the failure.
- Return early and keep the happy path at one indentation level. Go's error-per-call style makes deep nesting unreadable fast.
- Accept interfaces, return concrete types; declare the interface in the package that consumes it, with one to three methods. Big interfaces defined next to their implementation cannot be faked in tests.
- Take `ctx context.Context` as the first parameter of anything that does I/O, and `defer cancel()` immediately. A context that is created but never cancelled leaks a timer and its goroutine.
- Every goroutine needs an owner and a stop path: `errgroup.Group`, a `sync.WaitGroup` plus a closed channel, or a documented lifetime. "Fire and forget" is a leak with a delay fuse.
- Use channels to transfer ownership, mutexes to protect state. A struct field guarded by a channel is a mutex written the hard way, and it is slower and harder to reason about.
- `defer` the cleanup on the line after you acquire the resource, not at the end of the function. That is what makes the code survive an early return added six months later.
- Zero values are designed to be useful: a `sync.Mutex`, a `bytes.Buffer`, a `nil` slice you can `append` to, all work without a constructor. Design your own types so the zero value is valid, and avoid `New()` when you can.
- Never keep a small sub-slice of a large slice: the backing array stays alive. Copy with `slices.Clone(s)` when you only need a fragment.
- Preallocate when the size is known: `make([]T, 0, n)`, `make(map[K]V, n)`. Growth is amortised, but the copies and GC pressure are real in hot paths.
- Write table-driven tests with `t.Run` subtests and `t.Parallel()` where safe, and include the error branch. A test file that only covers success documents the happy path; it does not test.
- Prefer `slices`, `maps` and `cmp` over hand-rolled loops; they are generic, tested, and inline better than most copies.

## Generics and error handling, honestly

Generics arrived in 1.18 and are deliberately limited. Type parameters work on functions, types and (since 1.27) methods; constraints are interfaces, with `~T` for "underlying type" and unions for sets of types. What you do not get: specialisation per instantiation (the compiler stencils by GC shape, so `Sum[int]` and `Sum[int64]` may share code and box), operator overloading, or generic methods on interfaces.

```go
package agg

import (
	"cmp"
	"slices"
)

// ~int | ~int64 | ~float64 admits every type whose underlying type is one of these.
type Number interface {
	~int | ~int64 | ~float64
}

func Sum[T Number](xs []T) T {
	var total T
	for _, x := range xs {
		total += x
	}
	return total
}

func TopN[T cmp.Ordered](xs []T, n int) []T {
	out := slices.Clone(xs)
	slices.Sort(out)
	if n > len(out) {
		n = len(out)
	}
	return out[len(out)-n:]
}
```

The honest limits: a generic function cannot do anything the constraint does not name, so `Sum` above needs the union to have `+` in common; you cannot write a generic method before 1.27; there is no way to express "T has a field `ID`"; and generics over interface constraints box on every call, which is why hot paths still use concrete types. Reach for generics when the algorithm is identical and the type is incidental — `slices`, `maps`, a typed cache. Do not reach for them to build a mini-framework.

Error handling is the other place where Go is opinionated and limited. There is no sum type, so an error is an interface with one method, and "which error is this" is answered by `errors.Is` (sentinel or wrapped value), `errors.As` (typed error), or nothing at all.

```go
var ErrNotFound = errors.New("not found")

type ValidationError struct {
	Field string
	Msg   string
}

func (e *ValidationError) Error() string { return e.Field + ": " + e.Msg }

func Lookup(ctx context.Context, store Store, id string) (Account, error) {
	acct, err := store.Get(ctx, id)
	if errors.Is(err, sql.ErrNoRows) {
		return Account{}, fmt.Errorf("lookup %q: %w", id, ErrNotFound)
	}
	if err != nil {
		return Account{}, fmt.Errorf("lookup %q: %w", id, err)
	}
	return acct, nil
}

// caller
acct, err := Lookup(ctx, store, id)
switch {
case errors.Is(err, ErrNotFound):
	http.Error(w, "not found", http.StatusNotFound)
	return
case err != nil:
	var verr *ValidationError
	if errors.As(err, &verr) {
		http.Error(w, verr.Field+" is invalid", http.StatusBadRequest)
		return
	}
	http.Error(w, "internal error", http.StatusInternalServerError)
	return
}
```

What the model does not give you: no stack traces (a wrapped error carries a message, not a call site — add `runtime/debug.Stack()` at the boundary if you need one), no `%w` more than once per `Errorf` (use `errors.Join` for several), no compiler check that you handled something, and no way to make an error un-ignorable. The compensations are convention and tooling: error strings are lowercase with no trailing punctuation (staticcheck ST1005), `errcheck`/golangci-lint catch `_ = err`, and `%w` at exactly one level per hop keeps the chain readable. `panic` is for programmer error and impossible states only; recovering from a panic to convert it into an error is a web-framework concern, not an application one.

## Concurrency in practice

The scheduler is not the hard part; ownership is. Every goroutine is a resource with a lifetime, and the runtime will not tell you when one has outlived its purpose. Three rules cover most of it: a goroutine never outlives the context that created it, a channel has exactly one owner who closes it, and no unbounded fan-out over a slice whose length came off the wire.

The bounded fan-out below is the shape to copy. `errgroup.WithContext` cancels the siblings on the first error, `SetLimit` caps concurrency without a hand-rolled semaphore, and the error you return is the first one, already wrapped with the id that failed.

```go
func FetchAll(ctx context.Context, ids []string, fetch func(context.Context, string) (Item, error)) ([]Item, error) {
    g, ctx := errgroup.WithContext(ctx)
    g.SetLimit(8) // at most 8 in flight; the rest block inside Go()

    out := make([]Item, len(ids))
    for i, id := range ids {
        g.Go(func() error {
            item, err := fetch(ctx, id) // per-iteration i and id are safe on Go 1.22+
            if err != nil {
                return fmt.Errorf("fetch %s: %w", id, err)
            }
            out[i] = item // distinct indices, so no lock is needed
            return nil
        })
    }
    if err := g.Wait(); err != nil {
        return nil, err
    }
    return out, nil
}
```

Writing to distinct indices of a preallocated slice from several goroutines is safe; appending to a shared slice is not, and `append` returning a new header per goroutine means you silently lose all but the last write.

A pipeline with cancellation is the other shape worth memorising. Stages are functions from `<-chan T` to `<-chan T`, each owns its output channel, and each closes it on exit. The consumer cancels by cancelling the context, not by closing an input channel — closing a channel that a producer might still write to is the classic send-on-closed-channel panic.

```go
func gen(ctx context.Context, xs ...int) <-chan int {
    out := make(chan int)
    go func() {
        defer close(out)
        for _, x := range xs {
            select {
            case out <- x:
            case <-ctx.Done():
                return
            }
        }
    }()
    return out
}

func square(ctx context.Context, in <-chan int) <-chan int {
    out := make(chan int)
    go func() {
        defer close(out)
        for v := range in {
            select {
            case out <- v * v:
            case <-ctx.Done():
                return
            }
        }
    }()
    return out
}
```

Every `select` in a pipeline needs the `<-ctx.Done()` case. A send-only `select` with a single case is a blocking send with extra syntax, and it is how pipelines wedge when a downstream stage exits early.

| Need | Use | The trap |
|---|---|---|
| Mutual exclusion | `sync.Mutex` with the release deferred | Copying a struct that contains a mutex (an embedded `sync.Mutex` and a value receiver) |
| A counter | `atomic.Int64` | Plain `int64` increments compile and lose updates; 64-bit atomics need 8-byte alignment on 32-bit ARM |
| Wait for N tasks | `sync.WaitGroup` | Calling `Add` inside the goroutine instead of before it, so `Wait` can return early |
| One-time setup | `sync.OnceValue` (1.21+) | `init()` with I/O: it runs on import, including under `go test` |
| Bounded concurrency | `errgroup.SetLimit`, or a buffered channel of capacity N | An unbuffered "semaphore" that leaks a token on the error path |
| Collapse duplicate calls | `golang.org/x/sync/singleflight` | Unbounded key growth when the keys are user-supplied |
| Periodic work | `time.Ticker` with `defer t.Stop()` | A ticker created per request and never stopped — it keeps firing into a dead goroutine |
| Rate limiting | `golang.org/x/time/rate.Limiter` | `time.Sleep` in the handler, which blocks a goroutine instead of queueing |
| Deadline | `context.WithTimeout` around the whole fan-out | A fresh `WithTimeout` per sub-call, so the total is N times the budget |

Backpressure is the part people skip. An unbuffered channel is the strongest signal: the producer cannot run ahead of the consumer. A buffered channel of size N is a queue, and a queue with no cap is a memory leak with a schedule. When a handler fans out to a database, the right limit is `db.SetMaxOpenConns`-shaped — a number you chose deliberately and can defend, not `len(items)`.

The three leaks worth memorising, because they account for most production incidents in Go services:

1. **Goroutine blocked on a send nobody will receive.** The receiver exited on an error or a timeout. Fix: every send in a `select` with `<-ctx.Done()`.
2. **Goroutine blocked on a channel nobody closes.** A `for range ch` waiting on a producer that returned early. Fix: `defer close(out)` as the first statement after `make`.
3. **Goroutine parked on a ticker or timer that was never stopped.** `time.After` in a loop allocates a timer per iteration that lives until it fires; use a `Ticker` or a reusable `Timer`.

`go tool pprof -http=:8080 http://localhost:6060/debug/pprof/goroutine` renders the goroutine profile as a graph grouped by stack, which turns "we have 40,000 goroutines" into "39,000 of them are in `semacquire` under one call site" in one look.

## Common tasks, with code

A complete service: an HTTP handler with a body limit and strict JSON, wrapped in a server with timeouts and graceful shutdown. This is the shape most Go services should start from.

```go
package main

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"log/slog"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"
)

type createReq struct {
	SKU string `json:"sku"`
	Qty int    `json:"qty"`
}

func createHandler(w http.ResponseWriter, r *http.Request) {
	r.Body = http.MaxBytesReader(w, r.Body, 1<<20)

	dec := json.NewDecoder(r.Body)
	dec.DisallowUnknownFields()

	var req createReq
	if err := dec.Decode(&req); err != nil {
		http.Error(w, "bad request", http.StatusBadRequest)
		return
	}
	if req.SKU == "" || req.Qty <= 0 {
		http.Error(w, "sku and qty are required", http.StatusBadRequest)
		return
	}

	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusCreated)
	json.NewEncoder(w).Encode(map[string]any{"sku": req.SKU, "qty": req.Qty})
}

func run() error {
	mux := http.NewServeMux()
	mux.HandleFunc("POST /orders", createHandler)
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(http.StatusOK)
	})

	srv := &http.Server{
		Addr:              ":8080",
		Handler:           mux,
		ReadHeaderTimeout: 5 * time.Second,
		ReadTimeout:       15 * time.Second,
		WriteTimeout:      15 * time.Second,
		IdleTimeout:       60 * time.Second,
	}

	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	errCh := make(chan error, 1)
	go func() { errCh <- srv.ListenAndServe() }()

	select {
	case err := <-errCh:
		if !errors.Is(err, http.ErrServerClosed) {
			return fmt.Errorf("listen: %w", err)
		}
		return nil
	case <-ctx.Done():
	}

	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutdownCtx); err != nil {
		return fmt.Errorf("shutdown: %w", err)
	}
	return nil
}

func main() {
	if err := run(); err != nil {
		slog.Error("fatal", "err", err)
		os.Exit(1)
	}
}
```

Tests, a benchmark and a fuzz target for a pure function — the three things `go test` does that most languages need three tools for:

```go
package agg_test

import (
	"testing"

	"example.com/myapp/internal/agg"
)

func TestSum(t *testing.T) {
	t.Parallel()
	tests := []struct {
		name string
		in   []int
		want int
	}{
		{name: "empty", in: nil, want: 0},
		{name: "single", in: []int{4}, want: 4},
		{name: "negatives", in: []int{-1, 1, 2}, want: 2},
	}
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			t.Parallel()
			if got := agg.Sum(tc.in); got != tc.want {
				t.Fatalf("Sum(%v) = %d, want %d", tc.in, got, tc.want)
			}
		})
	}
}

func FuzzSum(f *testing.F) {
	f.Add(1, 2)
	f.Fuzz(func(t *testing.T, a, b int) {
		if got := agg.Sum([]int{a, b}); got != a+b {
			t.Fatalf("Sum(%d, %d) = %d, want %d", a, b, got, a+b)
		}
	})
}

func BenchmarkSum(b *testing.B) {
	xs := make([]int, 1024)
	b.ReportAllocs()
	for b.Loop() { // Go 1.24+: timing and allocations per iteration, no b.N juggling
		agg.Sum(xs)
	}
}
```

## Testing and CI

`go test` is the runner, and it covers unit tests, benchmarks, fuzz targets and examples. Coverage is per-package, `-race` is a real detector (not a heuristic), and `-shuffle=on` randomises test order to expose shared state.

```bash
go vet ./...
gofmt -l . | tee /tmp/fmt.txt && test ! -s /tmp/fmt.txt
staticcheck ./...
go test -race -shuffle=on -count=1 -coverprofile=cover.out ./...
go tool cover -func=cover.out | tail -1
govulncheck ./...
```

```yaml
name: ci
on:
  push:
    branches: [main]
  pull_request:
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version-file: go.mod
          check-latest: true
      - run: go mod verify
      - run: go vet ./...
      - run: go test -race -shuffle=on -count=1 ./...
      - run: go build -trimpath ./...
```

Two CI details worth the keystrokes. `go-version-file: go.mod` keeps the toolchain in one place, so the workflow cannot drift from the module's `go` directive. And `-count=1` disables the test cache; without it a "passing" job can be replaying a cached result from before the change under test.

## Style and conventions

`gofmt` settles layout, so the conventions that matter are the ones a formatter cannot enforce. The canonical list is the Go team's Code Review Comments document, and almost every long-lived Go codebase converges on it.

- **Names are short in proportion to their scope.** `i`, `n`, `ok`, `err` inside ten lines; `maxRetries`, `requestTimeout` at package level. Single-letter receivers (`func (a *Account)`) — not `self`, not `this`.
- **Initialisms keep their case**: `userID`, `HTTPServer`, `parseURL`, `apiClient` not `apiCLIENT`. The exception is `Id` in generated protobuf code, which you cannot change.
- **No stutter.** `package user` plus `user.Service` reads well; `package user` plus `user.UserService` does not. Same for exported names inside a package: `http.Server` beats `http.HTTPServer`.
- **Package names are lowercase, single words, no underscores, no `util`, `common`, `helpers` or `base`.** A package named `util` is a statement that you have not decided what the code is.
- **Getters drop the `Get`.** `acct.Balance()`, not `acct.GetBalance()`. Setters can keep `Set` because there is no alternative.
- **Error strings are lowercase, unpunctuated, and say what failed, not "error".** `"open config: permission denied"`, never `"Error opening config."`. Wrapped context goes in front, the cause at the end via `%w`.
- **Comments are full sentences starting with the identifier for exported declarations**, because `go doc` renders them verbatim. A package comment goes in `doc.go` or above `package`.
- **Interface names are short and behaviour-shaped**: `Reader`, `Store`, `Clock`, `Notifier`. No `IThing`, no `ThingInterface`.
- **Declare variables as late as possible and with `:=`.** A `var x T` at the top of a long function is a hint that the function is too long.
- **`init()` only for registering into a global registry you do not control** (driver registration, `flag` wiring in a `main` package). Anything with I/O, ordering or failure belongs in an explicit constructor called from `main`.

A well-shaped exported API with its documentation, which is also the file layout most reviewers expect:

```go
// Package invoice prices orders and renders tax invoices.
//
// A Client is safe for concurrent use. Amounts are integer paise throughout;
// nothing in this package rounds to a float.
package invoice

// Client talks to the invoice service. The zero value is not usable; call New.
type Client struct {
    http  *http.Client
    base  *url.URL
    clock func() time.Time // injectable so tests can freeze expiry
}

// New returns a Client for baseURL. It does not perform I/O.
func New(baseURL string, opts ...Option) (*Client, error) { /* ... */ }

// Total returns the invoice total in paise, including tax.
//
// It returns ErrEmpty if the invoice has no lines.
func (c *Client) Total(ctx context.Context, id string) (int64, error) { /* ... */ }
```

Line length is not a rule in Go — `gofmt` does not wrap — but 100 columns is a common review comment, and long lines in Go are usually a sign that a struct literal or a call has too many arguments. Function length is the other one: anything over about 60 lines in Go is usually doing two things, and the second thing is the one with the missing error check.

Test names read as a sentence about behaviour: `TestTotalRejectsEmptyInvoice`, `TestParse_EmptyInput`, with the underscore separating the unit from the case in table tests. `TestFoo` that asserts four unrelated behaviours should be four tests, because a failure message is the only documentation the next person reads at 2 a.m.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Ignored error | `nil` value used later, panic or silent bad data | Check every `err`; `errcheck`/golangci-lint catches the rest |
| Nil map write | `panic: assignment to entry in nil map` | `make(map[K]V)` or a struct literal with a map |
| Unsynchronised map access | `fatal error: concurrent map writes` | Mutex around the map, or `sync.Map` for read-mostly keys |
| Goroutine leak | RSS climbs, shutdown hangs, goroutine count only grows | Context + WaitGroup, close channels, the `goroutineleak` profile |
| `defer` inside a loop | File descriptors or connections exhausted under load | Wrap the body in a function, or close explicitly |
| Nil pointer dereference | `invalid memory address` at a small offset like `0x18` | Check the pointer; never ignore the error that should have set it |
| Typed nil in an interface | `x != nil` is true, then the method call panics | Return an untyped `nil`, not `(*T)(nil)` |
| Slice aliasing | Two "independent" slices mutate each other | `slices.Clone`, or copy at the boundary |
| Unbuffered channel with no receiver | `all goroutines are asleep - deadlock!` | Ensure the receiver exists before sending, or buffer |
| Loop variable capture | All closures see the last value (pre-1.22 only) | Upgrade to 1.22+, or shadow `v := v` |
| Float for money | Rounding drift in totals and invoices | Integer minor units, or a decimal library |
| Missing `http.Server` timeouts | Connections pile up, Slowloris takes the process down | Set `ReadHeaderTimeout`, `ReadTimeout`, `WriteTimeout`, `IdleTimeout` |
| Unbounded request body | Memory spike, OOM on one request | `http.MaxBytesReader`, `io.LimitReader` |
| `time.Now()` in domain code | Flaky tests, untestable expiry logic | Inject a clock interface |
| Interface boxing in a hot loop | Allocations that pprof attributes to `convT` | Use concrete types or generics in the hot path |

## Debugging

Attach with Delve: `dlv debug ./cmd/myapp -- -config x.yaml` compiles with debug info and drops you at a `(dlv)` prompt; `dlv attach <pid>` for a running process, `dlv test ./pkg` for a test binary, `dlv exec ./bin/app` for a prebuilt one. The commands you will actually use are `b internal/parse.Parse`, `c`, `n`, `s`, `p err`, `goroutines`, `goroutine 12 bt`, `frame 3 locals`, `on 42 print x`; `goroutines -u` shows only user goroutines, which is the fastest way to find 4,000 stuck request handlers.

A Go stack trace reads bottom-up: `main.main` at the bottom, the panic site at the top, one frame per call with `file.go:line`. The frame line also shows the arguments, which is often the whole bug (`foo(0x0)` where a pointer was expected). A panic in another goroutine prints that goroutine's stack, not the current one — always look at the `goroutine 47 [chan receive]` header that precedes the trace. The bracketed state (`IO wait`, `chan send`, `select`, `semacquire`) is the runtime's own diagnosis of what the goroutine was blocked on.

- `GOTRACEBACK=all` prints every goroutine on a panic; `GOTRACEBACK=system` adds runtime frames when the scheduler itself is the suspect.
- `go test -race` on every run you can afford: data races are invisible otherwise, and the report names both conflicting accesses with their creation stacks.
- `go tool pprof -http=:8080 cpu.out`, then `top`, `list <func>` and `-peek`. For heap, `-inuse_space` versus `-alloc_space` answers different questions: what is resident now, versus what churns.
- `go tool trace trace.out` for scheduler problems: goroutine analysis, long GC pauses, goroutines blocked on syscalls. pprof shows hot code; trace shows waiting.
- `go build -gcflags='-m'` reports which variables escape to the heap, which explains most surprising allocation counts.
- `GODEBUG=gctrace=1,schedtrace=500` prints GC cycles and scheduler summaries to stderr with no code change.
- `/debug/pprof/goroutine?debug=2` on a live service gives a full dump, usually enough to see a leak's shape. Since 1.27 there is also `/debug/pprof/goroutineleak`, which reports goroutines blocked on a primitive that nothing runnable can unblock.

Three tells that identify the usual culprit:

- A panic at a small address (`0x0`, `0x8`, `0x18`) with a short stack means a nil pointer whose field was read; the bug is one frame above, in whatever returned the pointer without checking the error.
- `all goroutines are asleep - deadlock!` with every goroutine parked on `chan send` or `chan receive` means the pairing is wrong, not the data: a receiver that exited early on an error, or a producer that sends before anyone subscribes.
- A traceback that ends in `net/http.(*conn).serve` with thousands of identical `select` frames, plus rising RSS, means handlers are blocked on a downstream call with no timeout — look for a missing `context.WithTimeout` before the fan-out.

A worked session, because the commands only make sense in sequence. Symptom: a service that served fine for two hours, then latency climbed and memory followed it, with no CPU spike and no errors in the log.

```bash
  # 1. is it goroutines or heap? count first — it is one curl
curl -s 'http://127.0.0.1:6060/debug/pprof/goroutine?debug=1' | head -5
# goroutine profile: total 41233
# 41201 @ 0x43a1c5 0x44a2d1 0x6d1e77 0x6d1f45 0x4a1b21
#   #	0x6d1e76	sync.runtime_Semacquire+0x26
#   #	0x6d1f44	sync.(*Mutex).Lock+0x84
#   #	0x4a1b20	example.com/app/internal/store.(*Cache).Get+0x40

  # 2. that many goroutines on one mutex is a serialisation problem, not a leak
curl -s 'http://127.0.0.1:6060/debug/pprof/goroutine?debug=2' > /tmp/gor.txt
grep -c 'Cache).Get' /tmp/gor.txt

  # 3. confirm with a blocking profile: who waits, and for how long
curl -s -o block.out 'http://127.0.0.1:6060/debug/pprof/block?seconds=30'
go tool pprof -top -cum block.out

  # 4. the heap agrees: one large object, not many small ones
curl -s -o heap.out 'http://127.0.0.1:6060/debug/pprof/heap'
go tool pprof -inuse_space -top heap.out
```

What the output said: 41,000 goroutines parked in `sync.(*Mutex).Lock` inside `Cache.Get`, and `-inuse_space` attributed 900 MB to a single `map[string][]byte` under that mutex. The cause was a cache with a global mutex and no eviction, doing a 40 ms network call while holding the lock — so every request queued behind the slowest one, and the map grew without bound. The fix was a sharded cache with a per-shard lock and a TTL sweep, plus moving the fetch outside the lock. Neither pprof nor the log named the fix; the sequence did: goroutine count, then block profile, then heap, then read the code at the frame the profile pointed to.

Two habits from that session worth keeping. `/debug/pprof/goroutine?debug=1` is a five-line summary grouped by stack and is nearly always enough to classify an incident as "stuck" versus "allocating". And the block profile only reports contention if you sample it — `?seconds=30` gives it a window, and a single instant tells you nothing.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `declared and not used: x` | A local is assigned and never read | Use it, or replace with `_` |
| `undefined: X` | Symbol is not in scope, not exported, or the import is missing | Check capitalisation, import path, and build tags |
| `import cycle not allowed` | Two packages import each other | Move the shared type into a third package, or invert with an interface |
| `cannot use x (variable of type A) as B value` | Real type mismatch, often `int` vs `int64` or pointer vs value | Convert explicitly: `B(x)`, `&x` |
| `missing go.sum entry for module` | The dependency graph changed without updating checksums | `go mod tidy`, then rebuild |
| `panic: assignment to entry in nil map` | Map declared but never made | `make(map[K]V)` before the first write |
| `fatal error: concurrent map writes` | Two goroutines wrote the same map | Add a mutex or use `sync.Map`; run `-race` to find both sites |
| `fatal error: all goroutines are asleep - deadlock!` | Every goroutine is blocked forever | Find the unpaired send/receive; check for a channel nobody closes |
| `panic: interface conversion: interface {} is nil, not string` | Type assertion on a missing or null value | Use the comma-ok form: `v, ok := x.(string)` |
| `http: superfluous response.WriteHeader call` | The handler wrote the header twice, or wrote the body first | Write the header once, before any body bytes |
| `context deadline exceeded` | A downstream call ran past its deadline | Find the call without a timeout; do not retry blindly inside the deadline |
| `write: broken pipe` / `connection reset by peer` | The client went away mid-write | Normal for streaming handlers; do not log at error level |
| `go.mod file indicates go 1.27, but maximum version supported by tidy is 1.26` | The local toolchain is older than the directive | Upgrade Go, or lower the directive — do not hand-edit `go.sum` |

## Performance

The cost is almost always allocation count and blocking, not CPU instructions. Measure with `go test -bench=. -benchmem` for a microbenchmark and `go tool pprof` on a CPU profile of the real workload; the heap profile (`-alloc_space`) tells you what churns, `-inuse_space` what is resident. Check the GC line from `GODEBUG=gctrace=1` before optimising around collection at all.

1. Cut allocations in the hot path: preallocate with capacity, reuse buffers, `strings.Builder` instead of `+=`, `strconv` and `append` instead of `fmt.Sprintf`, `sync.Pool` for per-request scratch buffers.
2. Buffer I/O: `bufio.Scanner`/`bufio.Writer` around files and sockets, and one JSON `Encoder` per response rather than repeated `Marshal` into temporary slices.
3. Fix the N+1 pattern: batch the query, or use `errgroup` with bounded concurrency so latency is one round trip plus fan-out instead of N sequential trips.
4. Size the pools: `db.SetMaxOpenConns`, `SetMaxIdleConns`, `SetConnMaxLifetime`, and `http.Transport.MaxIdleConnsPerHost`. The defaults under-utilise or thrash depending on the workload.
5. Reduce pointer chasing: a `[]T` of values iterates faster and costs the GC less than `[]*T`; sort and iterate on the value slice, index into the pointer slice only when needed.
6. Tune concurrency to the machine: `GOMAXPROCS` is container-aware since 1.25, so remove hardcoded values and bound worker pools instead of spawning per item.

The common waste of time is micro-optimising string building or `fmt` calls that the profile shows at 2%, while 70% of the request is waiting on the database or decoding a payload nobody needs. Read the flat percentages before touching code, and delete work — unused fields, extra round trips, redundant validation — before making work faster.

## Ecosystem and libraries

The standard library is unusually complete for network services, and the strongest Go codebases treat every dependency as a liability with a maintenance cost. Start from the standard library and add a module when it removes a category of bug, not when it saves twenty lines.

| Problem | Standard library | Common third-party choice | When the dependency earns its place |
|---|---|---|---|
| HTTP routing | `net/http` `ServeMux` with method patterns (1.22+) | chi, echo, gin | You need middleware groups, route parameters with types, or a large team already fluent in it |
| RPC | `net/rpc` (avoid) | google.golang.org/grpc, connectrpc.com/connect | Cross-language contracts; Connect also speaks plain HTTP/JSON |
| SQL | `database/sql` | pgx (Postgres driver), sqlc (typed codegen), ent or sqlboiler | pgx for Postgres specifically: better types, `CopyFrom`, LISTEN/NOTIFY |
| Migrations | none | golang-migrate, goose, atlas | Anything beyond one schema change |
| Config | `os.Getenv`, `flag` | koanf, viper, caarlos0/env | Layered config with defaults and validation; `flag` plus env is often enough |
| Logging | `log/slog` (1.21+) | zerolog, zap | Only when you have measured slog's allocation cost in a hot path |
| Validation | none | go-playground/validator | Struct-tag validation on request DTOs, at the boundary only |
| Testing | `testing`, `net/http/httptest`, `testing/fstest` | testify, go-sqlmock, testcontainers-go | testcontainers for anything that talks to a real database |
| CLI | `flag` | cobra, kong, urfave/cli | Subcommands and shell completion |
| Telemetry | `expvar`, `net/http/pprof` | otel-go, prometheus/client_golang | Distributed tracing, or an existing Prometheus stack |
| DI | none (write it in `main`) | google/wire, uber/fx | Never, for most services — explicit wiring in `main` is the Go answer |

Two habits keep a module graph honest. Run `go mod graph | wc -l` after adding anything: a single HTTP framework can pull forty modules into `go.sum`, and every one of them is code that can be compromised or abandoned. And run `go mod why -m <module>` before blaming your own code for a behaviour you cannot find — it prints the import chain that brought the module in.

Judging a dependency: does it have a tagged release in the last twelve months, does it build with the Go version in your `go` directive, does it depend on `unsafe` or cgo (both narrow your build options), and is its API small enough that wrapping it in your own interface costs less than the coupling. If the answer to the last one is no, wrap it anyway — the wrapper is what lets you test your code without the network.

The deliberate omissions are worth knowing, because they are where people reach for a framework out of habit: there is no ORM in the standard library and none is idiomatic (SQL is fine, and `sqlc` generates the boring parts); there is no DI container and none is needed; there is no assertion library in `testing`, and `if got != want { t.Fatalf(...) }` is a complete testing idiom. Frameworks in Go tend to be thin routers plus middleware, and the ones that grow into "batteries included" platforms fight the language's grain.

The cloud-native ecosystem is the counterweight: because Docker, Kubernetes, Terraform, Prometheus and etcd are Go, the client libraries for those systems are first-class and actively maintained, and `client-go` or the AWS/GCP SDKs are dependencies you take without argument.

## Where it hurts at scale

- **No sum types.** Modelling "one of these three" means an interface, a struct with a kind tag and unenforced invariants, or generated code. Every serious Go codebase reinvents this, and every version is slightly wrong.
- **Error verbosity.** A five-step operation is five `if err != nil` blocks, and the error text is your only structured channel unless you define typed errors for everything. `%w` gives a chain but not a tree; `errors.Join` gives a tree but no ordering.
- **Generics do not reach the places that need them.** No generic methods before 1.27, no type-parameterised struct fields with per-instance methods, no way to express a field constraint. Libraries that would be generic in other languages use `any` plus reflection, and reflection is slow and untyped.
- **GC ceiling for allocation-heavy workloads.** Green Tea reduced the cost but did not remove it; services that allocate per request still trade throughput for latency, and `GOGC`/`GOMEMLIMIT` tuning becomes a production concern.
- **Nil is overloaded.** `nil` pointer, `nil` slice, `nil` map, `nil` channel, `nil` interface, `nil` func — six behaviours, one keyword, and the typed-nil-in-interface trap that survives code review.
- **Dependency graph drift.** `go.sum` grows with the transitive graph, and a single indirect bump can change behaviour through a `GODEBUG` default or a transitive major version. `go mod graph` and `go mod why` are the tools nobody runs until an incident.
- **Monorepos and `internal/`.** The module boundary is the unit of versioning, so a monorepo with several modules needs `replace` directives or a versioning discipline, and neither is pleasant.

## Security

- **SQL built by concatenation** is the classic breach: use `db.QueryContext(ctx, "... WHERE id = $1", id)` placeholders, and never `fmt.Sprintf` into SQL even for `ORDER BY` (whitelist the column names instead).
- **Rendering user data with `text/template` into HTML** is an XSS hole; use `html/template`, which escapes by context. The two packages have near-identical APIs, which is exactly why this gets shipped.
- **`exec.Command("sh", "-c", userInput)`** is command injection. Pass arguments as a slice, never through a shell, and validate the binary path if it is configurable.
- **Path traversal:** joining a user-supplied path and serving it lets `../` escape the root. Use `os.Root` (1.24+) or resolve and verify the prefix, and never serve `http.Dir` over an unvalidated path.
- **Weak crypto defaults** cause real breaches: `math/rand` for tokens, session ids or reset codes is predictable (`math/rand/v2` is still not cryptographic — use `crypto/rand`), and `tls.Config{InsecureSkipVerify: true}` outside a test disables certificate validation entirely; add your private CA to `RootCAs` instead.
- **An `http.Server` with no timeouts plus `io.ReadAll(r.Body)` with no limit** is a one-request denial of service. Set timeouts and wrap the body in `http.MaxBytesReader`.
- **SSRF:** passing a user-supplied URL to `http.Get` reaches internal metadata endpoints and admin ports. Restrict scheme and host against an allowlist, and block link-local ranges after DNS resolution.
- **Run `govulncheck ./...` in CI and keep the `go` directive current**: most Go CVEs are fixed in the standard library and only arrive by upgrading the toolchain.

## Interop and cgo

- **Calling C.** `import "C"` with a preamble comment, then `C.foo(...)`. It works, and it costs: every cgo call crosses into the C stack, the binary needs a C toolchain, `CGO_ENABLED=0` stops compiling, and cross-compilation becomes painful. Go 1.26 cut the baseline cgo call overhead by roughly 30%, which makes it viable in more places, not free.
- **The rule of thumb.** cgo for a thin wrapper over an unavoidable C library (SQLite, a vendor SDK, a GPU driver). Anything else — a pure-Go parser, a reimplementation of a crypto primitive — is worth the effort, because a cgo dependency pins your build environment.
- **Passing memory across the boundary.** A Go pointer may not be stored in C memory, and a C pointer may not be kept after the call unless it came from C allocation. Use `C.CString`/`C.free`, `C.malloc` with `runtime.KeepAlive`, and `unsafe.Slice` deliberately.
- **Calling Go from C** uses `//export` with `c-shared` build mode; the entry point must be in `package main`, and callbacks need a registry because C cannot hold a Go function value.
- **WebAssembly.** `GOOS=js GOARCH=wasm` produces a `.wasm` with `syscall/js` for the DOM bridge; `GOOS=wasip1 GOARCH=wasm` targets WASI for server-side sandboxes. Both are real, and both have gaps — goroutines map onto a single-threaded event loop on `js/wasm`.
- **Assembly.** A `.s` file in a package plus a Go declaration with no body (`func add(x, y uint64) uint64`) gives you ABI0 assembly; the standard library uses it for crypto primitives, and almost nobody else should.

## Build, release and observability

A Go release is a static binary, a version string and a set of flags. Get those three right and deployment stops being interesting.

```bash
VERSION=$(git describe --tags --always --dirty)
COMMIT=$(git rev-parse --short HEAD)
go build \
  -trimpath \
  -buildvcs=true \
  -ldflags "-s -w -X main.version=${VERSION} -X main.commit=${COMMIT}" \
  -o bin/app ./cmd/app
go version -m bin/app        # module path, deps, VCS revision, build settings
```

`-trimpath` removes absolute build paths, which is what makes two machines produce byte-identical output. `-s -w` strips the symbol table and DWARF, cutting 25-30% off the binary — but it also removes what Delve needs, so keep an unstripped build for debugging. `-X` only works on string variables in `main`, and only when they are not `const`.

Version at run time, without a build-info dependency:

```go
var (
    version = "dev"
    commit  = "none"
)

func buildInfo() slog.Attr {
    bi, ok := debug.ReadBuildInfo()
    if !ok {
        return slog.String("version", version)
    }
    return slog.Group("build",
        slog.String("version", version),
        slog.String("commit", commit),
        slog.String("go", bi.GoVersion),
        slog.String("vcs_revision", setting(bi, "vcs.revision")),
        slog.Bool("modified", setting(bi, "vcs.modified") == "true"),
    )
}
```

`setting` is a three-line loop over `bi.Settings`, a slice of key/value pairs the toolchain records: it returns the value whose key matches, or the empty string.

A multi-stage image that ends up small and non-root:

```dockerfile
FROM golang:1.27-alpine AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/app ./cmd/app

FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /out/app /app
USER nonroot:nonroot
EXPOSE 8080
ENTRYPOINT ["/app"]
```

`CGO_ENABLED=0` matters here twice: it produces a static binary that runs on `scratch` or distroless, and it makes cross-compilation a plain `GOOS`/`GOARCH` pair. A cgo dependency drags a glibc or musl requirement into the image and turns the build into a per-platform job.

```makefile
.PHONY: build test lint image
build:
	go build -trimpath -ldflags="-s -w" -o bin/app ./cmd/app
test:
	go test -race -shuffle=on -count=1 ./...
lint:
	gofmt -l . && go vet ./... && staticcheck ./...
image:
	docker build -t registry.example.com/app:$(shell git rev-parse --short HEAD) .
```

Observability is four things, and three of them are in the standard library. Structured logs through `slog` with a JSON handler and a request-scoped logger; metrics through `prometheus/client_golang` or OTel; traces through OTel with `otelhttp.NewHandler` wrapping the mux; and the pprof endpoints, which should never be on the public listener.

```go
func run() error {
    // operational listener: pprof and expvar, bound to localhost or a sidecar port
    ops := http.NewServeMux()
    ops.Handle("/debug/pprof/", http.DefaultServeMux) // pprof is already registered there
    go func() { _ = http.ListenAndServe("127.0.0.1:6060", ops) }()

    h := slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{Level: slog.LevelInfo})
    slog.SetDefault(slog.New(h).With(buildInfo()))
    // ... the application listener from the earlier section
    return nil
}
```

Request-scoped logging is a context value, not a global:

```go
type ctxKey struct{}

func withLogger(next http.Handler) http.Handler {
    return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        l := slog.Default().With("request_id", r.Header.Get("X-Request-Id"), "path", r.URL.Path)
        next.ServeHTTP(w, r.WithContext(context.WithValue(r.Context(), ctxKey{}, l)))
    })
}

func loggerFrom(ctx context.Context) *slog.Logger {
    if l, ok := ctx.Value(ctxKey{}).(*slog.Logger); ok {
        return l
    }
    return slog.Default()
}
```

The unkeyed `ctxKey struct{}` type is the pattern that keeps context keys collision-free across packages; a `string` key can be shadowed by any other package that picks the same string, and the bug is silent.

Release hygiene: tag with semantic versions, publish the SBOM (`syft bin/app -o spdx-json`), keep `govulncheck ./...` in CI so a stdlib CVE arrives as a red build rather than a quarterly audit, and record the exact toolchain — `go.mod`'s `go` directive plus `toolchain` line is that record, and a build that ignores it is a build you cannot reproduce.

## Review checklist

1. Every returned error is checked, wrapped with `%w`, and either handled or propagated; no `_ = err`.
2. Every goroutine has a documented owner, a `ctx`, and a path that ends it; `-race` is clean.
3. No writes to a shared map without a lock; no `defer` inside a loop.
4. `ctx` is the first parameter and is passed to every downstream call that accepts one.
5. Interfaces are small and declared at the consumer; no interface with more than three methods without a reason.
6. Slices and maps are preallocated where the size is known, and no sub-slice of a large buffer escapes.
7. Exported identifiers have doc comments starting with the name; unexported helpers stay unexported.
8. Tests cover the error branch and use `t.Run`; no `time.Sleep` in place of synchronisation.
9. `gofmt -l .` is empty, `go vet` and staticcheck are clean, `govulncheck` reports nothing new.
10. Server code sets timeouts and body limits; clients set timeouts and reuse a `Transport`.
11. No `fmt.Sprintf` building SQL, HTML, shell commands or file paths from user input.
12. `go.mod`'s `go` directive matches the toolchain used to build, and `go.sum` is committed and tidy.
13. Generic code is used where the algorithm is type-independent, not to build a framework; hot paths still use concrete types.

## Primary sources and version checks

- [The Go Programming Language specification](https://go.dev/ref/spec)
- [Go documentation](https://go.dev/doc/)
- [Go release history](https://go.dev/doc/devel/release)
- [Go 1.27 release notes](https://go.dev/doc/go1.27)
- [Go 1.26 release notes](https://go.dev/doc/go1.26)
- [The Go blog](https://go.dev/blog/)
- [Standard library package index](https://pkg.go.dev/std)
- [The go command](https://pkg.go.dev/cmd/go)
