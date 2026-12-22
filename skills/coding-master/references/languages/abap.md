# ABAP

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Procedural (reports, function modules, subroutines) plus object-oriented ABAP Objects; statically typed and fully declared, but with pervasive implicit conversion between character, packed and numeric types |
| Runtime or VM | SAP NetWeaver AS ABAP — a kernel-based VM that generates activated source into loads; S/4HANA and ABAP Cloud on BTP run the same stack with different language versions |
| Package and build tool | No binary artefact: `abapGit` for source control, transport requests (`SE10`) or gCTS for deployment; a package (development class) is the unit of grouping and transport |
| Test runner | ABAP Unit with `cl_abap_unit_assert`, run from ADT (Run As → ABAP Unit Test) or configured system-wide in `SAUNIT_CLIENT_SETUP` |
| Linter | `abaplint` (Node CLI, works offline against an abapGit clone), the syntax check in `SE38`/ADT, and the in-system ATC check framework |
| Formatter | ABAP cleaner (SAP/abap-cleaner CLI and ADT plugin); the editor's Pretty Printer for legacy files |
| Debugger | Classic and New ABAP Debugger, entered with `/h`; external debugger and breakpoint management from ADT |
| Profiler | `SAT` (runtime analysis), `ST05` (SQL trace), `ST12` (combined trace), `STAD` (historical records) |
| Release cadence | S/4HANA on-premise and private cloud ship a yearly release; ABAP Platform follows the same cycle under a 7.5x kernel number — check the current release for the exact mapping |
| Where it is used | S/4HANA and ECC extensions, RAP business objects, CDS views, IDoc and RFC interfaces, classic ALV reports, and decades of finance and logistics customisation |
| Memory model | Internal-session stack plus heap; locals die with their procedure, objects die with their last reference, no collector to tune and no way to free an object a static attribute still points at |
| Concurrency model | One program in one work process; a dialog step is single-threaded. Parallelism via `CALL FUNCTION ... STARTING NEW TASK`, bgPF or `SUBMIT ... VIA JOB`; consistency via the SAP LUW closed by `COMMIT WORK` |
| Language versions | Standard ABAP, ABAP for Cloud Development (released APIs only), ABAP for Key Users; the version is set per object and a cloud-version object cannot depend on a standard-ABAP one |

## Snapshot

ABAP is statically typed and fully declared — `TYPES`, `DATA`, typed parameters — but the runtime converts implicitly between character, packed and integer types, so a value can change shape without a compiler complaint. That single decision explains most of the language's defects: a field declared `c LENGTH 10` accepts a number, a packed value rounds silently into a shorter target, and nothing is said. The type system catches wrong *types* reliably and wrong *values* almost never.

Memory is the internal session's stack and heap: locals die with their procedure, objects die with their last reference, so there is no collector to tune but also no way to free what a static attribute still points at. There are no threads. One program runs in one work process — dialog, background, update, spool or enqueue — and a dialog step is single-threaded; parallelism comes from `CALL FUNCTION ... STARTING NEW TASK`, bgPF or `SUBMIT ... VIA JOB`, and cross-program consistency comes from the SAP LUW closed by `COMMIT WORK`.

Code is developed in a system, activated there, generated into a load and executed by the kernel — never "built" into a shippable artefact. The transport request is the artefact. Three consequences a maintainer feels daily: there is no local build to fail, so a broken change is discovered at activation or at first execution; there is no dependency lock file, so "which version is in production" is answered by transport history; and nothing forces a test, because the framework exists but the platform never demands it.

## Language tour

The built-in types are the vocabulary of every legacy program, and their sizes are fixed by the platform rather than the hardware:

| Type | Meaning | What bites |
|---|---|---|
| `i` | 4-byte integer | range ±2,147,483,647; overflow raises `COMPUTE_INT_PLUS_OVERFLOW` |
| `p LENGTH n DECIMALS m` | packed BCD decimal | `LENGTH` counts bytes, so `LENGTH 15 DECIMALS 2` holds 27 digits; the classic money type |
| `decfloat16` / `decfloat34` | IEEE 754-2008 decimal float | exact decimal arithmetic, no BCD rounding surprises; preferred for new maths |
| `c LENGTH n` | character, blank-padded right | `'A' = 'A '` is true, and that is usually the bug |
| `string` | variable-length character, heap-allocated | not usable as a key of a hashed table in older releases |

ABAP Objects is single-inheritance with many interfaces. The constructor is `CONSTRUCTOR`, the static one `CLASS_CONSTRUCTOR`, and there is no overload by signature. Visibility sections are `PUBLIC SECTION`, `PROTECTED SECTION`, `PRIVATE SECTION`; `FINAL` on the class or method blocks inheritance and redefinition; `CREATE PUBLIC` controls who may call `NEW`.

```abap
CLASS zcl_order_service DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    TYPES: BEGIN OF ty_item,
             id     TYPE i,
             amount TYPE p LENGTH 15 DECIMALS 2,
             status TYPE c LENGTH 1,
           END OF ty_item.
    TYPES tt_items TYPE STANDARD TABLE OF ty_item WITH EMPTY KEY.
    METHODS total
      IMPORTING it_items        TYPE tt_items
      RETURNING VALUE(rv_total) TYPE p LENGTH 15 DECIMALS 2.
  PRIVATE SECTION.
    CONSTANTS c_cancelled TYPE c LENGTH 1 VALUE 'C'.
ENDCLASS.

CLASS zcl_order_service IMPLEMENTATION.
  METHOD total.
    rv_total = REDUCE #( INIT sum TYPE p LENGTH 15 DECIMALS 2
                         FOR ls IN it_items
                         WHERE ( status <> c_cancelled )
                         NEXT sum = sum + ls-amount ).
  ENDMETHOD.
ENDCLASS.
```

Reporting is three layers and you should not mix them: the selection screen collects input, a class does the work, `cl_salv_table` or a RAP service emits it. A report that does all three in `START-OF-SELECTION` cannot be tested, cannot back an OData service, and cannot be migrated.

The report itself is four statements: a `SELECTION-SCREEN` block for input, an `AUTHORITY-CHECK OBJECT 'Z_ORDER' ID 'ACTVT' FIELD '03'` with an immediate `IF sy-subrc <> 0`, one `SELECT id, amount, status ... INTO TABLE @DATA(lt_items)`, and `DATA(lo_service) = NEW zcl_order_service( )` followed by `lo_service->total( lt_items )`. Output is `cl_demo_output=>display( )` or `cl_salv_table=>factory( )`. Nothing else belongs in `START-OF-SELECTION`.

The S/4HANA model is different in kind. CDS views define the data model with pushdown to the column store; RAP defines behaviour (create/update/delete, draft, authorisation, ETag) and generates the OData service. In that world a `SELECT` in a loop is not merely slow, it is architecturally wrong — the calculation belongs in the view or in an AMDP method.

