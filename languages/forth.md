# Forth

**एक नज़र में (हिंदी):** 1970 की stack भाषा — अंतरिक्ष और embedded systems में आज भी; पूरा system कुछ KB में।

| | |
|---|---|
| पहला रिलीज़ | 1970 — Charles H. Moore |
| Paradigm | Stack-based, concatenative, extensible (words define words) |
| Typing | None; untyped cells |
| File extension | `.fth, .fs, .4th` |

## 1. What it is

Forth is a stack machine you program by defining words; the compiler is part of the language and you extend it as you work. Its tiny footprint keeps it in firmware, boot loaders and space probes.

**Used for:** embedded firmware, boot loaders, small instruments, Open Firmware, teaching stack machines.

## 2. Syntax at a glance

```forth
: total ( a b -- sum ) + 118 100 */ ;
```

Numbers push onto the stack; words consume them. `:` starts a definition, `;` ends it. Comments use `( ... )` or `\`.

## 3. Token colours

| Token | Example in Forth | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `: ; VARIABLE` | #569CD6 blue / #C678DD purple |
| String | `." text"` | #CE9178 orange / #98C379 green |
| Comment | `( note )` | #6A9955 green / #5C6370 grey |
| Number | `118` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `CREATE` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `VARIABLE` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Extremely small and fast; total control; interactive development on tiny hardware.

**Weak at:** Write-only stack code; almost no libraries; very few practitioners.

## 5. Use it when

- **Use it when:** you have severe memory limits or maintain legacy embedded systems.
- **Avoid when:** anything with a normal OS and memory budget.

## 6. Ecosystem

Tools: gforth, SwiftForth, Mecrisp (microcontrollers).

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
