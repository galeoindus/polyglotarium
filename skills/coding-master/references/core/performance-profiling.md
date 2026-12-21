# Performance and Profiling

"Make it faster" is not a task until you know what is slow, by how much, and where. This file is the order of operations, the arithmetic that keeps a claim honest, the profiler per ecosystem with the exact command, and the traps that make a benchmark lie.

## The order of operations

```text
1  Define the target      "p95 under 200 ms at 100 rps", not "faster"
2  Measure the baseline   the real path, real data volume, real hardware shape
3  Find the bottleneck    profile, do not guess
4  Fix the top item only  one change, then measure again
5  Prove the gain         same benchmark, same conditions
6  Guard it               a benchmark test in CI, or a metric in production
```

Never skip 1 and 2. A change that cannot be measured cannot be shown to help, and "faster" without a baseline is a story.

The target must be a number with units and a load level, because every latency number is meaningless without the concurrency it was measured at. "The endpoint is slow" is unactionable; "p95 is 840 ms at 50 concurrent users, target 200 ms" tells you what to measure, what to compare against, and when to stop.

Two more rules that keep step 4 from becoming a week:

- **One change at a time.** Two changes in one measurement cannot be attributed. If you must batch, batch inside a profiler so the profile still separates them.
- **Change the biggest term, not the most interesting one.** A 10× improvement on 3% of the runtime buys 2.7%. A 2× improvement on 60% buys 30%.

## Where time actually goes

Ranked by how often it is the real cause, across the codebases people actually profile:

1. **I/O waits** — a database round trip inside a loop (N+1), a synchronous HTTP call per item, a file read per record, a missing index.
2. **Serialisation** — JSON parse/stringify of large payloads, repeated re-parsing, deep copies of big objects.
3. **Allocation and GC** — building large intermediate collections, string concatenation in loops, per-row object creation.
4. **Accidental quadratic** — `list.contains` inside a loop, nested scans of the same data, `+` on immutable strings.
5. **Lock contention** — one global lock around work that could be per-key.
6. **Cold start and connection setup** — TLS handshakes, pool sizes, lazy loading, JIT warm-up.
7. **Actual CPU-bound work** — arithmetic, compression, parsing bytes. Real, but rarely first.

Optimising 7 before 1 is the classic wasted week.

The symptom usually names the layer, which is a cheaper first guess than a profiler when you are far from a terminal:

| Symptom | Most likely layer | First measurement |
|---|---|---|
| Fast on 100 rows, slow on 100k | accidental quadratic, or N+1 | count queries per request; log `len()` of the loop |
| Latency grows with concurrency, CPU flat | I/O wait or lock contention | thread dump; pool and connection stats |
| Latency grows with concurrency, CPU pegged | real CPU bound, or GC | CPU profile; GC time per second |
| First request slow, rest fast | cold start, JIT, lazy init | time request 1 vs request 10 |
| Slow only in production | data volume, network distance, missing index | `EXPLAIN` on the production plan, not a local one |
| Slow for one tenant only | data skew, a hot key, a giant account | per-tenant latency, not global |
| Memory climbs, then OOM | a leak or unbounded cache | heap growth over time, allocation profile |

One caution about the ranking: it is a prior, not a result. When the code is a numeric kernel or a parser, item 7 is genuinely first, and the profiler will say so immediately.

## Measurement arithmetic

Four pieces of arithmetic cover most of what people get wrong when they report a number.

**Percentiles, and why the mean lies.** Latency distributions are right-skewed: a few requests take 50× the median. The mean then describes nobody. Report p50, p95, p99 and the max, with the sample count. A p99 computed from 100 requests is the second-slowest request — it is not a percentile, it is an anecdote. You need at least a few hundred samples per bucket before p99 means anything, and a few thousand for p999.

**Little's law.** `concurrency = throughput × latency` (L = λW). If a service handles 100 rps at 200 ms, there are on average 20 requests in flight. This is the fastest way to size a pool or to check a load test for sanity: if your test claims 500 rps at 2 s latency, something is holding 1000 concurrent requests, and you should know what.

