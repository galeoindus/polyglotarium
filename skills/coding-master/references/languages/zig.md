# Zig

## Snapshot
Systems language: manual memory with explicit allocators, no hidden control flow, no exceptions (error unions), comptime instead of macros/templates, C ABI interop as a first-class feature. `zig build` replaces make/CMake. Deliberately small: what you read is what runs.

## Commands
```bash
zig build
zig build test
zig build run -- args
zig build-exe main.zig -O ReleaseSafe
zig fmt .
zig test src/main.zig
zig build -Doptimize=Debug
zig cc file.c -o out          # a drop-in C compiler
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Forgetting `defer` for a resource | leak | `defer allocator.free(x);` immediately after acquiring |
| Ignoring an error union | compile error (`error is ignored`) | `try`, `catch`, or `if (x) |v| ... else |e| ...` |
| Use after free | UB, often silent in ReleaseFast | Debug/ReleaseSafe builds in tests |
| Slicing past the end | panic in safe modes, UB in fast | `std.math` bounds helpers, tests in safe mode |
| Allocator mismatch (free with another allocator) | corruption | pass the same allocator through |
| Integer overflow | panic in safe modes, wrap in fast | `+%` for explicit wrapping, or widen the type |
| Unreachable hit | panic | `unreachable` is a promise; only use when proven |
| Comptime recursion blowup | compile error/hang | bound the comptime work |
| C string vs Zig slice confusion | garbage or overrun | `std.mem.span`, `[:0]const u8` explicitly |
| `@ptrCast` without alignment | UB | `@alignCast` and check the type |

## Debugging
`zig build test` in `Debug`/`ReleaseSafe` — safe modes catch most memory and overflow errors with a stack trace and a panic message naming the file and line. `gdb`/`lldb` work on the binary; build with `-Doptimize=Debug` for symbols. `std.debug.print` for instrumentation (goes to stderr). A crash with a clear panic message is the normal debugging experience; a silent wrong value means you are in `ReleaseFast` and should reproduce in `ReleaseSafe`.

## Error decoder
`error: expected type 'X', found 'Y'` → a type mismatch; the note names the coercion that failed. `error is ignored` → an error union was discarded. `panic: integer overflow` → overflow in a safe build. `panic: attempt to use null value` → an optional unwrapped unsafely. `unable to resolve comptime value` → a comptime expression depends on runtime data. Full table: `../core/error-message-decoder.md`.

## Performance
ReleaseFast/ReleaseSmall for the benchmark, ReleaseSafe for correctness. Wins: arena allocators for batch work, avoid per-item allocation, `std.MultiArrayList`/`ArrayListUnmanaged` for tight control, `@Vector` for SIMD, `inline` deliberately, and check `@sizeOf` on hot structs for cache layout.

## Review checklist
1. Every allocation has a matching `defer free` with the same allocator.
2. Every error union handled (`try`/`catch`), never discarded.
3. Tests run in `ReleaseSafe` as well as `Debug`.
4. No `unreachable` without a proof in a comment.
5. Slices bounds-checked at the boundary; no unchecked indexing of external data.
6. Explicit wrapping operators where overflow is intended.
7. `zig fmt` clean; build.zig has a `test` step.
8. C interop strings converted explicitly (`std.mem.span`).
