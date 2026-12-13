# Q — A to Z (complete reference)

**एक नज़र में (हिंदी):** Q में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 24 |
| Operators and punctuation | 12 |
| Number / literal forms | 10 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://code.kx.com/q/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

q is the language of kdb+, a columnar time-series database. Tables are first-class and queries are terse.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `asc / desc` | Built-in function | Sort | #DCDCAA yellow / #61AFEF blue |
| `avg` | Built-in function | Mean | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `by` | Keyword | Group rows | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `count` | Built-in function | Number of rows | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `delete` | Keyword | Remove rows or columns | #569CD6 blue / #C678DD purple |
| `distinct` | Built-in function | Unique values | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `each` | Built-in function | Apply to every item | #DCDCAA yellow / #61AFEF blue |
| `exec` | Keyword | Return values without keys | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fby` | Built-in function | Filter by group | #DCDCAA yellow / #61AFEF blue |
| `from` | Keyword | Source table | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `insert` | Keyword | Add rows to a table | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `max / min` | Built-in function | Largest and smallest | #DCDCAA yellow / #61AFEF blue |
| `meta` | Built-in function | Table schema | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `over` | Built-in function | Fold | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `scan` | Built-in function | Running fold | #DCDCAA yellow / #61AFEF blue |
| `select` | Keyword | Query columns from a table | #569CD6 blue / #C678DD purple |
| `sum` | Built-in function | Total | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `tables` | Built-in function | List tables | #DCDCAA yellow / #61AFEF blue |
| `til` | Built-in function | First n integers | #DCDCAA yellow / #61AFEF blue |
| `type` | Built-in function | Type of a value | #DCDCAA yellow / #61AFEF blue |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `update` | Keyword | Add or change columns | #569CD6 blue / #C678DD purple |
| `upsert` | Keyword | Insert or update rows | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `where` | Control keyword | Filter rows | #C586C0 mauve / #C678DD purple |

### X

| Word | Category | What it does | Colour |
|---|---|---|---|
| `xasc / xdesc` | Built-in function | Sort a table | #DCDCAA yellow / #61AFEF blue |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * %` | Operator | Arithmetic, right to left | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality, elementwise | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | Not equal | #D4D4D4 grey / #56B6C2 cyan |
| `< >` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `& \|` | Operator | AND and OR, also min and max | #D4D4D4 grey / #56B6C2 cyan |
| `'` | Operator | Each-both adverb | #D4D4D4 grey / #56B6C2 cyan |
| `/` | Operator | Over, a fold | #D4D4D4 grey / #56B6C2 cyan |
| `\\` | Operator | Scan | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `_` | Operator | Drop or floor | #D4D4D4 grey / #56B6C2 cyan |
| `#` | Operator | Take or count | #D4D4D4 grey / #56B6C2 cyan |
| `$` | Operator | Cast or format | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | long, 64-bit | #569CD6 blue / #D19A66 orange |
| `42i` | int | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | float | #569CD6 blue / #D19A66 orange |
| `0.18` | float | #569CD6 blue / #D19A66 orange |
| `0N` | Null long | #569CD6 blue / #D19A66 orange |
| `0n` | Null float | #569CD6 blue / #D19A66 orange |
| `0W` | Positive infinity | #569CD6 blue / #D19A66 orange |
| ``sym` | Symbol | #569CD6 blue / #D19A66 orange |
| `"text"` | Char vector | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `long` | 64-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `int` | 32-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `short / byte` | Narrower integers | #4EC9B0 teal / #E5C07B yellow |
| `real / float` | 32 and 64-bit floating point | #4EC9B0 teal / #E5C07B yellow |
| `char` | One character | #4EC9B0 teal / #E5C07B yellow |
| `symbol` | Interned name | #4EC9B0 teal / #E5C07B yellow |
| `list` | Typed vector | #4EC9B0 teal / #E5C07B yellow |
| `dictionary` | Keys to values | #4EC9B0 teal / #E5C07B yellow |
| `table` | Columnar dictionary | #4EC9B0 teal / #E5C07B yellow |
| `keyed table` | Table indexed by a key column | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `asc / desc` | Built-in function | Sort indices | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `count` | Built-in function | Number of rows or items | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `distinct` | Built-in function | Unique values | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `enlist` | Built-in function | Wrap a value in a list | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `max / min` | Built-in function | Largest and smallest | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `string` | Built-in function | Format as text | #DCDCAA yellow / #61AFEF blue |
| `sum / avg` | Built-in function | Total and mean | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `til` | Built-in function | First n integers | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.q` |
| Encoding | ASCII source, UTF-8 data |
| Comment | `/` at line start |
| Tooling | q console, qStudio, Kx Dashboards |
| Model | Columnar, in-memory, vectorised |

## Part 7 — What the machine actually runs

q is interpreted with vector primitives written in C, and the database keeps columns in contiguous arrays so a scan over a billion rows is memory-bandwidth bound. Integers are 64-bit and floats are IEEE-754. Money in kdb+ is usually stored as an integer number of paise, because a float column will not reconcile.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Q functions` | sum, avg, max, min, count, first, last, distinct |
| `Table operations` | select, exec, update, delete, xasc, xdesc |
| `Joins` | lj, ij, uj, aj, ej for table joins |
| `String functions` | sv, vs, ss, upper, lower, trim |
| `Date and time` | date, time, timestamp types and casts |
| `File I/O` | read0, read1, save, load, hopen |
| `IPC` | : for handle-based messaging between processes |
| `Namespace` | dictionaries and contexts for scoping |
| `Adverbs` | ' / \ each, over, scan |
| `Attributes` | sorted, unique, parted, grouped |