**Utilisation and the knee.** A resource at 50% utilisation has roughly 2× the queueing delay of one at 25%, and the curve goes near-vertical past about 70–80%. That is why "it was fine at 30 rps" is not evidence for 50 rps. Find the knee by sweeping concurrency, not by extrapolating.

**Amdahl, for expectations.** If 30% of the runtime is serial, the best possible speedup from making the other 70% free is 3.3×. State this before promising a number, because it is the reason a rewrite that doubles the parallel part delivers 1.2× overall.

Report format that survives review:

```text
Before   p50 120 ms   p95 840 ms   p99 1,900 ms   n=4,120   50 users
After    p50  95 ms   p95 210 ms   p99   410 ms   n=4,090   50 users
Change   p95 -75%     p99 -78%     throughput 48 -> 51 rps
Caveat   same host, same dataset, one 5-minute run each; not a soak test
```

## Profilers per ecosystem

| Ecosystem | Sampling profiler | Memory | Notes |
|---|---|---|---|
| Python | `py-spy top --pid 1234`, `py-spy record -o p.svg --pid 1234`, `python -m cProfile -s cumtime app.py`, `pyinstrument app.py` | `tracemalloc`, `memray run app.py` | `py-spy` needs no code change and works in production; `cProfile` adds per-call overhead and distorts hot loops |
| Rust | `perf record -g --call-graph dwarf ./bin`, `cargo flamegraph` | `heaptrack ./bin`, `dhat` | build release with `debug = true` in `[profile.release]`, or the symbols are useless |
| C / C++ | `perf record -g ./bin`, `valgrind --tool=callgrind ./bin` then `callgrind_annotate`, `gprof` | `valgrind --tool=massif`, `heaptrack` | `-g -O2` together; `-O0` changes which code is hot |
| Go | `go test -bench . -cpuprofile cpu.out`, `go tool pprof -http=:8080 cpu.out`, `net/http/pprof` on a live server | `pprof -alloc_space`, `-inuse_space` | `curl localhost:6060/debug/pprof/profile?seconds=30` on a live process |
| Node / JS | `node --cpu-prof --cpu-prof-dir=./prof app.js`, `clinic flame -- node app.js`, Chrome DevTools Performance | `node --heap-prof`, heap snapshots in DevTools | `clinic doctor -- node app.js` answers "which kind of problem is this" before you pick a tool |
| Java | JFR: `java -XX:StartFlightRecording=filename=app.jfr,duration=60s -jar app.jar`, then `jfr print --events jdk.ExecutionSample app.jfr`; `async-profiler` | heap dump `-XX:+HeapDumpOnOutOfMemoryError`, MAT | JFR is near-free (about 1–2% overhead) — leave it on by default in production |
| C# / .NET | `dotnet-trace collect --process-id 1234`, `dotnet-counters monitor -p 1234` | `dotnet-gcdump collect -p 1234`, `dotnet-dump` | `dotnet-counters monitor` first: it separates GC, allocation, and thread-pool starvation in one screen |
| Ruby | `stackprof`, `ruby-prof`, `rbspy` | `memory_profiler` | `rbspy` samples without touching the process |
| PHP | Xdebug profiler (`xdebug.mode=profile`), Blackfire, `excimer` | Xdebug | Xdebug is 2–5× slower; enable it only for the profile run |
| Kotlin / Android | Android Studio Profiler, `simpleperf` | LeakCanary, heap dumps | on-device profiles differ from emulator profiles; use a real device |
| Swift / iOS | Instruments (Time Profiler, Allocations, System Trace) | Instruments | System Trace is the only place main-thread hangs show up clearly |
| Elixir / Erlang | `:eprof`, `:fprof`, `:observer.start()`, Telemetry | `:erlang.memory(:total)` | per-process reductions in `observer` beat a wall-clock profile for BEAM |
| R | `profvis::profvis({ ... })` | `pryr::object_size` | vectorised code shows up as one opaque C call; that is expected |

