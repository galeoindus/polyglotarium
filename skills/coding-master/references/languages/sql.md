# SQL

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Declarative, set-based; static per-column types enforced by the engine, with per-dialect coercion rules and no inference on stored data |
| Runtime or VM | The database server itself (PostgreSQL, MySQL/MariaDB, SQL Server, SQLite, BigQuery, Snowflake, DuckDB); the client only ships text |
| Package and build tool | No package manager; schema changes ship as ordered migrations — Flyway, Liquibase, Alembic, dbmate, Atlas, Sqitch, `golang-migrate` |
| Test runner | pgTAP (PostgreSQL), tSQLt (SQL Server), `dbt test` for analytical models, plain assertion queries in a transaction |
| Linter | `sqlfluff` (multi-dialect), plus engine-side `EXPLAIN` review and `plpgsql_check` for PL/pgSQL |
| Formatter | `sqlfluff fix`, `pgFormatter`, `sql-formatter` |
| Debugger | No source debugger; `EXPLAIN (ANALYZE, BUFFERS)` plus step-wise `SELECT count(*)` is the debugger |
| Profiler | `pg_stat_statements` and `auto_explain` (PG), Performance Schema (MySQL), Query Store (SQL Server) |
| Release cadence | PostgreSQL ships a major version each autumn (17 in 2024, 18 in 2025, 19 on 19 November 2026 — check the current release); MySQL has an 8.4 LTS plus quarterly innovation releases; SQLite ships a point release every few months; SQL Server on an annual-ish cadence |
| Where it is used | Every application with a relational store, analytics warehouses (Snowflake, BigQuery, Redshift), BI and reporting, embedded storage on phones and desktops (SQLite), internal tooling, data pipelines |
| Standard | SQL:2023 is the current ISO standard; every engine implements a different subset plus extensions |
| First appeared | SEQUEL at IBM in 1974, SQL in Oracle 2.0 in 1979, ANSI standard in 1986, ISO in 1987 |

## Snapshot

SQL is declarative and set-based: you state the result you want and the planner decides how to compute it, which is why the same query text can run in 3 ms or 3 minutes depending on statistics and indexes. Types are static and column-scoped, but coercion rules differ per engine, so implicit casts are a portability trap rather than a convenience.

Memory is managed entirely by the server: the buffer pool plus `work_mem` (PG) or the sort/temp buffers decide whether a sort or hash runs in RAM or spills to disk, and that single fact explains most latency cliffs. Concurrency is transactional and isolation-level-driven — readers rarely block writers, writers block writers, and long transactions hold back vacuum and bloat tables.

Execution happens over a client protocol (`psql`, a driver, an ORM); there is no build step, so the artefact you deploy is a migration. Today SQL is the substrate under nearly every application, plus the primary language of analytics warehouses and BI.

The one mental shift that makes everything else click: SQL is not executed in the order you write it. You write `SELECT` first because that is the shape of the answer; the engine evaluates `FROM` first because that is the shape of the data.

## How a query executes

The logical order, which is standard across engines even though the physical plan differs:

1. `FROM` and `JOIN` — build the working set, applying each join's `ON` predicate as it goes.
2. `WHERE` — filter rows. `SELECT` aliases do not exist yet.
3. `GROUP BY` — collapse rows into groups.
4. `HAVING` — filter groups.
5. Window functions — evaluated over the grouped result.
6. `SELECT` — compute the output list; aliases come into existence here.
7. `DISTINCT` — deduplicate the projected rows.
8. `ORDER BY` — sort. `SELECT` aliases are visible here, which is why the same alias fails in `WHERE` and works here.
9. `LIMIT`/`OFFSET`/`FETCH` — cut the result.

That order explains the four errors people hit weekly: an alias in `WHERE` (step 2 before step 6), an aggregate in `WHERE` (aggregates exist at step 3), a window function in `WHERE` (step 5), and `ORDER BY` on a column that `DISTINCT` removed.

The physical plan is a different animal. `EXPLAIN` without `ANALYZE` shows the planner's estimate; with `ANALYZE` it runs the query and shows what actually happened. Nodes you will see and what they mean:

| Node | Meaning |
|---|---|
| `Seq Scan` | Read every row. Correct for small tables and for low-selectivity filters |
| `Index Scan` | Walk an index, then fetch the heap row per match |
| `Index Only Scan` | Answer from the index alone; needs the visibility map to be clean |
| `Bitmap Index Scan` + `Bitmap Heap Scan` | Collect row ids from one or more indexes, then fetch in physical order |
| `Nested Loop` | For each outer row, probe the inner side. Fine for tens of rows, fatal for tens of thousands |
| `Hash Join` | Build a hash of the smaller side, probe with the larger. Needs memory; watch `Batches > 1` |
| `Merge Join` | Both sides sorted on the key; good for large sorted inputs |

## Dialect differences

The core `SELECT`/`JOIN`/`GROUP BY` is portable. Everything below is not, and every one of them is a bug waiting for a migration.

| Concern | PostgreSQL | MySQL / MariaDB | SQLite | SQL Server |
|---|---|---|---|---|
| Row limit | `LIMIT n OFFSET m` | `LIMIT n OFFSET m` | `LIMIT n OFFSET m` | `TOP n` or `OFFSET m ROWS FETCH NEXT n ROWS ONLY` |
| Identifier quoting | `"col"` (folding to lower case) | `` `col` `` | `"col"`, `` `col` ``, `[col]` | `[col]` |
| String concat | `\|\|` and `concat()` | `concat()`; `\|\|` only with `PIPES_AS_CONCAT` | `\|\|` | `+` and `concat()` |
| Boolean type | real `boolean` | `TINYINT(1)`, no native bool | none; `0`/`1` with no constraint unless `CHECK` | `BIT` |
| Auto increment | `GENERATED BY DEFAULT AS IDENTITY` or `serial` | `AUTO_INCREMENT` | `INTEGER PRIMARY KEY AUTOINCREMENT` | `IDENTITY(1,1)` |
| Upsert | `ON CONFLICT ... DO UPDATE` | `ON DUPLICATE KEY UPDATE` | `ON CONFLICT ... DO UPDATE` (3.24+) | `MERGE` |
| Current time | `now()`, `CURRENT_TIMESTAMP` | `NOW()`, `CURRENT_TIMESTAMP` | `CURRENT_TIMESTAMP`, `datetime('now')` | `GETDATE()`, `SYSDATETIME()` |
| Case-insensitive match | `ILIKE` | default collation is CI | `LIKE` is CI for ASCII by default | default collation is CI |
| Transactional DDL | yes | no (implicit commit per DDL) | yes | mostly yes |
| Strict grouping | always strict | `ONLY_FULL_GROUP_BY` (default since 5.7) | permissive | strict |
| `DISTINCT ON` | yes | no | no | no |
| `QUALIFY` | no | no | no | no (Snowflake, BigQuery, DuckDB, Teradata have it) |

