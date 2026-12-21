# Performance and Profiling

"Make it faster" is not a task until you know what is slow. This file is the order of operations, the tools per ecosystem, and the traps that make a benchmark lie.

## The order of operations

```
1  Define the target      "p95 under 200 ms at 100 rps", not "faster"
2  Measure the baseline   the real path, real data volume, real hardware shape
3  Find the bottleneck    profile, do not guess
4  Fix the top item only  one change, then measure again
5  Prove the gain         same benchmark, same conditions
6  Guard it               a benchmark test in CI, or a metric in production
```

Never skip 1 and 2. A change that cannot be measured cannot be shown to help, and "faster" without a baseline is a story.

## Where time actually goes

Ranked by how often it is the real cause, across the codebases people actually profile:

1. **I/O waits** — a database round trip inside a loop (N+1), a synchronous HTTP call per item, a file read per record, a missing index.
2. **Serialisation** — JSON parse/stringify of large payloads, repeated re-parsing, deep copies of big objects.
3. **Allocation and GC** — building large intermediate collections, string concatenation in loops, per-row object creation.
4. **Accidental quadratic** — `list.contains` inside a loop, nested scans of the same data, `+` on immutable strings.
5. **Lock contention** — one global lock around work that could be per-key.
6. **Cold start / connection setup** — TLS handshakes, pool sizes, lazy loading.
7. **Actual CPU-bound work** — arithmetic, compression, parsing bytes. Real, but rarely first.

Optimising 7 before 1 is the classic wasted week.

## Profilers per ecosystem

| Ecosystem | Sampling profiler | Memory | Notes |
|---|---|---|---|
| Python | `py-spy top --pid`, `cProfile`, `pyinstrument` | `tracemalloc`, `memray` | `py-spy` needs no code change and works in production |
| Rust | `perf record`, `cargo flamegraph` | `heaptrack`, `dhat` | build with `debug = true` in release for symbols |
| C/C++ | `perf`, `valgrind --tool=callgrind`, `gprof` | `valgrind --tool=massif`, ASan leak | `-g -O2` both, or the profile is a lie |
| Go | `pprof` (`net/http/pprof`, `go test -cpuprofile`) | `pprof -alloc_space` | `go tool pprof -http=:8080 cpu.out` |
| Node/JS | `node --cpu-prof`, `clinic flame`, Chrome DevTools | `--heap-prof`, heap snapshots | `clinic doctor` for the "why is it slow" question |
| Java | JFR (`-XX:StartFlightRecording`), `async-profiler` | heap dump + MAT | JFR is nearly free, leave it on |
| C#/.NET | `dotnet-trace`, `dotnet-counters` | `dotnet-gcdump`, `dotnet-dump` | `dotnet-counters monitor` first |
| Ruby | `stackprof`, `ruby-prof` | `memory_profiler` | |
| PHP | Xdebug profiler, Blackfire | Xdebug | Xdebug itself is slow; profile only |
| Kotlin/Android | Android Studio profiler, `simpleperf` | leakcanary | |
| Swift/iOS | Instruments (Time, Allocations) | Instruments | |
| Elixir | `:eprof`, `:fprof`, Telemetry | `:erlang.memory` | `:observer.start()` |
| R | `profvis` | `pryr` | |

## Reading a flame graph

- Width is time, not count. A wide flat block is where the time is; deep narrow towers are cheap.
- Read **top-down for the story** ("60% of time is under `handle_request` → `db.query`") and **bottom-up for the culprit** (which leaf function is widest).
- Look for one wide leaf: that is your fix. Look for many medium leaves under one parent: that is a loop that should be batched.
- A flame graph from a fast run tells you nothing. Profile the slow case, with production-sized data.

## Benchmarking without lying

| Trap | What happens | Fix |
|---|---|---|
| Warm-up ignored | JIT-compiled languages look 10× slower than they are | discard the first N iterations |
| Dead-code elimination | the compiler removes the work you timed | consume the result (`black_box`, sum and print) |
| Unrealistic data | 100 rows, all in cache | production-sized, production-shaped data |
| Single run | noise dominates | run N times, report median and p95 |
| Shared machine | other load pollutes | pin CPU, quiet the machine, report variance |
| Measuring the wrong thing | timing the HTTP client, not the query | time the smallest unit that matters |
| Comparing across versions | dependency or hardware changed too | same environment, one variable |

Tools that get this right: `hyperfine` (CLI), `criterion` (Rust), JMH (Java), `pytest-benchmark` (Python), `vitest bench` (JS), `go test -bench` with `-count=10`.

```bash
hyperfine --warmup 3 'old_binary' 'new_binary'
```

## Fixing, by bottleneck

| Bottleneck | Fix |
|---|---|
| N+1 queries | batch/join, eager load, `IN (...)` instead of a query per id |
| Missing index | add the index the query plan wants; check with `EXPLAIN` |
| Repeated work | cache with a correct key and a bound; memoise pure functions |
| Big payloads | paginate, project only needed fields, compress, stream |
| String building | buffer/builder, join, `String::with_capacity` |
| Repeated allocation | reuse buffers, arena/pool, avoid intermediate collections |
| Lock contention | finer locks, per-key sharding, lock-free read paths, snapshots |
| Cold start | keep-warm, smaller dependency graph, lazy init off the critical path |
| Serialisation | a faster format or fewer round trips before a faster library |
| CPU-bound hot loop | better algorithm first, then vectorisation/SIMD, then a faster language |

**Algorithm before micro-optimisation.** Replacing an O(n²) scan with a hash set beats every instruction-level trick you will ever apply.

## Caching, honestly

A cache adds a correctness problem in exchange for speed. Before adding one, answer: what is the key (all dimensions that change the result)? how is it invalidated? what happens when it is cold? is it bounded? can a stale value cause a wrong charge, a wrong permission, a wrong report? If you cannot answer all five, fix the query instead.

## The production view

In a running system, measure what the user feels:

- **p50 / p95 / p99 latency**, not the mean. A mean hides the users who leave.
- **Throughput vs concurrency** — find the knee, where latency starts climbing super-linearly.
- **Error rate and saturation** — CPU, memory, connections, queue depth, GC time.
- **Traces** — one slow request, end to end, with the time in each span. This answers "which hop" in seconds.

Load test with `k6`, `wrk`, `hey`, `vegeta`, or `locust` at realistic concurrency and data, and watch the p99 — that is the number that decides whether the change was worth it.
