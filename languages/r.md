# R

**एक नज़र में (हिंदी):** स्टैटिस्टिक्स और रिसर्च की भाषा — ग्राफ़ और statistical टेस्ट सबसे आसान। 2026 में TIOBE पर नंबर 7।

| | |
|---|---|
| पहला रिलीज़ | 1993 (S language lineage from 1976) — Ross Ihaka and Robert Gentleman, University of Auckland |
| Paradigm | Functional, vectorised, data-first; object systems (S3/S4/R6) |
| Typing | Dynamic, weak; everything is a vector |
| Memory | Garbage collected, copy-on-modify |
| File extension | `.R, .Rmd, .Rproj` |
| Current version | R 4.5–4.6 (2025–26) |
| TIOBE, Dec 2026 | 7 (2.08%) |

## 1. What it is and where it is used

R is a language and environment built for statistics and graphics. Vectors are the fundamental type, so operations apply to whole columns at once, and the tidyverse gives a consistent grammar for data manipulation, plotting and reporting.

**Used for:** statistical analysis and hypothesis testing, academic research, biostatistics and clinical trials, econometrics, data visualisation, R Shiny dashboards.

## 2. Syntax foundations

```r
library(dplyr)

orders <- data.frame(
  id = c("A1", "A2", "A3"),
  amount = c(1000, 500, 2500),
  status = c("paid", "cancelled", "paid")
)

gst <- 0.18

summary_tbl <- orders |>
  filter(status != "cancelled") |>
  summarise(
    orders = n(),
    revenue = sum(amount) * (1 + gst)
  )

print(summary_tbl)
```

`<-` assigns; `|>` or `%>%` pipes a value into the next function. Indexing starts at 1, not 0. Vectorised operations replace loops. Factors represent categorical data and surprise newcomers with their ordering.

## 3. Syntax highlighting — this language's tokens

How R source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in R | Colour |
|---|---|---|
| Keyword | `function, library, if` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, for, break` | #C586C0 mauve / #C678DD purple |
| String | `"paid"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `summarise()` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `data.frame` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `orders` | #9CDCFE light blue / #E06C75 red |
| Operator | `|>` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: `<-` is the assignment token most themes colour as an operator. Formula objects (`y ~ x`) and pipe operators get distinctive colours in RStudio's theme.

## 4. Strengths

- Best-in-class statistics: every test, model and distribution is a package away.
- ggplot2 is still the most expressive plotting system available.
- Tidyverse gives a coherent, readable data grammar.
- R Markdown and Quarto produce reports, slides and PDFs from one file.
- CRAN's package checks enforce a baseline of quality.

## 5. Weaknesses and traps

- Slow for general programming; not built for large-scale software.
- Memory-hungry: data is held in RAM.
- Multiple object systems (S3, S4, R6) confuse newcomers.
- Irregular syntax compared with C-family languages.
- Weak for production services; usually paired with Python or a database.

## 6. Common mistakes

- Growing a data frame in a loop instead of vectorising.
- Forgetting that `NA` propagates through arithmetic.
- Using `=` for assignment at top level instead of `<-`.
- Attaching many packages and shadowing function names.
- Treating factors as strings in comparisons.

## 7. Best practices in 2026

- Use the tidyverse grammar consistently; keep scripts in `.R` files, not the console.
- Write functions and use `purrr::map` instead of copy-pasted blocks.
- Use Quarto or R Markdown so analysis and narrative stay together.
- Set a seed for anything random and record package versions with `renv`.
- Check assumptions before the test; report effect sizes, not just p-values.
- Use `data.table` when data is large.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| IDE | RStudio / Positron |
| Data | dplyr, tidyr, data.table, readr |
| Plots | ggplot2, plotly, patchwork |
| Modelling | lm, lme4, caret, tidymodels, survival |
| Reporting | Quarto, R Markdown, Shiny |
| Reproducibility | renv, targets |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the R idiom: vectorisation, the tidyverse pipe and data frames | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** the work is statistics, research, visualisation or a data report that a human will read.
- **Avoid when:** web services, large-scale software engineering, or datasets that do not fit in memory.
- **Compared with:** better than Python for classical statistics and plots; worse for production engineering; faster to a correct analysis than any other language.
