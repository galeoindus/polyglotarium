# R

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm, functional-first and vectorised; dynamically typed with no scalar types (a "number" is a length-1 double vector); OO through S3, S4, R6 and the newer S7 |
| Runtime or VM | GNU R, a C and Fortran interpreter with a bytecode compiler and a JIT (`compiler::enableJIT`, level 3 on by default); no separate VM process, no standalone binary output |
| Current release | R 4.6 is the current series (one feature release each April, patch releases roughly quarterly) — check CRAN's front page for the exact version and its release notes |
| Package and build tool | `R CMD build` / `R CMD INSTALL`, driven by `devtools`; dependencies pinned by `renv` (or `pak` for install speed) |
| Test runner | `testthat` (3rd edition), run by `devtools::test()` or `testthat::test_local()`; `R CMD check` runs the suite, examples and vignettes |
| Linter | `lintr` (style and correctness lints); `R CMD check` for the things lintr cannot see |
| Formatter | `styler` (`style_pkg()`, `style_file()`), with the tidyverse style guide as the default |
| Debugger | `browser()`, `debug()`/`debugonce()`, `traceback()`, `options(error = recover)`; `R -d gdb` when the crash is in C |
| Profiler | `profvis` over `Rprof()`, `bench::mark()` for micro-benchmarks with allocation counts, `lobstr::obj_size()` for memory |
| Release cadence | Feature release each April; patch releases (`4.6.1`, `4.6.2`) through the year for bugs; CRAN mirrors carry binaries for Windows and macOS within days |
| Where it is used | Statistics and clinical reporting, Bioconductor bioinformatics, econometrics and actuarial work, Quarto and R Markdown reporting, Shiny dashboards, and the analysis layer of data pipelines |
| Documentation | CRAN manuals (`R-exts`, `R-ints`, `R-lang`), `?topic` and `help()` locally, `vignette()`, and pkgdown sites for packages |
| Concurrency | Single-threaded interpreter; process-level parallelism via `parallel` (`mclapply` on Unix, PSOCK clusters everywhere) or `future`/`furrr`; BLAS and `data.table` thread internally |
| Interop | `.C`/`.Call` and `Rcpp`/`cpp11` for C and C++, `extendr` for Rust, `DBI` for databases, `reticulate` to call Python |

R is a language for interactive data analysis that was also designed as a statistics language with first-class missing values, lazy argument evaluation and copy-on-modify semantics. Those three design decisions account for most of what surprises engineers arriving from Python or Julia: `NA` is a value, not an exception; a function's arguments are not evaluated until used; and `x$y <- 1` on a shared object copies the whole object unless you know which objects are exceptions.

## Snapshot

Every value is a vector, and every operation is a function call, so `1 + 1` dispatches a method (`+.double`) and `[` is a generic. There are no scalars: `x <- 1` creates a length-1 double vector, and `length(x)` is `1`, not an error.

Objects use copy-on-modify semantics. Assignment and argument passing do not copy; the first modification does. So `f(big)` is free, but `f <- function(d) { d$col[1] <- 0; d }` copies the whole frame. The exceptions — genuinely mutable, modified in place — are environments, R6 and Reference Class instances, and `data.table` objects mutated with `:=` or `set*()`. Everything else, including every base `data.frame` and every tibble, pays for a copy on first write. R tracks how many names point at an object (reference counting in `NAMED`/`REFCNT`) and copies when a modification would be visible through another name; this is why a function that modifies its argument does not affect the caller's copy.

Missingness is three-valued and typed: `NA` is logical, and there are `NA_integer_`, `NA_real_`, `NA_character_`, `NA_complex_`. `NULL` is absence (a zero-length object, not a value), and `NaN` is a numeric `NA` that also answers `is.nan()`. `NA` propagates through comparisons — `NA == NA` is `NA`, not `TRUE` — which is the single most common source of silently wrong answers in the language. `is.na()` is the only correct test; `anyNA()` is the fast check.

Factors are integers with a `levels` attribute and a `class`. `as.numeric(f)` returns the level codes, not the labels or the original numbers, and comparing a factor to a string that is not a level yields `NA` rather than `FALSE`. Since R 4.1.0 `as.numeric()` on a factor warns when levels are lost in a conversion, but the code-not-value trap is unchanged. Keep factors when you need the level set (modelling, ordering, empty categories in a plot) and convert to character at every other boundary.

