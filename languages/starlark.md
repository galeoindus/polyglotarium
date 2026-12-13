# Starlark

**एक नज़र में (हिंदी):** Python जैसी पर deterministic config भाषा — Bazel builds और Kubernetes tooling में।

| | |
|---|---|
| पहला रिलीज़ | 2017 (Bazel's Skylark renamed Starlark) — Google (Bazel team) |
| Paradigm | Imperative configuration, Python-like but restricted |
| Typing | Dynamic with static checks where the host allows |
| File extension | `.bzl, .star, BUILD, WORKSPACE` |

## 1. What it is

Starlark is a Python dialect designed for configuration: no I/O, no recursion, deterministic evaluation, and a fixed API surface. Bazel uses it for build rules; other tools use it for safe, reproducible config.

**Used for:** Bazel BUILD and .bzl files, Buck2, custom build rules, reproducible configuration in CI systems.

## 2. Syntax at a glance

```starlark
GST = 0.18

def total(amounts):
    return sum(amounts) * (1 + GST)

print(total([1000, 500]))
```

Looks like Python but has no classes, no `while`, no imports beyond `load()`. Deterministic execution is guaranteed, so results cache reliably.

## 3. Token colours

| Token | Example in Starlark | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `def, load, for` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `struct` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `GST` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Safe, deterministic config with familiar Python syntax.

**Weak at:** Only useful in hosts that embed it; no general-purpose use.

## 5. Use it when

- **Use it when:** you write Bazel build rules or reproducible config.
- **Avoid when:** application logic.

## 6. Ecosystem

Tools: Bazel, Buck2, starlark-go, buildifier.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
