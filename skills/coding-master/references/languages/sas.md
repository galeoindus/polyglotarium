# SAS

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Procedural and data-step oriented: a DATA step (an implicit row loop over a program data vector) plus PROC steps. Exactly two types — numeric, always an 8-byte IEEE double, and fixed-width blank-padded character. The macro facility is a separate text preprocessor that runs before compilation |
| Runtime or VM | Base SAS compiles and executes each step in order on a single machine. SAS Viya's Cloud Analytic Services (CAS) is a distributed in-memory engine with its own language (CASL) and its own action set |
| Package and build tool | No package manager and no build tool. Shared code is `%include`d or found through `SASAUTOS`, versioned in git, and run by a driver program that lists the steps in order |
| Test runner | None in Base SAS. The idiom is `PROC COMPARE` against a golden dataset, checked with `&SYSINFO`, plus row-count assertions between steps |
| Linter | None shipped. The LOG is the linter: `options msglevel=i` plus a CI step that greps for `ERROR:` and `WARNING:` |
| Formatter | None shipped as a CLI tool. Layout is a house style enforced in code review |
| Debugger | The DATA step debugger (`data x / debug;`), interactive sessions only; in batch you have `PUT _all_;` and `%put` |
| Profiler | `options fullstimer;` for per-step CPU and real time; `PROC SQL _method` for the query plan; `PROC CONTENTS` for dataset size and variable widths |
| Release cadence | Two lines. Base SAS 9.4 ships maintenance releases (the current delivery is 9.4M8, TS1M8); Viya follows continuous delivery — a Stable version monthly as `yyyy.mm` and a Long-Term Support version about every six months |
| Where it is used | Regulated clinical trial reporting (CDISC SDTM/ADaM and submission tables), credit and market risk in banking, insurance pricing and reserving, national statistics agencies, and large mainframe ETL estates nobody has migrated |
| Licence model | Commercial, per-core or per-user, with modules licensed separately (SAS/STAT, SAS/ETS, SAS/ACCESS). This is the single biggest constraint on how the language is deployed |
| Portability | Programs are `.sas` text and SAS datasets are `.sas7bdat`, readable by pandas and R. There is no open-source implementation of the language, so code is portable only to another SAS installation |

## Snapshot

SAS has two data types and nothing else. **Numeric** is always an 8-byte IEEE double — there are no integers, so an account number longer than about 15 significant digits silently loses its last digits, and money accumulates binary rounding error. **Character** is fixed-width and blank-padded to its declared length, so `'a' = 'a   '` is true, `length()` disagrees with what you see, and trailing blanks are invisible until they break a join or a filename.

Missing is a value, not an absence. Numeric missing is `.`, plus the special missing values `.A`–`.Z` and `._`; character missing is a blank. Arithmetic propagates missing (`x + y` is `.` when either side is), while most functions ignore it (`sum(x, y)` returns the non-missing sum) — which is why those two forms disagree and why "the total is right except in three rows" is such a common bug report.

Execution is two-layered, and both layers matter. A **DATA step** is an implicit loop: the engine reads one row into the program data vector, executes your statements, writes the PDV out at the end of the step (or at `output`), then loops. Everything about `retain`, `first.`/`last.`, `_N_`, and output timing follows from that. A **PROC step** hands a dataset to a compiled procedure — `MEANS`, `SQL`, `REPORT` — which does its own thing in C and returns. The **macro facility** is a third layer that runs before either: it is pure text substitution, which is why a macro error surfaces as a syntax error in code you never wrote.

There is no real concurrency inside a step. Parallelism comes from CAS in Viya, `PROC DS2` with `threads=`, and multi-threaded PROCs. Programs are `.sas` text files run by the `sas` binary in batch, or inside SAS Studio, Enterprise Guide, or a Viya session.

Version reality as recorded on 2026-12-22: the SAS 9.4 release page documents 9.4M8 (TS1M8) as the current maintenance delivery, supported to 1 February 2028, and 9.4M7 moved to Limited Support on 1 September 2025; there is no generally available 9.4M9, so treat any reference to one as unverified. Viya delivers Stable monthly and LTS roughly every six months, with Standard Support covering the current release plus three previous on either cadence — which forces a Stable customer to upgrade at least quarterly and an LTS customer at least every two years. SAS has announced that Viya releases move to a quarterly cadence in April 2027. Check the current release and the support matrix before pinning anything.

## History and versions

SAS began in 1966 as a statistical analysis system at North Carolina State and became the default tool for regulated statistics long before anyone called it a language. The lineage that matters today is short: SAS 9.4 is the on-premises line, still receiving maintenance levels; SAS Viya 3.x ran CAS with a SAS 9.4 client; and SAS Viya 4 (now branded simply "SAS Viya") is the cloud-native, Kubernetes-deployed platform where new development happens.

What that means in practice:

- **9.4 code runs on Viya, mostly.** Base SAS procedures, the DATA step and macro code are portable, but libnames pointing at a filesystem become caslibs, `WORK` becomes a CAS session's in-memory tables, and anything relying on the local filesystem, `X` commands or host-specific engines needs rewriting.
- **CAS changes the cost model.** On 9.4 the bottleneck is disk I/O and passes over data. On CAS the tables live in memory across workers, so the bottleneck becomes data movement and load time, and `PROC CAS`/CASL actions replace procedures for the heavy work.
- **Frozen corners.** `PROC DS2`, FedSQL and `PROC FCMP` are where the language grew real types and functions; they are underused and worth knowing when you need a `decimal` or `varchar` the DATA step cannot express. Support dates drive migrations: a 9.4M7 estate on Limited Support is a security and audit finding.

The practical version rule: record the SAS release, the maintenance level, and the Viya cadence version in the header comment of every program, because behaviour genuinely differs — format catalogs, UTF-8 session encoding, and CAS-enabled procedure defaults all changed across 9.4M5 through 9.4M8.

## Language tour

One program that exercises the parts you need to read real SAS: a DATA step with explicit lengths, `by`-group processing and a sum statement; a hash-object lookup; a `PROC SQL` aggregation; and an ODS report.