## Data types, dates and strings

Dates and timestamps are where ABAP produces a wrong number with no dump. The system fields split by meaning, and mixing them is the most common data defect in a finance report:

| Field or function | Meaning | What bites |
|---|---|---|
| `sy-datum` | the system date, in the system's own time zone | a job that runs at 23:30 IST stores yesterday's date on a UTC-configured system |
| `sy-uzeit` | the system time, same caveat | never a value to persist |
| `sy-datlo` / `sy-timlo` | the current user's local date and time | right for "today" on a selection screen, wrong for anything stored |
| `sy-zonlo` | the user's time zone | the only correct way to convert local back to UTC |
| `utclong_current( )` | UTC timestamp, microsecond precision, type `utclong` | 7.54 or later; check the release before using it |
| `TIMESTAMP` / `TIMESTAMPL` | DDIC types for a stored UTC timestamp | `TIMESTAMP` is 14 characters, `TIMESTAMPL` adds 7 decimals |
| `cl_abap_tstmp=>add( )` | arithmetic on a timestamp with a zone | adding 3600 to a character field is not the same thing and breaks across DST |

Converting between the two worlds is two statements, and both need the zone:

```abap
" stored UTC timestamp -> the user's local date and time
DATA lv_date TYPE d.
DATA lv_time TYPE t.
CONVERT TIME STAMP lv_utc TIMESTAMP lv_date TIME lv_time
        TIME ZONE sy-zonlo.

" local date and time -> a UTC timestamp for storage
DATA lv_utc2 TYPE timestamp.
CONVERT DATE lv_date TIME lv_time
        INTO TIME STAMP lv_utc2 TIME ZONE sy-zonlo.
```

Omitting `TIME ZONE` makes the statement treat the value as already local, which is right only when the system zone and the user zone coincide — true in a single-country installation, false in every other.

Strings: the 7.40 string template replaced `CONCATENATE`, and its formatting options remove most calls to `WRITE ... TO`:

```abap
DATA(lv_msg) = |Order { lv_id } for { lv_customer }|.

" zero-padded, right-aligned, two decimals — no WRITE ... TO needed
DATA(lv_amt) = |{ lv_amount WIDTH = 15 ALIGN = RIGHT PAD = '0' DECIMALS = 2 }|.

DATA(lv_upper)   = to_upper( lv_name ).
DATA(lv_trimmed) = condense( val = lv_name del = ` ` ).
DATA(lv_stamp)   = |{ lv_date DATE = ISO } { lv_time TIME = ISO }|.
```

`DATE = ISO` gives `2026-12-22` and `TIME = ISO` gives `13:45:00`, which is what every interface expects; the default output is `20261222`, which is what the downstream system rejects.

Three conversion traps worth knowing by name:

- **Leading zeros.** Material, customer and vendor numbers are stored with leading zeros (`000000000000001234`). `CONVERSION_EXIT_ALPHA_INPUT` pads, `CONVERSION_EXIT_ALPHA_OUTPUT` strips. A `WHERE matnr = lv_input` without the input conversion silently returns nothing, and "no data" is a plausible-looking answer.
- **Decimal and thousands separators.** A user-formatted `'1.234,56'` is not a number to `CONV`. Normalise first; the dump is `CX_SY_CONVERSION_NO_NUMBER` and it arrives in production on the one plant that uses a different separator.
- **Trailing blanks in `c` fields.** `'AB' = 'AB        '` for a `c LENGTH 10`, so a duplicate check on an unformatted character key finds matches you did not expect. `CONDENSE` before comparing, or use `string` for new keys.

Beyond that, the `cl_abap_*` utilities cover what the language does not: `cl_abap_matcher` for regex validation, `cl_abap_char_utilities` for control characters, `cl_abap_conv_in_ce`/`cl_abap_conv_out_ce` for encoding conversion at an interface boundary, and `cl_abap_datfm` for date-format conversion driven by the user's personal settings.

## Project structure

```text
zorder_app/                                  " repo root == one abapGit repository
  .abapgit.xml                               " start folder, folder logic, repo metadata
  package.devc.xml                           " root package (development class) definition
  src/
    package.devc.xml                         " one package file per folder
    zcl_order_service.clas.abap              " global class implementation
    zcl_order_service.clas.xml               " class metadata: visibility, friends, description
    zcl_order_service.clas.testclasses.abap  " local test class, FOR TESTING
    zcx_order_error.clas.abap                " exception class, CX_ prefix by convention
    zorder_item.tabl.xml                     " DDIC table definition
    zr_order_report.prog.abap                " executable report; .prog.xml holds its attributes
```

The file name is load-bearing: abapGit maps `<name>.<type>.<extension>` back to a repository object, so `zcl_order_service.clas.abap` is a class implementation and renaming it to `.prog.abap` creates a report that will not compile. Do not tidy these names.

The two misplacements that cost the most: business logic written into the report or into a `FORM`/`INCLUDE`, where it cannot be unit-tested or reused — it belongs in a `ZCL_` class with the report reduced to selection screen plus one call. Second, objects created in `$TMP` or the wrong package because the "New Object" dialog defaulted, which makes them untransportable and invisible to the next system; `$TMP` objects simply do not exist in QA, and the error appears as a dump in the test client. A subtler third: putting a class in the same package as its caller so the package interface is never defined, which is invisible until someone reuses it and hits a package cycle. That decision lives in `package.devc.xml` and deserves review attention.

## Toolchain

```bash
# Offline checks against an abapGit clone — no SAP system needed
npm install -g @abaplint/cli
abaplint -d > abaplint.json        # write the default config, then trim the rules you keep
abaplint                           # lint the current folder
abaplint --fix                     # apply the fixes abaplint knows how to make
abaplint --format junit > out.xml  # machine-readable output for CI

# Format with the ABAP cleaner CLI (needs a saved profile)
abap-cleanerc --sourcefile src/zcl_order_service.clas.abap --profile team.cfj
abap-cleaner --sourcedir src --filepattern "*.abap" --recursive --simulate --stats

# Optional: run ABAP Unit offline through abaplint's transpiler
npm install --save-dev @abaplint/transpiler-cli @abaplint/runtime
```

```abap
" In-system toolchain. No build step: activate, test, release.
" SE80 / ADT           object navigator and editor; syntax check on activation
" SE11                DDIC: tables, data elements, domains, search helps
" SE24 / SE37         class builder; function module test
" SAAB                checkpoint groups used by BREAK-POINT ID / LOG-POINT ID
" SE10                transport organizer: release the request to move the code
" ATC                 ABAP Test Cockpit: run the check variant, release with findings
" ST22                dumps;  SM12 locks;  SM13 update records;  SLG1 logs
```

