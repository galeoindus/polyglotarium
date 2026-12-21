# Crystal

## Snapshot
Ruby-like syntax, statically typed with full type inference, compiled to native, GC'd (Boehm), no nil surprises (union types, `Nil` explicit), macros for compile-time code. Fast to read, fast to run, small ecosystem.

## Commands
```bash
crystal run src/main.cr
crystal build --release src/main.cr
crystal spec
crystal tool format
crystal docs
crystal build --release --no-debug src/main.cr
ameba                      # lint
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Calling a method on a `Nil` union | compile error (`undefined method for Nil`) | `if x`, `x.try`, `x || default` |
| `not_nil!` on a possibly-nil | runtime `NilAssertionError` | handle the nil case properly |
| Type inference with an empty literal | `Array(NoReturn)` | annotate: `[] of Int32` |
| `rescue` swallowing | silent failure | log and re-raise |
| String mutation assumption | strings are mutable here, but sharing surprises | `dup` before mutating shared data |
| Block capturing a mutated variable | unexpected value | capture a local copy |
| Float money | rounding | integer minor units / `BigDecimal` |
| Unbounded `spawn` | fiber explosion | `Channel` with a bounded worker pool |
| `select` on a closed channel | `Channel::ClosedError` | check `closed?` |
| Macro overuse | unreadable errors | prefer generics/methods |

## Debugging
`crystal run` with `pp x`/`p x` (compile-time-ish pretty print) and `puts`. `crystal build --debug` then `gdb`/`lldb`. Stack traces from a `raise` include the file and line. `crystal tool hierarchy` for type structure. Because types are inferred, the error message often names a union — read the whole union before guessing.

## Error decoder
`undefined method 'x' for Nil` → a nil union. `NilAssertionError` → a `not_nil!`. `can't infer the type of instance variable` → annotate it. `Error: undefined constant` → a missing require. Full table: `../core/error-message-decoder.md`.

## Performance
`--release` before measuring. Wins: avoid allocations in hot loops, `String::Builder` for concatenation, `Slice`/`StaticArray` for numeric work, bounded channels, `@[AlwaysInline]` only when measured, and prefer value types (`struct`) for small hot data.

## Review checklist
1. Every `not_nil!` justified; unions handled.
2. Empty collections annotated with an element type.
3. `rescue` logs and re-raises or handles.
4. Fibers bounded by a pool.
5. Money as integers; time in UTC with explicit zones.
6. `crystal tool format` and `ameba` clean.
7. `crystal spec` covers the nil and empty paths.
8. Release build tested, not just the dev build.
