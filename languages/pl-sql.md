# PL/SQL

**एक नज़र में (हिंदी):** Oracle डेटाबेस की प्रोसीजरल भाषा — SQL के अंदर logic। बैंक और बीमा के core systems में हज़ारों packages आज भी चल रहे हैं।

| | |
|---|---|
| पहला रिलीज़ | 1991 (Oracle 6/7 era) — Oracle Corporation |
| Paradigm | Procedural extension of SQL; package-based modularity |
| Typing | Static, strong; anchored types (%TYPE, %ROWTYPE) |
| Memory | Oracle SGA, PGA and undo segments manage it |
| File extension | `.sql, .pks, .pkb, .prc, .fnc` |
| Current version | Oracle Database 23ai (2024–26) |
| TIOBE, Dec 2026 | 28 (0.58%) |

## 1. What it is and where it is used

PL/SQL runs inside the Oracle database: blocks, procedures, functions, packages, triggers and bulk operations. Putting logic next to the data removes network round trips, which is why financial systems keep large PL/SQL estates.

**Used for:** banking and insurance core systems, ERP customisation, batch processing, data migration, complex reporting, triggers and auditing.

## 2. Syntax foundations

```pl-sql
CREATE OR REPLACE PACKAGE BODY billing_pkg AS
  gst CONSTANT NUMBER := 0.18;

  FUNCTION total(p_customer_id NUMBER) RETURN NUMBER IS
    l_sum NUMBER := 0;
  BEGIN
    SELECT NVL(SUM(amount), 0)
      INTO l_sum
      FROM orders
     WHERE customer_id = p_customer_id
       AND status <> 'CANCELLED';

    RETURN ROUND(l_sum * (1 + gst), 2);
  EXCEPTION
    WHEN NO_DATA_FOUND THEN
      RETURN 0;
  END total;
END billing_pkg;
```

Blocks are `DECLARE ... BEGIN ... EXCEPTION ... END`. `%TYPE` and `%ROWTYPE` anchor variables to table columns. Use `BULK COLLECT` and `FORALL` for set operations instead of row-by-row loops.

## 3. Syntax highlighting — this language's tokens

How PL/SQL source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in PL/SQL | Colour |
|---|---|---|
| Keyword | `CREATE, PACKAGE, FUNCTION, CONSTANT` | #569CD6 blue / #C678DD purple |
| Control keyword | `BEGIN, IF, LOOP, RETURN` | #C586C0 mauve / #C678DD purple |
| String | `'CANCELLED'` | #CE9178 orange / #98C379 green |
| Comment | `-- note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `ROUND` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `billing_pkg` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `l_sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `:=` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: SQL keywords and PL/SQL keywords often get different colours, which is how you separate the query from the surrounding logic. Local variables usually start with `l_`.

## 4. Strengths

- Logic runs next to the data — very fast for set operations.
- Packages give real modularity and encapsulation.
- Strong transaction control and exception handling.
- Mature, extremely stable in production.
- Ideal for batch jobs over huge tables.

## 5. Weaknesses and traps

- Locked to Oracle — expensive licensing.
- Hard to version, test and code-review compared with application code.
- Debugging needs specialised tooling.
- Business logic in the database is hard to scale horizontally.
- Verbose, procedural style.

## 6. Common mistakes

- Row-by-row processing instead of `BULK COLLECT`/`FORALL`.
- `WHEN OTHERS THEN NULL` swallowing errors.
- Committing inside a procedure that a caller wants to control.
- Missing indexes on the columns used in `WHERE`.
- Storing business logic in triggers, where nobody can find it.

## 7. Best practices in 2026

- One package per domain; keep the spec (`.pks`) as the API.
- Bulk-collect in batches with `LIMIT`, and use `FORALL` for writes.
- Log errors to a table and re-raise; never swallow exceptions.
- Test with utPLSQL; keep packages under version control.
- Use `DBMS_OUTPUT` only in development; use proper logging.
- Let the caller own the transaction boundary.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Database | Oracle 19c, 21c, 23ai |
| Tooling | SQL Developer, SQL*Plus, PL/SQL Developer |
| Testing | utPLSQL |
| Analysis | DBMS_PROFILER, AWR, SQL Monitor |
| Scheduling | DBMS_SCHEDULER |
| Modernising | REST via ORDS, move logic to services |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the PL/SQL idiom: blocks, packages and bulk operations | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you work with Oracle and need set-based logic, batch jobs or logic close to the data.
- **Avoid when:** new greenfield systems, or any database other than Oracle.
- **Compared with:** more procedural than plain SQL; more powerful than a single query; T-SQL is the SQL Server equivalent.
