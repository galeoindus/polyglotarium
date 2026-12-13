# V

**एक नज़र में (हिंदी):** छोटी, तेज़, safe भाषा — Go जैसी आसान, C जैसी गति, 400KB बाइनरी।

| | |
|---|---|
| पहला रिलीज़ | 2019 (V 0.4 in 2023) — Alexander Medvednikov and contributors |
| Paradigm | Imperative, with functional features and immutability by default |
| Typing | Static, strong, with inference |
| File extension | `.v, .vsh` |

## 1. What it is

V aims to be simple, fast and safe: immutable variables by default, no null, no exceptions (result types instead), a tiny compiler, and binaries measured in hundreds of kilobytes.

**Used for:** CLI tools, web services (vweb), small native utilities, experiments in compiler design.

## 2. Syntax at a glance

```v
const gst = 0.18

fn total(amounts []f64) f64 {
	mut sum := 0.0
	for a in amounts { sum += a }
	return sum * (1 + gst)
}

fn main() {
	println('Total: ${total([1000.0, 500.0])}')
}
```

`:=` declares; `mut` marks mutability; `const` at file scope. Strings interpolate with `${}`. No null — use option types.

## 3. Token colours

| Token | Example in V | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `fn, const, mut` | #569CD6 blue / #C678DD purple |
| String | `'Total: ${...}'` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `f64` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Very small binaries and fast compile times; pleasant syntax.

**Weak at:** Still 0.x; ecosystem and stability concerns; small community.

## 5. Use it when

- **Use it when:** you want tiny native binaries with simple syntax.
- **Avoid when:** production systems needing proven stability.

## 6. Ecosystem

Tools: v compiler, vpm packages, vweb framework.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