Code runs as `Rscript file.R`, as `source("file.R")` inside a session, or as an installed package validated by `R CMD check`. Base R and the tidyverse are two dialects with different evaluation rules — non-standard evaluation, `[` vs `filter()`, `$` vs `.data[[]]` — and the right move in an existing file is to match the dialect already there rather than converting it halfway.

## Language tour

A complete script: a pure function that takes a data frame and returns one, a `main()` that parses arguments, explicit column types on read, and a guard so the file does not execute when sourced.

```r
#!/usr/bin/env Rscript
# reorder.R -- read an inventory CSV, write the shortfall report.

reorder_report <- function(items) {
  stopifnot(
    is.data.frame(items),
    all(c("sku", "on_hand", "reorder_point", "unit_cost_paise") %in% names(items))
  )
  items$shortfall <- pmax(0L, items$reorder_point - items$on_hand)
  items <- items[items$shortfall > 0L, , drop = FALSE]
  items$value_paise <- items$shortfall * items$unit_cost_paise
  out <- items[order(-items$shortfall, items$sku), , drop = FALSE]
  out[, c("sku", "shortfall", "value_paise"), drop = FALSE]
}

read_inventory <- function(path) {
  readr::read_csv(
    path,
    col_types = readr::cols(
      sku = readr::col_character(),
      on_hand = readr::col_integer(),
      reorder_point = readr::col_integer(),
      unit_cost_paise = readr::col_double()
    )
  )
}

main <- function(argv) {
  if (length(argv) < 1L) {
    stop("usage: reorder.R <inventory.csv> [report.csv]", call. = FALSE)
  }
  input <- argv[[1L]]
  output <- if (length(argv) >= 2L) argv[[2L]] else "reorder.csv"

  report <- reorder_report(read_inventory(input))
  readr::write_csv(report, output)
  message(sprintf("wrote %d rows to %s", nrow(report), output))
  invisible(report)
}

if (sys.nframe() == 0L) {
  main(commandArgs(trailingOnly = TRUE))
}
```

Points that a reviewer will otherwise raise:

- `stopifnot()` at the top is the whole type system in one call. It fails with the offending expression printed, which is worth more than a stack trace in a language with no compiler.
- `drop = FALSE` on both subsets. `items[items$shortfall > 0L, ]` silently becomes a vector when exactly one column survives, and the next `$` fails with a confusing message.
- `order(-items$shortfall, items$sku)` is the base-R sort. Note the unary minus: it works on numeric and breaks on character, which is why `order()` accepts `decreasing =` per key instead.
- `sys.nframe() == 0L` distinguishes "run as a script" from "sourced by a test", so `source("reorder.R")` defines the functions without executing `main()`.

Vector semantics in five lines, because they explain most R code you will read:

```r
x <- c(1, 2, NA, 4)
x * 2                 # c(2, 4, NA, 8) — NA propagates, no error
x[x > 1]              # c(2, NA, 4) — a logical index keeps NA positions
sum(x)                # NA; sum(x, na.rm = TRUE) is 7
seq_along(x)          # 1 2 3 4 — never 1:length(x)
length(list())        # 0; 1:0 is c(1, 0), which is the classic two-iteration bug
```

## Project structure

```text
mypkg/
  DESCRIPTION            package metadata: version, deps, license — the build reads this
  NAMESPACE              exports/imports; generated by roxygen2, never hand-edited
  R/                     one function per file, filename matches the function
  man/                   .Rd docs, generated from roxygen comments by devtools::document()
  src/                   C/C++ for Rcpp, with src/Makevars
  data/                  .rda datasets, documented in R/data.R
  data-raw/              scripts that build data/ — kept out of the build via .Rbuildignore
  inst/                  anything installed verbatim (templates, extdata, CITATION)
  tests/testthat/        test-*.R files, one per R/ file
  tests/testthat/_snaps/ recorded output for expect_snapshot(), reviewed in diffs
  tests/testthat.R       three-line shim that runs the suite under R CMD check
  vignettes/             .Rmd/.qmd long-form docs
  .Rbuildignore          what must not ship (data-raw, dev scripts, CI config)
  _pkgdown.yml           site config, if the package publishes documentation
  renv.lock              exact package versions plus hashes
```

