# BASIC

**एक नज़र में (हिंदी):** 1964 की भाषा जिसने लाखों लोगों को पहली बार कोडिंग कराई — 8-bit कंप्यूटरों की जान।

| | |
|---|---|
| पहला रिलीज़ | 1964 — John Kemeny and Thomas Kurtz, Dartmouth College |
| Paradigm | Imperative, line-numbered historically, beginner-oriented |
| Typing | Mostly dynamic; variants vary |
| File extension | `.bas, .bb, .frm` |

## 1. What it is

BASIC was designed so students could write programs in an afternoon. Line numbers, `PRINT`, `GOTO` and `INPUT` defined home computing in the 1980s; modern dialects (FreeBASIC, PureBasic, QB64) keep it alive.

**Used for:** teaching, retro computing, small utilities, legacy Visual Basic lineage.

## 2. Syntax at a glance

```basic
10 REM total with GST
20 GST = 0.18
30 TOTAL = (1000 + 500) * (1 + GST)
40 PRINT "Total: "; TOTAL
```

Classic BASIC needs line numbers and uses `GOTO` for flow. Modern dialects drop line numbers and add structured control flow.

## 3. Token colours

| Token | Example in BASIC | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `REM, LET, PRINT` | #569CD6 blue / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `REM note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `PRINT` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `DIM` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `TOTAL` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** The gentlest classic introduction to programming.

**Weak at:** Line numbers and `GOTO` teach bad habits; no modern tooling.

## 5. Use it when

- **Use it when:** you teach absolute beginners or work with retro hardware.
- **Avoid when:** any serious software project.

## 6. Ecosystem

Dialects: FreeBASIC, QB64, PureBasic, BBC BASIC, Small Basic.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
