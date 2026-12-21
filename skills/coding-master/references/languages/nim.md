# Nim

## Snapshot
Statically typed, compiled to C/C++/JS, Python-like syntax, GC by default with `--mm:arc`/`orc` alternatives, macros and templates for metaprogramming, `Result`-style error handling via exceptions by default. Small binaries, good C interop.

## Commands
```bash
nim c -r main.nim
nim c -d:release --opt:speed main.nim
nimble install / nimble test
nim check main.nim          # type check only
nimpretty main.nim
nim c --mm:arc -d:useMalloc main.nim
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Nil deref on a `ref object` | crash or `NilAccessDefect` | check for nil, or use a value `object` |
| Exception escaping a `{.raises: [].}` proc | compile error | declare the raises set honestly |
| `result` shadowing in a proc | wrong return value | `result` is implicit; assign deliberately |
| String vs cstring at the C boundary | garbage | `cstring(s)`, keep the lifetime |
| `seq` index out of range | `IndexDefect` | `len` checks, `for` iteration |
| Integer overflow | wraps silently in release | `--overflowChecks:on` in debug, or `+%` deliberately |
| Case/underscore insensitivity surprise | two names collide | Nim is style-insensitive: `fooBar` == `foo_bar` |
| Effect system surprises (`{.raises.}`) | compile errors in generic code | propagate the raises set, or use `catch` |
| Uninitialised `var` | default zero value mistaken for real data | explicit init, `Option[T]` |
| GC pause in a realtime path | latency spikes | `--mm:arc`, arenas, avoid allocations |

## Debugging
`nim c --debugger:native -r` then `gdb ./main`. `echo`/`debugEcho` for instrumentation (removed in release builds with `-d:release` — use `echo` if you need it there). `nim check` for type errors without building. Defects (`IndexDefect`, `OverflowDefect`, `NilAccessDefect`) print the file and line — enable them (`--debugger:native`, default in debug builds).

## Error decoder
`type mismatch: got <X> but expected 'Y'` → a real type error; the note usually names the proc candidates. `Error: expression 'x' has no type` → an uninitialised or misspelled symbol. `SIGSEGV` → usually a nil `ref` or a bad C interop pointer. `cannot prove that 'x' is not nil` → an explicit nil check is needed. Full table: `../core/error-message-decoder.md`.

## Performance
`-d:release --opt:speed` first (never benchmark a debug build). Wins: `seq` over linked structures, avoid `string` concatenation in loops, `--mm:arc` to cut GC pauses, `openArray` parameters to avoid copies, `static`/comptime work moved out of runtime, and check `sizeof` for hot object layouts.

## Review checklist
1. Every `ref object` deref guarded; `Option`/nil checks at boundaries.
2. `raises` sets honest; no swallowed exceptions.
3. Overflow checks on in tests; wrapping only where intended.
4. No reliance on style-insensitive names colliding.
5. `string` at the boundary converted to `cstring` with a valid lifetime.
6. `nim check` clean; `nimpretty` applied.
7. Tests via `nimble test`, including the failure branches.
8. Release build exercised, not just the debug build.
