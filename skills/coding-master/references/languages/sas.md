# SAS

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Procedural: DATA step (row loop) + PROC steps; exactly two types — 8-byte numeric and fixed-width character; the macro facility is a text preprocessor |
| Runtime or VM | Base SAS engine compiles each step and executes it; SAS Viya CAS is distributed and in-memory |
| Package and build tool | No package manager; shared macro libraries via `SASAUTOS` + `%include`, versioned in git |
| Test runner | None in Base SAS; `PROC COMPARE` against a golden dataset, checked with `&SYSINFO` |
| Linter | None shipped; the LOG is the linter, read with `options msglevel=i` and log scanning in CI |
| Formatter | None shipped as a CLI tool; layout is a house style enforced in review |
| Debugger | DATA step debugger (`data ... / debug;`, interactive sessions only); `PUT` and `%put` in batch |
| Profiler | `options fullstimer;` for per-step CPU and real time; `PROC SQL _METHOD` for the query plan |

## Snapshot

SAS has two data types and nothing else: numeric, which is always an 8-byte IEEE double (there are no integers, so IDs longer than about 15 digits lose precision), and character, which is fixed-width and blank-padded, so `'a' = 'a   '` is true and trailing blanks are invisible until they break a join. Missing is a value, not an absence: `.` for numeric (plus the special missing values `.A`–`.Z` and `._`) and a blank for character, and arithmetic propagates it while most functions (`sum`, `mean`) ignore it — which is why `x + y` and `sum(x, y)` disagree on missing input. Execution is two-layered: a DATA step is an implicit loop over rows with a program data vector holding one row at a time, so `retain` semantics, `first.`/`last.`, and output timing all follow from that; the macro facility is a separate text-substitution pass that runs before any of it, which is why macro errors look like syntax errors in code you cannot see. There is no real concurrency inside a step — parallelism comes from Viya/CAS, `PROC DS2` threads, and multi-threaded PROCs. Programs are `.sas` text files run by the `sas` executable, SAS Studio, Enterprise Guide, or Viya; the language is used today for regulated clinical trial reporting (CDISC SDTM/ADaM and submission tables), credit and market risk in banking, insurance pricing, government statistics, and large mainframe ETL that nobody has migrated.

## Project structure

```
study/
  autoexec.sas            session setup: options, libnames, sasautos — run before everything
  00_setup.sas            libnames, formats, macro variables
  01_extract.sas          read raw data into a permanent library
  02_transform.sas        derivation logic, one dataset per step
  03_report.sas           ODS output: RTF/PDF/HTML listings
  macro/                  %include'd macro definitions; also an autocall library via SASAUTOS
  formats/                PROC FORMAT catalogs (.sas7bcat), built by a dedicated program
  data/raw/               immutable extracts, never overwritten by a run
  data/sas/               permanent SAS datasets (sas7bdat), one libname per area
  out/                    generated listings and reports
  log/                    one .log per program, kept as the audit trail
  build/                  the driver that runs the numbered programs in order
```

Beginners write intermediates to `WORK` and expect them to exist tomorrow — `WORK` is deleted when the session ends, so the next program fails with "File WORK.X.DATA does not exist". They `%include` with a path relative to wherever they launched SAS rather than to the program file, and they save programs without a run order, although SAS has no dependency graph and executes only what the driver tells it to.

## Toolchain

```bash
# run a program in batch, with the log and listing written to files
sas -sysin program.sas -log program.log -print program.lst
sas -sysin program.sas -log program.log -print program.lst -sysparm "2024Q3"
```

```sas
/* session-wide diagnostics: put these at the top of every program you have to debug */
options mprint mlogic symbolgen macrogen fullstimer msglevel=i;
options errorabend;                 /* batch: make an error terminate, not continue */
options sasautos=('/opt/shared/macros' SASAUTOS) mautosource;

/* dependency setup: no package manager — %include reviewed files from a known root */
%include '/opt/shared/macros/assert_rows.sas';
```

