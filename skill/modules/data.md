# Module — data, SQL, schema, migration

**Trigger:** "schema", "query", "SQL", "migration", "ETL", "the numbers don't match".

## What to do

1. **State the grain**: one row of this table is what? Duplicates and fan-out are the root of most wrong numbers.
2. **Types before queries**: money `NUMERIC`, time `TIMESTAMPTZ`, IDs `UUID` or text, counts `BIGINT`.
3. **Write the query, then read the plan.** `EXPLAIN ANALYZE` before shipping anything that touches more than a thousand rows.
4. **Migrations as files**, reviewed, with a rollback path, and a backup before anything destructive.
5. **Check the join for row multiplication** before trusting any sum.

## The five questions that find wrong numbers

| Question | The bug it finds |
|---|---|
| What is one row? | Fan-out from a join inflating sums |
| Is the filter before or after the aggregate? | `WHERE` versus `HAVING` |
| Does `NULL` mean zero or unknown here? | `SUM` ignoring nulls, comparisons never true |
| Is the amount in rupees or paise? | A 100× error that reconciles to nothing |
| Is the date range inclusive at both ends? | Off-by-one day in every report |

## Safety rules for destructive statements

- `UPDATE` or `DELETE` without a `WHERE` is a finding, not a shortcut.
- Run it inside a transaction, `SELECT` the affected rows first, then commit.
- Never run a destructive migration on production without a tested restore.
- Take the backup before, not after.

## Output shape

```
Grain: one row = <what>.
Query, plan, and the index it uses.
Numbers checked against a second source where one exists.
Migration: forward, rollback, backup step.
```

## Traps

- `SELECT *` in new code.
- N+1 queries hidden behind an ORM.
- Money in `FLOAT`.
- Business logic in triggers where nobody can find it.
- A migration that cannot be reversed, with no backup step.
