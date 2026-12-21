# Defect Taxonomy

The catalogue of defects that actually ship, language-independent. Each entry gives the mechanism, how it shows up in practice, how to find it mechanically, and the fix. Language-specific syntax for the same defect is in `../languages/<lang>.md`.

## How to use this file

Two modes, and they are different jobs:

- **Hunting.** Read the quick index, then run the detection grep for each class that applies to the code in front of you. You will not find all forty; you will find the two or three present, and the point is that you looked. This is what a pre-merge review of unfamiliar code should be.
- **Confirming.** A symptom arrives. Match it to a class by its tell, then read only that class.
- **Writing tests.** Each class is a test case waiting to be written. A suite with one case per class present in your domain catches regressions in the code you actually have.

Every entry has the same shape: *mechanism* (why it is wrong), *symptom* (what you see), *find* (the mechanical search), *fix* (what to do).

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

**1. Off-by-one.** Mechanism: an interval is treated as inclusive when it is exclusive, or the wrong end is dropped. Symptom: correct in the middle, wrong at the first or last element; a loop processing `n-1` items; pagination that skips page 1 (`offset = page * size` with 1-based pages) or truncates the count (`total_pages = count / size`). Find: for every loop and slice, write the four boundary cases (0, 1, n-1, n). Fix: half-open ranges `[start, end)` everywhere, and ceiling division for page counts.

**2. Null / absent value.** Mechanism: a lookup, parse or optional field returns "nothing" and the caller assumes a value. Symptom: the crash is at the *use* site, the cause at the *source*, often three frames away in another module. Find: `grep -n '\.get(\|\[0\]\|!\.\|Optional\|?\.\|->'` and check each. Fix: make absence explicit in the type (`Option`, `Optional`, `?`, a `Result`), handle it where it enters the program, never use `!`/`!!`/`assert` to silence a real absence.

**3. Uninitialised / default value.** Mechanism: a struct field, class attribute or DB column defaults to `0`, `""`, `false`, `null`, and nobody notices because the happy path fills it. Symptom: zero counts in a report, empty strings in a template, "false" where the truth was unknown, `created_at` of 1970-01-01. Find: bare declarations, columns without `NOT NULL`, Go zero-value structs, every column `DEFAULT`. Fix: distinguish "absent" from "zero"; require construction with all fields; make the column nullable or defaulted deliberately, with the reason in the migration.

**4. Type coercion.** Mechanism: the language converts silently. `"5" * 2 == 10` in some, `"5" + 2 == "52"` in others; `0 == ""` is true in some; `[] == false` is true in JavaScript. Symptom: comparisons that are always true, arithmetic on strings, lexicographic sort on numbers (`"10" < "9"`). Find: enable the strictest type checking available; grep for `==` in dynamically typed code; check every value from argv, env, a CSV or a query string. Fix: parse at the boundary into a real type, use strict equality, type the whole path.

**5. Integer range / overflow.** Mechanism: a fixed-width integer wraps, or the value does not fit the chosen width. Symptom: negative counts, 4 billion where 100 was expected, `int` differing between 32- and 64-bit platforms. Find: money, IDs, byte counts, timestamps, anything multiplied; enable overflow checks (`-ftrapv`, `-fsanitize=signed-integer-overflow`, `RUSTFLAGS=-C overflow-checks=on`). Fix: pick a width from the domain (`u64`/`int64`/`BigInt`/`decimal`); never float for money.