```sas
/* the closest thing to a project manifest: libraries, format search path, shared macros */
libname raw '/data/raw' access=readonly;
libname out '/data/sas';
options fmtsearch=(formats);

/* build the format catalog that later steps apply */
proc format library=formats;
  value $region 'N'='North' 'S'='South' other='Unknown';
run;

/* index a small lookup table so a later WHERE can use the index */
proc datasets lib=out nolist;
  modify lookup;
  index create key;
quit;
```

```sas
/* "build": SAS compiles and runs each step in order; run the driver */
%include '00_setup.sas';
%include '01_extract.sas';
%include '02_transform.sas';
```

```sas
/* test: compare against a golden dataset; SYSINFO = 0 means identical */
proc compare base=gold.expected compare=work.actual out=work.diff outnoequal criterion=0.0001;
run;
%put NOTE: compare SYSINFO=&sysinfo;
%if &sysinfo ne 0 %then %do;
  %put ERROR: regression in work.actual - see work.diff;
  %abort cancel;
%end;

/* inspect a dataset's contract instead of type-checking it */
proc contents data=work.actual varnum; run;
proc means data=work.actual n nmiss min max maxdec=2; run;

/* profile: per-step real and CPU time in the log */
options fullstimer;
proc sql _method;                   /* execution plan for the query */
  select region, sum(amount) as total from work.clean group by region;
quit;

/* debug: PUT in a DATA step, %put for macro state, ODS trace for output objects */
data _null_;
  set work.clean(obs=20);
  put _all_;
run;
%put _user_;
%put _automatic_;
ods trace on;
```

## Idioms that matter

- Every step ends with `run;` (or `quit;` for `PROC SQL`, `PROC DATASETS`, `PROC OPTIONS`). Without it the step does not execute until the next step boundary, so a `PROC PRINT` can print a dataset that has not been built yet.
- Declare `length` before `set`, not after. `length` applied after the `SET` statement is ignored, and the variable is silently truncated to the incoming width — the most common data-corruption bug in the language.
- `WHERE` filters before the program data vector is loaded and can use indexes; `IF` filters after. Use `WHERE` for subsetting input, `IF` for row-dependent logic, and never `IF` where `WHERE` was possible on a large table.
- Character values are blank-padded to their declared width, and `=` ignores trailing blanks while concatenation and `LENGTH` do not. `strip()`/`trim()`/`cats()` before any comparison that crosses sources.
- Numeric-to-character conversion inside a DATA step is implicit and lossy: it uses `BEST12.` and writes a NOTE. Always convert explicitly with `put(x, best32.)` or `put(x, 20.6)`.
- Missing is not zero and not false: `sum(x, y)` returns the non-missing sum, `x + y` returns `.`. Guard with `if not missing(x) then ...` — `if x > 0` silently excludes missing rows, which is usually right and occasionally catastrophic.
- Retain is automatic for variables read from a dataset: in a DATA step, `set` variables keep their value from the previous iteration unless reassigned, so "my variable carries over" is default behaviour, not a bug to be found. Use `retain` plus an explicit initial value when you actually want a running total.
- `first.`/`last.` require the data to be sorted by the `BY` variables and a `by` statement in the step. Without `PROC SORT` first, the results are wrong silently — SAS does not check.
- Join with `PROC SQL` when the keys are explicit and the inputs are unsorted; use `MERGE` with `by` only when both inputs are sorted and you understand the one-to-one assumption. `MERGE` on unsorted input is a wrong answer, not an error.
- Use `if 0 then set lookup;` to copy a lookup table's variable metadata without reading any rows — the standard way to get the right `length` for a join key.
- Macro triggers (`&`, `%`) resolve only inside double quotes. `"&name"` resolves, `'&name'` is literal. For values containing `%`, `&`, quotes, or parentheses, use `%superq`/`%bquote`/`%str` or the code will not compile.
- `%eval` does integer arithmetic only and truncates division; `%sysevalf` does floating point. `%eval(7/2)` is 3. Build macro variables from a DATA step with `CALL SYMPUTX`, not `CALL SYMPUT`, which leaves trailing blanks inside the table name you generate.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `length` written after `set` | values truncated to the incoming width, with only a NOTE | declare `length` before `set`, and read the "Multiple lengths" warning |
| Missing `run;` or `quit;` | the step appears to do nothing, or a later step uses stale data | terminate every step; `quit` for PROC SQL |
| Implicit numeric-to-character conversion | `1.2346E12` where `1234567890123` was meant | `put(x, best32.)`; keep long IDs as character from the start |
| Character-to-numeric conversion | `NOTE: Invalid numeric data` and a missing value in the output row | `input(strip(x), best32.)` and check the result for missing; inspect the log |
| `MERGE` without a sorted `by` | wrong join, duplicated or mismatched rows, no error | `PROC SORT` both by the key first, or use `PROC SQL` |
| `PROC SQL` remerging summary statistics | row count explodes and a NOTE says the query requires remerging | join the summary back explicitly, or use `PROC MEANS` + a keyed merge |
| `PROC SQL` cartesian product | row count is the product of both tables | check every table has a join condition; review `_METHOD` |
| Numeric ID stored as numeric | last digits change, distinct IDs collapse together | store identifiers as character |
| `PROC SORT nodupkey` to dedupe | silently keeps an arbitrary row per key | sort by the full key plus a recency variable, then keep the one you want |
| Character compared to a numeric value | SAS converts one side silently, and non-numeric text becomes `.` | convert explicitly with `input()`/`put()` so both sides have the same type before comparing |
| Informat/format confusion | a date read as a raw number, or a number printed as a date | `input(d, yymmdd10.)` to read, `put(d, yymmdd10.)` to write |
| Unresolved macro variable | `WARNING: Apparent symbolic reference X not resolved` then a broken table name | `%put _user_`; check `%let` scope and quoting |
| `%eval` on a non-integer | "A character operand was found in the %EVAL function" | `%sysevalf` |
| Overwritten `WORK` dataset | the same name used for two different purposes in one session | one name per dataset, permanent library for anything reused |
| `_N_` assumed to be the observation number | wrong after a `WHERE`, because `_N_` counts iterations | use a retained counter, or `_n_` only with no subsetting |
| Numeric precision on money | pennies lost across large sums | store cents as integers, or use `PROC DS2`/`decimal` types on Viya |
| `PROC MEANS` without `nway` | every combination of class variables, including the totals you did not want | add `nway` when you want only the full crossing |
| `DROP`/`KEEP` in the wrong place | columns missing from the output, or present when they should not be | `drop=`/`keep=` dataset options on the output, not a late statement |