```sas
/* 01_member_month.sas — one row per member from raw claim lines */
libname raw '/data/raw' access=readonly;
libname out '/data/sas';

/* length BEFORE set: after set it is ignored and the variable is truncated */
data out.member_month;
  length member_id $12 plan $8 region $2;
  set raw.claims(keep=member_id plan region svc_date amount
                 where=(svc_date between '01JAN2025'd and '31DEC2025'd));
  by member_id svc_date;          /* requires a prior PROC SORT on these keys */

  if first.member_id then running_total = 0;
  running_total + amount;         /* sum statement: retains, ignores missing */

  month = intnx('month', svc_date, 0, 'b');
  format month yymmn6.;

  if last.member_id then output;  /* subsetting IF: writes only the last row */
  drop svc_date;
run;
```

```sas
/* lookup metadata + values from a small table without a join or a sort */
data work.enriched;
  if _n_ = 1 then do;
    declare hash plans(dataset:'out.plan_dim');
    plans.definekey('plan');
    plans.definedata('plan_name', 'tier');
    plans.definedone();
  end;
  set out.member_month;
  rc = plans.find();
  if rc ne 0 then do;
    plan_name = 'UNKNOWN';
    tier = .;
  end;
  drop rc;
run;
```

```sas
/* aggregate; CALCULATED lets HAVING refer to a select-list alias */
proc sql;
  create table work.plan_totals as
  select e.plan,
         count(distinct e.member_id) as members,
         sum(e.amount) as total format=dollar18.2
  from work.enriched as e
  group by e.plan
  having calculated total > 0
  order by total desc;
quit;
```

```sas
/* ODS output; select objects by name once you have run `ods trace on` */
ods pdf file="/out/report.pdf" style=Journal;
proc report data=work.plan_totals nowd;
  columns plan members total;
  define plan    / group    'Plan';
  define members / analysis sum format=comma12. 'Members';
  define total   / analysis sum format=dollar18.2 'Total';
run;
ods pdf close;
```

The macro layer is a separate language and looks like one:

```sas
%macro assert_rows(ds=, min=1);
  %local n;
  proc sql noprint;
    select count(*) into :n trimmed from &ds;
  quit;
  %if &n < &min %then %do;
    %put ERROR: &ds has &n rows, expected at least &min;
    %abort cancel;
  %end;
%mend assert_rows;

%assert_rows(ds=work.plan_totals, min=1);
```

Five things this tour should leave you with. `length` must precede `set` or the value is truncated with only a NOTE in the log. `by` requires sorted input and a matching `by` statement, and SAS does not check — it gives a wrong answer, not an error. The sum statement (`total + amount;`) retains automatically and treats missing as zero; an ordinary assignment does neither. `declare hash` is the modern replacement for a lookup `MERGE` and is O(1) per row after a one-time load. And the macro quoting rules are not optional: `&` and `%` resolve inside double quotes only, `%eval` is integer arithmetic, and any value containing a quote, parenthesis, `%` or `&` needs `%superq`/`%bquote` or the program will not compile.

## Project structure

```text
study/
  autoexec.sas            session setup: options, libnames, sasautos; runs before everything
  00_setup.sas            libnames, formats, macro variables, assert macro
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

The mistakes that cost the most. **Intermediates in `WORK`** — `WORK` is deleted when the session ends, so tomorrow's run fails with `File WORK.X.DATA does not exist`; anything reused goes to a permanent libname. **Relative paths** — `%include 'macro/x.sas'` resolves against the invocation directory, not the program file, so it works from one shell and fails from the scheduler; build paths from a macro variable holding the project root. **No run order** — SAS has no dependency graph, so a program reading another's output must be listed after it. **One log overwritten repeatedly** — keep one `.log` per program per run; in a regulated environment the log is the evidence. **Formats built inside the reporting program** — a format catalog is a build artifact; build it once, version it, put it on `FMTSEARCH`.

## Toolchain

```bash
# batch execution: log and listing to files, parameter passed in
sas -sysin program.sas -log program.log -print program.lst
sas -sysin program.sas -log program.log -print program.lst -sysparm "2025Q3"

# on Viya, code runs through a session; the CLI tools are for 9.4 deployments
# (the exact binary and flags depend on the install; check the deployment guide)
```

```sas
/* put these at the top of any program you have to debug */
options mprint mlogic symbolgen macrogen fullstimer msglevel=i;
options errorabend;                 /* batch: an error terminates, not continues */
options sasautos=('/opt/shared/macros' SASAUTOS) mautosource;
options compress=yes reuse=yes;     /* smaller datasets, reused space */
```

```sas
/* the closest thing to a project manifest: libraries, format path, shared macros */
%let root = /opt/study;
libname raw "&root/data/raw" access=readonly;
libname out "&root/data/sas";
options fmtsearch=(formats);

/* build the format catalog that later steps apply */
proc format library=formats;
  value $region 'N' = 'North' 'S' = 'South' other = 'Unknown';
  value band low -< 1000 = 'Low' 1000 - high = 'High';
run;

/* index a small lookup table so a later WHERE can use the index */
proc datasets lib=out nolist;
  modify lookup;
  index create key;
quit;
```

```sas
/* "build": there is no build; run the driver, in order */
%include "&root/00_setup.sas";
%include "&root/01_extract.sas";
%include "&root/02_transform.sas";
```

```sas
/* "test": compare against a golden dataset; SYSINFO = 0 means identical */
proc compare base=gold.expected compare=work.actual
             out=work.diff outnoequal criterion=0.0001;
run;
%put NOTE: compare SYSINFO=&sysinfo;
%if &sysinfo ne 0 %then %do;
  %put ERROR: regression in work.actual - see work.diff;
  %abort cancel;
%end;

/* inspect a dataset's contract instead of type-checking it */
proc contents data=work.actual varnum; run;
proc means data=work.actual n nmiss min max maxdec=2; run;

/* profile: per-step real and CPU time in the log; query plan for SQL */
options fullstimer;
proc sql _method;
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

