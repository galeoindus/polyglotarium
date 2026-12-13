# Unison

**एक नज़र में (हिंदी):** content-addressed भाषा — code का hash ही identity, इसलिए distributed और कभी न टूटने वाला।

| | |
|---|---|
| पहला रिलीज़ | 2019 (public release) — Paul Chiusano and Runar Bjarnason (Unison Computing) |
| Paradigm | Functional, content-addressed, with abilities for effects |
| Typing | Static, strong, with structural hashing of code |
| File extension | `.u` |

## 1. What it is

In Unison, code is identified by a hash of its content rather than a file path, so dependencies never break and any two versions can coexist. It targets distributed programming with typed abilities for remote calls.

**Used for:** distributed systems research, Unison Cloud services, experiments in codebase management.

## 2. Syntax at a glance

```unison
gst = 0.18

total : [Float] -> Float
total amounts = List.sum amounts * (1.0 + gst)
```

No file paths — definitions live in a codebase keyed by hash. `ability` declares effects; `!` marks effectful functions.

## 3. Token colours

| Token | Example in Unison | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `ability, unique, type` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `-- note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Float` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amounts` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Eliminates dependency hell; powerful distributed model.

**Weak at:** Radically different workflow; small community; early stage.

## 5. Use it when

- **Use it when:** you research distributed functional programming.
- **Avoid when:** mainstream projects today.

## 6. Ecosystem

Tools: ucm (Unison Codebase Manager), Unison Cloud.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
