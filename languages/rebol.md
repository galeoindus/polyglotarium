# REBOL

**एक नज़र में (हिंदी):** छोटी 'relative expression' भाषा — सब कुछ एक ही data type (block) में, scripting और messaging के लिए।

| | |
|---|---|
| पहला रिलीज़ | 1997 (REBOL 3 open-sourced 2012) — Carl Sassenrath |
| Paradigm | Functional, symbolic, dialect-based |
| Typing | Dynamic; everything is a value in a block |
| File extension | `.r, .reb` |

## 1. What it is

REBOL is built on the idea that code and data are the same block structure, with many small dialects for specific tasks. It was ahead of its time for network scripting and remains a curiosity with loyal users.

**Used for:** small network scripts, configuration dialects, legacy tooling, hobby projects.

## 2. Syntax at a glance

```rebol
REBOL [
    Title: "Billing"
]
gst: 0.18
amounts: [1000 500]
total: (first amounts + second amounts) * (1 + gst)
print total
```

No keywords in the usual sense — words are set with `:` and evaluated left to right. Blocks `[ ]` hold both code and data.

## 3. Token colours

| Token | Example in REBOL | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `rebol, func, either` | #569CD6 blue / #C678DD purple |
| String | `"Billing"` | #CE9178 orange / #98C379 green |
| Comment | `; note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `print` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `object` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Extremely small and self-contained; elegant dialect idea.

**Weak at:** Dead ecosystem; proprietary history; almost no libraries.

## 5. Use it when

- **Use it when:** you study language design or maintain legacy scripts.
- **Avoid when:** any new work.

## 6. Ecosystem

Tools: Rebol 3 (open source), Red (its descendant, actively developed).

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
