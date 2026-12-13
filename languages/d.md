# D

**एक नज़र में (हिंदी):** C++ का बेहतर विकल्प बनने की कोशिश — GC optional, compile-time power, native speed।

| | |
|---|---|
| पहला रिलीज़ | 2001 (D2 in 2007) — Walter Bright; Andrei Alexandrescu later |
| Paradigm | Multi-paradigm: systems, object-oriented, generic, functional |
| Typing | Static, strong, with templates and compile-time function evaluation |
| File extension | `.d, .di` |

## 1. What it is

D was built as a cleaner C++: modules instead of headers, built-in strings and arrays, garbage collection you can opt out of, and powerful compile-time features (CTFE, mixins, ranges).

**Used for:** systems tools, games, high-performance utilities, scripting with native speed, code generation.

## 2. Syntax at a glance

```d
import std.stdio, std.algorithm, std.array;

enum gst = 0.18;

void main() {
    double[] amounts = [1000, 500];
    double total = amounts.sum * (1 + gst);
    writefln("Total: %.2f", total);
}
```

`import` brings in modules; `enum` defines a compile-time constant; ranges and algorithms replace loops. `@safe` marks memory-safe code.

## 3. Token colours

| Token | Example in D | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `import, enum, void` | #569CD6 blue / #C678DD purple |
| String | `"Total: %.2f"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `writefln` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `double` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Very productive systems language with strong metaprogramming.

**Weak at:** Small community; three competing standard libraries historically; few jobs.

## 5. Use it when

- **Use it when:** you want C++ control with cleaner syntax and faster iteration.
- **Avoid when:** large-team projects or anything needing broad library support.

## 6. Ecosystem

Tools: dmd, ldc, gdc compilers; dub (packages).

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