## Debugging

- The log is the debugger. In batch, `-log` writes it to a file; read every `NOTE:`, `WARNING:`, and `ERROR:` line before looking at results, and put log scanning in CI (`grep -E '^(ERROR|WARNING)' *.log`). "NOTE: Invalid numeric data" and "Character values have been converted to numeric" are the two that silently change your numbers.
- `options mprint mlogic symbolgen macrogen;` resolves the macro layer: `mprint` shows the generated code, `mlogic` traces `%if`/`%do`, `symbolgen` shows every `&var` substitution, `macrogen` shows the statements `%macro` generates. Without these, a macro bug is invisible.
- `PUT _all_;` inside a DATA step writes every variable and its value for the current row — the equivalent of a breakpoint print. `PUT 'marker' _n_= x=;` for targeted output. `%put _user_;` and `%put _automatic_;` for macro variables.
- The DATA step debugger (`data work.x / debug;`) is interactive and single-steps the program data vector, but it needs a windowing session (Enterprise Guide, SAS Studio, Display Manager) — in batch you have `PUT` and nothing else.
- After each step, assert the shape: `PROC CONTENTS` for the column list and types, `PROC PRINT(obs=10)` for the values, `PROC MEANS n nmiss` for the counts. A step whose row count is not what you predicted is the bug, every time.
- `PROC COMPARE` against the last known-good dataset localises a regression to one step in minutes; `out=` plus `outnoequal` gives the differing rows.
- `ods trace on;` names the output objects so you can select them with `ODS SELECT`/`ODS OUTPUT` instead of guessing; `PROC PRINTTO log=...` redirects the log mid-program.
- `SYSMSG()` and `SYSERR()` inside a DATA step expose the last message and error flag, which lets a step fail loudly instead of writing a broken dataset.

