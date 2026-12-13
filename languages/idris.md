# Idris

**एक नज़र में (हिंदी):** dependent types वाली भाषा — type में ही program की property लिख दो, compiler उसे साबित करे।

| | |
|---|---|
| पहला रिलीज़ | 2011 (Idris 2 in 2020) — Edwin Brady, University of St Andrews |
| Paradigm | Purely functional, dependently typed, total |
| Typing | Static, dependent types; types can depend on values |
| File extension | `.idr` |

## 1. What it is

Idris brings dependent types to a general-purpose language: you can state that a vector's length matches a runtime value, and the compiler enforces it. It is a research language that teaches what types can do.

**Used for:** research on verified software, teaching type theory, prototypes of safe APIs, compiler experiments.

## 2. Syntax at a glance

```idris
module Main

GST : Double
GST = 0.18

total : List Double -> Double
total xs = sum xs * (1 + GST)

main : IO ()
main = printLn (total [1000, 500])
```

Types are terms, so `Vect n a` carries its length. Functions must be total to pass `--total`. `IO` marks effects.

## 3. Token colours

| Token | Example in Idris | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `module, total, data` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `-- note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Double` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `xs` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** The strongest correctness guarantees available in a general-purpose language.

**Weak at:** Experimental; tiny community; hard to learn; poor library support.

## 5. Use it when

- **Use it when:** you research verification or teach advanced type systems.
- **Avoid when:** production software.

## 6. Ecosystem

Tools: Idris 2 compiler, pack package manager, editor plugins.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