The `%include` driver is the whole build system: no dependency resolution, no lockfile, no cache. What replaces them is discipline — numbered filenames, a fixed root macro variable, a log per program, and a CI job that fails on any `ERROR:` or unexpected `WARNING:` line.
## Idioms that matter

- **Every step ends with `run;`** — or `quit;` for `PROC SQL`, `PROC DATASETS`, `PROC OPTIONS`. Without it the step does not execute until the next step boundary, so a `PROC PRINT` can print a dataset that has not been built yet.
- **Declare `length` before `set`, never after.** A `length` statement after `SET` is ignored and the variable is silently truncated to the incoming width — the most common data-corruption bug in the language.
- **`WHERE` filters before the PDV is loaded and can use an index; `IF` filters after.** Use `WHERE` for subsetting input, `IF` for row-dependent logic, and never `IF` where `WHERE` was possible on a large table.
- **Character values are blank-padded to their declared width.** `=` ignores trailing blanks; concatenation and `length()` do not. `strip()`/`trim()`/`cats()` before any comparison that crosses sources.
- **Implicit numeric-to-character conversion is lossy and quiet.** It uses `BEST12.` and writes a NOTE. Convert explicitly: `put(x, best32.)` or `put(x, 20.6)`.
- **Missing is not zero and not false.** `sum(x, y)` returns the non-missing sum, `x + y` returns `.`. `if x > 0` silently excludes missing rows — usually right, occasionally catastrophic.
- **`retain` is automatic for variables read from a dataset.** In a DATA step, `set` variables keep their value from the previous iteration unless reassigned. Use `retain` plus an explicit initial value when you actually want a running total.
- **`first.`/`last.` require sorted input** and a `by` statement in the step. Without `PROC SORT` first, results are wrong silently — SAS does not check.
- **Join with `PROC SQL` when keys are explicit and inputs unsorted; use `MERGE` with `by` only when both inputs are sorted** and you understand the one-to-one assumption. `MERGE` on unsorted input is a wrong answer, not an error.
- **`if 0 then set lookup;`** copies a lookup table's variable metadata without reading rows — the standard way to get the right length for a join key.
- **Macro triggers resolve only inside double quotes.** `"&name"` resolves; `'&name'` is literal. Values containing `%`, `&`, quotes or parentheses need `%superq`/`%bquote`/`%str`.
- **`%eval` is integer-only and truncates division** (`%eval(7/2)` is 3); `%sysevalf` does floating point. Build macro variables from a DATA step with `call symputx`, not `call symput`, which pads trailing blanks into the table name you generate.

Before and after, the same derivation twice:

```sas
/* Before: length after set (truncated), IF instead of WHERE (full pass),
   implicit conversion (NOTE in the log), and no handling of missing. */
data work.bad;
  set raw.claims;
  length member_id $12;
  if region = 'N';
  amount_ch = amount;
run;

/* After: length first, WHERE for subsetting, explicit conversion, missing checked. */
data work.good;
  length member_id $12 amount_ch $20;
  set raw.claims(where=(region = 'N'));
  amount_ch = put(amount, best32.);
  if not missing(amount) then n_amount + 1;
run;
```

And the join, twice:

```sas
/* Before: MERGE on unsorted input — wrong answer, no error. */
data work.bad_join;
  merge work.claims work.plans;
  by member_id;
run;

/* After: sort both sides, or let PROC SQL do it with an explicit condition. */
proc sort data=work.claims out=work.claims_s; by member_id; run;
proc sort data=work.plans  out=work.plans_s;  by member_id; run;
data work.good_join;
  merge work.claims_s(in=a) work.plans_s(in=b);
  by member_id;
  if a;                       /* keep all claims, enrich where a plan exists */
run;
```

## Common tasks, with code

**Deduplicate keeping the newest row per key** — the correct pattern, because `PROC SORT nodupkey` keeps an arbitrary row:

```sas
proc sort data=work.events out=work.events_s;
  by member_id descending event_ts;
run;

data work.latest;
  set work.events_s;
  by member_id;
  if first.member_id;         /* subsetting IF: first row of each by-group */
run;
```

**Transpose wide to long and back:** `proc transpose data=wide out=long(rename=(col1=amount)); by member_id; var q1-q4; run;` and the reverse with `id period; var amount;` — the `rename=` on `col1` is always needed on the way out.
**Dates: read with an informat, write with a format.** A SAS date is an integer day count since 01JAN1960; a datetime is seconds since then.

```sas
data work.dates;
  length raw $10;
  raw = '2025-03-17';
  d = input(raw, yymmdd10.);        /* informat reads text into a date value */
  dt = dhms(d, 9, 30, 0);           /* date + h:m:s -> datetime */
  format d yymmdd10. dt e8601dt.;
  day_of_week = weekday(d);
  month_start = intnx('month', d, 0, 'b');
  days_between = intck('day', d, '2025-12-31'd);
run;
```

**An in-step lookup with a hash object** — replaces a `MERGE` against a large table, and is the single biggest DATA step optimisation most programs are missing:

```sas
data work.priced;
  if _n_ = 1 then do;
    declare hash rates(dataset:'out.rate_dim', multidata:'y');
    rates.definekey('product', 'eff_date');
    rates.definedata('rate');
    rates.definedone();
  end;
  set work.orders;
  rc = rates.find();
  if rc ne 0 then rate = .;
  premium = amount * rate;
  drop rc;
run;
```

**A macro loop that generates repetitive steps** — and the reason to be careful with it:

```sas
%macro by_region(regions=);
  %local i r;
  %let i = 1;
  %do %while (%scan(&regions, &i) ne %str());
    %let r = %scan(&regions, &i);
    proc means data=work.clean n sum maxdec=2;
      where region = "&r";        /* double quotes: &r must resolve */
      class product;
      var amount;
    run;
    %let i = %eval(&i + 1);
  %end;
%mend by_region;

%by_region(regions=N S E W);
```

**Export for a non-SAS consumer:** `proc export data=x outfile="/out/x.csv" dbms=csv replace; run;` — and strip a leading `=`, `+`, `-` or `@` from any text column first, because `PROC EXPORT` will happily write a spreadsheet formula.

