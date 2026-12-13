# Q# — A to Z (complete reference)

**एक नज़र में (हिंदी):** Q# में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 23 |
| Operators and punctuation | 10 |
| Number / literal forms | 6 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://learn.microsoft.com/en-us/azure/quantum/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Q# describes quantum operations: allocate qubits, apply gates, measure. It runs on simulators or real quantum hardware.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `adjoint` | Modifier / annotation | Auto-generate the inverse | #569CD6 blue / #E06C75 red |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `body` | Keyword | Start the implementation | #569CD6 blue / #C678DD purple |
| `borrow` | Keyword | Borrow qubits temporarily | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `controlled` | Modifier / annotation | Auto-generate a controlled version | #569CD6 blue / #E06C75 red |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `elif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fail` | Control keyword | Abort with a message | #C586C0 mauve / #C678DD purple |
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `fixup` | Control keyword | Correction step in a repeat loop | #C586C0 mauve / #C678DD purple |
| `for` | Control keyword | Loop over a range | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Declare a classical function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Bind an immutable value | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `mutable` | Modifier / annotation | Allow mutation | #569CD6 blue / #E06C75 red |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `namespace` | Keyword | Declare a namespace | #569CD6 blue / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `open` | Keyword | Import a namespace | #569CD6 blue / #C678DD purple |
| `operation` | Keyword | Declare a quantum operation | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `repeat` | Control keyword | Repeat-until-success loop | #C586C0 mauve / #C678DD purple |
| `return` | Control keyword | Leave the operation | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set` | Keyword | Assign to a mutable variable | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `until` | Control keyword | Loop end condition | #C586C0 mauve / #C678DD purple |
| `use` | Keyword | Allocate qubits | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `&&&` | Operator | Copy-and-update for user types | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function type | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |
| `_` | Operator | Placeholder in a lambda | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Adjoint functor | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Int, 64-bit | #569CD6 blue / #D19A66 orange |
| `3.14` | Double | #569CD6 blue / #D19A66 orange |
| `0.18` | Double | #569CD6 blue / #D19A66 orange |
| `One / Zero` | Qubit measurement results | #569CD6 blue / #D19A66 orange |
| `PauliX` | Quantum gate constant | #569CD6 blue / #D19A66 orange |
| `H` | Hadamard gate constant | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Int` | 64-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `Double` | Double-precision number | #4EC9B0 teal / #E5C07B yellow |
| `Bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `Qubit` | A qubit handle | #4EC9B0 teal / #E5C07B yellow |
| `Result` | One or Zero from measurement | #4EC9B0 teal / #E5C07B yellow |
| `Pauli` | Pauli operator constant | #4EC9B0 teal / #E5C07B yellow |
| `Range` | Start, step and end | #4EC9B0 teal / #E5C07B yellow |
| `String` | Text | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Immutable array | #4EC9B0 teal / #E5C07B yellow |
| `Operation` | Callable quantum operation | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `AssertQubit` | Built-in function | Assert a qubit's state | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CNOT` | Built-in function | Controlled NOT gate | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DumpMachine` | Built-in function | Show the quantum state | #DCDCAA yellow / #61AFEF blue |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `H` | Built-in function | Hadamard gate | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `M` | Built-in function | Measure a qubit | #DCDCAA yellow / #61AFEF blue |
| `Message` | Built-in function | Print for debugging | #DCDCAA yellow / #61AFEF blue |
| `MResetZ` | Built-in function | Measure and reset | #DCDCAA yellow / #61AFEF blue |

### X

| Word | Category | What it does | Colour |
|---|---|---|---|
| `X / Y / Z` | Built-in function | Pauli gates | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.qs` |
| Encoding | UTF-8 |
| Comment | `//`, `///` docs |
| Tooling | Azure Quantum Development Kit, VS Code, simulators |
| Model | Quantum operations plus classical control |

## Part 7 — What the machine actually runs

Q# is not compiled to machine code for a CPU: the compiler produces a quantum instruction trace that a simulator or hardware backend executes. Qubits are not variables you can copy, and measurement collapses state — which is why the language has `use`, `borrow` and adjoint generation rather than ordinary assignment.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Microsoft.Quantum.Intrinsic` | H, X, Y, Z, CNOT, M for gates and measurement |
| `Microsoft.Quantum.Measurement` | MResetZ, Measure, MResetEachZ |
| `Microsoft.Quantum.Canon` | ApplyToEach, Controlled, Adjoint helpers |
| `Microsoft.Quantum.Math` | Sin, Cos, Sqrt, PI, IntAsDouble |
| `Microsoft.Quantum.Arithmetic` | Adders, comparators, phase estimation |
| `Microsoft.Quantum.Preparation` | State preparation routines |
| `Microsoft.Quantum.Diagnostics` | DumpMachine, AssertQubit, CheckZero |
| `Microsoft.Quantum.Random` | Random numbers using qubits |
| `Microsoft.Quantum.Convert` | Type conversions |
| `Microsoft.Quantum.Arrays` | ElementAt, Most, Rest, Zipped |
