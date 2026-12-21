# Go

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Compiled, statically typed; nominal structs, structural interfaces, embedding instead of inheritance; generics since 1.18 |
| Runtime or VM | No VM: one static native binary plus a runtime (goroutine scheduler, concurrent GC, stack growth) |
| Package and build tool | Go modules (`go.mod`/`go.sum`) driven by the `go` command; no separate build system needed |
| Test runner | `go test`: tests, benchmarks, fuzzing, `-race`, coverage, `-shuffle` |
| Linter | `go vet` built in; staticcheck or golangci-lint in CI; `govulncheck` for known CVEs |
| Formatter | `gofmt` (also `go fmt`); goimports or gofumpt for import grouping and stricter style |
| Debugger | Delve: `dlv debug`, `dlv test`, `dlv attach` |
| Profiler | `go tool pprof` (cpu, heap, block, mutex, goroutineleak) and `go tool trace` |

## Snapshot

Go is a statically typed, garbage-collected, compiled language with a deliberately small feature set: no exceptions, no inheritance, no operator overloading, no macros. Interfaces are satisfied implicitly, so a type declares nothing to implement an interface; the consumer defines the interface it needs and any type with those methods fits. Memory is managed by a concurrent mark-and-sweep collector (Green Tea GC by default since 1.26), but value semantics dominate: structs and arrays are copied on assignment, while slices, maps and channels are small descriptors pointing at shared backing storage. Concurrency is CSP-flavoured: goroutines are growable stacks multiplexed by the runtime scheduler onto OS threads, and channels carry values between them, with `sync` for shared state. `go build` produces a single statically linked binary with no runtime dependency, cross-compilation is a `GOOS`/`GOARCH` pair, and `go test` is the only test tool you need. It is used today for network services, gRPC/HTTP backends, CLIs, and most of the cloud-native infrastructure layer (Docker, Kubernetes, Terraform, Prometheus, etcd).

## Project structure