## Ecosystem and libraries

SAS is not a package ecosystem; it is a set of licensed modules plus a set of interop doors. Knowing which door to use is most of the integration work.

| Need | Component | Note |
|---|---|---|
| Statistics, regression, survival | SAS/STAT | The reason many organisations stay on SAS: `PROC MIXED`, `PROC GENMOD`, `PROC PHREG` |
| Time series and forecasting | SAS/ETS | `PROC ARIMA`, `PROC VARMAX` |
| Database and Hadoop access | SAS/ACCESS | `libname x odbc` and friends; push-down matters more than syntax |
| In-memory scale-out | CAS/CASL, `PROC CAS`, `PROC FEDSQL` | Actions, not procedures, do the work |
| Python and R in-session | `PROC PYTHON`, `PROC R`; `saspy` from Python | Data crosses as a dataset, so mind the copy cost |
| User functions, threaded typed step | `PROC FCMP`, `PROC DS2` | DS2 has `decimal`, `varchar`, `threads=` |

The module you need is probably licensed already if the organisation has been a SAS shop for a decade, and probably not if it has not. Check the licence before designing around a procedure.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `length` written after `set` | Values truncated to the incoming width, with only a NOTE | `length` before `set`; read the "Multiple lengths" warning |
| Missing `run;` or `quit;` | The step appears to do nothing, or a later step uses stale data | Terminate every step; `quit` for `PROC SQL` |
| Implicit numeric-to-character conversion | `1.2346E12` where `1234567890123` was meant | `put(x, best32.)`; keep long IDs as character from the start |
| `MERGE` without a sorted `by` | Wrong join, duplicated or mismatched rows, no error | `PROC SORT` both sides, or use `PROC SQL` |
| `PROC SQL` remerging summary statistics | Row count explodes; a NOTE mentions remerging | Join the summary back explicitly, or `PROC MEANS` plus a keyed merge |
| `PROC SORT nodupkey` to dedupe | Silently keeps an arbitrary row per key | Sort by key plus recency, then `if first.key;` |
| Unresolved macro variable | `WARNING: Apparent symbolic reference X not resolved`, then a broken table name | `%put _user_`; check scope and quoting |
| `%eval` on a non-integer | "A character operand was found in the %EVAL function" | `%sysevalf` |
| `DROP`/`KEEP` in the wrong place | Columns missing from the output, or present when they should not be | `drop=`/`keep=` dataset options on the output |

## Debugging

The log is the debugger. In batch, `-log` writes it to a file; read every `NOTE:`, `WARNING:` and `ERROR:` line before looking at results, and put log scanning in CI. `NOTE: Invalid numeric data` and `WARNING: Character values have been converted to numeric values` are the two that silently change your numbers.

`options mprint mlogic symbolgen macrogen;` resolves the macro layer: `mprint` shows the generated code, `mlogic` traces `%if`/`%do`, `symbolgen` shows every `&var` substitution, `macrogen` shows the statements a `%macro` generates. Without them a macro bug is invisible.

`PUT _all_;` inside a DATA step writes every variable and value for the current row — the equivalent of a breakpoint print. `PUT 'marker' _n_= x=;` for targeted output. `%put _user_;` and `%put _automatic_;` for macro variables. The DATA step debugger (`data work.x / debug;`) single-steps the PDV but needs a windowing session; in batch you have `PUT` and nothing else.

After each step, assert the shape: `PROC CONTENTS` for columns and types, `PROC PRINT(obs=10)` for values, `PROC MEANS n nmiss` for counts. A step whose row count is not what you predicted is the bug, every time. `PROC COMPARE` against the last known-good dataset localises a regression to one step, and `out=` with `outnoequal` gives the differing rows. `ods trace on;` names output objects so `ODS SELECT`/`ODS OUTPUT` is not guesswork, and `PROC PRINTTO log=...` redirects the log mid-program. `SYSMSG()` and `SYSERR()` expose the last message and error flag, letting a step fail loudly instead of writing a broken dataset.

For a run you have to hand to someone else, wrap the diagnostic part so the evidence is separate from the output:

```sas
proc printto log='/out/diag_&sysdate9..log' new; run;
options mprint symbolgen fullstimer;
%include "/opt/study/02_transform.sas";
proc printto; run;                  /* restore the default log */

/* fail the job rather than leaving a partial output behind */
%if %sysfunc(getoption(errorabend)) ne ERRORABEND %then
  %put WARNING: errorabend is off; a failed step will not stop this run;
%if &syscc ne 0 %then %do;
  %put ERROR: conditional code &syscc set - see the log above;
  %abort cancel;
%end;
```

`&SYSCC` is the cumulative condition code for the session: 0 means nothing failed, 4 means warnings only, and anything at or above 8 means an error was issued. Checking it at the end of a driver is the closest Base SAS has to a test exit status, and it is what a scheduler needs in order to mark a run as failed.

