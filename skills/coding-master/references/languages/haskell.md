# Haskell

## Snapshot
Purely functional, lazy by default, statically typed with type classes, no mutable state without an explicit monad (`IO`, `ST`, `State`). GHC's type checker is the main defect filter. Laziness is a feature and a leak source.

## Commands
```bash
cabal build / cabal test / cabal repl
stack build / stack test / stack ghci
ghc -Wall -Wcompat -Werror Main.hs
hlint .
ormolu --mode inplace $(find . -name '*.hs')
cabal check
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Space leak from lazy accumulation | memory climbs, then OOM | strict fields (`!`), `foldl'`, `BangPatterns` |
| `head`/`fromJust`/`!!` on empty | runtime exception | pattern match, `Maybe`, `safe` variants |
| `String` in a hot path | very slow (linked list of Char) | `Text` (`Data.Text`) |
| `length` on a huge list | O(n) traversal you did not expect | avoid, or use a strict structure |
| `read` on user input | exception | `readMaybe` |
| `error`/`undefined` in a library | crash | return `Either`/`Maybe` |
| `unsafePerformIO` | broken referential transparency | redesign |
| Missing `INLINE`/fusion for a hot loop | slow | check with `-ddump-simpl`; use `foldr`/list fusion |
| Partial pattern match | `Non-exhaustive patterns` at runtime | `-Wincomplete-patterns` (on with `-Wall`) |
| Deriving without `Eq`/`Ord` where needed | compile error | add deriving clauses |
| `Int` overflow | silent wrap | `Integer` for big numbers, or check bounds |

## Debugging
`ghci` with `:break`, `:step`, `:trace` for a real debugger; `Debug.Trace.trace` for quick instrumentation (and remove it after). `-Wall` catches most mistakes at compile time. For space leaks, `+RTS -s` shows allocation and residency; `hp2ps`/eventlog for a heap profile. `-fno-code` for a fast type check without building.

## Error decoder
`Non-exhaustive patterns in function f` → add the missing case. `Couldn't match type` → read the "Expected/Actual" pair; the error is usually at the boundary of a function you wrote. `No instance for (Show X)` → add `deriving Show`. `Ambiguous type variable` → annotate. `Prelude.head: empty list` → the `head` you left in. Full table: `../core/error-message-decoder.md`.

## Performance
`-O2`, then `+RTS -s` and a heap profile. Wins: `Text` over `String`, strict folds, strict record fields, `Data.Map`/`Data.HashMap` with the right strictness, avoid repeated `length`, `ByteString` for binary IO, `vector` for numeric arrays, and check for thunk accumulation before micro-tuning.

## Review checklist
1. No partial functions (`head`, `fromJust`, `!!`, `read`) on data that can be empty or malformed.
2. Strictness where accumulation happens (`foldl'`, bang patterns, strict fields).
3. `Text`/`ByteString` at the IO boundary, `String` only for small literals.
4. Exhaustive patterns, `-Wall -Werror` clean.
5. No `unsafePerformIO`/`error` in library code.
6. Total functions: every input shape returns a value.
7. `hlint` clean; `ormolu` formatted.
8. Property tests (QuickCheck/Hedgehog) for the core invariants.
