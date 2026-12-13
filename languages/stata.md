# Stata

**एक नज़र में (हिंदी):** अर्थशास्त्र और सामाजिक विज्ञान का data analysis tool — commands से regression और cleaning।

| | |
|---|---|
| पहला रिलीज़ | 1985 — William Gould, StataCorp |
| Paradigm | Procedural command language with a data-in-memory model |
| Typing | Typed variables; dynamic command syntax |
| File extension | `.do, .ado, .dta` |

## 1. What it is

Stata combines a command language with an interactive data environment: one dataset in memory, commands for cleaning and econometrics, and `do` files for reproducible analysis. It is standard in economics and public health.

**Used for:** econometrics and policy evaluation, survey data analysis, epidemiology, academic research, impact evaluation.

## 2. Syntax at a glance

```stata
use orders.dta, clear
gen live = 1 if status != "cancelled"
egen total = total(amount) if live == 1
gen total_gst = total * 1.18
summarize total_gst
```

Commands act on the dataset in memory; `gen` creates variables; `egen` computes aggregates; `.do` files script a whole analysis.

## 3. Token colours

| Token | Example in Stata | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `gen, egen, regress` | #569CD6 blue / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `* note` | #6A9955 green / #5C6370 grey |
| Number | `1.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `summarize` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `egen` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Purpose-built for applied econometrics; excellent documentation and reproducibility culture.

**Weak at:** Proprietary and expensive; limited as a general language; slow on very large data.

## 5. Use it when

- **Use it when:** you do applied economics, epidemiology or policy analysis.
- **Avoid when:** general software or big-data engineering.

## 6. Ecosystem

Tools: Stata, do-file editor, Mata (its matrix language); R as the open alternative.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
