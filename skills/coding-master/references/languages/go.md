# Go

## Snapshot
Statically typed, compiled to a single binary, GC'd, goroutines + channels, interfaces satisfied implicitly, errors are values, no exceptions. `int` is 64-bit on amd64/arm64 and 32-bit on 386/arm. Zero values are real values (`nil` map write panics; `nil` slice append works).

## Layout and commands
```
go.mod / go.sum            module + checksums
cmd/<app>/main.go          entry points
internal/                  private packages
pkg/                       public packages (only if you mean it)
*_test.go                  tests next to the code
```
```bash
go build ./...
go run ./cmd/app
go test ./... -race -cover
go test -run TestName -v ./pkg/x
go vet ./... && staticcheck ./...
gofmt -l . && gofmt -w .
govulncheck ./...
go mod tidy && go mod verify
go test -bench=. -benchmem -count=10
go tool pprof -http=:8080 cpu.out
GOTRACEBACK=all go run ./cmd/app     # full goroutine dump on panic
go test -fuzz=FuzzParse -fuzztime=60s
```

## Idioms that matter
- Errors: `if err != nil { return fmt.Errorf("doing x: %w", err) }` — wrap with `%w`, check with `errors.Is`/`errors.As`. Never discard an error silently.
- Return early, keep the happy path at one indentation level.
- Accept interfaces, return structs. Define the interface where it is consumed, not where it is implemented.
- `context.Context` as the first parameter for anything that does I/O or can be cancelled; always `defer cancel()`.
- Goroutines need an owner: `sync.WaitGroup`, `errgroup`, or a channel that is closed. An unowned goroutine is a leak.
- Channels for ownership transfer, mutexes for state. Do not build a mutex out of channels.
- `defer` for cleanup, immediately after acquiring — not at the end of the function.
- Structs by pointer when large or mutated, by value when small and immutable.
- Slices: `append` may reallocate; never keep a sub-slice of a large slice alive (copy it).
- Table-driven tests with `t.Run` subtests.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Nil map write | panic at runtime | `make(map[K]V)` |
| Nil pointer deref after ignoring err | panic | check `err` before use |
| Goroutine leak | memory grows, hangs on shutdown | context + WaitGroup, close channels |
| Loop variable capture (pre-1.22) | all closures see the last value | `v := v` inside the loop |
| Data race on a map | `fatal error: concurrent map writes` | mutex or `sync.Map` |
| Slice aliasing from `append`/sub-slice | unexpected shared mutations | copy: `append([]T(nil), s...)` |
| `defer` inside a loop | resources held until function end | wrap in a function or close explicitly |
| Unbuffered channel with no reader | deadlock | buffer, or ensure the receiver exists |
| `time.Now()` in tests | flaky | inject a clock |
| Integer division / float money | rounding errors | integer paise, `decimal` library |
| `errors.New` losing context | unhelpful logs | `fmt.Errorf("%w")` chain |
| Ignoring `ctx` cancellation | slow shutdown, work after cancel | pass and check `ctx.Err()` |
| Shadowed `err` | a check that never fires | `go vet` shadow, careful `:=` |
| Interface holding a nil pointer | `if x != nil` is true but the call panics | return a real nil, not a typed nil |

## Debugging
`dlv debug ./cmd/app` (Delve) for breakpoints and goroutine inspection. `GOTRACEBACK=all` prints every goroutine on panic — the deadlock message `all goroutines are asleep` is usually self-explanatory once you read the goroutine states. `-race` for every test run; races are otherwise invisible. `go tool pprof` for CPU/heap/block/mutex: `import _ "net/http/pprof"` and hit `/debug/pprof/`. `go vet` catches a surprising share of real bugs (printf args, lock copying, unreachable code).

## Error decoder
`declared and not used` → delete it or use `_`. `concurrent map writes` → add a mutex. `all goroutines are asleep - deadlock!` → a channel with no peer. `missing go.sum entry` → `go mod tidy`. `build constraints exclude all Go files` → wrong GOOS/tags. Full table: `../core/error-message-decoder.md`.

## Performance
`pprof` first (`-cpuprofile`, `-memprofile`, `-benchmem`). Wins: preallocate slices (`make([]T, 0, n)`), avoid interface boxing in hot loops, `strings.Builder` instead of `+`, `strconv` instead of `fmt.Sprintf`, `sync.Pool` for hot temporary buffers, buffer the writer (`bufio`), batch DB calls, set connection-pool limits (`SetMaxOpenConns`), avoid `defer` in the hottest inner loop. The GC is good — allocation count is what to attack.

## Review checklist
1. Every error checked, wrapped with `%w`, and returned or handled.
2. Every goroutine has an owner and a way to stop; `ctx` propagated.
3. No nil-map writes; no `defer` in loops.
4. Shared state guarded; `-race` clean.
5. Interfaces defined at the consumer, small (1–3 methods).
6. `gofmt`/`go vet`/`staticcheck` clean; `govulncheck` clean.
7. Table-driven tests including the error branches.
8. No global mutable state; config injected.
