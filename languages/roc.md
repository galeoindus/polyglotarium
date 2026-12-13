# Roc

**एक नज़र में (हिंदी):** functional भाषा जो fast और friendly होने का दावा करती है — Rust जैसी speed, Elm जैसी खुशी।

| | |
|---|---|
| पहला रिलीज़ | 2023 (pre-1.0) — Richard Feldman and the Roc team |
| Paradigm | Purely functional, with platform/host separation |
| Typing | Static, strong, with inference |
| File extension | `.roc` |

## 1. What it is

Roc aims to combine Elm-style ergonomics with native performance: a pure functional core, platform hosts that provide effects, and very fast compilation. It is still pre-1.0.

**Used for:** experimentation, CLI tools, language research, early adopters building small tools.

## 2. Syntax at a glance

```roc
interface Billing exposes [ total ] imports []

gst = 0.18

total : List F64 -> F64
total = \amounts -> List.sum amounts * (1 + gst)
```

Functions are values: `\x -> ...` is a lambda. `interface` declares what a module exposes. Effects come from the platform, not the language.

## 3. Token colours

| Token | Example in Roc | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `interface, import, when` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `List` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amounts` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Very fast compilation; friendly errors; pure core with flexible hosts.

**Weak at:** Pre-1.0; tiny ecosystem; API churn.

## 5. Use it when

- **Use it when:** you follow new functional languages or prototype tools.
- **Avoid when:** production software today.

## 6. Ecosystem

Tools: roc CLI, basic-cli platform, VS Code extension.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
