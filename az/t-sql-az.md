# T-SQL — A to Z (complete reference)

**एक नज़र में (हिंदी):** T-SQL में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 31 |
| Operators and punctuation | 10 |
| Number / literal forms | 9 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://learn.microsoft.com/en-us/sql/t-sql/language-reference |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |

T-SQL is Microsoft's SQL dialect with procedural extensions: variables, TRY/CATCH, stored procedures and window functions.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ALTER` | Keyword | Change an object | #569CD6 blue / #C678DD purple |
| `AS` | Keyword | Alias | #569CD6 blue / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `BEGIN` | Control keyword | Start a block | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CATCH` | Control keyword | Handle an error | #C586C0 mauve / #C678DD purple |
| `CREATE` | Keyword | Create an object | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DECLARE` | Keyword | Declare a variable | #569CD6 blue / #C678DD purple |
| `DELETE` | Keyword | Remove rows | #569CD6 blue / #C678DD purple |
| `DROP` | Keyword | Remove an object | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ELSE` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `END` | Control keyword | Close a block | #C586C0 mauve / #C678DD purple |
| `EXEC` | Keyword | Run a procedure | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `FROM` | Keyword | Source tables | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `GROUP BY` | Keyword | Group rows | #569CD6 blue / #C678DD purple |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `HAVING` | Control keyword | Filter groups | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `IF` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `INSERT` | Keyword | Add rows | #569CD6 blue / #C678DD purple |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `JOIN` | Keyword | Combine two tables | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `MERGE` | Keyword | Insert, update or delete in one statement | #569CD6 blue / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ON` | Keyword | Join condition | #569CD6 blue / #C678DD purple |
| `ORDER BY` | Keyword | Sort the result | #569CD6 blue / #C678DD purple |
| `OVER` | Keyword | Window definition | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `RETURN` | Control keyword | Leave the procedure | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SELECT` | Keyword | Choose columns to return | #569CD6 blue / #C678DD purple |
| `SET` | Keyword | Assign or change a setting | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `THROW` | Control keyword | Raise an error | #C586C0 mauve / #C678DD purple |
| `TOP` | Keyword | Limit the number of rows | #569CD6 blue / #C678DD purple |
| `TRY` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `UPDATE` | Keyword | Change rows | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `WHERE` | Control keyword | Filter rows | #C586C0 mauve / #C678DD purple |
| `WHILE` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |
| `WITH` | Keyword | Common table expression | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `%` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality or assignment | #D4D4D4 grey / #56B6C2 cyan |
| `<> / !=` | Operator | Not equal | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `AND OR NOT` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `+ (string)` | Operator | String concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `\|\|` | Operator | Concatenation, SQL Server 2022+ | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Cast, limited support | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Operator | Variable prefix | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 32-bit | #569CD6 blue / #D19A66 orange |
| `42` | bigint via CAST | #569CD6 blue / #D19A66 orange |
| `0x1F` | Binary literal | #569CD6 blue / #D19A66 orange |
| `3.14` | float, approximate | #569CD6 blue / #D19A66 orange |
| `0.18` | decimal(5,4), exact | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `'text'` | varchar literal | #569CD6 blue / #D19A66 orange |
| `N'text'` | nvarchar literal, Unicode | #569CD6 blue / #D19A66 orange |
| `NULL` | Unknown value | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `tinyint / smallint / int / bigint` | 1, 2, 4, 8-byte integers | #4EC9B0 teal / #E5C07B yellow |
| `decimal / numeric` | Exact fixed-point, use for money | #4EC9B0 teal / #E5C07B yellow |
| `money / smallmoney` | 64 and 32-bit currency, four decimals | #4EC9B0 teal / #E5C07B yellow |
| `float / real` | Approximate floating point | #4EC9B0 teal / #E5C07B yellow |
| `char / varchar / nchar / nvarchar` | Fixed and variable text | #4EC9B0 teal / #E5C07B yellow |
| `date / datetime2 / datetimeoffset` | Dates and times | #4EC9B0 teal / #E5C07B yellow |
| `bit` | 0 or 1 | #4EC9B0 teal / #E5C07B yellow |
| `uniqueidentifier` | GUID | #4EC9B0 teal / #E5C07B yellow |
| `varbinary` | Binary data | #4EC9B0 teal / #E5C07B yellow |
| `xml / json` | Structured documents | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CHARINDEX` | Built-in function | Position of a substring | #DCDCAA yellow / #61AFEF blue |
| `CONVERT / CAST` | Built-in function | Change a data type | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `GETDATE` | Built-in function | Current date and time | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ISNULL / COALESCE` | Built-in function | Replace null with a value | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `LEN` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ROW_NUMBER` | Built-in function | Sequential number in a window | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `STRING_AGG` | Built-in function | Join values into text | #DCDCAA yellow / #61AFEF blue |
| `SUBSTRING` | Built-in function | Part of a string | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.sql` |
| Encoding | UTF-8 or UTF-16 in the database |
| Comment | `--`, `/* */` |
| Tooling | SSMS, Azure Data Studio, sqlcmd |
| Money type | `decimal(19,4)` or `money`; avoid `float` |

## Part 7 — What the machine actually runs

T-SQL is parsed and optimised into an execution plan, then run by the SQL Server engine — there is no machine code you own. `float` is IEEE-754 and `decimal` is exact fixed-point, so money must be `decimal`. `money` is a special 64-bit type with four decimal places; it is exact but rounds at four digits, which is fine for rupees and wrong for currencies with three decimals.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `String functions` | LEN, SUBSTRING, CHARINDEX, REPLACE, CONCAT, FORMAT |
| `Date functions` | GETDATE, DATEADD, DATEDIFF, EOMONTH, FORMAT |
| `Math functions` | ABS, ROUND, CEILING, FLOOR, POWER, SQUARE |
| `Aggregates` | SUM, AVG, COUNT, MIN, MAX, STRING_AGG |
| `Window functions` | ROW_NUMBER, RANK, DENSE_RANK, LAG, LEAD, NTILE |
| `Conversion` | CAST, CONVERT, TRY_CAST, TRY_CONVERT, PARSE |
| `JSON` | FOR JSON, OPENJSON, JSON_VALUE, JSON_QUERY |
| `XML` | FOR XML, nodes(), value(), exist() |
| `Error handling` | TRY...CATCH, THROW, ERROR_MESSAGE |
| `Dynamic SQL` | sp_executesql, EXEC, QUOTENAME |
| `System functions` | DB_ID, OBJECT_ID, SCOPE_IDENTITY, @@ROWCOUNT |
| `Security` | CREATE USER, GRANT, DENY, row-level security |
