# ABAP

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Procedural (reports, function modules, subroutines) plus object-oriented ABAP Objects; statically typed, everything declared, but with pervasive implicit conversion |
| Runtime or VM | SAP NetWeaver AS ABAP — kernel-based ABAP VM; sources are generated into loads; ABAP Cloud on BTP runs on the same stack |
| Package and build tool | abapGit for source control; transport requests (SE10) or gCTS for deployment; a package (development class) is the unit of grouping |
| Test runner | ABAP Unit with `cl_abap_unit_assert`; run from ADT (Run As → ABAP Unit Test) or the editor's unit test function, properties set in `SAUNIT_CLIENT_SETUP` |
| Linter | abaplint (Node CLI, offline) plus the system's own syntax check in SE38/ADT |
| Formatter | ABAP cleaner (SAP/abap-cleaner standalone CLI and ADT plugin); the editor's Pretty Printer |
| Debugger | Classic and New ABAP Debugger, entered with `/h`; external debugger from ADT |
| Profiler | `SAT` (runtime analysis), `ST05` (SQL trace), `ST12` (combined trace) |

## Snapshot

ABAP is statically typed and fully declared — `TYPES`, `DATA`, typed parameters — but the runtime converts implicitly between character, packed and integer types, so a value can change shape without a compiler complaint. Memory is the internal session's stack and heap: procedure-local data dies when the procedure ends and an object dies with its last reference, so there is no garbage collector to tune but also no way to free something a static attribute still points at. There are no threads: one program runs in one work process (dialog, background, update, spool or enqueue) and a dialog step is single-threaded; parallelism comes from `CALL FUNCTION ... STARTING NEW TASK`, bgPF, or `SUBMIT ... VIA JOB`, and consistency across programs comes from the SAP LUW closed by `COMMIT WORK`. Code is developed in a system, activated there, generated into a load and executed by the kernel — it is never "built" into an artefact you can ship; the transport request is the artefact. Today it carries S/4HANA extensions (RAP business objects, CDS views, AMDP), interfaces and IDocs, classic reports, and twenty years of enhancements that nobody dares delete, while ABAP Cloud restricts new work to released APIs and the RESTful model.

## Project structure

```
zorder_app/                                  " repo root == one abapGit repository
  .abapgit.xml                               " start folder, folder logic, repo metadata
  package.devc.xml                           " root package (development class) definition
  src/
    package.devc.xml                         " one package file per folder
    zcl_order_service.clas.abap              " global class implementation
    zcl_order_service.clas.xml               " class metadata: visibility, friends, description
    zcl_order_service.clas.testclasses.abap  " local test class, FOR TESTING
    zif_order_service.intf.abap              " interface; .intf.xml holds its metadata
    zcx_order_error.clas.abap                " exception class, CX_ prefix by convention
    zorder_item.tabl.xml                     " DDIC table definition
    zorder_items_t.ttyp.xml                  " table type, so signatures name a type not a literal
    zr_order_report.prog.abap                " executable report; .prog.xml holds its attributes
    zorder_msgs.msag.xml                     " message class
    zorder_items.ddls.asddls                 " CDS view source
```

The two misplacements that cost the most: business logic written into the report (`zr_order_report.prog.abap`) or into a `FORM`/`INCLUDE`, where it cannot be unit-tested or reused — it belongs in a `ZCL_` class with the report reduced to selection screen plus one call. Second, objects created in `$TMP` or in the wrong package because the "New Object" dialog defaulted, which makes them untransportable and invisible to the next system.

## Toolchain

```bash
# Offline checks against an abapGit clone — no SAP system needed
npm install -g @abaplint/cli
abaplint -d > abaplint.json        # write the default config, then trim the rules you keep
abaplint                           # lint the current folder
abaplint --fix                     # apply the fixes abaplint knows how to make

# Format with the ABAP cleaner CLI (needs a saved profile)
abap-cleaner --sourcefile src/zcl_order_service.clas.abap --profile team.cfj
abap-cleaner --sourcedir src --filepattern "*.abap" --recursive --simulate --stats

# Optional: run ABAP Unit offline through abaplint's transpiler
npm install --save-dev @abaplint/transpiler-cli @abaplint/runtime
```

