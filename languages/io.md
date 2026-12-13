# Io

**एक नज़र में (हिंदी):** छोटी prototype-based भाषा — messages और actors पर आधारित, सीखने के लिए सुंदर।

| | |
|---|---|
| पहला रिलीज़ | 2002 — Steve Dekorte |
| Paradigm | Prototype-based OOP, message passing, actor concurrency |
| Typing | Dynamic |
| File extension | `.io` |

## 1. What it is

Io is a minimal language where everything is a message send and objects are cloned prototypes. Its coroutines and actors were an elegant model for concurrency, and it influenced later languages more than it was used.

**Used for:** language experimentation, teaching prototype OOP, small embedded scripting.

## 2. Syntax at a glance

```io
gst := 0.18
amounts := list(1000, 500)
total := amounts sum * (1 + gst)
total println
```

`:=` assigns; `list(...)` builds a list; message sends chain left to right. Blocks are `[...]` and are themselves objects.

## 3. Token colours

| Token | Example in Io | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `method, Object, clone` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `sum` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Object` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Beautifully small and uniform object model; great for learning.

**Weak at:** Abandoned for practical purposes; almost no libraries.

## 5. Use it when

- **Use it when:** you study language design or prototype-based OOP.
- **Avoid when:** any real project.

## 6. Ecosystem

Tools: Io interpreter (rarely updated), community forks.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
