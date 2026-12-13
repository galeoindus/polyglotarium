# Euphoria

**एक नज़र में (हिंदी):** पढ़ने में आसान, तेज़ interpreted भाषा — DOS ज़माने की, आज भी open source में ज़िंदा।

| | |
|---|---|
| पहला रिलीज़ | 1993 — Robert Craig |
| Paradigm | Imperative, procedural with sequence (array) power |
| Typing | Dynamic with optional type checking |
| File extension | `.ex, .exw, .e` |

## 1. What it is

Euphoria was designed for simplicity and speed on DOS and Windows: one data type (the object), sequences for arrays, and an interpreter that was fast for its time. It still has a small loyal community and an open-source implementation.

**Used for:** small utilities, teaching programming, legacy Windows tools, scripting with sequences.

## 2. Syntax at a glance

```euphoria
constant GST = 0.18
sequence amounts = {1000, 500}
atom total = sum(amounts) * (1 + GST)
printf(1, "Total: %.2f\n", total)
```

`sequence` holds arrays, `atom` holds single numbers. Indexing starts at 1. `printf` writes to file handle 1 (stdout).

## 3. Token colours

| Token | Example in Euphoria | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `constant, sequence, atom` | #569CD6 blue / #C678DD purple |
| String | `"Total: %.2f"` | #CE9178 orange / #98C379 green |
| Comment | `-- note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `sum` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `sequence` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Very easy to read; fast for an interpreter; good array handling.

**Weak at:** Tiny community; no modern tooling or libraries; little industry use.

## 5. Use it when

- **Use it when:** you want a simple scripting language with strong sequence operations.
- **Avoid when:** new production work.

## 6. Ecosystem

Tools: OpenEuphoria interpreter, Euphoria to C translator.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
