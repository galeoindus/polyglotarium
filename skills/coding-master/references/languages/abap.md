# ABAP

## Snapshot
SAP's language for business logic: typed, compiled to bytecode on the application server, `DATA`/`TYPES` declarations, internal tables as the core data structure, Open SQL for the database, dynpro/UI5 for screens. Almost always legacy-adjacent, always in a system where a wrong `COMMIT` costs real money.

## Commands
```abap
" in transaction SE38 / SE80, or with abaplint + abapGit locally
DATA: lt_items TYPE STANDARD TABLE OF zitem.
SELECT * FROM zitem INTO TABLE lt_items WHERE status = @lv_status.
```
```bash
abaplint                    # static analysis on abapGit-exported sources
abapGit                     # version control bridge
```

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `SELECT *` in a loop | catastrophic performance | select once into an internal table, then loop |
| Missing `COMMIT WORK` / wrong order | data not saved, or saved half-way | explicit `COMMIT WORK AND WAIT` after all updates |
| `SELECT SINGLE` inside a loop | N+1 on the DB | `FOR ALL ENTRIES` or a join |
| Header line (`WITH HEADER LINE`) | confusing implicit work areas | use explicit work areas and field symbols |
| `MOVE-CORRESPONDING` misuse | fields silently not mapped | explicit assignments, or a mapping check |
| Unchecked `SY-SUBRC` | error ignored | check `sy-subrc` after every DB/table op |
| `LOOP ... WHERE` on a big table | full scan | sort + binary search, or a sorted/hashed table |
| Hard-coded client/mandant | wrong data in production | use `sy-mandt` deliberately, never literal |
| Division by zero in a report | dump | guard the divisor |
| `CALL FUNCTION` in a loop | RFC round trip per row | batch the call |

## Debugging
The ABAP debugger (`/h` in the command field) is the primary tool: breakpoints, watchpoints on a variable, and "single step" through the call stack. `ST05` (SQL trace) proves whether the DB work is the problem. `SAT`/`SE30` (runtime analysis) for hotspots. `ST22` for dumps — read the "Error analysis" section, it names the exact statement.

## Review checklist
1. No DB access inside a `LOOP` (select once, then loop).
2. `sy-subrc` checked after every statement that sets it.
3. `COMMIT WORK` placed after all updates, with error handling around it.
4. Internal tables typed correctly (sorted/hashed where the access pattern wants it).
5. No hard-coded client, language or date format.
6. `abaplint` clean; unit tests (ABAP Unit) for the calculation paths.
