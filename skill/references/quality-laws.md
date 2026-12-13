# Quality laws

Twenty rules that survive every language and framework. They are short on purpose: a rule you cannot remember at 2 a.m. is not a rule.

## Naming and structure

1. **Names carry the design.** `retry_with_backoff`, not `doRetry2`. If a name needs a comment, rename it.
2. **One function, one job.** If you need "and" to describe it, split it.
3. **Keep functions short** — roughly a screen. Deep nesting is a smell; use early returns.
4. **No magic numbers.** Name the constant and say where the number came from.
5. **No premature abstraction.** Duplicate twice before you generalise; the third case shows the real shape.

## Correctness

6. **Fail fast at the boundary, trust the inside.** Validate input once, at the edge, then stop checking.
7. **Errors are explicit.** No empty `catch`, no `except: pass`, no ignored `err`. Distinguish expected failure from a bug.
8. **Prefer immutability.** Every mutable global is a future incident.
9. **Pure functions where possible.** Input in, output out — easy to test, easy to reason about.
10. **Check the boundaries of every condition.** The value itself, zero, empty, negative, the maximum.
11. **Money, time and IDs follow `numeric-safety.md`.** No exceptions, no "just this once".

## Change and review

12. **Small commits that each build.** A commit message says why, not what.
13. **Delete dead code.** Commented-out code is what version control is for.
14. **Comments explain why, not what.** The code already says what.
15. **Consistent formatting, automated.** A formatter ends the style debate permanently.
16. **Test behaviour, not implementation.** A test that breaks on every refactor is a liability.
17. **Every bug fix starts with a failing test** that reproduces the user's exact case.

## Operations

18. **Log with structure** — level, request id, what happened. Logs are for machines first.
19. **Every dependency is code you did not read.** Standard library first (check Part 8), then a maintained single-purpose library, then write it.
20. **Document the runbook** — how to deploy, roll back, and what to check when it breaks.

## The checks that actually run

| Law | The check that proves it |
|---|---|
| 1–3 | Read the function aloud; if it needs a breath in the middle, split it |
| 6 | One test per boundary value: 0, empty, negative, max |
| 7 | Search for `catch` with an empty body; each one is a finding |
| 11 | Grep the diff for `float`, `double`, `Float`, `: number` near money |
| 16 | Delete the implementation; does the test fail? If not, it tests nothing |
| 17 | The test fails before the fix and passes after — both observed |
| 19 | The dependency count is in the diff, and every new one has a reason |

## What "done" means

A change is done when: it builds, the tests pass, the user's exact case was run, the diff is reviewed, the failure paths are named, and anything that could not be checked is written down as not checked. Not before.
