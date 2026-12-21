# Defect Taxonomy

The catalogue of defects that actually ship, language-independent. Each entry gives the mechanism, how it shows up in practice, how to find it mechanically, and the fix. Language-specific syntax for the same defect is in `../languages/<lang>.md`.

Use this file two ways: **hunting** (read the table, run the grep/scan for each class in the code you are reviewing) and **confirming** (a symptom arrives, match it to a class, then use that class's detection section).

## Quick index

| # | Class | Typical symptom |
|---|---|---|
| 1 | Off-by-one / boundary | works at n, breaks at 0 or last |
| 2 | Null / absent value | "cannot read property of null", NPE, `NoneType` |
| 3 | Uninitialised / default value | zero or empty where real data was expected |
| 4 | Type coercion | `"1" + 1`, `==` surprises, numeric strings |
| 5 | Integer range / overflow | wrong sign, huge number, silent wrap |
| 6 | Float precision | 0.1+0.2, money off by a paisa, `==` fails |
| 7 | Division by zero / modulo sign | crash or wrong sign |
| 8 | Aliasing / shared mutation | changing one thing changes another |
| 9 | Reference vs copy | caller's data mutated unexpectedly |
| 10 | Shallow copy of nested structure | edits leak into the "copy" |
| 11 | Mutable default argument | state persists across calls |
| 12 | Iterator invalidation | skipping elements, concurrent modification |
| 13 | Unbounded recursion | stack overflow |
| 14 | Resource leak | "too many open files", memory growth |
| 15 | Missing cleanup on error path | leak only under failure |
| 16 | Error swallowed | silent wrong result, no log |
| 17 | Wrong error propagation | success reported on failure |
| 18 | Check-then-act race (TOCTOU) | intermittent, file/permission related |
| 19 | Data race | intermittent corruption under load |
| 20 | Deadlock / livelock | hang with no CPU |
| 21 | Blocking the event loop | everything stalls under one slow call |
| 22 | Unbounded queue / backpressure | memory growth, latency cliff |
| 23 | Retry without idempotency | duplicates, double charges |
| 24 | Timezone / DST | off by 30/60/330 minutes |
| 25 | Date arithmetic | month-end, leap year, "1 month later" |
| 26 | Encoding | mojibake, truncation mid-character |
| 27 | Unicode length vs bytes | truncation breaks emoji/Indic text |
| 28 | Locale-dependent behaviour | sorting/parsing differs in CI |
| 29 | Comparison / identity | `==` vs `===`, `equals`, `is` |
| 30 | Hash / equals contract | key "disappears" from a map |
| 31 | Ordering assumption | map/set/dict order assumed stable |
| 32 | Caching | stale value, wrong key, unbounded growth |
| 33 | N+1 / quadratic | fast on 100 rows, dies on 100k |
| 34 | Path handling | Windows separators, traversal, absolute paths |
| 35 | Secrets and config baked in | key in repo, absolute path in prod |
| 36 | Dependency / supply chain | transitive break, typosquat |
| 37 | API contract drift | 400 from a call that "always worked" |
| 38 | Version skew | works on one machine only |
| 39 | Serialisation mismatch | missing field, type change, date format |
| 40 | Test that cannot fail | green suite, broken product |

---

## Group A — value and arithmetic

**1. Off-by-one.** Mechanism: an interval is treated as inclusive when it is exclusive, or the wrong end is dropped. Symptom: correct for the middle of the range, wrong at the first or last element. Find: for every loop and slice, write the four boundary cases (0, 1, n-1, n) and check the intent. Fix: prefer half-open ranges `[start, end)` everywhere, and use the language's iteration primitives over index arithmetic.

**2. Null / absent value.** Mechanism: a lookup, parse or optional field returns "nothing" and the caller assumes a value. Symptom: the crash is at the *use* site, the cause is at the *source*. Find: `grep -n "\.get(\|\[0\]\|!\.\|Optional\|?\.\|\->"` and check each. Fix: make absence explicit in the type (`Option`, `Optional`, `?`, a sentinel-free `Result`), handle it at the boundary where it enters the program, and never use `!`/`!!`/`assert` to silence a real absence.

**3. Uninitialised / default value.** Mechanism: a struct field, class attribute or DB column defaults to `0`, `""`, `false`, `null` and nobody notices because the happy path fills it. Symptom: zero counts, empty strings, "false" where the truth was unknown. Find: search for bare declarations and for schema columns without `NOT NULL`. Fix: distinguish "absent" from "zero"; require construction with all fields; make the DB column nullable or defaulted deliberately.

**4. Type coercion.** Mechanism: the language converts silently. `"5" * 2 == 10` in some, `"5" + 2 == "52"` in others; `0 == ""` is true in some. Symptom: comparisons that are always true, arithmetic on strings, sort orders that look random. Find: enable the strictest type checking available; grep for `==` in dynamically typed code. Fix: parse at the boundary into a real type, use strict equality, and type the whole path.

**5. Integer range / overflow.** Mechanism: fixed-width integer wraps or the value does not fit the chosen width. Symptom: negative counts, 4 billion where 100 was expected, `int` vs `int64` differences between 32-bit and 64-bit. Find: look at money, IDs, byte counts, timestamps; enable overflow checks (`-ftrapv`, `-fsanitize=signed-integer-overflow`, `RUSTFLAGS=-C overflow-checks=on`). Fix: pick a width from the domain (`u64`/`int64`/`BigInt`/`decimal`), and for money never use float.

**6. Float precision.** Mechanism: binary floating point cannot represent most decimals. Symptom: `0.1 + 0.2 != 0.3`, a total off by a paisa, equality tests that fail intermittently. Find: grep for float types on money/quantity fields. Fix: integer minor units or a decimal type for money; tolerance-based comparison for measurements; never compare floats with `==`.

**7. Division by zero and modulo sign.** Mechanism: a denominator that can be zero, or a negative operand where the language's `%` differs from mathematical modulo. Symptom: crash, `inf`/`NaN` propagation, wrong sign on negative offsets. Find: every `/` and `%`; check whether the denominator can be 0 or negative. Fix: guard explicitly and decide the business meaning of the zero case; use a `rem_euclid`/`floorMod` equivalent for negative modulo.

## Group B — objects, copies, lifetime

**8–9. Aliasing and reference semantics.** Mechanism: two names point at one object; one mutates and the other observes. Symptom: values change "by themselves", a function mutates its caller's data. Find: trace assignments of collections/objects, then grep for mutation methods on them. Fix: make ownership explicit — pass by value/copy at the boundary, return new objects instead of mutating inputs, and document which parameters are consumed.

**10. Shallow copy.** Mechanism: `copy`, `[:]`, `{...x}`, `Object.assign`, `list()` copies the container but shares the elements. Symptom: editing a nested field in the "copy" changes the original. Find: grep for shallow-copy idioms on nested structures. Fix: deep copy, or better, immutable data (persistent structures, `frozen`, `@dataclass(frozen=True)`).

**11. Mutable default argument.** Mechanism: the default is created once and shared. Symptom: values accumulate across unrelated calls. Find: `def f(x=[])`, `def f(x={})`, and their cousins in other languages (static initialisers, class-level mutable attributes). Fix: `None` sentinel and construct inside.

**12. Iterator invalidation.** Mechanism: the collection is modified while being iterated. Symptom: skipped elements, `ConcurrentModificationException`, wrong final count, in C++ undefined behaviour. Find: any mutation inside a loop over the same collection. Fix: iterate over a snapshot (`list(x)`, `.clone()`), collect-then-apply, or use a mutating-safe API.

**13. Unbounded recursion.** Mechanism: depth grows with input (nested JSON, tree walk, parser). Symptom: stack overflow on real data, fine in tests. Find: recursive functions without a depth guard. Fix: convert to an explicit stack, or bound the depth and return an error.

**14–15. Resource leaks.** Mechanism: acquisition without release, or release only on the success path. Symptom: slow degradation, "too many open files", memory climbing. Find: every `open`/`connect`/`lock`/`subscribe`; check the exception path. Fix: RAII / `with` / `try-with-resources` / `defer` / `using` — language constructs, not discipline.

## Group C — errors

**16–17. Error handling.** Mechanisms that ship constantly: `catch {}` with nothing; `catch (e) { log(e) }` and continue with a half-built value; returning `null` instead of an error; treating any non-200 as "not found"; retrying a non-idempotent call. Symptom: the system reports success while data is missing. Find: grep for empty catch blocks, `.unwrap()`, `except: pass`, `_ = err`, `if err != nil { }`. Fix: propagate with context, handle at the layer that can act, and make the failure visible in logs and metrics. A caught error that changes nothing is a defect.

**18. TOCTOU.** Mechanism: check a condition, then act, with a gap. Symptom: works locally, fails under concurrency or on network filesystems. Find: `exists()`-then-open, "select then insert" without a constraint. Fix: act atomically — unique constraints, `O_EXCL`, `INSERT ... ON CONFLICT`, locks around the whole operation.

## Group D — concurrency

**19. Data race.** Mechanism: two threads touch one location without synchronisation, at least one writing. Symptom: intermittent corruption, results that differ between runs. Find: thread sanitizer, stress loops, review of every shared mutable field. Fix: eliminate sharing, use immutable snapshots, or a proper lock/atomic with a documented invariant.

**20. Deadlock.** Mechanism: two locks acquired in different orders, or a lock held across a call that needs it again. Symptom: hang at zero CPU. Find: dump all thread stacks and look for the cycle; log lock acquisition. Fix: one global lock order, never call out while holding a lock, use timeouts (`tryLock`) as a safety net.

**21. Blocking the event loop.** Mechanism: synchronous IO, CPU work or `sleep` inside async code. Symptom: every request stalls, not just the slow one. Find: sync file/db/http calls inside `async` functions. Fix: async equivalents, or offload to a thread/process pool.

**22. Backpressure.** Mechanism: a producer with no bound and a slower consumer. Symptom: memory climbs, latency spikes then collapse. Find: unbounded channels, queues, thread pools, `Promise.all` over an unbounded list. Fix: bounded queues with a documented overflow policy (block, drop, reject).

**23. Retry without idempotency.** Mechanism: a retried write is applied twice. Symptom: duplicate rows, double charges, doubled counters. Find: every retry/queue/webhook handler. Fix: idempotency keys, dedupe on a natural key, make handlers safe to replay.

## Group E — time and text

**24. Timezone / DST.** Mechanism: a naive timestamp is interpreted in the host's zone. Symptom: exactly 5:30, 1:00 or 30 minutes off; breaks twice a year. Find: every `now()`, `parse`, `format` without an explicit zone. Fix: store UTC with an explicit type, convert only at the edges, and never format a server timestamp in local time for an API.

**25. Date arithmetic.** Mechanism: "add a month" or "add a year" done with 30/365-day assumptions. Symptom: wrong end-of-month dates, leap-year off-by-one, off-by-one day after DST. Find: `+ 86400`, `+ 30 * 24 * 3600`, manual month maths. Fix: calendar-aware APIs (`relativedelta`, `Temporal`, `java.time`, `chrono` with calendar ops).

**26. Encoding.** Mechanism: bytes decoded with the wrong codec, or a text-mode file written on a platform whose default is not UTF-8. Symptom: `Ã©`, `?`, `UnicodeDecodeError`, truncation. Find: every `open()` without `encoding=`, every `getBytes()` without a charset, every DB connection without a charset. Fix: UTF-8 everywhere, explicitly, including the DB, the HTTP headers and the file IO. Handle decode failure deliberately.

**27. Unicode length vs bytes.** Mechanism: string length is counted in bytes or UTF-16 units. Symptom: truncation splits a character (especially emoji and Indic scripts), `varchar(255)` rejects 200 characters. Find: `substr`/`slice` on user text, column length checks. Fix: operate on grapheme clusters or code points, size columns in characters with headroom, and validate with real multilingual data.

**28. Locale-dependent behaviour.** Mechanism: default collation, case folding or number parsing changes with `LANG`. Symptom: `sort` order differs in CI, `toUpperCase` on `i` in Turkish, `1,5` vs `1.5`. Find: sorting/formatting/parsing without an explicit locale. Fix: pass the locale explicitly; use `LANG=C.UTF-8` in build and CI; parse numbers with a fixed format.

## Group F — containers and identity

**29–30. Comparison, identity, hashing.** Mechanisms: structural vs reference equality; `==` coercing; `hashCode`/`__hash__` defined without `equals`; a mutable field in a hash key. Symptom: an object is "in" the set but cannot be found; `contains` fails; duplicate entries in a map. Find: every custom equals/hash implementation and every `==` between objects. Fix: define both or neither, keep keys immutable, use the language's structural comparison.

**31. Ordering assumption.** Mechanism: relying on the iteration order of a hash map or set. Symptom: output order changes between runs or versions. Find: iteration over maps/sets where order matters (snapshots, serialisation, reports). Fix: sort explicitly, or use an ordered structure.

**32. Caching.** Mechanisms: key missing a dimension (user, tenant, locale), no invalidation, unbounded growth, caching failures. Symptom: one user sees another's data; stale values; memory growth. Find: every cache decorator/lookup. Fix: key on the full identity of the result, bound the size, make invalidation explicit, and never cache an error without a short TTL.

## Group G — scale, paths, integration

**33. N+1 and accidental quadratic.** Mechanism: a query or loop inside a loop; string concatenation in a loop; `list.contains` inside a loop. Symptom: fine in dev data, unusable in production. Find: count queries per request; look for nested loops over the same collection. Fix: batch/join, index, use sets/maps for membership, build strings with a buffer.

**34. Path handling.** Mechanism: manual string concatenation of paths; assuming `/`; assuming case sensitivity; trusting a path from input. Symptom: works on Linux, fails on Windows; traversal; file not found. Find: every `"/" + name`, every path built from user input. Fix: the language's path API, canonicalise and verify the result stays inside the intended root, and never trust an archive entry's path (see `zip-and-repo-forensics.md`).

**35. Secrets and configuration.** Mechanism: a key in the repo, a token in a log, an absolute path in code, a default credential. Symptom: leaked credentials, works only on the author's machine. Find: secret scanning (`gitleaks`, `trufflehog`), grep for `password|secret|token|api_key|BEGIN .*PRIVATE KEY`, and check git history. Fix: environment/secret manager, placeholders in the repo, rotate anything that was committed.

**36–38. Dependencies and version skew.** Mechanisms: an unpinned transitive upgrade; two versions of one library on the classpath; a native dependency built for another platform. Symptom: worked yesterday; fails only on one machine or in CI. Find: `pipdeptree`, `npm ls`, `cargo tree -d`, `mvn dependency:tree`, `go mod graph`. Fix: lockfiles committed, one resolved version per dependency, and a reproducible build environment (container).

**39. Serialisation mismatch.** Mechanism: field renamed/optionalised/type-changed on one side; date format differs; numbers as strings. Symptom: missing fields, `null` where a number was expected, dates off by hours. Find: diff the producer's schema against the consumer's model. Fix: schema-first contracts with validation at the boundary, tolerant readers (unknown fields ignored), explicit date format (ISO 8601 with offset).

**40. Test that cannot fail.** Mechanism: no assertion; assertion on a mock's behaviour rather than the code's; a test that catches every exception; snapshot tests regenerated on every run; a suite that silently skips. Symptom: green build, broken product. Find: count assertions per test; grep for `assert True`, `expect(true)`, empty test bodies, `skip`/`xfail` markers. Fix: every test asserts one observable behaviour and would fail if the code were reverted (verify by mutation: break the code, watch it fail).

---

## Running the sweep mechanically

```bash
# census, entry points, TODO/FIXME and smell patterns across a repo
python3 scripts/py/cm_scan.py <path> --format md

# raw greps for the highest-yield classes
rg -n --hidden -g '!**/.git/**' 'except\s*:\s*pass|catch\s*\([^)]*\)\s*\{\s*\}|catch\s*\{\s*\}' .
rg -n 'def \w+\([^)]*=\s*(\[\]|\{\})' .
rg -n 'open\((?![^)]*encoding)' -P .
rg -n '==\s*null|!=\s*null|==\s*None' .
rg -n '(api[_-]?key|secret|password|token)\s*[:=]\s*["'"'"'][^"'"'"']{8,}' .
rg -n 'SELECT .* FROM .* WHERE' --type sql | head -50   # N+1 candidates in ORMs
```

Every finding needs a judgement, not a reflex: a `catch {}` around an optional cleanup is fine; the same shape around a payment is a defect.
