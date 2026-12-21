# Ballerina

## Snapshot
Statically typed, cloud-oriented language built around network services: first-class `service`/`resource` functions, built-in JSON/XML types, explicit `error` handling with `check`, sequence diagrams generated from code. Aimed at integration work where the hard part is the network, not the syntax.

## Commands
```bash
bal new myapp && cd myapp
bal run
bal test
bal build
bal format
bal graph          # architecture diagram from the code
```

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `check` on a call that can fail without context | a bare error reaches the caller | add context: `check getClient().get(path)` with a meaningful error type |
| `panic`/`trap` misuse | unrecoverable service crash | return an `error` instead |
| Unbounded record from JSON | missing fields silently defaulted | validate with a closed record type |
| Blocking call in a resource function | throughput collapse | use async clients, or a worker |
| Ignored `error` | compile warning, then runtime surprise | handle it |
| Hardcoded endpoint | environment-specific failure | configurable value via `configurable` |
| Mutable global state in a service | cross-request contamination | per-request state only |

## Debugging
`bal test` with `--code-coverage`; `bal run --observability-instrumentation` for metrics/traces. Errors are values — print the error's `detail()` for the cause. The generated sequence diagram (`bal graph`) is the fastest way to see whether the call order matches the intent.

## Review checklist
1. Every fallible call either `check`ed or handled with context.
2. Record types closed where the payload contract is fixed.
3. No hardcoded hosts or credentials (`configurable` instead).
4. No mutable global state in services.
5. Tests cover the error path of each remote call.