```abap
" In-system toolchain. There is no build step to run; activate, test, release.
" SE80 / ADT           object navigator and editor; syntax check on activation
" SE11                DDIC: tables, data elements, domains, search helps
" SE24                class builder; SE37 function module test
" SE16N               table contents;  ST05 SQL trace;  SAT runtime analysis
" SAUNIT_CLIENT_SETUP ABAP Unit run properties (duration, risk level, coverage)
" SAAB                checkpoint groups used by BREAK-POINT ID / LOG-POINT ID
" SE10                transport organizer: release the request to move the code
" ST22                dumps;  SM12 lock entries;  SM13 update records;  SLG1 logs

" Pull / push through abapGit: run the standalone report (installed once from the
" abapGit repo) or use the abapGit perspective in ADT, then Pull or Create Online Repo.
```

```abap
" A unit test lives in the same file as the class, in a local test class
CLASS ltc_order_service DEFINITION FOR TESTING
  DURATION SHORT RISK LEVEL HARMLESS.
  PRIVATE SECTION.
    DATA cut TYPE REF TO zcl_order_service.
    METHODS setup.
    METHODS totals_ignore_cancelled FOR TESTING.
ENDCLASS.

CLASS ltc_order_service IMPLEMENTATION.
  METHOD setup.
    cut = NEW #( ).
  ENDMETHOD.
  METHOD totals_ignore_cancelled.
    cl_abap_unit_assert=>assert_equals(
      act = cut->total( VALUE #( ( id = 1 amount = 10 status = 'C' ) ) )
      exp = 0
      msg = 'Cancelled items must not count' ).
  ENDMETHOD.
ENDCLASS.
```

## Idioms that matter

