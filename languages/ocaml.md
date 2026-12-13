# OCaml

**एक नज़र में (हिंदी):** फ्रांस की functional भाषा — बहुत तेज़ compiled कोड, मज़बूत type system। Jane Street और Coq इसी पर चलते हैं।

| | |
|---|---|
| पहला रिलीज़ | 1996 — Xavier Leroy, Jérôme Vouillon, Didier Rémy, Jérôme Vouillon (INRIA) |
| Paradigm | Multi-paradigm: functional, imperative, object-oriented |
| Typing | Static, strong, inferred (Hindley–Milner with modules/functors) |
| Memory | Garbage collected (fast, low-latency) |
| File extension | `.ml, .mli, .mll, .mly` |
| Current version | OCaml 5.x (2025–26), with multicore support |
| TIOBE, Dec 2026 | 40 (0.27%) |

## 1. What it is and where it is used

OCaml is a pragmatic functional language with an exceptionally strong module system (functors), fast native compilation and a well-deserved reputation for compilers and formal tools. OCaml 5 added shared-memory parallelism.

**Used for:** compilers and static analysers, formal verification (Coq is written in OCaml), financial systems (Jane Street), blockchain (Tezos), web backends (Dream, Melange).

## 2. Syntax foundations

```ocaml
type order = { id : string; amount : float; status : string }

let gst = 0.18

let total orders =
  match orders with
  | [] -> Error "no orders"
  | _ ->
    let sum =
      orders
      |> List.filter (fun o -> o.status <> "cancelled")
      |> List.fold_left (fun acc o -> acc +. o.amount) 0.0
    in
    Ok (sum *. (1.0 +. gst))

let () =
  let orders = [ { id = "A1"; amount = 1000.0; status = "paid" } ] in
  match total orders with
  | Ok t -> Printf.printf "Total: %.2f\n" t
  | Error e -> print_endline e
```

`let ... in` scopes a binding. `+.` and `*.` are float operators (integers use `+` and `*`). `<>` is inequality. Pattern matching is exhaustive and checked by the compiler.

## 3. Syntax highlighting — this language's tokens

How OCaml source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in OCaml | Colour |
|---|---|---|
| Keyword | `let, type, module, match` | #569CD6 blue / #C678DD purple |
| Control keyword | `if, then, else, begin` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `(* note *)` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `orders` | #9CDCFE light blue / #E06C75 red |
| Operator | `|>` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Float operators with a dot (`+.`, `*.`) are a distinctive OCaml token. Comments use `(* *)` and nest, which most themes handle correctly.

## 4. Strengths

- Very fast native code with a simple, precise type system.
- Module system and functors scale to large programs.
- Excellent for compilers, interpreters and analysis tools.
- Pattern matching plus exhaustiveness checks eliminate many bugs.
- Mature, stable, with real industrial users.

## 5. Weaknesses and traps

- Small ecosystem and hiring pool.
- Standard library is minimal; you need `opam` packages.
- Error messages can be cryptic with complex types.
- Tooling culture is improving but trails mainstream languages.
- Multicore support is recent.

## 6. Common mistakes

- Mixing integer and float operators (`+` vs `+.`).
- Using `==` (structural) when physical equality `==` was meant — and vice versa.
- Ignoring `.mli` interface files, letting internals leak.
- Over-using mutable refs in functional code.
- Skipping the module boundary discipline that makes OCaml scale.

## 7. Best practices in 2026

- Write `.mli` files to define the public interface of each module.
- Model with variants and records; let the compiler check exhaustiveness.
- Use `dune` for builds and `opam` for dependencies.
- Format with `ocamlformat`; test with Alcotest or OUnit.
- Prefer immutable data; isolate mutation.
- Profile with `perf`/`landmarks` before optimising.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Build | dune |
| Packages | opam |
| Web | Dream, Melange, Mirage |
| Testing | Alcotest, OUnit, QCheck |
| Format | ocamlformat |
| Notable users | Jane Street, Tezos, Coq, Rust compiler (early) |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the OCaml idiom: variants, exhaustive match and the module system | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you build compilers, analysers, verification tools or high-performance functional services.
- **Avoid when:** large hiring needs, mobile or front-end-first products, or teams new to FP.
- **Compared with:** faster and less pure than Haskell; less mainstream than F# or Scala; superb for language tooling.
