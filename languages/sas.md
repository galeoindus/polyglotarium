# SAS

**एक नज़र में (हिंदी):** स्टैटिस्टिक्स और clinical trials का उद्योग-मानक — pharma में FDA submissions इसी में बनते हैं।

| | |
|---|---|
| पहला रिलीज़ | 1976 — Jim Goodnight and John Sall, SAS Institute |
| Paradigm | Procedural, data-step and proc-step oriented, macro-driven |
| Typing | Dynamic; datasets with typed columns |
| File extension | `.sas, .sas7bdat` |

## 1. What it is

SAS is a statistical analysis system built around data steps (row-by-row processing) and procedures (ready-made analyses). It dominates regulated industries — clinical trials, banking risk, government statistics — because validation and audit trails are built into its culture.

**Used for:** clinical trial analysis and FDA submissions, banking risk and credit models, insurance pricing, government statistics, pharma safety reporting.

## 2. Syntax at a glance

```sas
data orders;
  input id $ amount status $;
  datalines;
A1 1000 paid
A2 500 cancelled
;
run;

data total;
  set orders end=eof;
  retain sum 0;
  if status ne 'cancelled' then sum + amount;
  if eof then do;
    total = sum * 1.18;
    output;
  end;
run;
```

`data` steps process rows; `proc` steps analyse. `run;` ends a step. `retain` keeps a value across rows. `%macro` generates code.

## 3. Token colours

| Token | Example in SAS | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `data, proc, run` | #569CD6 blue / #C678DD purple |
| String | `'cancelled'` | #CE9178 orange / #98C379 green |
| Comment | `/* note */` | #6A9955 green / #5C6370 grey |
| Number | `1.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `sum` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `retain` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Validated, audit-friendly and expected by regulators; superb statistical breadth.

**Weak at:** Very expensive licensing; poor for general programming; dated tooling.

## 5. Use it when

- **Use it when:** you work in regulated statistics, especially pharma or banking.
- **Avoid when:** general software or tight budgets.

## 6. Ecosystem

Tools: SAS Studio, Enterprise Guide, Viya; R and Python as open alternatives.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
