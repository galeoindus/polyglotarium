# Gleam

## Snapshot
Statically typed functional language on the BEAM (Erlang VM) or JavaScript. No null, no exceptions — `Result` and `Option` with exhaustive matching. Immutable data, pipelines, and interop with Erlang/Elixir or Node.

## Commands
```bash
gleam new app && cd app
gleam run
gleam test
gleam format
gleam build
gleam add package_name
```

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Panic on `let assert` | process crash | return a `Result` and match it |
| Unhandled `Error` | compile error (good) | propagate or convert at the boundary |
| `todo` left in | panic at runtime | implement, or return a typed error |
| Unbounded list building | memory growth | use an iterator/stream, or a tail-recursive accumulator |
| Erlang interop type mismatch | `badarg` from the BEAM side | wrap the call and convert types explicitly |
| Blocking call in a request handler | stalled process | use a Task, keep the handler short |
| Integer division surprise | truncated result | use `int.divide` deliberately, or floats |

## Debugging
The compiler is the first tool: exhaustive matching means most defects are caught before running. `gleam test` for the suite; `gleam run` for the app. On the BEAM you also get `:observer` and `:dbg` through Erlang interop. A crash reports the Erlang error tuple — read the reason, not the stack.

## Review checklist
1. No `let assert`/`todo` on data that can be malformed.
2. Every `Result` handled or propagated.
3. Tail-recursive accumulators for anything that can grow.
4. Erlang/JS interop wrapped with explicit type conversion.
5. `gleam format` applied; tests cover the `Error` branch.