An analysis project, which is not a package and should not pretend to be:

```text
project/
  _quarto.yml            or a single report.qmd; the render entry point
  R/                     functions the documents source — no side effects, no library() calls at top level
  data/raw/              never written to; treat as read-only input
  data/derived/          everything the pipeline produces; safe to delete and rebuild
  scripts/01-ingest.R    numbered, idempotent, run in order or driven by {targets}
  output/                rendered reports and figures
  renv.lock              the environment the report was produced in
  README.md              how to restore the environment and re-run in one command
```

Three misplacements cause most of the pain. Analysis scripts dropped into `R/` of a package: everything in `R/` is loaded as package code, so a top-level `library()` or a `read.csv()` there runs at load time and fails `R CMD check`. Reports committed inside the package instead of a separate `reports/` tree, which then get installed into `library/` and fail the size check. And `setwd()` at the top of a script, which makes every relative path depend on where the script was launched from — the fix is `here::here()` and project-relative paths everywhere.

## Toolchain

```bash
# create a package (writes DESCRIPTION, NAMESPACE, R/, man/)
Rscript -e 'usethis::create_package("mypkg")'
Rscript -e 'usethis::use_testthat(3); usethis::use_roxygen_md(); usethis::use_mit_license()'

# dependencies: renv per project, or a plain library
Rscript -e 'renv::init()'          # writes renv.lock + renv/activate.R
Rscript -e 'renv::snapshot()'      # record what is installed now
Rscript -e 'renv::restore()'       # rebuild the library from renv.lock on another machine
Rscript -e 'renv::status()'        # what is out of sync — run this before every commit
Rscript -e 'install.packages(c("dplyr","testthat"))'
Rscript -e 'devtools::install_dev_deps()'   # installs what DESCRIPTION lists in Suggests
Rscript -e 'pak::pkg_install("dplyr")'      # parallel installer, much faster on a cold library

# load without installing, regenerate docs, then build and install
Rscript -e 'devtools::load_all()'
Rscript -e 'devtools::document()'                      # roxygen -> man/ + NAMESPACE
R CMD build .                                          # -> mypkg_0.1.0.tar.gz
R CMD INSTALL --preclean mypkg_0.1.0.tar.gz

# test
Rscript -e 'devtools::test()'
Rscript -e 'testthat::test_local()'
Rscript -e 'testthat::test_file("tests/testthat/test-parse.R")'
Rscript -e 'testthat::snapshot_accept("parse")'         # after an intended output change
Rscript -e 'covr::package_coverage()'

# lint, format, full check (check runs tests, examples, and doc consistency)
Rscript -e 'lintr::lint_package()'
Rscript -e 'styler::style_pkg()'
R CMD check --as-cran mypkg_0.1.0.tar.gz
_R_CHECK_FORCE_SUGGESTS_=false R CMD check mypkg_0.1.0.tar.gz   # when a Suggests is unavailable
Rscript -e 'devtools::check_win_devel()'    # Windows check on CRAN's builder, before submission
Rscript -e 'pkgdown::build_site()'          # render the docs site the package publishes

# run a script, and run it with warnings promoted to errors
Rscript script.R
Rscript -e 'options(warn = 2); source("script.R")'
R --vanilla -f script.R                     # no .Rprofile, no saved workspace: reproduces cleanly

# debug and profile
Rscript -e 'options(error = recover); source("script.R")'
R -d gdb                                    # then: run, and bt on a crash
Rscript -e 'profvis::profvis(source("script.R"))'   # interactive: opens the viewer in RStudio
Rscript -e 'Rprof("r.out"); source("script.R"); Rprof(NULL); print(summaryRprof("r.out"))'
```

R has no static type checker in the mypy sense. What stands in for one: `R CMD check` (undefined globals, S3 method consistency, undocumented arguments, example failures), `stopifnot()` and `checkmate`/`assertthat` at function boundaries, `vctrs` for size and type stability in your own vector functions, and `rlang::arg_match()` for enumerated string arguments. `R CMD check` will flag `no visible binding for global variable 'x'` in tidyverse code that uses bare column names — the fix is `.data$x` or `utils::globalVariables()`, not suppression via `options`.

## Idioms that matter

