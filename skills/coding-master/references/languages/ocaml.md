# OCaml

## Snapshot
Statically typed with strong inference, functional-first with modules and functors, immutable by default, GC'd (two: minor/major), exceptions plus `result` for errors, no null (`option`). Fast native compilation; used for compilers, formal tools, finance.

## Commands
```bash
dune build
dune test
dune utop                # REPL with libs loaded
dune fmt                 # ocamlformat
opam install <pkg>
ocamlfind / utop
ocamlc -w +a-4-9-40-41-42-44-45-70 file.ml    # aggressive warnings
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Non-exhaustive match | `Match_failure` at runtime | the compiler warns (warning 8) — treat warnings as errors |
| `Option.get`/`List.hd` on empty | exception | pattern match, `Option.value ~default` |
| `=` (structural) vs `==` (physical) | wrong comparison on mutable data | `=` for values, `==` only for identity |
| Mutable record/ref shared | surprising state | keep values immutable; confine `ref` |
| `List.length` in a loop condition | O(n²) | compute once |
| `String` concatenation in a loop | O(n²) | `Buffer` |
| Stack overflow on long lists | recursion depth | tail recursion with an accumulator |
| Polymorphic compare on functions/cycles | exception or wrong | explicit comparison functions |
| `float` vs `int` operator mixing | type error | `float_of_int`, `+.` etc. |
| Unused-variable warning ignored | a real typo | `-w +a` and fix |
| Module signature hiding needed functions | `.mli` out of sync | update the interface |

## Debugging
`utop` for interactive evaluation against real types. `OCAMLRUNPARAM=b` gives backtraces on exceptions; compile with `-g`. `dune utop` to explore a library. `Match_failure` names the file and line — that is usually enough. `ppx_deriving`/`pp` for printing values. For performance, `perf` and `-O3`-equivalent flags (`-O3 -unbox-closures`).

## Error decoder
`This expression has type X but an expression was expected of type Y` → read both; the error is often at the enclosing call. `Unbound value` → a missing `open` or a typo. `Match_failure` → non-exhaustive match. `Stack_overflow` → non-tail recursion. Full table: `../core/error-message-decoder.md`.

## Performance
Native (`dune build --profile release`) before measuring. Wins: tail recursion, `Buffer` for strings, `Array`/`Bytes` for numeric work, avoid boxing (specialised types), `Hashtbl` with a good initial size, `-O3 -unbox-closures`, and check the GC (`OCAMLRUNPARAM=v=0x400`) for a major-heap problem.

## Review checklist
1. All matches exhaustive; warnings as errors.
2. No partial functions (`List.hd`, `Option.get`) on untrusted data.
3. Tail recursion for anything that can be long.
4. `.mli` interfaces updated with the implementation.
5. `Buffer` for string building; no O(n²) concatenation.
6. `=` for structural comparison; `==` never used on values.
7. `dune fmt` applied; `dune build @all` clean.
8. Tests (`alcotest`/`ounit`) cover the error and empty cases.
