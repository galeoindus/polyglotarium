# T-SQL

**एक नज़र में (हिंदी):** Microsoft SQL Server की भाषा — SQL + procedures + reporting। Windows एंटरप्राइज़ में डेटा का मानक।

| | |
|---|---|
| पहला रिलीज़ | 1989 (Sybase lineage); SQL Server line from 1993 — Microsoft (originally Sybase) |
| Paradigm | Procedural extension of SQL (Transact-SQL) |
| Typing | Static per column; strong typing with implicit conversions |
| Memory | Managed by the SQL Server engine (buffer pool, plan cache) |
| File extension | `.sql, .tsql` |
| Current version | SQL Server 2025 / Azure SQL |
| TIOBE, Dec 2026 | 48 (0.20%) |

## 1. What it is and where it is used

T-SQL is Microsoft's SQL dialect with procedural extensions: variables, `IF`, `TRY...CATCH`, stored procedures, functions, and window functions. It is the language of SQL Server and Azure SQL, and the reporting language of much of the Microsoft enterprise world.

**Used for:** application data, reporting and BI, ETL (SSIS), stored procedures, Azure SQL, data warehousing with columnstore indexes.

## 2. Syntax foundations

```t-sql
DECLARE @gst DECIMAL(5,4) = 0.18;

SELECT
    c.CustomerId,
    c.Name,
    SUM(o.Amount) * (1 + @gst) AS RevenueWithGst
FROM dbo.Orders AS o
JOIN dbo.Customers AS c ON c.CustomerId = o.CustomerId
WHERE o.Status <> 'Cancelled'
  AND o.CreatedAt >= DATEADD(MONTH, -3, SYSUTCDATETIME())
GROUP BY c.CustomerId, c.Name
HAVING SUM(o.Amount) > 10000
ORDER BY RevenueWithGst DESC;
```

Variables start with `@`. `TOP` limits rows instead of `LIMIT`. `ISNULL`/`COALESCE` handle nulls. `MERGE` handles upserts, and window functions (`ROW_NUMBER() OVER (...)`) handle ranking.

## 3. Syntax highlighting — this language's tokens

How T-SQL source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in T-SQL | Colour |
|---|---|---|
| Keyword | `DECLARE, SELECT, JOIN, GROUP BY` | #569CD6 blue / #C678DD purple |
| Control keyword | `WHERE, HAVING, ORDER BY` | #C586C0 mauve / #C678DD purple |
| String | `'Cancelled'` | #CE9178 orange / #98C379 green |
| Comment | `-- note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `SUM()` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `dbo.Orders` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `@gst` | #9CDCFE light blue / #E06C75 red |
| Operator | `<>` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: The `@` prefix marks T-SQL variables — a quick visual difference from Oracle's `l_` convention or PostgreSQL's plain identifiers.

## 4. Strengths

- Deep integration with the Microsoft data stack (SSIS, SSRS, Power BI).
- Strong query optimiser and mature tooling (SSMS, Azure Data Studio).
- Excellent window functions and columnstore analytics.
- Managed options in Azure SQL remove server maintenance.
- Very widely deployed in enterprises.

## 5. Weaknesses and traps

- Dialect lock-in to Microsoft.
- Licensing costs at scale.
- Stored-procedure-heavy designs are hard to version and test.
- Cross-platform support (Linux) is newer and less common.
- Implicit conversions can silently hurt performance.

## 6. Common mistakes

- `SELECT *` and non-SARGable predicates that block index use.
- Nested cursors instead of set-based logic.
- `NOLOCK` everywhere, accepting dirty reads.
- Ignoring the actual execution plan.
- Swallowing errors inside `TRY...CATCH` without logging.

## 7. Best practices in 2026

- Read the execution plan; add indexes for the predicates you actually use.
- Use set-based queries and window functions instead of cursors.
- Keep procedures thin; put business logic in application code where it can be tested.
- Use `datetime2` and `datetimeoffset`, not `datetime`.
- Version database changes with migrations (DbUp, Flyway, DACPAC).
- Use `TRY...CATCH` with `THROW` and a logging table.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Engines | SQL Server, Azure SQL, Azure Synapse |
| Tooling | SSMS, Azure Data Studio, sqlcmd |
| ETL / BI | SSIS, ADF, Power BI, SSRS |
| Migrations | DbUp, Flyway, DACPAC |
| Monitoring | Query Store, Extended Events, DMVs |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the T-SQL idiom: set-based queries, window functions and execution plans | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you work on SQL Server or Azure SQL, or in the Microsoft BI stack.
- **Avoid when:** non-Microsoft environments where PostgreSQL or MySQL dialects apply.
- **Compared with:** close to standard SQL with Microsoft-specific extensions; less portable than PostgreSQL; stronger BI tooling around it.
