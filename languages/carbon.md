# Carbon

**एक नज़र में (हिंदी):** Google का प्रयोगात्मक C++ उत्तराधिकारी — C++ कोड के साथ चल सके, ऐसा design।

| | |
|---|---|
| पहला रिलीज़ | 2022 (experimental) — Google (Chandler Carruth and team) |
| Paradigm | Imperative, systems, with modern generics and safety goals |
| Typing | Static, strong; bidirectional C++ interop |
| File extension | `.carbon` |

## 1. What it is

Carbon is an experimental successor language to C++: it aims for seamless C++ interop, modern generics, and a gentler migration path than a full rewrite. It is not production-ready and its future depends on community adoption.

**Used for:** experimentation only: compiler research, migration tooling, syntax exploration.

## 2. Syntax at a glance

```carbon
fn Total(amounts: i64) -> i64 {
  return amounts * 118 / 100;
}

fn Main() -> i32 {
  Print("{0}", Total(1500));
  return 0;
}
```

`fn` declares functions; types come after the colon; `i64` and `i32` are fixed-width integers. Interop with C++ is the design centre.

## 3. Token colours

| Token | Example in Carbon | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `fn, let, var, class` | #569CD6 blue / #C678DD purple |
| String | `"{0}"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `118` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `Total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `class` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amounts` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Serious attempt at a migration path for the world's largest C++ codebases.

**Weak at:** Experimental; no ecosystem; may never ship widely.

## 5. Use it when

- **Use it when:** you follow language design research or contribute to it.
- **Avoid when:** any production system today.

## 6. Ecosystem

Tools: Carbon explorer (Compiler Explorer), GitHub project.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