```abap
" A unit test lives in the same include as the class, in a local test class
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

`DURATION SHORT` and `RISK LEVEL HARMLESS` are not decoration: ATC and the transport-release check can be configured to run only short, harmless tests, so a test marked `RISK LEVEL DANGEROUS` that writes to the database is excluded from the gate that matters.

## Common tasks, with code

**Read a server file.** Use `OPEN DATASET` only for server paths you control; user uploads go through `cl_gui_frontend_services=>gui_upload`.

```abap
DATA lv_line TYPE string.
OPEN DATASET '/tmp/orders.csv' FOR INPUT IN TEXT MODE ENCODING UTF-8.
IF sy-subrc <> 0.
  RETURN.
ENDIF.
DO.
  READ DATASET '/tmp/orders.csv' INTO lv_line.
  IF sy-subrc <> 0.
    EXIT.
  ENDIF.
  SPLIT lv_line AT ',' INTO DATA(lv_id) DATA(lv_amount) DATA(lv_status).
  " validate before converting; a dirty row must not dump the job
ENDDO.
CLOSE DATASET '/tmp/orders.csv'.
```

**Call an HTTP service.** In ABAP Cloud this is the only sanctioned route and needs a communication arrangement; on-premise it works without one. The pre-7.53 equivalent is `cl_http_client=>create_by_url( )` plus `send( )`/`receive( )`, and a certificate problem surfaces as `ICM_HTTP_SSL_ERROR`, not as a plain network error.

```abap
DATA(lo_client) = cl_web_http_client_manager=>create_by_http_destination(
                    cl_http_destination_provider=>create_by_url( 'https://api.example.com/rates' ) ).
DATA(lo_req) = lo_client->get_http_request( ).
lo_req->set_header_field( i_name = 'Accept' i_value = 'application/json' ).

DATA(lo_resp) = lo_client->execute( if_web_http_client=>get ).
IF lo_resp->get_status( ) <> 200.
  RAISE EXCEPTION NEW zcx_order_error( textid = zcx_order_error=>http_failed ).
ENDIF.
DATA(lv_body) = lo_resp->get_text( ).
lo_client->close( ).
```

**Display an internal table.** `cl_salv_table` is the short path; `REUSE_ALV_GRID_DISPLAY` is the 1999 path and should not appear in new code.

```abap
cl_salv_table=>factory(
  IMPORTING r_salv_table = DATA(lo_alv)
  CHANGING  t_table      = lt_items ).
lo_alv->get_functions( )->set_all( abap_true ).
lo_alv->get_columns( )->set_optimize( abap_true ).
lo_alv->display( ).
```

**Run the report in the background.** `JOB_OPEN` returns a job count, `SUBMIT ... VIA JOB <name> NUMBER <count> AND RETURN` schedules it, `JOB_CLOSE` with `strtimmed = abap_true` starts it immediately. **Fan out in parallel** with `CALL FUNCTION 'Z_ORDER_CALC' STARTING NEW TASK lv_task PERFORMING handle_result ON END OF TASK`; the callback runs in the same internal session and must `RECEIVE RESULTS FROM FUNCTION` and delete the task from your pending list, or the trailing `WAIT UNTIL lines( lt_tasks ) = 0 UP TO 60 SECONDS` always times out and the program continues with no results.

## Before and after: a report refactor

The shape below generates most of the maintenance work in an ECC estate. It compiles, it produces the right numbers on a small test client, and it cannot be tested, reused, or moved to HANA.

```abap
REPORT zorder_report.

TABLES: zorder_hdr.

DATA: gt_hdr   TYPE STANDARD TABLE OF zorder_hdr,
      ls_hdr   TYPE zorder_hdr,
      lt_items TYPE STANDARD TABLE OF zorder_item,
      ls_item  TYPE zorder_item,
      gt_out   TYPE STANDARD TABLE OF zorder_out.

START-OF-SELECTION.
  SELECT * FROM zorder_hdr INTO TABLE gt_hdr
    WHERE erdat >= sy-datum - 30.

  LOOP AT gt_hdr INTO ls_hdr.
    SELECT * FROM zorder_item INTO TABLE lt_items
      WHERE order_id = ls_hdr-order_id.
    LOOP AT lt_items INTO ls_item.
      MOVE-CORRESPONDING ls_hdr TO gt_out.
      MOVE-CORRESPONDING ls_item TO gt_out.
      APPEND gt_out.
    ENDLOOP.
  ENDLOOP.

  CALL FUNCTION 'REUSE_ALV_GRID_DISPLAY'
    EXPORTING i_callback_program = sy-repid
    TABLES    t_outtab           = gt_out.
```

What is wrong, in the order an auditor would list it:

1. One `SELECT` per header. On 20,000 orders that is 20,001 database round trips; ST05 shows 20,001 executions of the same statement at 0.3–1 ms each, which is the entire runtime.
2. `SELECT *` pulls every column, including any `STRING` and `LRAW` fields, across the interface into a table that reads six of them.
3. `MOVE-CORRESPONDING` twice into a header-line table, so a renamed field stays initial and nobody notices until a user reports a blank column.
4. No `AUTHORITY-CHECK`, no selection screen, and `sy-datum` (system date) where the user's local date was meant.
5. Zero test surface: the calculation is inseparable from the database and from the ALV call.

The same behaviour split into the three layers the platform expects. The class holds the logic and touches the database once:

```abap
CLASS zcl_order_report DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    TYPES: BEGIN OF ty_out,
             order_id TYPE zorder_hdr-order_id,
             customer TYPE zorder_hdr-customer,
             item_id  TYPE zorder_item-item_id,
             amount   TYPE zorder_item-amount,
             status   TYPE zorder_item-status,
           END OF ty_out.
    TYPES tt_out TYPE STANDARD TABLE OF ty_out WITH EMPTY KEY.

    METHODS get_data
      IMPORTING iv_from       TYPE d
                iv_to         TYPE d
      RETURNING VALUE(rt_out) TYPE tt_out
      RAISING   zcx_order_error.
ENDCLASS.

CLASS zcl_order_report IMPLEMENTATION.
  METHOD get_data.
    IF iv_from > iv_to.
      RAISE EXCEPTION NEW zcx_order_error( textid = zcx_order_error=>bad_range ).
    ENDIF.

    SELECT h~order_id, h~customer, i~item_id, i~amount, i~status
      FROM zorder_hdr AS h
      INNER JOIN zorder_item AS i ON i~order_id = h~order_id
      INTO TABLE @rt_out
      WHERE h~erdat BETWEEN @iv_from AND @iv_to
      ORDER BY h~order_id, i~item_id.
  ENDMETHOD.
ENDCLASS.
```

The report keeps only the selection screen, the authority check and the display call:

```abap
REPORT zorder_report.

