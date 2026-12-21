# Haskell

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Pure, lazy, functional; Hindley-Milner inference plus type classes, GADTs, type families, higher-kinded types; effects tracked in the type (`IO`, `ST`, `State`) |
| Runtime or VM | No VM: GHC compiles to native code (NCG or LLVM); GHC RTS with generational copying GC and green threads |
| Package and build tool | cabal-install 3.16+ against Hackage, or Stack against Stackage LTS snapshots; `cabal.project` / `stack.yaml` |
| Test runner | `tasty` or `hspec` (with HUnit) driven by `cabal test`; QuickCheck and Hedgehog for properties |
| Linter | HLint; the real linter is GHC's own `-Wall -Wcompat -Wincomplete-uni-patterns` |
| Formatter | `ormolu` or `fourmolu`; `stylish-haskell` for import lists only |
| Debugger | GHCi's bytecode debugger (`:break`, `:step`, `:trace`); `ghc-debug` for live heap inspection; `Debug.Trace` for printf-style |
| Profiler | GHC RTS: `+RTS -s` for allocation, `-hT` heap profile, `-p` cost centres, `-l` eventlog piped to `eventlog2html` |

## Snapshot

Haskell is a lazy, pure, statically typed language: every expression is evaluated only when its value is demanded, and side effects exist only inside a type that says so (`IO`, `ST`, `STM`). The type system is the primary defect filter — type classes give ad-hoc polymorphism, algebraic data types plus exhaustive pattern matching make illegal states hard to write, and extensions (`GADTs`, `DataKinds`, `TypeFamilies`, `LinearTypes`) let the checker carry real invariants. Memory is managed by the GHC RTS: a generational copying collector over a per-capability allocation area, with green threads multiplexed onto OS threads when you compile with `-threaded`. Concurrency comes in three layers — `MVar`/`IORef` for simple sharing, STM (`TVar`, `atomically`, `retry`) for composable shared state, and `async`/`mapConcurrently` for fork-join parallelism, all of which only use multiple cores with `-threaded -with-rtsopts=-N`. You build with cabal or Stack, and a default build uses `-O1`, which compiles quickly and runs at perhaps half the speed of `-O2`, so the edit-compile loop is seconds and the CI build is minutes. It is used today for compilers and language tooling (GHC itself, ShellCheck, Pandoc), financial and trading systems, and anti-abuse or rules engines where a total function over a precise type beats a fast loop.

## Project structure

```
myproj/
  myproj.cabal              manifest: library/executable/test-suite stanzas, build-depends, ghc-options
  cabal.project             workspace root: packages:, index-state, constraints, shared flags
  cabal.project.freeze      exact versions from `cabal freeze`; commit it for apps
  app/Main.hs               executable entry: module Main where, main :: IO ()
  src/MyProj.hs             library root; re-exports the public API
  src/MyProj/Core.hs        real logic; must be listed in exposed-modules or other-modules
  src/MyProj/Internal.hs    implementation detail: other-modules only, never exposed
  test/Spec.hs              test-suite entry: hspec-discover or tasty-discover; one line
  test/MyProj/CoreSpec.hs   the actual tests, mirroring the src/ tree
  bench/Bench.hs            criterion benchmarks, `benchmark` stanza
  CHANGELOG.md              required by `cabal check` before a Hackage upload
  .hlint.yaml               HLint hints, including the ones you deliberately ignore
  Setup.hs                  only for build-type: Custom, which runs code at build time
```

Stack replaces `cabal.project` with `stack.yaml` (`resolver: lts-…`) and usually `package.yaml` (hpack), which generates the `.cabal` file — never edit both. The three placement mistakes that cost the most time: putting logic in `app/Main.hs`, where no test can reach it; adding a new module under `src/` and forgetting it in `exposed-modules` (or `other-modules` for internal ones), which fails as "hidden module" at the import site; and putting test-only modules in the library so they ship to users.

## Toolchain

