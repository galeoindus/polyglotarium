# COBOL

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative, procedural, paragraph-based; no static types — `PIC` clauses declare exact storage and decimal scale |
| Runtime or VM | None — native code plus a COBOL runtime library (libcob for GnuCOBOL, LE on z/OS) for I/O, `CALL` and arithmetic |
| Package and build tool | No package manager. `cobc` + Makefile locally; JCL + ISPF/Endevor/Changeman on z/OS |
| Test runner | None built in. MFUnit (Micro Focus), `cobol-unit-test`, or a shell harness diffing output against expected |
| Linter | `cobc -Wall -Wextra`; the compiler listing and `-std=` conformance check on z/OS |
| Formatter | None standard; `cobc -free` to move to free format, then editor re-indent |
| Debugger | `gdb` on GnuCOBOL; IBM Debug Tool / z/OS Debugger on the mainframe |
| Profiler | `perf` on GnuCOBOL; IBM Performance Analyzer or Strobe, SMF/RMF records on z/OS |

## Snapshot

COBOL's type system is not a type system in the modern sense: every data item is declared as a picture (`PIC S9(7)V99 COMP-3`) that fixes its storage format, width and implied decimal position, and the compiler checks almost nothing about whether two items are compatible. Arithmetic is decimal and exact by default — no binary floating point in the money path — which is precisely why the language still runs the world's banking and insurance cores. Memory is a static working-storage area plus per-file record areas; there is no heap and no garbage collector, so an item holds its value from the previous call unless you clear it. Concurrency is either one program per transaction (batch, CICS) or the mainframe's own address-space model; there is no in-language threading. It is compiled by `cobc` (GnuCOBOL) or IBM Enterprise COBOL into native code and driven either from a shell or from JCL. Today it processes the majority of core banking transactions, insurance policy admin, government tax and benefits systems, and airline and rail reservation back-ends.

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

The classic mistake is retyping a record layout in each program instead of `COPY`ing one copybook: the layouts drift, a field shifts by two bytes, and every amount in the file is read from the wrong offset. The second is test data that does not match the declared `RECORD CONTAINS n CHARACTERS` — a short record silently pads or truncates and the test passes on data production will never produce. The third is putting a `SELECT`/`FD`/`FILE STATUS` block inline in one program and duplicating it, so the DD name in JCL only matches one of them.

## Toolchain