Three consequences worth stating plainly. PostgreSQL folds unquoted identifiers to lower case and MySQL on Linux is case-sensitive for table names, so `Users` and `users` are the same table on one engine and two different objects on another. MySQL's implicit commit on DDL means a failed migration leaves you half-way with no rollback. And SQLite is dynamically typed: a `VARCHAR(20)` column will happily store an integer unless you declare the table `STRICT` (3.37+).

## Project structure

```text
db/
  migrations/                   -- forward-only, timestamped, one logical change per file
    20240115_0001_create_users.sql
    20240115_0002_add_users_email_idx.sql
  functions/                    -- views, functions, triggers kept as source of truth
    v_active_users.sql
    fn_touch_updated_at.sql
  seeds/                        -- reference data for local dev and tests only
    countries.sql
  tests/                        -- pgTAP files, or dbt tests for warehouse models
    test_users_constraints.sql
  queries/                      -- named, reviewed analytical queries (not ad hoc paste)
    daily_active_users.sql
sqlfluff.cfg                    -- dialect, indentation, rules
```

`sqlfluff.cfg` is what makes the rest reviewable:

```ini
[sqlfluff]
dialect = postgres
templater = raw
max_line_length = 100

[sqlfluff:rules:capitalisation.keywords]
capitalisation_policy = upper
```

The layout is doing one job: making every change to the database a reviewable file. `db/migrations/` is append-only and never edited after it has run anywhere — a checksum change on an applied migration is a hard failure in Flyway and a manual repair in every other tool. `db/functions/` holds views, functions and triggers as individual files re-applied idempotently (`CREATE OR REPLACE`), so the source of truth for a function is a file in git, not a `\df` dump from production. `db/seeds/` is reference data only — countries, currencies, plan definitions — never customer data, because seeds run in CI and in every developer's database. `db/queries/` is where analytical SQL lives once it has been promoted out of a dashboard: named, parameterised, reviewed and diffable, which is the only way a wrong number gets fixed instead of re-explained every quarter.

Beginners put the schema in one `init.sql` and mutate it by hand, so no two environments match and there is no record of what ran when. Business logic lands only in the application while the tables stay unconstrained, which makes every invariant a race condition. Analytical queries get pasted into dashboards untracked, so nobody can review or fix the number that is wrong.

## Toolchain

```bash
# create a database and connect (PostgreSQL)
createdb appdev
psql "postgresql://app@localhost:5432/appdev"

# schema: apply migrations, then verify what actually landed
flyway -url=jdbc:postgresql://localhost/appdev -locations=filesystem:db/migrations migrate
psql appdev -c '\dt'                 # tables
psql appdev -c '\d+ users'           # columns, indexes, constraints
psql appdev -c '\df'                 # functions
```

```bash
# lint and format
sqlfluff lint db/ --dialect postgres
sqlfluff fix db/migrations --dialect postgres
pg_format -i db/queries/daily_active_users.sql

# test (pgTAP), and dump/restore for a realistic local dataset
pg_prove -d appdev db/tests/*.sql
pg_dump --schema-only appdev > schema.sql
pg_dump -Fc appdev > appdev.dump && pg_restore -d appdev_new appdev.dump
```

```sql
-- debug / profile
EXPLAIN (ANALYZE, BUFFERS) SELECT ...;                   -- actual vs estimated rows, buffer hits
SET statement_timeout = '5s';                            -- fail fast instead of piling up
SET log_min_duration_statement = 200;                    -- log slow statements, in ms
SELECT query, calls, mean_exec_time, rows FROM pg_stat_statements ORDER BY mean_exec_time DESC LIMIT 20;
SELECT pid, state, wait_event_type, wait_event, now() - query_start AS age, query
  FROM pg_stat_activity WHERE state <> 'idle' ORDER BY age DESC;
```

Two habits turn that list from a reference into a workflow. First, verify what a migration actually did instead of trusting the exit code: `\d+ orders` after the migrate step catches the column created with the wrong type, the `NOT NULL` that did not apply because a default was missing, and the index that failed silently. Second, keep a schema dump as a fixture — `pg_dump --schema-only` committed and diffed in CI is how you see an unintended change, because the migrations directory records what you asked for and the dump records what you got. That one check catches out-of-band DDL, a hand-run `ALTER` in staging, and a migration that ran in a different order than intended.

The other engines, for when you are not on PostgreSQL: `mysql -e 'EXPLAIN ANALYZE SELECT ...'` (8.0.18+), `sqlite3 app.db '.timer on'` and `EXPLAIN QUERY PLAN`, and on SQL Server `SET STATISTICS IO, TIME ON` before the statement or the actual execution plan in SSMS. All four answer the same question — how many rows did each step actually touch — with different spellings.

## Idioms that matter

- Learn the logical order — `FROM/JOIN` → `WHERE` → `GROUP BY` → `HAVING` → window → `SELECT` → `DISTINCT` → `ORDER BY` → `LIMIT` — because `SELECT` aliases are invisible in `WHERE` but visible in `ORDER BY`, and that asymmetry explains most "why can't it see my alias" errors.
- Aggregate in a subquery before joining one-to-many, or the join multiplies rows and every `SUM` inflates; the correct pattern is `LEFT JOIN (SELECT k, SUM(x) ... GROUP BY k)`.
- Prefer `NOT EXISTS` over `NOT IN` when the subquery can yield `NULL`, because `x NOT IN (1, NULL)` evaluates to unknown and silently returns zero rows.
- Use half-open ranges for time: `ts >= :start AND ts < :end`. `BETWEEN` on a timestamp excludes everything after midnight of the last day.
- Put the filter for a `LEFT JOIN` in the `ON` clause, never in `WHERE`; a `WHERE` predicate on the right table discards the null rows and turns the outer join into an inner one.
- Reach for window functions instead of self-joins: `ROW_NUMBER() OVER (PARTITION BY k ORDER BY ts DESC)` for latest-per-group, `SUM() OVER (ORDER BY ts ROWS UNBOUNDED PRECEDING)` for running totals, `LAG` for deltas.
- Cast money to `numeric(12,2)` or store integer minor units; `float` and `double` cannot represent 0.10 and rounding drift shows up in reconciliation, not in tests.
- Store timestamps as `timestamptz` (or UTC `timestamp` with a documented convention) and convert at the edge; naive local timestamps break across DST and across regions.
- Paginate by keyset, not `OFFSET`: `WHERE (ts, id) < (:ts, :id) ORDER BY ts DESC, id DESC LIMIT 50` stays constant-time, while `OFFSET 100000` makes the server walk and discard 100,000 rows.
- Let the database enforce invariants — `NOT NULL`, `UNIQUE`, `CHECK`, `FOREIGN KEY` — because application-level checks lose to concurrent writers; the constraint is the only thing that holds under a race.
- `COUNT(*)` counts rows, `COUNT(col)` counts non-null values, `COUNT(DISTINCT col)` counts distinct non-null values; choose deliberately and label the metric in the query comment.