```bash
# toolchain
ghcup install ghc 9.14.2 && ghcup install cabal latest && ghcup set ghc 9.14.2
cabal update

# create a project
cabal init                 # interactive: library + executable + test-suite
stack new myproj           # alternative: stack.yaml + package.yaml + app/ + src/ + test/

# dependencies: edit build-depends in myproj.cabal, then
cabal build --only-dependencies
cabal gen-bounds           # suggest version ranges for build-depends

# build, run, test
cabal build
cabal build -w ghc-9.14.2               # pick the compiler for this build
cabal build --enable-optimization=2
cabal list-bin myproj                   # absolute path of the built executable
cabal run myproj -- --flag value
cabal repl                 # GHCi with the library loaded
cabal repl myproj:test:spec
cabal test
cabal test --test-show-details=direct
cabal bench
cabal outdated                          # deps with newer versions available
cabal clean
```

```bash
# quality gates
cabal build --ghc-options="-Wall -Wcompat -Wincomplete-uni-patterns -Werror"
hlint src app test
ormolu --mode inplace $(git ls-files '*.hs')
ormolu --mode check $(git ls-files '*.hs')
ghc -fno-code -isrc -Wall src/MyProj/Core.hs    # typecheck only, no codegen: fastest loop

# package
cabal sdist && cabal check                      # Hackage-ready tarball, linted
cabal haddock --haddock-hoogle

# profile
cabal build --enable-profiling
cabal run myproj -- +RTS -p -s                  # myproj.prof + RTS stats
cabal run myproj -- +RTS -hT -l -RTS            # heap by type + eventlog
```

Stack equivalents: `stack build`, `stack build --profile`, `stack test`, `stack ghci`, `stack exec myproj`, `stack bench`, `stack build --file-watch`.

## Idioms that matter

- Put `-Wall -Wcompat -Wincomplete-uni-patterns -Werror` in the `.cabal` stanza, not in your shell history. GHC 9.14 also folds `-Wincomplete-record-selectors` into `-Wall`, so partial record access now fails at compile time instead of at 3 a.m.
- Parse, don't validate: convert untrusted input once into a type that cannot represent the invalid case (`newtype Email = Email Text` with a smart constructor), and every downstream partial function becomes unnecessary.
- `foldl'` from `Data.List`, never `foldl`. `foldl` builds a thunk chain the length of the input; `foldl'` forces the accumulator at each step.
- Mark accumulating fields strict: `data Acc = Acc { count :: !Int, total :: !Double }`. Laziness is right for data you may not use and wrong for data you are definitely building.
- `throwIO` for IO errors, `throw` only in pure code, and force the value inside the handler: `try (evaluate x)` catches a lazy exception, `try (return x)` does not — the thunk escapes `catch` and surfaces at whatever unrelated site first demands it.
- `bracket`/`finally` for every acquire-release pair, `mask` when you take two resources, `onException` for cleanup that must not swallow the original error.
- `Text` at the IO boundary, `ByteString` for bytes, `String` only for literals and `show` in diagnostics. Add `-XOverloadedStrings` so `Text` literals look like literals.
- `Data.Map.Strict` and `Data.HashMap.Strict` unless you deliberately want a thunk per key. The lazy variants are a common source of resident-set growth that no profiler labels as a leak.
- Build output with `Data.Text.Lazy.Builder` or `ByteString.Builder` and one final `toLazyText`/`toLazyByteString`, not with `<>` inside a loop.
- Separate expected failure from programmer error: `Either`/`ExceptT` for "the input was bad", exceptions for "the invariant broke". Mixing them makes every caller guess.
- STM (`TVar`, `atomically`, `retry`, `orElse`) for shared mutable state; `MVar` only for one-slot handoff; `mapConcurrently`/`race` from `async` for parallelism — all of it single-core until you compile with `-threaded -with-rtsopts=-N`.
- `deriving stock (Show, Eq, Ord)` plus `Hashable`/`NFData` where needed; keep instances in the module that defines the type. Orphan instances are a coherence bug waiting for a second package.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Thunk accumulation in an accumulator | RSS climbs linearly, `+RTS -s` shows huge allocation and max residency, then OOM | `foldl'`, bang patterns, `!` on record fields, `seq`/`evaluate` at the step |
| Partial functions (`head`, `fromJust`, `!!`, `read`, `last`, `maximum`) | `Prelude.head: empty list`, `Maybe.fromJust: Nothing` at runtime | pattern match, `maybe`/`either`, `readMaybe`, `Data.List.NonEmpty` |
| Lazy exception escapes the handler | `catch`/`try` "doesn't work"; the error appears far from the call | `throwIO`, `evaluate`, `force`/`deepseq` before returning from the handler |
| `String` in a hot path | 10-50x slower than `Text`, allocation dominated by cons cells | `Data.Text`/`Data.ByteString`, `-XOverloadedStrings`, builders |
| Missing strictness on a record field | a `Maybe`/list field holds a growing thunk; memory flat then spikes | `!` field, `Data.Map.Strict`, `deepseq` at the boundary |
| Non-exhaustive pattern (warning suppressed) | `Non-exhaustive patterns in function f` in production | keep `-Wincomplete-patterns` on, add the missing case or a `_ ->` that fails loudly |
| `Int` overflow | silent wraparound to a negative number | `Integer` for sizes and ids, or check the bound before multiplying |
| `length`/`!!` on a list in a loop | O(n) per step, invisible quadratic | keep the count alongside, use `Vector` for indexed access |
| `mapM`/`sequence` in `IO` building a list | retains every result, memory spike on large inputs | `mapM_`, `forM_`, `foldM` |
| Binary compiled without `-threaded` | `forkIO` and `async` never use more than one core | `ghc-options: -threaded -rtsopts -with-rtsopts=-N` |
| `T.pack`/`T.unpack` inside a loop | conversion cost dominates the profile | convert once at the boundary, keep one representation internally |
| `error`/`undefined` left as a placeholder | crash at an unrelated call site, often in a `let` | `Maybe`/`Either` in the signature, or a type-hole-driven build |
| `unsafePerformIO`/`unsafeInterleaveIO` | referential transparency broken; results depend on evaluation order | redesign; if unavoidable, hide it behind one audited module with a `NOINLINE` and a comment |
| Lazy `Data.Map` values | per-key thunks; memory grows with insert count, not value size | `Data.Map.Strict`, `insertWith'` |
| Orphan instance | two packages disagree about a type's behaviour; behaviour changes on import | move the instance to the type's module, or use a `newtype` |
| `-O0` in a shipped build | 5-20x slower than `-O2`, and no list fusion | `cabal build --enable-optimization=2` in CI release builds |
| `seq` used as if it forced deeply | the outer constructor is evaluated, the payload still leaks | `deepseq`/`force` with `NFData`, or `!` on nested fields |
| STM `retry` with no alternative | the transaction blocks forever, thread silently idle | add a timeout `TVar`, or `orElse` with a second branch |