The three tells: a conversion NOTE somewhere above the wrong number; a row count that does not match the input (`WHERE` versus `IF`, or a `MERGE` without a matching `BY`); and a `WARNING: Multiple lengths` or `Apparent symbolic reference` line, which means the value was truncated or the code was never what you thought.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `NOTE: Invalid numeric data, 'ABC', at line N column M.` | A character value could not convert to numeric; the row got missing | Fix the source or the informat; check `_ERROR_` and the raw value |
| `WARNING: Character values have been converted to numeric values at the places given by: (Line):(Column).` | Implicit conversion in a comparison or arithmetic | Convert explicitly; treat this warning as an error in review |
| `NOTE: Numeric values have been converted to character values ...` | Implicit conversion using `BEST12.`, so precision is lost | `put(x, best32.)` |
| `WARNING: Multiple lengths were specified for the variable X by input data set(s). This can cause truncation.` | `length` after `set`, or two inputs disagree on width | Declare `length` before `set`; use the longest width |
| `ERROR: Variable X not found.` | A typo, or a column a `DROP`/`KEEP` removed upstream | `PROC CONTENTS` on the input |
| `ERROR: File WORK.X.DATA does not exist.` | The previous step failed, or the dataset is in another library | Check the preceding log; confirm the libname |
| `ERROR: Libref X is not assigned.` | The `libname` never ran, or ran in another session | Put `libname` in `autoexec.sas` or the setup program |
| `ERROR: BY variables are not properly sorted on data set WORK.X.` | `by` used without `PROC SORT` | Sort first, or use `PROC SQL` |
| `ERROR: Physical file does not exist, /path/file.csv.` | Wrong path, or the file was never produced | Use an absolute path built from a root macro variable |
| `NOTE: The query requires remerging summary statistics ...` | A summary function and a detail column in one `SELECT` | Compute the summary in a subquery and join it explicitly |
| `ERROR 22-322: Syntax error, expecting one of the following: ;, ...` | A missing semicolon or quote, usually one line above where it reports | Check the previous statement's terminator |
| `WARNING: Apparent symbolic reference X not resolved.` | The macro variable does not exist in this scope, or sits inside single quotes | `%put _user_`; use double quotes; `%let` it first |
| `ERROR: The text prefix "xxx" is not defined.` | A format name is misspelled, or its catalog is not on `FMTSEARCH` | `proc catalog catalog=lib.formats; contents; quit;` and fix `fmtsearch` |
| `ERROR: Data set WORK.X is not sorted in ascending sequence.` | `MERGE`/`BY` after a step that changed the order, or a `WHERE` that broke it | Sort immediately before the step that needs it, not earlier |
| `WARNING: Limit set by ERRORS= option reached.` | The default `errors=20` stopped the step; the real error is the first one | Fix the first error; raise `errors=` only when you have read the log |
| `NOTE: Mathematical operations could not be performed ... result set to missing.` | A log, square root or divide on a non-positive value | Guard the operation; count the affected rows and report them |

## Performance

Cost in SAS is I/O and passes, in that order. Every DATA step reads a full dataset and writes a full dataset, so the number of passes is the primary cost driver — not the elegance of the code. Second is sorting: `PROC SORT` is O(n log n) with a full write, and a program that sorts the same table three times pays three times. Third is wasted width: a character variable declared `$200` for 12-character values costs 200 bytes per row on disk and in memory, on every pass.

Measure with `options fullstimer;`, which prints real and CPU time per step in the log and immediately shows the one step that is 90% of the run. `PROC SQL _METHOD` shows whether a query is doing a join, a remerge or a cartesian product. `PROC CONTENTS` shows size and the variable widths inflating it.

Wins in order:

1. Reduce passes. Do every derivation for a row in one DATA step instead of chaining five steps that each read and write the whole table.
2. Filter as early as possible with `WHERE` and `where=` dataset options; a `WHERE` that can use an index avoids reading the table at all.
3. Sort once and keep the sorted dataset; reuse `first.`/`last.` in the same step. Never `PROC SORT nodupkey` a large table to dedupe a small key.
4. Replace a lookup `MERGE` against a big table with a hash object: load the small table once, O(1) per row thereafter.
5. Right-size character variables from the data, and use `options compress=yes;` on large datasets — it costs CPU and saves far more I/O.
6. Create indexes for repeated keyed lookups, and use `PROC SQL`/`PROC MEANS` for aggregation, where the engine groups in C.
7. Use `PROC DS2` with `threads=` or move the workload to CAS when one machine is the limit.
8. Write only what you need: `keep=`/`drop=` on the output, and no intermediate nothing reads.

The optimisation that is a waste of time: hand-rolling aggregation in a DATA step with `retain` and `first.`/`last.` because it "avoids a sort". `PROC MEANS` or `PROC SQL` with a `CLASS`/`GROUP BY` is compiled and multi-threaded and usually faster than the DATA step that replaces it — and the DATA step version is where the missing-value and boundary bugs live. The real win is removing a pass, not rewriting the same pass by hand.

## Testing and CI

There is no test framework, so the test harness is a set of macros plus `PROC COMPARE`, and it is worth building once per project:

- A **golden-dataset** comparison per derivation step: `PROC COMPARE base=gold.x compare=work.x out=work.diff outnoequal criterion=0.0001;` then `%if &sysinfo ne 0 %then %abort cancel;`. Store the goldens in a read-only library and regenerate them deliberately, never as part of a run.
- A **shape assertion** after every step: row count, distinct key count, and null count on the columns that must be populated. This catches the failures `PROC COMPARE` cannot see because both sides are wrong.
- A **log gate** in CI: `grep -E '^(ERROR|WARNING)' *.log` fails the build. Add `options errorabend;` so a batch run stops at the first error instead of continuing with partial data.
- A **metadata check**: `PROC CONTENTS` output compared against an expected variable list, so a renamed column or a changed length is a build failure rather than a downstream mystery.

```bash
# a CI step that runs the driver and fails on any log finding
sas -sysin build/run_all.sas -log log/run_all.log -print out/run_all.lst || exit 1
if grep -E '^(ERROR|WARNING)' log/*.log; then echo "log findings"; exit 1; fi
```

## Where it hurts at scale

- **Cost.** SAS is licensed per core or per user, with modules priced separately. A Viya deployment is a Kubernetes platform with the operational cost that implies. This — not performance — is why so many organisations run a hybrid: SAS for the regulated reporting that must be validated, Python or SQL for everything upstream.
- **Portability.** `.sas7bdat` is readable by pandas and R, but the language has no open-source implementation. Moving a validated pipeline off SAS is a rewrite plus a re-validation, and the evidence is usually the expensive part, not the code.
- **Talent and hiring.** The population that knows SAS well is ageing and new graduates learn Python, so every SAS estate needs a documented style and review process — the next maintainer may be a contractor.
- **Single-machine ceiling on 9.4.** Scale-out means Viya, which means migrating libnames to caslibs, `WORK` to CAS sessions and procedures to actions, under a different cost model where data movement dominates.
- **Weak static checking.** Nothing type-checks a program before it runs, and most defects appear as log NOTEs rather than errors; assertions between steps plus a CI log gate are the compensating control. A large macro library is a program that writes programs, and debugging it needs `mprint`/`mlogic` plus a discipline about quoting that takes months to learn.

