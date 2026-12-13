# Ring

**एक नज़र में (हिंदी):** छोटी, आसान भाषा जो desktop, mobile और वेब तीनों के लिए बनी — सीखने में बहुत तेज़।

| | |
|---|---|
| पहला रिलीज़ | 2016 — Mahmoud Fayed |
| Paradigm | Multi-paradigm: imperative, object-oriented, functional, declarative |
| Typing | Dynamic |
| File extension | `.ring` |

## 1. What it is

Ring aims to be small and practical: one language for console, GUI, web and mobile, with a gentle syntax and a compact implementation. It is popular as a first language in some schools.

**Used for:** teaching programming, small desktop utilities, simple web apps, prototypes.

## 2. Syntax at a glance

```ring
gst = 0.18
amounts = [1000, 500]
total = sum(amounts) * (1 + gst)
see "Total: " + total
```

No declarations; `see` prints. Lists are `[ ]`. Functions use `func ... return`.

## 3. Token colours

| Token | Example in Ring | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `func, if, for` | #569CD6 blue / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `sum` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `class` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Very easy to start; covers GUI and web from one language.

**Weak at:** Tiny community; few libraries; little industry adoption.

## 5. Use it when

- **Use it when:** you teach beginners or prototype quickly.
- **Avoid when:** production systems.

## 6. Ecosystem

Tools: Ring IDE, Ring2EXE, Ring web library.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