The three tells: a NOTE about conversion (numeric/character or invalid data) somewhere above the wrong number; a row count that does not match the input (WHERE vs IF, or a MERGE without a matching BY); and a `WARNING: Multiple lengths` or `Apparent symbolic reference` line, which means the value was truncated or the code was never what you thought it was.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `NOTE: Invalid numeric data, 'ABC', at line N column M.` | character value could not convert to numeric; the row got a missing value | fix the source or `input()` informat; check `_ERROR_` and the raw value |
| `WARNING: Character values have been converted to numeric values at the places given by: (Line):(Column).` | implicit conversion in a comparison or arithmetic | convert explicitly; treat the warning as an error in review |
| `NOTE: Numeric values have been converted to character values at the places given by: (Line):(Column).` | implicit conversion using `BEST12.`, so precision is lost | `put(x, best32.)` |
| `WARNING: Multiple lengths were specified for the variable X by input data set(s). This can cause truncation.` | `length` declared after `set`, or two inputs disagree on width | declare `length` before `set`; use the longest width |
| `ERROR: Variable X not found.` | a name typo, or a column that a `DROP`/`KEEP` removed upstream | `PROC CONTENTS` on the input |
| `ERROR: File WORK.X.DATA does not exist.` | the previous step failed, or the dataset was in a different library | check the preceding log; confirm the libname |
| `ERROR: Libref X is not assigned.` | the `libname` statement never ran, or ran in another session | put `libname` in `autoexec.sas` or the setup program |
| `ERROR: BY variables are not properly sorted on data set WORK.X.` | `by` used without `PROC SORT` | sort first, or use `PROC SQL` |
| `ERROR: Physical file does not exist, /path/file.csv.` | wrong path, or the file was never produced; SAS resolves relative paths against the invocation directory | use an absolute path or a `filename` with a macro variable |
| `NOTE: The query requires remerging summary statistics back with the original data.` | a summary function and a detail column in the same `SELECT` | compute the summary in a subquery and join it explicitly |
| `ERROR 22-322: Syntax error, expecting one of the following: ;, ...` | a missing semicolon or quote, usually one line above where it reports | check the previous statement's terminator |
| `WARNING: Apparent symbolic reference X not resolved.` | the macro variable does not exist in this scope, or is inside single quotes | `%put _user_`; use double quotes; `%let` it first |
| `ERROR: A character operand was found in the %EVAL function or %IF condition where a numeric operand is required.` | `%eval` on a non-integer or a quoted value | `%sysevalf`, and strip quotes |
| `WARNING: The data set WORK.X may be incomplete. When this step was stopped there were 0 observations...` | the step aborted mid-run, so the output is partial | find the preceding ERROR; never use the partial dataset |

## Performance

Cost in SAS is I/O and passes, in that order. Every DATA step reads a full dataset and writes a full dataset, so the number of passes over the data is the primary cost driver — not the elegance of the code. Second is sorting: `PROC SORT` is O(n log n) with a full write, and a program that sorts the same table three times pays three times. Third is wasted width: a character variable declared `$200` for values that are 12 characters long costs 200 bytes per row on disk and in memory, on every pass.

Measure with `options fullstimer;` — it prints real time and CPU time per step in the log, which immediately shows the one step that is 90% of the run. `PROC SQL _METHOD` shows whether a query is doing a join, a remerge, or a cartesian product. `PROC CONTENTS` shows the size and the variable widths that are inflating it.

Wins in order:

