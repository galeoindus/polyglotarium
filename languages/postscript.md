# PostScript

**एक नज़र में (हिंदी):** प्रिंटर की भाषा — PDF इसी से निकला। पेज पर हर अक्षर एक program है।

| | |
|---|---|
| पहला रिलीज़ | 1982 (PostScript 3 in 1997) — John Warnock and Charles Geschke, Adobe |
| Paradigm | Stack-based, page description, concatenative |
| Typing | Dynamic, untyped |
| File extension | `.ps, .eps` |

## 1. What it is

PostScript describes printed pages as programs: coordinates, curves and text drawn by stack operations. PDF inherited its graphics model, and printers still interpret it directly.

**Used for:** print-ready artwork (EPS), older publishing workflows, printer drivers, vector graphics generation, teaching stack languages.

## 2. Syntax at a glance

```postscript
%!PS-Adobe-3.0
/Helvetica findfont 14 scalefont setfont
72 720 moveto
(Total: 1770.00) show
showpage
```

Values push onto the stack; operators consume them (`moveto` takes x y). `%!` starts the file; `showpage` outputs the page.

## 3. Token colours

| Token | Example in PostScript | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `def, show, moveto` | #569CD6 blue / #C678DD purple |
| String | `(Total: 1770.00)` | #CE9178 orange / #98C379 green |
| Comment | `% note` | #6A9955 green / #5C6370 grey |
| Number | `72` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `show` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `findfont` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `/Helvetica` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Precise, device-independent page description; still the print standard.

**Weak at:** Hard to write by hand; debugging is painful; mostly replaced by PDF.

## 5. Use it when

- **Use it when:** you generate print-ready vector output or maintain old publishing pipelines.
- **Avoid when:** screen graphics or application logic.

## 6. Ecosystem

Tools: Ghostscript, Adobe Distiller, Cairo/PostScript output, ps2pdf.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
