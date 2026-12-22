# COBOL

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative, procedural and paragraph-based, with an optional object model since COBOL 2002. There is no type system in the modern sense: every data item is a `PIC` clause that fixes storage format, width and implied decimal scale, and the compiler checks almost nothing about compatibility |
| Runtime or VM | None. Native code plus a COBOL runtime library — `libcob` for GnuCOBOL, Language Environment (LE) on z/OS — that provides file I/O, `CALL` resolution and decimal arithmetic helpers |
| Package and build tool | No package manager. `cobc` plus a Makefile locally; JCL plus ISPF/Endevor/Changeman or a Git-based pipeline on z/OS |
| Test runner | None built in. MFUnit (Micro Focus), `cobol-unit-test`, or a shell harness that runs the program and diffs output against golden files |
| Linter | `cobc -Wall -Wextra` and `-std=` conformance checks; the compiler listing on z/OS, plus vendor analysers |
| Formatter | None standard. `cobc -free` to move a program to free format, then an editor re-indent; most shops have a house style guide instead of a tool |
| Debugger | `gdb` on GnuCOBOL with `-g -debug`; IBM Debug Tool or z/OS Debugger on the mainframe with `DEBUG=-TEST` on the `EXEC` statement |
| Profiler | `perf` on GnuCOBOL; IBM Performance Analyzer, Strobe, and SMF type 30 records on z/OS |
| Current compiler | GnuCOBOL 3.2, released 28 July 2023, is the current stable release; IBM Enterprise COBOL for z/OS is the mainframe compiler — check the current release and the vendor's supported-level matrix before pinning |
| Standards | ISO/IEC 1989, revised in 1985, 2002, 2014 and 2023. GnuCOBOL 3.2 implements substantial parts of COBOL 85, 2002 and 2014 plus X/Open COBOL; check the current edition before claiming conformance |
| Release cadence | GnuCOBOL ships a major release every few years (3.1.2 in December 2020, 3.2 in July 2023) with source compatibility across them. Enterprise COBOL ships with the z/OS release cycle and keeps decades of backward compatibility |
| Where it is used | Core banking transaction processing, insurance policy administration, government tax and benefits systems, airline and rail reservation back-ends, payroll, and any batch job measured in millions of records |
| Arithmetic | Decimal and exact by default — `COMP-3` packed decimal is the money type. Binary floating point exists (`COMP-1`, `COMP-2`) and is the wrong choice for money |
| Memory | A static working-storage area plus per-file record areas and an optional `LOCAL-STORAGE` per invocation. No heap, no garbage collector, so an item keeps its value from the previous `CALL` unless you clear it |
| Concurrency | One program per transaction (batch step, or a CICS task). There is no in-language threading; parallelism is a property of the scheduler and the transaction monitor |

## Snapshot

COBOL's data model is not a type system: every data item is declared as a picture — `PIC S9(7)V99 COMP-3` — that fixes its storage format, width and implied decimal position, and the compiler checks almost nothing about whether two items are compatible. Arithmetic is decimal and exact by default, with no binary floating point anywhere in the money path, which is precisely why the language still runs the world's banking and insurance cores. `V` is an *implied* decimal point and occupies no storage; `S` is a sign that packed decimal stores in a trailing nibble; `COMP-3` packs two digits per byte.

Memory is a static working-storage area plus per-file record areas. There is no heap and no garbage collector, so an item holds its value from the previous invocation unless you clear it — a `VALUE` clause applies once, at program load, not on every `CALL`. `LOCAL-STORAGE SECTION` (COBOL 2002) is the fix and is what new subprograms should use.

Concurrency is either one program per transaction (a batch step, or a CICS task) or the mainframe's own address-space model; there is no in-language threading. It is compiled by `cobc` (GnuCOBOL) or IBM Enterprise COBOL into native code, and driven either from a shell or from JCL.

The language rewards a specific discipline: read the copybook, test the file status, size the picture from the domain, round where the business rule rounds, and set `RETURN-CODE`.

Every program is four divisions in a fixed order — `IDENTIFICATION`, `ENVIRONMENT`, `DATA`, `PROCEDURE` — and the `DATA DIVISION` is where the language lives: `FILE SECTION` describes records as they sit on disk, `WORKING-STORAGE SECTION` is the program's static memory, `LINKAGE SECTION` describes the caller's memory without owning any, and `LOCAL-STORAGE SECTION` is the per-invocation area that COBOL 2002 added and that new subprograms should use. Data items are numbered levels, not types: `01` is a whole record, `05` a field inside it, `88` a condition name on a field.

## History and versions

| Edition | What it established |
|---|---|
| COBOL-60 (1959-1960) | The CODASYL design: English-like `DIVISION`s, `PIC` clauses, sequential files. The shape has not changed |
| ANSI X3.23-1968 / -1974 | First real standards; `SORT`, `REPORT WRITER` |
| ISO/IEC 1989:1985 | Structured COBOL: scope terminators (`END-IF`, `END-PERFORM`), inline `PERFORM`, `EVALUATE`, `CONTINUE`. This is the dialect every mainframe program is written in |
| 1989 addendum | Intrinsic functions — `FUNCTION CURRENT-DATE`, `FUNCTION NUMVAL`, `FUNCTION TRIM` — and the `FUNCTION` keyword |
| ISO/IEC 1989:2002 | Object orientation (`CLASS`, `METHOD`, `INVOKE`), `LOCAL-STORAGE`, `RECURSIVE`, user-defined functions, `COMP-5` |
| ISO/IEC 1989:2014 | Dynamic-capacity tables (`OCCURS ... DEPENDING ON` with unbounded allocation), `FUNCTION-ID`, `MODULE`, better interop with C and Java |
| ISO/IEC 1989:2023 | JSON `GENERATE`/`PARSE`, asynchronous messaging, mobile and web service support. Check the current edition before targeting it |
| GnuCOBOL 1.1 → 3.2 | OpenCOBOL renamed; 3.1.2 (December 2020) added exception handling per 2002/2014 and modern diagnostic messages; 3.2 (July 2023) reworked dialect handling and file I/O, and added a GCOS dialect |

`-std=` on `cobc` selects a dialect and changes more than error messages — GnuCOBOL 3.2's release notes warn that dialect defaults for file handling changed, so a program that compiled cleanly on 3.1.2 can behave differently under 3.2 with no source change. And `EXIT PARAGRAPH`/`EXIT PERFORM` are COBOL 2002 constructs: a strict COBOL-85 shop needs a restructure instead.

## Language tour

Free format throughout. Every program has the same four divisions in the same order.

