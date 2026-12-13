# Review checklist

Review by consequence, not by line order. A wrong number in a payment path outranks a naming problem in a comment, every time.

## Order of reading

1. **What does this change do to the user?** One sentence. If the diff cannot answer it, that is finding one.
2. **What can it break?** Data, money, access, uptime.
3. **Is the failure path handled?** Then style, then naming.

## The list

### Correctness

- [ ] The change does what the description claims, and nothing else
- [ ] Boundaries: zero, empty, negative, maximum, null, unicode
- [ ] Money in integer minor units or an exact decimal — never a binary float
- [ ] Counters sized from the real range; overflow behaviour understood
- [ ] Timestamps in UTC, zone applied only at the edge
- [ ] Identifiers are strings where they can exceed 2^53−1
- [ ] Text length, slicing and padding are grapheme-aware for non-Latin scripts
- [ ] Off-by-one: `<` versus `<=`, inclusive versus exclusive ranges

### Failure

- [ ] Every error is handled or propagated — no empty catch, no ignored return
- [ ] Timeouts on every network call; retries with backoff; idempotency where it matters
- [ ] Partial failure leaves the system consistent (transaction, compensation, or documented gap)
- [ ] Logs contain enough to diagnose, and no secrets

### Security

- [ ] Input validated at the boundary; output encoded for its context
- [ ] Queries parameterised — no string-built SQL
- [ ] Authorisation checked on the server, per object, not just per route
- [ ] No secret in code, logs or the diff
- [ ] Dependencies pinned, and every new one justified

### Tests

- [ ] A test exists that fails without this change
- [ ] The test uses the user's real case, not a convenient one
- [ ] Behaviour is tested, not internals
- [ ] Edge cases from the boundary list are covered
- [ ] Test names describe the behaviour, not the method name

### Readability

- [ ] Names say what the thing is
- [ ] Functions do one thing
- [ ] No dead code, no commented-out blocks
- [ ] Comments explain why
- [ ] Consistent with the surrounding code's style

### Operations

- [ ] The change can be deployed and rolled back independently
- [ ] Migrations are reversible, or the irreversibility is stated
- [ ] Metrics or logs show whether it works after deploy
- [ ] Feature flag if the rollout needs to be gradual

## How to write the review

- Lead with the finding that matters most, and say why it matters.
- Quote the line as `path:line`, not a screenshot.
- Distinguish **blocking** (wrong, unsafe, broken) from **suggestion** (taste, naming, structure).
- If you cannot tell whether it is correct, say which question would settle it.
- Never approve on the grounds that the tests pass, if you did not see the tests fail first.

## Red flags in a diff

| Signal | What it usually means |
|---|---|
| A new dependency for something the standard library does | Check Part 8 of that language |
| A widened type (`float` → `double`, `int` → `long`) with no comment | A bug was being hidden |
| A try/catch that logs and continues | A failure is being swallowed |
| A test with no assertion, or asserting `is not None` | The test proves nothing |
| A change to a lockfile with no dependency change in the description | Supply-chain risk |
| `SELECT *` in new code | Nobody checked the schema |
