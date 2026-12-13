# Mercury

**एक नज़र में (हिंदी):** Prolog का typed, industrial रूप — logic programming जिसमें compiler पूरी correctness जाँचे।

| | |
|---|---|
| पहला रिलीज़ | 1995 — Zoltán Somogyi and Fergus Henderson, University of Melbourne |
| Paradigm | Pure logic/functional, strongly typed, mode-and-determinism aware |
| Typing | Static, strong, with modes and determinism declarations |
| File extension | `.m` |

## 1. What it is

Mercury compiles a typed, pure logic language to efficient C: you declare modes (which arguments are inputs) and determinism, and the compiler enforces purity. It is used where correctness matters more than familiarity.

**Used for:** mission-critical rule systems, compiler research, verification-heavy logic programs, niche industrial systems.

## 2. Syntax at a glance

```mercury
:- module billing.
:- interface.
:- import_module float, list.
:- func gst = float.
:- func total(list(float)) = float.

:- implementation.
gst = 0.18.
total(Xs) = list.foldl(func(X, A) = X + A, Xs, 0.0) * (1.0 + gst).
```

Declarations come before implementation; `:-` introduces declarations. Modes and determinism (`det`, `semidet`) are part of every predicate's contract.

## 3. Token colours

| Token | Example in Mercury | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `:- module, :- func` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `% note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `list` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `Xs` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Very strong static guarantees for logic programs; compiles to fast C.

**Weak at:** Very steep learning curve; tiny community; rare tooling.

## 5. Use it when

- **Use it when:** you need reliable logic programming with proofs of determinism.
- **Avoid when:** mainstream development.

## 6. Ecosystem

Tools: Melbourne Mercury compiler, mmc --make, profiler and debugger.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