```cobol
       IDENTIFICATION DIVISION.
       PROGRAM-ID. TOUR.
       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-NAME       PIC X(20) VALUE "ada".
       01  WS-COUNT      PIC 9(3)  VALUE ZERO.
       01  WS-RATE       PIC S9(5)V99 COMP-3 VALUE 12.50.
       01  WS-FLAG       PIC X VALUE "N".
           88  WS-DONE   VALUE "Y".
       01  WS-TABLE.
           05 WS-ROW     OCCURS 3 TIMES.
              10 WS-KEY  PIC X(4).
              10 WS-VAL  PIC 9(4).
       PROCEDURE DIVISION.
       0000-MAIN.
           DISPLAY "hello, " WS-NAME
           PERFORM VARYING WS-COUNT FROM 1 BY 1
                   UNTIL WS-COUNT > 3
               MOVE WS-COUNT TO WS-VAL(WS-COUNT)
           END-PERFORM
           EVALUATE TRUE
               WHEN WS-COUNT > 2  DISPLAY "more than two"
               WHEN OTHER         DISPLAY "two or fewer"
           END-EVALUATE
           COMPUTE WS-RATE ROUNDED = WS-RATE * 1.18
               ON SIZE ERROR DISPLAY "overflow"
           END-COMPUTE
           DISPLAY "rate=" WS-RATE
           SET WS-DONE TO TRUE
           IF WS-DONE DISPLAY "done" END-IF
           GOBACK.
```

Four things to internalise. `PIC 9(3)` is three *display* bytes, one character each, not a binary integer — `PIC 9(3) COMP-3` is two bytes, and `PIC 9(3) COMP` is two bytes of binary. Level-88 items are condition names attached to a field, checked by the compiler against their `VALUE`, so `IF WS-DONE` cannot be defeated by a typo the way `IF WS-FLAG = "Y"` can. `OCCURS` defines a table whose subscripts start at 1, not 0. And `GOBACK` returns from the program; `STOP RUN` ends the entire run unit, taking the caller with it.

## Project structure

```text
payroll/
├── src/
│   ├── PAYROLL.cbl        # main program; PROGRAM-ID PAYROLL matches the member name
│   ├── CALCINT.cbl        # called subprogram, compiled with -m into a loadable module
│   └── RPTSUM.cbl
├── copy/
│   ├── EMPREC.cpy         # record layout; every program does COPY EMPREC
│   ├── CONSTS.cpy         # shared literals and 88-level condition names
│   └── FILECON.cpy        # SELECT / FD / FILE STATUS block, so I/O is defined once
├── jcl/
│   └── PAYRUN.jcl         # job, step, DD statements — the real entry point in production
├── test/
│   ├── data/              # input files at the exact LRECL the FD declares
│   └── expected/          # golden output, diffed by the test script
├── bin/                   # cobc output; on z/OS this is the LOAD library
└── Makefile               # one cobc line per program
```

The classic mistake is retyping a record layout in each program instead of `COPY`ing one copybook: the layouts drift, a field shifts by two bytes, and every amount in the file is read from the wrong offset. The second is test data that does not match the declared record length — a short record silently pads or truncates and the test passes on data production will never produce. The third is duplicating a `SELECT`/`FD`/`FILE STATUS` block so the DD name in JCL matches only one copy.

## Toolchain

```bash
# create: no scaffold tool — a directory, a copybook dir, and a Makefile
mkdir -p src copy jcl test/data test/expected bin
cobc --version

# build an executable (free format; drop -free for fixed-format columns 8-72)
cobc -x -free -Wall -Wextra -I copy src/PAYROLL.cbl -o bin/payroll

# build a called subprogram as a loadable module (CALL "CALCINT")
cobc -m -free -Wall -Wextra -I copy src/CALCINT.cbl -o bin/CALCINT.so

# copybooks from a directory tree instead of -I
COBCPY=copy cobc -x -free src/PAYROLL.cbl -o bin/payroll

# conformance / warnings only, object produced but not linked
cobc -c -free -Wall -Wextra -std=cobol85 -I copy src/PAYROLL.cbl -o /tmp/payroll.o

# translate to C to read what the compiler really emitted
cobc -C -free -I copy src/PAYROLL.cbl

# run
./bin/payroll < test/data/input.dat

# test: there is no runner, so the harness is a diff
./bin/payroll > /tmp/out.txt 2>/tmp/err.txt
diff -u test/expected/out.txt /tmp/out.txt

# debug: symbols plus runtime checking
cobc -x -free -g -debug -I copy src/PAYROLL.cbl -o bin/payroll && gdb ./bin/payroll

# trace paragraph entry/exit at runtime
COB_SET_TRACE=1 ./bin/payroll

# profile
perf record -g ./bin/payroll && perf report
```

`-x` and `-m` are not interchangeable: `-x` produces a program with a `main`, `-m` a shared module with no entry point that a `CALL "NAME"` loads at run time. Built with the wrong one it links fine and fails at the first `CALL`.

On z/OS the same build is a JCL job, and the JCL is part of the artefact:

```jcl
//PAYRUN  JOB (ACCT),'PAYROLL RUN',CLASS=A,MSGCLASS=X
//STEP1   EXEC PGM=PAYROLL,PARM='2026-12'
//STEPLIB DD DSN=PROD.LOADLIB,DISP=SHR
//INFILE  DD DSN=PROD.PAYROLL.INPUT,DISP=SHR
//OUTFILE DD DSN=PROD.PAYROLL.OUTPUT,DISP=(NEW,CATLG,DELETE),
//            SPACE=(CYL,(10,5),RLSE)
```

`-std=` deserves more than a warning flag. GnuCOBOL ships several dialects — `default`, `cobol85`, `cobol2002`, `cobol2014`, `ibm`, `mf`, `rm`, `acu`, `bs2000` — and the choice changes the reserved word list, the arithmetic limits, the default `USAGE` of a `PIC`, and how file status codes are interpreted. Compile with `-std=cobol85` to find out whether the program is really portable to a mainframe, and with `-std=default` for a build you will actually ship, but do not switch dialects in the middle of a release: a program that compiled cleanly under one dialect can change behaviour under another with no source change, which is exactly what GnuCOBOL 3.2's release notes warn about.

## Idioms that matter