## Common tasks, with code

A schema you can run end to end, and the four queries that cover most reporting work.

```sql
-- schema (PostgreSQL)
CREATE TABLE customer (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email       text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT customer_email_unique UNIQUE (email)
);

CREATE TABLE orders (
    id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id  bigint NOT NULL REFERENCES customer (id) ON DELETE RESTRICT,
    status       text NOT NULL,
    total_cents  bigint NOT NULL CHECK (total_cents >= 0),
    placed_at    timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT orders_status_valid CHECK (status IN ('open', 'paid', 'refunded'))
);

-- the index that makes the common query cheap: equality first, range second
CREATE INDEX orders_customer_placed_idx ON orders (customer_id, placed_at DESC);

-- partial index for the hot subset, which stays small as history grows
CREATE INDEX orders_open_idx ON orders (placed_at) WHERE status = 'open';
```

```sql
-- 1. one row per customer, latest order only: window function, no self-join
WITH ranked AS (
    SELECT o.*,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY placed_at DESC, id DESC) AS rn
    FROM orders o
    WHERE placed_at >= now() - interval '90 days'
)
SELECT c.email, r.placed_at, r.total_cents
FROM ranked r
JOIN customer c ON c.id = r.customer_id
WHERE r.rn = 1
ORDER BY r.placed_at DESC
LIMIT 50;

-- 2. revenue by month, pre-aggregated before any join: no fan-out possible
SELECT date_trunc('month', placed_at) AS month,
       SUM(total_cents) / 100.0 AS revenue,
       COUNT(*) AS order_count
FROM orders
WHERE status = 'paid'
  AND placed_at >= date '2025-01-01'
  AND placed_at <  date '2026-01-01'
GROUP BY 1
ORDER BY 1;

-- 3. keyset pagination: page 5000 costs the same as page 1
SELECT id, placed_at, total_cents
FROM orders
WHERE customer_id = :customer_id
  AND (placed_at, id) < (:last_placed_at, :last_id)
ORDER BY placed_at DESC, id DESC
LIMIT 50;

-- 4. idempotent upsert, and the row count it returns
INSERT INTO customer (email) VALUES (:email)
ON CONFLICT (email) DO UPDATE SET email = EXCLUDED.email
RETURNING id, (xmax = 0) AS inserted;
```

Read the four queries as shapes, not examples. Query 1 is *latest per group*, and the `ROW_NUMBER()` CTE is the only form that is both correct and index-friendly; a correlated `MAX(placed_at)` subquery gives the right count and the wrong row when two orders share a timestamp. Query 2 is *aggregate before join*, and its `WHERE` is deliberately a half-open range on `placed_at` so an index on `(status, placed_at)` stays usable. Query 3 is *keyset pagination*, and the row-value comparison `(placed_at, id) < (:a, :b)` is what makes the plan a single index range scan rather than a sort of the whole table. Query 4 is *idempotent write*: `EXCLUDED` is the pseudo-table holding the row you tried to insert, and the `ON CONFLICT` target must match a unique index exactly, or the statement raises `there is no unique or exclusion constraint matching the ON CONFLICT specification` (42P10).

The `(xmax = 0)` trick is PostgreSQL-specific and worth knowing: it distinguishes an insert from an update in `RETURNING`. MySQL uses `ROW_COUNT()` (1 insert, 2 update) and SQLite `changes()`.

## Indexes

An index is a sorted copy of one or more columns plus a pointer to the row. It costs write throughput and disk to save read time, so every index is a trade you should be able to justify.

- **B-tree** is the default and covers equality, ranges, `ORDER BY` and prefix `LIKE 'abc%'`. It does nothing for `LIKE '%abc'`, and nothing for a function applied to the column.
- **Column order in a composite index is the whole design.** Put equality columns first, the range column last: `(customer_id, placed_at)` serves `customer_id = ? AND placed_at > ?`; `(placed_at, customer_id)` does not.
- **Covering indexes** answer a query without touching the heap. PostgreSQL: `CREATE INDEX ... INCLUDE (total_cents)`. MySQL and SQL Server call the same idea a covering index and read it from the plan (`Using index`).
- **Partial (filtered) indexes** cost almost nothing when the predicate is selective: `WHERE status = 'open'` on a table that is 99% `paid`.
- **Clustered vs heap**: InnoDB stores rows *in* the primary key's B-tree, so every secondary index carries the PK as its pointer and a wide PK bloats every index. PostgreSQL and SQLite use a separate heap; SQL Server makes you choose clustered or nonclustered explicitly.
- **Unused and duplicate indexes** are pure cost. PostgreSQL's `pg_stat_user_indexes.idx_scan` and `pg_stat_all_indexes` show which have never been read; `pg_index` plus `pg_indexes` finds exact duplicates with a different name.
- **Build them concurrently on a live table.** `CREATE INDEX CONCURRENTLY` (PG) does not hold a write lock but takes longer and can fail leaving an invalid index; MySQL 8 has `ALGORITHM=INPLACE, LOCK=NONE` for many cases. A plain `CREATE INDEX` on a large hot table is an outage.
- **Foreign keys need an index on the child column** or every parent delete does a sequential scan of the child. PostgreSQL does not create it for you; MySQL does.

