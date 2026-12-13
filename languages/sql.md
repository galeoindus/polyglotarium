# SQL

**एक नज़र में (हिंदी):** डेटा से बात करने की भाषा — बताओ क्या चाहिए, कैसे लाना है डेटाबेस तय करेगा। हर डेवलपर को आनी चाहिए।

| | |
|---|---|
| पहला रिलीज़ | 1974 (SEQUEL), standardised 1986 — Donald Chamberlin and Raymond Boyce, IBM |
| Paradigm | Declarative, set-based, relational |
| Typing | Static per column, with dialect-specific extensions |
| Memory | Managed by the database engine (buffer pool, WAL, planner) |
| File extension | `.sql` |
| Current version | SQL:2023 standard; dialects differ (PostgreSQL 17–18, MySQL 8.4, SQL Server 2022) |
| TIOBE, Dec 2026 | 8 (1.77%) |

## 1. What it is and where it is used

SQL is the declarative language of relational databases: you describe the result set you want and the query planner decides how to get it. It is the one language that outlives every framework, and the one most application performance problems come from.

**Used for:** application data storage, reporting and analytics, data warehouses, migrations, ETL, on-call debugging.

## 2. Syntax foundations

```sql
-- Monthly revenue per customer, excluding cancelled orders
SELECT
    c.id,
    c.name,
    date_trunc('month', o.created_at) AS month,
    SUM(o.amount) * 1.18            AS revenue_with_gst,
    COUNT(*)                        AS orders
FROM orders o
JOIN customers c ON c.id = o.customer_id
WHERE o.status <> 'cancelled'
  AND o.created_at >= date_trunc('month', CURRENT_DATE) - INTERVAL '3 months'
GROUP BY c.id, c.name, month
HAVING SUM(o.amount) > 10000
ORDER BY revenue_with_gst DESC
LIMIT 50;
```

Clauses run in a fixed order: SELECT, FROM, JOIN, WHERE, GROUP BY, HAVING, ORDER BY, LIMIT. Use `JOIN` rather than comma joins, `EXISTS` rather than `IN` with large subqueries, and always check the query plan for slow queries.

## 3. Syntax highlighting — this language's tokens

How SQL source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in SQL | Colour |
|---|---|---|
| Keyword | `SELECT, FROM, JOIN, GROUP BY` | #569CD6 blue / #C678DD purple |
| Control keyword | `WHERE, HAVING, ORDER BY` | #C586C0 mauve / #C678DD purple |
| String | `'cancelled'` | #CE9178 orange / #98C379 green |
| Comment | `-- note` | #6A9955 green / #5C6370 grey |
| Number | `1.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `SUM()` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `orders` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `o.amount` | #9CDCFE light blue / #E06C75 red |
| Operator | `<>` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Keywords are usually one strong colour (blue or purple); table and column names stay neutral, which is why well-formatted SQL reads like a table of clauses.

## 4. Strengths

- Declarative and portable across engines, with decades of stability.
- Set-based operations are extremely efficient on indexed data.
- ACID transactions give correctness guarantees application code rarely matches.
- Window functions, CTEs and JSON support cover most analytics needs.
- Knowing it well is the fastest way to fix a slow application.

## 5. Weaknesses and traps

- Dialects diverge (PostgreSQL vs MySQL vs T-SQL vs Oracle).
- Easy to write a correct query that is catastrophically slow.
- Business logic hidden in stored procedures is hard to version and test.
- Poor fit for graph or document-shaped data (use the right store).
- NULL semantics surprise almost everyone.

## 6. Common mistakes

- `SELECT *` in production queries.
- Filtering in `HAVING` what belongs in `WHERE`.
- Comparing with `= NULL` instead of `IS NULL`.
- Forgetting that `JOIN` on a one-to-many relation multiplies rows and inflates sums.
- Unbounded `UPDATE`/`DELETE` without a `WHERE` — or without a transaction.

## 7. Best practices in 2026

- Learn `EXPLAIN ANALYZE`; index the columns you filter and join on.
- Use CTEs to keep complex queries readable, and comments to explain the business rule.
- Money in `NUMERIC`/`DECIMAL`, never `FLOAT`.
- Migrations as versioned files, reviewed like code, with a rollback path.
- Always test a destructive statement inside a transaction first.
- Use parameterised queries — never string concatenation — to prevent injection.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Databases | PostgreSQL, MySQL/MariaDB, SQLite, SQL Server, Oracle |
| Analytics | BigQuery, Snowflake, Redshift, DuckDB |
| Migration | Flyway, Liquibase, Alembic, Rails migrations |
| Clients | psql, DBeaver, DataGrip, pgAdmin |
| Extensions | PostGIS, pgvector, TimescaleDB |
| Linting | sqlfluff, pganalyze |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the SQL idiom: set-based thinking, joins, window functions and query plans | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** data must be stored, queried, joined, aggregated or reported on — which is almost every application.
- **Avoid when:** row-by-row procedural logic in the database, or modelling document or graph data that needs a different store.
- **Compared with:** the only truly universal data language; far faster than doing joins in application code; unlike any other language because it is declarative.