- **Size every numeric `PIC` from the domain, and handle `ON SIZE ERROR`.** Arithmetic that overflows a `PIC` truncates the high-order digits with no diagnostic; a salary silently becomes a smaller salary and the job ends with `RETURN-CODE 0`.
- **Use `COMPUTE ... ROUNDED` where the business rule rounds.** Without `ROUNDED`, excess decimal places are truncated toward zero, so every rounding decision goes the same direction and the ledger drifts by cents per transaction.
- **Declare `FILE STATUS` and test it after every I/O verb.** An ignored status of `35` (file not found) leaves the record area empty, the loop runs zero times, and the run reports a total of zero as success.
- **Use inline `PERFORM ... END-PERFORM`, never `PERFORM para-a THRU para-b`.** `THRU` executes every paragraph in the range, including the one somebody inserted last quarter that now runs once per record.
- **`EVALUATE` instead of nested `IF`, and no `GO TO` in new code.** Both make the control flow read top to bottom, which is the only defence against a 3000-line procedure division.
- **Name conditions with level-88 items.** `IF WS-EOF` is checked by the compiler against its `VALUE`; `IF WS-EOF-FLAG = "Y"` is a string comparison a typo turns into a permanently false test.
- **Keep `PROGRAM-ID`, division and section headers and paragraph names in Area A (columns 8–11); statements in Area B (12–72).** Fixed-format code outside those columns is either a syntax error or silently truncated at column 72.
- **`GOBACK`, not `STOP RUN`, inside a subprogram.** `STOP RUN` terminates the entire run unit, taking the caller and every other pending unit with it.
- **`INITIALIZE` working storage at the top of a subprogram, or declare it `LOCAL-STORAGE`.** `VALUE` clauses apply once at program load; on the second `CALL` the items hold whatever the first call left.
- **Store money as `PIC S9(n)V99 COMP-3`, never `COMP-1`/`COMP-2`.** Packed decimal is exact and is what every downstream copybook, file and report expects; binary floating point reintroduces the rounding error COBOL exists to avoid.
- **Compare like with like.** A comparison between a numeric item and an alphanumeric one is performed as an alphanumeric comparison, so `9` sorts after `10` and a range test silently accepts the wrong records.
- **Set `RETURN-CODE` to a non-zero value on every failure path.** JCL, the scheduler and the on-call operator only see the step's return code; a program that writes an error message and ends normally is a failure nobody notices.

The idiom that changes a program's character, before and after:

```cobol
      *> before — THRU runs the paragraph somebody inserted last quarter,
      *> and the file status is never looked at.
           PERFORM 1000-OPEN THRU 1000-EXIT
           PERFORM 2000-PROCESS THRU 2000-EXIT UNTIL WS-EOF.

      *> after — inline PERFORM, explicit terminators, status checked.
           OPEN INPUT EMP-FILE
           IF WS-EMP-STATUS NOT = "00"
               DISPLAY "OPEN failed, status=" WS-EMP-STATUS
               MOVE 12 TO RETURN-CODE
               GOBACK
           END-IF
           PERFORM UNTIL WS-EOF
               READ EMP-FILE
                   AT END SET WS-EOF TO TRUE
                   NOT AT END PERFORM 2000-PROCESS-RECORD
               END-READ
           END-PERFORM
           CLOSE EMP-FILE.
```

## Common tasks, with code

A complete program: read a fixed-width employee file, compute gross pay, total it, and fail loudly when anything is wrong.

```cobol
       IDENTIFICATION DIVISION.
       PROGRAM-ID. PAYSUM.
      *> Read a fixed-width employee file, total gross pay, report.
      *> cobc -x -free -Wall -Wextra -I copy src/PAYSUM.cbl -o bin/paysum
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT EMP-FILE ASSIGN TO "employees.dat"
               ORGANIZATION IS LINE SEQUENTIAL
               FILE STATUS IS WS-EMP-STATUS.
       DATA DIVISION.
       FILE SECTION.
       FD  EMP-FILE.
       01  EMP-RECORD.
           05 EMP-ID        PIC X(8).
           05 EMP-NAME      PIC X(20).
           05 EMP-RATE      PIC 9(5)V99.
           05 EMP-HOURS     PIC 9(3).
       WORKING-STORAGE SECTION.
       01  WS-EMP-STATUS    PIC X(2).
       01  WS-EOF-FLAG      PIC X VALUE "N".
           88  WS-EOF       VALUE "Y".
       01  WS-PAY           PIC S9(9)V99 COMP-3.
       01  WS-TOTAL-PAY     PIC S9(11)V99 COMP-3 VALUE ZERO.
       01  WS-COUNT         PIC 9(7) COMP-3 VALUE ZERO.
       01  WS-EDITED-TOTAL  PIC Z(11)9.99-.
       01  WS-DETAIL.
           05 WS-D-ID       PIC X(8).
           05 FILLER        PIC X VALUE SPACE.
           05 WS-D-NAME     PIC X(20).
           05 FILLER        PIC X VALUE SPACE.
           05 WS-D-PAY      PIC Z(8)9.99-.
       PROCEDURE DIVISION.
       0000-MAIN.
           OPEN INPUT EMP-FILE
           IF WS-EMP-STATUS NOT = "00"
               DISPLAY "PAYSUM: OPEN failed, status=" WS-EMP-STATUS
               MOVE 12 TO RETURN-CODE
               GOBACK
           END-IF
           PERFORM UNTIL WS-EOF
               READ EMP-FILE
                   AT END SET WS-EOF TO TRUE
                   NOT AT END PERFORM 2000-PROCESS-RECORD
               END-READ
           END-PERFORM
           CLOSE EMP-FILE
           MOVE WS-TOTAL-PAY TO WS-EDITED-TOTAL
           DISPLAY "PAYSUM: records=" WS-COUNT
                   " total=" WS-EDITED-TOTAL
           GOBACK.
       2000-PROCESS-RECORD.
           IF EMP-RATE IS NOT NUMERIC OR EMP-HOURS IS NOT NUMERIC
               DISPLAY "PAYSUM: bad record " EMP-ID
               MOVE 8 TO RETURN-CODE
               EXIT PARAGRAPH
           END-IF
           COMPUTE WS-PAY ROUNDED = EMP-RATE * EMP-HOURS
               ON SIZE ERROR
                   DISPLAY "PAYSUM: size error on " EMP-ID
                   MOVE 8 TO RETURN-CODE
                   EXIT PARAGRAPH
           END-COMPUTE
           MOVE EMP-ID   TO WS-D-ID
           MOVE EMP-NAME TO WS-D-NAME
           MOVE WS-PAY   TO WS-D-PAY
           DISPLAY WS-DETAIL
           ADD 1 TO WS-COUNT
           ADD WS-PAY TO WS-TOTAL-PAY
               ON SIZE ERROR
                   DISPLAY "PAYSUM: total overflow"
                   MOVE 8 TO RETURN-CODE
           END-ADD.
```

The test harness is a shell script, because there is no runner to install — the version in the next section is the one to copy.

### A called subprogram, and the copybook both sides share

```cobol
      *> CALCPAY.cbl — CALL "CALCPAY" USING WS-HOURS WS-PAY
       IDENTIFICATION DIVISION.
       PROGRAM-ID. CALCPAY.
       DATA DIVISION.
       LINKAGE SECTION.
       01  LK-HOURS   PIC S9(3)    COMP-3.
       01  LK-PAY     PIC S9(9)V99 COMP-3.
       PROCEDURE DIVISION USING LK-HOURS LK-PAY.
       0000-MAIN.
           COMPUTE LK-PAY ROUNDED = LK-HOURS * 25.50
               ON SIZE ERROR
                   MOVE ZERO TO LK-PAY
           END-COMPUTE
           GOBACK.
```

`LINKAGE SECTION` items occupy no storage — they are a *description* of the caller's memory, so a mismatch between the caller's picture and the callee's is not an error, it is a silent reinterpretation of bytes. That is why the copybook below exists and why both sides must `COPY` it rather than retype it.