## Debugging

Attach the debugger through GHCi: `cabal repl`, then `:break MyProj.Core.parse`, `:step`, `:list`, `:show bindings`, `:continue`. `:set -fbreak-on-exception` stops at the throw site instead of the catch site, which is how you find a lazy exception that a handler swallowed. For production, `ghc-debug` attaches to a running binary built with `-g` and lets you walk the heap.

What a trace tells you: GHC's default runtime exception carries only a message and the source span of the `error` call, no call stack. If you need one, put `HasCallStack` in the signature of every function on the path (or build with `-prof -fprof-auto`, where cost-centre stacks appear in the profile). A span pointing at a `let` binding or a record field with no call in it means the error was thrown lazily and forced there.

```bash
cabal repl                                   # then :break, :step, :trace, :show bindings
cabal run myproj -- +RTS -s                  # allocation, residency, GC % at exit
cabal run myproj -- +RTS -s -A32m            # bigger allocation area: fewer GCs
cabal run myproj -- +RTS -hT -RTS            # heap by type -> myproj.hp
cabal run myproj -- +RTS -hc -RTS            # heap by cost centre (needs -prof)
hp2ps -c myproj.hp && ps2pdf myproj.ps       # or read the .hp numbers directly
cabal run myproj -- +RTS -p -RTS             # cost centres, needs --enable-profiling
cabal run myproj -- +RTS -l -RTS             # eventlog for eventlog2html / threadscope
cabal build --ghc-options=-ddump-simpl       # is the loop actually unboxed and fused?
```

