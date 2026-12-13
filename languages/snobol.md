# SNOBOL

**एक नज़र में (हिंदी):** 1962 की pattern-matching भाषा — regex से पहले text parsing का राजा।

| | |
|---|---|
| पहला रिलीज़ | 1962 (SNOBOL4 in 1967) — Ralph Griswold, David Farber, Ivan Polonsky — Bell Labs |
| Paradigm | String-oriented, pattern matching as the core operation |
| Typing | Dynamic; strings and integers |
| File extension | `.sno, .sno4` |

## 1. What it is

SNOBOL made pattern matching the central language construct, decades before regular expressions became standard. It was used for text processing and compiler work, and influenced Icon and later parsing tools.

**Used for:** historical text processing, teaching pattern matching, legacy linguistics tooling.

## 2. Syntax at a glance

```snobol
*       billing
        GST = 0.18
        TOTAL = (1000 + 500) * (1 + GST)
        OUTPUT = 'Total: ' TOTAL
```

Patterns are first-class values; `?` matches; `*` in column 1 marks a comment. Labels start in column 1.

## 3. Token colours

| Token | Example in SNOBOL | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `OUTPUT, INPUT, END` | #569CD6 blue / #C678DD purple |
| String | `'Total: '` | #CE9178 orange / #98C379 green |
| Comment | `* note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `OUTPUT` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `pattern` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `TOTAL` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Pioneered pattern matching in programming languages.

**Weak at:** Obsolete; no modern tooling.

## 5. Use it when

- **Use it when:** you study the history of text processing.
- **Avoid when:** any new work.

## 6. Ecosystem

Tools: CSNOBOL4, SPITBOL.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