```cobol
      *> EMPREC.cpy — one layout, one owner, one version.
       01  EMP-RECORD.
           05 EMP-ID        PIC X(8).
           05 EMP-NAME      PIC X(20).
           05 EMP-RATE      PIC 9(5)V99.
           05 EMP-HOURS     PIC 9(3).
```

Use it with `COPY "EMPREC".` and rename fields per program with `COPY "EMPREC" REPLACING ==EMP-== BY ==WS-==.` — the `==` delimiters are required because a bare text replacement would also rewrite `EMPLOYEE` inside a comment.

### CICS and DB2, in three lines each

```cobol
      *> CICS: read a record by key, check the response, abend on failure.
           EXEC CICS READ FILE('EMPMAST')
                     INTO(EMP-RECORD)
                     RIDFLD(EMP-ID)
                     RESP(WS-CICS-RESP)
           END-EXEC
           IF WS-CICS-RESP NOT = DFHRESP(NORMAL)
               EXEC CICS ABEND ABCODE('EMPF') END-EXEC
           END-IF

      *> DB2: one row into host variables, SQLCODE checked exhaustively.
           EXEC SQL
               SELECT EMP_NAME, EMP_RATE
                 INTO :EMP-NAME, :EMP-RATE
                 FROM EMPLOYEE
                WHERE EMP_ID = :EMP-ID
           END-EXEC
           EVALUATE SQLCODE
               WHEN 0      CONTINUE
               WHEN +100   MOVE 4 TO RETURN-CODE
               WHEN OTHER  DISPLAY 'SQL error ' SQLCODE
           END-EVALUATE
```

`SQLCODE` of `+100` is "no rows found", not an error — conflating it with a real failure is how a missing employee becomes a zero salary instead of a rejected transaction.

## Testing and CI

There is no runner, so the shape that works is: golden files, a diff, and an exit code.

```bash
#!/usr/bin/env bash
set -euo pipefail
cobc -x -free -Wall -Wextra -I copy src/PAYSUM.cbl -o bin/paysum
fail=0
for case in test/data/*.dat; do
  name=$(basename "$case" .dat)
  ./bin/paysum < "$case" > "/tmp/$name.out" 2>&1 || true
  diff -u "test/expected/$name.out" "/tmp/$name.out" || fail=1
done
exit $fail
```

Two properties make those tests worth having. The fixture must be exactly the `LRECL` the `FD` declares — generate it, never type it by hand, and include one record at the maximum length and one malformed record. And the exit code must be part of the assertion: a non-zero `RETURN-CODE` on the malformed-record case is a test, `diff` alone is not.

CI on Linux is straightforward; the difficulty is that most COBOL is tested on z/OS. Keep the program portable enough to compile under GnuCOBOL in CI (avoid vendor extensions, or isolate them behind a copybook), and let the mainframe test be the integration gate rather than the unit gate.

```yaml
name: ci
on: [push, pull_request]
jobs:
  build:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v4
      - run: sudo apt-get update && sudo apt-get install -y gnucobol
      - run: cobc --version
      - run: bash test/run.sh
```

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Working storage never initialised between calls | second and later calls accumulate: totals double, counters never reset | `INITIALIZE` at entry, or declare the group in `LOCAL-STORAGE` |
| `PERFORM ... THRU` running into the next paragraph | an extra report line, or a paragraph executed once per record instead of once | inline `PERFORM ... END-PERFORM`; drop `THRU` |
| Numeric `PIC` too small for the domain | high-order digits lost, no abend, plausible-looking wrong amount | size from the maximum value, handle `ON SIZE ERROR`, add a range check on input |
| `COMPUTE` without `ROUNDED` | totals short by a cent per record; reconciliation fails | `ROUNDED` wherever the business rule rounds |
| Copybook layout does not match the real file | every field after the mismatch is garbage; one amount appears in the name field | `COPY` one copybook from a shared library; verify against a hex dump of a real record |
| Fixed-format code in the wrong column | syntax error, or a literal silently truncated at column 72 | keep Area A/B strictly; put `>>SOURCE FORMAT FREE` at the top for new code |
| `COMP-3` field with a non-numeric byte | `S0C7` abend on the first `ADD`/`MOVE` of that record | validate with `IF field IS NUMERIC` before arithmetic; find the record that produced it |
| Subscript out of range on a table | `S0C4` protection exception, or a corrupted neighbour field | bound the index before the `OCCURS` lookup; enable runtime subscript checks |
| `STOP RUN` inside a subprogram | the caller and all pending units terminate | `GOBACK` |
| Nested `IF` with a period instead of `END-IF` | an `ELSE` binds to the wrong `IF`, so a branch runs when it should not | explicit `END-IF` on every `IF`, one period at the end of the paragraph |
| Negative amount moved into an unsigned picture | the sign is dropped silently and a refund becomes a charge | `PIC S9(...)` on every item that can be negative, and a range check after the `MOVE` |
| `STRING` without `ON OVERFLOW` | the receiving field is truncated mid-field with no diagnostic | `STRING ... WITH POINTER ... ON OVERFLOW` and check the pointer against the field length |

## Debugging

Attach with `cobc -x -g -debug` and `gdb ./bin/payroll`; `-debug` turns on runtime subscript and `PERFORM` checks so an out-of-range table access aborts with a message instead of corrupting storage. On z/OS, IBM Debug Tool attaches to the step (`DEBUG=-TEST` on the `EXEC` statement) and gives the same breakpoints, plus `EXHIBIT` of working storage.

A COBOL "stack trace" is usually a completion code, not a call chain. `S0C7` is the data exception: a numeric field contained a byte that is not a digit, almost always because the record was read with the wrong layout or a `COMP-3` field was truncated. `S0C4` is a protection exception: an address outside the program's storage, almost always a bad subscript or a `LINKAGE` item whose caller passed a shorter record. The offset in the dump points into the procedure division, so map it back through the compile listing to a statement number.

- `DISPLAY "PGM=PAYROLL PARA=2000-PROCESS REC=" WS-COUNT` at paragraph boundaries. It is the traditional instrument and remains the fastest way to find where a batch run diverges.
- `COB_SET_TRACE=1 ./bin/payroll` prints paragraph entry and exit with source lines, which locates a runaway `PERFORM` loop without editing the source.
- `cobc -C` writes the generated C; reading it shows what the compiler did with `PIC` arithmetic, `MOVE` alignment and the actual field offsets.
- `gdb`: `break PAYROLL.cbl:412`, `print ws-total`, `print *ws-rec`, `next`. Structures print as structs because the generated C has matching members.
- Check `RETURN-CODE` and `FILE STATUS` before believing any output: `echo $?` after the run, and log the status of every `OPEN`/`CLOSE`.
- Dump the first record of each file with `od -c` or `hexdump -C` and compare byte positions against the copybook — this settles layout arguments in one minute.
- On z/OS, read the `SYSUDUMP`/`CEEDUMP` for the failing statement and the contents of working storage at abend; `CEE3DMP` produces the same on demand.
- Bisect the input: run on the first half of the file. If it succeeds, the bad record is in the second half — then binary search for the record number that abends.

