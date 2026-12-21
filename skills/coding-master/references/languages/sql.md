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
| Release cadence | PostgreSQL ships a major version each autumn (17 in 2024, 18 in 2025 — check the current release); MySQL has an 8.4 LTS plus quarterly innovation releases; SQLite ships a point release every few months; SQL Server on an annual-ish cadence |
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
| String concat | `||` and `concat()` | `concat()`; `||` only with `PIPES_AS_CONCAT` | `||` | `+` and `concat()` |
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

```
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
- **MySQL**: 8.0 replaced `ONLY_FULL_GROUP_BY` defaults, added window functions, CTEs and `EXPLAIN ANALYZE` (8.0.18). 8.4 is the current LTS with `mysql_native_password` removed — a common upgrade break. Innovation releases (9.x) are short-lived; do not put one in production by accident.
- **SQLite**: `STRICT` tables (3.37), `RETURNING` (3.35), `FULL OUTER JOIN` and `RIGHT JOIN` (3.39), `ON CONFLICT` upsert (3.24). The file format has been stable since 3.0.0 in 2004, which is why SQLite files outlive the applications that wrote them.
- **SQL Server**: `OFFSET/FETCH` requires 2012+, `STRING_AGG` 2017+, `GENERATE_SERIES` 2022+. Compatibility levels change behaviour per database, so the server version alone does not tell you what the optimiser will do.

## Primary sources and version checks

- [PostgreSQL documentation](https://www.postgresql.org/docs/current/)
- [PostgreSQL EXPLAIN](https://www.postgresql.org/docs/current/sql-explain.html)
- [PostgreSQL pg_stat_statements](https://www.postgresql.org/docs/current/pgstatstatements.html)
- [SQLite documentation](https://www.sqlite.org/docs.html)
- [SQLite SQL syntax](https://www.sqlite.org/lang.html)
- [MySQL 8.4 Reference Manual](https://dev.mysql.com/doc/refman/8.4/en/)
- [Transact-SQL reference (SQL Server)](https://learn.microsoft.com/en-us/sql/t-sql/language-reference)
- [sqlfluff documentation](https://sqlfluff.com/)