SELECTION-SCREEN BEGIN OF BLOCK b1 WITH FRAME TITLE TEXT-001.
  PARAMETERS: p_from TYPE d DEFAULT sy-datlo,
              p_to   TYPE d DEFAULT sy-datlo.
SELECTION-SCREEN END OF BLOCK b1.

START-OF-SELECTION.
  AUTHORITY-CHECK OBJECT 'Z_ORDER'
    ID 'ACTVT' FIELD '03'.
  IF sy-subrc <> 0.
    MESSAGE e001(zorder) WITH 'Z_ORDER' '03'.
  ENDIF.

  TRY.
      DATA(lt_out) = NEW zcl_order_report( )->get_data(
                       iv_from = p_from
                       iv_to   = p_to ).
    CATCH zcx_order_error INTO DATA(lx).
      MESSAGE lx->get_text( ) TYPE 'E'.
  ENDTRY.

  cl_salv_table=>factory( IMPORTING r_salv_table = DATA(lo_alv)
                          CHANGING  t_table      = lt_out ).
  lo_alv->get_columns( )->set_optimize( abap_true ).
  lo_alv->display( ).
```

And the test the first version could not have had:

```abap
CLASS ltc_report DEFINITION FOR TESTING
  DURATION SHORT RISK LEVEL HARMLESS.
  PRIVATE SECTION.
    METHODS range_reversed_raises FOR TESTING.
ENDCLASS.

CLASS ltc_report IMPLEMENTATION.
  METHOD range_reversed_raises.
    TRY.
        NEW zcl_order_report( )->get_data( iv_from = '20260131'
                                           iv_to   = '20260101' ).
        cl_abap_unit_assert=>fail( 'reversed range was accepted' ).
      CATCH zcx_order_error INTO DATA(lx).
        cl_abap_unit_assert=>assert_equals(
          act = lx->if_t100_message~t100key-msgno
          exp = '002' ).
    ENDTRY.
  ENDMETHOD.
ENDCLASS.
```

The difference is one statement instead of n+1. Take the ST05 trace before and after on the same client rather than quoting anyone's benchmark: the ratio is the number of orders, so a 20,000-row run is roughly four orders of magnitude fewer round trips and what remains is the ALV render.

Two follow-ups that belong in the same change, because they are cheap now and expensive later: move `ty_out` into a CDS view entity so a Fiori app can consume it, and add `zcx_order_error` with message-class texts rather than string literals so the error is translatable.

## Idioms that matter

- Declare inline: `DATA(lv_sum) = ...`, `FINAL(lt_rows) = ...`. It removes the header-line era declaration block, and `FINAL` makes the "who reassigned this" question disappear.
- `LOOP AT itab ASSIGNING FIELD-SYMBOL(<ls_row>)` and modify through the field symbol. `INTO` copies every row; `ASSIGNING` does not, which matters as soon as the table is large.
- Use `VALUE #( )`, `NEW #( )`, `CONV #( )`, `REDUCE`, `FOR`, `COND`, `SWITCH`. These replaced dozens of lines of `APPEND`/`CLEAR`/`MOVE` and make intent visible in one expression.
- Check `sy-subrc` after every statement that sets it — `SELECT SINGLE`, `READ TABLE`, `AUTHORITY-CHECK`, `CALL FUNCTION`. It is one global that the next statement overwrites, so check it immediately.
- Raise typed exceptions: `RAISE EXCEPTION NEW zcx_order_error( )`. A `MESSAGE ... TYPE 'E'` inside a function module cannot be caught, cannot be asserted on in a unit test, and ends the caller's LUW.
- `AUTHORITY-CHECK OBJECT 'Z_ORDER' ID 'ACTVT' FIELD '03'` then `IF sy-subrc <> 0.` — treat any non-zero as "no", including 12 (object not found) and 24 (field not found in object).
- Select with host expressions and an explicit column list. `SELECT *` pulls LRAW and STRING columns you will never read.
- Prefer a hashed or sorted table for lookups: `DATA lt_by_id TYPE HASHED TABLE OF zorder_item WITH UNIQUE KEY id.` Then `READ TABLE` is O(1) and no `BINARY SEARCH` line can be wrong.
- Use CDS views for read-only reporting and RAP for transactional UIs; hand-written `SELECT` loops reimplement what pushdown already does and cannot be reused by a Fiori app.
- `UNASSIGN` a field symbol before `SORT`, `INSERT` or `DELETE` on the table it points into, and re-`ASSIGN` after; otherwise it silently points at a different row or at nothing.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `SELECT` inside `LOOP` | runtime grows linearly with rows; ST05 shows thousands of identical statements | select everything into one internal table first, then loop in memory |
| `FOR ALL ENTRIES` with an empty or duplicate-filled driver | empty driver drops the `WHERE` and returns the whole table; duplicates duplicate the result | `IF lt_keys IS NOT INITIAL.` first, and `SORT` + `DELETE ADJACENT DUPLICATES` on the driver |
| `sy-subrc` not checked | stale work area used as if the read succeeded; wrong amounts in output | check on the next statement, `CONTINUE`/`RAISE` on failure |
| Nested loops over two large internal tables | O(n²); a report that takes minutes for 20k rows | hashed/sorted table plus `READ TABLE`, or `REDUCE`/grouping |
| `READ TABLE ... INTO` without checking, then using the structure | previous iteration's data reused silently | `ASSIGNING` + `IF sy-subrc <> 0. CONTINUE. ENDIF.` |
| `COMMIT WORK` inside a loop or a reusable function module | partial commits; caller cannot roll back; update errors surface later | one `COMMIT WORK AND WAIT` at the top-level end, never inside a reusable module |
| Arithmetic overflow on packed types | dump `COMPUTE_BCD_OVERFLOW` on a field declared too small | widen the target (`P LENGTH 15 DECIMALS 2`), or compute in `DECFLOAT` |
| Division without a zero guard | dump `CX_SY_ZERODIVIDE` | `IF lv_divisor <> 0.` or `TRY ... CATCH cx_sy_zerodivide` |
| Character-to-number conversion of dirty data | dump `CX_SY_CONVERSION_NO_NUMBER` | validate with `cl_abap_matcher` or `IF lv_char CO ' 0123456789'.` first |
| Unbound object reference | dump `OBJECTS_OBJREF_NOT_ASSIGNED` on a method call | `IF lo_obj IS BOUND.`, or initialise in the constructor |
| Buffer table never cleared between iterations | `TSV_TNEW_PAGE_ALLOC_FAILED` or `SYSTEM_NO_ROLL`; the job dies at row 400k | `FREE`/`CLEAR` per package, and `SELECT ... PACKAGE SIZE` |
| `MOVE-CORRESPONDING` across structures with renamed fields | half the fields stay initial, no error | explicit assignments, or `CORRESPONDING #( ... MAPPING a = b )` |
| Missing `AUTHORITY-CHECK` on a report or RFC | works in DEV, is a finding in every audit | `AUTHORITY-CHECK` at entry, and restrict `SA38`/`SE38` |
| `sy-datum`/`sy-uzeit` used for timestamps | off by hours across time zones; DST duplicates | `sy-datlo`/`sy-timlo` for user time, `utclong_current( )` for absolute time |

