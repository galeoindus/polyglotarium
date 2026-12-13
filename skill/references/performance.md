# Performance

Measure first. Every unmeasured optimisation is a guess with a maintenance cost.

## The order of work

1. **Define the target in user terms** — "product page under 300 ms at p95", not "make it faster".
2. **Measure the baseline** with a profiler, a trace or a query plan.
3. **Find the dominant cost** — usually one of five: a query, an allocation, a network call, a lock, a serialisation.
4. **Fix that one thing.**
5. **Measure again** with the same method, and record both numbers.

## The five costs that dominate

| Cost | Symptom | Fix |
|---|---|---|
| N+1 queries | Time grows with row count | Join or batch |
| Missing index | A scan where a seek belongs | Index the predicate |
| Allocation churn | GC pauses, flat CPU | Reuse buffers, avoid copies |
| Chatty network | Latency sums across calls | Batch, cache, or move the call |
| Lock contention | Throughput flat as cores grow | Shard, queue, or go lock-free |

## Complexity you should recognise on sight

- A loop inside a loop over the same collection — O(n²).
- A `find` inside a `map` — O(n·m).
- Sorting inside a loop.
- Re-computing an invariant per iteration.
- Loading a whole table to count it.

## Caching

Cache last, and only what you measured. Every cache is a consistency bug with a delay. If you add one: name the key, name the invalidation, name the staleness you accept.

## Before you claim it is faster

- [ ] Baseline recorded, with the method
- [ ] The change measured with the same method
- [ ] The p95 improved, not just the average
- [ ] No new failure mode introduced (memory, staleness, contention)
- [ ] The numbers are in the reply, not "should be faster"