Two habits matter more than the tool choice. First, profile the *slow* case with *production-sized* data; a profile of a warm cache is a profile of nothing. Second, sample rather than instrument whenever you can — an instrumenting profiler changes the thing it measures, and the distortion is worst in exactly the tight loops you care about.

## Reading a flame graph

- Width is time, not count. A wide flat block is where the time is; deep narrow towers are cheap.
- Read **top-down for the story** ("60% of time is under `handle_request` → `db.query`") and **bottom-up for the culprit** (which leaf function is widest).
- Look for one wide leaf: that is your fix. Look for many medium leaves under one parent: that is a loop that should be batched.
- A flame graph from a fast run tells you nothing. Profile the slow case, with production-sized data.
- **Width without a leaf is a wait.** If a frame is wide but its children are thin, the time is in that function itself — a syscall, a lock, or a copy. On-CPU samples in a blocked region usually mean `memcpy`.
- **Off-CPU time is invisible** in a standard CPU flame graph. A request waiting on a socket shows as a narrow frame. For I/O-bound work use `perf record -e sched:sched_switch` (off-CPU), `offcputime` from bcc, or a wall-clock profiler like `py-spy record --idle` and Go's `pprof` with `-seconds` on a live server.
- **Differential flame graphs** are the highest-value view for a change: `flamegraphdiff` or `difffolded.pl` shows red for new cost and blue for removed cost, which is exactly the review artifact for a performance PR.
- **Inlining hides the leaf.** In Rust and C++ release builds, the widest frame may be the caller because everything was inlined into it. Build with `debug = true` and `-g` to get names back, and accept some distortion from the missing inlining.

## Benchmarking without lying

| Trap | What happens | Fix |
|---|---|---|
| Warm-up ignored | JIT-compiled languages look 10× slower than they are | discard the first N iterations; `-warmup`/`-w` flags exist in most harnesses |
| Dead-code elimination | the compiler removes the work you timed | consume the result (`black_box`, sum and print, write to a sink) |
| Unrealistic data | 100 rows, all in cache | production-sized, production-shaped data |
| Single run | noise dominates | run N times, report median and p95, and the spread |
| Shared machine | other load pollutes | pin CPU (`taskset -c 2`), quiet the machine, report variance |
| Measuring the wrong thing | timing the HTTP client, not the query | time the smallest unit that matters, then the whole path separately |
| Comparing across versions | dependency or hardware changed too | same environment, one variable |
| Timer resolution | sub-microsecond differences are clock noise | time a loop of K iterations and divide, or use a monotonic clock |
| Container CPU limits | `nproc` lies, the quota is 0.5 core | check `cat /sys/fs/cgroup/cpu.max` before trusting any parallel number |

Tools that get this right, with the exact invocation:

```bash
hyperfine --warmup 3 --runs 20 'old_binary' 'new_binary'        # CLI tools
hyperfine --warmup 3 --prepare 'sync; echo 3 | sudo tee /proc/sys/vm/drop_caches' './bin'
go test -bench=. -benchmem -count=10 -cpuprofile cpu.out        # Go, 10 runs
cargo bench                                                     # criterion: reports median, MAD, outliers
python -m pytest --benchmark-min-rounds=10 --benchmark-autosave # pytest-benchmark
npx vitest bench --run                                          # vitest bench mode
```

`hyperfine` prints a mean, a standard deviation, a min/max, and a relative comparison with an outlier warning — read the "times faster" line only if the ranges do not overlap. Criterion prints `change: [-2.1% -0.4% +1.2%] (p = 0.42 > 0.05)` and tells you plainly when a difference is not significant; believe it when it says so.

For JVM work, JMH is not optional. `@Benchmark` with `@Fork(2)`, `@Warmup(iterations = 5)`, `@Measurement(iterations = 10)`, `@BenchmarkMode(Mode.AverageTime)` and `@State(Scope.Thread)`, run via `java -jar benchmarks.jar -rf json`. A hand-rolled `System.nanoTime()` loop in Java measures the JIT, not your code.

