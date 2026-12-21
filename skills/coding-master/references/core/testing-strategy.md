# Testing Strategy

Tests are the only mechanical proof that a change did what it claimed. This file is how to choose them, how to write them so they can fail, and how to fix the ones that lie.

## What to test, in order of return

1. **Every bug you fix.** A regression test that fails on the old code and passes on the new one. Write it *before* the fix; if it passes before the fix, it does not test the bug.
2. **Boundaries of every validation and loop** — 0, 1, n-1, n, empty, negative, maximum, wrong type.
3. **Error paths** — timeout, 500, malformed response, empty result, permission denied, disk full.
4. **The contract at each boundary** — what a module promises its caller, independent of how it is implemented.
5. **The money path** — pricing, rounding, currency, tax, idempotency of a payment.
6. **The concurrency path** — two simultaneous writers, retry after timeout, duplicate delivery.

Do not chase coverage as a number. 60% coverage with real assertions on the risky paths beats 95% coverage of getters. Use coverage to find *unexecuted* risky code, not as a target.

The ordering is by expected defects found per hour of writing, and it is stable across codebases. Two additions for particular domains:

- **For a parser or an importer**, the boundary cases and the malformed inputs dominate everything else. A table of twenty inputs with the expected outcome, driven by a loop, is worth more than a hundred hand-written tests.
- **For anything with a retry, a queue, or an idempotency key**, the duplicate-delivery case is the one that reaches production. Deliver the same message twice in a test and assert the effect happened once.

## Shape: the pyramid is about failure cost, not fashion

| Layer | How many | Speed | What it proves |
|---|---|---|---|
| Unit | many | ms | one function's contract |
| Integration | fewer | seconds | modules + real DB/queue together |
| End-to-end | a handful | minutes | the user's actual journey |

Prefer the lowest layer that can still fail for the reason you care about. Mocking the thing under test proves nothing; mocking the network is usually right.

The pyramid is not a rule about counts, it is a rule about where a failure is cheapest to diagnose. A unit test failure names a function. An integration failure names a component pair. An E2E failure names "checkout is broken" and costs an hour to localise. So push a check down as far as it can go while still being able to fail: if the bug is in the tax calculation, a unit test on `compute_tax` catches it; an E2E test through the browser catches it too, forty seconds later, with no information about why.

Where the shape is wrong, the symptoms are recognisable:

| Symptom | What it means | Fix |
|---|---|---|
| The suite takes 40 minutes | too many E2E, or real network calls in unit tests | move assertions down a layer |
| A red suite nobody investigates | flaky E2E, or assertions on things nobody owns | delete or quarantine, then fix the cause |
| Everything passes, production breaks | tests assert on mocks, not behaviour | add integration tests at the boundary that broke |
| One change breaks 200 tests | tests coupled to implementation detail | assert on outputs, not call sequences |
| No tests for the risky module | the hard-to-test module is the risky one | refactor for testability, then test |

That last row is the useful diagnostic: **testability is a design signal.** Code that is hard to test is usually code with hidden dependencies, and the fix to the test is the fix to the design.

## Writing a test that can fail

```python
# bad: cannot fail — asserts nothing observable
def test_discount():
    apply_discount(100, 10)

# good: one behaviour, one assertion, boundary included
def test_discount_applies_percentage():
    assert apply_discount(100, 10) == 90

def test_discount_rejects_negative_percentage():
    with pytest.raises(ValueError):
        apply_discount(100, -10)

def test_discount_rounds_half_up_to_paise():
    assert apply_discount(99, 33.3) == 66.03   # money, so exact
```

Rules that make tests trustworthy:

- **Name the behaviour, not the method**: `test_returns_empty_list_when_no_rows_match`, not `test_query2`.
- **Arrange–act–assert**, one act per test. Two acts in one test means two failures hide each other.
- **No logic in tests.** A test with an `if` is a test that can pass for the wrong reason.
- **Deterministic**: no `sleep`, no real clock, no network, no dependence on execution order, no shared mutable fixtures.
- **Assert the specific value**, not `is not None` — unless absence is genuinely the only contract.
- **Mutation check**: break the implementation on purpose (invert a condition, delete a line) and confirm the test fails. A test you have not seen fail is a guess.

