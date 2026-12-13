# Gleam

**एक नज़र में (हिंदी):** Erlang VM पर typed भाषा — छोटी, सुरक्षित, friendly compiler। 2020s की सबसे तेज़ी से बढ़ती नई भाषाओं में।

| | |
|---|---|
| पहला रिलीज़ | 2016 (1.0 in 2024) — Louis Pilfold |
| Paradigm | Functional, statically typed, compiles to Erlang and JavaScript |
| Typing | Static, strong, with exhaustive pattern matching and no null |
| File extension | `.gleam` |

## 1. What it is

Gleam is a small functional language with a friendly compiler that targets the Erlang VM (for fault tolerance) and JavaScript (for the browser). It has no exceptions or nulls — errors are values.

**Used for:** fault-tolerant backends on BEAM, full-stack web apps (Lustre), replacing Erlang or Elixir where static types help, JavaScript targets.

## 2. Syntax at a glance

```gleam
pub const gst = 0.18

pub fn total(amounts: List(Float)) -> Result(Float, Nil) {
  case amounts {
    [] -> Error(Nil)
    _ -> Ok(list.sum(amounts) *. 1.18)
  }
}
```

`case` is exhaustive. `*.` is float multiplication. `Result` replaces exceptions. No classes — data types and pattern matching instead.

## 3. Token colours

| Token | Example in Gleam | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `pub, fn, const, case` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Result` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amounts` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Small, safe and pleasant; runs on battle-tested BEAM; great compiler messages.

**Weak at:** Young ecosystem; fewer libraries than Elixir; small hiring pool.

## 5. Use it when

- **Use it when:** you want static types with Erlang's fault tolerance.
- **Avoid when:** large teams needing mature libraries today.

## 6. Ecosystem

Tools: gleam CLI, hex packages, Lustre and Wisp (web).

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
