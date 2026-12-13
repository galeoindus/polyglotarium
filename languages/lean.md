# Lean

**एक नज़र में (हिंदी):** गणित के proofs की आधुनिक भाषा — Lean 4 से theorems और verified software दोनों लिखे जाते हैं।

| | |
|---|---|
| पहला रिलीज़ | 2013 (Lean 4 in 2021) — Leonardo de Moura, Microsoft Research |
| Paradigm | Dependent type theory, proof assistant, functional |
| Typing | Static, dependent; proofs are terms |
| File extension | `.lean` |

## 1. What it is

Lean is a proof assistant and programming language: you state a theorem as a type and prove it by constructing a term. Lean 4 is also a fast functional language, and mathlib is one of the largest formalised mathematics libraries in existence.

**Used for:** formalised mathematics (mathlib), verified algorithms, teaching proofs, AI theorem-proving research.

## 2. Syntax at a glance

```lean
def gst : Float := 0.18

theorem total_nonneg (a b : Float) (ha : 0 ≤ a) (hb : 0 ≤ b) : 0 ≤ a + b := by
  positivity
```

`def` defines, `theorem` states a proposition, `by` starts tactic mode. `#check` and `#eval` inspect terms.

## 3. Token colours

| Token | Example in Lean | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `def, theorem, by` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `-- note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `positivity` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Float` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `ha` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Very active community (mathlib); excellent editor integration; fast kernel.

**Weak at:** Steep learning curve; not for general software; specialised.

## 5. Use it when

- **Use it when:** you formalise mathematics or verify algorithms.
- **Avoid when:** ordinary application development.

## 6. Ecosystem

Tools: VS Code + Lean 4 extension, mathlib, Lake build tool.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
