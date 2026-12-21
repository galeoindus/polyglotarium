# D

## Snapshot
Statically typed, compiled, C-like syntax with garbage collection (or manual/`@nogc`), templates, ranges, compile-time function evaluation (CTFE), `scope` guards for RAII, `@safe`/`@trusted`/`@system` for memory-safety checking. Interoperates with C directly.

## Commands
```bash
dub init myapp && dub build && dub test
dmd -O -release -boundscheck=on app.d
ldc2 -O3 -release app.d
gdc -O2 app.d
dub run --build=release
```

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Array slice aliasing | changing a slice changes the original | `.dup` for an independent copy |
| Bounds error | `RangeError` (only in safe builds) | `-boundscheck=on` in tests, `@safe` where possible |
| `@system` code untested | memory corruption | mark `@safe` by default; isolate `@system` with a comment |
| GC pause in a realtime path | latency spike | `@nogc`, `-betterC`, or manual allocators |
| Template bloat | huge binaries | `-release`, watch with `-vtemplates` |
| Integer overflow | wraps in release | `-checkaction=context` in debug, explicit `checked` logic |
| `null` deref on a class reference | segfault | check, or use a struct + `Nullable` |
| Range invalidation | wrong data after mutation | don't mutate a container while iterating it |
| Dangling pointer from a slice of a local | garbage | `dup`, or return an owned array |

## Debugging
Build with `-g -debug` and use `gdb`/`ddd`; `-checkaction=context` turns contract failures into readable messages. `@safe` catches most memory errors at compile time. `dub test` with bounds checks on. `pragma(msg, ...)` and `static assert` for compile-time inspection; `writeln` for runtime. `-profile=gc` shows allocation hot spots.

## Review checklist
1. `@safe` by default; every `@system` block justified in a comment.
2. Bounds checks on in tests, and `@nogc` where latency matters.
3. Slices duplicated before mutation crosses a boundary.
4. `scope(exit)`/`scope(failure)` used instead of manual cleanup.
5. Contracts (`in`/`out`/`invariant`) on public functions.
6. `dub test` green; no compiler deprecations.