Three tells: a total of exactly zero with a clean return code means the file was never opened or the loop never ran — `FILE STATUS` ignored; every amount off by a factor of ten or a hundred is a `V` position or a `COMP-3`-versus-`DISPLAY` mismatch; an abend on the same record number every run is one malformed input record, and the `S0C7`/`S0C4` name tells you which class.

A session for the defect that has no exception at all — a total that is wrong by a small amount. The program ends with `RETURN-CODE 0`, the report looks plausible, and only reconciliation notices.

```bash
$ cobc -x -free -g -debug -I copy src/PAYSUM.cbl -o bin/paysum
$ COB_SET_TRACE=1 ./bin/paysum < test/data/one_bad.dat 2>&1 | head -40
Source trace mode
Line: 41 Statement: OPEN
...
Line: 63 Statement: COMPUTE
Line: 64 Statement: MOVE
Line: 67 Statement: DISPLAY
```

The trace says which paragraphs ran and in what order; it does not say what the values were. Add one `DISPLAY` at the boundary rather than ten in the middle:

```cobol
           DISPLAY "REC=" EMP-ID " RATE=" EMP-RATE " HRS=" EMP-HOURS
                   " PAY=" WS-PAY " TOTAL=" WS-TOTAL-PAY
```

That one line usually ends the investigation, because the wrong field is visible immediately: `RATE=0125000` where you expected `01250.00` is a copybook with the `V` in the wrong position, and `HRS=004` where you expected `040` is a `PIC 9(3)` field read from a record that is two bytes short.

For a hang or an abend, `gdb ./bin/paysum` with a breakpoint on the paragraph's generated C function works because `-g` puts the COBOL source in the line table: `break PAYSUM.cbl:63`, then `print ws_total_pay` (the generated names are lowercased and hyphen-free). For a corrupt record, stop guessing about the layout and look at the bytes:

```bash
$ head -c 133 test/data/one_bad.dat | od -c | head -8
0000000   0   0   0   0   0   0   0   1   A   D   A       L   O   V
```

Then count the positions against the copybook with a ruler, literally: byte 9 is where `EMP-NAME` starts if `EMP-ID` is `PIC X(8)`, and if the name starts at byte 10 in the file, the copybook is wrong or the file has a one-byte prefix.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `S0C7` / `CEE3207S ... data exception` | a numeric field held a non-digit byte during decimal arithmetic | find the record; validate with `IS NUMERIC`; check the copybook against the file layout |
| `S0C4` / `CEE3204S ... protection exception` | an address outside program storage — bad subscript or a `LINKAGE` mismatch | bound the index; check the caller's record length against the callee's copybook |
| `S0CB` | decimal divide exception: division by zero with no `ON SIZE ERROR` | test the divisor before dividing; handle `ON SIZE ERROR` |
| `IGZ0035S` attempt to use a file that was not open | `READ`/`WRITE` before a successful `OPEN`, usually because `OPEN` failed and the status was ignored | test `FILE STATUS` after `OPEN` and branch to an error paragraph |
| `IEC141I 013-...` | JCL data set not found: the DD name or DSN is wrong, or the file was never created | compare the `SELECT ... ASSIGN TO` name with the `DD` name in the JCL |
| `cobc: error: 'WS-TOTAL' is not defined` | the item is not declared, or is declared after the paragraph that uses it, or the copybook was not found | check the `COPY` path (`-I`/`COBCPY`) and the declaration order |
| `S322` | the step exceeded its time limit, usually an infinite `PERFORM UNTIL` | check the loop's terminating condition; raise `TIME=` only after understanding why |
| `libcob: error: module not found` | the `CALL` target was compiled with `-x` instead of `-m`, or is not on `COB_LIBRARY_PATH` | build the callee with `-m`, and set `COB_LIBRARY_PATH=bin` |
| `cobc: error: syntax error, unexpected ...` at a line that looks correct | almost always a missing period at the end of the previous sentence | look one paragraph up; a paragraph is not finished until the period |
| `S013` | an `OPEN` failed: a missing `DD`, a data set that does not exist, or a `DCB` that does not match the file | check the `SELECT ... ASSIGN TO` name against the JCL `DD` name, then the record format and length |
| `libcob: error: PROGRAM-ID 'CALCINT' not found` | the `CALL` target is not on `COB_LIBRARY_PATH`, or was built with `-x` instead of `-m` | build with `-m`, and export `COB_LIBRARY_PATH=bin` |

## Decimal arithmetic in depth

The arithmetic model is the reason COBOL still runs ledgers, and it is also the source of the cent-level errors that fail reconciliation a month later. Every operation is defined on decimal values with a fixed scale, computed exactly in an intermediate result, and then stored into the receiver's picture — and the store is where precision is lost.

| `USAGE` | Declaration for `S9(7)V99` | Bytes | What the storage actually is |
|---|---|---|---|
| `DISPLAY` (default) | `PIC S9(7)V99` | 10 | one byte per digit, sign overpunched into the last digit; `V` occupies nothing |
| `COMP-3` | `PIC S9(7)V99 COMP-3` | 5 | packed decimal, two digits per byte, sign in the low nibble: `ceil((7+2+1)/2)` |
| `COMP` / `COMP-4` | `PIC S9(7)V99 COMP` | 4 | binary integer scaled by 100; the scale is a promise, not a property of the bytes |
| `COMP-5` | `PIC S9(7)V99 COMP-5` | 4 | native binary with the full range of the hardware type; no truncation to the `PIC` digits |
| `COMP-1` | `COMP-1` (no `PIC`) | 4 | single-precision binary floating point |
| `COMP-2` | `COMP-2` (no `PIC`) | 8 | double-precision binary floating point |
| `COMP-X` | `PIC 9(9) COMP-X` | 4 | unsigned binary, no sign, no scale |

The formula worth memorising: packed decimal needs `ceil((digits + 1) / 2)` bytes, where the `+1` is the sign nibble. `S9(5)V99 COMP-3` is `ceil(8/2) = 4` bytes; `S9(7)V99 COMP-3` is 5.

Two rules explain almost every rounding defect. **Excess low-order digits are truncated toward zero on the store, and that is not a size error** — `ON SIZE ERROR` fires only when high-order digits would be lost, so an amount that silently loses its cents runs to completion with `RETURN-CODE 0`. **`ROUNDED` rounds half away from zero**, which is the standard's rule and is what an accountant expects; the 2002 standard's `ROUNDED MODE IS` clause lets you choose `NEAREST-EVEN`, `TOWARD-GREATER` or `PROHIBITED`, and GnuCOBOL implements it, but the default is the one in every existing program.