## Security

- **Code built from input is remote code execution.** SAS executes whatever program it is given, so any system accepting SAS code — a macro parameter, a stored process parameter, a web front end — is RCE by design. Fix: never build code from input; pass values as data in a dataset, or through `%superq`.
- **`PROC SQL` assembled with `cats()` of user text** is SQL injection into whatever library the session can reach. Fix: whitelist column and table names, `%bquote` for literals, and minimum permissions on the libname.
- **Credentials in plain text.** `options metauser=... metapass=...` or a password literal in a `.sas` file is committed to the repository. Fix: `PROC PWENCODE` (which only obfuscates — treat it as such), an `authdomain`, or metadata so the password is never in the code.
- **`libname` built from a user-supplied path** reads and writes outside the intended directory. Fix: assign libnames only from fixed configuration, and validate any path against an allowlist.
- **CSV and formula injection on export.** A value beginning `=`, `+`, `-` or `@` executes in the recipient's spreadsheet. Fix: strip or prefix those characters before writing delimited output.
- **Script injection in ODS HTML/RTF** when unescaped user text reaches the report. Fix: escape values, and never route raw input into `ODS TEXT`.
- **Sensitive columns in a shared library** are readable by anyone with the libref; a report-level filter is not a control. Fix: minimise at extract time and use library-level permissions.
- **Writable `SASAUTOS` directories.** An autocall macro is code that runs whenever its name is invoked, so a writable shared macro directory is a supply-chain hole. Fix: read-only, reviewed, version-controlled macro libraries.

## Formats, informats and dates

Formats and informats are the type system SAS does not otherwise have. An **informat** is how text becomes a value (`input(raw, yymmdd10.)`); a **format** is how a value becomes text (`put(d, date9.)`). Both are attached to columns in a dataset and travel with it, which is why a `PROC PRINT` can show `17MAR2025` while the stored value is `20133`.

The date rules that explain most date bugs:

- A **date** is a count of days since 01JAN1960. A **datetime** is seconds since 01JAN1960 00:00:00. A **time** is seconds since midnight. There is no timezone in any of them — SAS datetime values are naive, so a "local" timestamp from two regions is two different clocks in one column.
- `intnx('month', d, 0, 'b')` gives the month start, `'e'` the month end, `'s'` the same day of the month. The fourth argument is not optional in spirit: `intnx('month', d, 1)` without an alignment returns the same day next month, which is not what "next month" means to a reporting spec.
- `intck('month', a, b)` counts boundaries crossed, not whole months elapsed — `intck('month', '31JAN2025'd, '01FEB2025'd)` is 1. Use `intck('month', a, b, 'c')` for continuous counting when a spec means elapsed time.
- `yrdif(a, b, 'ACT/ACT')` is the day-count basis you must name explicitly; the default basis changed across SAS versions and silently differs from a treasury or clinical spec.
- A bare `'2025-03-17'd` date literal is not valid; that is a character string followed by a `d`. Use `'17MAR2025'd` or `mdy(3,17,2025)`.

```sas
/* build the formats once, in a catalog, and put the catalog on the search path */
libname proj '/opt/study';
options fmtsearch=(proj.formats work);

proc format library=proj.formats;
  value $region
    'N' = 'North'
    'S' = 'South'
    other = 'Unknown';
  value band
    low -< 0    = 'Negative'
    0           = 'Zero'
    0 <- 1000   = 'Low'
    1000 - high = 'High'
    .           = 'Missing';
  value dtmiss
    . = 'Not reported';
  /* a picture format: template for the rendered digits, no value change */
  picture money low-high = '000,000,009.99' (prefix='Rs ');
run;

/* read with an informat, write with a format, keep the raw text for audit */
data work.claims;
  length region_cd $1 amount_raw $20;
  infile '/data/raw/claims.csv' dsd firstobs=2 truncover;
  input member_id $ region_cd $ svc_date :yymmdd10. amount_raw $;
  amount = input(amount_raw, ?? best32.);   /* ?? suppresses the invalid-data note */
  format svc_date yymmdd10. amount money.;
run;
```

Two details in that step matter more than they look. The `:` modifier before an informat makes it **list-style**: it reads only as many characters as the field needs, instead of running into the next column. And `??` suppresses the "Invalid numeric data" note — legitimate only when you have already counted the bad rows with `cmiss()`/`not missing()` elsewhere; using it to silence a log is how bad numbers reach a submission.

`PROC FORMAT CNTLIN=` builds a format from a dataset, which is the only maintainable way to keep a 400-row code list:

```sas
data work.fmtin;
  set raw.code_list(keep=code label);
  retain fmtname '$codelist' type 'C';
  rename code = start label = label;
run;
proc format library=proj.formats cntlin=work.fmtin; run;
```

And `PROC FORMAT ... CNTLOUT=` goes the other way, which is how you diff a format catalog between releases — the only reliable way to answer "did the mapping change since the validated build".

One trap worth its own line: **`other=` does not catch missing values.** A character format with `other = 'Unknown'` still prints a blank for a blank input unless you add an explicit `' ' = 'Unknown'` (or `'' = ...`) entry, and a numeric format needs `. = 'Missing'`. Missing is a value, so it needs a range.

## Macro programming in depth

The macro facility is a text preprocessor with its own scoping, arithmetic and quoting rules. Treat it as a second language and it is manageable; treat it as string concatenation and it will produce programs that do not compile in ways the log does not explain.

**Scope.** A `%let` inside a macro is local to that macro invocation. `%global x;` before the `%let` makes it visible to the caller; `%local i;` declares a variable that must not leak. `%put _user_` lists user macro variables with their scope, `%put _automatic_` the read-only ones (`&SYSDATE9`, `&SYSTIME`, `&SYSERR`, `&SYSINFO`, `&SYSPARM`).

**The quoting functions are not decoration.** They control when the scanner resolves `&` and `%`:

