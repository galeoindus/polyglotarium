# Wolfram Language

**एक नज़र में (हिंदी):** Mathematica की भाषा — symbolic maths, एक लाइन में पूरा computation।

| | |
|---|---|
| पहला रिलीज़ | 1988 (Mathematica 1.0) — Stephen Wolfram and Wolfram Research |
| Paradigm | Multi-paradigm: symbolic, functional, rule-based, term-rewriting |
| Typing | Dynamic with symbolic expressions |
| File extension | `.wl, .nb, .wls` |

## 1. What it is

The Wolfram Language treats everything as a symbolic expression and rewrites it by rules. It has by far the largest built-in knowledge base of mathematics, data and algorithms, which is why one line can do what a library would elsewhere.

**Used for:** symbolic mathematics, research computation, data science, education, image and signal processing, knowledge-driven apps.

## 2. Syntax at a glance

```wolfram-language
gst = 0.18;
total = Total[Range[1000, 1500, 500]] * (1 + gst);
Print["Total: ", NumberForm[total, {Infinity, 2}]]
```

Function names are capitalised and use square brackets: `Total[...]`. `;` suppresses output. Rules use `->`, patterns use `_`.

## 3. Token colours

| Token | Example in Wolfram Language | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `Module, If, Table` | #569CD6 blue / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `(* note *)` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `Total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `NumberForm` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Unmatched built-in knowledge and symbolic power; superb notebooks.

**Weak at:** Proprietary and expensive; unusual syntax; slow for general programming.

## 5. Use it when

- **Use it when:** you do symbolic maths, research computation or knowledge-driven analysis.
- **Avoid when:** general software engineering.

## 6. Ecosystem

Tools: Mathematica, Wolfram Cloud, wolframscript, Wolfram Engine (free for developers).

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
