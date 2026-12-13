# Mojo

**एक नज़र में (हिंदी):** Python जैसी आसान, C जैसी तेज़ — AI kernels के लिए बनी नई भाषा (Modular)।

| | |
|---|---|
| पहला रिलीज़ | 2023 — Chris Lattner and the Modular team |
| Paradigm | Multi-paradigm: Python-compatible syntax with systems-level features |
| Typing | Static with inference; Python interoperability |
| File extension | `.mojo, .🔥` |

## 1. What it is

Mojo aims to be a superset of Python that is fast enough for AI kernels: `fn` for typed, compiled functions, `struct` for value types, and SIMD/GPU access, while still importing Python packages.

**Used for:** AI inference and training kernels, high-performance Python extensions, GPU programming experiments, numerical libraries.

## 2. Syntax at a glance

```mojo
fn total(amounts: List[Float64]) -> Float64:
    var sum: Float64 = 0
    for a in amounts:
        sum += a
    return sum * 1.18

fn main():
    print(total([1000.0, 500.0]))
```

`fn` is a compiled, typed function; `def` keeps Python semantics. `var` and `let` declare mutable and immutable values. Python packages can be imported.

## 3. Token colours

| Token | Example in Mojo | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `fn, var, let, struct` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `1.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Float64` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Serious attempt to fix Python's speed problem without leaving Python syntax.

**Weak at:** Young and partly proprietary; tooling and platform support still limited.

## 5. Use it when

- **Use it when:** you write AI kernels or hot loops currently stuck in C/CUDA.
- **Avoid when:** general application development today.

## 6. Ecosystem

Tools: Modular MAX platform, Mojo SDK, VS Code extension.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
