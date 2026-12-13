# Nim

**एक नज़र में (हिंदी):** Python जैसी साफ़ syntax, C जैसी गति — एक भाषा में systems और scripting दोनों।

| | |
|---|---|
| पहला रिलीज़ | 2008 (1.0 in 2019) — Andreas Rumpf |
| Paradigm | Multi-paradigm: imperative, object-oriented, functional, with macros |
| Typing | Static, strong, with inference and distinct types |
| File extension | `.nim, .nims, .nimble` |

## 1. What it is

Nim compiles to C, C++ or JavaScript, giving native performance with Python-like syntax. It has compile-time macros, effects tracking, and a small but practical standard library.

**Used for:** CLI tools, systems utilities, embedded, web backends (Jester), games, replacing Python hot paths.

## 2. Syntax at a glance

```nim
const gst = 0.18

proc total(amounts: openArray[float]): float =
  var sum = 0.0
  for a in amounts: sum += a
  sum * (1 + gst)

echo "Total: ", total([1000.0, 500.0])
```

Indentation-based blocks; `proc` defines procedures; `const`/`let`/`var` distinguish compile-time, immutable and mutable. Macros run at compile time.

## 3. Token colours

| Token | Example in Nim | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `proc, const, let, var` | #569CD6 blue / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `float` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Excellent performance-to-readability ratio; painless C interop; tiny binaries.

**Weak at:** Small community; library gaps; compiler changes can break code.

## 5. Use it when

- **Use it when:** you want Python-like code with native speed and no runtime dependencies.
- **Avoid when:** projects needing a large ecosystem or many hires.

## 6. Ecosystem

Tools: nim compiler, nimble (packages), VS Code and NimLime.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
