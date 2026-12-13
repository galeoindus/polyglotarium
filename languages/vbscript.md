# VBScript

**एक नज़र में (हिंदी):** Windows का पुराना scripting — .vbs फ़ाइलें और Excel macros आज भी हर ऑफिस में।

| | |
|---|---|
| पहला रिलीज़ | 1996 — Microsoft |
| Paradigm | Procedural, COM-oriented, dynamic |
| Typing | Dynamic, variant-only |
| File extension | `.vbs, .vba, .wsf` |

## 1. What it is

VBScript is Microsoft's lightweight scripting language for Windows and Internet Explorer. It is still everywhere as VBA inside Office, and as `.vbs` login scripts and admin automation, though Microsoft is phasing it out.

**Used for:** Office macros (VBA), Windows logon and admin scripts, legacy classic ASP pages, small automation tasks.

## 2. Syntax at a glance

```vbscript
Dim gst, total
gst = 0.18
total = (1000 + 500) * (1 + gst)
WScript.Echo "Total: " & total
```

`Dim` declares; no types beyond variant; `&` concatenates strings. VBA adds Office object models (`Excel.Application`).

## 3. Token colours

| Token | Example in VBScript | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `Dim, Sub, Function` | #569CD6 blue / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `' note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `WScript.Echo` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `CreateObject` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Available on every Windows machine; ideal for quick Office automation.

**Weak at:** Deprecated by Microsoft; insecure by modern standards; no tooling.

## 5. Use it when

- **Use it when:** you automate Office or maintain legacy Windows scripts.
- **Avoid when:** new automation — use PowerShell or Office Scripts.

## 6. Ecosystem

Tools: Windows Script Host, Office VBA editor; PowerShell as the replacement.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