Two more that catch the subtle cases:

- **Assert the whole output, not one field of it.** `assert response.json()["total"] == 90` passes when the response also contains a leaked field. Compare the full structure where the contract is closed.
- **Put the inputs in the assertion message.** `assert x == y, (x, y)` turns a bare `AssertionError` in CI into a diagnosis. Cheap, and it pays on the first failure.

The failure-message test is worth applying to every assertion in a new suite: read it as it would appear in a CI log. If you cannot tell what went wrong from the message alone, the assertion is under-specified.

## Test doubles, and when they lie

| Double | Use for | Danger |
|---|---|---|
| Stub | fixed return values | drifts from the real API silently |
| Mock | verifying an interaction happened | asserts your implementation, not behaviour |
| Fake | an in-memory DB/queue | its semantics differ from the real one (transactions, constraints) |
| Spy | wrapping the real thing to observe | can hide the failure you wanted |

Prefer a real dependency when it is fast and local (SQLite for SQL shape, an embedded queue, `testcontainers` for the real Postgres/Redis). A mock that returns what the code expects proves only that the code was written to match the mock.

The failure mode is specific and worth naming: a mock encodes *your belief* about the dependency on the day you wrote it. When the dependency changes, the mock does not, and the suite stays green while production breaks. The countermeasures are cheap:

- **One contract test against the real dependency**, run nightly or before release, even if the fast suite uses a fake.
- **Record-and-replay for HTTP** (`vcrpy`, `nock`, `polly.js`), refreshed on a schedule so the recordings do not age into fiction.
- **Generate the fake from the real schema** where possible — a Postgres container's schema beats a hand-written in-memory table every time.
- **Assert the interaction only when the interaction is the contract.** `assert email.send.called_once_with(...)` is legitimate for a notifier; asserting that an internal repository method was called once is a test of your own refactoring.

## Property-based testing — where bugs actually live

Instead of examples, state invariants and let the tool search for a counter-example. This finds the boundary cases humans forget.

```python
from hypothesis import given, strategies as st

@given(st.lists(st.integers()))
def test_sort_is_ordered_and_same_multiset(xs):
    out = my_sort(xs)
    assert out == sorted(out)
    assert sorted(out) == sorted(xs)          # nothing lost or invented
```

Properties worth stating: encode/decode round-trips, parse/format round-trips, idempotency, commutativity of independent updates, "output length <= input length", "sum of parts == whole", monotonicity.

A good property is one sentence that a domain expert would agree with, written as an assertion. Three that generalise well:

```text
round-trip     decode(encode(x)) == x            for every valid x
idempotence    f(f(x)) == f(x)                   retries, dedupe, normalise
invariant      sum(lines) == total               ledgers, aggregations, splits
monotonicity   a <= b  =>  f(a) <= f(b)          prices, ranks, scores
metamorphic    f(sorted(x)) == f(x)              anything order-independent
```