## Debugging

Attach by typing `/h` in the command field and pressing Enter, then running the transaction; execution stops at the next statement. From ADT, use the Debug perspective and external breakpoints, which survive sessions and can be set before the code is called — the only practical way to debug a background job, an RFC call or a Web Dynpro round trip. `BREAK-POINT` hard-codes a stop; `BREAK-POINT ID zorder_group` and `LOG-POINT ID zorder_group` fire only when the checkpoint group is active in `SAAB`, which is how you leave instrumentation in production code.

A short dump in `ST22` is the most informative artefact in the system: "Error analysis" names the exact statement and exception class, "Source code extract" shows the offending line with the participating variables, and "Active calls" is the call chain with actual parameter values per frame. A runtime error name is a diagnosis, not a symptom — `COMPUTE_BCD_OVERFLOW` says the target field was too small, not that the arithmetic was wrong.

```abap
" 1. ST05 SQL trace around the run: is it the database or the ABAP?
" 2. SAT / ST12 for the ABAP hotspot list with gross and net times
" 3. Watchpoint on a variable in the New Debugger: breaks on change, not on line
" 4. /h then F5/F6/F7/F8 — step, execute, return, continue; the stack shows the LUW
" 5. "Goto statement" jumps to the statement index you typed
" 6. ST22 dumps, SM13 failed updates, SM12 locks blocking you
" 7. SU53 after an authority failure: names the object, field and value refused
" 8. SM50/SM66 for a job that is "running": the process state says DB, CPU, or waiting
```

The three tells: a report fast for one user and slow for another is a missing index or a client-dependent `WHERE`; a dump that only happens in production is an unguarded conversion on real data; a value that is wrong while the code looks right is an unchecked `sy-subrc` leaving the previous work area in place.

## A debugging session, step by step

The report works in DEV and dumps in production for one plant. The ST22 first screen is the whole diagnosis if you read it:

```text
Runtime Errors         COMPUTE_BCD_OVERFLOW
Except.                CX_SY_CONVERSION_OVERFLOW
ABAP Program           ZCL_ORDER_SERVICE================CP
Application Component  Not assigned

Short text
  Overflow in arithmetic operation

Source code extract
  0031    rv_total = REDUCE #( INIT sum TYPE p LENGTH 9 DECIMALS 2
  0032                         FOR ls IN it_items
  0033                         NEXT sum = sum + ls-amount ).
```

Two facts are already enough. The target of the arithmetic is `P LENGTH 9 DECIMALS 2` — seven integer digits, so a ceiling of 9,999,999.99 — and the plant that dumps is the one with high-value orders.

1. Type `/h` in the command field and run the transaction. Execution stops at the next statement; `F8` continues to the next breakpoint or the end of the program.
2. Set a **watchpoint**, not a breakpoint. In the New Debugger, select `SUM` in the variable pane and choose *Create Watchpoint → On change*. Now the debugger stops at the iteration where the value crosses the limit instead of at the statement that failed.
3. At the stop, `SUM` reads `9,850,000.00` and `LS-AMOUNT` reads `410,000.00`. The arithmetic is right; the type is wrong. `P LENGTH 9` was chosen when an order was a few thousand.
4. Confirm the domain rather than guessing: `SE16` on the item table and take `MAX( amount )` for that plant. If the largest single item is under 100,000 and the report sums 20,000 of them, no `P LENGTH 9` field can hold the total.
5. Fix the declaration, not the expression:

```abap
METHOD total.
  rv_total = REDUCE #( INIT sum TYPE p LENGTH 15 DECIMALS 2
                       FOR ls IN it_items
                       WHERE ( status <> c_cancelled )
                       NEXT sum = sum + ls-amount ).
ENDMETHOD.
```

6. Add the regression test at the boundary production found:

```abap
METHOD total_holds_large_sum.
  DATA(lt) = VALUE tt_items( ( id = 1 amount = '9850000.00' status = 'O' )
                             ( id = 2 amount = '410000.00'   status = 'O' ) ).
  cl_abap_unit_assert=>assert_equals( act = cut->total( lt )
                                     exp = '10260000.00' ).
ENDMETHOD.
```

7. Sweep for the sibling fields before closing the ticket. Grep the abapGit clone for `P LENGTH 9` and check `DD03L` for other currency fields with seven digits — the next dump is already in the system.

Three other sessions that repeat often enough to recognise on sight:

- **`DBIF_RSQL_SQL_ERROR` after an upgrade.** The "Error analysis" line names the database error and the statement. A column was renamed in a CDS view, or a `SELECT` list references a field that no longer exists in a `CURR`-typed structure. Compare the *activated* definition with the source; the editor shows you the source, not what is live.
- **A lock timeout in a background job.** `SM12` shows the lock holder and the lock argument. If the holder is a dialog user who left a session open, the job waits for the enqueue timeout and then fails. The fix is a lock granularity that does not span a dialog step, not a longer timeout.
- **`SYSTEM_NO_ROLL` in a parallel job.** Ten `STARTING NEW TASK` calls on a four-work-process system queue behind each other and one of them runs out of roll memory. Reduce the fan-out below the number of free dialog work processes and use `PACKAGE SIZE` inside each task.

After any of these, the order of the follow-up checks is by cost: `SU53` for the authority question, `SM13` for the update-task question, `ST22` for "what actually raised", `SM50`/`SM66` for "what is running right now". Each is cheaper than the next.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `CX_SY_ZERODIVIDE` / "Division by zero" | a divisor was 0 or initial | guard the divisor; initial numeric fields are 0, not null |
| `COMPUTE_BCD_OVERFLOW` | packed arithmetic exceeded the target's length/decimals | widen the target type; do not rely on runtime rounding |
| `CX_SY_CONVERSION_NO_NUMBER` | a character field held something non-numeric | validate before `CONV`/assignment; strip blanks and separators |
| `CX_SY_ITAB_LINE_NOT_FOUND` | `itab[ n ]` with a missing row, or `INDEX 0` | check `lines( )` first, or `READ TABLE ... ASSIGNING` with `sy-subrc` |
| `OBJECTS_OBJREF_NOT_ASSIGNED` | method or attribute called on an initial reference | `IS BOUND` check; initialise in the constructor |
| `CX_SY_REF_IS_INITIAL` | same cause, caught as a class-based exception | as above |
| `DBIF_RSQL_INVALID_RSQL` | the statement was rejected before reaching the DB — malformed or disallowed Open SQL | read the "Error analysis" line; usually a missing `INTO`, a bad `WHERE`, a forbidden construct |
| `TSV_TNEW_PAGE_ALLOC_FAILED` | an internal table grew past available memory | `PACKAGE SIZE`, `FREE`, and stop copying rows with `INTO` |
| "Field ... is unknown" / "The data object ... is not declared" | typo, missing `TYPES`, or a structure field that does not exist | check spelling against SE11; activation order matters for DDIC changes |
| "Statement ... is not allowed in ABAP for Cloud Development" | a standard-ABAP construct in a cloud-version object | replace with the released API, or move the object to a standard-ABAP package |
| `RFC_ERROR_SYSTEM_FAILURE` / `COMMUNICATION_FAILURE` | the remote system raised, or could not be reached | SM59 connection test, then ST22 on the remote system |

