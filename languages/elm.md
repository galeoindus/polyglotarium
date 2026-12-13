# Elm

**एक नज़र में (हिंदी):** ब्राउज़र के लिए शुद्ध functional भाषा — कोई runtime error नहीं, friendly compiler messages।

| | |
|---|---|
| पहला रिलीज़ | 2012 — Evan Czaplicki |
| Paradigm | Purely functional, with The Elm Architecture (model-view-update) |
| Typing | Static, strong, fully inferred; no null, no exceptions |
| File extension | `.elm` |

## 1. What it is

Elm compiles to JavaScript with a guarantee of no run-time exceptions in application code: all effects are described as data. Its architecture (model, view, update) influenced React and Redux.

**Used for:** front-end web apps, teaching functional programming, embedded widgets.

## 2. Syntax at a glance

```elm
module Main exposing (main)

gst = 0.18

total : List Float -> Float
total amounts =
    (List.sum amounts) * (1 + gst)

main =
    total [ 1000, 500 ]
```

Everything is a function and immutable. `List.sum` replaces loops. The compiler's error messages name the exact mismatch. Effects go through `Cmd` and `Sub`.

## 3. Token colours

| Token | Example in Elm | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `module, exposing, type` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `-- note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `List` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amounts` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** No run-time exceptions; excellent compiler errors; very stable.

**Weak at:** Very small ecosystem; slow release cadence; hard to integrate with JS libraries.

## 5. Use it when

- **Use it when:** you want a crash-free front end and are willing to work within Elm's constraints.
- **Avoid when:** large teams needing a rich JS ecosystem.

## 6. Ecosystem

Tools: elm CLI, elm-format, elm-test, Elm UI.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
