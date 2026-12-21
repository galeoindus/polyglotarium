# Concurrency and Memory

Concurrency bugs are the ones that survive review, pass tests, and then corrupt data at 3 a.m. Memory bugs are the ones that turn a slow leak into an outage. Both are largely findable by method, not luck.

## Part 1 — Concurrency

### The only three questions

For every piece of shared state, answer:

1. **Who writes it?** Name every writer. If the answer is "many threads", you need a mechanism, not a comment.
2. **Is it atomic?** Is the read-modify-write one indivisible operation, or can another thread interleave between the read and the write?
3. **What is the invariant?** State the rule that must always hold ("balance never negative", "queue length <= N"). Every lock exists to protect an invariant; a lock without a named invariant is either useless or hiding a design problem.

### The classic defects

| Defect | Mechanism | Fix |
|---|---|---|
| Lost update | read, modify, write without a lock | atomic increment, `UPDATE ... SET x = x + 1`, CAS loop |
| Check-then-act (TOCTOU) | `if not exists: create` | unique constraint, `INSERT ... ON CONFLICT`, `O_EXCL` |
| Non-atomic compound update | two fields updated separately | one transaction, one lock, one message |
| Double-checked locking done wrong | the object escapes before it is initialised | use the language's once/lazy primitive (`OnceLock`, `Lazy`, `sync.Once`) |
| Deadlock | two locks, two orders | one global lock order; never call out while holding a lock; timeouts as a net |
| Livelock / starvation | threads retry forever | bounded retries with jitter, fair queues |
| False sharing | adjacent hot fields on one cache line | pad, separate, or per-thread accumulators |
| Publication without a barrier | a reader sees a half-built object | proper synchronisation or an immutable object |
| Concurrent modification | iterating while another thread mutates | snapshot, copy-on-write, or a concurrent collection |

### Memory models, in one paragraph each

- **Java / C# / Go / Rust**: a data race is undefined behaviour (Go says "may crash"). Synchronisation establishes happens-before; without it, the compiler and CPU may reorder. In practice: use the language's provided primitives, and never assume a write becomes visible "soon".
- **Python / Ruby (CPython, MRI)**: a global interpreter lock makes single bytecodes atomic, which tempts people into believing `x += 1` is safe. It is not — the read, add and write are separate. Use `threading.Lock` or a queue. CPU-bound work needs processes, not threads.
- **JavaScript / Node**: one thread, so no data races — but any long synchronous block stalls every request, and shared state across `await` points can still interleave logically. Assume anything can change across an `await`.
- **C / C++**: no safety net. `std::atomic` for scalars, mutex for invariants, and the thread sanitizer is the only practical way to find races.

### Async and await traps

```python
# wrong: blocks the whole event loop
async def handler():
    time.sleep(2)                 # use asyncio.sleep
    data = open("big.csv").read() # use aiofiles / run_in_executor

# wrong: unbounded concurrency, melts the downstream
await asyncio.gather(*[fetch(u) for u in million_urls])   # use a Semaphore

# wrong: fire and forget — the exception vanishes
asyncio.create_task(work())      # keep a reference, add a done-callback that logs

# wrong: shared mutable state across awaits
async def add(item):
    self.items.append(item)      # fine
    await self.flush()           # another coroutine may run here
    self.items.clear()           # ← may clear items added by the other one
```

Rules: never block the loop; bound concurrency with a semaphore or a pool; always await what you create; hold no lock across an `await` unless the lock is async-aware; make the state you read after an `await` a local copy taken before it.

### Threads vs processes vs tasks — choosing

| Workload | Use |
|---|---|
| I/O-bound, many concurrent (HTTP, DB) | async tasks (Python/JS/Rust/Go) or a thread pool |
| CPU-bound | processes (Python/Ruby), native threads (Go/Java/Rust/C++), or a worker service |
| Mixed | separate the CPU part into a pool, keep the loop responsive |
| Long-running background | a queue plus workers, never a request handler |

### Testing concurrency

