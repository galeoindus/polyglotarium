# Dhall

**एक नज़र में (हिंदी):** configuration की typed भाषा — YAML/JSON जैसा काम, पर types और functions के साथ, safe।

| | |
|---|---|
| पहला रिलीज़ | 2016 — Gabriella Gonzalez |
| Paradigm | Functional, total, strongly normalising configuration language |
| Typing | Static, strong, with dependent-ish records and unions |
| File extension | `.dhall` |

## 1. What it is

Dhall replaces YAML and JSON in configuration: it is typed, supports functions and imports, and every program is guaranteed to terminate. You can verify a config before it is used.

**Used for:** Kubernetes and CI configuration, templated deployment configs, safe generation of JSON/YAML.

## 2. Syntax at a glance

```dhall
let gst = 0.18
let amounts = [ 1000.0, 500.0 ]
let total = List/fold Double amounts 0.0 Double (\(a : Double) -> \(b : Double) -> a + b)
in  { total = total * (1.0 + gst) }
```

`let ... in` is the whole program shape. Functions use `\(x : T) -> ...`. Imports can be URLs or files, and are hash-pinned.

## 3. Token colours

| Token | Example in Dhall | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `let, in, if` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `-- note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `List/fold` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Double` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** No surprises: typed, total, and hash-verified imports.

**Weak at:** Small community; verbose for simple files; steep for non-FP users.

## 5. Use it when

- **Use it when:** configuration must be safe, templated and reviewable.
- **Avoid when:** simple static config, or teams unfamiliar with FP.

## 6. Ecosystem

Tools: dhall CLI, dhall-kubernetes, dhall-lang standard.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