## Fixing, by bottleneck

| Bottleneck | Fix |
|---|---|
| N+1 queries | batch or join, eager load, `IN (...)` instead of a query per id; verify the count per request drops |
| Missing index | add the index the query plan wants; check with `EXPLAIN (ANALYZE, BUFFERS)` before and after |
| Repeated work | cache with a correct key and a bound; memoise pure functions |
| Big payloads | paginate, project only needed fields, compress, stream instead of buffering |
| String building | a builder or `join`; `String::with_capacity`, `strings.Builder` with `Grow` |
| Repeated allocation | reuse buffers, arena or pool, avoid intermediate collections |
| Lock contention | finer locks, per-key sharding, lock-free read paths, immutable snapshots |
| Cold start | keep-warm, smaller dependency graph, lazy init off the critical path |
| Serialisation | fewer round trips and a faster format before a faster library |
| CPU-bound hot loop | better algorithm first, then vectorisation/SIMD, then a faster language |
| Chatty network | connection reuse, HTTP/2, batching, colocating the services |
| GC pauses | reduce allocation rate, not the heap size; a bigger heap makes pauses rarer and longer |

**Algorithm before micro-optimisation.** Replacing an O(n²) scan with a hash set beats every instruction-level trick you will ever apply. The corollary: check the data structure's complexity in the language you are actually using. A `list.contains` in Python is a linear scan; the equivalent in Go over a `map` is not; `Vec::contains` in Rust is linear while `HashSet` is not.

A worked instance of "fix the class, not the instance": a report endpoint at 4.2 s. The profile showed 3.1 s under the ORM, spread over 480 small frames. Not one slow query — 480 queries, one per row, each 6 ms. The fix was one eager-load directive, 480 queries became 3, and the endpoint went to 180 ms. No amount of tuning any single 6 ms query would have found that.

## Caching, honestly

A cache adds a correctness problem in exchange for speed. Before adding one, answer all five:

1. **What is the key?** Every dimension that changes the result — user, tenant, locale, feature flag, permission, version of the underlying data. A key missing one dimension serves another user's data, which is an incident, not a slowdown.
2. **How is it invalidated?** TTL, write-through, event-driven, or versioned keys. "It expires eventually" is an answer only if staleness is harmless.
3. **What happens when it is cold?** A cache that must be warm to survive traffic is a dependency, not an optimisation. Check the cold-start latency and the stampede behaviour.
4. **Is it bounded?** An unbounded dict keyed by user input is a memory leak with extra steps. Set a max size and an eviction policy.
5. **Can a stale value cause a wrong charge, a wrong permission, or a wrong report?** If yes, the cache needs invalidation on write, not a TTL.

If you cannot answer all five, fix the query instead.

Two failure modes worth naming because they are common and invisible in a local test:

- **Stampede.** The key expires, 500 concurrent requests all miss, and all 500 hit the database. Fixes: a per-key lock with a single flight, jittered TTLs, or serving stale-while-revalidate.
- **Negative caching.** Caching "not found" is often the highest-value cache (it stops a scanner from hammering the DB), but it must be shorter-lived than positive entries and must be invalidated when the object is created.

## The production view

In a running system, measure what the user feels:

- **p50 / p95 / p99 latency**, not the mean. A mean hides the users who leave.
- **Throughput vs concurrency** — find the knee, where latency starts climbing super-linearly.
- **Error rate and saturation** — CPU, memory, connections, queue depth, GC time.
- **Traces** — one slow request, end to end, with the time in each span. This answers "which hop" in seconds.

Two checklists keep a dashboard honest. **RED** for request-driven services: Rate, Errors, Duration — per endpoint, with percentiles. **USE** for resources: Utilisation, Saturation, Errors — per CPU, disk, network interface, connection pool. A dashboard with only CPU graphs answers the question nobody asked.

Load test with `k6`, `wrk`, `hey`, `vegeta`, or `locust` at realistic concurrency and data, and watch the p99 — that is the number that decides whether the change was worth it.