- Declare inline: `DATA(lv_sum) = ...`, `FINAL(lt_rows) = ...`. It removes the header-line era declaration block, and `FINAL` makes the "who reassigned this" question disappear.
- `LOOP AT itab ASSIGNING FIELD-SYMBOL(<ls_row>)` and modify through the field symbol. `INTO` copies every row; `ASSIGNING` does not, which matters as soon as the table is large.
- Use `VALUE #( )`, `NEW #( )`, `CONV #( )`, `REDUCE`, `FOR`, `COND`, `SWITCH`. These replaced dozens of lines of `APPEND`/`CLEAR`/`MOVE` and make intent visible in one expression.
- Never write `TABLES` or `WITH HEADER LINE`. Both create an implicit global work area that shadows your local variable and is a classic source of "the value is stale" bugs.
- Check `sy-subrc` after every statement that sets it — `SELECT SINGLE`, `READ TABLE`, `AUTHORITY-CHECK`, `CALL FUNCTION`. `sy-subrc` is a single global that the next statement overwrites, so check it immediately, never after another call.
- Use `sy-tabix` only inside the loop iteration that produced it; `SORT` and `DELETE` renumber. Prefer `ASSIGNING`/`REFERENCE INTO` and stop tracking indices at all.
- Raise typed exceptions: `RAISE EXCEPTION NEW zcx_order_error( )`. A `MESSAGE ... TYPE 'E'` inside a function module cannot be caught, cannot be asserted on in a unit test, and ends the caller's LUW.
- `AUTHORITY-CHECK OBJECT 'Z_ORDER' ID 'ACTVT' FIELD '03'` then `IF sy-subrc <> 0.` — and treat any non-zero as "no", including 12 (object not found) and 24 (field not found in object).
- Select with host expressions and an explicit column list: `SELECT id, amount FROM zorder_item WHERE status = @lv_status INTO TABLE @DATA(lt)`. `SELECT *` pulls LRAW and STRING columns you will never read.
- Prefer a hashed or sorted table for lookups: `DATA lt_by_id TYPE HASHED TABLE OF zorder_item WITH UNIQUE KEY id.` Then `READ TABLE` is O(1) and no `BINARY SEARCH` line can be wrong.
- Keep the report dumb: selection screen, `AUTHORITY-CHECK`, one call into a class, one `cl_salv_table` or ALV output. Everything else is testable only if it is in a class.
- Use CDS views for read-only reporting and RAP for transactional UIs; hand-written `SELECT` loops reimplement what the code pushdown already does, and they cannot be reused by a Fiori app.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `SELECT` inside `LOOP` | runtime grows linearly with row count; ST05 shows thousands of identical statements | select everything into one internal table first, then loop in memory |
| `FOR ALL ENTRIES` with an empty or duplicate-filled driver table | empty driver silently drops the `WHERE` and returns the whole table; duplicates duplicate the result | `IF lt_keys IS NOT INITIAL.` before the select, and `SORT` + `DELETE ADJACENT DUPLICATES` on the driver |
| `sy-subrc` not checked | stale work area used as if the read succeeded; wrong amounts in the output | check immediately, `CONTINUE`/`RAISE` on failure |
| Nested loops over two large internal tables | O(n²); a report that takes minutes for 20k rows | hashed/sorted table plus `READ TABLE`, or `REDUCE`/grouping |
| `READ TABLE ... INTO` without checking, then using the structure | previous iteration's data reused silently | `ASSIGNING` + `IF sy-subrc <> 0. CONTINUE. ENDIF.` |
| `COMMIT WORK` inside a loop, or inside a function module called by a larger LUW | partial commits; caller cannot roll back; update-task errors surface after the fact | one `COMMIT WORK AND WAIT` at the top-level end, and never inside a reusable function module |
| `CALL FUNCTION ... IN UPDATE TASK` then assuming it worked | the error happens later, in SM13, with no caller to report to | log the outcome, or use a class with explicit error collection |
| Arithmetic overflow on packed types | dump `COMPUTE_BCD_OVERFLOW` on a field declared too small | widen the target (`P LENGTH 15 DECIMALS 2`), or compute in `DECFLOAT` |
| Division without a zero guard | dump `CX_SY_ZERODIVIDE` | `IF lv_divisor <> 0.` or `TRY ... CATCH cx_sy_zerodivide` |
| Character-to-number conversion of dirty data | dump `CX_SY_CONVERSION_NO_NUMBER` | validate with `cl_abap_matcher` or `IF lv_char CO ' 0123456789'.` before converting |
| Unbound object reference | dump `OBJECTS_OBJREF_NOT_ASSIGNED` on a method call | `IF lo_obj IS BOUND.`, or initialise in the constructor |
| Large internal table never cleared between iterations | dump `TSV_TNEW_PAGE_ALLOC_FAILED` or `SYSTEM_NO_ROLL`; the job dies at row 400k | `FREE lt_buffer` / `CLEAR lt_buffer` per package; select with `PACKAGE SIZE` |
| `MOVE-CORRESPONDING` across structures with renamed fields | half the fields stay initial, no error | explicit assignments, or `CORRESPONDING #( ... MAPPING a = b )` |
| Comparing type `C` fields | trailing blanks make `'A' = 'A '` true, and case matters in some comparisons | `CONDENSE`, or compare `to_upper( )` / `to_lower( )` explicitly |
| Missing `AUTHORITY-CHECK` on the report or RFC | works in DEV, is a finding in every audit | `AUTHORITY-CHECK` at entry, and restrict `SA38`/`SE38` |
| Hard-coded client, language, date format or decimal separator | correct in DEV (client 100), wrong in production; dates break on a US-locale user | `sy-mandt`, `sy-langu`, and `|{ lv_date DATE = USER }|` or `cl_abap_datfm` |
| `sy-datum`/`sy-uzeit` used for timestamps | off by hours across time zones; DST duplicates | `sy-datlo`/`sy-timlo` for user time, `utclong_current( )` for absolute time |
| `LOOP ... WHERE` over a `STANDARD TABLE` | linear scan per iteration | sorted table with the key, or `LOOP AT ... USING KEY` |

## Debugging

Attach the debugger by typing `/h` in the command field and pressing Enter, then running the transaction or report; execution stops at the next statement. From ADT, use the Debug perspective and set external breakpoints, which survive across sessions and can be set before the code is even called. `BREAK-POINT` hard-codes a stop; `BREAK-POINT ID zorder_group` and `LOG-POINT ID zorder_group` only fire when the checkpoint group is active in `SAAB`, which is how you leave instrumentation in production code.

A short dump in `ST22` is the most informative artefact in the system: the "Error analysis" section names the exact statement and the exception class, and "Source code extract" shows the offending line with the values of the participating variables. A runtime error name is a diagnosis, not a symptom — `COMPUTE_BCD_OVERFLOW` says the target field was too small, not that the arithmetic was wrong.