```cobol
       IDENTIFICATION DIVISION.
       PROGRAM-ID. ROUNDING.
      *> cobc -x -free ROUNDING.cbl -o rounding
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-PRINCIPAL   PIC S9(9)V99    COMP-3 VALUE 100000.00.
       01  WS-RATE        PIC S9(3)V9(6)   COMP-3 VALUE 0.072500.
       01  WS-TRUNC       PIC S9(9)V99    COMP-3.
       01  WS-ROUND       PIC S9(9)V99    COMP-3.
       01  WS-DRIFT       PIC S9(9)V99    COMP-3 VALUE ZERO.
       01  WS-I           PIC 9(3)        COMP-3.
       01  WS-OUT         PIC -(9)9.99.
       PROCEDURE DIVISION.
       0000-MAIN.
           COMPUTE WS-TRUNC = WS-PRINCIPAL * WS-RATE / 12
           COMPUTE WS-ROUND ROUNDED = WS-PRINCIPAL * WS-RATE / 12
           MOVE WS-TRUNC TO WS-OUT
           DISPLAY "truncated: " WS-OUT
           MOVE WS-ROUND TO WS-OUT
           DISPLAY "rounded:   " WS-OUT
      *>     monthly postings, truncated, accumulate the drift
           PERFORM VARYING WS-I FROM 1 BY 1 UNTIL WS-I > 12
               COMPUTE WS-TRUNC = WS-PRINCIPAL * WS-RATE / 12
               ADD WS-TRUNC TO WS-DRIFT
           END-PERFORM
           MOVE WS-DRIFT TO WS-OUT
           DISPLAY "12 x truncated = " WS-OUT
      *>     the same twelve postings, rounded before they are added
           MOVE ZERO TO WS-DRIFT
           PERFORM VARYING WS-I FROM 1 BY 1 UNTIL WS-I > 12
               COMPUTE WS-ROUND ROUNDED = WS-PRINCIPAL * WS-RATE / 12
               ADD WS-ROUND TO WS-DRIFT
           END-PERFORM
           MOVE WS-DRIFT TO WS-OUT
           DISPLAY "12 x rounded   = " WS-OUT
           GOBACK.
```

The output is the whole argument in four lines: `604.16` truncated against `604.17` rounded, and twelve truncated postings totalling `7249.92` against `7250.04` for the rounded one — twelve cents a year per account, which on a million accounts is a reconciliation break somebody spends a week on.

Three more facts about the model. **Intermediate precision is not the receiver's precision**: `WS-PRINCIPAL * WS-RATE / 12` is evaluated with enough digits to hold the product before the final store, so writing it as `COMPUTE A = B * C` and `COMPUTE A = B * C / 12` gives different results — the first rounds to `A`'s picture, the second does not. **A binary `COMP` item with a `V` is a scaled integer**, so `COMP` arithmetic is exact until it is stored into a picture with fewer digits, and `COMP-5` is the dangerous one because it takes the full machine range and therefore never triggers the size error you were relying on. **Division has its own statement** for a reason: `DIVIDE A BY B GIVING Q REMAINDER R` gives the quotient and remainder explicitly, and `COMPUTE R = FUNCTION MOD(A, B)` is the modern spelling.

## Performance

Cost in COBOL is dominated by I/O, then by CPU per record. A sequential job reading a large file with an undersized block size spends most of its time waiting on the channel, and no amount of paragraph restructuring changes that. Measure first: on z/OS read the step's CPU and EXCP counts from the job log and SMF type 30 records; locally use `perf record` or wrap paragraph boundaries with `DISPLAY` of `FUNCTION CURRENT-DATE`. Count records processed per CPU second, not total elapsed time.

1. **Fix the I/O: block size and buffer counts.** `BLOCK CONTAINS 0 RECORDS` (system-chosen) or a large explicit block, plus more buffers, cuts EXCPs by an order of magnitude. This is nearly always the first real win.
2. **Replace linear `SEARCH` with `SEARCH ALL` on a sorted table**, or move the lookup to a keyed VSAM file or a DB2 table. A linear search inside a per-record loop is O(records × table) and shows up as pure CPU.
3. **Stop re-`INITIALIZE`ing large groups per record.** Clear only the fields that actually carry over; `INITIALIZE` on a 2000-byte group runs once per record.
4. **Prefer `COMP`/`COMP-3` to `DISPLAY` for arithmetic-heavy fields.** Display numerics are converted on every operation; packed decimal is not.
5. **Avoid `STRING`/`UNSTRING` and reference modification in the innermost loop.** They are among the slowest verbs in the runtime; build the key once and reuse it.

The waste of time: **shaving `PIC` widths to save storage.** Packing a `PIC 9(7)` down to `PIC 9(6)` saves a byte on DASD that costs nothing, while risking a silent truncation that costs a reconciliation. If a job is slow, the record count and the block size are the levers, not the field widths.

Two numbers decide the diagnosis before any code changes. **EXCPs per thousand records** tells you whether the job is I/O bound: if the block size is small, EXCPs scale with records and the CPU time is a rounding error next to the channel time. **CPU seconds per thousand records** tells you whether the procedure division is the problem: a stable, high number that does not move when you increase the block size means the loop itself is expensive, usually a linear `SEARCH`, a `STRING` in the innermost paragraph, or `DISPLAY` writing to `SYSOUT` once per record.

`DISPLAY` is the one that surprises people. Writing a line to `SYSOUT` per record turns a 40-second job into a 40-minute one, because each `DISPLAY` is a formatted write to a spool data set. Gate the detail lines behind a `WS-DEBUG-FLAG` set from `PARM`, and never leave an unconditional `DISPLAY` inside a per-record paragraph.

## Security

- **Silent numeric truncation in a money calculation.** An undersized `PIC` drops high-order digits with no error and the batch reports success. Fix: size from the domain maximum, handle `ON SIZE ERROR` on every arithmetic statement, and assert a range on the result.
- **Copybook drift between programs.** One program reads the amount from offset 40, another writes it at 42; money is posted to the wrong account. Fix: one copybook per record in a shared, versioned library, copied by `COPY` — never retyped — and a layout checksum in the record header.
- **Ignored `FILE STATUS` leading to a re-run on stale data.** A missing or empty input file is processed as zero records, and the downstream step runs on yesterday's output. Fix: test the status after `OPEN`, fail with a non-zero `RETURN-CODE`, and require a control-total check.
- **`CALL ... BY REFERENCE` with a mismatched `LINKAGE SECTION`.** The callee writes past the caller's record and corrupts adjacent storage. Fix: pass `BY CONTENT` for read-only parameters, keep the copybook identical on both sides, and pass a length prefix for variable records.
- **Unbounded subscripts on `OCCURS` tables.** `S0C4`, or a silent overwrite of the field declared after the table. Fix: range-check every index before use, enable runtime subscript checking in test, and size the table from the data.
- **Rounding that disagrees with the ledger.** `COMPUTE` truncation on one side and `ROUNDED` on the other makes interest and tax totals fail reconciliation — a compliance finding, not just a bug. Fix: one documented rounding rule, implemented in a single copybook-level paragraph used everywhere.