```bash
k6 run --vus 50 --duration 5m script.js        # VUs and duration, ramp in the script
wrk -t4 -c100 -d30s --latency http://localhost:8080/api   # prints p50/p75/p90/p99
hey -z 30s -c 100 http://localhost:8080/api
```

Read the load test's own numbers with the same suspicion as a microbenchmark. A test where the client is the bottleneck measures the client; check client CPU during the run. A test with 10 ms think time measures a different system than one with none.

Alert on the p99 and on saturation, not on the mean. A mean-latency alert fires after users have already left, and it fires on partial outages where half the requests fail fast and the other half are fine.

## A worked example

A Node service, "the API is slow". Two hours, in order.

```text
1  target      p95 < 200 ms for GET /orders at 50 concurrent users
2  baseline    k6, 50 VUs, 5 min: p50 90 ms, p95 1,340 ms, p99 2,800 ms, 0.2% errors
3  where       clinic doctor -- node server.js  -> "I/O bound, event loop fine"
               the event loop was not blocked; the time was in waiting
4  profile     node --cpu-prof on a single slow request: 71% in pg client parse
5  hypothesis  N+1: one query per order line
6  check       SELECT count(*) FROM pg_stat_statements WHERE query LIKE '%order_lines%'
               -> 1.2M calls/hour, mean 1.1 ms. 480 calls per request.
7  fix         one eager load; 480 queries -> 3
8  prove       same k6 script: p95 210 ms, p99 380 ms, 0 errors
9  guard       CI test asserting query count per request <= 5 (django-assert-num-queries
               equivalent; in Node, a pg client wrapper that counts)
```

The finding that mattered was step 6 — a database-level call count, not a flame graph. The flame graph only told us where to look.

The second example is the counter-case: a Rust CLI whose JSON parse was 2% of runtime and whose output formatting was 55%. `perf record -g` put the widest frame in `core::fmt`. The fix was writing into a pre-allocated `String` with `write!` instead of `format!` per row, plus one `BufWriter`. Wall time went from 8.4 s to 3.1 s on a 2 GB input. Both cases share the shape: the profile named a function nobody suspected, and the fix was small.

## What to record

A performance note that a reviewer can trust:

```text
Target      p95 < 200 ms at 50 concurrent users, GET /orders
Baseline    p50 90 / p95 1340 / p99 2800 ms, 0.2% errors, 5-min k6 run
Environment 4 vCPU / 8 GB, Node 22.11, Postgres 16.2, same host, same dataset
Bottleneck  480 queries per request (N+1), 71% of request CPU in query parse
Change      single eager load in the orders query
Result      p50 85 / p95 210 / p99 380 ms, 0 errors, same script
Not proven  behaviour under 200 concurrent users; no soak test; cold cache
Guard       CI assertion on queries-per-request, alert on p99 > 500 ms
```

The "not proven" line is the one that prevents the follow-up incident. Every performance change has a load level beyond which it has not been tested; say which.

## When to stop

Performance work has diminishing returns and a real cost in complexity, cache coherence, and review time.

Stop when:

- **The target is met at the target load.** Optimising past the requirement is spending risk for a number nobody measures. Note the headroom and move on.
- **The remaining cost is a constant factor in a dependency.** You can shard it, cache it, or replace it — all of which are architecture decisions, not optimisations. Escalate rather than sneak in.
- **The next win requires a correctness trade-off** — a weaker consistency model, a stale read, an approximation. That decision belongs to whoever owns the product, and it should be written down.
- **The fix is a rewrite of a hot module in another language.** Sometimes correct, never a "small optimisation". Cost it honestly: build, deploy, on-call, hiring.
- **You cannot measure it reliably in the environment you have.** Say so. "Cannot measure p99 here; needs a staging environment with production-sized data" is a valid, complete finding.

And the rule that outranks all of these: **never trade correctness for speed without saying so.** The fastest wrong answer is still wrong, and a cache that serves a stale permission is a security bug wearing a performance badge.
