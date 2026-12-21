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
| Release cadence | Two lines. Base SAS 9.4 ships maintenance releases (9.4M9, TS1M9, generally available June 2025); Viya follows continuous delivery — a Stable version monthly as `yyyy.mm` and a Long-Term Support version about every six months |
| Where it is used | Regulated clinical trial reporting (CDISC SDTM/ADaM and submission tables), credit and market risk in banking, insurance pricing and reserving, national statistics agencies, and large mainframe ETL estates nobody has migrated |
| Licence model | Commercial, per-core or per-user, with modules licensed separately (SAS/STAT, SAS/ETS, SAS/ACCESS). This is the single biggest constraint on how the language is deployed |
| Portability | Programs are `.sas` text and SAS datasets are `.sas7bdat`, readable by pandas and R. There is no open-source implementation of the language, so code is portable only to another SAS installation |

## Snapshot

SAS has two data types and nothing else. **Numeric** is always an 8-byte IEEE double — there are no integers, so an account number longer than about 15 significant digits silently loses its last digits, and money accumulates binary rounding error. **Character** is fixed-width and blank-padded to its declared length, so `'a' = 'a   '` is true, `length()` disagrees with what you see, and trailing blanks are invisible until they break a join or a filename.

Missing is a value, not an absence. Numeric missing is `.`, plus the special missing values `.A`–`.Z` and `._`; character missing is a blank. Arithmetic propagates missing (`x + y` is `.` when either side is), while most functions ignore it (`sum(x, y)` returns the non-missing sum) — which is why those two forms disagree and why "the total is right except in three rows" is such a common bug report.

Execution is two-layered, and both layers matter. A **DATA step** is an implicit loop: the engine reads one row into the program data vector, executes your statements, writes the PDV out at the end of the step (or at `output`), then loops. Everything about `retain`, `first.`/`last.`, `_N_`, and output timing follows from that. A **PROC step** hands a dataset to a compiled procedure — `MEANS`, `SQL`, `REPORT` — which does its own thing in C and returns. The **macro facility** is a third layer that runs before either: it is pure text substitution, which is why a macro error surfaces as a syntax error in code you never wrote.

There is no real concurrency inside a step. Parallelism comes from CAS in Viya, `PROC DS2` with `threads=`, and multi-threaded PROCs. Programs are `.sas` text files run by the `sas` binary in batch, or inside SAS Studio, Enterprise Guide, or a Viya session.

Version reality as recorded on 2026-12-21: Base SAS 9.4M9 (TS1M9) went generally available in June 2025 with Standard Support running to 1 July 2030; 9.4M8 (January 2023) is supported to 1 February 2028, and 9.4M7 moved to Limited Support on 1 September 2025. Viya delivers Stable monthly and LTS roughly every six months, with Standard Support covering the current release plus three previous on either cadence — which forces a Stable customer to upgrade at least quarterly and an LTS customer at least every two years. SAS has announced that Viya releases move to a quarterly cadence in April 2027. Check the current release and the support matrix before pinning anything.

## History and versions

SAS began in 1966 as a statistical analysis system at North Carolina State and became the default tool for regulated statistics long before anyone called it a language. The lineage that matters today is short: SAS 9.4 is the on-premises line, still receiving maintenance levels; SAS Viya 3.x ran CAS with a SAS 9.4 client; and SAS Viya 4 (now branded simply "SAS Viya") is the cloud-native, Kubernetes-deployed platform where new development happens.

What that means in practice:

- **9.4 code runs on Viya, mostly.** Base SAS procedures, the DATA step and macro code are portable, but libnames pointing at a filesystem become caslibs, `WORK` becomes a CAS session's in-memory tables, and anything relying on the local filesystem, `X` commands or host-specific engines needs rewriting.
- **CAS changes the cost model.** On 9.4 the bottleneck is disk I/O and passes over data. On CAS the tables live in memory across workers, so the bottleneck becomes data movement and load time, and `PROC CAS`/CASL actions replace procedures for the heavy work.
- **Frozen corners.** `PROC DS2`, FedSQL and `PROC FCMP` are where the language grew real types and functions; they are underused and worth knowing when you need a `decimal` or `varchar` the DATA step cannot express. Support dates drive migrations: a 9.4M7 estate on Limited Support is a security and audit finding.

The practical version rule: record the SAS release, the maintenance level, and the Viya cadence version in the header comment of every program, because behaviour genuinely differs — format catalogs, UTF-8 session encoding, and CAS-enabled procedure defaults all changed across 9.4M5 through 9.4M9.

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
