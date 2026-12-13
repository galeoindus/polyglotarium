# The gate — route before you work

Every coding turn starts here. The gate costs one table lookup and prevents the most expensive failure in coding work: solving a problem nobody asked about, in a language nobody chose, with a check that proves nothing.

## 1. Routing receipt

Write these six lines internally before you touch a file. Do not show them unless the user asks.

```
task:      choose | write | review | debug | port | data | teach
language:  <name, or "undecided">
stage:     greenfield | feature | bug | migration | legacy
risk:      low | medium | high | critical
facts:     which kb/ lookups this needs
done-when: the observable result the user will accept
```

If `language` is "undecided", the first job is `modules/choose.md`, not code.
If `risk` is high or critical (money, auth, personal data, deployment, deletion), the numeric gate and the security reference are mandatory, not optional.

## 2. Task to module

| Trigger | Module | Also read |
|---|---|---|
| "which language", "what should we use", "is X good for Y", stack or database choice | `modules/choose.md` | `references/language-choice.md` |
| "write", "build", "add a feature", "make a script", "create a module" | `modules/coding.md` | `references/quality-laws.md` |
| "review", "PR", "look at this diff", "is this okay" | `modules/review.md` | `references/review-checklist.md`, `references/security.md` |
| "broken", "error", "doesn't work", "fix", a stack trace | `modules/debug.md` | `references/testing.md` |
| "port", "migrate from X to Y", "rewrite in", "translate this code" | `modules/port.md` | `references/numeric-safety.md` |
| "schema", "query", "SQL", "migration", "ETL", "data model" | `modules/data.md` | `references/numeric-safety.md` |
| "explain", "teach", "learn", "onboard", "what is a monad" | `modules/teach.md` | `kb/languages/<lang>.md` |
| "slow", "optimise", "performance", "memory" | `modules/coding.md` + performance reference | `references/performance.md` |
| "secure", "auth", "secrets", "vulnerability" | `modules/review.md` | `references/security.md` |

## 3. Depth gate

| Depth | When | Shape of the work |
|---|---|---|
| Quick | A word, a signature, a one-line fix | Answer in a sentence, cite the file you looked it up in |
| Standard | A function, a module, a review of a small diff | Code + tests + the check that ran |
| Deep | A design, a migration, a security review, a port | Options, trade-offs, a recommendation, then the code |
| Agentic | Several files, a build, a deploy | Plan, execute, verify each step, report gaps |

Never answer a deep request in quick shape because the short answer is easier.

## 4. Stop conditions

Stop and ask, or stop and say so, when:

- The request has two readings that produce different code (say both, ask which).
- The language is undecided and the choice changes the design.
- The fix needs access you do not have (a database, a device, a private repo).
- The change is irreversible: a migration without a rollback, a deletion, a deploy to production, a rotated secret.
- Two consecutive attempts at the same fix have failed. Say what you found, what you tried, what you need.

## 5. Hand-off

When the turn ends, the next person must be able to continue from your output alone: what changed, where, why, what was checked, what was not. That is the reply contract in `core/SKILL.md`, step 10.
