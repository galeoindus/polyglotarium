# Koka

**एक नज़र में (हिंदी):** effect types वाली functional भाषा — side effects को type में लिखो, compiler सब जाँच ले।

| | |
|---|---|
| पहला रिलीज़ | 2012 (research; 3.x current) — Daan Leijen, Microsoft Research |
| Paradigm | Functional with algebraic effect types and handlers |
| Typing | Static, strong, with row-polymorphic effect types |
| File extension | `.kk` |

## 1. What it is

Koka tracks effects in types: a function declares whether it throws, reads state or does I/O, and handlers let you reinterpret those effects. It is a clean research language with practical performance.

**Used for:** research on effect systems, teaching functional programming, prototyping safe APIs.

## 2. Syntax at a glance

```koka
fun total(amounts : list<float>) : total float
  amounts.sum * 1.18

fun main()
  println(total([1000.0, 500.0]))
```

Effect annotations appear after the type. `fun` defines functions; `val`/`var` bind. Handlers (`handle`) install effect interpretations.

## 3. Token colours

| Token | Example in Koka | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `fun, val, var` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `1.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `list` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amounts` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** The clearest practical demonstration of algebraic effects.

**Weak at:** Research language; small community; limited libraries.

## 5. Use it when

- **Use it when:** you study effect systems or want very precise purity guarantees.
- **Avoid when:** production software.

## 6. Ecosystem

Tools: koka compiler (compiles to C), VS Code support.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