- Vectorise, and when you cannot, iterate with a fixed return type: `vapply(x, f, numeric(1))` fails loudly on a shape change, `sapply` silently returns a matrix or a list. The apply family is still an R loop; it buys clarity, not speed.
- Never test missingness with `==`. `NA == NA` is `NA`, so `if (x == NA)` is an error and `df[df$x == NA, ]` is garbage. Use `is.na()`, `anyNA()`, or `which()` to drop `NA` positions from a logical index.
- Keep length arithmetic honest: `seq_along(x)` and `seq_len(n)`, never `1:length(x)`, which is `c(1, 0)` for an empty vector and silently runs the body twice.
- Convert factors to character at the boundary unless you need the level set: `as.numeric(f)` returns level codes, not the underlying numbers, and a factor compared to a plain string yields `NA` rather than `FALSE`.
- Index deliberately: `df[i, j, drop = FALSE]` keeps a data frame, `[[` extracts one element and never partial-matches, `$` on lists and data frames does partial-match (`df$col` finds `df$column`) — a typo that returns the wrong column instead of an error. `options(warnPartialMatchDollar = TRUE)` turns it into a warning.
- Assign into preallocated storage, never grow: `out <- vector("list", n)` then `out[[i]] <- ...`. Growing with `c()` or `rbind()` in a loop reallocates and copies every element on every iteration.
- Reach for `data.table` when you need mutation without a copy: `setDT(df)`, `setorder(dt, -x)`, and `:=` modify in place. This is the one place in ordinary R where you are not paying for a copy.
- Know what a function receives: arguments are promises evaluated on first use, so an unused expensive argument costs nothing, and `substitute()`, `match.arg()` and `missing()` are the argument-inspection trio. Validate at the top with `stopifnot()` or `rlang::arg_match()`.
- Clean up with `on.exit(..., add = TRUE)` rather than a trailing statement; it runs on error too, which is what you want for `par()` restore, temp-file removal and DB disconnect.
- Superassignment `<<-` walks up the enclosing environments and mutates state that is not in the function's scope. It is legitimate for closures and caches, and a defect everywhere else — prefer returning a value.
- In tidyverse code, quote columns with `{{ }}` in functions and `.data[["col"]]` in package code; bare `df$col` inside `dplyr` verbs is non-standard evaluation and `R CMD check` will flag it as an undefined global.
- Seed explicitly for anything stochastic, and record the generator: `set.seed(42, kind = "Mersenne-Twister", normal.kind = "Inversion", sample.kind = "Rejection")`. `sample()` changed its algorithm in R 3.6, so reproducing pre-2019 results needs `RNGversion("3.5.0")` first.

## Base R, the tidyverse and data.table

Three dialects, one language. The choice is per project, not per file, and converting a working file to another dialect is churn that reviewers rightly reject.

Base R is always available, has zero dependencies, and its `[` is the only subsetting that works identically on vectors, matrices, arrays, lists and data frames. It is the right choice for packages with no dependency budget, for anything that must run on a locked-down server, and for code that manipulates matrices.

```r
# base: group means without a package
agg <- aggregate(value ~ group, data = df, FUN = mean)
means <- tapply(df$value, df$group, mean)          # named vector, no data frame
df$rank <- ave(df$value, df$group, FUN = rank)     # a column, aligned to rows
```

The tidyverse is a set of packages sharing a grammar: `dplyr` for verbs, `tidyr` for reshaping, `purrr` for functional iteration, `readr`/`haven`/`arrow` for I/O, `ggplot2` for graphics, and `stringr`/`forcats`/`lubridate` for the awkward types. It reads best in exploratory analysis and in reports a human will read, and it is a poor fit for a package with a small dependency budget, since `dplyr` alone pulls in a dozen packages.

```r
library(dplyr, warn.conflicts = FALSE)
report <- df |>
  filter(!is.na(value)) |>
  group_by(group) |>
  summarise(mean = mean(value), n = n(), .groups = "drop") |>
  arrange(desc(mean))
```

`data.table` is the third dialect and the only one built around reference semantics. Its syntax is `dt[i, j, by]`, where `i` filters, `j` computes and `by` groups — and `:=` in `j` adds columns in place.

```r
library(data.table)
dt <- as.data.table(df)
dt[!is.na(value), .(mean = mean(value), n = .N), by = group]   # no copy of dt
dt[, rank := frank(-value), by = group]                         # in place, no assignment
setorder(dt, -value)                                            # in place, no copy
```

