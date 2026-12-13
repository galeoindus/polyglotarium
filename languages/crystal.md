# Crystal

**एक नज़र में (हिंदी):** Ruby जैसी सुंदर syntax, C जैसी गति — compile होती है, type inference के साथ।

| | |
|---|---|
| पहला रिलीज़ | 2014 (1.0 in 2021) — Ary Borenszweig, Juan Wajnerman, Brian Cardiff (Manas Technology) |
| Paradigm | Object-oriented, with functional and macro features |
| Typing | Static with global type inference; nil-checked unions |
| File extension | `.cr` |

## 1. What it is

Crystal aims for Ruby's readability with compiled speed: type inference means you rarely write types, and macros are evaluated at compile time. It compiles to native binaries via LLVM.

**Used for:** CLI tools, web services (Lucky, Kemal), small high-performance utilities, replacing Ruby hot paths.

## 2. Syntax at a glance

```crystal
GST = 0.18

def total(amounts : Array(Float64)) : Float64
  amounts.sum * (1 + GST)
end

puts "Total: #{total([1000.0, 500.0])}"
```

Types are inferred; declare them in method signatures for clarity. Union types (`Int32 | Nil`) must be handled. Everything is an object.

## 3. Token colours

| Token | Example in Crystal | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `def, class, module` | #569CD6 blue / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Array` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amounts` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Ruby-like joy with native performance; excellent for CLIs.

**Weak at:** Small community; slow compile times; limited libraries.

## 5. Use it when

- **Use it when:** you want Ruby ergonomics with compiled speed.
- **Avoid when:** large teams, or projects needing a big ecosystem.

## 6. Ecosystem

Tools: crystal CLI, shards (packages), Lucky and Kemal (web).

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