## Performance

The cost is almost never ABAP statements — it is database round trips, unindexed `WHERE` clauses, and internal-table scans that grow quadratically. Measure with `ST05` for statements and durations, then `SAT`/`ST12` for the ABAP hotspots; without one of those you are guessing. `ST05` shows executions and total database time per statement, so a 20,000-execution `SELECT SINGLE` at 0.4 ms is eight seconds of pure latency that no ABAP tuning touches.

Wins, in the order that pays:

1. Move the work into one statement: a join or `FOR ALL ENTRIES` instead of one `SELECT SINGLE` per row. Usually a 10x–100x change on its own.
2. Select only the columns you use. `SELECT *` on a table with `STRING` or `LRAW` columns drags megabytes across the interface.
3. Choose the table type for the access pattern — hashed for key lookups, sorted for ranges — instead of a standard table scanned per iteration.
4. Push calculation down with CDS views or AMDP. On a column store this is not micro-optimisation; it is the difference between 200 ms and 200 s.
5. Use `PACKAGE SIZE` for genuinely large result sets and `FREE` each round so memory stays flat.
6. Avoid `INTO` copies in hot loops; `ASSIGNING` / `REFERENCE INTO` and modify in place.
7. Run long work in background with `SUBMIT ... VIA JOB` or bgPF/`STARTING NEW TASK`, keeping the dialog work process free.

Two measurements worth taking before you tune anything:

```abap
" Is the time in the database or in ABAP?
"   ST05 -> Activate trace -> run the report -> Deactivate -> display
"   Sort the statement list by total duration, not by execution count.
"   The "Duration" column is database time; ABAP time is the difference to the total.

" Is the internal table the cost?
"   ST12 combines the ABAP and SQL traces in one run, so you do not have to
"   correlate two timestamps by hand. Its "ABAP Trace" section is SAT's hotspot list.
```

A buffer note that saves hours: a `SELECT` on a buffered table (client-independent `T000`, `T001`, or a custom `Z*_C`) is served from the table buffer and never reaches the database, so it does not appear in ST05 at all. A loop over a buffered table is cheap; the identical loop over a transparent table is not, and the two look the same in the source. `ST10` shows the buffer state, and `BYPASSING BUFFER` in a `SELECT` is the flag that turns a cheap read into a round trip.

The optimisation that is usually wasted: rewriting statement syntax inside a loop that still runs a query per iteration, or adding `BINARY SEARCH` to a standard table that is never sorted — the first leaves the real cost untouched, the second is a bug that sometimes looks like a speed-up.

## Testing and CI

ABAP Unit is a real xUnit framework and it is under-used because nothing in the platform demands it. The mechanics: a local test class with `FOR TESTING` in the class's own include, `cl_abap_unit_assert=>assert_equals/assert_true/assert_initial/fail`, and `setup`/`teardown`. There is no mocking framework in the kernel, so test doubles are hand-written implementations of the interface you depend on — a strong argument for depending on `zif_` interfaces rather than classes in the first place.

```abap
CLASS ltc_total DEFINITION FOR TESTING RISK LEVEL HARMLESS DURATION SHORT.
  PRIVATE SECTION.
    DATA cut TYPE REF TO zcl_order_service.
    METHODS setup.
    METHODS negative_amount_rejected FOR TESTING.
ENDCLASS.

CLASS ltc_total IMPLEMENTATION.
  METHOD setup.
    cut = NEW #( ).
  ENDMETHOD.
  METHOD negative_amount_rejected.
    TRY.
        cut->total( VALUE #( ( id = 1 amount = -1 status = 'O' ) ) ).
        cl_abap_unit_assert=>fail( 'negative amount was accepted' ).
      CATCH zcx_order_error INTO DATA(lx).
        cl_abap_unit_assert=>assert_equals( act = lx->error_code exp = 'NEG_AMOUNT' ).
    ENDTRY.
  ENDMETHOD.
ENDCLASS.
```

The CI shape for an ABAP repository, in the order that catches most for least:

1. `abaplint` on every pull request against the abapGit clone — syntax errors, forbidden statements, unused variables, naming violations, in seconds, with no system. It is the only check a developer can run offline, so it is the first gate.
2. `abaplint --format junit` feeding the CI test report, so a broken rule blocks the merge instead of scrolling past in a log.
3. ATC in the development system with the team's own check variant, run at transport release. Findings rank 1–2 should block; rank 3 should be a reviewed allowance.

## Concurrency, jobs and the LUW

There are no threads in ABAP. There are work processes, and a program owns one for the duration of a dialog step, a background job, an update, a spool request or an enqueue operation. Everything about scale in ABAP follows from that sentence.

| Work process type | Runs | Limit that bites |
|---|---|---|
| Dialog (DIA) | user transactions, RFC, and each `STARTING NEW TASK` | `rdisp/max_wprun_time` (typically 600 s), then `TIME_OUT` |
| Background (BTC) | `SUBMIT ... VIA JOB`, scheduled jobs | no dialog limit; memory and the job's own runtime govern |
| Update (UPD/UPD2) | `CALL FUNCTION ... IN UPDATE TASK` after `COMMIT WORK` | short; a long update blocks the queue behind it |
| Spool (SPO) | output of a print request | — |
| Enqueue (ENQ) | the lock table | — |

Fan-out with `STARTING NEW TASK` is the only in-language parallelism, and every part of it is manual:

```abap
DATA gt_tasks TYPE STANDARD TABLE OF string WITH EMPTY KEY.

DO 8 TIMES.
  DATA(lv_task) = |TASK_{ sy-index }|.
  CALL FUNCTION 'Z_ORDER_CALC' STARTING NEW TASK lv_task
    PERFORMING handle_result ON END OF TASK
    EXPORTING iv_chunk = sy-index
    EXCEPTIONS communication_failure = 1
               system_failure        = 2
               resource_failure      = 3.
  IF sy-subrc = 3.
    " no free work process — do this chunk inline instead of losing it
    PERFORM calc_inline USING sy-index.
  ELSE.
    APPEND lv_task TO gt_tasks.
  ENDIF.
ENDDO.

WAIT UNTIL lines( gt_tasks ) = 0 UP TO 120 SECONDS.
IF lines( gt_tasks ) > 0.
  " log the stragglers; the program must not continue believing it has all results
ENDIF.
```

