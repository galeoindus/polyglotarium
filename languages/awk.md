# AWK

**एक नज़र में (हिंदी):** टेक्स्ट के कॉलम पर काम करने का सबसे छोटा टूल — log और CSV की एक-लाइन processing।

| | |
|---|---|
| पहला रिलीज़ | 1977 — Alfred Aho, Peter Weinberger, Brian Kernighan — Bell Labs |
| Paradigm | Data-driven: pattern-action rules per line |
| Typing | Dynamic; strings and numbers convert automatically |
| File extension | `.awk, .gawk` |

## 1. What it is

AWK is a text-processing language built around records and fields: for every input line, patterns are tested and actions run. `$1`, `$2` are fields, `NR` is the line number, and one-liners replace small scripts.

**Used for:** log analysis, CSV and TSV wrangling, quick aggregation, shell pipeline glue, report generation.

## 2. Syntax at a glance

```awk
BEGIN { FS=","; gst=0.18; total=0 }
$3 != "cancelled" { total += $2 }
END { printf "Total: %.2f\n", total * (1 + gst) }
```

`BEGIN` runs before input, `END` after. `$0` is the whole line, `$n` the nth field. `FS` sets the field separator.

## 3. Token colours

| Token | Example in AWK | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `BEGIN, END, function` | #569CD6 blue / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `printf` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `FS` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Perfect for one-pass text aggregation; installed everywhere.

**Weak at:** Unreadable beyond a few lines; no data structures beyond associative arrays.

## 5. Use it when

- **Use it when:** you aggregate columns from logs or CSV in a pipeline.
- **Avoid when:** multi-step logic, or anything you must maintain for years.

## 6. Ecosystem

Implementations: gawk, mawk, nawk, busybox awk.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
