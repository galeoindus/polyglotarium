# SQL

## Snapshot
Declarative, set-based, dialect-dependent. The big three dialects (PostgreSQL, MySQL/MariaDB, SQL Server, plus SQLite and BigQuery/Snowflake) differ in dates, string functions, `NULL` handling, window functions and `RETURNING`/`OUTPUT`. Always know which engine you are writing for — a query that works in Postgres may not run in MySQL.

## Reading a query, in order
1. `FROM` / `JOIN` — what rows exist before anything else?
2. `WHERE` — filtered per row, before grouping.
3. `GROUP BY` / aggregates — one row per group.
4. `HAVING` — filtered after grouping.
5. Window functions — computed over the grouped result.
6. `SELECT` — projections and aliases.
7. `ORDER BY` / `LIMIT` — final ordering and cut.
8. `DISTINCT` — applied to the whole select list, last.

Logical order is not the written order, and that is the source of most "why is my alias not visible in WHERE" confusion.

## The defects that make reports wrong

| Defect | Mechanism | Symptom | Fix |
|---|---|---|---|
| **Join fan-out** | one-to-many join multiplies rows before `SUM` | totals too high, counts inflated | aggregate in a subquery first, or `COUNT(DISTINCT)` |
| `NULL` in `NOT IN` | `x NOT IN (1, NULL)` is never true | missing rows | `NOT EXISTS`, or filter nulls |
| `NULL` comparison | `col = NULL` is unknown | empty result | `IS NULL` / `IS NOT NULL` |
| `COUNT(*)` vs `COUNT(col)` | the latter skips nulls | two different numbers | pick deliberately |
| `AVG` of averages | averaging pre-averaged groups | wrong mean | sum/sum over raw rows |
| Integer division | `5/2 = 2` (Postgres int/int) | truncated rates | `::numeric`, `* 1.0` |
| Implicit string→date cast | dialect-specific, index-unfriendly | wrong rows, slow | explicit `CAST`/`TO_DATE` |
| Timezone-less timestamps | stored naive, compared to `now()` | off by hours | `timestamptz` + explicit zone |
| `BETWEEN` on timestamps | excludes the last day's events | under-count | `>= start AND < end` |
| `LIMIT` without `ORDER BY` | arbitrary rows | different result each run | always order |
| Duplicate from `LEFT JOIN` + filter in `WHERE` | turns the outer join into an inner one | rows disappear | filter in the `ON` clause |
| `GROUP BY` missing a selected column | dialect-dependent (MySQL allows it) | arbitrary value chosen | group by everything non-aggregated |
| Float money | rounding | cents off | `numeric`/`decimal` |
| `SELECT *` in production | breaks on schema change, drags columns | slow, brittle | name the columns |
| `DELETE`/`UPDATE` without `WHERE` | catastrophic | data loss | `BEGIN` + `SELECT` first, always |
| Locking reads in a loop | deadlock | transaction aborts | consistent order, short transactions |

## Query patterns worth knowing
- **Filter before aggregate**: `WITH filtered AS (SELECT ... WHERE ...) SELECT ...` — and remember CTEs are not always materialised.
- **Window instead of self-join**: `ROW_NUMBER() OVER (PARTITION BY k ORDER BY ts DESC)` for "latest per group"; `SUM() OVER (ORDER BY ts)` for running totals.
- **`EXISTS` over `IN`** for a correlated check on a large subquery.
- **`LEFT JOIN ... ON`** with the filter in `ON`, never in `WHERE`, when you want to keep unmatched rows.
- **Upsert**: `INSERT ... ON CONFLICT (k) DO UPDATE SET ...` (Postgres/SQLite), `ON DUPLICATE KEY UPDATE` (MySQL), `MERGE` (SQL Server).
- **Pagination**: keyset (`WHERE (ts, id) < (:last_ts, :last_id) ORDER BY ts DESC, id DESC LIMIT n`) beats `OFFSET` at scale.

## Debugging a slow or wrong query
```sql
EXPLAIN (ANALYZE, BUFFERS) SELECT ...;      -- Postgres: actual rows vs estimated
EXPLAIN SELECT ...;                          -- MySQL; EXPLAIN ANALYZE on 8.0.18+
SHOW PLAN;                                   -- SQL Server equivalent via SSMS
```
- Estimated rows wildly different from actual → stale statistics (`ANALYZE`) or a bad predicate.
- `Seq Scan` on a large table with a selective filter → missing index.
- Nested loop with a huge row count → join order or a missing index on the join key.
- Sort spilling to disk → index the `ORDER BY`, or reduce the row count first.
- A query that is right in isolation but wrong in the app → parameter types, or an implicit cast that changes comparison semantics.

Check the data, not just the query: run the intermediate steps (`SELECT count(*)` per join) and compare against the expected cardinality. The first step whose count is wrong is the bug.

## Schema and migration discipline
- Every table has a primary key. Every foreign key has an index.
- `NOT NULL` with a deliberate default, or a nullable column that means something specific.
- Constraints in the database (unique, check, FK), not only in application code — they are the last line of defence against races.
- Migrations are forward-only, reviewed, and reversible (or explicitly marked irreversible with a backup plan).
- Adding a column with a default on a huge table can rewrite the table (older MySQL) or take a lock — check the dialect.
- Money as `numeric(12,2)` or integer minor units; never `float`/`double`.
- Timestamps as `timestamptz` (or UTC `timestamp` with a documented convention).
- Text as `varchar(n)` with a real limit, or `text` with an application limit — decide and be consistent.

## Review checklist
1. Does every join have a defined cardinality? Would a one-to-many multiply the aggregate?
2. Are `NULL`s handled explicitly (`IS NULL`, `COALESCE`, `NOT EXISTS`)?
3. Are date ranges half-open (`>=` / `<`) and timezone-explicit?
4. Is money `numeric`/integer, never float?
5. Is there an `ORDER BY` wherever `LIMIT` appears?
6. Does the `WHERE` clause match an index? Check with `EXPLAIN`.
7. Are writes inside a transaction, with the `WHERE` verified by a preceding `SELECT`?
8. Are identifiers parameterised in the application (no string-built SQL)?
