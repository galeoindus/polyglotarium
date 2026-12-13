# RPG

**एक नज़र में (हिंदी):** IBM i (AS/400) की business भाषा — 1959 से, आज भी दुनिया के कई बड़े ERP और billing systems इसी पर।

| | |
|---|---|
| पहला रिलीज़ | 1959 (RPG); RPG IV / free-form RPG current — IBM |
| Paradigm | Procedural, cycle-based business data processing |
| Typing | Static, strong with externally described files |
| File extension | `.rpgle, .sqlrpgle, .rpg` |

## 1. What it is

RPG is IBM's report program generator for business data on midrange systems: record-oriented I/O, decimal arithmetic, and a fixed cycle that reads a record, processes it and writes output. Free-form RPG IV reads like a modern procedural language.

**Used for:** IBM i (AS/400) business applications, ERP and billing cores, insurance and distribution systems, batch reporting.

## 2. Syntax at a glance

```rpg
**free
dcl-s gst packed(4:2) inz(0.18);
dcl-s total packed(11:2);
total = (1000 + 500) * (1 + gst);
dsply ('Total: ' + %char(total));
return;
```

Free-form RPG starts with `**free` and ends statements with semicolons. `dcl-s` declares standalone fields; `%char` converts to text. Legacy fixed-format columns still appear in old code.

## 3. Token colours

| Token | Example in RPG | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `dcl-s, dcl-f, dcl-proc` | #569CD6 blue / #C678DD purple |
| String | `'Total: '` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `%char` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `packed` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Extremely reliable for business batch processing; decimal maths is exact.

**Weak at:** Locked to IBM i; shrinking skills base; old fixed-format code is hard to read.

## 5. Use it when

- **Use it when:** you maintain IBM i systems.
- **Avoid when:** any other platform.

## 6. Ecosystem

Tools: RDi, ACS, VS Code with Code for IBM i, Db2 for i.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