Techniques, in the order that solves most problems:

```abap
" 1. Prove whether the database or the ABAP is slow: ST05 SQL trace around the run
" 2. Then SAT / ST12 for the ABAP hotspot list with gross and net times
" 3. Watchpoint on a variable in the New Debugger: breaks on change, not on line
" 4. /h then F5/F6/F7/F8 — step, execute, return, continue; the call stack shows the LUW
" 5. In the debugger, "Goto statement" jumps to the statement index you typed
" 6. ST22 for dumps, SM13 for failed updates, SM12 for locks blocking you
" 7. In ADT: Debug As → ABAP Application, with variable and exception breakpoints
```

The three tells: a report that is fast for one user and slow for another is a missing index or a client-dependent `WHERE`; a dump that only happens in production is an unguarded conversion on real data; a "value is wrong but the code looks right" is almost always an unchecked `sy-subrc` leaving the previous work area in place.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `CX_SY_ZERODIVIDE` / "Division by zero" | a divisor was 0 or initial | guard the divisor; initial numeric fields are 0, not null |
| `COMPUTE_BCD_OVERFLOW` | packed arithmetic exceeded the target's length/decimals | widen the target type; do not rely on the runtime rounding for you |
| `CX_SY_CONVERSION_NO_NUMBER` | a character field held something non-numeric | validate before `CONV`/assignment; strip blanks and separators |
| `CX_SY_ITAB_LINE_NOT_FOUND` | `itab[ n ]` with a missing row, or `INDEX 0` | check `lines( )` first, or use `READ TABLE ... ASSIGNING` with `sy-subrc` |
| `OBJECTS_OBJREF_NOT_ASSIGNED` | method or attribute called on an initial reference | `IS BOUND` check; initialise in the constructor |
| `CX_SY_REF_IS_INITIAL` | same cause, caught as a class-based exception | as above |
| `DBIF_RSQL_INVALID_RSQL` | the statement was rejected before it reached the DB — malformed or disallowed Open SQL | read the "Error analysis" line; usually a missing `INTO`, a bad `WHERE`, or a forbidden construct |
| `DBSQL_DUPLICATE_KEY_ERROR` | unique-key violation on `INSERT`/`UPDATE` | `INSERT ... ACCEPTING DUPLICATE KEYS` with `sy-subrc` handling, or `MODIFY` |
| `DBIF_RSQL_SQL_ERROR` | the database rejected the statement (constraint, lock, invalid column) | check the SQL trace in ST05 and the table's secondary keys |
| `TSV_TNEW_PAGE_ALLOC_FAILED` | internal table grew past the available memory | `PACKAGE SIZE`, `FREE`, and stop copying rows with `INTO` |
| `CALL_FUNCTION_NOT_FOUND` | function module name wrong or not active | check the name, activate it, check the destination for remote calls |
| `MESSAGE_TYPE_X` | an unhandled `MESSAGE ... TYPE 'X'` or an authority failure raised as X | find the `MESSAGE` statement in the dump's call stack; add error handling above it |
| "Field ... is unknown" / "The data object ... is not declared" | syntax error: typo, missing `TYPES`, or a structure field that does not exist | check spelling against SE11; activation order matters for DDIC changes |
| `RFC_ERROR_SYSTEM_FAILURE` / `COMMUNICATION_FAILURE` | the remote system raised, or could not be reached | SM59 connection test, then ST22 on the remote system |

## Performance

The cost is almost never ABAP statements — it is database round trips, unindexed `WHERE` clauses, and internal-table scans that grow quadratically. Measure first with `ST05` for the SQL statements and their durations, then `SAT`/`ST12` for the ABAP hotspot list; without one of those, you are guessing.

Wins, in the order that pays:

1. Move the work into one statement: a `SELECT` with a join or `FOR ALL ENTRIES` instead of one `SELECT SINGLE` per row. This is usually a 10x–100x change on its own.
2. Select only the columns you use. `SELECT *` on a table with `STRING` or `LRAW` columns drags megabytes across the interface.
3. Choose the table type for the access pattern — hashed for key lookups, sorted for range and `BINARY SEARCH` — instead of a standard table scanned per iteration.
4. Push heavy calculation down to the database with CDS views or AMDP instead of transferring rows and looping in ABAP.
5. Use `PACKAGE SIZE` for genuinely large result sets, and `FREE` the buffer each round so memory stays flat.
6. Avoid `INTO` copies in hot loops; `ASSIGNING` / `REFERENCE INTO` and modify in place.
7. Run long jobs in background with `SUBMIT ... VIA JOB` or parallelise with bgPF/`STARTING NEW TASK`, and keep the dialog work process free.

The optimisation that is usually a waste of time: rewriting statement syntax inside a loop that already runs a query per iteration, or adding `BINARY SEARCH` to a standard table that is never sorted — the first leaves the real cost untouched, the second is a bug that sometimes looks like a speed-up. Also wasted: chasing `SELECT SINGLE` on a fully buffered customising table; the buffer already handles it.

## Security

- SQL injection through dynamic `WHERE`: a `WHERE (lv_where)` clause built by concatenation executes whatever the user typed. Fix: pass values as host variables, and if the clause must be dynamic, sanitise with `cl_abap_dyn_prg=>escape_quotes( )` or validate against `cl_abap_dyn_prg=>check_whitelist( )`.
- Missing `AUTHORITY-CHECK` on a report, RFC-enabled function module, or OData service. Users with `SA38` can execute any report and bypass the transaction's `S_TCODE` check entirely. Fix: an explicit `AUTHORITY-CHECK` at entry, plus restrict `SA38`/`SE38` to developers.
- RFC-enabled function modules as an open door: any user who can log on and call RFC can invoke them, and many were written assuming a trusted caller. Fix: authority checks inside the module, restrict `S_RFC` by function group, and never expose a module that trusts its input.
- OS command injection via `SXPG_CALL_SYSTEM` / `SXPG_COMMAND_EXECUTE`, or file access via `OPEN DATASET`/`GUI_DOWNLOAD` with a user-supplied path. Fix: whitelisted commands only, no user strings in the command or path, and a fixed server directory.
- Cross-site scripting in BSP, Web Dynpro or any HTML you emit: unescaped output. Fix: `ESCAPE( val = lv_text format = cl_abap_format=>e_html_text )` at every output boundary, never in the database.
- Secrets and personal data in the source or in logs: hard-coded passwords, `WRITE` of bank details into a spool, `trace` files with payloads. Fix: secure storage for credentials, field-level masking in output, and treat the spool as public.
- Debug-and-replace privilege: a user with change authorization in the debugger can alter code at runtime and is effectively a developer. Fix: keep `S_DEVELOP` debug-change rights with the development team only, and review who holds them.
- Over-broad cross-client or `BYPASSING BUFFER` access on client-dependent tables returns another client's data. Fix: never omit `MANDT` deliberately, and treat `BYPASSING BUFFER` as a code-review trigger.

## Review checklist

1. No database access inside a `LOOP`; every `SELECT` is a set operation with an explicit column list.
2. Every `sy-subrc` is checked on the next statement, and every `AUTHORITY-CHECK` treats all non-zero values as failure.
3. `COMMIT WORK` appears once, at the top of the call stack, after all updates — never inside a reusable function module.
4. Internal tables are typed for their access pattern, and no `WITH HEADER LINE` or `TABLES` survived the diff.
5. Dynamic SQL, dynamic `WHERE`, `OPEN DATASET` and `SXPG_*` calls are whitelisted and escaped, not concatenated.
6. Large result sets use `PACKAGE SIZE`, and buffers are `FREE`d; no unbounded growth between loop iterations.
7. `sy-datum`/`sy-uzeit` are not used for cross-time-zone timestamps; no hard-coded client, language or date format.
8. Arithmetic on packed fields cannot overflow, and no divisor can be zero.
9. The report contains selection screen and one call; logic sits in a `ZCL_` class with a `FOR TESTING` local class covering the calculation paths.
10. `abaplint` is clean on the change, and the object is in a transportable package, not `$TMP`.
11. Field names and messages come from a message class, not from string literals duplicated across programs.
12. No `BREAK-POINT` without an `ID` checkpoint group left in the code.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://help.sap.com/docs/abap-cloud](https://help.sap.com/docs/abap-cloud)
