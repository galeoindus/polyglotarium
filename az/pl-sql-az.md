# PL/SQL — A to Z (complete reference)

**एक नज़र में (हिंदी):** PL/SQL में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 31 |
| Operators and punctuation | 11 |
| Number / literal forms | 7 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://docs.oracle.com/en/database/oracle/oracle-database/23/lnpls/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |

PL/SQL runs inside the Oracle database: blocks, procedures, packages, triggers and bulk operations, next to the data.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `BEGIN` | Control keyword | Start the executable section | #C586C0 mauve / #C678DD purple |
| `BODY` | Keyword | Package implementation | #569CD6 blue / #C678DD purple |
| `BULK COLLECT` | Keyword | Fetch many rows at once | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `COMMIT` | Keyword | Make changes permanent | #569CD6 blue / #C678DD purple |
| `CREATE` | Keyword | Create an object | #569CD6 blue / #C678DD purple |
| `CURSOR` | Keyword | Declare a query cursor | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DECLARE` | Keyword | Start the declarative section | #569CD6 blue / #C678DD purple |
| `DELETE` | Keyword | Remove rows | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ELSE` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `ELSIF` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `END` | Control keyword | Close a block | #C586C0 mauve / #C678DD purple |
| `EXCEPTION` | Control keyword | Start the error section | #C586C0 mauve / #C678DD purple |
| `EXIT` | Control keyword | Leave the loop | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `FOR` | Control keyword | Counted loop | #C586C0 mauve / #C678DD purple |
| `FORALL` | Keyword | Bulk DML operation | #569CD6 blue / #C678DD purple |
| `FROM` | Keyword | Source table | #569CD6 blue / #C678DD purple |
| `FUNCTION` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `IF` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `INSERT` | Keyword | Add rows | #569CD6 blue / #C678DD purple |
| `INTO` | Keyword | Target variables | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `LOOP` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `PACKAGE` | Keyword | Declare a package | #569CD6 blue / #C678DD purple |
| `PROCEDURE` | Keyword | Declare a procedure | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `RAISE` | Control keyword | Raise an exception | #C586C0 mauve / #C678DD purple |
| `RETURN` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |
| `ROLLBACK` | Keyword | Undo changes | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SELECT` | Keyword | Query the database | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `THEN` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `UPDATE` | Keyword | Change rows | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `WHERE` | Control keyword | Filter rows | #C586C0 mauve / #C678DD purple |
| `WHILE` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | Not equal | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `AND OR NOT` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `\|\|` | Operator | String concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `:=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Named parameter | #D4D4D4 grey / #56B6C2 cyan |
| `%TYPE / %ROWTYPE` | Operator | Anchor to a column or row type | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | NUMBER, exact up to 38 digits | #569CD6 blue / #D19A66 orange |
| `42.5` | NUMBER with decimals | #569CD6 blue / #D19A66 orange |
| `0.18` | NUMBER, exact — use for money | #569CD6 blue / #D19A66 orange |
| `1e-9` | BINARY_FLOAT or BINARY_DOUBLE | #569CD6 blue / #D19A66 orange |
| `'text'` | VARCHAR2 literal | #569CD6 blue / #D19A66 orange |
| `SYSDATE` | Current date and time | #569CD6 blue / #D19A66 orange |
| `NULL` | No value | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `NUMBER` | Exact decimal, up to 38 digits | #4EC9B0 teal / #E5C07B yellow |
| `BINARY_FLOAT / BINARY_DOUBLE` | IEEE-754 floating point | #4EC9B0 teal / #E5C07B yellow |
| `VARCHAR2` | Variable-length text | #4EC9B0 teal / #E5C07B yellow |
| `CHAR` | Fixed-length text | #4EC9B0 teal / #E5C07B yellow |
| `CLOB / BLOB` | Large text and binary objects | #4EC9B0 teal / #E5C07B yellow |
| `DATE` | Date and time to the second | #4EC9B0 teal / #E5C07B yellow |
| `TIMESTAMP` | Date and time with fractional seconds | #4EC9B0 teal / #E5C07B yellow |
| `BOOLEAN` | Only inside PL/SQL, not SQL | #4EC9B0 teal / #E5C07B yellow |
| `%TYPE / %ROWTYPE` | Anchor to a column or row | #4EC9B0 teal / #E5C07B yellow |
| `REF CURSOR` | Pointer to a result set | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `COALESCE` | Built-in function | First non-null value | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DBMS_OUTPUT.PUT_LINE` | Built-in function | Print a line for debugging | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `NVL` | Built-in function | Replace null with a value | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `RAISE_APPLICATION_ERROR` | Built-in function | Raise a custom error | #DCDCAA yellow / #61AFEF blue |
| `ROUND` | Built-in function | Round a number | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `SQL%ROWCOUNT` | Built-in function | Rows affected by the last statement | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `TO_CHAR` | Built-in function | Convert to text with a format | #DCDCAA yellow / #61AFEF blue |
| `TO_DATE` | Built-in function | Convert text to a date | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.sql`, `.pks` spec, `.pkb` body |
| Encoding | Database character set, usually AL32UTF8 |
| Comment | `--`, `/* */` |
| Tooling | SQL Developer, SQL*Plus, PL/SQL Developer |
| Execution | Inside the Oracle database process |

## Part 7 — What the machine actually runs

PL/SQL compiles to Oracle's own bytecode (DIANA and then p-code) and runs inside the database server, so a loop that touches a table costs no network round trips. `NUMBER` is exact decimal, which is why Oracle financial systems reconcile — while `BINARY_FLOAT` is IEEE-754 and will not. `COMMIT` inside a procedure is a design decision, not a detail.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `DBMS_OUTPUT` | put_line and debug output |
| `DBMS_SQL` | Dynamic SQL execution |
| `DBMS_LOB` | Large object manipulation |
| `DBMS_RANDOM` | Random numbers and strings |
| `DBMS_UTILITY` | Timing, formatting, dependency analysis |
| `DBMS_APPLICATION_INFO` | Set module and action for monitoring |
| `DBMS_LOCK` | User-defined locks and sleep |
| `UTL_FILE` | Read and write operating-system files |
| `UTL_HTTP` | HTTP requests from the database |
| `UTL_MAIL / APEX_MAIL` | Send email |
| `UTL_I18N` | Character set and language utilities |
| `DBMS_SCHEDULER` | Schedule jobs in the database |
| `DBMS_STATS` | Gather optimiser statistics |
| `DBMS_ASSERT` | Validate SQL identifiers |
| `JSON functions` | JSON_VALUE, JSON_QUERY, JSON_TABLE |
| `Analytic functions` | ROW_NUMBER, RANK, LAG, LEAD, LISTAGG |