The tool matters less than the habit: Hypothesis (Python), `proptest` (Rust), `fast-check` (JS/TS), `jqwik` (Java), FsCheck (C#), `StreamData` (Elixir), ScalaCheck, QuickCheck (Haskell) all do the same job, including shrinking a failing case to a minimal one. Shrinking is the feature that makes the output actionable: you get `[0, -1]`, not a 900-element list.

Two practical settings: set a deadline so a slow input fails loudly instead of hanging, and commit the failing seed. Hypothesis stores failures in `.hypothesis/examples` and replays them, which is exactly the regression corpus you want.

## Contracts, invariants and proof boundaries

For code that parses untrusted input, changes money or permissions, handles concurrency, or crosses a process/network boundary, write the contract before choosing the test. A contract is a reviewable statement of what must be true; it is not automatically a formal proof.

1. **Preconditions** — what inputs, state and authority must exist before the operation starts? Reject invalid states at the boundary rather than relying on a distant caller.
2. **Postconditions** — what must be true on success, and what must remain unchanged on failure? Include output shape, side effects and resource ownership.
3. **Invariants** — what must remain true across every loop iteration, state transition, retry and concurrent interleaving?
4. **Adversarial cases** — malformed encodings, duplicate fields, oversized values, truncation, cancellation, partial writes, stale state and hostile dependencies.
5. **Trust boundary** — name the components whose correctness the guarantee depends on: parser, validator, runtime, compiler, kernel, hardware, dependency and build pipeline as applicable.

Choose evidence that matches the claim:

| Evidence | Supports | Does not establish by itself |
|---|---|---|
| Example/unit tests | Behaviour for the cases exercised | All possible inputs or schedules |
| Property tests and fuzzing | Invariants over generated cases; counterexamples found within the campaign | Exhaustive correctness |
| Static analysis and type checking | Properties encoded by the checker and its configuration | Runtime behaviour outside those properties |
| Model checking | Exhaustive states within the model and bounds | Fidelity of the model to the deployed system |
| Formal verification | The stated theorem under its assumptions and trusted base | Correctness of omitted code, assumptions or the real environment |

Never write "formally verified", "memory-safe" or "proven correct" because a test suite is green. State the property, the checked scope, the assumptions and what remains trusted. A proof can be mathematically valid while its specification is wrong or its environment assumptions are false.

A contract written down, as it should look in a docstring or a design note:

```text
transfer(from, to, amount)
  pre   amount > 0; from and to exist and are distinct; from.balance >= amount;
        caller is authorised on `from`
  post  from.balance decreased by exactly amount; to.balance increased by exactly
        amount; both changes committed together or neither
  inv   sum of all balances is unchanged; no balance is negative
  adv   duplicate submission with the same idempotency key is a no-op;
        concurrent transfers do not overdraw; a crash mid-transfer leaves
        no partial state
  trust the database's transaction isolation (READ COMMITTED) and the
        application's single writer per account
```

That paragraph tells you exactly which tests to write: a positive transfer, a zero amount, a negative amount, an overdraft, a self-transfer, a duplicate key, and two concurrent transfers against one balance. It also tells you what you are *not* claiming — the isolation level is trusted, not proven.

## Flaky tests

A flaky test is worse than no test: it trains people to ignore red. Diagnose before you touch it.

| Cause | Tell | Fix |
|---|---|---|
| Time | fails near midnight / month end / DST | inject a clock, freeze time (`freezegun`, `time-machine`), use monotonic where ordering matters |
| Order dependence | passes alone, fails in suite | isolate state, no module-level mutation, reset fixtures |
| Async timing | fails under load, passes locally | await the actual condition, not a sleep; expose a "done" signal |
| Randomness | different failure each run | seed the RNG, print the seed |
| Network/port | "address already in use", timeouts | ephemeral ports, local fake, retry at the harness level only |
| Shared resource | two suites interfere | unique DB/schema/bucket per run |
| Real clock in IDs | duplicate keys | inject an ID generator |
| Floating point | comparison near tolerance | exact types for money, tolerance for measurement |

Never "fix" flakiness with `retry` or a longer `sleep` unless the retry is the behaviour under test. Quarantine it, fix the cause, and delete the quarantine.

Diagnosing one properly takes about twenty minutes and saves that much every week. The procedure:

```bash
# 1. is it really flaky, or does it fail in a fixed order?
pytest -p no:randomly tests/test_x.py            # deterministic order
pytest tests/test_x.py -x -vv                    # alone

# 2. how often, and does the seed explain it?
for i in $(seq 1 20); do pytest tests/test_x.py -q || echo "fail $i"; done

# 3. does it fail under load (a timing bug) or only in the suite (state)?
pytest tests/ -q &  pytest tests/test_x.py -q; wait

# 4. capture the state at failure
pytest tests/test_x.py --tb=long -s --log-cli-level=DEBUG
```

If step 1 shows it passes alone and fails in the suite, stop looking at the test and start looking for shared state: a module-level cache, a class attribute, a fixture with function scope that mutates a shared object, or a database that is not reset between files. That is the single most common cause and it is almost never in the flaky test itself.

## Test data

- Build data in the test, with only the fields the test cares about (a factory/builder), so a schema change breaks one place.
- Use real-shaped data: long names, Indic and RTL text, emoji, leading zeros in IDs, `null` fields, huge numbers, negative values, and dates across DST and month ends.
- Never rely on production data. If you must copy it, strip personal data first.
- One canonical fixture file per format, versioned, so parsing tests do not drift.

Specific values that have found real bugs, and are worth a permanent fixture set:

```text
strings   ""  " "  "  \t\n "  "ß"  "e\u0301"  "é"  "🏳️‍🌈"  "\u200b"  "a"*1e6
ids       0  -1  1  2**53  2**53+1  2**63-1  2**64  9223372036854775808
decimals  0.1+0.2  1e-9  1e308  2.675  -0.00  999999999.995
dates     2024-02-29  2023-02-29  2024-03-31 +1 month  DST 02:30 local
files     empty  one byte  4 GB  a zip bomb  invalid UTF-8  embedded NUL
json      nested 10,000 deep  duplicate keys  "__proto__"  NaN  Infinity
```

Two of those are worth calling out because they are nearly always missing: **`"__proto__"` as a JSON key** (prototype pollution in any JS merge) and **`2**53 + 1`** (silently loses precision in a JS number, and is a real id space for some systems).

## Snapshot and golden tests

Useful for output you cannot reasonably assert field by field (rendered HTML, formatted reports, compiler output). Dangerous when regenerated without reading the diff. Rule: a snapshot update is a code review — read every changed line, and never auto-approve.

Three practices make them safe:

- **Keep snapshots small.** A 4,000-line HTML snapshot gets approved unread. Snapshot the structural parts and assert the rest.
- **Normalise volatile values before snapshotting.** Timestamps, ids, ports, absolute paths and floating-point noise all go through a normaliser, so the diff only ever shows real changes.
- **Make the update command explicit and separate.** `--update-snapshots` in a normal test run is how a regression gets baked in.

## Coverage, properly

```bash
pytest --cov=src --cov-branch --cov-report=term-missing   # find untested branches
go test -coverprofile=c.out && go tool cover -func=c.out
cargo llvm-cov --html
npx jest --coverage
```

Read the *missing* lines, not the percentage. A branch that handles the failure of a payment API and has never executed is the finding.

`--cov-branch` matters: line coverage says a line ran, branch coverage says both sides of an `if` ran. A function that is 100% line-covered and 50% branch-covered has an untested failure path, which is exactly where the bugs are.

Coverage of *what* also matters. Exclude generated code, migrations, and vendored copies from the number, or the metric describes files nobody wrote. Then set the gate on the diff, not the repo: "new lines must be 80% covered" is enforceable; "the repo must be 80% covered" is a negotiation.

## CI discipline

- The suite runs on every push, in the same container image as production, with the same env vars.
- Warnings and type errors are failures, not decoration (`static-analysis-and-linting.md`).
- A test that is skipped needs a reason and an owner in the skip marker.
- Total runtime under ten minutes for the commit gate; long suites (E2E, fuzz, load) run on a schedule and before release.
- Never merge on a red or skipped suite. A red suite that stays red is a suite nobody reads.

The skip marker, with the fields that make it actionable:

```python
@pytest.mark.skip(reason="needs a live SFTP host; see INF-412, owner: @priya, review 2026-03-01")
```

Without an owner and a date, a skip is a deletion with extra steps. The same applies to `@pytest.mark.xfail(strict=False)`, `it.skip` and `t.Skip()`: `strict=True` in pytest at least fails when the test starts passing, which is the signal to un-skip.

Parallelism is the other lever on runtime: `pytest -n auto` (xdist), `go test -parallel`, `cargo nextest` (a faster runner than `cargo test` for large suites), `jest --shard=1/4`. Do this before splitting the suite into tiers, because a 4× parallel run of one suite is easier to maintain than three suites.

## A worked example

A pricing bug, from report to merged fix. The bug: a 10% discount on a ₹999 item charged ₹899.10 instead of ₹899.10 — correct — but a 10% discount on two items charged ₹1,798.20 while the invoice total said ₹1,798.19.

```python
# 1. the failing test, written first, on the reported input
def test_two_item_discount_matches_invoice_total():
    line = Line(unit_price=999.00, qty=2)
    assert line.discounted_total(percent=10) == Decimal("1798.20")

# it fails: 1798.1999999999998

# 2. the fix: integer paise, not float
def discounted_total(self, percent: int) -> Decimal:
    paise = int(self.unit_price * 100) * self.qty          # exact
    off = paise * percent // 100                           # floor, documented
    return Decimal(paise - off) / 100

# 3. the property that would have caught it without the report
@given(st.integers(min_value=1, max_value=10**6),
       st.integers(min_value=0, max_value=100),
       st.integers(min_value=1, max_value=100))
def test_discount_is_exact_and_monotonic(paise, percent, qty):
    total = discounted(paise, percent, qty)
    assert total == total.quantize(Decimal("0.01"))       # exact to the paise
    assert 0 <= total <= Decimal(paise * qty) / 100       # bounded
    assert discounted(paise, percent + 1, qty) <= total   # monotonic in percent

# 4. the regression test stays; the property runs on every commit
```

Four things made this cheap: the report included the exact inputs, the failing test was written before the fix, the fix used integer minor units, and the property test generalised the case so the next rounding bug in the same function is caught before a user reports it.

The counter-example from the same codebase, for balance: a team added 340 unit tests over a `Money` class and still shipped a currency-mixing bug, because every test used the same currency and none asserted that adding INR to USD raises. The missing test was not more tests; it was one test at the boundary between two currencies. Coverage was 97%.

## What to record

When you hand over tests, or close a bug, the note that makes it reviewable:

```text
Reported   2-item 10% discount total off by ₹0.01 vs invoice
Cause      float arithmetic on money in Line.discounted_total
Tests      test_two_item_discount_matches_invoice_total (regression, exact input)
           test_discount_is_exact_and_monotonic (property, 100 examples)
           test_zero_percent_is_a_noop, test_negative_percent_raises
Run        4 passed in 0.21s; property test 100 examples, 0 failing
Not covered percent > 100 (rejected at the API layer, not here); currency
           mixing is out of scope for this class
Next       audit other float uses on the money path: rg 'float|round\(' src/pricing
```

"Run" with the actual output is what distinguishes evidence from a claim. "Tests added" without the run is a promise.

## When the user asks for tests

Deliver tests that would catch the bug they reported, run them, and say what they cover and what they do not. "Tests added" without the run output is a claim, not evidence.

The concrete deliverable, in order:

1. **The failing test first, on their reported input.** Run it against the current code and paste the failure. That single output proves the test is real.
2. **The fix, if you are also fixing it** — otherwise hand back the failing test and let them decide.
3. **The run output**, with the count and the time: `4 passed in 0.21s`.
4. **One line on what is not covered.** "Does not cover concurrent transfers or currencies other than INR."
5. **Where it lives**, by path and by name, so it can be found again.

If they asked for "more tests" without a specific bug, do not produce a hundred. Pick the three riskiest untested paths, say why those three, and write those. A small, justified set gets reviewed and kept; a bulk addition gets skimmed and later deleted by whoever inherits it.

## When to stop testing

Tests have a cost: they must be read, maintained, and debugged when they fail for the wrong reason. Stop when the marginal test adds no new failure mode.

Stop when:

- **Every branch of the risky code has a test that has been seen to fail.** More tests on the same branch are decoration.
- **The remaining risk is not testable in your environment** — a third-party outage, a hardware failure, a DNS takeover. Say so; that risk belongs to monitoring and to design, not to the suite.
- **The test would assert on an implementation detail you are about to change.** Write the contract-level test instead, or none.
- **The suite's runtime is now the constraint.** Adding a 40-second test to a 10-minute gate for a 0.1% risk is a bad trade; put it in the nightly tier.
- **You are testing the framework.** That a router routes, or that an ORM saves, is the framework's test suite. Test your code's use of it.

And the rule that outranks the rest: **never weaken an assertion to make a suite green.** If a test fails and the code is right, the test was wrong — say so and fix the test with a reason. If the code is wrong, the test did its job. There is no third case, and "just this once" is how a suite becomes a formality.
