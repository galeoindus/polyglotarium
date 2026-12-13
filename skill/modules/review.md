# Module — review a pull request or a diff

**Trigger:** "review", "look at this", "is this okay", a pasted diff or a repo.

## What to do

1. **Read the description first.** If it does not say what changes for the user, that is finding one.
2. **Read the diff once for shape**, then again for consequences.
3. **Rank findings by consequence**: data or money → security → correctness → tests → readability.
4. **Separate blocking from suggestion.** A naming preference is not a blocker.
5. **Say what you could not check** — a runtime behaviour you cannot run here is not approved.

Checklist: `references/review-checklist.md`. Security detail: `references/security.md`.

## The five questions that find most real bugs

| Question | Where to look |
|---|---|
| Can this number be wrong? | Money, totals, percentages, counters, rounding |
| What happens on the failure path? | Every `catch`, every ignored return, every retry |
| Who can call this, and should they? | Authorisation on the server, per object |
| What is the input nobody tested? | Empty, null, huge, unicode, duplicate |
| Does the test fail without the change? | Delete the implementation mentally; does the test notice? |

## Output shape

```
Blocking
- path:line — what is wrong, why it matters, what to do instead

Suggestions
- path:line — the smaller point

Checked
- what you verified (diff read, tests present, types consistent)

Not checked
- what you could not run, and the question that would settle it
```

## Traps

- Reviewing style while the money path is wrong.
- Approving because tests pass, without seeing them fail first.
- Rewriting the author's approach in comments instead of naming the problem.
- Missing the diff you were not shown (generated files, lockfiles, migrations).
- Treating a suggestion as a blocker, or a blocker as a suggestion.
