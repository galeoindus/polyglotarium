# Coq

**एक नज़र में (हिंदी):** प्रमाण की भाषा — theorem को code की तरह लिखकर साबित करो। गणित और software correctness के लिए।

| | |
|---|---|
| पहला रिलीज़ | 1989 (Rocq rename discussed 2024–25) — INRIA and École Normale Supérieure, France |
| Paradigm | Dependent type theory, proof assistant, functional |
| Typing | Static, dependent types; proofs are first-class terms |
| File extension | `.v` |

## 1. What it is

Coq (Rocq) is an interactive proof assistant: you state a theorem and build a proof term that the kernel verifies. It is used for formalised mathematics (the Four Colour Theorem, CompCert) and verified software.

**Used for:** verified compilers and kernels, formalised mathematics, program verification, teaching logic and type theory.

## 2. Syntax at a glance

```coq
Require Import Coq.Reals.Reals.
Open Scope R_scope.

Definition gst : R := 0.18.

Lemma total_positive : forall a b : R, a > 0 -> b > 0 -> a + b > 0.
Proof.
  intros a b Ha Hb. lra.
Qed.
```

`Definition` and `Lemma` state things; `Proof ... Qed` builds the proof with tactics (`intros`, `lra`). The kernel checks every step.

## 3. Token colours

| Token | Example in Coq | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `Definition, Lemma, Theorem` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `(* note *)` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `intros` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `R` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `a` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Extremely high assurance; proofs are machine-checked.

**Weak at:** Very steep learning curve; slow for large developments; tiny industry use.

## 5. Use it when

- **Use it when:** correctness must be proven, not tested.
- **Avoid when:** ordinary software development.

## 6. Ecosystem

Tools: CoqIDE, VS Code + Coq LSP, Mathematical Components, CompCert.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