Statistics are the other half. The planner chooses between a scan and an index from `pg_statistic`, refreshed by `ANALYZE` (autovacuum does it, but not always soon enough after a bulk load). A wrong row estimate is the root cause of nearly every "it was fast yesterday" report.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Join fan-out inflating aggregates | revenue totals too high, counts double, totals differ between two reports | pre-aggregate in a subquery/CTE, or `COUNT(DISTINCT ...)` and verify grain first |
| `NULL` comparison with `=` | filter returns zero rows on data you can see in a dump | `IS NULL` / `IS NOT NULL`; `COALESCE` for display |
| `NOT IN` against a nullable column | empty result where the data clearly exists | `NOT EXISTS` correlated subquery, or `WHERE col IS NOT NULL` inside the subquery |
| Filter on the right table of a `LEFT JOIN` placed in `WHERE` | rows silently disappear; count equals an inner join | move the predicate into the `ON` clause |
| `BETWEEN` on a timestamp | last day under-counted, month-end totals short | `>= start AND < next_start` |
| Integer division in a rate | percentages of 0 or 1, averages truncated | `x::numeric / NULLIF(y, 0)`, or multiply by `1.0` |
| Divide by zero | statement aborts on an empty cohort | `NULLIF(denominator, 0)` |
| Average of pre-averaged groups | mean is wrong whenever group sizes differ | `SUM(numerator) / SUM(denominator)` over raw rows |
| `GROUP BY` missing a selected column | MySQL returns an arbitrary row's value; PG errors 42803 | group by every non-aggregated column, or aggregate it deliberately |
| `LIMIT` without `ORDER BY` | a different row on every run; flaky tests and screenshots | always pair `LIMIT` with a total ordering including a tiebreaker |
| Float used for money | cents off, reconciliation breaks after aggregation | `numeric`/`decimal`, or integer minor units |
| Function on an indexed column in `WHERE` | sudden seq scan after a "harmless" refactor | rewrite as a range predicate, or index the expression |
| `SELECT *` in application code | breaks on column add/reorder, drags wide columns over the wire | name the columns |
| `UPDATE`/`DELETE` with a wrong or missing `WHERE` | irreversible data loss in one statement | `BEGIN; SELECT` the target rows first, then update by primary key |
| Long transaction holding locks | vacuum starved, bloat, writers queuing | keep transactions short; never wait on user input inside one |
| Inconsistent lock ordering across transactions | deadlock (40P01) under concurrency | acquire locks in one canonical order, retry on deadlock |
| Unbounded query in a request path | p99 latency spikes, connection pool exhaustion | `statement_timeout`, pagination, and a hard row cap |

## Debugging

There is no source-level debugger: you debug by inspecting the plan and the data at each stage.

```sql
-- 1. Is it the plan or the data? Compare estimated to actual rows.
EXPLAIN (ANALYZE, BUFFERS) SELECT ...;

-- 2. Bisect the query: run each CTE/join separately and compare counts.
SELECT count(*) FROM a;
SELECT count(*) FROM a JOIN b USING (k);       -- if this is > count(a), you have fan-out

-- 3. Confirm the grain before trusting any aggregate.
SELECT k, count(*) FROM fact GROUP BY k HAVING count(*) > 1 LIMIT 10;

-- 4. Find the blocker, not just the blocked.
SELECT pid, pg_blocking_pids(pid), query FROM pg_stat_activity WHERE cardinality(pg_blocking_pids(pid)) > 0;

-- 5. Re-time after refreshing statistics, to separate a bad plan from bad data.
ANALYZE fact_orders;
```

```bash
# 6. Which statement is responsible in aggregate, not per call?
psql appdev -c "SELECT calls, round(total_exec_time) AS total_ms, left(query, 60)
                 FROM pg_stat_statements ORDER BY total_exec_time DESC LIMIT 10;"
```

A plan tells you three things at a glance: the estimated-versus-actual row ratio at each node (a 1000x gap means stale statistics or a correlated predicate the planner cannot see), which scan type was chosen (`Seq Scan` on a large table with a selective filter means no usable index), and whether work spilled (`Sort Method: external merge Disk:` or `Batches > 1` on a hash join means the row count exceeded memory).

The three tells that identify the usual culprit: a `Nested Loop` whose inner node loops tens of thousands of times (missing index on the join key); a row count that grows at a join step where it should stay flat (fan-out); and a query that is correct in isolation but wrong from the application (parameter type mismatch causing an implicit cast, or a different isolation level).

Two practical habits: get the plan as JSON when you need to diff it (`EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)`), because the text format shifts line numbers; and reproduce with the *actual* parameter values, since a prepared statement planned for a parameter matching 0 rows and executed with one matching a million is the classic "fast in psql, slow in the app".

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `column "x" must appear in the GROUP BY clause or be used in an aggregate function` (42803) | a selected column is neither grouped nor aggregated | add it to `GROUP BY`, or wrap it in `MIN`/`MAX` deliberately |
| `operator does not exist: integer = character varying` (42883) | comparing mismatched types; no implicit cast exists | cast the parameter explicitly to the column type |
| `duplicate key value violates unique constraint "x_pkey"` (23505) | the row already exists or the sequence is behind | `ON CONFLICT DO NOTHING/UPDATE`, or reset the sequence |
| `deadlock detected` (40P01) | two transactions acquired locks in opposite order | retry the transaction; fix lock ordering at the source |
| `could not serialize access due to concurrent update` (40001) | serializable/repeatable-read conflict, not a bug in the query | retry the whole transaction with backoff |
| `canceling statement due to statement timeout` (57014) | the timeout you set fired before the query finished | fix the plan; do not just raise the timeout |
| `relation "x" does not exist` (42P01) | wrong schema on `search_path`, or the migration did not run | qualify with the schema; check `\dt` and migration history |
| `syntax error at or near "x"` | usually a trailing comma, a reserved word used as an identifier, or a dialect mismatch | quote the identifier; check which engine you are targeting |
| `Expression #1 of SELECT list is not in GROUP BY clause ...` (MySQL, `only_full_group_by`) | strict grouping enabled | group by the column, or aggregate it |
| `Invalid column name 'x'` (SQL Server) | identifier does not exist or is out of scope in the current statement | qualify the table alias; check the schema prefix |
| `database is locked` (SQLite) | a second writer while one holds the write lock | enable WAL, shorten transactions, retry with backoff |

## Performance

Cost is almost always I/O and row volume, not CPU: reading more pages than necessary, producing more rows than the final answer needs, or spilling a sort/hash to disk because the intermediate set is large. Measure first with `EXPLAIN (ANALYZE, BUFFERS)` — buffers read and actual rows per node tell you where the volume is — then confirm aggregate impact with `pg_stat_statements` sorted by `total_exec_time`, not by mean, because a cheap query called a million times usually wins.

1. Fix the row volume at the source: filter before joining, drop the fan-out, and aggregate before the join. This is usually a 10-100x change and costs no infrastructure.
2. Index the actual predicates and join keys — a composite index ordered `(equality_cols, range_col)` matches how the planner uses it; an index on the wrong column order will not be used.
3. Reduce the columns and rows crossing the network: name columns instead of `SELECT *`, paginate, and push `LIMIT` into the query instead of the client.
4. Replace `OFFSET` pagination with keyset pagination so page 5000 costs the same as page 1.
5. Kill N+1 access from the application: batch the ids into one `WHERE id = ANY(:ids)` or a join, rather than a query per row.
6. Refresh statistics (`ANALYZE`) and check for stale or default estimates; a bad plan on good data is almost always a statistics problem.
7. Add a covering index (`INCLUDE`) so an index-only scan answers the query without touching the heap, and use partial indexes for hot subsets (`WHERE status = 'open'`).

