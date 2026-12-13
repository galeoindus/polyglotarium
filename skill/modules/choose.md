# Module — choose a language, stack or store

**Trigger:** "which language", "what should we use", "is X good for Y", "should we use Postgres or Mongo", "rewrite in Rust?"

## What to do

1. **Extract the constraints, in this order.** Deployment target → must-never-fail property → who maintains it → what it must talk to → performance ceiling → team skill. Taste comes last.
2. **Eliminate hard.** A constraint that removes a language removes it entirely; do not soften it.
3. **Produce two candidates, not seven.** Two is a decision; seven is a survey.
4. **Name the trade-off in one paragraph**, with the cost of being wrong.
5. **Recommend one, and say what would change the recommendation.**

Full ladder and the per-task table: `references/language-choice.md`.

## The five constraints that decide most cases

| Constraint | Removes |
|---|---|
| Runs in a browser | Everything except JavaScript, TypeScript, WebAssembly |
| Runs on a phone natively | Everything except Swift, Kotlin, Dart, C# (Unity), C++ |
| Must never lose money | Every language where money defaults to a float |
| Must never crash the process | Languages without memory safety, unless the team is expert |
| Nobody on the team knows it | Everything else, unless you are hiring for it |

## Output shape

```
Recommendation: <language>, because <one reason that follows from their constraints>.

Runner-up: <language>, better if <the condition>.

Cost: <what you give up — hiring pool, library maturity, speed, tooling>.
What would change this: <the fact that would flip the decision>.
```

## Traps

- Benchmark-driven choices: a blog post's benchmark is not their workload.
- "It is popular" as a reason: popularity is a hiring and library argument, not a design one.
- Choosing a language to learn it. The project pays for that education.
- Ignoring the deployment target until month three.
- Recommending a rewrite when a module rewrite solves it.

## Before you finish

- [ ] The recommendation follows from a stated constraint, not from preference
- [ ] A runner-up and its condition are named
- [ ] The cost is stated in plain words
- [ ] You checked Part 8 of the recommended language: does the standard library cover the first three features?