1. Reduce the number of passes. Do every derivation for a row in one DATA step rather than chaining five steps that each read and write the whole table.
2. Filter as early as possible with `WHERE` (and `where=` dataset options on the input) so later steps carry fewer rows; a `WHERE` that can use an index avoids reading the table at all.
3. Sort once and keep the sorted dataset; reuse `first.`/`last.` logic in the same step rather than sorting again. Never `PROC SORT nodupkey` a large table to dedupe a small key.
4. Replace a lookup `MERGE` against a big table with a hash object: `declare hash h(dataset:'lookup'); h.definekey('id'); h.definedata('val'); h.definedone();` loads the small table into memory once and does O(1) lookups per row.
5. Right-size character variables with an explicit `length` computed from the data, and `options compress=yes;` on large datasets — compression costs CPU and saves far more I/O.
6. Create indexes for small, repeated keyed lookups (`PROC DATASETS; modify x; index create key; quit;`), and use `PROC SQL`/`PROC MEANS` for aggregation, where the engine can do the grouping in C rather than row by row.
7. Use `PROC DS2` with `threads=` or move the workload to CAS when a single machine is the limit; this is the only real scale-out path in the language.
8. Write only what you need: `keep=`/`drop=` on the output, and no intermediate dataset that nothing reads.

The optimisation that is a waste of time: hand-rolling aggregation in a DATA step with `retain` and `first.`/`last.` because it "avoids a sort". `PROC MEANS`/`PROC SQL` with a `CLASS`/`GROUP BY` is compiled, multi-threaded, and usually faster than the DATA step that replaces it — and the DATA step version is where the missing-value and boundary bugs live. The real win is removing a pass, not rewriting the same pass by hand.

## Security

- SAS executes whatever program it is given, so any system that accepts SAS code (a macro parameter, a stored process parameter, a web front end) is remote code execution by design. Fix: never build code from user input; pass values as macro variables and use `%superq`, or better, pass them as data in a dataset.
- `PROC SQL` assembled with `cats()` of user-supplied text is SQL injection into whatever library the session can reach. Fix: a whitelist of allowed column and table names, `%bquote` for literals, and a libname whose permissions are the minimum needed.
- Credentials in plain text: `options metauser=... metapass=...`, or a password literal in a `.sas` file, is committed to the repository and readable by everyone with library access. Fix: `PROC PWENCODE` (which only obfuscates — treat it as such), an authdomain, or metadata/`AUTHDOMAIN=` so the password is never in the code.
- `libname` built from a user-supplied path writes and reads outside the intended directory. Fix: assign libnames only from a fixed configuration, and validate any path against an allowlist.
- Reading untrusted CSVs and re-exporting them to Excel or HTML creates CSV/formula injection: a value beginning `=`, `+`, `-`, or `@` executes in the recipient's spreadsheet. Fix: strip or prefix those characters before writing delimited output.
- ODS HTML/RTF output that includes unescaped user-supplied text is script injection in the browser that opens the report. Fix: escape or filter the values, and never route raw input into `ODS TEXT`/inline formatting.
- Datasets in a shared library are readable by anyone with the libref: sensitive columns must be dropped or masked at extraction, not hidden by a report. Fix: minimise at the point of extract, and use library-level permissions rather than report-level filters.
- Untrusted macro libraries on `SASAUTOS`: an autocall macro is code that runs whenever its name is invoked, so a writable shared macro directory is a supply-chain hole. Fix: read-only, reviewed, version-controlled macro libraries.

## Review checklist

1. The log for this run has been read end to end, and contains no conversion, invalid-data, multiple-length, or unresolved-symbol lines.
2. Every step terminates with `run;` or `quit;`, and `PROC SQL` uses `quit`.
3. Every `length` statement appears before the `set` that reads the variable.
4. Every `MERGE` has a sorted input and a matching `by`; every `PROC SQL` join has an explicit condition.
5. Row counts are asserted between steps (`PROC MEANS n`, or an `%assert_rows` style check) and match expectations.
6. Missing values are handled explicitly where arithmetic happens, and the count is reported, not assumed.
7. Informats and formats match the data: dates read with an informat and written with a format; no number silently printed as a date.
8. No implicit numeric/character conversion; every conversion is an explicit `input()` or `put()` with a width.
9. Long identifiers are character, not numeric.
10. Macro values that can contain special characters go through `%superq`/`%bquote`, and `%sysevalf` is used wherever the arithmetic is not integral.
11. No intermediate dataset in `WORK` that a later program needs; permanent libraries for anything reused.
12. No credential, password, or connection string in the code, and no `PROC SQL` or macro built by concatenating external input.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://documentation.sas.com/](https://documentation.sas.com/)
