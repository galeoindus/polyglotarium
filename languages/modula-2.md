# Modula-2

**एक नज़र में (हिंदी):** Pascal के लेखक की अगली भाषा — modules और type safety, systems programming के लिए।

| | |
|---|---|
| पहला रिलीज़ | 1978 — Niklaus Wirth |
| Paradigm | Imperative, modular, systems-oriented |
| Typing | Static, strong, with separate definition and implementation modules |
| File extension | `.mod, .def` |

## 1. What it is

Modula-2 introduced the module as the unit of encapsulation, separating interface (`.def`) from implementation (`.mod`). It was used for operating systems and embedded work, and its ideas appear in Ada and Java packages.

**Used for:** teaching structured and modular design, legacy embedded systems, OS coursework (e.g. Oberon lineage).

## 2. Syntax at a glance

```modula-2
MODULE Billing;
CONST GST = 0.18;
VAR total : REAL;
BEGIN
  total := (1000.0 + 500.0) * (1.0 + GST)
END Billing.
```

`MODULE ... END`. Definitions go in a `.def` file, implementation in `.mod`. Assignment is `:=`.

## 3. Token colours

| Token | Example in Modula-2 | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `MODULE, CONST, VAR` | #569CD6 blue / #C678DD purple |
| String | `'text'` | #CE9178 orange / #98C379 green |
| Comment | `(* note *)` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `InOut.WriteReal` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `MODULE` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Clean module discipline; strong typing; excellent for teaching.

**Weak at:** Largely historical; few compilers and libraries.

## 5. Use it when

- **Use it when:** you study modular design or maintain legacy teaching code.
- **Avoid when:** modern projects.

## 6. Ecosystem

Tools: GNU Modula-2, ADW Modula-2, XDS.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
