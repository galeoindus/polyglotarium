# Self

**एक नज़र में (हिंदी):** prototype-based OOP का प्रयोग — classes नहीं, objects को clone करो। JavaScript पर इसका असर है।

| | |
|---|---|
| पहला रिलीज़ | 1987 (Self 4 in 1995) — David Ungar and Randall B. Smith, Xerox PARC and Sun |
| Paradigm | Prototype-based object-oriented, message passing |
| Typing | Dynamic |
| File extension | `.self` |

## 1. What it is

Self removed classes entirely: objects are cloned and extended, and everything is a message send. Its optimised virtual machine and Morphic UI directly influenced JavaScript, NewtonScript and Smalltalk environments.

**Used for:** research on OOP and JIT compilation, history of language design, Morphic UI lineage.

## 2. Syntax at a glance

```self
| gst |
gst: 0.18.
(1000 + 500) * (1 + gst) printLine
```

`| x |` declares a slot; `:` assigns; messages chain without dots. Blocks are `[ ]`. Everything happens by cloning and sending messages.

## 3. Token colours

| Token | Example in Self | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `|, :, self` | #569CD6 blue / #C678DD purple |
| String | `'text'` | #CE9178 orange / #98C379 green |
| Comment | `"note"` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `printLine` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `prototype` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `gst` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Historically important; elegant object model; pioneered adaptive JIT.

**Weak at:** Dead; no practical use today.

## 5. Use it when

- **Use it when:** you study OOP history or JIT design.
- **Avoid when:** any real project.

## 6. Ecosystem

Tools: Self VM (preserved), research papers.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
