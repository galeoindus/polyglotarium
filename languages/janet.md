# Janet

**एक नज़र में (हिंदी):** छोटी Lisp — embed करने लायक, तेज़ startup, scripting और config के लिए।

| | |
|---|---|
| पहला रिलीज़ | 2017 — Calvin Rose |
| Paradigm | Functional, Lisp dialect, imperative features |
| Typing | Dynamic |
| File extension | `.janet` |

## 1. What it is

Janet is a small Lisp designed for embedding and scripting: fast start-up, a single binary, a PEG-based parser generator, and no dependencies. It fills a similar niche to Lua but with Lisp macros.

**Used for:** embedded scripting, CLI tools, configuration, small web services, game scripting.

## 2. Syntax at a glance

```janet
(def gst 0.18)
(def amounts [1000 500])
(def total (* (sum amounts) (+ 1 gst)))
(print total)
```

`def` binds; `[...]` is a tuple, `@[...]` a mutable array. `sum` and other basics are built in. PEGs replace regex for parsing.

## 3. Token colours

| Token | Example in Janet | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `def, defn, let` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `sum` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `table` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Tiny and fast to start; easy to embed; Lisp power with a practical bent.

**Weak at:** Very small community; few libraries.

## 5. Use it when

- **Use it when:** you need a tiny embeddable scripting language with macros.
- **Avoid when:** large applications or teams.

## 6. Ecosystem

Tools: janet CLI, jpm (packages), spork library.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