The optimisation that wastes time: adding `DISTINCT` to remove duplicates caused by a bad join. It hides the fan-out, makes the query slower by forcing a sort or hash, and leaves the inflated aggregate in place. The same goes for raising `work_mem` or `statement_timeout` before you have read a plan — both move the symptom and let the real cost keep growing.

`work_mem` deserves its own warning. It is per sort and per hash node, not per connection, so a query with five sorts uses five times the setting, and the setting is multiplied by every concurrent connection. Raising it globally is how a database starts swapping. Raise it for the session or the statement (`SET LOCAL work_mem = '64MB'`) after you have confirmed the spill.

## Transactions and concurrency

Every engine gives you isolation levels with different names and different actual behaviour; read the documentation for the one you deploy.

- **Read committed** (PostgreSQL default) takes a new snapshot per statement, so two reads in one transaction can see different data. **Repeatable read** pins the snapshot per transaction. **Serializable** adds predicate locking and aborts on a conflict — you must retry.
- **MySQL/InnoDB defaults to repeatable read**, and its gap locks make range scans block inserts into the gaps. That is why a `SELECT ... FOR UPDATE` on a range in MySQL can deadlock where PostgreSQL would not.
- **SQLite serialises all writers.** WAL mode lets readers proceed during a write, but there is still exactly one writer at a time.
- **Lock ordering** is the only structural fix for deadlocks: pick a canonical order for multi-table updates (usually ascending primary key) and every transaction follows it. Retry on 40P01/1213 regardless — a deadlock is a normal event, not a bug in your SQL.
- **Long transactions** hurt even when they only read: they hold back the xmin horizon, so vacuum cannot reclaim dead tuples and the table bloats. A dashboard with `idle in transaction` connections is the usual culprit; set `idle_in_transaction_session_timeout`.

## Testing and CI

SQL is testable, just not with the tools you expect from application code. The pattern that works: a real database, a migration-applied schema, and assertions written in SQL.

```sql
-- tests/test_orders_constraints.sql  (pgTAP)
BEGIN;
SELECT plan(3);

SELECT has_table('orders');
SELECT col_not_null('orders', 'total_cents');
SELECT throws_ok(
    $$ INSERT INTO orders (customer_id, status, total_cents) VALUES (1, 'paid', -5) $$,
    '23514', NULL, 'negative totals are rejected by the CHECK'
);

SELECT * FROM finish();
ROLLBACK;
```

```bash
pg_prove -d apptest db/tests/*.sql
```

With no framework at all, wrap each test in a transaction that rolls back and raise from a `DO` block when an assertion fails.

CI rules worth adopting: apply migrations from scratch on every build (it catches the migration that only works on a database that already had the table); run the same suite against the oldest and newest supported engine version; fail the build if `sqlfluff lint` reports anything above a warning; and keep a `db/tests/` assertion for every constraint you rely on, because the constraint is the only invariant that survives concurrent writers.

For analytical models, `dbt test` covers the same ground differently — `unique`, `not_null`, `relationships` and `accepted_values` on models, plus custom tests for grain. The important one is a uniqueness test on the model's declared grain; without it a fan-out join silently doubles your revenue number.

## Security

- **String-concatenated SQL** — the classic injection. Fix: parameterised statements only (`$1`, `?`, named parameters); never interpolate values, and treat table/column names as an allowlist, not as parameters.
- **Over-privileged application role** — a compromised app that can `DROP` or read every schema turns one bug into a full breach. Fix: one role per service, `SELECT/INSERT/UPDATE/DELETE` on named tables only, no `SUPERUSER`, no `CREATEDB`, separate migration role.
- **`SECURITY DEFINER` functions without a pinned `search_path`** (PostgreSQL) — an attacker who can create objects in a schema earlier on the path executes their code as the definer. Fix: `SET search_path = pg_catalog, public` on the function, and revoke `CREATE` on `public` from ordinary users.
- **Dynamic SQL inside stored procedures** — `EXECUTE 'SELECT ... ' || user_input` re-opens injection at the database layer. Fix: `EXECUTE ... USING` with bound parameters, or `quote_ident`/`quote_literal` for anything that cannot be bound.
- **Missing row-level isolation in multi-tenant tables** — one forgotten `WHERE tenant_id = ...` leaks another customer's data. Fix: row-level security policies plus a session-scoped tenant setting, so the filter cannot be omitted.
- **Sensitive data in plaintext columns and logs** — PII, tokens, card fragments in the table, and the same values echoed into `pg_stat_statements`, slow-query logs, or error messages. Fix: encrypt at the column or application layer, never log parameter values, and redact error text returned to clients.

## Where it hurts at scale

- **Connection count is the first wall.** PostgreSQL forks a process per connection and each costs memory, so a few hundred is the practical ceiling; put PgBouncer in transaction mode in front and keep the pool smaller than the CPU count times four. MySQL threads are cheaper but not free, and SQLite has no server to pool at all.
- **Vacuum is a background job you depend on.** Dead tuples accumulate until autovacuum catches up, and a long-running transaction or a replication slot can stop it entirely. Watch `pg_stat_user_tables.n_dead_tup` and the oldest `xmin`; bloat is a slow, silent performance regression.
- **Analytics and transactions fight.** A reporting query on the primary competes for the buffer pool and holds a snapshot open. Use a replica, or a columnar store, and accept replication lag explicitly in the product.
- **Migrations on a live large table are the riskiest routine change.** `ALTER TABLE ... ADD COLUMN ... DEFAULT` rewrote the table before PostgreSQL 11; adding a constraint without `NOT VALID` takes a full scan; renaming a column breaks every running query. Use the expand-migrate-contract sequence: add the new column nullable, backfill in batches, dual-write, switch reads, then drop the old one.

## Review checklist

1. Does every join have a stated cardinality, and would a one-to-many multiply any aggregate below it?
2. Is the grain of the result explicit, and does a `GROUP BY ... HAVING count(*) > 1` on the key come back empty?
3. Are all `NULL` paths handled — `IS NULL`, `COALESCE`, `NOT EXISTS` instead of `NOT IN`?
4. Are time ranges half-open and timezone-explicit, and is `now()` evaluated once rather than per row?
5. Is money `numeric` or integer minor units, and is every division guarded with `NULLIF`?
6. Does every `LIMIT` have a deterministic total `ORDER BY` including a unique tiebreaker?
7. Did `EXPLAIN` run on a production-sized dataset, and is there a `Seq Scan` on a large table with a selective filter?
8. Are writes wrapped in a transaction, with the target rows selected and counted before the `UPDATE` or `DELETE`?
9. Are all values parameterised, and is there no string concatenation building SQL anywhere in the diff?
10. Do new columns carry `NOT NULL` with a default, an explicit `CHECK`, and an index if they are used in joins or filters?
11. Is the migration forward-only, reviewed, and safe on a large table (no blocking rewrite, `CREATE INDEX CONCURRENTLY` where supported)?
12. Do new queries have a `statement_timeout`-compatible cost, and are they covered by at least one test asserting row counts on known fixtures?

