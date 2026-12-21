# Odin

## Snapshot
Statically typed systems language: explicit memory (allocators passed as values), no hidden allocations, `defer` for cleanup, slices and maps in the core, `when` for compile-time branching, C interop by design. Deliberately small — no traits, no operator overloading, no exceptions.

## Commands
```bash
odin build . -out:app
odin run . -- args
odin test .
odin check .            # type check only
odin fmt .
odin doc .
```

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Allocator not passed | uses the default (temporary) allocator by accident | thread the allocator explicitly through every proc |
| `defer` in a loop | cleanup delayed to proc end | scope the loop body in its own proc/block |
| Slice out of bounds | panic in debug, UB in release | `-debug` builds in tests, explicit length checks |
| Integer size assumptions | wrong on another arch | use `i32`/`i64` explicitly |
| Uninitialised struct | zero value mistaken for real data | initialise deliberately, use `ok_or`-style returns |
| Memory not freed | growth | one owner per allocation, `defer free` with the same allocator |
| Map key type mismatch | wrong lookup | match the key type exactly |

## Debugging
`odin build . -debug` enables bounds and overflow checks — reproduce there first. `gdb`/`lldb` work; `-sanitize:address` catches memory errors. `fmt.println`/`eprintln` for values. Odin has no exceptions, so a failure is either a returned error or a panic with a message that names the file and line.

## Review checklist
1. Every proc that allocates takes an allocator and documents the ownership of the result.
2. `defer free` with the same allocator that allocated.
3. Bounds and overflow checks on in test builds.
4. Explicit integer widths for anything on the wire or on disk.
5. No `defer` inside loops without a scoped block.