**6. Float precision.** Mechanism: binary floating point cannot represent most decimals. Symptom: `0.1 + 0.2 != 0.3`, a total off by a paisa, equality tests that fail intermittently. Find: grep for float types on money and quantity fields; check every `round()` (Python rounds half to even, so `round(2.5) == 2`; Java's `Math.round(2.5) == 3`). Fix: integer minor units or a decimal type for money; tolerance comparison for measurements; never `==` on floats.

**7. Division by zero and modulo sign.** Mechanism: a denominator that can be zero, or a negative operand where `%` differs from mathematical modulo. Symptom: a crash, or `inf`/`NaN` propagating silently through a calculation — one `NaN` makes every downstream comparison false, which reads as a wrong answer rather than an error; wrong sign on a negative offset. Find: every `/` and `%`; check whether the denominator can be zero or negative, and whether it can be a float (`1/0.0` is `inf`, not an exception). Fix: guard explicitly and decide the business meaning of the zero case; use `rem_euclid`/`floorMod` for negative modulo.

## Group B — objects, copies, lifetime

**8–9. Aliasing and reference semantics.** Mechanism: two names point at one object; one mutates and the other observes. Symptom: values change "by themselves", a function mutates its caller's data, a config object modified by one path is seen changed by another. Find: trace assignments of collections, then grep for mutation methods (`append`, `push`, in-place `sort`, `update`, `set`, `add`). Fix: make ownership explicit — copy at the boundary, return new objects instead of mutating inputs.

**10. Shallow copy.** Mechanism: `copy`, `[:]`, `{...x}`, `Object.assign`, `list()` copies the container but shares the elements. Symptom: editing a nested field in the "copy" changes the original; `[[0]*3]*3` makes three references to one row. Find: shallow-copy idioms on nested structures; every `* n` on a list of mutable items. Fix: deep copy (`copy.deepcopy`, `structuredClone`, a serialisation round-trip), or immutable data (`@dataclass(frozen=True)`, persistent structures).

**11. Mutable default argument.** Mechanism: the default is created once and shared. Symptom: values accumulate across unrelated calls; a test passes alone and fails in a suite. Find: `def f(x=[])`, `def f(x={})`, and cousins — static initialisers, class-level mutable attributes, a package-level slice in Go, a default parameter referencing a module-level object in JS. Fix: `None` sentinel, construct inside.

**12. Iterator invalidation.** Mechanism: the collection is modified while being iterated. Symptom: skipped elements, `ConcurrentModificationException`, wrong final count; undefined behaviour in C++, a compile error in Rust. Find: any mutation inside a loop over the same collection — `for x in xs: xs.remove(x)`, `for k in d: del d[k]`. Fix: iterate a snapshot (`list(x)`, `.clone()`, `[...xs]`), collect-then-apply, or a mutating-safe API.

**13. Unbounded recursion.** Mechanism: depth grows with input (nested JSON, tree walk, parser, a self-referential structure from a user). Symptom: stack overflow on real data, fine in tests because test data is shallow; `RecursionError` at about 1,000 frames in CPython, a segfault in C. Find: recursive functions without a depth guard, and every recursive-descent parser over user input. Fix: an explicit stack, or a depth bound that returns an error.

**14–15. Resource leaks.** Mechanism: acquisition without release, or release only on the success path. Symptom: slow degradation, `EMFILE`, memory climbing, pool exhaustion after a week. Find: every `open`/`connect`/`lock`/`subscribe`/`acquire`; check the exception path and every early `return` between acquire and release. Fix: RAII / `with` / `try-with-resources` / `defer` / `using` — language constructs, not discipline.

## Group C — errors

**16–17. Error handling.** Mechanisms that ship constantly: `catch {}` with nothing; `catch (e) { log(e) }` then continue with a half-built value; returning `null` instead of an error; treating any non-200 as "not found"; retrying a non-idempotent call; catching `Exception` where a specific type was meant, which also swallows the programmer errors you wanted to see. Symptom: the system reports success while data is missing; a dashboard is green and a customer is not. Find: empty catch blocks, `.unwrap()`, `except: pass`, `_ = err`, `if err != nil { }`. Fix: propagate with context, handle at the layer that can act, make the failure visible in logs and metrics.

Classify each catch site: *expected* (a 404 on an optional lookup), *transient* (retry with a bound), or *programmer* (a `KeyError` on a field you assumed)? One `except Exception` conflates all three.

**18. TOCTOU.** Mechanism: check a condition, then act, with a gap. Symptom: works locally, fails under concurrency or on network filesystems; `if os.path.exists(p): open(p)` fails with `FileNotFoundError` anyway. Find: `exists()`-then-open, "select then insert" without a constraint, `if not os.path.isdir(p): os.makedirs(p)` in a parallel suite. Fix: act atomically — unique constraints, `O_EXCL`, `INSERT ... ON CONFLICT`, `makedirs(exist_ok=True)`, a lock around the whole operation.

## Group D — concurrency

**19. Data race.** Mechanism: two threads touch one location without synchronisation, at least one writing. Symptom: intermittent corruption, results that differ between runs, a counter that loses increments, Go's `concurrent map writes` panic. Find: thread sanitizer, stress loops, review of every shared mutable field. Fix: eliminate sharing, use immutable snapshots, or a lock/atomic with a documented invariant. Full detail in `concurrency-and-memory.md`.

**20. Deadlock.** Mechanism: two locks acquired in different orders, or a lock held across a call that needs it again. Symptom: a hang at zero CPU; a request that never times out because the timeout is inside the deadlock. Find: dump all thread stacks, look for the cycle; log lock acquisition with a monotonic timestamp. Fix: one global lock order, never call out while holding a lock, `tryLock` timeouts as a net.

**21. Blocking the event loop.** Mechanism: synchronous IO, CPU work or `sleep` inside async code. Symptom: every request stalls, not just the slow one. Find: sync file/db/http calls inside `async` functions, `time.sleep` in a coroutine, a CPU-heavy loop in a handler. Fix: async equivalents, or offload (`run_in_executor`, `asyncio.to_thread`).

**22. Backpressure.** Mechanism: a producer with no bound and a slower consumer. Symptom: memory climbs, latency spikes then collapses, then OOM. Find: unbounded channels, queues, thread pools, `Promise.all` over an unbounded list. Fix: bounded queues with a documented overflow policy (block, drop, reject) and a limit sized against the consumer.

**23. Retry without idempotency.** Mechanism: a retried write is applied twice. Symptom: duplicate rows, double charges, doubled counters, two confirmation emails. Find: every retry, queue and webhook handler; every at-least-once consumer. Fix: idempotency keys, dedupe on a natural key, handlers safe to replay.

## Group E — time and text

**24. Timezone / DST.** Mechanism: a naive timestamp is interpreted in the host's zone. Symptom: exactly 5:30, 1:00 or 30 minutes off; breaks twice a year; a "daily" report that runs at 18:30 UTC and reports on the wrong Indian day. Find: every `now()`, `parse`, `format` without an explicit zone; every DB column typed `timestamp` without a zone. Fix: store UTC in an explicit type (`timestamptz`, `Instant`, `DateTime<Utc>`), convert only at the edges, never format a server timestamp in local time for an API.

**25. Date arithmetic.** Mechanism: "add a month" or "add a year" done with 30/365-day assumptions. Symptom: wrong end-of-month dates (31 Jan + 1 month), leap-year off-by-one, off-by-one day after DST. Find: `+ 86400`, `+ 30 * 24 * 3600`, `timedelta(days=30)`, manual month maths. Fix: calendar-aware APIs (`relativedelta`, `Temporal`, `java.time` `Period`, `chrono` calendar ops), and decide explicitly what "one month after 31 January" means in your domain.

**26. Encoding.** Mechanism: bytes decoded with the wrong codec, or a text-mode file written where the default is not UTF-8 (Windows `cp1252`; Python's `locale.getpreferredencoding()`). Symptom: `Ã©`, `?`, `UnicodeDecodeError`, truncation. Find: every `open()` without `encoding=`, every `getBytes()` without a charset, every DB connection and `Content-Type` without one. Fix: UTF-8 everywhere, explicitly.

**27. Unicode length vs bytes.** Mechanism: string length counted in bytes or UTF-16 units. Symptom: truncation splits a character (emoji and Indic scripts, where one grapheme can be several code points), `varchar(255)` rejecting 200 characters. Find: `substr`/`slice` on user text, column length checks, `len()` where the caller meant "characters a user sees". Fix: operate on grapheme clusters or code points, size columns with headroom, validate with real multilingual data.

**28. Locale-dependent behaviour.** Mechanism: default collation, case folding or number parsing changes with `LANG`. Symptom: `sort` order differs in CI, `toUpperCase` on `i` in Turkish yields `İ`, `1,5` vs `1.5`, a date parsed month-first. Find: sorting, formatting and parsing without an explicit locale. Fix: pass the locale (`Intl.Collator`, `casefold()` for non-ASCII, `Locale.ROOT`); use `LANG=C.UTF-8` in build and CI; parse numbers with a fixed format.

## Group F — containers and identity

**29–30. Comparison, identity, hashing.** Mechanisms: structural vs reference equality (`==` on objects in Java compares references; `is` in Python compares identity); `==` coercing; `hashCode`/`__hash__` defined without `equals`, or over a mutable field; a mutable object used as a key; `NaN != NaN` breaking a dedupe. Symptom: an object is "in" the set but cannot be found, `contains` fails, duplicate entries in a map. Find: every custom equals/hash implementation and every `==` between objects. Fix: define both or neither, keep keys immutable, use structural comparison.

**31. Ordering assumption.** Mechanism: relying on the iteration order of a hash map or set. Symptom: output order changes between runs or versions; a test that passes locally and fails in CI; a diff of two "identical" JSON documents. Find: iteration over maps and sets where order matters (snapshots, serialisation, reports). Fix: sort explicitly, or use an ordered structure.

**32. Caching.** Mechanisms: key missing a dimension (user, tenant, locale, permission, feature flag), no invalidation, unbounded growth, caching failures. Symptom: one user sees another's data, stale values after an update, memory growth. Find: every cache decorator and lookup, every `@lru_cache`, every `Cache-Control` header, every CDN rule. Fix: key on the full identity of the result, bound the size, make invalidation explicit, never cache an error without a short TTL.

## Group G — scale, paths, integration

**33. N+1 and accidental quadratic.** Mechanism: a query or loop inside a loop; string concatenation in a loop (`s += x` copies); `list.contains` inside a loop. Symptom: fine in dev data, unusable in production; query count grows with rows; a 10× data increase gives 100× time. Find: count queries per request (log them, `pg_stat_statements`), look for nested loops over the same collection. Fix: batch/join, index, sets/maps for membership, a string buffer (`"".join`, `strings.Builder`, `StringBuilder`).

**34. Path handling.** Mechanism: manual string concatenation of paths; assuming `/`; assuming case sensitivity; trusting a path from input. Symptom: works on Linux, fails on Windows; traversal (`../../etc/passwd`); file not found for a file that exists. Find: every `"/" + name`, every path built from user input, every archive extraction. Fix: the language's path API (`pathlib`, `filepath.Join`, `Path.join`), canonicalise, then verify with a prefix comparison on the resolved root rather than a string `startswith`. Never trust an archive entry's path (see `zip-and-repo-forensics.md`).

**35. Secrets and configuration.** Mechanism: a key in the repo, a token in a log, an absolute path in code, a default credential, a secret in a URL query string that lands in access logs. Symptom: leaked credentials, works only on the author's machine. Find: secret scanning (`gitleaks`, `trufflehog`), grep for `password|secret|token|api_key|BEGIN .*PRIVATE KEY`, and check git history, not just the working tree. Fix: environment or a secret manager, placeholders in the repo, rotate anything committed.

**36–38. Dependencies and version skew.** Mechanisms: an unpinned transitive upgrade; two versions of one library on the classpath; a native dependency built for another platform; a lockfile that disagrees with the manifest. Symptom: worked yesterday; fails only on one machine or in CI; `NoSuchMethodError` from a library you did not change. Find: `pipdeptree`, `npm ls`, `cargo tree -d`, `mvn dependency:tree`, `go mod graph`. Fix: committed lockfiles, one resolved version per dependency, a reproducible container.

**39. Serialisation mismatch.** Mechanism: a field renamed, optionalised or retyped on one side; date format differs; numbers as strings; `null` where a list was expected; an enum gaining a value the consumer does not know. Symptom: missing fields, `null` where a number was expected, dates off by hours, a consumer crashing on an unknown enum member. Find: diff the producer's schema against the consumer's model. Fix: schema-first contracts with validation at the boundary, tolerant readers (unknown fields ignored), ISO 8601 with offset, a version field for anything crossing a deploy boundary.

**40. Test that cannot fail.** Mechanism: no assertion; an assertion on a mock the test itself configured; a test that catches every exception; snapshots regenerated on every run; a suite that silently skips. Symptom: green build, broken product; coverage at 90% and no confidence. Find: count assertions per test; grep for `assert True`, `expect(true)`, empty test bodies, `skip`/`xfail`/`t.Skip`. Fix: every test asserts one observable behaviour and would fail if the code were reverted — verify by breaking the code and watching it go red.

---

## The classes that ship most often

With an hour on unfamiliar code, these six account for most of what you will find,.

1. **Null / absent value (2)** — the crash is always at the use site, the cause always upstream.
2. **Error swallowed (16)** — the system reports success and the data is missing.
3. **Timezone (24)** — silent, off by a round number of minutes, survives every test written in UTC.
4. **Off-by-one (1)** — pagination, batching, slicing, the last page.
5. **N+1 (33)** — invisible until the data grows, then fatal.
6. **Caching with a bad key (32)** — also the fastest way to leak one customer's data to another.

Two more rising with generated code: **float money (6)** and **test that cannot fail (40)**.

## A worked example

A refund endpoint reports success but the customer is not refunded, about 2% of the time.

```python
def refund(order_id, amount):
    try:
        order = db.get(order_id)
        resp = gateway.refund(order.payment_id, amount)
        if resp.status != "ok":
            log.warning("refund failed", extra={"order": order_id})
        db.set_status(order_id, "refunded")       # runs even when the gateway failed
        return {"ok": True}
    except Exception:
        return {"ok": False}                      # no log, no message
```

Matching the symptom to classes:

- **16 (swallowed):** the `except` returns a bare boolean with no log, so the 2% are invisible.
- **17 (wrong propagation):** `set_status` runs even when the gateway refused. The record says refunded; the money did not move. This is the defect.
- **23 (no idempotency):** no key on the gateway call, so a client retry can refund twice.
- **18 (TOCTOU):** there is no status check at all, so two concurrent refunds both proceed.
- **40 (test cannot fail):** the test mocks `gateway.refund` to return ok and asserts `{"ok": True}`. It would pass with the status check inverted, with `set_status` removed, and with the `except` deleted.

The fix is five changes: raise on `resp.status != "ok"`; move the status write into the success branch; add an idempotency key from `order_id`; log the exception with the order id; write the status conditionally so a concurrent second refund is rejected. Plus a test that mocks a failure and asserts the status did *not* change.

## Running the sweep mechanically

```bash
# census, entry points, TODO/FIXME and smell patterns across a repo
python3 scripts/py/cm_scan.py <path> --format md

# 16-17: swallowed errors
rg -n --hidden -g '!**/.git/**' \
   'except\s*:\s*pass|except Exception:\s*$|catch\s*\([^)]*\)\s*\{\s*\}|catch\s*\{\s*\}' .
rg -n '\.unwrap\(\)|\.expect\("|if err != nil \{\s*\}' .

# 11: mutable default arguments
rg -n 'def \w+\([^)]*=\s*(\[\]|\{\})' --type py .

# 26: file IO without an explicit encoding
rg -n -P 'open\((?![^)]*encoding)' --type py .

# 2, 29: loose null and equality checks
rg -n '==\s*null|!=\s*null|==\s*None|!=\s*None' .
rg -n '[^=!<>]==[^=]' --type js --type ts | rg -v '===|!==' | head -50

# 35: hardcoded secrets
rg -n -i '(api[_-]?key|secret|password|token)\s*[:=]\s*["'"'"'][^"'"'"']{8,}' .

# 33: N+1 candidates (a query inside a loop)
rg -n 'for .*:$' -A3 --type py | rg -n '\.filter\(|\.get\(|\.query'
rg -n 'SELECT .* FROM .* WHERE' --type sql | head -50

# 5, 6: money and counters as floats
rg -n -i '(amount|price|total|balance|fee|rate)\s*[:=].*\b(float|f64|double)\b' .

# 40: test files with few assertions per line of code
for f in $(git ls-files '*test*'); do echo "$(rg -c 'assert|expect\(|should\.' "$f" || echo 0) $f"; done | sort -n | head
```

Two cautions. **`rg` respects `.gitignore`** — add `-uu` when vendored files may hide a real instance. And **the count is not the finding**: forty hits of `except Exception` at a boundary layer is fine, one around a payment is the bug.

## What to record

- **The class number and name**. "Class 23, retry without idempotency" is a datum; "there's a retry problem" is not.
- **The location** — file, line, enclosing function.
- **The trigger** — the input, the interleaving, or the environment that makes it fire. A class without a trigger is a hypothesis.
- **Whether it is reachable.** A defect on dead code is a note; the same defect on a hot path is a priority. Say which.
- **The fix, and its size.**

Across a review the aggregate beats the list: "eleven findings, seven of them class 16 and 40 — this codebase has no error discipline and no real tests" is a diagnosis, and it points at a systemic fix rather than eleven patches.

## When to stop

- **Hunting**: stop when the classes present in your domain are covered. Every codebase can have ten of these and cannot have thirty. Enumerating all forty is theatre.
- **Confirming**: stop when one explanation accounts for all the symptom's features — the trigger, the rate, and the environment. Two classes each explaining half means you have not found it yet.
- **Fixing**: fix the class, not the instance. If you found one swallowed error, grep for the rest in the same commit; the siblings are why the bug shipped once already.
- **Reporting**: stop adding findings when the next one would not change the decision. A "do not merge" needs the two blocking findings, not all thirty.
