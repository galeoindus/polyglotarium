# Q

**एक नज़र में (हिंदी):** kdb+ की भाषा — trading firms का time-series engine, अरबों rows पर instant query।

| | |
|---|---|
| पहला रिलीज़ | 2003 (kdb+ with q) — Arthur Whitney, Kx Systems |
| Paradigm | Array-oriented, vectorised, functional with tables |
| Typing | Dynamic; typed vectors and tables |
| File extension | `.q` |

## 1. What it is

q is the language of kdb+, a columnar time-series database: tables are first-class, queries are terse, and aggregation over billions of rows is normal. It dominates tick-data analytics in finance.

**Used for:** tick data storage and analytics, real-time trading signals, market-data surveillance, IoT time series.

## 2. Syntax at a glance

```q
gst:0.18
trades:([] sym:`A`B; amount:1000 500)
total:gst*sum trades`amount
```

Right-to-left evaluation. `([] ...)` builds a table; backtick symbols are column names. `select` queries read like SQL but shorter.

## 3. Token colours

| Token | Example in Q | Colour (Dark+ / One Dark) |
|---|---|---|


## 4. Strengths and weaknesses

**Good at:** Fastest in-memory analytics for time series; extremely compact queries.

**Weak at:** Cryptic syntax; expensive licensing; tiny talent pool.

## 5. Use it when

- **Use it when:** you analyse huge time-series datasets with kdb+ available.
- **Avoid when:** general software or small datasets.

## 6. Ecosystem

Tools: kdb+, Kx Dashboards, qStudio, embedPy.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
