# R

## Snapshot
Dynamically typed, vectorised, copy-on-modify semantics, 1-based indexing, `NA` is a first-class missing value distinct from `NULL`, factors are integers with labels (a classic trap), everything is a function call. The tidyverse and base R are two dialects; match the file you are in.

## Layout and commands
```
DESCRIPTION / NAMESPACE     package metadata
R/*.R                       functions
tests/testthat/             testthat
data-raw/                   data prep scripts
renv.lock                   dependency lockfile
```
```r
install.packages("pkg"); renv::restore()
devtools::load_all(); devtools::test(); devtools::check()
testthat::test_file("tests/testthat/test-x.R")
lintr::lint_dir("R"); styler::style_dir("R")
Rscript -e 'source("script.R")'
R -d gdb / debug(func) / traceback() / options(error = recover)
```

## Idioms that matter
- Vectorise; a `for` loop over a million rows is the wrong shape. `vapply`/`purrr::map_*` when you must iterate, with an explicit return type.
- `<-` for assignment; `=` only inside a call's arguments.
- `NA` handling: `is.na()`, `na.rm = TRUE`, `tidyr::drop_na()`. `NA == NA` is `NA`, so never compare with `==` for missingness.
- Factors: convert to character unless you actually need levels; `stringsAsFactors = FALSE` is the modern default but old code assumes otherwise.
- `seq_along(x)` not `1:length(x)` (which is `c(1,0)` for an empty vector).
- Data frames via `dplyr` verbs; base `df[df$x > 1, ]` for the drop question (`drop = FALSE` to keep a data frame).
- `library()` at the top; `pkg::fun()` inside a package.
- `set.seed()` for anything reproducible; never rely on the session's RNG state.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `1:length(x)` with empty x | iterates 1 and 0 | `seq_along(x)` |
| `NA` in a logical index | `NA` rows in the result | `which()`, `!is.na()` |
| Recycling a vector of the wrong length | wrong results, a warning you ignored | check lengths, `rep_len` explicitly |
| Partial matching (`df$colname` vs `df$col`) | silently the wrong column | exact names, `[[` |
| `sapply` returning a list | a matrix where a vector was expected | `vapply(x, f, numeric(1))` |
| Factor compared to a string | `NA`/empty result | `as.character()` first |
| `T`/`F` as variables | overwritten, everything breaks | `TRUE`/`FALSE` |
| Growing a vector in a loop | O(n²) | preallocate, or `lapply` + `unlist` |
| `attach()` | name collisions | `with()`, `dplyr::`, explicit references |
| `setwd()` in a script | breaks on another machine | `here::here()` |
| Float equality | false | `all.equal`/`dplyr::near` |
| `sample()` without seed | non-reproducible | `set.seed()` |

## Debugging
`traceback()` after an error; `options(error = recover)` to enter the failing frame; `browser()`/`debug(f)`/`debugonce(f)` for breakpoints; `rlang::last_error()` / `last_trace()` in the tidyverse. `str()` on every object before operating on it — most R bugs are a wrong shape. `class()`, `typeof()`, `dim()` are your first three calls. `print()` inside a pipe needs `{ . }` or `identity()`.

## Error decoder
`object of type 'closure' is not subsettable` → you used a function name as data (often `df` vs `df()`). `replacement has n rows, data has m` → a length mismatch in assignment. `undefined columns selected` → wrong column name. `non-numeric argument to binary operator` → a factor or character where a number was expected. `cannot open file` → wrong working directory. Full table: `../core/error-message-decoder.md`.

## Performance
`profvis` first. Wins: vectorise, use `data.table`/`dplyr` instead of base subsetting in loops, avoid `rbind` in a loop (preallocate or `do.call(rbind, list)`), index keys, `vroom`/`arrow` for large files, `Rcpp` only when profiling proves R is the bottleneck, and set `options(dplyr.summarise.inform = FALSE)` only for cosmetics.

## Review checklist
1. `seq_along` everywhere; no `1:length`.
2. `NA` handled explicitly; no `== NA`.
3. `vapply` over `sapply` where the return type is known.
4. Factors converted deliberately.
5. No `setwd`/`attach`; paths via `here`.
6. `set.seed` in anything that samples.
7. `testthat` tests for each function's edge cases (empty, all-NA, single row).
8. `renv.lock` committed; `devtools::check()` clean.