`+RTS -s` is worth reading field by field rather than glancing at: "bytes allocated in the heap" is total work done (it should be roughly linear in your input), "maximum residency" is what you actually held at the peak (a thunk leak shows here), and "GC time" as a percentage of "Total time" is the tax you paid — above roughly 30% with low productivity, fix allocation before touching the algorithm's constant factors.

The three tells. One: `+RTS -s` shows allocation per iteration roughly constant but max residency climbing across a long run — a thunk chain in an accumulator, not a cache. Two: GC time above about 30% of total with low productivity means the allocation area is too small or residency is too high; try `-A16m`/`-A64m` before rewriting code. Three: a crash whose span is a field access or a `let`, with no partial function on that line — a lazily-thrown `error`/`undefined` from earlier in the pipeline.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Couldn't match type 'X' with 'Y'` | Two types were unified that cannot be; the useful part is the "Expected/Actual" pair and the `Relevant bindings` list | Read bottom-up: the reported site is usually fine and the mistake is the argument that fed it |
| `No instance for (Show Foo) arising from a use of 'show'` | A missing `deriving` clause | add `deriving (Show)` (or `stock`), or don't `show` it |
| `Ambiguous type variable 'a0' … prevents the constraint … from being solved` | Nothing in scope pins the concrete type, typically after a `read` or an `mempty` | add a type annotation or `TypeApplications` (`read @Int`) |
| `Variable not in scope: foo` | Typo, missing import, or a module not in `build-depends` | import it, or add the package to the `.cabal` file |
| `Couldn't match expected type '[Char]' with actual type 'Text'` | `-XOverloadedStrings` is off, or you mixed `String` and `Text` | enable the extension per module, or `T.pack` once at the boundary |
| `parse error on input 'x'` | Layout problem: a `let`/`where`/`do` block is misaligned, or a missing `in`/`=` | re-align the block; check the previous line ends where you think |
| `Occurs check: cannot construct the infinite type` | A function is applied to itself somewhere, usually a self-referential definition missing an argument | add the missing parameter or the recursive call's argument |
| `Non-exhaustive patterns in function f` (runtime) | A pattern match has no arm for the value it got | add the arm; keep `-Wincomplete-patterns` on so this is a compile error |
| `Prelude.head: empty list` / `Maybe.fromJust: Nothing` | A partial function got the empty case | pattern match or use `maybe`/`either`; move the check to the parse boundary |
| `No instance for (Num [Char])` | A numeric literal is being used where a `String` is expected (usually a missing argument) | check the arity of the function you are calling |
| `Not in scope: type constructor or class 'Foo'` | Missing import of a type, or a missing language extension for a promoted constructor | import the type explicitly; check `-XDataKinds` |
| `Could not deduce (a ~ b)` / `Couldn't match kind 'Type' with 'Type -> Type'` | A type-level arity mistake, often a missing type argument to a class | apply the type argument or use a type synonym |
| `Duplicate instance declarations` | Two `instance` heads unify; usually a copy-paste across modules | delete one, or distinguish with a `newtype` |
| `The IO action 'main' is not defined in module 'Main'` | The executable stanza names a `main-is` file that has no `main` | add `main :: IO ()` or fix `main-is` in the `.cabal` file |

## Performance

The cost is almost never where the source says it is: it is in allocation (thunks, `String` cons cells, boxed tuples), in GC pressure caused by residency you did not intend, and in a data structure with the wrong asymptotics. Measure in this order: `+RTS -s` for the allocation rate and residency shape, `-hT` to see which type owns the heap, then `-p` cost centres to find the function, then `-l`/eventlog when you suspect parallelism rather than single-thread speed.

If `+RTS -s` shows residency flat and GC time low, the program is compute-bound and the profile (`-p` or `-hT`) is the right next step; if residency grows with input, stop optimising and find the retaining structure first, because no micro-optimisation survives an O(n) heap.

