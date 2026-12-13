# Oz

**एक नज़र में (हिंदी):** multi-paradigm research भाषा — logic, functional और concurrent programming एक साथ, Mozart runtime पर।

| | |
|---|---|
| पहला रिलीज़ | 1991 (Mozart system 1995) — Peter Van Roy, Seif Haridi and the Mozart consortium |
| Paradigm | Multi-paradigm: logic, functional, concurrent, constraint-based (dataflow variables) |
| Typing | Dynamic |
| File extension | `.oz` |

## 1. What it is

Oz unifies several paradigms around dataflow variables: a variable can be unbound, and threads suspend until it is bound. It is a teaching language for the concepts behind concurrency, constraints and distributed programming.

**Used for:** teaching programming paradigms (the CTM book), constraint solving research, distributed systems experiments.

## 2. Syntax at a glance

```oz
declare
Gst = 0.18
fun {Total Amounts}
   {FoldL Amounts Number.'+' 0} * (1.0 + Gst)
end
{Show {Total [1000.0 500.0]}}
```

`declare` opens a statement; `fun` defines a function; `{ }` is a call. Dataflow variables make concurrency declarative.

## 3. Token colours

| Token | Example in Oz | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `declare, fun, local` | #569CD6 blue / #C678DD purple |
| String | `'text'` | #CE9178 orange / #98C379 green |
| Comment | `% note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `Total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `FoldL` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `Gst` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** The clearest teaching language for paradigms and dataflow concurrency.

**Weak at:** Research system; not maintained for industry; tiny community.

## 5. Use it when

- **Use it when:** you study programming paradigms formally.
- **Avoid when:** production work.

## 6. Ecosystem

Tools: Mozart Programming System 2, CTM textbook.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
