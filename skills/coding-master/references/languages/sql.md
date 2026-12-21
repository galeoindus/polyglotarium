# SQL

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Declarative, set-based; static per-column types enforced by the engine, no inference on stored data |
| Runtime or VM | The database server itself (PostgreSQL, MySQL/MariaDB, SQL Server, SQLite, BigQuery, Snowflake); the client only ships text |
| Package and build tool | No package manager; schema changes ship as ordered migrations — Flyway, Liquibase, Alembic, dbmate, Atlas, Sqitch |
| Test runner | pgTAP (PostgreSQL), tSQLt (SQL Server), `dbt test` for analytical models |
| Linter | `sqlfluff` (multi-dialect), plus engine-side `EXPLAIN` review |
| Formatter | `sqlfluff fix`, `pgFormatter`, `sql-formatter` |
| Debugger | No source debugger; `EXPLAIN (ANALYZE, BUFFERS)` plus step-wise `SELECT count(*)` is the debugger |
| Profiler | `pg_stat_statements` and `auto_explain` (PG), Performance Schema (MySQL), Query Store (SQL Server) |

## Snapshot

SQL is declarative and set-based: you state the result you want and the planner decides how to compute it, which is why the same query text can run in 3 ms or 3 minutes depending on statistics and indexes. Types are static and column-scoped, but coercion rules differ per engine, so implicit casts are a portability trap rather than a convenience. Memory is managed entirely by the server: buffer pool, `work_mem` (PG) or sort/temp buffers decide whether a sort or hash runs in RAM or spills to disk, and that single fact explains most latency cliffs. Concurrency is transactional and isolation-level-driven — readers rarely block writers, writers block writers, and long transactions hold back vacuum and bloat tables. Execution happens over a client protocol (`psql`, a driver, an ORM); there is no build step, so the "artifact" you deploy is a migration. Today SQL is the substrate under nearly every application, plus the primary language of analytics warehouses and BI.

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

## Idioms that matter

- Learn the logical order — `FROM/JOIN` → `WHERE` → `GROUP BY` → `HAVING` → window → `SELECT` → `DISTINCT` → `ORDER BY` → `LIMIT` — because `SELECT` aliases are invisible in `WHERE` but visible in `ORDER BY`, and that asymmetry explains most "why can't it see my alias" errors.
- Aggregate in a subquery before joining one-to-many, or the join multiplies rows and every `SUM` inflates; the correct pattern is `LEFT JOIN (SELECT k, SUM(x) ... GROUP BY k)`.
- Prefer `NOT EXISTS` over `NOT IN` when the subquery can yield `NULL`, because `x NOT IN (1, NULL)` evaluates to unknown and silently returns zero rows.
- Use half-open ranges for time: `ts >= :start AND ts < :end`. `BETWEEN` on a timestamp excludes everything after midnight of the last day.
- Put the filter for a `LEFT JOIN` in the `ON` clause, never in `WHERE`; a `WHERE` predicate on the right table discards the null rows and turns the outer join into an inner one.
- Reach for window functions instead of self-joins: `ROW_NUMBER() OVER (PARTITION BY k ORDER BY ts DESC)` for latest-per-group, `SUM() OVER (ORDER BY ts ROWS UNBOUNDED PRECEDING)` for running totals, `LAG` for deltas.
- Cast money to `numeric(12,2)` or store integer minor units; `float` and `double` cannot represent 0.10 and rounding drift shows up in reconciliation, not in tests.
- Store timestamps as `timestamptz` (or UTC `timestamp` with a documented convention) and convert at the edge; naive local timestamps break across DST and across regions.
- Paginate by keyset, not `OFFSET`: `WHERE (ts, id) < (:ts, :id) ORDER BY ts DESC, id DESC LIMIT 50` stays constant-time, while `OFFSET 100000` makes the server walk and discard 100 000 rows.
- Let the database enforce invariants — `NOT NULL`, `UNIQUE`, `CHECK`, `FOREIGN KEY` — because application-level checks lose to concurrent writers; the constraint is the only thing that holds under a race.
- `COUNT(*)` counts rows, `COUNT(col)` counts non-null values, `COUNT(DISTINCT col)` counts distinct non-null values; choose deliberately and label the metric in the query comment.
- Make identifier portability explicit: `LIMIT`/`OFFSET` (PG, MySQL, SQLite) vs `TOP` (SQL Server) vs `FETCH FIRST n ROWS ONLY` (standard), and `DISTINCT ON`/`QUALIFY` are not universal.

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
| Implicit string-to-date cast | works in dev, wrong rows or a seq scan in prod | explicit `CAST`/`TO_DATE`; compare like types |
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

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `column "x" must appear in the GROUP BY clause or be used in an aggregate function` (42803) | a selected column is neither grouped nor aggregated | add it to `GROUP BY`, or wrap it in `MIN`/`MAX` deliberately |
| `operator does not exist: integer = character varying` (42883) | comparing mismatched types; no implicit cast exists | cast the parameter explicitly to the column type |
| `null value in column "x" violates not-null constraint` (23502) | an insert/update omitted a required column | supply the value, or add a deliberate `DEFAULT` |
| `duplicate key value violates unique constraint "x_pkey"` (23505) | the row already exists or the sequence is behind | `ON CONFLICT DO NOTHING/UPDATE`, or reset the sequence |
| `insert or update on table "x" violates foreign key constraint` (23503) | referencing a parent row that does not exist, or deleting a referenced parent | insert parents first; use `ON DELETE` policy instead of ad hoc deletes |
| `deadlock detected` (40P01) | two transactions acquired locks in opposite order | retry the transaction; fix lock ordering at the source |
| `could not serialize access due to concurrent update` (40001) | serializable/repeatable-read conflict, not a bug in the query | retry the whole transaction with backoff |
| `canceling statement due to statement timeout` (57014) | the timeout you set fired before the query finished | fix the plan; do not just raise the timeout |
| `relation "x" does not exist` (42P01) | wrong schema on `search_path`, or the migration did not run | qualify with the schema; check `\dt` and migration history |
| `syntax error at or near "x"` | usually a trailing comma, a reserved word used as an identifier, or a dialect mismatch | quote the identifier; check which engine you are targeting |
| `You can't specify target table 'x' for update in FROM clause` (MySQL 1093) | MySQL cannot read and write the same table in one subquery | wrap the subquery in a derived table, or use a join |
| `Expression #1 of SELECT list is not in GROUP BY clause ...` (MySQL, `only_full_group_by`) | strict grouping enabled | group by the column, or aggregate it |
| `Invalid column name 'x'` (SQL Server) | identifier does not exist or is out of scope in the current statement | qualify the table alias; check the schema prefix |
| `division by zero` (22012) | denominator evaluated to 0 for at least one row | `NULLIF(denom, 0)` and decide whether the row should be null or dropped |