## History and versions

SEQUEL was developed at IBM by Donald Chamberlin and Raymond Boyce in the early 1970s for System R; the name changed to SQL for trademark reasons, Oracle shipped the first commercial implementation in 1979, and ANSI standardised it in 1986 with ISO following in 1987. SQL-92 is the version that fixed the shape of the language everyone still uses; SQL:1999 added recursive CTEs and triggers, SQL:2003 added window functions and `MERGE`, SQL:2016 added JSON, and SQL:2023 added property graphs and a standard JSON constructor set.

The implementations diverged early and never reconverged: PostgreSQL descends from Berkeley's POSTGRES (1986) through Postgres95; MySQL came from MySQL AB in 1995 and forked into MariaDB in 2009; SQLite started in 2000 as a Tcl extension; SQL Server came from Sybase in 1989 and was rewritten by Microsoft for 7.0 in 1998.

Version-sensitive behaviour to check per project rather than assume:

- **PostgreSQL**: declarative partitioning arrived in 10, `ADD COLUMN` with a non-volatile default stopped rewriting the table in 11, CTEs became inlinable in 12 (add `MATERIALIZED` to opt out), `MERGE` arrived in 15. Major versions get five years of support, so an unsupported version is a security finding.
- **MySQL**: 8.0 replaced `ONLY_FULL_GROUP_BY` defaults, added window functions, CTEs and `EXPLAIN ANALYZE` (8.0.18). 8.4 is an LTS line where `mysql_native_password` is disabled by default (it is removed outright in 9.0) — the most common upgrade break, and the fix is `caching_sha2_password` plus a driver that supports it. Innovation releases (9.x) are short-lived; do not put one in production by accident.
- **SQLite**: `STRICT` tables (3.37), `RETURNING` (3.35), `FULL OUTER JOIN` and `RIGHT JOIN` (3.39), `ON CONFLICT` upsert (3.24). The file format has been stable since 3.0.0 in 2004, which is why SQLite files outlive the applications that wrote them.
- **SQL Server**: `OFFSET/FETCH` requires 2012+, `STRING_AGG` 2017+, `GENERATE_SERIES` 2022+. Compatibility levels change behaviour per database, so the server version alone does not tell you what the optimiser will do.

## Window functions in practice

A window function computes over a set of rows related to the current one without collapsing them, which is what makes it the right tool for "latest per group", running totals and deltas. The clause has three independent parts and every bug is in one of them: `PARTITION BY` (the group), `ORDER BY` (the order inside the group), and the frame (which rows the function sees).

The frame default is the trap. With an `ORDER BY` and no frame clause, the frame is `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`, and **`RANGE` includes peers** — every row with the same `ORDER BY` value. So a running total over rows that share a timestamp jumps by the whole peer group at once, which looks like double counting.

```sql
-- wrong when several orders share a second: each row sees the whole peer group
SUM(total_cents) OVER (ORDER BY placed_at) AS running_cents

-- deterministic: exactly the rows up to and including this one
SUM(total_cents) OVER (ORDER BY placed_at, id ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_cents
```

Use `ROWS` whenever you mean "physical rows"; use `RANGE` only when you mean "all rows within this value", which is what makes interval frames like `RANGE BETWEEN interval '7 days' PRECEDING AND CURRENT ROW` work — and that form needs exactly one `ORDER BY` column of a comparable type.

The ranking functions differ in a way that changes results, not just numbers: `ROW_NUMBER` is unique and arbitrary among ties, `RANK` leaves gaps after ties (1,1,3), `DENSE_RANK` does not (1,1,2), and `NTILE(n)` splits into buckets by position, so adding rows reshuffles every bucket. For "top N per group" you want `ROW_NUMBER` inside a CTE and a `WHERE rn <= N` outside; `RANK` will return more than N rows when there are ties.

```sql
-- one row per customer: the latest paid order, no self-join, no DISTINCT
WITH ranked AS (
    SELECT o.*,
           ROW_NUMBER() OVER (PARTITION BY o.customer_id
                              ORDER BY o.placed_at DESC, o.id DESC) AS rn
    FROM orders o
    WHERE o.status = 'paid'
)
SELECT c.email, r.placed_at, r.total_cents
FROM ranked r
JOIN customer c ON c.id = r.customer_id
WHERE r.rn = 1;
```

A moving average over a date spine, which is the other shape you will write constantly. The spine matters: without it, days with no orders vanish and the average is over the wrong denominator.

```sql
WITH spine AS (
    SELECT generate_series(date '2025-01-01', date '2025-03-31', interval '1 day')::date AS d
), daily AS (
    SELECT placed_at::date AS d, SUM(total_cents) AS cents
    FROM orders
    WHERE status = 'paid'
    GROUP BY 1
)
SELECT s.d,
       COALESCE(daily.cents, 0) AS cents,
       ROUND(AVG(COALESCE(daily.cents, 0)) OVER (
           ORDER BY s.d ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
       ), 2) AS ma7
FROM spine s
LEFT JOIN daily USING (d)
ORDER BY s.d;
```

Three more that pay for themselves:

- **Deltas with `LAG`/`LEAD`.** `total_cents - LAG(total_cents) OVER (ORDER BY placed_at)` gives change per row; the first row is `NULL`, so wrap it in `COALESCE` when the consumer cannot handle nulls.
- **Deduplication.** `DELETE ... USING` a `ROW_NUMBER()` subquery is the safe way to collapse duplicates — the `USING` form is PostgreSQL; MySQL needs a self-join against a derived table, and SQLite needs `rowid IN (SELECT ...)`.
- **`QUALIFY`.** Snowflake, BigQuery, DuckDB and Teradata let you filter on a window alias directly. PostgreSQL, MySQL and SQL Server do not, so the portable form is always the CTE above.

Dialect edges that bite: PostgreSQL does not support `COUNT(DISTINCT x) OVER (...)` — rewrite as a subquery or a `DISTINCT` aggregate join. MySQL 8 and SQL Server support window functions but not `NULLS LAST` (MySQL sorts `NULL` first on `ASC`; emulate with `ORDER BY col IS NULL, col`). And window functions are evaluated after `HAVING` but before `DISTINCT`, which is why `DISTINCT` over a windowed result can silently collapse the rows you just ranked.

## CTEs, recursion and query shape