```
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

Beginners put `main.go` at the repo root and grow one `package main` holding everything; that blocks `internal/` and makes tests import the binary. The second mistake is `pkg/` for code that is actually private, or `utils/` as a package name, which gives you an untestable import cycle magnet. The third is a `tests/` directory: Go tests must sit in the package directory to reach unexported identifiers.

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

## Idioms that matter

- Wrap every error with context: `return fmt.Errorf("loading config: %w", err)`, then match with `errors.Is`/`errors.As`. Wrapping with `%v` breaks the chain and the caller can no longer classify the failure.
- Return early and keep the happy path at one indentation level. Go's error-per-call style makes deep nesting unreadable fast.
- Accept interfaces, return concrete types; declare the interface in the package that consumes it, with one to three methods. Big interfaces defined next to their implementation cannot be faked in tests.
- Take `ctx context.Context` as the first parameter of anything that does I/O, and `defer cancel()` immediately. A context that is created but never cancelled leaks a timer and its goroutine.
- Every goroutine needs an owner and a stop path: `errgroup.Group`, a `sync.WaitGroup` plus a closed channel, or a documented lifetime. "Fire and forget" is a leak with a delay fuse.
- Use channels to transfer ownership, mutexes to protect state. A struct field guarded by a channel is a mutex written the hard way and is slower and harder to reason about.
- `defer` the cleanup on the line after you acquire the resource, not at the end of the function. That is what makes the code survive an early return added six months later.
- Zero values are designed to be useful: a `sync.Mutex`, a `bytes.Buffer`, a `nil` slice you can `append` to, all work without a constructor. Design your own types so the zero value is valid, and avoid `New()` when you can.
- Never keep a small sub-slice of a large slice: the backing array stays alive. Copy with `append([]T(nil), s...)` or `slices.Clone(s)` when you only need a fragment.
- Preallocate when the size is known: `make([]T, 0, n)`, `make(map[K]V, n)`. Growth is amortised but the copies and GC pressure are real in hot paths.
- Write table-driven tests with `t.Run` subtests and `t.Parallel()` where safe, and include the error branch. A test file that only covers success is documentation of the happy path, not a test.
- Prefer `slices`, `maps` and `cmp` from the standard library over hand-rolled loops; they are generic, tested, and inlined better than most copies.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Ignored error | `nil` value used later, panic or silent bad data | check every `err`; `errcheck`/golangci-lint catches the rest |
| Nil map write | `panic: assignment to entry in nil map` | `make(map[K]V)` or a struct literal with a map |
| Unsynchronised map access | `fatal error: concurrent map writes` | mutex around the map, or `sync.Map` for read-mostly keys |
| Goroutine leak | RSS climbs, shutdown hangs, goroutine count only grows | context + WaitGroup, close channels, `goroutineleak` profile |
| `defer` inside a loop | file descriptors or connections exhausted under load | wrap the body in a function, or close explicitly |
| Nil pointer dereference | `invalid memory address` at a small offset like `0x18` | check the pointer; never ignore the error that should have set it |
| Typed nil in an interface | `x != nil` is true, then the method call panics | return an untyped `nil`, not `(*T)(nil)` |
| Slice aliasing | two "independent" slices mutate each other | `slices.Clone`, or copy at the boundary |
| Unbuffered channel with no receiver | `all goroutines are asleep - deadlock!` | ensure the receiver exists before sending, or buffer |
| Sending on a closed channel | `panic: send on closed channel` | only the owner closes, and only after all senders finish |
| Loop variable capture | all closures see the last value (pre-1.22 only) | upgrade to 1.22+, or shadow `v := v` |
| Float for money | rounding drift in totals and invoices | integer minor units, or a decimal library |
| Missing `http.Server` timeouts | connections pile up, Slowloris takes the process down | set `ReadHeaderTimeout`, `ReadTimeout`, `WriteTimeout`, `IdleTimeout` |
| Unbounded request body | memory spike, OOM on one request | `http.MaxBytesReader`, `io.LimitReader` |
| Shadowed `err` | a check that can never fire | avoid `:=` when an `err` is already in scope; enable shadow checking |
| `time.Now()` in domain code | flaky tests, untestable expiry logic | inject a clock interface |
| Interface boxing in a hot loop | allocations that pprof attributes to `convT` | use concrete types or generics in the hot path |
| `context` ignored after cancellation | work continues after the client left | check `ctx.Err()` in loops, pass `ctx` to every call |

## Debugging

Attach with Delve: `dlv debug ./cmd/myapp -- -config x.yaml` compiles with debug info and drops you at a `(dlv)` prompt; `dlv attach <pid>` for a running process, `dlv test ./pkg` for a test binary, and `dlv exec ./bin/app` for a prebuilt one. In the prompt, `b internal/parse.Parse`, `c`, `n`, `s`, `p err`, `goroutines`, `goroutine 12 bt`, `frame 3 locals`, `on 42 print x` are the commands you will actually use; `goroutines -u` shows only user goroutines, which is the fastest way to find the 4,000 stuck request handlers.

A Go stack trace reads bottom-up: `main.main` at the bottom, the panic site at the top, one frame per call with `file.go:line`. The frame line also shows the arguments, which is often the whole bug (`foo(0x0)` where a pointer was expected). Panics in another goroutine print that goroutine's stack, not the current one — always look at which goroutine header (`goroutine 47 [chan receive]`) precedes the trace. The bracketed state (`IO wait`, `chan send`, `select`, `semacquire`) is the runtime's own diagnosis of what the goroutine was blocked on.

- `GOTRACEBACK=all` prints every goroutine on a panic; `GOTRACEBACK=system` adds runtime frames when the scheduler itself is the suspect.
- `go test -race` on every run you can afford: data races are invisible otherwise and the report names both conflicting accesses with their creation stacks.
- `go tool pprof -http=:8080 cpu.out`, then look at `top`, `list <func>`, and `-peek`. For heap, `-inuse_space` versus `-alloc_space` answers different questions: what is resident now, versus what churns.
- `go tool trace trace.out` for scheduler problems: goroutine analysis, long GC pauses, blocked-on-syscall goroutines. pprof shows hot code, trace shows waiting.
- `go build -gcflags='-m'` tells you which variables escape to the heap; the answer explains most surprising allocation counts.
- `GODEBUG=gctrace=1,schedtrace=500` prints GC cycles and scheduler summaries to stderr, no code change needed.
- Add `runtime/pprof` or `net/http/pprof` temporarily and hit `/debug/pprof/goroutine?debug=2` on a live service: the full dump is usually enough to see a leak's shape.

Three tells that identify the usual culprit:

- A panic at a small address (`0x0`, `0x8`, `0x18`) with a short stack means a nil pointer whose field was read; the bug is one frame above the panic, in whatever returned the pointer without checking the error.
- `all goroutines are asleep - deadlock!` with every goroutine parked on `chan send` or `chan receive` means the pairing is wrong, not the data: a receiver that exited early on an error, or a producer that sends before anyone subscribes.
- A traceback that ends in `net/http.(*conn).serve` with thousands of identical `select` frames, plus rising RSS, means handlers are blocked on a downstream call with no timeout — look for a missing `context.WithTimeout` before the fan-out.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `declared and not used: x` | a local is assigned and never read | use it, or replace with `_` |
| `undefined: X` | symbol is not in scope, not exported, or the import is missing | check capitalisation, import path, and build tags |
| `import cycle not allowed` | two packages import each other | move the shared type into a third package or invert with an interface |
| `cannot use x (variable of type A) as B value` | real type mismatch, often `int` vs `int64` or pointer vs value | convert explicitly: `B(x)`, `&x` |
| `missing return` | a branch of the function does not return a value | add the return, usually after a `switch` without `default` |
| `missing go.sum entry for module` | dependency graph changed without updating checksums | `go mod tidy`, then rebuild |
| `build constraints exclude all Go files in ...` | wrong `GOOS`/`GOARCH` or tags for this package | set the right pair or pass `-tags` |
| `panic: assignment to entry in nil map` | map declared but never made | `make(map[K]V)` before the first write |
| `fatal error: concurrent map writes` | two goroutines wrote the same map | add a mutex or use `sync.Map`; run `-race` to find both sites |
| `fatal error: all goroutines are asleep - deadlock!` | every goroutine is blocked forever | find the unpaired send/receive; check for a channel nobody closes |
| `panic: interface conversion: interface {} is nil, not string` | type assertion on a missing or null value | use the comma-ok form: `v, ok := x.(string)` |
| `http: superfluous response.WriteHeader call` | handler wrote the header twice, or wrote body first | write the header once, before any body bytes |
| `context deadline exceeded` | a downstream call ran past its deadline | check which call lacks a timeout; do not retry blindly inside the deadline |
| `write: broken pipe` / `connection reset by peer` | the client went away mid-write | treat as normal for streaming handlers; do not log as an error at error level |

## Performance

The cost is almost always allocation count and blocking, not CPU instructions. First measure with `go test -bench=. -benchmem` for a microbenchmark, and `go tool pprof` on a CPU profile of the real workload; the heap profile (`-alloc_space`) tells you what churns and `-inuse_space` what is resident. Look at the GC line from `GODEBUG=gctrace=1` to see whether collection is even a factor before optimising around it.

1. Cut allocations in the hot path: preallocate with capacity, reuse buffers, `strings.Builder` instead of `+=`, `strconv` and `append` instead of `fmt.Sprintf`, `sync.Pool` for per-request scratch buffers.
2. Buffer I/O: `bufio.Scanner`/`bufio.Writer` around files and sockets, and one JSON `Encoder` per response rather than repeated `Marshal` into temporary slices.
3. Fix the N+1 pattern: batch the query, or use `errgroup` with a bounded concurrency so latency is one round trip plus fan-out instead of N sequential trips.
4. Size the pools: `db.SetMaxOpenConns`, `SetMaxIdleConns`, `SetConnMaxLifetime`, and `http.Transport.MaxIdleConnsPerHost`. Defaults under-utilise or thrash depending on the workload.
5. Reduce pointer chasing: a `[]T` of values is faster to iterate and cheaper for the GC than `[]*T`; sort and iterate on the value slice, index into the pointer slice only when needed.
6. Stop copying large structs by value in hot signatures and stop returning interfaces from hot functions; both are visible as `memmove` and `convT` in the profile.
7. Tune concurrency to the machine, not to a constant: `GOMAXPROCS` is container-aware since 1.25, so remove hardcoded values and bound worker pools instead of spawning per item.

The common waste of time is micro-optimising string building or `fmt` calls that the profile shows at 2%, while 70% of the request is spent waiting on the database or on JSON decode of a payload nobody needs. Read the profile's flat percentages before touching code, and delete work (unused fields, extra round trips, redundant validation) before making work faster.

## Security

- SQL built by concatenation is the classic breach: use `db.QueryContext(ctx, "... WHERE id = $1", id)` placeholders, and never `fmt.Sprintf` into SQL even for `ORDER BY` (whitelist the column names instead).
- Rendering user data with `text/template` into HTML is an XSS hole; use `html/template`, which escapes by context. The two packages have near-identical APIs, which is exactly why this gets shipped.
- `exec.Command("sh", "-c", userInput)` is command injection. Pass arguments as a slice, never through a shell, and validate the binary path if it is configurable.
- Path traversal: joining a user-supplied path with `filepath.Join` and serving it lets `../` escape the root. Use `os.Root` (1.24+) or resolve and verify the prefix, and never serve `http.Dir` over an unvalidated path.
- Weak crypto defaults cause real breaches: `math/rand` for tokens, session ids or reset codes is predictable (use `crypto/rand`; `math/rand/v2` is still not cryptographic), and `tls.Config{InsecureSkipVerify: true}` outside a test disables certificate validation entirely — add your private CA to `RootCAs` instead.
- An `http.Server` with no timeouts, plus `io.ReadAll(r.Body)` with no limit, is a one-request denial of service. Set timeouts and wrap the body in `http.MaxBytesReader`.
- SSRF: passing a user-supplied URL to `http.Get` reaches internal metadata endpoints and admin ports. Restrict scheme and host against an allowlist, and block link-local ranges after DNS resolution.
- Run `govulncheck ./...` in CI and keep the `go` directive current: most Go CVEs are fixed in the standard library and only arrive by upgrading the toolchain.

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
12. `go.mod` `go` directive matches the toolchain used to build, and `go.sum` is committed and tidy.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://go.dev/doc/](https://go.dev/doc/)