1. Fix the algorithm and the data structure first: `Map` to `HashMap` for `Text` keys, list to `Vector` for indexing, `foldl'` for accumulation. This is usually 10x and it costs nothing at runtime.
2. Replace `String` with `Text`/`ByteString` and use builders for output. Watch for `pack`/`unpack` inside the hot loop.
3. Add strictness exactly where you accumulate: bang patterns, `!` fields, `Data.Map.Strict`, `deepseq` at module boundaries.
4. Turn on `-O2` and check the simplifier did its job (`-ddump-simpl`); add `{-# INLINE #-}` only to tiny wrappers that the inliner refuses, and `{-# SPECIALISE #-}` for the concrete types you actually call with.
5. Unbox: `Data.Vector.Unboxed`/`primitive`, `Int`/`Word` instead of `Integer`, `Data.Array.Unboxed` for dense numeric work.
6. Tune the RTS: `-A` (allocation area), `-H` (suggested heap), `-N` (capabilities). This can be worth 20-30% with no code change.
7. Only then reach for the LLVM backend or a custom `ST`/`unsafePerformIO` kernel, and measure both sides.

The waste of time: turning on `-XStrict` project-wide, or hand-inserting `seq` and `{-# INLINE #-}` everywhere, before you have a profile. GHC's strictness analyser and inliner already do most of it, `StrictData` changes semantics in ways that hide real bugs, and `INLINE` on anything larger than a wrapper makes compilation slower and code bigger for no runtime gain.

## Security

- **Shell injection through `System.Process`.** `callCommand`/`shell` pass a string to `/bin/sh`. Use `proc "git" ["log", "--oneline", ref]` or `callProcess`, which take an argument list and never invoke a shell.
- **SQL injection through `postgresql-simple`'s `formatQuery`.** It splices values into SQL text and is documented as unsafe; `query conn "SELECT … WHERE id = $1" (Only uid)` is the parameterised path. Any `Query` built with `<>` is the same bug.
- **Deserialisation with `read`.** `read` on untrusted input is both a crash and a CPU/memory DoS (it happily builds a huge structure). Use `readMaybe` for trivial cases and a real schema (`aeson` with explicit `.:` fields) for anything from the network.
- **Silent field defaults in `FromJSON`.** `.:?` with `Maybe`/default turns a missing auth field into `Nothing` that later code treats as "allowed". Make security-relevant fields required and fail the parse.
- **`unsafePerformIO`, `unsafeCoerce`, `unsafeInterleaveIO` on data paths.** They let the optimiser reorder or duplicate the effect, so behaviour depends on evaluation order. Ban them outside a small, audited module.
- **Weak randomness.** `System.Random`'s `StdGen` is a fast statistical PRNG, not a CSPRNG; session tokens, password resets and nonces need `crypto-random` or `cryptonite`'s system RNG.
- **Path traversal.** `System.FilePath`'s join only concatenates with a separator; it does not reject `..`. `canonicalizePath` the result and verify it is still under the intended root before opening.
- **Compile-time code execution.** `TemplateHaskell`, `build-type: Custom` with a `Setup.hs`, and custom `Setup` hooks run arbitrary code during `cabal build`. Treat a new dependency that needs them as a supply-chain decision, and pin `index-state` in `cabal.project`.

## Review checklist

1. Every pattern match is exhaustive and no `-Werror` suppression was added to hide a warning in this diff.
2. No `head`, `fromJust`, `!!`, `read`, `last`, `maximum` on data that can be empty or came from outside.
3. Accumulators are strict (`foldl'`, bang patterns, `!` fields); no new lazy `Map` value that grows per key.
4. Exceptions use `throwIO` and are forced inside the handler; every acquire has a `bracket`/`finally`.
5. `Text`/`ByteString` at the boundary, no `pack`/`unpack` added inside a loop, builders for concatenated output.
6. New modules are listed in `exposed-modules` or `other-modules`; no logic added to `app/Main.hs`.
7. No `unsafePerformIO`, `error`, `undefined`, or `trace` left in library code.
8. `cabal build` with `-Wall -Werror` and `hlint` are clean; `ormolu --mode check` passes.
9. New public functions have type signatures and Haddock for anything non-obvious.
10. Property tests exist for the new invariant (QuickCheck/Hedgehog), not just example tests.
11. No new dependency without a version bound in `build-depends`; `cabal gen-bounds` agrees.
12. Concurrency added here is bounded (no unbounded `forkIO` per request) and the build has `-threaded -rtsopts`.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://www.haskell.org/documentation/](https://www.haskell.org/documentation/)
