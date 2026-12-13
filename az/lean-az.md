# Lean — A to Z (complete reference)

**एक नज़र में (हिंदी):** Lean में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 30 |
| Operators and punctuation | 11 |
| Number / literal forms | 8 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://lean-lang.org/documentation/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Lean is a proof assistant and a fast functional language. Lean 4 is used for both formalised mathematics and verified programs.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `by` | Control keyword | Start tactic mode | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `class` | Keyword | Type class | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `def` | Keyword | Define a value or function | #569CD6 blue / #C678DD purple |
| `do` | Control keyword | Start a do block | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `exact` | Built-in function | Close the goal with a term | #DCDCAA yellow / #61AFEF blue |
| `example` | Keyword | An anonymous theorem | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Float` | Type / class | IEEE-754 double | #4EC9B0 teal / #E5C07B yellow |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `have` | Keyword | Introduce an intermediate fact | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load a module | #569CD6 blue / #C678DD purple |
| `inductive` | Type / class | Define an inductive type | #4EC9B0 teal / #E5C07B yellow |
| `instance` | Keyword | Provide a type class instance | #569CD6 blue / #C678DD purple |
| `Int` | Type / class | Integers | #4EC9B0 teal / #E5C07B yellow |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lemma` | Keyword | A helper theorem | #569CD6 blue / #C678DD purple |
| `let` | Keyword | Bind a value | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Control keyword | Pattern match | #C586C0 mauve / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `namespace` | Keyword | Named scope | #569CD6 blue / #C678DD purple |
| `Nat` | Type / class | Natural numbers | #4EC9B0 teal / #E5C07B yellow |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `open` | Keyword | Bring names into scope | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Return a value | #C586C0 mauve / #C678DD purple |
| `rfl` | Built-in function | Close a goal by reflexivity | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `section` | Keyword | Group with shared variables | #569CD6 blue / #C678DD purple |
| `simp` | Built-in function | Simplify the goal | #DCDCAA yellow / #61AFEF blue |
| `String` | Type / class | Text | #4EC9B0 teal / #E5C07B yellow |
| `structure` | Type / class | Define a record | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `theorem` | Keyword | State a theorem to prove | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `variable` | Keyword | Declare a variable in a section | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `with` | Control keyword | Start the branches | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Definitional equality, or Boolean equality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Ordering | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Boolean operators | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function type or implication | #D4D4D4 grey / #56B6C2 cyan |
| `<- ` | Operator | Assignment in do blocks | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Constructor separator | #D4D4D4 grey / #56B6C2 cyan |
| `:= ` | Operator | Definition | #D4D4D4 grey / #56B6C2 cyan |
| `..` | Operator | Range | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Operator | Explicit argument application | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Nat, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `42 : Int` | Integer | #569CD6 blue / #D19A66 orange |
| `3.14` | Float, IEEE-754 double | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `1/3` | Rational, exact | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `True/False` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Nat` | Natural numbers, arbitrary precision | #4EC9B0 teal / #E5C07B yellow |
| `Int` | Integers | #4EC9B0 teal / #E5C07B yellow |
| `Float` | IEEE-754 double | #4EC9B0 teal / #E5C07B yellow |
| `Bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `String` | Text | #4EC9B0 teal / #E5C07B yellow |
| `List` | Linked list | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Persistent indexed array | #4EC9B0 teal / #E5C07B yellow |
| `Option / Except` | Optional and fallible | #4EC9B0 teal / #E5C07B yellow |
| `Prop` | Propositions and proofs | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `#check` | Built-in function | Show the type of an expression | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `#eval` | Built-in function | Evaluate an expression | #DCDCAA yellow / #61AFEF blue |
| `exact` | Built-in function | Close the goal with a term | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `intro` | Built-in function | Introduce a hypothesis | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `omega` | Built-in function | Solve linear arithmetic goals | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `rfl` | Built-in function | Close a goal by reflexivity | #DCDCAA yellow / #61AFEF blue |
| `rw` | Built-in function | Rewrite using an equality | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `simp` | Built-in function | Simplify the goal with rewrite rules | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.lean` |
| Encoding | UTF-8, unicode syntax supported |
| Comment | `--`, `/- -/` nested |
| Build | lake, mathlib for mathematics |
| Kernel | A small trusted type checker |

## Part 7 — What the machine actually runs

Lean 4 compiles to C and then to native code, and proofs are erased — they convince the kernel, they do not run. `Nat` is arbitrary precision; `Float` is IEEE-754. Because a proof term is checked by a tiny kernel, a verified function is far stronger evidence than a test suite, at the cost of writing the proof.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Init` | Core types, logic and tactics |
| `Mathlib` | Large library of formalised mathematics |
| `Std` | Standard data structures: arrays, hash maps |
| `Lean.Data` | JSON, persistent arrays and other data types |
| `Lean.Elab` | Elaboration and tactic framework |
| `Lean.Meta` | Metaprogramming over expressions |
| `Lean.Parser` | Parser combinators for syntax |
| `Lean.System` | IO, files and processes |
| `Lean.Compiler` | Compilation to C |
| `Batteries` | Community standard library additions |
