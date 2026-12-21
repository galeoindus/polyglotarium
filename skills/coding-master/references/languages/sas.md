# SAS

## Snapshot
Data step + PROC steps. Everything is a table (`DATA` step builds one, `PROC` steps analyse it), missing values are `.` for numerics and blank for characters, and the macro language generates code as text. Dominant in clinical trials, banking and government reporting.

## Commands
```sas
/* in a .sas program, run with SAS Studio, EG, or: */
sas program.sas -log program.log -print program.lst
```
```sas
data work.clean;
  set raw.sales;
  where amount > 0;
  if missing(region) then region = 'UNKNOWN';
run;
proc sql; select region, sum(amount) as total from work.clean group by region; quit;
```

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Missing values in arithmetic | a `.` propagates, the mean is wrong | `if missing(x) then ...`, `PROC MEANS` with `NMISS` |
| Character vs numeric comparison | `'10' < '9'` is true | convert explicitly (`input(x, best12.)`) |
| `MERGE` without `BY` sorted | wrong join, silent | sort both, or use `PROC SQL` join |
| Implicit retain in the data step | a value carries to the next row | explicit `RETAIN` and initialise |
| `PROC SQL` cartesian join | row explosion | check the join keys, use `EXPLAIN`-style review |
| Macro variable quoting | `%eval` vs `%sysevalf`, unresolved `&` | `%superq`, `%str` around special characters |
| Truncation on assign | `NOTE: Invalid numeric data` ignored | size `length` from the domain, read the log |
| Formats vs informats mixed | misread numbers/dates | `input()` with the informat, `put()` with the format |

## Debugging
The **log** is the debugger — read the `NOTE:` and `WARNING:` lines, especially "Invalid numeric data" and "character values have been converted to numeric". `options mprint mlogic symbolgen;` for macro debugging. `PROC PRINT`/`PROC CONTENTS` on the intermediate dataset after each step; a step whose row count is unexpected is the bug. `ods trace on;` to find the output object names.

## Review checklist
1. Log free of conversion and invalid-data notes.
2. Every `MERGE` has sorted inputs and matching `BY`.
3. Missing values handled explicitly, and the count reported.
4. Formats/informats correct for dates and numbers.
5. Macro code uses `%superq` for values that could contain special characters.
6. Row counts asserted between steps.