## Interop and FFI

GnuCOBOL is designed for this: it compiles COBOL to C and links against `libcob`, so a COBOL program is a C object with an entry point.

```cobol
      *> Call a C function. Arguments are pointers unless you say BY VALUE.
           CALL "strlen" USING BY VALUE WS-CSTRING
                RETURNING WS-LEN
           END-CALL

      *> Call a COBOL-ABI C function with reference semantics.
           CALL "compute_tax" USING WS-AMOUNT WS-RATE
                RETURNING WS-RC
           END-CALL
```

`USING BY REFERENCE` (the default) passes an address, so the C side must take a pointer and must not assume NUL termination — COBOL strings are space-padded fixed-width, and a `PIC X(20)` holding `"ada"` is `"ada"` followed by seventeen spaces. Use `BY VALUE` for scalars and `BY CONTENT` when the callee must not modify the caller's copy.

From the C side, calling a GnuCOBOL module means linking against `libcob`, calling `cob_init(argc, argv)` once before anything else, and then `cob_call("PAYSUM", 0, NULL)` by `PROGRAM-ID`. Get the order wrong and the first COBOL statement dereferences an uninitialised runtime.

The standard COBOL call interface also exposes system services you would otherwise reimplement: `CBL_GET_CURRENT_DATE`, `CBL_AND`/`CBL_OR`, and the `CBL_` file routines. On z/OS the equivalents are LE services and `EXEC CICS`/`EXEC SQL` rather than C calls, and the interop boundary is usually a queue or a DB2 table rather than a function call.

## Batch, JCL and operations

In production a COBOL program is not a process you start, it is a step in a job that a scheduler submitted, and the JCL around it is as much part of the artefact as the source. The step's return code is the interface to everything downstream: the next step's `COND`, the scheduler's alerting, the operator's run book, and the audit trail.

| Return code | Meaning | What the next step should do |
|---|---|---|
| 0 | success | run |
| 4 | warning, output usable | run, but the scheduler should raise a low-severity ticket |
| 8 | error, output suspect | do not feed downstream; do not update the ledger |
| 12 | severe error, step failed | stop the job |
| 16 | terminal error | stop the job and page somebody |
| `S0C7`/`S0C4`/`S322` | abend, not a return code | the step did not complete; the restart point matters |

A job with the pieces that matter — a generation data group for output, a condition on the downstream step, and a sort that only runs if the load worked:

```jcl
//PAYRUN  JOB (ACCT,BILL),'PAYROLL MONTHLY',CLASS=A,MSGCLASS=X,
//             NOTIFY=&SYSUID,REGION=0M
//*
//STEP010 EXEC PGM=PAYSUM,PARM='2026-12'
//STEPLIB DD DSN=PROD.LOADLIB,DISP=SHR
//EMPFILE DD DSN=PROD.EMP.MASTER(0),DISP=SHR
//OUTFILE DD DSN=PROD.PAY.REGISTER(+1),DISP=(NEW,CATLG,DELETE),
//            SPACE=(CYL,(50,10),RLSE),
//            DCB=(RECFM=FB,LRECL=133,BLKSIZE=0)
//*
//STEP020 EXEC PGM=SORT,COND=(4,LT,STEP010)
//SORTIN  DD DSN=PROD.PAY.REGISTER(0),DISP=SHR
//SORTOUT DD DSN=PROD.PAY.SORTED(+1),DISP=(NEW,CATLG,DELETE),
//            SPACE=(CYL,(50,10),RLSE)
//SYSIN   DD *
  SORT FIELDS=(1,8,CH,A)
/*
```

`COND=(4,LT,STEP010)` means "skip this step if STEP010's return code was less than 4", so a warning still runs the sort and an error does not. The older form `COND=(0,NE)` at step level is the same test written less legibly, and `COND=ONLY` runs a step only after a failure — that is the shape of a notification or cleanup step.

`DISP=(NEW,CATLG,DELETE)` is the detail that saves a rerun: on normal end the data set is catalogued, on an abend it is deleted, so a rerun does not find a half-written file and a `(+1)` generation is not consumed by garbage.

Three operational facts that decide whether the batch is maintainable:

- **Control totals belong in the program, not in a spreadsheet.** Count the records read, count the records written, sum the amounts, and compare against a total carried in the input trailer or against the previous run. A mismatch sets `RETURN-CODE 8` and prints both numbers. Without this, a truncated input file produces a clean, small, wrong payroll.
- **A job must be restartable or idempotent.** Either the whole step can run again with the same result (write to a new GDG generation, never append to an existing one), or it checkpoints — `CALL "CBL_CHECK_FILE_EXIST"`-style guards, a restart record with the last processed key, `RESTART=` on the `EXEC` statement for the scheduler's benefit. A step that appends on every run is a step that doubles the ledger when the operator reruns it after an 8.
- **Sort order is not what you think.** `SORT FIELDS=(1,8,CH,A)` on a mainframe compares EBCDIC bytes; the same file moved to a Linux box and sorted with `sort` compares ASCII, and the two orders differ for letters, digits versus letters, and every special character. Any job that relies on the sort order for matching must either sort on the platform that consumes it or normalise the keys.

## Where it hurts at scale

- **Copybooks are the API and they have no versioning.** Two hundred programs share `EMPREC`, and a field added in the middle shifts every subsequent offset in every program that did not recompile. Mitigation is discipline plus tooling: append new fields at the end, keep a layout hash in the record header, and recompile the world on every copybook change rather than trusting incremental builds.
- **The procedure division has no scoping.** Paragraph names are global within the program, `PERFORM` can reach any of them, and there is no module boundary inside a 5000-line program. The only defence is small programs and `CALL` between them.
- **Testing is golden-file testing.** There is no assertion library in the language and no fixture framework, so coverage is whatever the fixture set happens to include. The fixtures become the specification, which is fine until nobody updates them.
- **There is no unit of reuse below `CALL`.** A copybook shares data, not behaviour, so the same validation is written into nine programs and diverges in three of them. The only honest fixes are a called subprogram with a copybook interface, or a code generator — and a code generator is what most shops end up with, checked in, versioned and reviewed like source.

## Modernisation and migration

Sooner or later somebody asks what it would cost to move the COBOL off the mainframe, and the honest answer starts with which of four things they actually mean: rehost (same code, different machine), refactor (same behaviour, new structure), rewrite (new code), or replace (new product). Only the first is a infrastructure project; the other three are business projects with an infrastructure component.