## Performance

Cost is almost always I/O and row volume, not CPU: reading more pages than necessary, producing more rows than the final answer needs, or spilling a sort/hash to disk because the intermediate set is large. Measure first with `EXPLAIN (ANALYZE, BUFFERS)` — buffers read and actual rows per node tell you where the volume is — then confirm aggregate impact with `pg_stat_statements` sorted by `total_exec_time`, not by mean, because a cheap query called a million times usually wins.

1. Fix the row volume at the source: filter before joining, drop the fan-out, and aggregate before the join. This is usually a 10-100x change and costs no infrastructure.
2. Index the actual predicates and join keys — a composite index ordered `(equality_cols, range_col)` matches how the planner uses it; an index on the wrong column order will not be used.
3. Reduce the columns and rows crossing the network: name columns instead of `SELECT *`, paginate, and push `LIMIT` into the query instead of the client.
4. Replace `OFFSET` pagination with keyset pagination so page 5000 costs the same as page 1.
5. Kill N+1 access from the application: batch the ids into one `WHERE id = ANY(:ids)` or a join, rather than a query per row.
6. Refresh statistics (`ANALYZE`) and check for stale or default estimates; a bad plan on good data is almost always a statistics problem.
7. Add a covering index (`INCLUDE`) so an index-only scan answers the query without touching the heap, and use partial indexes for hot subsets (`WHERE status = 'open'`).
8. For writes, batch inserts into multi-row `INSERT` or `COPY`, and create indexes after a bulk load rather than maintaining them row by row.

The optimisation that wastes time: adding `DISTINCT` to remove duplicates caused by a bad join. It hides the fan-out, makes the query slower by forcing a sort or hash, and leaves the inflated aggregate in place. The same goes for raising `work_mem` or `statement_timeout` before you have read a plan — both move the symptom and let the real cost keep growing.

## Security

- **String-concatenated SQL** — the classic injection. Fix: parameterised statements only (`$1`, `?`, named parameters); never interpolate values, and treat table/column names as an allowlist, not as parameters.
- **Over-privileged application role** — a compromised app that can `DROP` or read every schema turns one bug into a full breach. Fix: one role per service, `SELECT/INSERT/UPDATE/DELETE` on named tables only, no `SUPERUSER`, no `CREATEDB`, separate migration role.
- **`SECURITY DEFINER` functions without a pinned `search_path`** (PostgreSQL) — an attacker who can create objects in a schema earlier on the path executes their code as the definer. Fix: `SET search_path = pg_catalog, public` on the function, and revoke `CREATE` on `public` from ordinary users.
- **Dynamic SQL inside stored procedures** — `EXECUTE 'SELECT ... ' || user_input` re-opens injection at the database layer. Fix: `EXECUTE ... USING` with bound parameters, or `quote_ident`/`quote_literal` for anything that cannot be bound.
- **Missing row-level isolation in multi-tenant tables** — one forgotten `WHERE tenant_id = ...` leaks another customer's data. Fix: row-level security policies plus a session-scoped tenant setting, so the filter cannot be omitted.
- **Sensitive data in plaintext columns and logs** — PII, tokens, card fragments in the table, and the same values echoed into `pg_stat_statements`, slow-query logs, or error messages. Fix: encrypt at the column or application layer, never log parameter values, and redact error text returned to clients.
- **Unencrypted backups and replicas** — the dump sitting in object storage is the easiest copy to steal. Fix: encrypt at rest, restrict who can restore, and treat a backup as production data.
- **`GRANT ALL ... TO PUBLIC` and default `PUBLIC` privileges** — every role inherits access nobody intended. Fix: revoke from `PUBLIC`, grant explicitly, and audit with `\dp` or `information_schema.role_table_grants`.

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

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://www.postgresql.org/docs/current/](https://www.postgresql.org/docs/current/)
- [https://www.sqlite.org/docs.html](https://www.sqlite.org/docs.html)
