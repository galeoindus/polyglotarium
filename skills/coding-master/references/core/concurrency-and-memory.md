# Concurrency and Memory

Concurrency bugs are the ones that survive review, pass tests, and then corrupt data at 3 a.m. Memory bugs are the ones that turn a slow leak into an outage. Both are largely findable by method, not luck.

The shared reason they escape: neither is visible in a single execution. A concurrency bug needs a particular interleaving; a leak needs hours. Every technique below is a way to make the invisible case happen on purpose, or to make it observable when it does.

## Part 1 — Concurrency

### The only three questions

For every piece of shared state, answer:

1. **Who writes it?** Name every writer. If the answer is "many threads", you need a mechanism, not a comment.
2. **Is it atomic?** Is the read-modify-write one indivisible operation, or can another thread interleave between the read and the write?
3. **What is the invariant?** State the rule that must always hold ("balance never negative", "queue length <= N", "the map's keys and the index agree"). Every lock exists to protect an invariant; a lock without a named invariant is either useless or hiding a design problem.

If you cannot answer all three for a field, that field is the bug you will spend a weekend on. Writing the answers in a comment above the field is not ceremony — it is the only thing that stops the next person from adding a lock-free write.

### The classic defects

| Defect | Mechanism | Fix |
|---|---|---|
| Lost update | read, modify, write without a lock | atomic increment, `UPDATE ... SET x = x + 1`, CAS loop |
| Check-then-act (TOCTOU) | `if not exists: create` | unique constraint, `INSERT ... ON CONFLICT`, `O_EXCL` |
| Non-atomic compound update | two fields updated separately | one transaction, one lock, one message |
| Double-checked locking done wrong | the object escapes before it is initialised | use the language's once/lazy primitive (`OnceLock`, `Lazy`, `sync.Once`, `functools.cache`) |
| Deadlock | two locks, two orders | one global lock order; never call out while holding a lock; timeouts as a net |
| Livelock / starvation | threads retry forever, or one never wins | bounded retries with jitter, fair queues |
| False sharing | adjacent hot fields on one 64-byte cache line | pad, separate, or per-thread accumulators |
| Publication without a barrier | a reader sees a half-built object | proper synchronisation or an immutable object |
| Concurrent modification | iterating while another thread mutates | snapshot, copy-on-write, or a concurrent collection |
| Unbounded fan-out | one task per item, thousands at once | semaphore, worker pool, bounded queue |
| Lock held across I/O | latency multiplies under contention | narrow the critical section to the mutation only |

Two of these deserve a concrete shape, because they are the ones people believe they have handled.

```python
# Lost update, the version that looks atomic and is not
counter = 0
def increment():
    global counter
    counter += 1        # LOAD counter; ADD 1; STORE counter — three bytecodes

# Under CPython, a thread switch can occur between any two bytecodes, so N
# threads x M increments reliably loses some. Fix:
_lock = threading.Lock()
def increment():
    global counter
    with _lock:
        counter += 1
# or, for a plain integer in one process, itertools.count().__next__ is atomic.
```

```sql
-- Lost update at the database, where the lock is a transaction
UPDATE accounts SET balance = balance - 100 WHERE id = 1;  -- atomic, fine
-- but this is not:
SELECT balance FROM accounts WHERE id = 1;   -- app reads 500
UPDATE accounts SET balance = 400 WHERE id = 1;  -- app writes 500-100, ignoring a concurrent 50
-- fix: UPDATE ... SET balance = balance - 100 WHERE id = 1 AND balance >= 100;
-- and check the affected-row count. Zero rows means the guard fired.
```

### Memory models, in one paragraph each

