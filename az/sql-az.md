# SQL — A to Z (complete reference)

**एक नज़र में (हिंदी):** SQL में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 60 |
| Operators and punctuation | 15 |
| Number / literal forms | 10 |
| Data types | 12 |
| Built-ins listed | 18 |
| Official reference | https://www.postgresql.org/docs/current/sql-commands.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Literal / constant | #569CD6 blue / #D19A66 orange |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

SQL keywords are case-insensitive and the set differs by dialect. This list covers the common core plus the most-used functions.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ALL` | Keyword | Keep duplicates in a union | #569CD6 blue / #C678DD purple |
| `ALTER` | Keyword | Change a table definition | #569CD6 blue / #C678DD purple |
| `AND` | Operator | Both conditions true | #D4D4D4 grey / #56B6C2 cyan |
| `AS` | Keyword | Alias a column or table | #569CD6 blue / #C678DD purple |
| `AVG` | Built-in function | Mean value | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `BETWEEN` | Operator | Range test | #D4D4D4 grey / #56B6C2 cyan |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CASE` | Control keyword | Inline conditional | #C586C0 mauve / #C678DD purple |
| `CAST` | Built-in function | Convert between types | #DCDCAA yellow / #61AFEF blue |
| `COALESCE` | Built-in function | First non-null argument | #DCDCAA yellow / #61AFEF blue |
| `COUNT` | Built-in function | Number of rows | #DCDCAA yellow / #61AFEF blue |
| `CREATE` | Keyword | Create a database object | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DELETE` | Keyword | Remove rows | #569CD6 blue / #C678DD purple |
| `DISTINCT` | Keyword | Remove duplicate rows | #569CD6 blue / #C678DD purple |
| `DROP` | Keyword | Remove an object | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ELSE` | Control keyword | Case fallback | #C586C0 mauve / #C678DD purple |
| `END` | Control keyword | Close a case expression | #C586C0 mauve / #C678DD purple |
| `EXISTS` | Operator | True if a subquery returns rows | #D4D4D4 grey / #56B6C2 cyan |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `FOREIGN KEY` | Keyword | Reference to another table | #569CD6 blue / #C678DD purple |
| `FROM` | Keyword | Source tables | #569CD6 blue / #C678DD purple |
| `FULL` | Keyword | Keep unmatched rows from both | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `GROUP BY` | Keyword | Collapse rows into groups | #569CD6 blue / #C678DD purple |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `HAVING` | Control keyword | Filter groups | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `IN` | Operator | Match any value in a list | #D4D4D4 grey / #56B6C2 cyan |
| `INDEX` | Keyword | Speed up lookups | #569CD6 blue / #C678DD purple |
| `INNER` | Keyword | Keep only matching rows | #569CD6 blue / #C678DD purple |
| `INSERT` | Keyword | Add rows | #569CD6 blue / #C678DD purple |
| `INTO` | Keyword | Target table | #569CD6 blue / #C678DD purple |
| `IS` | Operator | Test for NULL or a property | #D4D4D4 grey / #56B6C2 cyan |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `JOIN` | Keyword | Combine rows from two tables | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `LEFT` | Keyword | Keep all rows of the left table | #569CD6 blue / #C678DD purple |
| `LIKE` | Operator | Pattern match with wildcards | #D4D4D4 grey / #56B6C2 cyan |
| `LIMIT` | Keyword | Cap the number of rows | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `MAX` | Built-in function | Largest value | #DCDCAA yellow / #61AFEF blue |
| `MIN` | Built-in function | Smallest value | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `NOT` | Operator | Negate a condition | #D4D4D4 grey / #56B6C2 cyan |
| `NOW` | Built-in function | Current timestamp | #DCDCAA yellow / #61AFEF blue |
| `NULL` | Literal / constant | Unknown or missing value | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `OFFSET` | Keyword | Skip rows | #569CD6 blue / #C678DD purple |
| `ON` | Keyword | Join condition | #569CD6 blue / #C678DD purple |
| `OR` | Operator | Either condition true | #D4D4D4 grey / #56B6C2 cyan |
| `ORDER BY` | Keyword | Sort the result | #569CD6 blue / #C678DD purple |
| `OUTER` | Keyword | Explicit outer join marker | #569CD6 blue / #C678DD purple |
| `OVER` | Keyword | Window definition | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `PARTITION BY` | Keyword | Split rows for a window | #569CD6 blue / #C678DD purple |
| `PRIMARY KEY` | Keyword | Unique row identifier | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `REFERENCES` | Keyword | Target of a foreign key | #569CD6 blue / #C678DD purple |
| `RIGHT` | Keyword | Keep all rows of the right table | #569CD6 blue / #C678DD purple |
| `ROUND` | Built-in function | Round a number | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SELECT` | Keyword | Choose the columns to return | #569CD6 blue / #C678DD purple |
| `SET` | Keyword | Assign new values | #569CD6 blue / #C678DD purple |
| `SUM` | Built-in function | Total of a column | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `TABLE` | Keyword | Table object | #569CD6 blue / #C678DD purple |
| `THEN` | Control keyword | Case result | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `UNION` | Keyword | Stack two result sets | #569CD6 blue / #C678DD purple |
| `UPDATE` | Keyword | Change existing rows | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `VALUES` | Keyword | Row data to insert | #569CD6 blue / #C678DD purple |
| `VIEW` | Keyword | Saved query | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `WHEN` | Control keyword | Case branch | #C586C0 mauve / #C678DD purple |
| `WHERE` | Control keyword | Filter rows | #C586C0 mauve / #C678DD purple |
| `WITH` | Keyword | Common table expression | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `=` | Operator | Equality, or alias in some dialects | #D4D4D4 grey / #56B6C2 cyan |
| `<> / !=` | Operator | Not equal | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `%` | Operator | Remainder, dialect dependent | #D4D4D4 grey / #56B6C2 cyan |
| `\|\|` | Operator | String concatenation in standard SQL | #D4D4D4 grey / #56B6C2 cyan |
| `AND OR NOT` | Operator | Boolean logic, three-valued with NULL | #D4D4D4 grey / #56B6C2 cyan |
| `IS NULL` | Operator | Test for the null value | #D4D4D4 grey / #56B6C2 cyan |
| `IN ( )` | Operator | Membership in a list | #D4D4D4 grey / #56B6C2 cyan |
| `BETWEEN a AND b` | Operator | Inclusive range | #D4D4D4 grey / #56B6C2 cyan |
| `LIKE '%x%'` | Operator | Pattern match | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Cast, PostgreSQL | #D4D4D4 grey / #56B6C2 cyan |
| `\|\| ' ' \|\|` | Operator | Concatenation, PostgreSQL | #D4D4D4 grey / #56B6C2 cyan |
| `--` | Operator | Start of a comment | #D4D4D4 grey / #56B6C2 cyan |
| `/* */` | Operator | Block comment | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer | #569CD6 blue / #D19A66 orange |
| `42.5` | Decimal or numeric | #569CD6 blue / #D19A66 orange |
| `1e-9` | Approximate float, avoid for money | #569CD6 blue / #D19A66 orange |
| `'text'` | String literal, single quotes | #569CD6 blue / #D19A66 orange |
| `DATE '2026-12-13'` | Standard date literal | #569CD6 blue / #D19A66 orange |
| `TIMESTAMP '2026-12-13 10:00:00'` | Timestamp literal | #569CD6 blue / #D19A66 orange |
| `NULL` | Unknown value, not zero | #569CD6 blue / #D19A66 orange |
| `TRUE / FALSE` | Booleans in most dialects | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hex literal, dialect dependent | #569CD6 blue / #D19A66 orange |
| `INTERVAL '3 months'` | Time interval | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `INTEGER` | Whole numbers | #4EC9B0 teal / #E5C07B yellow |
| `BIGINT` | 64-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `NUMERIC / DECIMAL` | Exact fixed-point, use for money | #4EC9B0 teal / #E5C07B yellow |
| `REAL / DOUBLE` | Approximate floating point | #4EC9B0 teal / #E5C07B yellow |
| `CHAR(n) / VARCHAR(n)` | Fixed and variable text | #4EC9B0 teal / #E5C07B yellow |
| `TEXT` | Unbounded text | #4EC9B0 teal / #E5C07B yellow |
| `BOOLEAN` | true, false or null | #4EC9B0 teal / #E5C07B yellow |
| `DATE / TIME / TIMESTAMP` | Temporal types | #4EC9B0 teal / #E5C07B yellow |
| `TIMESTAMPTZ` | Timestamp with timezone | #4EC9B0 teal / #E5C07B yellow |
| `JSON / JSONB` | Structured document | #4EC9B0 teal / #E5C07B yellow |
| `UUID` | Unique identifier | #4EC9B0 teal / #E5C07B yellow |
| `BYTEA / BLOB` | Binary data | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ARRAY_AGG` | Built-in function | Collect values into an array | #DCDCAA yellow / #61AFEF blue |
| `AVG` | Built-in function | Mean value | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CAST` | Built-in function | Convert between types | #DCDCAA yellow / #61AFEF blue |
| `COALESCE` | Built-in function | First non-null value | #DCDCAA yellow / #61AFEF blue |
| `COUNT` | Built-in function | Number of rows | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DATE_TRUNC` | Built-in function | Truncate to month, day, hour | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `LAG / LEAD` | Built-in function | Previous or next row | #DCDCAA yellow / #61AFEF blue |
| `LENGTH` | Built-in function | Characters in a string | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `MIN / MAX` | Built-in function | Smallest and largest | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `NOW / CURRENT_DATE` | Built-in function | Current time | #DCDCAA yellow / #61AFEF blue |
| `NULLIF` | Built-in function | Null if two values are equal | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `RANK` | Built-in function | Rank with gaps | #DCDCAA yellow / #61AFEF blue |
| `ROUND` | Built-in function | Round to n decimals | #DCDCAA yellow / #61AFEF blue |
| `ROW_NUMBER` | Built-in function | Sequential number in a window | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `STRING_AGG` | Built-in function | Join values into text | #DCDCAA yellow / #61AFEF blue |
| `SUBSTRING` | Built-in function | Part of a string | #DCDCAA yellow / #61AFEF blue |
| `SUM` | Built-in function | Total of a numeric column | #DCDCAA yellow / #61AFEF blue |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `UPPER / LOWER` | Built-in function | Change case | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.sql` |
| Encoding | UTF-8 in practice; collation decides sorting |
| Comment | `--` line, `/* */` block |
| Case | Keywords are case-insensitive; identifiers may be folded |
| Portability | Dialects differ — test on your own engine |