A CTE is a named subquery, not a materialised table. Since PostgreSQL 12 the planner inlines non-recursive CTEs that are referenced once, which is usually what you want; `MATERIALIZED` forces the old behaviour when the CTE is expensive and referenced several times, and `NOT MATERIALIZED` forces inlining when the planner guessed wrong.

```sql
WITH recent AS MATERIALIZED (
    SELECT * FROM orders WHERE placed_at >= now() - interval '7 days'
)
SELECT status, count(*) FROM recent GROUP BY status;
```

Recursive CTEs are the only portable way to walk a hierarchy, and the two things that go wrong are unbounded depth and cycles. Guard both in the query rather than in the application.

```sql
WITH RECURSIVE org AS (
    SELECT id, manager_id, name, 1 AS depth, ARRAY[id] AS path
    FROM employee
    WHERE manager_id IS NULL
  UNION ALL
    SELECT e.id, e.manager_id, e.name, o.depth + 1, o.path || e.id
    FROM employee e
    JOIN org o ON e.manager_id = o.id
    WHERE NOT e.id = ANY (o.path)     -- cycle guard
      AND o.depth < 10                -- depth guard
)
SELECT repeat('  ', depth - 1) || name AS tree, depth
FROM org
ORDER BY path;
```

`UNION` (not `UNION ALL`) also stops cycles, at the cost of a sort on every iteration and no `path` column to order by. PostgreSQL 14+ has a standard `CYCLE` clause; MySQL 8 has `WITH RECURSIVE` but no `CYCLE`, so the path array is the portable pattern. Remember the recursion is iterative under the hood: each round is one scan of the working table, so a million-node graph is a million-round query, not one pass.

`LATERAL` is the join that lets the right side reference the left — the correct way to write "top 3 per group" without a window function:

```sql
SELECT c.email, o.id, o.total_cents
FROM customer c
CROSS JOIN LATERAL (
    SELECT id, total_cents
    FROM orders
    WHERE customer_id = c.id
    ORDER BY placed_at DESC, id DESC
    LIMIT 3
) o;
```

This is a nested loop by construction, so it is fast for a handful of customers and fatal for a hundred thousand — the planner cannot turn it into a hash join. `LEFT JOIN LATERAL ... ON true` is the same thing with null rows preserved.

For multi-level reporting, `GROUPING SETS`, `ROLLUP` and `CUBE` replace a `UNION ALL` of three queries, and `GROUPING()` tells you which columns are null because of the rollup rather than because the data is null:

```sql
SELECT COALESCE(c.region, '(all regions)') AS region,
       COALESCE(to_char(o.placed_at, 'YYYY-MM'), '(all months)') AS month,
       SUM(o.total_cents) / 100.0 AS revenue
FROM orders o
JOIN customer c ON c.id = o.customer_id
WHERE o.status = 'paid'
GROUP BY ROLLUP (c.region, to_char(o.placed_at, 'YYYY-MM'))
ORDER BY 1, 2;
```

`FILTER (WHERE ...)` is the cleaner alternative to `SUM(CASE WHEN ... THEN 1 ELSE 0 END)` and is supported in PostgreSQL and SQLite 3.30+ but not MySQL or SQL Server:

```sql
SELECT customer_id,
       COUNT(*)                                        AS orders,
       COUNT(*) FILTER (WHERE status = 'paid')          AS paid_orders,
       SUM(total_cents) FILTER (WHERE status = 'paid')  AS paid_cents
FROM orders
GROUP BY customer_id;
```

Choosing the container matters as much as the query: a CTE is scoped to one statement, a `VIEW` is a saved statement re-planned on every use, a `MATERIALIZED VIEW` is a stored result you must refresh (`REFRESH MATERIALIZED VIEW CONCURRENTLY` needs a unique index), and a temp table is a physical copy that costs writes but gives the planner statistics. Reach for the temp table only when the planner is making bad estimates on a large intermediate set; `ANALYZE` on a temp table is the step people forget.

## Migrations and zero-downtime DDL

A migration on a live table is the riskiest routine change in the system, because most `ALTER TABLE` forms take an `ACCESS EXCLUSIVE` lock — they wait behind every running query and block every new one. Two settings make the difference between a deploy and an outage:

```sql
SET lock_timeout = '3s';        -- fail instead of queueing behind a long query
SET statement_timeout = '30s';
```

With `lock_timeout` set, a blocked `ALTER` errors out (`55P03: canceling statement due to lock timeout`) and you retry, instead of the lock queue draining the whole application behind it. Wrap the retry in the migration tool or a shell loop; a lock that waits is worse than a lock that fails.

What each operation actually costs in PostgreSQL (check the docs for your version, this table has changed across majors):

| Operation | Lock | Rewrite? |
|---|---|---|
| `ADD COLUMN` without default | `ACCESS EXCLUSIVE`, brief | no |
| `ADD COLUMN ... DEFAULT <non-volatile>` | `ACCESS EXCLUSIVE`, brief (11+) | no |
| `ADD COLUMN ... DEFAULT <volatile>` | `ACCESS EXCLUSIVE` | yes — full rewrite |
| `DROP COLUMN` | `ACCESS EXCLUSIVE`, brief | no, but breaks running code |
| `ALTER COLUMN TYPE` | `ACCESS EXCLUSIVE` | usually yes |
| `SET NOT NULL` | `ACCESS EXCLUSIVE` | full scan (use the `CHECK` route) |
| `ADD CONSTRAINT ... NOT VALID` | `SHARE ROW EXCLUSIVE`, brief | no |
| `VALIDATE CONSTRAINT` | `SHARE UPDATE EXCLUSIVE` | scan, no blocking writes |
| `CREATE INDEX CONCURRENTLY` | `SHARE UPDATE EXCLUSIVE` | no blocking, can leave an invalid index |

The expand-migrate-contract sequence is the only pattern that is safe on a table with traffic. Renaming `email` to `email_address`, in order, each step its own deploy:

```sql
-- 1. expand: new nullable column, no default, no lock held
ALTER TABLE customer ADD COLUMN email_address text;

-- 2. dual-write from the application, then backfill in batches so no transaction is long
UPDATE customer SET email_address = email
WHERE id BETWEEN 1 AND 10000 AND email_address IS NULL;

-- 3. enforce, without a blocking scan
ALTER TABLE customer ADD CONSTRAINT customer_email_address_nn
    CHECK (email_address IS NOT NULL) NOT VALID;
ALTER TABLE customer VALIDATE CONSTRAINT customer_email_address_nn;
ALTER TABLE customer ALTER COLUMN email_address SET NOT NULL;   -- now cheap

-- 4. index concurrently, and check it is valid before relying on it
CREATE INDEX CONCURRENTLY customer_email_address_idx ON customer (email_address);
SELECT indexrelid::regclass, indisvalid FROM pg_index
WHERE indexrelid = 'customer_email_address_idx'::regclass;

-- 5. contract: stop writing the old column, deploy, wait a release, then drop
ALTER TABLE customer DROP COLUMN email;
```