- **Java / C# / Go / Rust**: a data race is undefined behaviour (Go says "may crash"; Rust refuses to compile it in safe code). Synchronisation establishes happens-before; without it, the compiler and CPU may reorder. Java's model is JSR-133 (since Java 5) and `volatile` gives visibility plus ordering but not atomicity of compound operations; `java.util.concurrent.atomic` gives the atomics. In practice: use the language's provided primitives, and never assume a write becomes visible "soon".
- **Python / Ruby (CPython, MRI)**: a global interpreter lock makes single bytecodes atomic, which tempts people into believing `x += 1` is safe. It is not — the read, add and write are separate. Use `threading.Lock` or a queue. CPU-bound work needs processes, not threads. CPython 3.13 (2024) ships an experimental free-threaded build with no GIL; if you are on it, the "bytecodes are atomic" assumption is gone entirely, so write as if the GIL were absent.
- **JavaScript / Node**: one thread per isolate, so no data races on ordinary objects — but any long synchronous block stalls every request, and shared state across `await` points can still interleave logically. Assume anything can change across an `await`. `worker_threads` reintroduces real sharing via `SharedArrayBuffer` and `Atomics`.
- **C / C++**: no safety net. `std::atomic` for scalars, a mutex for invariants, and the thread sanitizer is the only practical way to find races. The C++11 memory model (`memory_order_*`) is where people write bugs they cannot see; default to `seq_cst` until a profile says otherwise.

### Async and await traps

```python
# wrong: blocks the whole event loop
async def handler():
    time.sleep(2)                  # use asyncio.sleep
    data = open("big.csv").read()  # use aiofiles, or loop.run_in_executor

# wrong: unbounded concurrency, melts the downstream
await asyncio.gather(*[fetch(u) for u in million_urls])   # use a Semaphore

# wrong: fire and forget — the exception vanishes
asyncio.create_task(work())        # keep a reference; add a done-callback that logs

# wrong: shared mutable state across awaits
async def add(item):
    self.items.append(item)        # fine
    await self.flush()             # another coroutine may run here
    self.items.clear()             # <- may clear items added by the other one

# right: bound it, and take a local snapshot before any await
sem = asyncio.Semaphore(20)
async def fetch_all(urls):
    async def one(u):
        async with sem:
            return await fetch(u)
    async with asyncio.TaskGroup() as tg:            # Python 3.11+
        tasks = [tg.create_task(one(u)) for u in urls]
    return [t.result() for t in tasks]
```

Rules: never block the loop; bound concurrency with a semaphore or a pool; always await what you create, or keep a strong reference and attach an error handler; hold no lock across an `await` unless the lock is async-aware (`asyncio.Lock`, not `threading.Lock`); make the state you read after an `await` a local copy taken before it.

The same four traps in other runtimes:

- **Node**: `await` inside a `for` loop serialises what should be parallel; `Promise.all` over an unbounded list does the opposite. `fs.readFileSync` in a request handler is the blocking-the-loop case. `p-limit` or a semaphore for bounds.
- **Go**: goroutines are cheap, so `for { go f() }` over an unbounded input is the fan-out bug. `errgroup.Group` with `SetLimit` is the idiom; `context` carries cancellation and deadline. A leaked goroutine blocked on a channel send is the Go memory leak.
- **Rust (tokio)**: `tokio::spawn` requires `'static`; holding a `std::sync::Mutex` across `.await` is a compile error in most cases, which is the type system doing you a favour. `tokio::select!` dropping a future mid-flight is a cancellation-safety question to check per future.
- **Java**: virtual threads (final in Java 21, 2023) make blocking code cheap, but `synchronized` blocks pin the carrier thread; use `ReentrantLock`. Structured concurrency (`StructuredTaskScope`) is still preview as of JDK 24, so check the release notes for the version you target.

### Threads vs processes vs tasks — choosing

| Workload | Use |
|---|---|
| I/O-bound, many concurrent (HTTP, DB) | async tasks (Python/JS/Rust/Go) or a thread pool |
| CPU-bound | processes (Python/Ruby), native threads (Go/Java/Rust/C++), or a worker service |
| Mixed | separate the CPU part into a pool, keep the loop responsive |
| Long-running background | a queue plus workers, never a request handler |
| Bursty fan-out to one dependency | a bounded queue with a concurrency limit, sized to the dependency's limit |

The table hides one decision that matters more than the runtime: **where the concurrency limit lives**. If the limit is in the client library and every service sets it independently, the aggregate load on the downstream is the sum, which is how a 200-connection pool becomes 2,000 connections at the database. The limit belongs at the call site, sized against the dependency's capacity, and documented next to the connection string.

## Reading a stack dump

A hang or a stall is diagnosed from a dump of every thread, taken twice a few seconds apart. The difference between the two tells you whether threads are moving.

