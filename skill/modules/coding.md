# Module — write new code

**Trigger:** "write", "build", "add", "create a script/module/service".

## What to do

1. **Pin the facts** — `core/SKILL.md` step 3, five lookups.
2. **Write the data model first.** Types, fields, nullability, units. Money in minor units, time in UTC, IDs as strings.
3. **Name the failure modes** before the happy path: empty, duplicate, timeout, partial write, unauthorised.
4. **Write the smallest thing that proves the design**, run it, then thicken.
5. **Tests alongside**, not after: one per boundary, one per failure path, one per business rule.
6. **Check it the way the user will** — `core/SKILL.md` step 7.

## The shape of a good function

```
name says what it returns
inputs validated at the boundary
one job, early returns, no deep nesting
errors returned or thrown — never swallowed
no side effects the name does not admit
```

## Language-specific defaults to get right on day one

| Language | The three things to set up first |
|---|---|
| Python | Virtual environment, type hints, `ruff` + `pytest` |
| TypeScript | `strict: true`, a schema validator at the boundary, `vitest` |
| Go | `go.mod`, `context` on every I/O call, `go test -race` |
| Java | Build tool with pinned JDK, `BigDecimal` for money, JUnit |
| Rust | `cargo fmt` + `clippy -D warnings`, `Result` everywhere |
| C# | `nullable enable`, `decimal` for money, xUnit |
| PHP | `declare(strict_types=1)`, PDO with prepared statements, PHPStan |
| SQL | Migrations as files, `NUMERIC` for money, `EXPLAIN` before shipping |

## Checklist before you call it written

- [ ] Facts looked up, not recalled
- [ ] Numeric gate run (`references/numeric-safety.md`)
- [ ] Every error path handled or propagated
- [ ] Input validated once, at the edge
- [ ] Tests: boundaries, failure, one business rule
- [ ] The standard library was checked before adding a dependency
- [ ] The check that proves it ran, with the user's case
- [ ] No secret, no debug print, no dead code in the diff

## Traps

- Writing the abstraction before the third use.
- Catching an error to make the test pass.
- Adding a dependency for something the standard library does (Part 8).
- Happy-path-only tests.
- Naming things after their type (`userList`, `dataObj`) instead of their meaning.
