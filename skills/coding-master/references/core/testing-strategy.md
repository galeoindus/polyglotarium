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

## Shape: the pyramid is about failure cost, not fashion

| Layer | How many | Speed | What it proves |
|---|---|---|---|
| Unit | many | ms | one function's contract |
| Integration | fewer | seconds | modules + real DB/queue together |
| End-to-end | a handful | minutes | the user's actual journey |

Prefer the lowest layer that can still fail for the reason you care about. Mocking the thing under test proves nothing; mocking the network is usually right.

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

## Test doubles, and when they lie

| Double | Use for | Danger |
|---|---|---|
| Stub | fixed return values | drifts from the real API silently |
| Mock | verifying an interaction happened | asserts your implementation, not behaviour |
| Fake | an in-memory DB/queue | its semantics differ from the real one (transactions, constraints) |
| Spy | wrapping the real thing to observe | can hide the failure you wanted |

Prefer a real dependency when it is fast and local (SQLite for SQL shape, an embedded queue, `testcontainers` for the real Postgres/Redis). A mock that returns what the code expects proves only that the code was written to match the mock.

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

Never write “formally verified”, “memory-safe” or “proven correct” because a test suite is green. State the property, the checked scope, the assumptions and what remains trusted. A proof can be mathematically valid while its specification is wrong or its environment assumptions are false.

## Flaky tests

A flaky test is worse than no test: it trains people to ignore red. Diagnose before you touch it.

| Cause | Tell | Fix |
|---|---|---|
| Time | fails near midnight / month end / DST | inject a clock, freeze time (`freezegun`, `Clock`), use monotonic where ordering matters |
| Order dependence | passes alone, fails in suite | isolate state, no module-level mutation, reset fixtures |
| Async timing | fails under load, passes locally | await the actual condition, not a sleep; expose a "done" signal |
| Randomness | different failure each run | seed the RNG, print the seed |
| Network/port | "address already in use", timeouts | ephemeral ports, local fake, retry at the harness level only |
| Shared resource | two suites interfere | unique DB/schema/bucket per run |
| Real clock in IDs | duplicate keys | inject an ID generator |
| Floating point | comparison near tolerance | exact types for money, tolerance for measurement |

Never "fix" flakiness with `retry` or a longer `sleep` unless the retry is the behaviour under test. Quarantine it, fix the cause, and delete the quarantine.

## Test data

- Build data in the test, with only the fields the test cares about (a factory/builder), so a schema change breaks one place.
- Use real-shaped data: long names, Indic and RTL text, emoji, leading zeros in IDs, `null` fields, huge numbers, negative values, and dates across DST and month ends.
- Never rely on production data. If you must copy it, strip personal data first.
- One canonical fixture file per format, versioned, so parsing tests do not drift.

## Snapshot and golden tests

Useful for output you cannot reasonably assert field by field (rendered HTML, formatted reports, compiler output). Dangerous when regenerated without reading the diff. Rule: a snapshot update is a code review — read every changed line, and never auto-approve.

## Coverage, properly

```bash
pytest --cov=src --cov-report=term-missing      # find untested branches
go test -coverprofile=c.out && go tool cover -func=c.out
cargo llvm-cov --html
npx jest --coverage
```

Read the *missing* lines, not the percentage. A branch that handles the failure of a payment API and has never executed is the finding.

## CI discipline

- The suite runs on every push, in the same container image as production, with the same env vars.
- Warnings and type errors are failures, not decoration (`static-analysis-and-linting.md`).
- A test that is skipped needs a reason and an owner in the skip marker.
- Total runtime under ten minutes for the commit gate; long suites (E2E, fuzz, load) run on a schedule and before release.
- Never merge on a red or skipped suite. A red suite that stays red is a suite nobody reads.

## When the user asks for tests

Deliver tests that would catch the bug they reported, run them, and say what they cover and what they do not. "Tests added" without the run output is a claim, not evidence.
