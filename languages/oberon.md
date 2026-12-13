# Oberon

**एक नज़र में (हिंदी):** Wirth की सबसे साफ़ भाषा — पूरा OS और compiler कुछ हज़ार लाइनों में। सादगी का आदर्श।

| | |
|---|---|
| पहला रिलीज़ | 1987 — Niklaus Wirth and Jürg Gutknecht |
| Paradigm | Imperative, modular, object-oriented extensions (Oberon-2) |
| Typing | Static, strong, with type extension |
| File extension | `.Mod, .Ob2` |

## 1. What it is

Oberon was designed together with an operating system and a compiler as one coherent, minimal system. It removed what Wirth judged unnecessary from Modula-2, and remains a benchmark for language simplicity.

**Used for:** teaching language design and compilers, embedded research systems, historical OS study.

## 2. Syntax at a glance

```oberon
MODULE Billing;
CONST GST = 0.18;
VAR total: REAL;
BEGIN
  total := (1000.0 + 500.0) * (1.0 + GST)
END Billing.
```

`MODULE ... END`; declarations before statements; `:=` assignment. Type extension (`RECORD (Base)`) gives inheritance in Oberon-2.

## 3. Token colours

| Token | Example in Oberon | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `MODULE, CONST, VAR` | #569CD6 blue / #C678DD purple |
| String | `'text'` | #CE9178 orange / #98C379 green |
| Comment | `(* note *)` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `Out.Real` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `RECORD` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** A model of minimal, coherent design; the whole system fits in one's head.

**Weak at:** Historical; very few tools; not used industrially.

## 5. Use it when

- **Use it when:** you study language and OS design.
- **Avoid when:** any modern project.

## 6. Ecosystem

Tools: OBNC, Project Oberon (FPGA and emulators).

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
