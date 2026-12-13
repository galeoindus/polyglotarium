# PL/I

**एक नज़र में (हिंदी):** 1964 की महत्वाकांक्षी भाषा — science और business दोनों के लिए, आज भी कुछ बैंकों में।

| | |
|---|---|
| पहला रिलीज़ | 1964 — IBM (committee led by George Radin) |
| Paradigm | Multi-paradigm: procedural, with many built-in data types |
| Typing | Static, strong, with extensive conversions |
| File extension | `.pli, .pl1` |

## 1. What it is

PL/I tried to be everything for everyone: scientific computing, business data, string handling, multitasking. It was too large to implement well on 1960s hardware, but substantial financial and airline systems still run it.

**Used for:** legacy banking and insurance systems, airline reservation cores, government batch processing.

## 2. Syntax at a glance

```pl-i
BILLING: PROCEDURE OPTIONS(MAIN);
   DCL GST FIXED DECIMAL(4,2) INIT(0.18);
   DCL TOTAL FIXED DECIMAL(9,2);
   TOTAL = (1000 + 500) * (1 + GST);
   PUT SKIP LIST('Total:', TOTAL);
END BILLING;
```

Declarations use `DCL`; statements end with semicolons; labels start a block. `PUT SKIP LIST` prints a line.

## 3. Token colours

| Token | Example in PL/I | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `PROCEDURE, DCL, OPTIONS` | #569CD6 blue / #C678DD purple |
| String | `'Total:'` | #CE9178 orange / #98C379 green |
| Comment | `/* note */` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `PUT` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `FIXED` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `TOTAL` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Remarkably complete for its era; still reliable in production.

**Weak at:** Huge and inconsistent; almost no new development; scarce skills.

## 5. Use it when

- **Use it when:** you maintain legacy mainframe systems.
- **Avoid when:** anything new.

## 6. Ecosystem

Tools: IBM Enterprise PL/I, Iron Spring PL/I.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