Rules that keep a mixed codebase sane: pick one dialect for data manipulation in a given package and document it in the README; do not pass a `data.table` into `dplyr` verbs that expect a copy (a `:=` inside a `dplyr` pipeline will modify the caller's object); and when you hand a `data.table` to someone who expects a `data.frame`, `setDF()` or `as.data.frame()` it explicitly, because `[` behaves differently on the two classes for the same-looking code.

## Common tasks, with code

Grouped summary in the two dialects you are most likely to be writing:

```r
# dplyr — reads best, copies once
df |> dplyr::summarise(mean = mean(value, na.rm = TRUE), n = dplyr::n(), .by = group)

# data.table — fastest on large frames, mutates in place
dt[, .(mean = mean(value, na.rm = TRUE), n = .N), by = group]
```

A function that fails loudly instead of returning something the wrong shape:

```r
safe_mean <- function(x, what = c("value", "count")) {
  what <- rlang::arg_match(what)
  if (!is.numeric(x)) {
    stop(sprintf("`x` must be numeric, not %s", class(x)[[1]]), call. = FALSE)
  }
  if (all(is.na(x))) {
    return(NA_real_)            # documented, and the same type as a real answer
  }
  mean(x, na.rm = TRUE)
}
```

Error handling that does not lose the original condition:

```r
read_or_default <- function(path, default = data.frame()) {
  tryCatch(
    readr::read_csv(path, show_col_types = FALSE),
    error = function(e) {
      warning(sprintf("could not read %s: %s", path, conditionMessage(e)), call. = FALSE)
      default
    },
    finally = message("attempted: ", path)
  )
}
```

A `testthat` file a reviewer would accept — boundaries, not just the happy path:

```r
test_that("reorder_report keeps only shortfalls and sorts by size", {
  items <- data.frame(
    sku = c("A-1", "B-2", "C-3"),
    on_hand = c(2L, 9L, 0L),
    reorder_point = c(10L, 3L, 5L),
    unit_cost_paise = c(15000, 500, 100)
  )
  out <- reorder_report(items)

  expect_s3_class(out, "data.frame")
  expect_named(out, c("sku", "shortfall", "value_paise"))
  expect_equal(out$sku, c("A-1", "C-3"))     # B-2 has no shortfall
  expect_equal(out$value_paise, c(120000, 500))
})

test_that("reorder_report rejects a frame with missing columns", {
  # stopifnot() reports the failing expression, not a friendly message
  expect_error(reorder_report(data.frame(sku = "A-1")))
})

test_that("reorder_report survives an empty frame", {
  empty <- data.frame(
    sku = character(), on_hand = integer(),
    reorder_point = integer(), unit_cost_paise = numeric()
  )
  expect_equal(nrow(reorder_report(empty)), 0L)
})
```

```r
items <- readr::read_csv(
  "inventory.csv",
  col_types = readr::cols(.default = readr::col_character())   # parse nothing implicitly
)
items$on_hand <- as.integer(items$on_hand)                      # then convert on purpose

readr::write_excel_csv(report, "report.csv")   # UTF-8 BOM, so Excel reads non-ASCII correctly
```

Reshaping and joining, which is where most data bugs are born:

```r
long <- tidyr::pivot_longer(wide, cols = starts_with("m"), names_to = "month", values_to = "value")
joined <- dplyr::left_join(a, b, by = c("sku" = "item_code"))   # different names, one key
stopifnot(!anyDuplicated(b$item_code))                          # prove the join cannot fan out
```

That `stopifnot(!anyDuplicated(...))` is the highest-value line in any join: a left join against a non-unique key silently multiplies rows, and every total downstream is then wrong with no error anywhere.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `1:length(x)` on an empty vector | Loop body runs twice with indices 1 and 0 | `seq_along(x)` / `seq_len(n)` |
| `sapply` simplifying to a matrix or list | Downstream `==` and `sum()` give nonsense or an error | `vapply(x, f, numeric(1))` or `purrr::map_dbl` |
| `NA` inside a logical index | Rows of `NA` in the result, or "missing value where TRUE/FALSE needed" | `which()`, `!is.na()`, `tidyr::drop_na()` |
| `if (x)` where `x` has length > 1 | "the condition has length > 1" | `if (any(x))` / `if (all(x))` — decide which you mean |
| Factor used as a number | Means computed over level codes 1, 2, 3 | `as.numeric(as.character(f))`, or `as.numeric(levels(f))[f]` |
| `T` and `F` used as booleans | Everything breaks after `T <- 0` somewhere upstream | Always `TRUE` / `FALSE` |
| Partial matching on `$` | Silently the wrong column | Exact names, `[[`, `options(warnPartialMatchDollar = TRUE)` |
| Growing a vector with `c()` in a loop | Quadratic time, minutes where seconds were expected | Preallocate and fill by index |
| `df[, "col"]` dropping to a vector | `nrow()` returns `NULL`, later code misbehaves | `df[, "col", drop = FALSE]` |
| `setwd()` in a script | "cannot open file" on any other machine | `here::here()` and project-relative paths |
| Float equality | The comparison is never true | `isTRUE(all.equal(a, b))`, `dplyr::near()`, a tolerance |
| Implicit conversion in `read.csv` | A ZIP code or ID column becomes numeric and loses leading zeros | `colClasses = "character"` / `readr::cols(.default = col_character())` |
| `tryCatch` that swallows | A failure becomes a missing row | Re-raise with `stop()`, or log and mark the row |
| Left join against a non-unique key | Row count multiplies; every total downstream is wrong | `stopifnot(!anyDuplicated(key))` before the join |
| `data.table` passed into `dplyr` verbs | A `:=` modifies the caller's object | Convert with `as.data.frame()`, or keep dialects separate |

## Debugging

- `traceback()` after any error prints the call stack; in RStudio it is already in the console. This is the first thing to run, always.
- `options(error = recover)` drops you into the failing frame with the workspace intact — the single most useful setting in the language. `options(error = traceback)` for non-interactive runs; `dump.frames(to.file = TRUE)` for a post-mortem after a batch job.
- Inspect before operating. `str(x)` is the highest-value single call in R: type, dimensions and first elements. Then `class()`, `typeof()`, `length()`, `dim()`, `attributes()`, and `lobstr::obj_size()` when memory is the question.
- `options(warn = 2)` converts warnings to errors, so "NAs introduced by coercion" stops the script at the line that caused it instead of scrolling past. `withCallingHandlers(warning = function(w) ...)` when you need the warning's context rather than a stop.
- Reproduce outside the IDE: `R --vanilla -f script.R` removes `.Rprofile`, a restored `.RData` and RStudio state in one step. If the bug vanishes, the environment was the bug, and `sessionInfo()` belongs in the report.
- For C/C++ crashes: `R -d gdb` (then `run`, `bt`) or `R -d valgrind`; install the debug symbols or the backtrace is unreadable. `R CMD check --use-valgrind` for package memory errors.

The three tells: an object whose `str()` disagrees with what the code assumes (list where a vector was expected, matrix where a frame was expected); an error inside a pipe whose real cause is two verbs above; and a length or `NA` problem, which shows up as "condition has length > 1" or a result of length 0 rather than as a wrong number.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `object of type 'closure' is not subsettable` | You indexed a function — usually `df` where `df()` was meant, or a name collision with a base function | Check `class()`; rename the variable |
| `object 'x' not found` | Scoping: `x` is not in this frame or any parent, or a typo | `ls()` in the frame; check for a missing `library()` |
| `undefined columns selected` | The column name does not exist — often a factor/character mismatch or a typo | `names(df)`; use `[[` with a variable |
| `non-numeric argument to binary operator` | A factor, character or list where a number was expected | `str()` both operands; `as.numeric(as.character(x))` |
| `the condition has length > 1` | `if` given a vector | `any()`, `all()`, or `ifelse()` / `dplyr::case_when()` |
| `missing value where TRUE/FALSE needed` | The condition evaluated to `NA` | `isTRUE()` / `is.na()` guard before the branch |
| `cannot open file 'x': No such file or directory` | Wrong working directory, or the file was never produced | `here::here()`; `getwd()`; check the previous step wrote it |
| `could not find function "f"` | Package not attached, a typo, or the package is not installed | `library(pkg)`; `pkg::f()`; `find.package()` |
| `Error in eval(predvars, data, env): object 'y' not found` | A model formula names a column that is not in `data` | `names(data)`; build the formula with `reformulate()` |

## Performance

Cost in R is dominated by three things, in this order: copies caused by copy-on-modify (a 1 GB frame passed into a function that modifies one cell costs 1 GB), interpretation overhead of an R-level loop body (microseconds per iteration, so a million-iteration loop is seconds of pure overhead), and the slow generic `[` on data frames, which walks columns on every call.

Measure first, and measure the right thing: `profvis()` for wall-clock attribution including the call stack, `bench::mark()` for comparing implementations with allocation and GC counts, `Rprof()` + `summaryRprof()` for non-interactive runs, and `lobstr::obj_size()` / `tracemem()` when the question is memory rather than time.

Memory behaves like time here: an object copied once per iteration shows up as time inside the garbage collector rather than inside your function. `gc(reset = TRUE)` before the suspect block and `gc()` after it reports what was allocated, which separates "this is slow" from "this is allocating 40 GB a second".

Wins in order:

1. Replace the loop with a vectorised expression or a `vctrs`-based verb. This is 10-100x and is almost always available.
2. Use `data.table` for group-by, join and update-in-place work: `setkey`, `dt[, .(s = sum(x)), by = g]`, and `:=` avoid both the copy and the per-group R call.
3. Preallocate and assign by index instead of `c()`/`rbind()` in a loop; if you must accumulate, build a list and `do.call(rbind, ...)` or `data.table::rbindlist()` once.
4. Read and write with `data.table::fread`, `vroom` or `arrow::read_parquet` instead of `read.csv`; parse once into a binary columnar format and reload that.
5. Replace `%in%` against a long vector with a keyed join or `match()` on a hash — `%in%` is linear per element, a keyed join is not.
6. Keep integers as integers and avoid accidental `as.data.frame` conversions in hot paths; integer columns halve memory and comparison cost.
7. Parallelise at the process level only after 1-6: `future.apply::future_lapply` with `plan(multisession)` (portable) or `parallel::mclapply` (Unix fork, no Windows).

## Reproducibility

Three separate problems wear this name, and they need three separate fixes.

**Package versions.** `renv` writes `renv.lock` with exact versions and hashes, `renv::restore()` rebuilds a project library from it, and `renv::status()` tells you whether the lockfile and the library agree — run it in CI and fail the build on a non-clean status. Commit `renv.lock`, `renv/activate.R` and `renv/settings.json`; do not commit the library itself. For a project that cannot rebuild from source, snapshot binaries with a dated CRAN mirror (Posit Package Manager's CRAN snapshots are the standard way to pin "CRAN as of 2026-11-01").

**The environment under R.** Record `sessionInfo()` in every artefact, and pin the four things that quietly change results: the R version, the BLAS/LAPACK build (a different OpenBLAS thread count changes the last digits of matrix results), the locale (`Sys.setlocale("LC_COLLATE", "C")` if sort order matters, because collation changes `sort()` and therefore every `order()`-dependent join), and the timezone (`Sys.setenv(TZ = "UTC")` in scripts, and `lubridate::with_tz()` at the edges).

**The random number stream.** `set.seed()` alone is not enough to reproduce a result across versions: `sample.kind` changed in R 3.6 and `RNGkind()` defaults can move. Pin all three kinds explicitly, and use `withr::with_seed()` inside tests so a seed does not leak between test files.

```r
set.seed(2026, kind = "Mersenne-Twister", normal.kind = "Inversion", sample.kind = "Rejection")
# reproducing a pre-3.6 result:
suppressWarnings(RNGversion("3.5.0")); set.seed(2026)
```

A pipeline that reruns from scratch in one command is the only reproducibility claim that survives a deadline: numbered scripts in `scripts/`, or a `{targets}` plan (`tar_make()`) that records what was built from what. If the analysis takes four hours to rerun, nobody will rerun it, and the results will drift.

## Security

- `eval(parse(text = ...))` on anything that came from a file, a request or a config is arbitrary code execution in your process. Fix: a whitelist of allowed operations, or `str2lang()` plus an explicit switch; never `parse()` user input.
- `system()` / `system2()` built by `paste()` injects shell metacharacters from any interpolated value. Fix: pass `args = c(...)` as a vector with `system2()`, never concatenate into `command`.
- `source()` and `load()` of an untrusted `.R`/`.rda` execute or restore attacker-controlled content, and `readRDS()` of untrusted input is equally unsafe. Fix: treat data files as data — `readr`, `jsonlite`, `arrow` — and never `source()` a downloaded script.
- Unpinned dependency installation: `install.packages()` from a moving mirror, or `remotes::install_github()` of a branch, is a supply-chain path into production. Fix: commit `renv.lock` with hashes, restore from it in CI, and review new dependencies.
- Path traversal: `file.path(dir, user_name)` with `../` in `user_name` writes outside the intended directory. Fix: `basename()` the component, then check `normalizePath(path)` still starts with the base directory.
- Secrets in `.Rprofile`, a committed `.Renviron`, or hard-coded in a script. Fix: `.gitignore` both files, read `Sys.getenv()`, use `keyring` for local secrets, and rotate anything already committed.

## Testing and CI

`testthat` third edition is the default: `test_that("...", { ... })` blocks, `expect_*()` assertions, snapshot tests for printed output and errors. One test file per `R/` file, named after the function it covers (`test-reorder.R` for `R/reorder.R`), so the mapping is obvious when a test fails.

```r
# tests/testthat/test-reorder.R
test_that("empty input returns an empty report, not an error", {
  empty <- data.frame(
    sku = character(), on_hand = integer(),
    reorder_point = integer(), unit_cost_paise = numeric()
  )
  expect_no_error(reorder_report(empty))
  expect_equal(nrow(reorder_report(empty)), 0L)
})

test_that("all-NA input is handled explicitly", {
  items <- data.frame(
    sku = c("A-1", "B-2"), on_hand = c(NA_integer_, 5L),
    reorder_point = c(3L, 3L), unit_cost_paise = c(100, 100)
  )
  expect_true(anyNA(reorder_report(items)$shortfall))
})
```

The three shapes that break R code and belong in every test file: empty input, all-`NA` input, and single-row input. Add a fourth for anything with a join — a duplicated key.

```bash
# local, the loop you actually run
Rscript -e 'devtools::test()'
Rscript -e 'devtools::check()'          # build + install + tests + examples + vignettes

# what CRAN will run, and the closest local approximation
R CMD build .
R CMD check --as-cran mypkg_0.1.0.tar.gz
Rscript -e 'devtools::check_win_devel()'   # Windows, on CRAN's builder
```

## Review checklist

1. No `1:length(x)`, no `1:nrow(x)` — `seq_along` / `seq_len` only.
2. Every `NA` is handled explicitly; no `==` comparison against `NA`; no `if (x)` where `x` could be length 0 or > 1.
3. `vapply` or a typed `map_*` wherever `sapply` was tempting.
4. Factors are converted deliberately, and `as.numeric` is never applied to a factor without going through `as.character`.
5. No `setwd()`, no `attach()`, no `<<-` outside a closure; paths go through `here::here()`.
6. Every stochastic call is preceded by an explicit `set.seed()` with `RNGkind` pinned, and any comparison of doubles uses a tolerance.
7. No object growth in a loop: preallocation, or a single `rbindlist` at the end.
8. `str()`-level assumptions hold: functions check `length`/`class`/`dim` of their inputs, or use `stopifnot()`.
9. Tests cover empty input, all-`NA` input and single-row input.
10. `renv.lock` is committed and current (`renv::status()` clean); no `install.packages()` in package code.
11. `lintr::lint_package()` and `styler::style_pkg()` are clean, and `R CMD check --as-cran` has no `WARNING` or `NOTE` you have not read.
12. No `eval(parse())`, no `paste()`-built shell command or SQL, and no secret in a tracked file.

## Primary sources and version checks

- [R manuals (R-lang, R-exts, R-ints, R-data)](https://cran.r-project.org/manuals.html)
- [Writing R Extensions](https://cran.r-project.org/doc/manuals/r-release/R-exts.html)
- [R Internals](https://cran.r-project.org/doc/manuals/r-release/R-ints.html)
- [CRAN repository policy](https://cran.r-project.org/web/packages/policies.html)
- [R for Windows FAQ](https://cran.r-project.org/bin/windows/base/rw-FAQ.html)
- [The R Project for Statistical Computing](https://www.r-project.org/)
- [R Project developer blog (release announcements)](https://blog.r-project.org/)
