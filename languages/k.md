# K

**एक नज़र में (हिंदी):** array भाषा जो trading desk पर चलती है — हर operation vectorised, microsecond-level speed।

| | |
|---|---|
| पहला रिलीज़ | 1993 (K; q is its descendant) — Arthur Whitney |
| Paradigm | Array-oriented, terse, functional |
| Typing | Dynamic; tables and lists |
| File extension | `.k` |

## 1. What it is

K is an extremely terse array language built for speed on large in-memory datasets. Its descendant q (kdb+) runs time-series databases at banks and trading firms, where a few characters express a full aggregation.

**Used for:** high-frequency trading analytics, time-series databases (kdb+), real-time risk, tick data processing.

## 2. Syntax at a glance

```k
gst:0.18
amounts:1000 500
total:(+/amounts)*1+gst
```

Right-to-left evaluation. `+/` sums. `:` assigns. Adverbs modify verbs; almost nothing is named.

## 3. Token colours

| Token | Example in K | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `: +/` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `/ note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `+/` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `table` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Fastest path from data to answer for time-series work.

**Weak at:** Readability is near zero; commercial licences; tiny talent pool.

## 5. Use it when

- **Use it when:** you process huge in-memory time-series data with experts on hand.
- **Avoid when:** general software or teams without K experience.

## 6. Ecosystem

Tools: q/kdb+ (Kx Systems), Shakti (Whitney's successor).

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