Four rules underneath that sequence. **Never rename in place** — a rename is a break for every running query and every prepared statement, so add-copy-switch instead. **Backfill in bounded batches** with a `WHERE ... AND col IS NULL` predicate, committing between batches, so vacuum can keep up and no transaction holds a snapshot for an hour. **`CREATE INDEX CONCURRENTLY` cannot run inside a transaction block**, so most migration tools need it in a file marked non-transactional (Flyway: `-- flyway:executeInTransaction=false`). And **a failed concurrent index build leaves an `indisvalid = false` index** that still costs writes; drop and retry rather than re-running.

Tooling, and what each is good at: Flyway (SQL-first, checksums, `flyway repair` for a checksum drift after a hotfix), Liquibase (XML/YAML changelogs, database-agnostic), Alembic (Python, autogenerate from models — read the generated diff before trusting it), dbmate and golang-migrate (single binary, one file per step), Atlas (declarative schema plus a plan/diff step, which is what you want if you think in schemas rather than scripts), Sqitch (dependency-ordered, with a verify step per change).

MySQL's implicit commit on DDL is the difference that hurts: there is no transactional rollback for a failed migration, so a half-applied change is the state you are in. Keep each migration to one statement and make every step idempotent (`IF NOT EXISTS`, `IF EXISTS`) so a retry is safe.

## A debugging session

Three reports, three different root causes, one method: measure, then read the plan, then fix the cause.

**Case 1 — "the dashboard was fast yesterday".** Start from the aggregate, not the single call:

```sql
SELECT calls, round(total_exec_time) AS total_ms, round(mean_exec_time, 1) AS mean_ms,
       rows, left(query, 70) AS query
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 10;
```

One row shows 4.2 million calls, 0.4 ms mean, 28 minutes of total time. That is not a slow query, it is an N+1 from the application — the fix is in the code, not the database. A different row shows 12 calls, 9,800 ms mean; that is the one to plan-read:

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM orders WHERE customer_id = 4242 ORDER BY placed_at DESC LIMIT 50;
```

```text
 Limit  (cost=0.00..8412.10 rows=50 width=61) (actual time=812.4..812.5 rows=50 loops=1)
   ->  Sort  (cost=0.00..8412.10 rows=41 width=61) (actual time=812.4..812.4 rows=50 loops=1)
         Sort Key: placed_at DESC
         Sort Method: top-N heapsort  Memory: 32kB
         ->  Seq Scan on orders  (cost=0.00..8412.10 rows=41 width=61) (actual time=0.021..790.1 rows=18422 loops=1)
               Filter: (customer_id = 4242)
               Rows Removed by Filter: 981578
 Planning Time: 0.180 ms
 Execution Time: 812.9 ms
```

The estimate is `rows=41`, the actual is 18,422 — a 449x gap — and the filter removed 981,578 rows to produce 50. Two separate problems in one plan. There is no index on `customer_id`, so a full scan is the only option the planner has. And the estimate is stale: `ANALYZE` has not run since the bulk load that grew this table, so the histogram still describes a much smaller `orders`. The gap is what turns into a `Nested Loop` when this predicate appears in a join, which is the version of this bug that pages someone at 3 a.m. Fix both, in this order:

```sql
CREATE INDEX CONCURRENTLY orders_customer_placed_idx ON orders (customer_id, placed_at DESC);
ANALYZE orders;
```

Then re-run the same `EXPLAIN (ANALYZE, BUFFERS)`: the plan becomes `Index Scan using orders_customer_placed_idx`, `rows=50`, execution 0.14 ms. Note the index is `(customer_id, placed_at DESC)` — equality column first, the sort column second, which lets the index supply the `ORDER BY` and removes the sort node entirely.

**Case 2 — "revenue doubled".** The query looks right and the number is exactly 2x for customers with two addresses:

```sql
-- the grain is silently one row per (order, address)
SELECT SUM(o.total_cents)
FROM orders o
JOIN customer c ON c.id = o.customer_id
JOIN address a ON a.customer_id = c.id;      -- fan-out: two addresses, two rows
```

Confirm before fixing, always:

```sql
SELECT count(*) FROM orders WHERE status = 'paid';                      -- 18422
SELECT count(*) FROM orders o JOIN address a ON a.customer_id = o.customer_id;  -- 36844
```

The fix is to aggregate at the grain of the answer, not to add `DISTINCT`:

```sql
WITH paid AS (
    SELECT customer_id, SUM(total_cents) AS cents
    FROM orders WHERE status = 'paid'
    GROUP BY customer_id
)
SELECT SUM(p.cents) FROM paid p
JOIN customer c ON c.id = p.customer_id
JOIN address a ON a.customer_id = c.id;      -- safe: p is one row per customer
```

**Case 3 — "fast in psql, slow from the application".** Same query, same data, different time. The usual cause is a prepared statement with a generic plan: the driver prepares `WHERE tenant_id = $1` once, the planner commits to a plan for the average tenant, and your largest tenant gets a nested loop. Confirm with `EXPLAIN (ANALYZE, BUFFERS)` on both sides — if the app's plan differs from psql's, it is plan caching, not data.

```sql
SHOW plan_cache_mode;                     -- auto (default): switches to generic after 5 executes
SET plan_cache_mode = force_custom_plan;  -- test the hypothesis without a code change
```

The durable fixes are a `plan_cache_mode` setting per role, or `/*+ */`-free query shapes the planner handles well at both extremes (usually a composite index that serves the generic plan too). The other classic version of this case is a type mismatch: the driver sends `text` for an `integer` column, the comparison gets an implicit cast, and the index on the column is no longer usable — visible in the plan as `Filter: ((id)::text = '123'::text)`.

## Primary sources and version checks

- [PostgreSQL documentation](https://www.postgresql.org/docs/current/)
- [PostgreSQL EXPLAIN](https://www.postgresql.org/docs/current/sql-explain.html)
- [PostgreSQL pg_stat_statements](https://www.postgresql.org/docs/current/pgstatstatements.html)
- [SQLite documentation](https://www.sqlite.org/docs.html)
- [SQLite SQL syntax](https://www.sqlite.org/lang.html)
- [MySQL 8.4 Reference Manual](https://dev.mysql.com/doc/refman/8.4/en/)
- [Transact-SQL reference (SQL Server)](https://learn.microsoft.com/en-us/sql/t-sql/language-reference)
- [sqlfluff documentation](https://sqlfluff.com/)