| Function | Effect |
|---|---|
| `%str(...)` | Masks `& % ; ' "` at compile time so they are not triggers |
| `%nrstr(...)` | Same, but also blocks resolution of `&` and `%` — use it when the text must survive to a later pass |
| `%bquote(...)` | Masks unbalanced parentheses and quotes, leaves `&`/`%` live |
| `%superq(var)` | Returns the *value* of `var` with no further resolution — the safe way to pass arbitrary text |
| `%quote(...)` | Runtime equivalent of `%str` |

The rule that prevents most macro bugs: **any value that came from data, a filename or a user must go through `%superq` or `%bquote` before it is used in generated code.** A member name containing a space, a quote or a `%` will otherwise break the program at a point unrelated to the value.

**Arithmetic.** `%eval` is integer-only and truncates: `%eval(7/2)` is 3, and `%eval(&a / &b)` on character operands gives "A character operand was found in the %EVAL function". `%sysevalf` does floating point and has an optional conversion (`%sysevalf(&x > 100, boolean)` returns 1 or 0).

**Generating code is the point.** A macro that writes steps is the correct use; a macro that hides three joins behind one call is how a codebase becomes unreviewable.

```sas
/* run one report per region, and fail loudly if any region has no rows */
%macro report_regions(regions=N S E W, minrows=1);
  %local i r n;
  %let i = 1;
  %do %while (%superq(r) ne %str() or &i = 1);
    %let r = %scan(&regions, &i, %str( ));
    %if %superq(r) = %str() %then %goto done;

    proc sql noprint;
      select count(*) into :n trimmed from work.clean where region = "&r";
    quit;

    %if &n < &minrows %then %do;
      %put ERROR: region &r has &n rows, expected at least &minrows;
      %abort cancel;
    %end;

    ods pdf file="/out/region_&r..pdf" style=Journal;
    proc means data=work.clean n sum maxdec=2;
      where region = "&r";
      class product;
      var amount;
    run;
    ods pdf close;

    %let i = %eval(&i + 1);
  %end;
  %done:
%mend report_regions;

%report_regions(regions=N S E W, minrows=100);
```

Note `region_&r..pdf` — the doubled dot ends the macro reference and leaves the literal `.pdf`. Forgetting it produces `region_Npdf` and a file nobody finds. Note also that the `%if` compares with `%superq(r)`, and that `%goto` is used as a loop terminator because `%do %while` cannot test after the `%scan` returns empty without a second condition.

**Where the macro layer should stop.** Anything that manipulates data belongs in a DATA step or `PROC SQL`, not in a macro. The macro layer decides *which* programs run and with what parameters; it should not compute a sum, and it cannot compute a non-integer without `%sysevalf`. A macro longer than a screen is a program, and it should be reviewed as one, with `options mprint mlogic symbolgen macrogen;` on while it is being written.

Debugging a macro: `options mprint;` prints the generated code after resolution, `mlogic` traces `%if`/`%do` decisions with the resolved condition, `symbolgen` prints every `&var` substitution, `macrogen` prints the statements a `%macro` definition produces. Turn all four on, run, and read the generated code — the bug is almost always in what you generated, not in the macro.

## Interop with Python, R and databases

SAS is rarely alone. The doors, and what each one costs:

| Need | Mechanism | Cost to watch |
|---|---|---|
| Run Python in a SAS session | `PROC PYTHON` (9.4M6+, Viya) | Data crosses as a SAS dataset; the transfer is a full copy each way |
| Drive SAS from Python | `saspy` package, `SAS_session` | Same copy cost, plus a session per process |
| Run R | `PROC IML` with R, or `PROC R` on Viya | Version skew between the R install and the SAS release |
| Read `.sas7bdat` outside SAS | `pandas.read_sas`, `pyreadstat`, R's `haven` | Value labels and formats are lost; you get codes, not labels |
| Write delimited files for others | `PROC EXPORT ... dbms=csv` | Formula injection; strip leading `= + - @` |
| Read JSON | `libname j json '/path/x.json'` or `PROC JSON` | Nested arrays need `PROC JSON` with `map=`; the engine flattens |
| Query a database | `libname db odbc dsn=...` or `PROC SQL pass-through` | Push-down: an explicit `connect to odbc` sends the query to the database, a libname join may pull whole tables local |
| In-memory distributed tables | CAS libnames, `PROC CAS`, `PROC FEDSQL` | Loading is the expensive step, not querying |

The pass-through detail is the one that decides whether a job runs in minutes or hours:

```sas
proc sql;
  connect to odbc as remote (dsn=warehouse user=&u password=&p);
  create table work.claims as
  select * from connection to remote (
    select member_id, svc_date, amount
    from claims
    where svc_date >= '2025-01-01'
  );
  disconnect from remote;
quit;
```

The `select * from connection to remote (...)` form hands the inner query to the database verbatim. A libname-based join between a local dataset and a remote table cannot be pushed down, so SAS pulls the remote table into `WORK` first — which is how a 20-minute job becomes a six-hour one, and how a nightly run dies on a `WORK` disk quota.

The Python direction, in practice: `PROC PYTHON` is convenient inside an existing SAS program, but a pipeline that needs real Python library support (pandas versions, wheels, virtualenvs) is better run as Python with `saspy` on the other side, so the Python environment is the one the team already builds and tests. Either way, put the boundary at a file or a table, not at a row: a per-row callback across the boundary is two orders of magnitude slower than a batch.

## Validation and regulated delivery

If the SAS code produces a clinical submission table or a regulatory return, the code is the easy part. What gets audited is the trail from raw data to output, and it has to be reproducible by someone else.

- **Double programming.** A second, independent implementation (usually in R or a separate SAS program) is compared against the first with `PROC COMPARE`. Independence means a different author and a different method, not a copy with renamed variables.
- **The log is evidence.** One `.log` per program per run, archived with the run date and the input extract's checksum. A validation package without logs cannot show what executed.
- **Program headers.** Every program starts with a block recording purpose, author, SAS release and maintenance level, input datasets, output datasets and the change history. This is the cheapest audit control that exists and the one most often missing.
- **Traceability.** Each derived variable points at the spec line it implements — a comment with the SDTM or ADaM variable name and the rule number. A derivation with no reference is unreviewable six months later.
- **Version control of code and metadata.** Programs, format `CNTLOUT=` exports, macro libraries and the driver list are all versioned. A format catalog rebuilt by hand on the server is an uncontrolled change to the output.
- **Part 11-style controls.** Access control on the libraries, an attributable change history, and no shared login on the account that runs the submission jobs. In practice this means the batch runs under a service account, and the person who approved the change is recorded in the commit.