```bash
# Take it
jstack -l <pid> > /tmp/dump1.txt              # JVM; -l adds lock info
py-spy dump --pid <pid>                        # Python; also py-spy top for a live view
dotnet-stack report -p <pid>                   # .NET
kill -QUIT <pid>                               # Go: prints all goroutines to stderr
gdb -p <pid> -batch -ex "thread apply all bt"  # C/C++/Rust; or `eu-stack -p <pid>`
node --inspect ... then `kill -USR1` for the inspector, or `node --stack-trace-limit`

# Then look for the pattern
rg -n 'BLOCKED|WAITING|parking to wait' /tmp/dump1.txt
rg -c 'at java.lang.Object.wait' /tmp/dump1.txt   # many waiters = one lock
```

How to read it:

1. `top -H` first — is the process spinning (CPU pegged) or waiting (no CPU)? Spinning with no progress is a livelock or a busy-wait; zero CPU is a lock, a socket, or a join.
2. Find the threads that are all waiting on the *same* monitor or mutex. Two threads each holding one lock and waiting on the other is the deadlock; the fix is the ordering, and the dump names both frames.
3. If every worker waits on a socket read, it is a network timeout, not a lock. `ss -tpn | head -30` shows the connections and their states; a wall of `SYN-SENT` is a downstream that is not answering.
4. If one thread is in `epoll_wait` and nothing else is running, the work is not there — check the producer, not the consumer.
5. Take the second dump. Same frames in the same place after five seconds means genuinely stuck; different frames means slow, not hung.

For a bug that is genuinely nondeterministic, `rr record ./bin` then `rr replay` gives reverse execution: you can step backwards from the crash to the write that caused it. It is Linux-x86-64 only, and it is the only tool that makes a heisenbug debuggable after the fact.

## Sizing pools with arithmetic

Most "concurrency problems" in production are sizing problems, and they have an answer:

```text
Little's law:  concurrency = throughput x latency
Example:       200 req/s x 0.05 s = 10 in flight. A pool of 10 is enough.
               200 req/s x 0.5 s  = 100 in flight. A pool of 10 queues 90.
```

- A pool smaller than `throughput x latency` is a queue, and the queue is where your latency goes.
- A pool much larger than it does not help; it moves the queue to the downstream, where it is invisible to you and fatal to them.
- For a database, the useful ceiling is roughly `cores x 2` on the DB host for CPU-bound queries, and it does not scale with your app's replica count. Ten app replicas with a 20-connection pool each is 200 connections to a database that wants 32.
- `HikariCP` (Java), `pgxpool` (Go), `SQLAlchemy` pool, and `node-postgres` pool all default to 10 connections; check the default before assuming it was chosen.
- Thread stacks are not free: Linux pthread default is 8 MB of virtual address space (1 MB resident-ish, `ulimit -s` sets it), JVM `-Xss` defaults to 1 MB per platform thread, and a Go goroutine starts at 2 KB and grows. Ten thousand platform threads is 10 GB of stack reservation; ten thousand goroutines is 20 MB.

## A worked example: the double charge

A payment service charges some customers twice, about once in 3,000 requests, only under load. Nobody can reproduce it locally.

```python
# The handler, abridged
async def charge(order_id, amount):
    order = await db.get_order(order_id)
    if order.status == "paid":            # (1) check
        return {"ok": True}
    result = await gateway.charge(amount) # (2) await: the loop runs other tasks here
    await db.set_status(order_id, "paid") # (3) act
    return result
```

