# Coq — A to Z (complete reference)

**एक नज़र में (हिंदी):** Coq में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 10 |
| Number / literal forms | 7 |
| Data types | 8 |
| Built-ins listed | 8 |
| Official reference | https://coq.inria.fr/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |

Coq (Rocq) is a proof assistant: you state a theorem and build a proof term that the kernel checks. `Qed` ends a proof.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Admitted` | Control keyword | Skip the proof, unsafe | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Definition` | Keyword | Define a term or function | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close a construct | #C586C0 mauve / #C678DD purple |
| `exists` | Keyword | Existential quantifier | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Fixpoint` | Keyword | Recursive definition | #569CD6 blue / #C678DD purple |
| `forall` | Keyword | Universal quantifier | #569CD6 blue / #C678DD purple |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Hypothesis` | Keyword | Assume something in a section | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional on a boolean | #C586C0 mauve / #C678DD purple |
| `Import` | Keyword | Bring names into scope | #569CD6 blue / #C678DD purple |
| `Inductive` | Keyword | Define an inductive type | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Lemma` | Keyword | State a lemma to prove | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Control keyword | Pattern match on a term | #C586C0 mauve / #C678DD purple |
| `Module` | Keyword | Group definitions | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nat` | Type / class | Natural numbers | #4EC9B0 teal / #E5C07B yellow |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Proof` | Keyword | Start a proof | #569CD6 blue / #C678DD purple |
| `Prop` | Type / class | Types of propositions | #4EC9B0 teal / #E5C07B yellow |

### Q

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Qed` | Control keyword | End and check the proof | #C586C0 mauve / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Record` | Keyword | Define a record type | #569CD6 blue / #C678DD purple |
| `Require` | Keyword | Load a library | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Section` | Keyword | Group with local variables | #569CD6 blue / #C678DD purple |
| `Set` | Type / class | Computational types | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `Theorem` | Keyword | State a theorem | #569CD6 blue / #C678DD purple |
| `Type` | Type / class | The type of types | #4EC9B0 teal / #E5C07B yellow |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Variable` | Keyword | Declare a section variable | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `with` | Keyword | Auxiliary in a match or record | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `->` | Operator | Function type or implication | #D4D4D4 grey / #56B6C2 cyan |
| `<- >` | Operator | Logical equivalence | #D4D4D4 grey / #56B6C2 cyan |
| `/\\` | Operator | Logical AND | #D4D4D4 grey / #56B6C2 cyan |
| `\\/` | Operator | Logical OR | #D4D4D4 grey / #56B6C2 cyan |
| `~` | Operator | Logical NOT | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Definitional equality | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `forall` | Operator | Universal quantification | #D4D4D4 grey / #56B6C2 cyan |
| `: ` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Constructor separator in Inductive | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `0` | Zero, a nat constructor | #569CD6 blue / #D19A66 orange |
| `1` | One, defined as S O | #569CD6 blue / #D19A66 orange |
| `0.18` | Real, needs a library | #569CD6 blue / #D19A66 orange |
| `Z` | Integer type from ZArith | #569CD6 blue / #D19A66 orange |
| `Q` | Rational type from QArith | #569CD6 blue / #D19A66 orange |
| `"text"` | String literal | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Prop` | Types of propositions, proofs live here | #4EC9B0 teal / #E5C07B yellow |
| `Set` | Computational types | #4EC9B0 teal / #E5C07B yellow |
| `Type` | The type of types | #4EC9B0 teal / #E5C07B yellow |
| `nat` | Natural numbers | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `list` | Linked list | #4EC9B0 teal / #E5C07B yellow |
| `option` | Some or None | #4EC9B0 teal / #E5C07B yellow |
| `prod` | Pair, written A * B | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `apply` | Built-in function | Apply a hypothesis or lemma | #DCDCAA yellow / #61AFEF blue |
| `auto` | Built-in function | Apply a search tactic | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `induction` | Built-in function | Prove by induction on a term | #DCDCAA yellow / #61AFEF blue |
| `intros` | Built-in function | Introduce hypotheses into the goal | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lia` | Built-in function | Solve linear integer arithmetic | #DCDCAA yellow / #61AFEF blue |
| `lra` | Built-in function | Solve linear real arithmetic | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `reflexivity` | Built-in function | Close a goal that is equal to itself | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `simpl` | Built-in function | Simplify the goal | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.v` |
| Encoding | UTF-8 |
| Comment | `(* *)` nested blocks |
| Build | coqc, coq_makefile, dune |
| Tactics | `intros`, `induction`, `lia`, `lra`, `auto` |

## Part 7 — What the machine actually runs

Coq does not produce a running program by default: it produces a **proof term** that a small trusted kernel type-checks. Extraction can turn a proven function into OCaml or Haskell code. Because the kernel is tiny, a proof is far stronger evidence than any test suite — but the effort is measured in days per theorem.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Coq.Init` | Core logic, equality, basic types |
| `Coq.Lists` | List definitions and lemmas |
| `Coq.Arith` | Natural number arithmetic |
| `Coq.ZArith` | Integer arithmetic |
| `Coq.QArith` | Rational numbers |
| `Coq.Reals` | Real numbers and analysis |
| `Coq.Strings` | Strings and characters |
| `Coq.Bool` | Boolean reflection |
| `Coq.Sorting` | Sorting and permutations |
| `Coq.Wellfounded` | Well-founded recursion |
| `Coq.FSets / Coq.MSets` | Finite and modular sets and maps |
| `Coq.micromega / lia / lra` | Decision procedures for arithmetic |
| `Coq.Program` | Program extraction with obligations |
| `Coq.extraction` | Extract OCaml or Haskell code |
