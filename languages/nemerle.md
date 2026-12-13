# Nemerle

**एक नज़र में (हिंदी):** .NET पर hybrid भाषा — C# जैसी syntax में functional pattern matching और macros।

| | |
|---|---|
| पहला रिलीज़ | 2003 — Kamil Skalski, Michał Moskal, Paweł Olsztajn and the Nemerle team |
| Paradigm | Multi-paradigm: functional, object-oriented, with compile-time macros |
| Typing | Static, strong, with inference |
| File extension | `.n` |

## 1. What it is

Nemerle brought pattern matching, variants, macros and type inference to .NET before C# had them. Development has largely stalled, but it remains an interesting study in metaprogramming on the CLR.

**Used for:** experiments on the CLR, legacy .NET research projects, teaching functional features in a .NET setting.

## 2. Syntax at a glance

```nemerle
def gst = 0.18;
def total(amounts : list[float]) : float {
  | [] => 0.0
  | xs => List.Sum(xs) * (1.0 + gst)
}
```

`def` binds values and functions; `match`-style `|` clauses handle variants. Macros run at compile time and can generate IL.

## 3. Token colours

| Token | Example in Nemerle | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `def, variant, macro` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `list` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `xs` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Pushed functional features onto .NET early; powerful macro system.

**Weak at:** Effectively abandoned; almost no tooling or community.

## 5. Use it when

- **Use it when:** you study CLR language design or maintain old code.
- **Avoid when:** new development.

## 6. Ecosystem

Tools: Nemerle compiler for .NET/Mono, Visual Studio add-in (dated).

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
