# Standard ML

**एक नज़र में (हिंदी):** 1980s की typed functional भाषा — pattern matching और modules का साफ़ design, आज भी पढ़ाई जाती है।

| | |
|---|---|
| पहला रिलीज़ | 1990 (definition); ML from 1973 — Robin Milner and the ML community |
| Paradigm | Functional, with pattern matching, modules and functors |
| Typing | Static, strong, inferred (Hindley–Milner) |
| File extension | `.sml, .sig, .fun` |

## 1. What it is

Standard ML formalised ML's type inference and added a rigorous module system with signatures and functors. It is the reference point for typed functional languages and still used in teaching and compiler research.

**Used for:** teaching functional programming, compiler courses, verification research, SML/NJ and MLton-based tools.

## 2. Syntax at a glance

```standard-ml
val gst = 0.18

fun total (amounts : real list) =
  List.foldl (fn (a, acc) => a + acc) 0.0 amounts * (1.0 + gst)

val () = print (Real.toString (total [1000.0, 500.0]) ^ "\n")
```

`val` binds, `fun` defines functions, `fn` is a lambda. Pattern matching in function arguments replaces conditionals. `^` concatenates strings.

## 3. Token colours

| Token | Example in Standard ML | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `val, fun, fn, datatype` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `(* note *)` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `real` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amounts` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Rigorous, elegant type system; excellent for teaching semantics.

**Weak at:** Very small community; limited libraries; little industry use.

## 5. Use it when

- **Use it when:** you teach or study typed functional programming.
- **Avoid when:** product development.

## 6. Ecosystem

Tools: MLton, SML/NJ, MLKit, HaMLet.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