Trace it: two retries of the same request arrive within 20 ms (the client's timeout is short and the gateway is slow). Both read `status == "pending"` at (1), because the first has not reached (3) yet. Both call the gateway. Both mark paid. The customer is charged twice.

This is check-then-act, and it is a concurrency defect even though there is one thread — the `await` at (2) is the interleaving point. The fix is not a lock in the process, because there are four replicas:

```python
# Fix 1: an idempotency key at the gateway, derived from the order, so the
# second call is deduplicated by the provider.
await gateway.charge(amount, idempotency_key=f"order-{order_id}")

# Fix 2: a conditional write that claims the order atomically.
claimed = await db.execute(
    "UPDATE orders SET status='charging' WHERE id=$1 AND status='pending'", order_id)
if claimed.rowcount == 0:
    return {"ok": True}   # someone else is charging it
```

Both, ideally: the conditional write stops the duplicate call, the idempotency key protects against a crash between the write and the response. What does *not* fix it: a `asyncio.Lock` keyed by order id in one process (the retries may land on different replicas), and a longer client timeout (reduces the rate, does not remove the case).

How the test proves it: a stress test that fires the same `order_id` 50 times concurrently from 8 workers, asserting the gateway mock recorded exactly one charge. Before the fix, it fails on about 1 run in 20. That flakiness is the bug, made visible on demand — and it is the test that goes in the suite, not a note in a document.

## Part 2 — Memory

### Leak vs growth vs bloat

- **Leak**: memory rises and never returns, monotonically, even when idle. In a GC language, an object is still reachable from a root (a global cache, a listener, a closure, a thread-local). The tell is the idle case: no traffic, still climbing.
- **Growth**: rises with load and settles when load stops — often fine, but check the ceiling. The tell is a sawtooth that returns to a higher baseline after each peak.
- **Bloat**: constant high usage from data structure choices (a dict of dicts for 10M rows, a 64-byte header per 8-byte value, a full string copy per log line). The tell is a flat line at an amount that is too high for the data.
- **Fragmentation**: the allocator holds memory the program cannot use. RSS stays high after a peak even though the heap is mostly empty. Common in glibc malloc with many arenas, and in long-lived processes with mixed allocation sizes.

Diagnose by taking a heap snapshot at T1 and T2 with the same load and diffing object counts by type. The type whose count grew is the leak. The type whose count is stable but whose retained size is huge is the bloat.

```bash
# RSS versus heap: the first question, always
ps -o pid,rss,vsz,nlwp,cmd -p <pid>
cat /sys/fs/cgroup/memory.current 2>/dev/null   # container working set
cat /proc/<pid>/status | rg 'VmRSS|VmSwap|Threads'
```

If RSS grows and the heap does not, it is native allocation, thread stacks, mmap'd files, or fragmentation — and no heap snapshot will show it.

### Where leaks come from, in every language

| Source | Example | Fix |
|---|---|---|
| Unbounded cache / map | `results[key] = value` forever | LRU with a max size, TTL |
| Listener / subscription not removed | `emitter.on(...)` per request | remove on teardown, use weak refs |
| Closure capturing a large object | a callback holding `this` forever | null out, or narrow the capture |
| Thread-local accumulation | per-request data in a pooled thread | clear per task |
| Global registry | `_instances.append(self)` | explicit lifecycle |
| Native resource in a wrapper | a DB cursor, a file handle | `defer`/`with`/`try-finally` |
| C: allocation without free on the error path | `if (err) return -1;` before `free` | single exit, or `goto cleanup` |
| C++: `new` without ownership | a raw pointer in a vector | `unique_ptr`, RAII |
| Rust: `Rc` cycle | two nodes pointing at each other | `Weak` for the back edge |
| Java: `static` collection | a cache that is never evicted | bounded cache, weak keys |
| Go: leaked goroutine | blocked forever on a channel send | `context` cancellation, buffered channel, close |
| Node: unresolved promise chain | a listener on a long-lived emitter per request | remove on `res.on('finish')` |
| Python: exception traceback | a stored exception holds its frames and locals | store `str(e)`, not `e` |
| Python: `functools.lru_cache` on a method | keyed on `self`, so instances never die | cache on a module function, or bound `maxsize` |

The Go goroutine case is worth its own line because it is invisible in a heap graph: a goroutine blocked on an unbuffered channel send holds its stack and everything it references. `runtime.NumGoroutine()` exposed as a metric catches it in a day.

### Per-language memory tools

| Language | Snapshot | Leak detection |
|---|---|---|
| Python | `tracemalloc`, `memray`, `objgraph` | `tracemalloc` diff between two points; `gc.get_referrers` on the growing type; `memray flamegraph` for allocation sites |
| Java | heap dump (`jmap -dump:live,format=b,file=heap.hprof`), Eclipse MAT, `jcmd GC.heap_info` | dominator tree in MAT; the "Leak Suspects" report names the retaining path |
| .NET | `dotnet-gcdump`, `dotnet-dump`, `dotnet-counters monitor` | counter growth, then a dump; `dotnet-dump analyze` with `dumpheap -stat` diffed |
| Go | `pprof` `-alloc_space`, `-inuse_space`, `-inuse_objects` | `go tool pprof -base snap1 snap2` of two heap profiles |
| Node | `--inspect` heap snapshot, `heapdump`, `process.memoryUsage()` | compare two snapshots in Chrome DevTools, sort by "retained size" |
| C / C++ | `valgrind --leak-check=full --show-leak-kinds=all`, ASan `detect_leaks=1` | valgrind gives the allocation stack; ASan is faster and needs a rebuild |
| Rust | `heaptrack`, `dhat`, `RUSTFLAGS=-Zsanitizer=address` | `dhat` in a test, or `dhat` heap profiler around a workload |
| Ruby | `ObjectSpace.each_object`, `memory_profiler`, `derailed_benchmarks` | count by class between two points |
| PHP | `memory_get_usage()`, `xhprof` | per-request peak is the useful number; PHP leaks are usually per-request |

Two habits that make any of these work: take the snapshot at a comparable point in the workload (same request count, same cache warmth), and diff rather than read. A single snapshot of 400,000 objects tells you nothing; the delta tells you everything.

### Containers and limits

- `OOMKilled` in a container is not a leak by definition: check the limit versus the working set. A JVM or Go service sized for 4 GB in a 512 MB container will be killed on start, and the exit code (137) is the only clue.
- Set the runtime's heap awareness: `-XX:MaxRAMPercentage=75`, `GOMEMLIMIT=800MiB` (Go 1.19+), `--max-old-space-size=384` for Node, `RUBY_GC_HEAP_GROWTH_FACTOR`. A runtime that cannot see the cgroup limit sizes itself against the host's total memory.
- Watch RSS, not just heap. Native allocations, thread stacks and mmap'd files are invisible to the heap graph. Thread stacks: 8 MB virtual per pthread on default Linux, 1 MB per JVM platform thread, 2 KB initial per goroutine.
- RSS that does not fall after a peak is often the allocator, not the program: glibc keeps freed memory in arenas. `MALLOC_ARENA_MAX=2` limits that; `jemalloc`/`mimalloc`/`tcmalloc` behave differently. Compare with `heap` before calling it a leak.
- Page cache counts in `memory.current` on cgroup v2 in some configurations; check `memory.stat` for `file` versus `anon` before concluding the process is using it.

### The memory-discipline checklist

1. Every acquisition has a release on **every** path, including the error path.
2. Every cache is bounded and has an eviction rule. "Bounded" means a number in the code, not a hope.
3. Every listener/subscription has a matching removal in teardown.
4. Every buffer has a maximum; every queue has a policy for overflow.
5. Every large object has an owner whose lifetime is clear.
6. Nothing grows with request count except metrics with a fixed cardinality.
7. Every goroutine, thread and task has a way to stop.

## What to record

Concurrency and memory findings are worthless without the conditions that produced them:

- **The interleaving, named.** "Two retries of the same order_id, both between the status read and the status write" is a finding; "race condition" is a category.
- **The load parameters** that reproduce it: concurrency, duration, data shape. A stress test that passes at 8 workers and fails at 64 needs the 64 written down.
- **The invariant you asserted**, verbatim, so the test can be re-derived.
- **For memory: the two snapshot points**, the object type, the count delta, and the retaining path. The path is the finding; the count is the evidence.
- **The limit and the measured working set**, for anything containerised.

## When to stop

- **Concurrency**: stop when the invariant is protected by a mechanism you can name, and a stress test that would have failed before now passes reliably. Chasing a 1-in-100,000 interleaving without a reproduction is guesswork; either add instrumentation that catches it in production (a counter for duplicate detections) or accept it explicitly.
- **Memory**: stop when the growth curve is flat under the production load shape for longer than the observed failure interval. A leak that doubles memory in 12 hours needs a 13-hour soak, not a 5-minute test.
- **Both**: hand back when the fix requires a redesign the user did not ask for — moving state out of the process, changing the consistency model, splitting a service. Propose it with the evidence; do not do it quietly.
