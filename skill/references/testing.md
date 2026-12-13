# Testing

A test earns its place only if it fails when the behaviour is wrong.

## The pyramid, adjusted

| Layer | How many | What it proves | Speed |
|---|---|---|---|
| Unit | Many | One function's contract, including boundaries | Milliseconds |
| Integration | Fewer | The pieces together: database, HTTP, files | Seconds |
| End-to-end | A handful | The user's journey | Minutes |

Invert the pyramid and you get slow feedback and brittle tests.

## What to test

- **Boundaries**: 0, 1, empty, null, negative, maximum, duplicate.
- **Failure paths**: timeout, partial write, unauthorised, not found.
- **Business rules**: one test per rule, named after the rule.
- **Regressions**: one test per bug, written before the fix.

## What not to test

- Private methods (test the behaviour that uses them).
- Framework code.
- Getters and setters.
- The same thing at three layers.

## Writing a test that earns its place

```
name:      what the behaviour is, in the domain's words
arrange:   the smallest state that produces the case
act:       one call
assert:    one observable outcome, not three
```

If you cannot name it without the word "and", it is two tests.

## Flaky tests

A flaky test is a bug in the test or in the system. Common causes: real clock, real network, ordering assumption, shared state, an unawaited async call. Fix or delete — never retry in silence.

## Coverage, honestly

Coverage is a smoke detector: it tells you where nothing runs, not where things are right. 80% of trivial code proves less than 40% of the money path. Watch the uncovered lines in the modules that handle money, auth and migrations.

## Before you call it tested

- [ ] Every boundary from the list above has a test
- [ ] Each failure path has a test
- [ ] The new test fails without the change (observed, not assumed)
- [ ] The suite is deterministic: no real clock, network or ordering
- [ ] The suite runs in under a minute for the unit layer