```bash
# create: no scaffold tool — a directory, a copybook dir, and a Makefile
mkdir -p src copy jcl test/data test/expected bin
cobc --version

# build an executable (free format; drop -free for fixed-format columns 8-72)
cobc -x -free -Wall -Wextra -I copy src/PAYROLL.cbl -o bin/payroll

# build a called subprogram as a loadable module (CALL 'CALCINT')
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

On z/OS the same build is a JCL job, and the JCL is part of the artefact:

```jcl
//PAYRUN  JOB (ACCT),'PAYROLL RUN',CLASS=A,MSGCLASS=X
//STEP1   EXEC PGM=PAYROLL
//STEPLIB DD DSN=PROD.LOADLIB,DISP=SHR
//INFILE  DD DSN=PROD.PAYROLL.INPUT,DISP=SHR
//OUTFILE DD DSN=PROD.PAYROLL.OUTPUT,DISP=(NEW,CATLG,DELETE),
//            SPACE=(CYL,(10,5),RLSE)
```

## Idioms that matter

- **Size every numeric `PIC` from the domain, and handle `ON SIZE ERROR`.** Arithmetic that overflows a `PIC` truncates the high-order digits without any diagnostic; a salary silently becomes a smaller salary and the job ends with `RETURN-CODE 0`.
- **Use `COMPUTE ... ROUNDED` where the business rule rounds.** Without `ROUNDED`, excess decimal places are truncated toward zero, so every rounding decision goes the same direction and the ledger drifts by cents per transaction.
- **Declare `FILE STATUS` and test it after every I/O verb.** An ignored status of `35` (file not found) leaves the record area empty, the loop runs zero times, and the run reports a total of zero as success.
- **Use inline `PERFORM ... END-PERFORM`, never `PERFORM para-a THRU para-b`.** `THRU` executes every paragraph in the range, including the one somebody inserted last quarter that now runs once per record.
- **`EVALUATE` instead of nested `IF`, and no `GO TO` in new code.** Both make the control flow read top to bottom, which is the only defence against a 3000-line procedure division.
- **Name conditions with level-88 items.** `IF WS-EOF` is checked by the compiler against its `VALUE`; `IF WS-EOF-FLAG = "Y"` is a string comparison that a typo turns into a permanently false test.
- **Keep `PROGRAM-ID`, division and section headers and paragraph names in Area A (columns 8–11); statements in Area B (12–72).** Fixed-format code outside those columns is either a syntax error or silently truncated at column 72.
- **`GOBACK`, not `STOP RUN`, inside a subprogram.** `STOP RUN` terminates the entire run unit, taking the caller and every other pending unit with it.
- **`INITIALIZE` working storage at the top of a subprogram, or declare it `LOCAL-STORAGE`.** `VALUE` clauses apply once at program load; on the second `CALL` the items hold whatever the first call left.
- **Store money as `PIC S9(n)V99 COMP-3`, never `COMP-1`/`COMP-2`.** Packed decimal is exact and is what every downstream copybook, file and report expects; binary floating point reintroduces the rounding error COBOL exists to avoid.
- **Compare like with like.** A comparison between a numeric item and an alphanumeric one is performed as an alphanumeric comparison, so `9` sorts after `10` and a range test silently accepts the wrong records.
- **Set `RETURN-CODE` to a non-zero value on every failure path.** JCL, the scheduler and the on-call operator only see the step's return code; a program that writes an error message and ends normally is a failure nobody notices.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Working storage never initialised between calls | second and later calls accumulate: totals double, counters never reset | `INITIALIZE` at entry, or declare the group in `LOCAL-STORAGE` |
| `PERFORM ... THRU` running into the next paragraph | an extra report line, or a paragraph executed once per record instead of once | inline `PERFORM ... END-PERFORM`; drop `THRU` |
| `FILE STATUS` declared but never tested | empty report with a zero total and a successful return code | test `'00'` after `OPEN`/`READ`/`WRITE`/`CLOSE`, and branch on `'10'` for end-of-file |
| Numeric `PIC` too small for the domain | high-order digits lost, no abend, plausible-looking wrong amount | size from the maximum value, handle `ON SIZE ERROR`, add a range check on input |
| `MOVE` between items of different `PIC` scale | value off by a power of ten | make both sides the same `PIC S9(n)V99`, or `COMPUTE` with `ROUNDED` |
| `COMPUTE` without `ROUNDED` | totals short by a cent per record; reconciliation fails | `ROUNDED` wherever the business rule rounds |
| `V` treated as a stored decimal point | the field is read as an integer, off by 100 | `V` is an implied position and occupies no storage — check the copybook, not the `MOVE` |
| Copybook layout does not match the real file | every field after the mismatch is garbage; one amount appears in the name field | `COPY` one copybook from a shared library; verify against a hex dump of a real record |
| Fixed-format code in the wrong column | syntax error, or a literal silently truncated at column 72 | keep Area A/B strictly; put `>>SOURCE FORMAT FREE` at the top for new code |
| `COMP-3` field with a non-numeric byte | `S0C7` abend on the first `ADD`/`MOVE` of that record | validate with `IF field IS NUMERIC` before arithmetic; find the record that produced it |
| Subscript out of range on a table | `S0C4` protection exception, or a corrupted neighbour field | bound the index before `OCCURS` lookup; enable runtime subscript checks |
| Table search by linear `SEARCH` on a large table | CPU time grows with records × table size | sort the table and use `SEARCH ALL` (binary), or move the table to a keyed file or DB2 |
| Missing `INVALID KEY` / `AT END` handling | the previous record is processed twice, or a write is silently lost | always supply `INVALID KEY`/`NOT INVALID KEY` and `AT END`/`NOT AT END` |
| `STRING`/`UNSTRING` without `ON OVERFLOW` | truncated name or key, no diagnostic | handle `ON OVERFLOW`, or use `WITH POINTER` and check the pointer |
| Recursive call without `RECURSIVE`/`LOCAL-STORAGE` | each level overwrites the previous level's data | declare `RECURSIVE` and put per-level data in `LOCAL-STORAGE` |
| Alphanumeric vs numeric comparison | range tests accept or reject the wrong records; `9` sorts after `10` | compare numeric to numeric with matching `USAGE` |
| `GO TO` into the middle of a paragraph | skipped initialisation, unpredictable flow after an edit | restructure with `PERFORM`; `GO TO` only for a single forward exit in legacy code |
| `STOP RUN` inside a subprogram | the caller and all pending units terminate | `GOBACK` |

## Debugging

Attach with `cobc -x -g -debug` and `gdb ./bin/payroll`; `-debug` turns on runtime subscript and `PERFORM` checks so an out-of-range table access aborts with a message instead of corrupting storage. On z/OS, IBM Debug Tool attaches to the step (`DEBUG=-TEST` on the `EXEC` statement) and gives you the same breakpoints, plus `EXHIBIT` of working storage.

A COBOL "stack trace" is usually a completion code, not a call chain. `S0C7` means the data exception: a numeric field contained a byte that is not a digit, almost always because the record was read with the wrong layout or a `COMP-3` field was truncated. `S0C4` means a protection exception: an address outside the program's storage, almost always a bad subscript or a `LINKAGE` item whose caller passed a shorter record. The offset in the dump points into the procedure division, so map it back through the compile listing to a statement number.

- `DISPLAY "PGM=PAYROLL PARA=2000-PROCESS REC=" WS-REC-COUNT` at paragraph boundaries. It is the traditional instrument and remains the fastest way to find where a batch run diverges.
- `COB_SET_TRACE=1 ./bin/payroll` prints paragraph entry and exit with source lines, which locates a runaway `PERFORM` loop without editing the source.
- `cobc -C` writes the generated C; reading it shows what the compiler did with `PIC` arithmetic, `MOVE` alignment and the actual field offsets.
- `cobc -x -debug` plus `gdb`: `break PAYROLL.cob:412`, `print ws-total`, `next`. Structures are printable as `print *ws-rec`.
- Check `RETURN-CODE` and `FILE STATUS` before believing any output: `echo $?` after the run, and log the status of every `OPEN`/`CLOSE`.
- Dump the first record of each file with `od -c` (or `hexdump -C`) and compare byte positions against the copybook — this settles layout arguments in one minute.
- On z/OS, read the `SYSUDUMP`/`CEEDUMP` for the failing statement and the contents of working storage at abend; `CEE3DMP` produces the same on demand.
- Bisect the input: run the same program on the first half of the file. If it succeeds, the bad record is in the second half — then binary search for the record number that abends.

Three tells that identify the usual culprit: a report total of exactly zero with a clean return code (the file was never opened or the `PERFORM UNTIL` never executed — `FILE STATUS` ignored); every amount off by exactly a factor of ten or a hundred (a `V` position or `COMP-3`-vs-`DISPLAY` mismatch); an abend on the same record number on every run (one malformed input record, and the `S0C7`/`S0C4` names which class).

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `S0C7` / `CEE3207S ... data exception` | a numeric field held a non-digit byte during decimal arithmetic | find the record; validate with `IS NUMERIC`; check the copybook against the file layout |
| `S0C4` / `CEE3204S ... protection exception` | an address outside program storage — bad subscript or a `LINKAGE` mismatch | bound the index; check the caller's record length against the callee's copybook |
| `S0CB` | decimal divide exception: division by zero with no `ON SIZE ERROR` | test the divisor before dividing; handle `ON SIZE ERROR` |
| `S0C1` | operation exception: control transferred to a non-instruction, usually a corrupt `GO TO` target or overwritten code | check for an out-of-bounds write and any `ALTER`/computed `GO TO` |
| `S0C1`/`S806` module not found | the called program is not in the load library or `STEPLIB` | put the module in the `STEPLIB` concatenation; check `PROGRAM-ID` vs member name |
| `IGZ0035S` attempt to use a file that was not open | `READ`/`WRITE` before a successful `OPEN`, usually because `OPEN` failed and the status was ignored | test `FILE STATUS` after `OPEN` and branch to an error paragraph |
| `IEC141I 013-...` | JCL data set not found: the DD name or DSN is wrong, or the file was never created | compare the `SELECT ... ASSIGN TO` name with the `DD` name in the JCL |
| `IEC030I B37-04` / `SB37` | out of space on the output volume — the step abends mid-write | increase `SPACE=` (primary and secondary) or add a volume; check for a runaway write loop |
| `cobc: error: 'WS-TOTAL' is not defined` | the item is not declared, or is declared after the paragraph that uses it, or the copybook was not found | check the `COPY` path (`-I`/`COBCPY`) and the declaration order |
| `cobc: error: cannot find copybook 'EMPREC'` | the copybook is not on the search path | `-I copy` or `COBCPY=copy`; check the member name case |
| `syntax error, unexpected ...` at a plausible statement | fixed-format column violation, a missing period terminating a paragraph, or a missing `END-IF` | check columns 8–72 and the period placement |
| `libcob: error: subscript out of bounds` | a table index outside `OCCURS` (GnuCOBOL with `-debug`) | bound the index; check the `OCCURS ... TIMES` count against the loaded data |
| `JCL ERROR` before the step runs | the job card, a `DD` statement or a `EXEC` parameter is wrong — the program never started | read the JES messages; nothing in the COBOL source can cause this |
| `S322` | the step exceeded its time limit, usually an infinite `PERFORM UNTIL` | check the loop's terminating condition; raise `TIME=` only after understanding why |

## Performance

Cost in COBOL is dominated by I/O, then by CPU per record. A sequential job reading a large file with an undersized block size spends most of its time waiting on the channel, and no amount of paragraph restructuring changes that. Measure first: on z/OS read the step's CPU and EXCP counts from the job log and SMF type 30 records; locally use `perf record` or wrap paragraph boundaries with `DISPLAY` of `FUNCTION CURRENT-DATE` / CPU time. Count records processed per CPU second, not total elapsed time.

Wins, in order:

1. **Fix the I/O: block size and buffer counts.** `BLOCK CONTAINS 0 RECORDS` (system-chosen) or a large explicit block, plus more buffers, cuts EXCPs by an order of magnitude. This is nearly always the first real win.
2. **Replace linear `SEARCH` with `SEARCH ALL` on a sorted table**, or move the lookup to a keyed VSAM file or a DB2 table. A linear search inside a per-record loop is O(records × table) and shows up as pure CPU.
3. **Stop re-`INITIALIZE`ing large groups per record.** Clear only the fields that actually carry over; `INITIALIZE` on a 2000-byte group runs once per record.
4. **Prefer `COMP`/`COMP-3` to `DISPLAY` for arithmetic-heavy fields.** Display numerics are converted on every operation; packed decimal is not.
5. **Avoid `STRING`/`UNSTRING` and reference modification in the innermost loop.** They are the slowest verbs in the runtime; build the key once and reuse it.
6. **Use the `SORT`/`MERGE` verbs (or DFSORT) instead of a hand-coded in-memory sort.** The vendor sort is optimised and can spill efficiently.
7. **Keep called subprograms resident.** A dynamic `CALL` per record pays load and address-resolution cost; `CALL` once, or link statically, or use `IS INITIAL` only when you need the reset.
8. **Reduce records before processing them.** Filter with DFSORT `INCLUDE`/`OMIT` or a DB2 predicate so the COBOL program handles a fraction of the volume.

The waste of time: **shaving `PIC` widths to save storage.** Packing a `PIC 9(7)` down to `PIC 9(6)` saves a byte on DASD that costs nothing, while risking a silent truncation that costs a reconciliation. If a job is slow, the record count and the block size are the levers, not the field widths.

## Security

- **Silent numeric truncation in a money calculation.** An undersized `PIC` drops high-order digits with no error and the batch reports success. Fix: size from the domain maximum, handle `ON SIZE ERROR` on every arithmetic statement, and assert a range on the result.
- **Copybook drift between programs.** One program reads the amount from offset 40, another writes it at 42; money is posted to the wrong account. Fix: one copybook per record in a shared, versioned library, copied by `COPY` — never retyped — and a layout checksum in the record header.
- **Ignored `FILE STATUS` leading to a re-run on stale data.** A missing or empty input file is processed as zero records, and the downstream step runs on yesterday's output. Fix: test the status after `OPEN`, fail with a non-zero `RETURN-CODE`, and require a control-total check.
- **`CALL ... BY REFERENCE` with a mismatched `LINKAGE SECTION`.** The callee writes past the caller's record and corrupts adjacent storage. Fix: pass `BY CONTENT` for read-only parameters, keep the copybook identical on both sides, and pass a length prefix for variable records.
- **Unbounded subscripts on `OCCURS` tables.** `S0C4`, or a silent overwrite of the field declared after the table. Fix: range-check every index before use, enable runtime subscript checking in test, and size the table from the data.
- **Sensitive fields written to the job spool.** `DISPLAY` of a card number or account number lands in SYSOUT, which is widely readable and retained. Fix: mask before display, and treat `DISPLAY` as a public channel.
- **Credentials in JCL, `PARM` strings or a `SELECT` assignment.** Visible in the spool and in the scheduler's job definitions. Fix: use the security product's facility (RACF keyrings, a CICS/DB2 connection profile), never a literal in the source or JCL.
- **Rounding that disagrees with the ledger.** `COMPUTE` truncation on one side and `ROUNDED` on the other makes interest and tax totals fail reconciliation — a compliance finding, not just a bug. Fix: one documented rounding rule, implemented in a single copybook-level paragraph used everywhere.

## Review checklist

1. Every numeric `PIC` is sized from the documented domain maximum, and every arithmetic verb handles `ON SIZE ERROR`.
2. `ROUNDED` appears wherever the business rule rounds, and the rounding direction matches the ledger.
3. `FILE STATUS` is declared for every file and tested after every `OPEN`, `READ`, `WRITE`, `CLOSE`.
4. No `PERFORM ... THRU` in new or touched code; inline `PERFORM ... END-PERFORM` with explicit terminators.
5. Working storage is initialised per invocation (or declared `LOCAL-STORAGE`), and `VALUE` clauses are not relied on across calls.
6. No new `GO TO`; existing ones are single forward exits, and nothing branches into the middle of a paragraph.
7. Record layouts come from a `COPY`d copybook that is shared with the writer of the file — not retyped.
8. Fixed-format code sits in columns 8–72 with valid indicators; no line can be truncated at 72.
9. Every table index is bounded before the `OCCURS` reference, and every `SEARCH` has an `AT END` action.
10. `RETURN-CODE` is set non-zero on every failure path, and the program does not `STOP RUN` from a subprogram.
11. Comparisons pair numeric with numeric and alphanumeric with alphanumeric, with matching `USAGE`.
12. The change was tested against a file at the real record length and volume, including the maximum-length record and one malformed record.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://www.ibm.com/docs/en/cobol-zos](https://www.ibm.com/docs/en/cobol-zos)