- **Stress**: run the operation 1,000× with 8–64 workers and assert the final invariant. Failures that need contention will not appear in a single run.
- **Sanitizers**: `-fsanitize=thread`, `go test -race`, `cargo +nightly miri` for unsafe code. Run the whole suite under them.
- **Deterministic schedulers**: inject a sleep or a barrier between the suspicious lines; if the test now fails, you have found the interleaving.
- **Model the invariant, not the schedule**: assert `sum(balances) == initial` after a storm of transfers.
- **Instrument**: monotonic timestamps plus thread/goroutine ids in logs. Interleaving becomes visible.

### Diagnosing a hang

1. `top -H` — is it spinning (CPU) or waiting (no CPU)? Waiting means a lock, a socket, or a join.
2. Dump every thread: `jstack <pid>`, `py-spy dump --pid`, `dotnet-stack`, `kill -QUIT` (Go prints all goroutines), `gdb -p <pid> -ex "thread apply all bt"`.
3. Look for two threads each waiting on a lock the other holds. That is the deadlock; the fix is the ordering.
4. If all threads wait on a socket, it is a network timeout, not a lock. Check `ss -tpn`.

## Part 2 — Memory

### Leak vs growth vs bloat

- **Leak**: memory rises and never returns, monotonically, even when idle. In a GC language, an object is still reachable from a root (a global cache, a listener, a closure, a thread-local).
- **Growth**: rises with load and settles when load stops — often fine, but check the ceiling.
- **Bloat**: constant high usage from data structure choices (a dict of dicts for 10M rows).

Diagnose by taking a heap snapshot at T1 and T2 with the same load and diffing object counts by type. The type whose count grew is the leak.

### Where leaks come from, in every language

| Source | Example | Fix |
|---|---|---|
| Unbounded cache / map | `results[key] = value` forever | LRU with a max size, TTL |
| Listener / subscription not removed | `emitter.on(...)` per request | remove on teardown, use weak refs |
| Closure capturing a large object | a callback holding `this` forever | null out, or narrow the capture |
| Thread-local accumulation | per-request data in a thread pool | clear per task |
| Global registry | `_instances.append(self)` | explicit lifecycle |
| Native resource in a wrapper | a DB cursor, a file handle | `defer`/`with`/`try-finally` |
| C: allocation without free on the error path | `if (err) return -1;` before `free` | single exit, or `goto cleanup` |
| C++: `new` without ownership | a raw pointer in a vector | `unique_ptr`, RAII |
| Rust: `Rc` cycle | two nodes pointing at each other | `Weak` for the back edge |
| Java: `static` collection | a cache that is never evicted | bounded cache, weak keys |

### Per-language memory tools

| Language | Snapshot | Leak detection |
|---|---|---|
| Python | `tracemalloc`, `memray`, `objgraph` | `tracemalloc` diff; `gc.get_referrers` on the growing type |
| Java | heap dump (`jmap -dump`), Eclipse MAT | dominator tree in MAT |
| .NET | `dotnet-gcdump`, `dotnet-dump` | `dotnet-counters` growth, then dump |
| Go | `pprof` `-alloc_space`, `-inuse_space` | `go tool pprof` diff of two snapshots |
| Node | `--inspect` heap snapshot, `heapdump` | compare two snapshots, sort by "retained size" |
| C/C++ | `valgrind --leak-check=full`, ASan `detect_leaks` | valgrind for the allocation stack |
| Rust | `heaptrack`, `dhat`, `RUSTFLAGS=-Zsanitizer` | `dhat` in tests |
| Ruby | `ObjectSpace`, `memory_profiler` | count by class between two points |

### Containers and limits

- `OOMKilled` in a container is not a leak by definition: check the limit versus the working set. A JVM or Go service sized for 4 GB in a 512 MB container will be killed on start.
- Set the runtime's heap awareness: `-XX:MaxRAMPercentage`, `GOMEMLIMIT`, `--max-old-space-size`.
- Watch RSS, not just heap. Native allocations, thread stacks (1 MB each by default) and mmap'd files are invisible to the heap graph. A thousand threads is a gigabyte of stacks.

### The memory-discipline checklist

1. Every acquisition has a release on **every** path, including the error path.
2. Every cache is bounded and has an eviction rule.
3. Every listener/subscription has a matching removal in teardown.
4. Every buffer has a maximum; every queue has a policy for overflow.
5. Every large object has an owner whose lifetime is clear.
6. Nothing grows with request count except metrics with a fixed cardinality.
