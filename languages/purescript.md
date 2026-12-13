# PureScript

**एक नज़र में (हिंदी):** JavaScript पर Haskell जैसी भाषा — strong types, purity, front-end में safety।

| | |
|---|---|
| पहला रिलीज़ | 2013 — Phil Freeman |
| Paradigm | Purely functional, with type classes and row types |
| Typing | Static, very strong, with inference |
| File extension | `.purs` |

## 1. What it is

PureScript compiles to readable JavaScript with Haskell-style types: purity, type classes, algebraic data types and row polymorphism. It brings strong guarantees to front-end and Node code.

**Used for:** front-end apps (Halogen), Node services, DSLs, code that must be provably correct in JavaScript land.

## 2. Syntax at a glance

```purescript
module Main where

import Prelude
import Effect (Effect)
import Effect.Console (log)

gst :: Number
gst = 0.18

total :: Array Number -> Number
total amounts = sum amounts * (1.0 + gst)

main :: Effect Unit
main = log (show (total [1000.0, 500.0]))
```

`::` reads as 'has type'. `Effect` marks side effects. No nulls — `Maybe` instead. Modules are explicit and small.

## 3. Token colours

| Token | Example in PureScript | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `module, import, where` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `-- note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Number` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amounts` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Strong safety with a small runtime footprint; clean JS output.

**Weak at:** Small community; hard for JS developers; tooling gaps.

## 5. Use it when

- **Use it when:** you want Haskell-grade types in a JavaScript project.
- **Avoid when:** large teams without FP experience.

## 6. Ecosystem

Tools: spago, purs compiler, Halogen, purescript-aff.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
