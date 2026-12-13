# Factor

**एक नज़र में (हिंदी):** stack-based भाषा — function calls की जगह शब्दों को जोड़ो। छोटी, शक्तिशाली, अलग सोच।

| | |
|---|---|
| पहला रिलीज़ | 2003 — Slava Pestov |
| Paradigm | Stack-based concatenative, functional, with quotations |
| Typing | Dynamic with optional static checks |
| File extension | `.factor` |

## 1. What it is

Factor programs are sequences of words operating on a stack; quotations (`[ ... ]`) are first-class code blocks. It ships a self-hosted IDE, a modern standard library and unusually good tooling for a niche language.

**Used for:** language experimentation, text processing, small applications, teaching concatenative programming.

## 2. Syntax at a glance

```factor
USING: math sequences io ;
CONSTANT: gst 0.18
{ 1000 500 } sum 1 gst + * "Total: %.2f" printf
```

Values go on the stack; words consume and produce stack items. `[ ]` is a quotation (a function literal). Reading order is left to right, no precedence.

## 3. Token colours

| Token | Example in Factor | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `USING, CONSTANT, IN` | #569CD6 blue / #C678DD purple |
| String | `"Total: %.2f"` | #CE9178 orange / #98C379 green |
| Comment | `! note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `printf` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `CONSTANT` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `gst` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Extremely composable; excellent tooling and IDE for a niche language.

**Weak at:** Stack juggling is hard to read; tiny community; few jobs.

## 5. Use it when

- **Use it when:** you enjoy concatenative programming or want to study language design.
- **Avoid when:** team projects with mainstream expectations.

## 6. Ecosystem

Tools: Factor listener/IDE, Factor package manager.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
