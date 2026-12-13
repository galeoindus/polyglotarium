# Module — reproduce and fix a bug

**Trigger:** "broken", "error", a stack trace, "it doesn't work", a failing test.

## What to do

1. **Restate as one exact case**: input, environment, steps, observed, expected.
2. **Reproduce it.** Same input, same version, same platform. No reproduction, no fix — ask for the error text and give the command that collects it.
3. **Find the cause, not the symptom.** Read the stack trace bottom-up; the last frame in your code is usually the culprit.
4. **Search for the cause everywhere**, not the error text: every caller of the changed signature, every copy of the copied bug.
5. **Fix at the source.** Never special-case the user's input, never swallow the error, never skip the failing test.
6. **Write the test that fails before the fix**, then the fix, then watch it pass.
7. **Check the boundary** of every condition you touched: `>` versus `>=`, zero, empty, maximum.
8. **After two failed attempts, stop.** Report what you found, what you tried, what you need.

## The order of suspicion

| Suspect | Check first |
|---|---|
| The data | Nulls, duplicates, encoding, timezone, trailing space |
| The boundary | Off-by-one, empty collection, max value, concurrent write |
| The type | Integer overflow, float drift, implicit conversion, truncation |
| The environment | Version, config, environment variable, locale |
| The dependency | Version mismatch, behaviour change, network timeout |
| The code | Only after the five above |

## Output shape

```
Found: <cause>, also present in <other places>.
Changed: path:line — <what and why>.
Checked: <the reproduction now passes; test added; suite green>.
Not checked: <what could not run here>.
```

## Traps

- Fixing where the error is printed instead of where it is produced.
- A fix that makes the test pass without making the behaviour right.
- "Works on my machine" — the environment is part of the bug.
- Fixing one copy of a duplicated bug.
- Adding a null check everywhere instead of fixing the contract.
