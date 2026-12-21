# Clojure

## Snapshot
Functional Lisp on the JVM (also CLJS/ClojureDart), immutable persistent data structures, dynamic typing with optional specs, REPL-driven development, STM and atoms for state. Data-oriented: maps everywhere, functions over them.

## Commands
```bash
clj -M:dev                    # REPL with deps
clojure -M -m app.core
clojure -X:test               # or lein test
clj-kondo --lint src          # fast static analysis
cljfmt fix src
lein deps :tree
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| `nil` from a missing map key | NPE deep in a chain | `get` with a default, `->` with `some->`, destructuring |
| Lazy seq realised twice | repeated side effects / queries | `doall`/`vec` when you need eager |
| Holding the head of a lazy seq | memory blowup | `doall` in a loop, or use transducers |
| `assoc` on nil | creates a map, hides a bug | check the value first |
| Mutable Java object shared | race | keep it inside one thread, or wrap in an atom |
| `swap!` with a side-effecting fn | fn may retry | keep swap functions pure |
| Blocking inside a `future`/`go` | thread starvation | `go` blocks are not for blocking IO; use `thread`/a pool |
| Exception swallowed in a future | silent failure | dereference and handle, or use `ex-info` + logging |
| Overuse of `def` inside functions | global state | `let` locals |
| Deep recursion | stack overflow | `recur`, `loop` |

## Debugging
The REPL is the debugger: evaluate forms in the running system (`(require ... :reload)`, `(in-ns ...)`). `tap>`/`portal` for value inspection. `clojure.spec`/`malli` instrumentation for argument validation. Stack traces are long (JVM + lazy seqs) — read the first frame in your namespace. `clj-kondo` catches most real mistakes before you run anything.

## Error decoder
`NullPointerException` → a nil in a Java interop call or a map chain. `ClassCastException` → a wrong type reaching an interop method. `ArityException` → wrong argument count to a function. `IllegalArgumentException: Don't know how to create ISeq` → passing a non-collection where a seq is expected. Full table: `../core/error-message-decoder.md`.

## Performance
`criterium` for benchmarks (it handles JIT warm-up). Wins: transducers instead of chained lazy seqs in hot paths, `transient` for building large collections, `into` with a target collection, avoid reflection (`*warn-on-reflection*`), type hints on interop calls, primitive arrays for numeric work, and `(set! *unchecked-math* :warn-on-boxed)` during optimisation.

## Review checklist
1. No `nil` propagating silently; destructuring and defaults at the boundary.
2. Lazy sequences realised where they cross a boundary or hold the head.
3. `swap!` functions pure; state changes confined to atoms/refs.
4. No blocking inside `go` blocks.
5. `*warn-on-reflection*` on and no warnings in hot code.
6. `clj-kondo` clean; `cljfmt` applied.
7. Specs/malli for public function boundaries.
8. Tests cover nil and empty inputs.
