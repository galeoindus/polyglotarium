# Rexx

**एक नज़र में (हिंदी):** IBM की scripting भाषा — mainframe automation (z/OS) और easy-to-read scripts के लिए।

| | |
|---|---|
| पहला रिलीज़ | 1979 — Mike Cowlishaw, IBM |
| Paradigm | Procedural scripting, string-oriented |
| Typing | Dynamic, untyped; decimal arithmetic |
| File extension | `.rexx, .cmd, .exec` |

## 1. What it is

Rexx was designed so that non-programmers could write useful scripts: everything is a string, `PARSE` handles text elegantly, and the syntax reads like English. It is still a core automation language on z/OS and in some Windows environments.

**Used for:** mainframe (z/OS) automation and batch jobs, system administration scripts, legacy enterprise tooling, Amiga history.

## 2. Syntax at a glance

```rexx
/* billing */
gst = 0.18
total = (1000 + 500) * (1 + gst)
say 'Total:' total
```

No declarations needed. `SAY` prints. `PARSE` splits strings. Functions use `CALL` or built-ins.

## 3. Token colours

| Token | Example in Rexx | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `parse, procedure, call` | #569CD6 blue / #C678DD purple |
| String | `'Total:'` | #CE9178 orange / #98C379 green |
| Comment | `/* note */` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `say` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `stem` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Very readable; excellent string parsing; built into z/OS and many IBM tools.

**Weak at:** Dated ecosystem; limited data structures; niche outside mainframes.

## 5. Use it when

- **Use it when:** you automate z/OS or maintain IBM tooling.
- **Avoid when:** modern application development.

## 6. Ecosystem

Tools: IBM z/OS TSO/E REXX, Regina REXX, ooRexx.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