## Part 7 — What the machine actually runs

SQL is not compiled to machine code; the database **parses** it, **plans** it (rewriting, choosing indexes and join order) and executes the plan. That is why the same query can be fast or slow depending on statistics. `NUMERIC` is exact decimal arithmetic; `FLOAT` is IEEE-754 and will lose paise. `NULL` is three-valued logic — `NULL = NULL` is unknown, not true, which is why `IS NULL` exists.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Aggregate functions` | COUNT, SUM, AVG, MIN, MAX, STDDEV |
| `Window functions` | ROW_NUMBER, RANK, LAG, LEAD, NTILE |
| `String functions` | UPPER, LOWER, TRIM, SUBSTRING, CONCAT, REPLACE |
| `Date functions` | NOW, CURRENT_DATE, DATE_TRUNC, EXTRACT, INTERVAL |
| `Math functions` | ABS, ROUND, CEIL, FLOOR, POWER, MOD |
| `Null functions` | COALESCE, NULLIF, ISNULL, NVL |
| `Conversion` | CAST, CONVERT, TO_CHAR, TO_DATE |
| `JSON functions` | JSON_EXTRACT, JSON_BUILD_OBJECT, JSON_AGG |
| `Conditional` | CASE, IIF, DECODE |
| `information_schema` | Tables, columns and constraints as data |
| `System catalogs` | pg_catalog, sys.tables, dba_objects |
| `Text search (PG)` | to_tsvector, to_tsquery |
| `Array functions (PG)` | ARRAY_AGG, unnest, array_length |
| `Regular expressions` | SIMILAR TO, REGEXP_LIKE, REGEXP_REPLACE |

## Reading tip

Identifiers, string literals and comments (`--` and `/* */`) have their own colours. Well-formatted SQL reads by clause, which is why keyword colour matters more than in most languages.