| Approach | What changes | Where it goes wrong |
|---|---|---|
| Rehost — GnuCOBOL on Linux, Micro Focus/Rocket Enterprise Server, LzLabs, TmaxSoft OpenFrame, cloud mainframe-emulation services | the machine and the scheduler; source stays COBOL | EBCDIC collation, JCL semantics, CICS transactionality and VSAM performance characteristics are all subtly different |
| Refactor — extract business rules into services, keep COBOL for I/O | the boundary; COBOL calls out and is called | the extracted rules and the COBOL drift because there is no single test oracle |
| Rewrite — new Java or Go service per function | everything | the edge cases in 40 years of accumulated `IF`s are the specification, and nobody wrote them down |
| Replace — buy a package | the product | data migration and the reporting that grew around the old files |

The mechanics that actually decide the outcome:

- **Copybooks do not map to JSON.** `REDEFINES`, `OCCURS DEPENDING ON`, `COMP-3`, level-88 names and implied decimal points have no direct equivalent. Generate the mapping from the copybook with a tool rather than by hand, version the generated schema alongside the copybook, and convert packed decimal to a *string* with an explicit scale, not to a float — a `PIC S9(7)V99` read as a JSON number loses the trailing zero and the type.
- **EBCDIC and ASCII sort differently.** Every key comparison, every `SORT`, every indexed read whose order the program depends on changes meaning across the boundary. Test with data that has letters, digits and punctuation in the same field, not just numeric keys.
- **Run both systems in parallel and diff the output, byte for byte, for several cycles.** Golden-file comparison is the only regression test that covers behaviour nobody documented. Compare control totals as well as records: the totals catch the case where both systems are wrong in the same way.
- **Keep the transaction boundary on the mainframe while anything is dual-running.** A CICS transaction that becomes a REST call plus a DB2 update loses its unit of work unless the service owns the same commit scope.
- **The scheduler is the integration point nobody budgets for.** Jobs that ran in dependency order through JCL now run through Airflow, Control-M or a cloud scheduler; the `COND` semantics, the restart points and the generation data sets all have to be re-expressed, and a missed dependency shows up as an intermittent wrong total rather than as a failed job.

## Style and conventions

Most COBOL you will meet is 30 years old and was formatted for a terminal 80 columns wide, so the conventions are about making a 3000-line procedure division navigable rather than about elegance. Where a shop has a standard, follow it exactly; where it does not, these are the ones that survive review.

| Element | Convention | Example |
|---|---|---|
| Paragraph name | a number and a verb phrase, in steps of 100 so inserts fit | `2000-PROCESS-RECORD`, `2100-CHECK-LIMITS` |
| Section name | number and a noun, ending `-SECTION` | `3000-REPORT-SECTION` |
| Working storage | `WS-` prefix, group before its members | `WS-TOTAL-PAY`, `WS-TOTAL` |
| Linkage | `LK-` prefix | `LK-HOURS` |
| File record area | the copybook's own prefix, no `WS-` | `EMP-RECORD`, `EMP-ID` |
| File status | the file name plus `-STATUS`, always `PIC X(2)` | `WS-EMP-STATUS` |
| Switch or flag | `-FLAG` with an 88-level for the test | `WS-EOF-FLAG`, `88 WS-EOF VALUE "Y"` |

Formatting rules that are load-bearing rather than decorative. **Division headers, section headers, paragraph names and level-01 items start in Area A (columns 8–11); every other statement and every level-02-and-deeper item starts in Area B (12–72).** Code outside those areas is a syntax error at best and a silently truncated line at column 72 at worst — the classic defect is a long `DISPLAY` whose literal is cut mid-word in production but not in the test, because the test line happened to be shorter. **Terminate every sentence with a period**, and put the period only where the sentence ends: a period after `END-IF` closes the paragraph, which is not the same as closing the `IF`. **Use the explicit scope terminators** — `END-IF`, `END-PERFORM`, `END-EVALUATE`, `END-READ`, `END-COMPUTE` — because the period form is how a nested `IF` acquires a dangling `ELSE`.

```cobol
      *> The shape a reviewed paragraph has: one entry, one exit, no GO TO,
      *> explicit terminators, and every failure sets RETURN-CODE.
       2000-PROCESS-RECORD.
           IF EMP-ID = SPACES OR EMP-ID = LOW-VALUES
               DISPLAY "PAYSUM: blank id at record " WS-COUNT
               MOVE 8 TO RETURN-CODE
           ELSE
               EVALUATE TRUE
                   WHEN EMP-HOURS > WS-MAX-HOURS
                       PERFORM 2100-FLAG-OVERTIME
                   WHEN EMP-HOURS = ZERO
                       CONTINUE
                   WHEN OTHER
                       PERFORM 2200-ACCUMULATE
               END-EVALUATE
           END-IF
           .
```

## Review checklist

1. Every numeric `PIC` is sized from the documented domain maximum, and every arithmetic verb handles `ON SIZE ERROR`.
2. `ROUNDED` appears wherever the business rule rounds, and the rounding direction matches the ledger.
3. `FILE STATUS` is declared for every file and tested after every `OPEN`, `READ`, `WRITE`, `CLOSE`.
4. No `PERFORM ... THRU` in new or touched code; inline `PERFORM ... END-PERFORM` with explicit terminators.
5. Working storage is initialised per invocation (or declared `LOCAL-STORAGE`), and `VALUE` clauses are not relied on across calls.
6. No new `GO TO`; existing ones are single forward exits, and nothing branches into the middle of a paragraph.
7. Record layouts come from a `COPY`d copybook shared with the writer of the file — not retyped.
8. Fixed-format code sits in columns 8–72 with valid indicators; no line can be truncated at 72.
9. Every table index is bounded before the `OCCURS` reference, and every `SEARCH` has an `AT END` action.
10. `RETURN-CODE` is set non-zero on every failure path, and the program does not `STOP RUN` from a subprogram.
11. Comparisons pair numeric with numeric and alphanumeric with alphanumeric, with matching `USAGE`, and the change was tested against a file at the real record length and volume, including the maximum-length record and one malformed record.
12. Every copybook used by the program is the one the writer of the file uses, is versioned, and has been checked against a hex dump of a real record rather than against a document.
13. Every division, section and paragraph is reachable, and no paragraph falls through into the next one; every `PERFORM` has an explicit `END-PERFORM` or a `THRU` range that is exactly one paragraph.
14. The program is restartable: a second run of the same step produces the same output, or it checkpoints, and it never appends to a file it wrote on the previous run.

## Primary sources and version checks

These are primary documentation and release entry points, not a claim that every statement above is current for every release or every dialect. Before relying on a version-sensitive command, compiler flag, runtime guarantee or security behaviour, check the exact compiler and standard level used by the target project and record the version and date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [GnuCOBOL — GNU Project (current release and features)](https://gnucobol.sourceforge.io/)
- [GnuCOBOL release files](https://sourceforge.net/projects/gnucobol/files/)
- [GnuCOBOL project page at GNU](https://www.gnu.org/software/gnucobol/)
- [IBM Enterprise COBOL for z/OS documentation](https://www.ibm.com/docs/en/cobol-zos)
- [IBM CICS Transaction Server for z/OS documentation](https://www.ibm.com/docs/en/cics-ts)