The callback has to do three things and nothing else — receive, store, de-register:

```abap
FORM handle_result USING p_task TYPE clike.
  DATA lv_result TYPE zorder_result.
  RECEIVE RESULTS FROM FUNCTION 'Z_ORDER_CALC'
    IMPORTING ev_result = lv_result
    EXCEPTIONS communication_failure = 1
               system_failure        = 2
               OTHERS                = 3.
  IF sy-subrc = 0.
    APPEND lv_result TO gt_results.
  ELSE.
    APPEND VALUE #( chunk = p_task failed = abap_true ) TO gt_results.
  ENDIF.
  DELETE gt_tasks WHERE table_line = p_task.
ENDFORM.
```

The mistakes that make this fail in production: forgetting the `DELETE` (so `WAIT UNTIL` always burns its full timeout and the program continues with partial results), raising an exception inside the callback (there is no caller to catch it and the task silently never reports), and launching more tasks than there are free dialog work processes — the surplus queues, `resource_failure` fires, and the work is lost unless `sy-subrc = 3` is handled.

The SAP LUW is the other half. `COMMIT WORK` closes it: it writes the update records collected by `IN UPDATE TASK` and releases the locks. That means

- a `COMMIT WORK` inside a `LOOP` commits partial results, and the caller can no longer roll back;
- `COMMIT WORK AND WAIT` is required when the caller must know the update succeeded — an RFC caller otherwise returns before the update task has run;
- `CALL FUNCTION ... IN UPDATE TASK` runs after the commit, in a different work process, with no access to the caller's memory; pass everything it needs as parameters;
- a failed update lands in `SM13`, not in the caller's exception handler, hours later unless something monitors it.

For long background work on 7.54 or later, the background processing framework (bgPF) replaces `SUBMIT ... VIA JOB` for new code: it is restartable, it records progress, and it does not need a job definition per report. Check whether your release has it before designing around it.

## Interop and FFI

ABAP's foreign-function surface is broad, and each route has its own lifecycle and security model.

- **RFC** is the oldest: `CALL FUNCTION 'Z_X' DESTINATION 'SAP_QA'`. Modules marked remote-enabled in `SE37` are callable by anyone holding `S_RFC` for the function group; non-ABAP callers use the RFC SDK or JCo/NCo. It is still the backbone of SAP-to-SAP integration and of most audit findings.
- **OData / REST** through RAP or the older SEGW gateway builder — the route Fiori and every modern client uses, carrying authorisation through `@AccessControl.authorizationCheck` on the CDS entity.
- **IDoc** for asynchronous document exchange: an IDoc type, message type, partner profile in `WE20`, and a process code dispatching to a function module. Its failure mode is a status-51 IDoc sitting in `WE02` with nobody watching.
- **AMDP** for SQLScript in the database: a class method marked `BY DATABASE PROCEDURE FOR HDB`. Database-specific, so it is a HANA-only tool by construction.
- **Proxies** generated from a WSDL or an SAP PI/PO interface, producing a class with a typed `execute_synchronous` method. Preferable to hand-built SOAP when the WSDL is stable.
- **`SXPG_*`** to run an OS command and `OPEN DATASET` for server files — the two places ABAP reaches outside the sandbox, and both need a whitelist.

The reverse direction is almost always RFC, OData or a queued IDoc, and the caller must understand the LUW: an RFC call returns when the function module returns, not when the update task commits. If the remote caller needs to know the update succeeded, the module must `COMMIT WORK AND WAIT` before returning — and that decision must be documented, because it removes the caller's ability to roll back.

## Security

- SQL injection through dynamic `WHERE`: a `WHERE (lv_where)` clause built by concatenation executes whatever the user typed. Pass values as host variables; if the clause must be dynamic, sanitise with `cl_abap_dyn_prg=>escape_quotes( )` or validate with `cl_abap_dyn_prg=>check_whitelist( )`.
- Missing `AUTHORITY-CHECK` on a report, RFC module or OData service. Anyone with `SA38` can run any report and bypass the transaction's `S_TCODE` check. Add an explicit check at entry and restrict `SA38`/`SE38` to developers.
- RFC-enabled modules as an open door: any user who can log on and call RFC can invoke them, and many were written assuming a trusted caller. Check authority inside the module, restrict `S_RFC` by function group, never expose a module that trusts its input.
- Cross-site scripting in BSP, Web Dynpro or any HTML you emit. Use `ESCAPE( val = lv_text format = cl_abap_format=>e_html_text )` at every output boundary, never in the database.
- Secrets and personal data in source or logs: hard-coded passwords, bank details written to a spool, traces with payloads. Use `SECSTORE` or a destination that holds credentials, mask fields on output, and treat the spool as public.
- Debug-and-replace privilege: a user with debugger change authorisation can alter code at runtime and is effectively a developer. Keep `S_DEVELOP` debug-change rights with the development team and review who holds them.
- Over-broad cross-client access or `BYPASSING BUFFER` on client-dependent tables returns another client's data. Never omit `MANDT` deliberately, and treat `BYPASSING BUFFER` as a review trigger.

Two more that show up in penetration tests rather than in code review:

- **Dynamic `ORDER BY` and `FROM`.** `cl_abap_dyn_prg=>escape_quotes( )` protects a value in a `WHERE`; it does not protect a column list or a table name. Those need `cl_abap_dyn_prg=>check_column_name( )` and `check_table_name( )`, which reject anything that is not a real DDIC identifier.
- **`CALL TRANSFORMATION` with untrusted input.** An XSLT program can read server files and call RFC-enabled function modules. Use a fixed transformation on input, never a transformation name taken from a request parameter, and suppress the XML header on output with the statement's `OPTIONS`.

The single review question that catches most of the list: *who supplies this string, and is it validated against a fixed list before it reaches a statement that interprets it as syntax?*

## Style and conventions

The prefixes are not decoration — they are how a reader knows what a name is without opening it.

| Prefix | Object | Example |
|---|---|---|
| `Z` / `Y` | customer namespace, everything you write | `ZCL_ORDER_SERVICE` |
| `ZCL_` / `ZIF_` / `ZCX_` | class, interface, exception class | `ZCX_ORDER_ERROR` |
| `LT_` / `LS_` / `LV_` / `LO_` / `LR_` | local table, structure, variable, object ref, data ref | `LT_ITEMS`, `LO_SERVICE` |
| `IT_` / `IV_` / `ET_` / `EV_` / `RT_` / `RV_` | parameter direction | `IV_CURRENCY`, `RT_RESULT` |
| `MT_` / `MS_` / `MV_` | class member table, structure, variable | `MV_CURRENCY` |
| `C_` | constant | `C_CANCELLED` |
| `GT_` / `GS_` | global (obsolete but everywhere in old code) | `GT_DATA` |

