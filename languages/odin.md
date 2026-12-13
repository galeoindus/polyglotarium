# Odin

**एक नज़र में (हिंदी):** C का साफ़ विकल्प — छोटी भाषा, data-oriented design, तेज़ compile, कोई hidden magic नहीं।

| | |
|---|---|
| पहला रिलीज़ | 2016 (still pre-1.0 in 2026) — Ginger Bill (Bill Hall) |
| Paradigm | Imperative, data-oriented, procedural with parametric polymorphism |
| Typing | Static, strong; explicit and simple |
| File extension | `.odin` |

## 1. What it is

Odin is a C-like language for modern systems work: slices, maps, `defer`, explicit allocators, no inheritance, and a very fast compiler. It targets games, tools and data-oriented software.

**Used for:** game development (Handmade-style projects), tools, graphics and audio programming, replacing C in small codebases.

## 2. Syntax at a glance

```odin
package main

import "core:fmt"

GST :: 0.18

total :: proc(amounts: []f64) -> f64 {
	sum: f64 = 0
	for a in amounts { sum += a }
	return sum * (1 + GST)
}

main :: proc() {
	fmt.println("Total:", total([]f64{1000, 500}))
}
```

`::` declares constants and procedures; `:=` declares variables. Slices carry length. `defer` handles cleanup. Explicit allocators everywhere.

## 3. Token colours

| Token | Example in Odin | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `package, proc, import` | #569CD6 blue / #C678DD purple |
| String | `"Total:"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `f64` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Very fast compile times; simple to learn; excellent data-oriented ergonomics.

**Weak at:** Pre-1.0; small ecosystem; few jobs.

## 5. Use it when

- **Use it when:** you want a cleaner C for games, tools or graphics.
- **Avoid when:** production systems needing stability guarantees today.

## 6. Ecosystem

Tools: odin compiler, vendor libraries, VS Code and ols language server.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