A shape assertion that belongs in every validated pipeline, because `PROC COMPARE` cannot catch it when both sides are wrong:

```sas
%macro assert_shape(ds=, rows=, key=);
  %local n;
  proc sql noprint;
    select count(*) into :n trimmed from &ds;
  quit;
  %if &n ne &rows %then %do;
    %put ERROR: &ds has &n rows, expected &rows;
    %abort cancel;
  %end;
  proc sql noprint;
    select count(*) into :n trimmed from (select distinct &key from &ds);
  quit;
  %if &n ne &rows %then %do;
    %put ERROR: &ds is not unique on &key (&n distinct of &rows rows);
    %abort cancel;
  %end;
  %put NOTE: &ds shape ok: &rows rows, unique on &key;
%mend assert_shape;

%assert_shape(ds=out.adae, rows=4211, key=USUBJID AEDECOD AESTDTC);
```

## Style and conventions

House style is not aesthetics here; it is what makes a 400-program study reviewable by someone who did not write it.

- **Names are lowercase with underscores**, no mixed case, because SAS is case-insensitive for names but not for values, and a `Member_ID` that becomes `member_id` in one step is a merge bug. Librefs are short and fixed (`raw`, `out`, `gold`), dataset names are prefixed by area (`adae_`, `dm_`), and every name is at most 32 characters — 8 for anything that must survive a transport to a V5 engine.
- **One program, one job, numbered.** `01_extract.sas`, `02_transform.sas`. The number is the run order, because SAS has no dependency graph.
- **Two-space indent, one statement per line, `run;` on its own line at column 1.** Column 1 is what makes a step boundary visible when you scan a log.
- **Comment blocks with `/* */` only**, never `* ... ;` statement comments — a `*` comment inside a macro can be scanned as an operator and fails in ways that point at the wrong line.
- **`length` statements grouped at the top of every DATA step**, in one block, before `set`. This is the single most valuable convention in the language.
- **Explicit `put`/`input` for every conversion.** No implicit conversion should survive review, and a `NOTE: Character values have been converted` line in the log is a defect, not a warning.
- **`where=` dataset options rather than `if` for subsetting.** It documents intent, can use an index, and does not load the rejected rows into the PDV.
- **`PROC SQL` in upper case for keywords**, `quit;` to terminate, and every join with an explicit `on` clause — a comma join is a cartesian product waiting for a data change.
- **No `X` command, no `SYSTASK`, no `%sysexec`** in anything that runs under the scheduler. It is a portability and security hole and the return code is almost never checked.
- **No `%goto` beyond loop termination.** `%if/%then/%do` covers the rest, and a `%goto` graph is untestable.
- **Every dataset written to a permanent library has a contract** in a comment or a data dictionary: grain, key, row count, and the columns downstream consumers depend on.

The layout of a DATA step that follows all of this:

```sas
data out.member_month;
  /* contract: one row per member per month; key member_id month; ~48k rows */
  length member_id $12 plan $8 region $2;
  retain running_total 0;
  set raw.claims(keep=member_id plan region svc_date amount
                 where=(svc_date between '01JAN2025'd and '31DEC2025'd));
  by member_id svc_date;

  if first.member_id then running_total = 0;
  running_total + amount;
  month = intnx('month', svc_date, 0, 'b');

  if last.member_id;
  format month yymmn6.;
  drop svc_date;
run;
```

The cost of ignoring the conventions is measurable: a program where `length` follows `set`, `if` replaces `where`, and conversions are implicit will produce correct numbers on the test extract and wrong numbers on the full one, with a log that contains the evidence nobody read.

## Review checklist

1. The log for this run has been read end to end, with no conversion, invalid-data, multiple-length or unresolved-symbol lines.
2. Every step terminates with `run;` or `quit;`, and `PROC SQL` uses `quit`.
3. Every `length` statement appears before the `set` that reads the variable.
4. Every `MERGE` has sorted input and a matching `by`; every `PROC SQL` join has an explicit condition.
5. Row counts are asserted between steps and match expectations.
6. Missing values are handled explicitly where arithmetic happens, and the count is reported, not assumed.
7. Informats and formats match the data: dates read with an informat and written with a format.
8. No implicit numeric/character conversion; every conversion is an explicit `input()` or `put()` with a width.
9. Long identifiers are character, not numeric.
10. Macro values that can contain special characters go through `%superq`/`%bquote`, and `%sysevalf` is used wherever the arithmetic is not integral.
11. No intermediate dataset in `WORK` that a later program needs; permanent libraries for anything reused.
12. No credential, password or connection string in the code, and no `PROC SQL` or macro built by concatenating external input.
13. The program header records the SAS release, maintenance level, Viya cadence version and the date last run.
14. Every output dataset has a documented contract: key, grain, row count and the columns consumers rely on.

## Primary sources and version checks

These are primary documentation and support-policy entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, option, procedure behaviour or security control, check the exact release and maintenance level of the target installation and record the version and date in the review. If an official source moves, locate its current canonical replacement rather than substituting a third-party summary.

- [SAS Help Center](https://documentation.sas.com/)
- [Base SAS Procedures Guide](https://documentation.sas.com/doc/en/pgmsascdc/v_060/proc/titlepage.htm)
- [Base SAS documentation and support](https://support.sas.com/en/software/base-sas-support.html)
- [SAS Viya platform release cadence and support policy](https://support.sas.com/en/technical-support/services-policies/sas-viya-platform.html)
- [SAS 9.4 and earlier releases support policy](https://support.sas.com/en/technical-support/services-policies/sas-94-earlier.html)
- [SAS Viya programming — developer portal](https://developer.sas.com/programming/sas_viya_programming)