Formatting should be enforced by a machine. ABAP cleaner applies a profile (`*.cfj`) encoding indentation, alignment, blank-line policy and transformation of old constructs (`MOVE` → `=`, `CONCATENATE` → `&&`). Run it in `--simulate` first: on a 20-year-old package the first pass touches every line and destroys the diff history. A workable policy is to format only the files you are already changing, so each commit stays small.

Two conventions worth arguing for in review: message texts in a message class (`SE91`) rather than literals, so translation and consistency are possible; and no comments that restate the statement. `" increment counter` above `lv_count = lv_count + 1.` is noise, while `" ECC allowed negative amounts; S/4 rejects them at the BAdI` above the same line is the reason the code exists.

## Where it hurts at scale

ABAP is not a language in decline; it is a large, actively developed language with a shrinking supply of people who know it. Every S/4HANA conversion drags a decade of custom code through a remediation project, and that work is exactly what this file describes: find the `SELECT` in the loop, find the unchecked `sy-subrc`, find the modification the upgrade will overwrite.

- **Modifications versus enhancements.** Code changed inside a SAP namespace object (SMOD user exits, implicit enhancements, BAdIs) survives upgrades only if re-applied and the note re-implemented. A 1999-vintage user exit in a SAP include is the most expensive thing to carry forward, because the include itself changes between releases.
- **Coverage is near zero and stays there.** Nobody writes a test for a 3,000-line report they are about to change. The practical substitute is characterisation by comparing output before and after on a production-like client — which needs a client you are allowed to break.
- **The database changed underneath the code.** Logic tuned for a row store with indexes behaves differently on a column store. A `SELECT * ... WHERE` that used an index on ECC may scan on HANA, and the fix is a CDS view, not an index.
- **The LUW is invisible until it fails.** A `COMMIT WORK` three call levels down, or an update-task error that lands in `SM13` hours later, only appears under load and only in production.

Where it does not hurt: the type system, built-in decimal arithmetic, the debugger, and `ST22`. For all its implicit conversions ABAP will not let you walk off the end of an array, and a dump with the exact line and variable values beats most modern stacks' debugging story.

## History and versions

- **1979–1983**: ABAP/4 developed at SAP for R/2 — the 4 means fourth-generation language, not version 4. Reports with `TABLES`, `SELECT`, `LOOP`, `WRITE`.
- **R/3 era, 1992 onwards**: the report/function-module/dynpro model that still dominates installed code. `CALL FUNCTION`, `IN UPDATE TASK`, the SAP LUW, and the internal table as the primary data structure.
- **ECC 5.0 / 6.0, 2004–2005**: ABAP Objects becomes usable in practice — `CLASS ... DEFINITION`, interfaces, class-based exceptions, the ALV object model.
- **7.40, 2012–2013**: the biggest language change since objects. Inline declarations, constructor expressions (`VALUE`, `NEW`, `CONV`, `REDUCE`, `FOR`, `COND`, `SWITCH`, `CORRESPONDING`), `SELECT` with a comma-separated column list and host expressions, `@DATA( )`. If you learn one version's features, learn these.
- **7.50, 2015**: ABAP Channels, AMC, the Daemon Framework, `GROUP BY` and `UNION` in Open SQL, CDS improvements.
- **7.52, 2017**: gCTS, `WITH` common table expressions in Open SQL, dynamic `FROM @( )`, further CDS annotations.
- **7.53–7.55, 2018–2019**: ABAP SQL refinements, the RAP precursors and behaviour framework, and `FINAL( )` for inline immutable declarations.
- **ABAP Platform 2019–2023 (S/4HANA 1909–2023)**: RAP as the supported transactional model, CDS view entities, ABAP for Cloud Development as a language version with restricted released APIs, and the ATC cloud-readiness check that lists which objects cannot run in a cloud-version package.
- **ABAP Cloud on BTP**: the same kernel as a service, no `SE80`, development through ADT and gCTS only. The language-version restriction is the entire point.

Check the version before using any feature above: `System → Status` in the GUI gives the kernel release and SAP_BASIS level, and `cl_abap_context_info=>get_system_release( )` gives it in code. A 7.40 feature will not activate on 7.31 no matter how modern the editor is.

## Review checklist

1. No database access inside a `LOOP`; every `SELECT` is a set operation with an explicit column list.
2. Every `sy-subrc` is checked on the next statement, and every `AUTHORITY-CHECK` treats all non-zero values as failure.
3. `COMMIT WORK` appears once, at the top of the call stack, after all updates — never inside a reusable function module.
4. Internal tables are typed for their access pattern, and no `WITH HEADER LINE` or `TABLES` survived the diff.
5. Dynamic SQL, dynamic `WHERE`, `OPEN DATASET` and `SXPG_*` calls are whitelisted and escaped, not concatenated.
6. Large result sets use `PACKAGE SIZE`, buffers are freed, and nothing grows unbounded between iterations.
7. No `sy-datum`/`sy-uzeit` for cross-time-zone timestamps; no hard-coded client, language or date format.
8. Arithmetic on packed fields cannot overflow, and no divisor can be zero.
9. The report is selection screen plus one call; logic sits in a `ZCL_` class with a `FOR TESTING` local class covering the calculation paths.
10. `abaplint` is clean on the change, and every object is in a transportable package, not `$TMP`.
11. Messages come from a message class, not string literals duplicated across programs.
12. No `BREAK-POINT` without an `ID` checkpoint group left in the code.

## Primary sources and version checks

Release questions resolve in three places, in this order. `System → Status` in the GUI gives the kernel release and the SAP_BASIS level of the system you are actually on; `cl_abap_context_info=>get_system_release( )` gives the same in code, which is what a guard clause needs. The Help Portal carries the ABAP keyword documentation for that release, and a keyword that is documented for 7.58 but not for 7.57 will simply fail to activate. For the offline tooling, the abaplint and abap-cleaner repositories are the authority on which rules and transformations exist in the version you installed — both ship changelogs, and both have changed rule names between minor versions.

- [ABAP Cloud documentation on the SAP Help Portal](https://help.sap.com/docs/abap-cloud)
- [abapGit on GitHub](https://github.com/abapGit/abapGit)
- [abaplint on GitHub](https://github.com/abaplint/abaplint)
- [ABAP cleaner on GitHub](https://github.com/SAP/abap-cleaner)
- [SAP Community — ABAP topic page](https://community.sap.com/topics/abap)
