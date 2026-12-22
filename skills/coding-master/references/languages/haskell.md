# Haskell

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Pure, lazy, functional; Hindley-Milner inference plus type classes, GADTs, type families, higher-kinded types; effects tracked in the type (`IO`, `ST`, `STM`) |
| Runtime or VM | No VM: GHC compiles to native code (NCG or LLVM) or bytecode for GHCi; GHC RTS with a generational copying GC and green threads |
| Package and build tool | cabal-install against Hackage (current user guide covers 3.18), or Stack against Stackage LTS snapshots; `cabal.project` or `stack.yaml` |
| Test runner | `tasty` or `hspec` (with HUnit) driven by `cabal test`; QuickCheck and Hedgehog for properties |
| Linter | HLint; the real linter is GHC's own `-Wall -Wcompat -Wincomplete-uni-patterns` |
| Formatter | `ormolu` or `fourmolu`; `stylish-haskell` for import lists only |
| Debugger | GHCi's bytecode debugger (`:break`, `:step`, `:trace`); `ghc-debug` for live heap inspection; `Debug.Trace` for printf-style |
| Profiler | GHC RTS: `+RTS -s` for allocation, `-hT` heap profile, `-p` cost centres, `-l` eventlog for `eventlog2html` |
| Release cadence | GHC: a major release roughly every six months with several patch releases per series (9.12.x is a current series, 9.12.5 ships `base-4.21` and Cabal 3.14); cabal-install follows its own line; Hackage is continuous |
| Where it is used | Compilers and language tooling (GHC itself, ShellCheck, Pandoc), financial and trading systems, rules and anti-abuse engines, static-analysis and verification work, cardano and other blockchain codebases |
| Concurrency model | Green threads plus `MVar`, `IORef` and STM (`TVar`, `atomically`, `retry`); `async` for fork-join; multi-core only with `-threaded -with-rtsopts=-N` |
| Versions worth pinning | GHC 9.12.x, cabal-install 3.18.x, `text` 2.x, `aeson` 2.x, `hspec` 2.x, plus an `index-state` in `cabal.project` |

## Snapshot

Haskell is a lazy, pure, statically typed language: every expression is evaluated only when its value is demanded, and side effects exist only inside a type that says so (`IO`, `ST`, `STM`). The type system is the primary defect filter — type classes give ad-hoc polymorphism, algebraic data types plus exhaustive pattern matching make illegal states hard to write, and extensions (`GADTs`, `DataKinds`, `TypeFamilies`, `LinearTypes`) let the checker carry real invariants.

Memory is managed by the GHC RTS: a generational copying collector over a per-capability allocation area, with green threads multiplexed onto OS threads when you compile with `-threaded`. Concurrency comes in three layers — `MVar`/`IORef` for simple sharing, STM (`TVar`, `atomically`, `retry`) for composable shared state, and `async`/`mapConcurrently` for fork-join parallelism, all of which use one core until you pass `-threaded -with-rtsopts=-N`.

You build with cabal or Stack. A default build uses `-O1`, which compiles quickly and runs at perhaps half the speed of `-O2`, so the edit-compile loop is seconds and the CI build is minutes; release builds should say `--enable-optimization=2` explicitly rather than inherit a default.

The mental model that matters most in review is that Haskell's cost is *allocation*, not statements. A function that looks like a loop can allocate a thunk chain the length of its input, and a program that looks constant-space can hold a 2 GB residency because one field was lazy. `+RTS -s` is what tells you which.

## Language tour

Values, types, and the three constructs everything else is built from:

```haskell
data Shape
  = Circle Double
  | Rect Double Double
  | Triangle Double Double Double
  deriving stock (Show, Eq)

area :: Shape -> Double
area s = case s of
  Circle r        -> pi * r * r
  Rect w h        -> w * h
  Triangle a b c  -> let p = (a + b + c) / 2
                     in sqrt (p * (p - a) * (p - b) * (p - c))
```

`data` declares a sum of products; `case` matches; `let ... in` introduces a binding; `deriving stock` asks for the standard instances. A record is the same thing with field names:

```haskell
data Entry = Entry
  { entryName   :: !Text     -- ! is strictness: force this field when the Entry is built
  , entryAmount :: !Int      -- paise, so money never touches Double
  } deriving stock (Show, Eq)
```

A complete program that reads a CSV of `name,amount` lines and sums the amounts:

```haskell
{-# LANGUAGE OverloadedStrings #-}

module Main (main) where

import qualified Data.Text as T
import qualified Data.Text.IO as TIO
import Data.List (foldl')
import System.Environment (getArgs)

data Entry = Entry
  { entryName   :: !T.Text
  , entryAmount :: !Int
  } deriving stock (Show, Eq)

parseLine :: T.Text -> Either T.Text Entry
parseLine line =
  case T.splitOn "," (T.strip line) of
    [name, rawAmount] ->
      case reads (T.unpack rawAmount) of
        [(n, rest)] | T.null (T.strip (T.pack rest)) -> Right (Entry name n)
        _ -> Left ("bad amount: " <> rawAmount)
    _ -> Left ("expected 2 fields: " <> line)

total :: [Entry] -> Int
total = foldl' (\acc e -> acc + entryAmount e) 0

main :: IO ()
main = do
  args <- getArgs
  case args of
    [path] -> do
      contents <- TIO.readFile path
      let results = map parseLine (T.lines contents)
      case [e | Left e <- results] of
        []   -> print (total [x | Right x <- results])
        errs -> mapM_ (TIO.hPutStrLn stderr . ("error: " <>)) errs
    _ -> TIO.hPutStrLn stderr "usage: tally <file.csv>"
```

Everything worth noticing is in those forty lines: `Either` for expected failure and `IO` for the effect; a list comprehension used as a filter; `foldl'` rather than `foldl`; strict record fields; `OverloadedStrings` so `T.Text` literals look like literals; and `reads` instead of `read` so a parse failure is a value rather than a crash.

The rest of the surface you meet daily:

- **Type signatures are documentation the compiler checks.** `foo :: Int -> Int -> Int` is curried; partial application is normal, and `map (add 1)` is free.
- **`Maybe` and `Either` are the error channel**, exceptions are for programmer error and async cancellation. `throwIO` in `IO`, `throw` in pure code (lazy, therefore dangerous).
- **`newtype` is zero-cost**, `data` is a box. `newtype UserId = UserId Int` disappears at runtime and is how you stop mixing ids with counts.
- **`deriving` does the boring work**: `stock` for the compiler's own, `newtype` to inherit from the representation, `anyclass` for an empty instance with defaults, `via` for an explicit carrier type.

## Laziness in practice

Laziness is the feature that pays for itself on data you may not use and costs you everything on data you are definitely building. The distinction is mechanical:

```haskell
-- leaks: foldl builds ((0+1)+2)+3... as a thunk chain, then forces it at the end
badTotal :: [Int] -> Int
badTotal = foldl (+) 0

-- constant space: the accumulator is forced at every step
goodTotal :: [Int] -> Int
goodTotal = foldl' (+) 0
```

The same bug in a record, where it is harder to see:

```haskell
-- before: `count` and `total` accumulate thunks; residency grows with the input
data Acc = Acc { count :: Int, total :: Double }

step :: Acc -> Double -> Acc
step a x = Acc { count = count a + 1, total = total a + x }

-- after: force both fields at construction
data Acc = Acc { count :: !Int, total :: !Double }
```

Laziness also buys real things, and a rewrite that kills it is a regression: `take 5 (sort xs)` on a huge list is cheap because `sort` is lazy in its result spine, and `zip` of an infinite list with a finite one terminates. The rule of thumb is *lazy in the spine, strict in the accumulator*.

`seq` forces to weak head normal form — the outer constructor — and no further. `deepseq`/`force` (with an `NFData` instance) force the whole structure. That distinction is why `try (evaluate x)` catches a lazy exception and `try (return x)` does not: the thunk escapes `catch` and surfaces at whatever unrelated site first demands it.

Lazy IO is the other trap. `readFile` returns a `String`/`Text` whose contents are read on demand, so the handle stays open until the contents are consumed, and a `withFile` around it closes the handle before the lazy value is forced. Either read strictly (`Data.Text.IO.readFile` into a value you force, `BS.readFile`) or use a streaming library (`conduit`, `pipes`, `streamly`) that makes the resource lifetime explicit.

## Type-class ergonomics

A type class is a dictionary passed implicitly. Everything else follows: instances are global, so two packages defining an instance for the same pair of types is a coherence bug (an *orphan*); a class with one instance is a record with extra ceremony; and a class whose methods have no laws is an interface nobody can reason about.

```haskell
{-# LANGUAGE DerivingStrategies #-}
{-# LANGUAGE DerivingVia #-}
{-# LANGUAGE GeneralizedNewtypeDeriving #-}
{-# LANGUAGE OverloadedStrings #-}

import Data.Monoid (Sum (..))
import qualified Data.Text as T

newtype Email = Email T.Text
  deriving stock (Show, Eq)

-- the smart constructor is the only door in; nothing downstream re-validates
mkEmail :: T.Text -> Either T.Text Email
mkEmail t
  | "@" `T.isInfixOf` t = Right (Email (T.toLower t))
  | otherwise           = Left ("not an email: " <> t)

newtype Cents = Cents Int
  deriving stock (Show, Eq)
  deriving newtype (Num, Ord)
  deriving (Semigroup, Monoid) via (Sum Int)   -- sums, because Sum says so
```

What that buys: `Cents` cannot be added to an `Int`, the `Monoid` instance is `Sum`'s behaviour borrowed rather than reimplemented, and `Email` can only be produced by `mkEmail`. In a codebase of any size those three lines remove more bugs than any amount of testing.

Rules that keep classes honest:

- Write the laws down in a comment next to the class, and state the minimum definition with `{-# MINIMAL #-}` so a partial instance is a compile error rather than a runtime `undefined`.
- Do not write a class for one instance. Write a record of functions, or take the function as an argument.
- Keep instances in the module that defines the type or the class, never in a third module. Orphans change behaviour when an unrelated import is added.
- Use `TypeApplications` (`read @Int`) to pin an ambiguous type variable at the call site instead of writing an annotation three lines away.
- For effects, pick one style and stay in it: `ReaderT Env IO` for small programs, `mtl` if you like constraint-style signatures, `effectful` if you have many effects. Mixing two is how a `MonadState` constraint ends up threaded through forty signatures.

The `ReaderT`-over-`IO` pattern, which is what most production Haskell converges on:

```haskell
data Env = Env
  { envStore :: Store
  , envLog   :: String -> IO ()
  }

data Store = Store
  { storeGet :: Key -> IO (Maybe Value)
  , storePut :: Key -> Value -> IO ()
  }

newtype App a = App { runApp :: ReaderT Env IO a }
  deriving newtype (Functor, Applicative, Monad, MonadIO, MonadReader Env)
```

## Records and deriving in practice

A record is a product type with named selectors, and those selectors are ordinary functions in the module's namespace. That single fact explains every record annoyance: two records with a `name` field cannot both be imported unqualified, a record update copies the whole value, and `Show` prints whatever the derived instance prints.

The workarounds, in the order they arrived:

| Problem | Tool | Available since |
|---|---|---|
| Selector name clashes | `DuplicateRecordFields`, qualify at use sites | GHC 8.0 |
| `person.name` syntax | `OverloadedRecordDot` | GHC 9.2 |
| One field, generically | `HasField`, `generic-lens`, `optics` | GHC 8.2+ |
| Nested update | explicit nested update, or a lens | always |
| Updating through a dot | `OverloadedRecordUpdate` — experimental; check the current release | not ready for general code |

```haskell
{-# LANGUAGE DuplicateRecordFields #-}
{-# LANGUAGE OverloadedRecordDot #-}
{-# LANGUAGE OverloadedStrings #-}

data Customer = Customer
  { customerId   :: !Int
  , customerName :: !Text
  } deriving stock (Show, Eq)

data Product = Product
  { productId   :: !Int
  , productName :: !Text
  } deriving stock (Show, Eq)

greet :: Customer -> Text
greet c = "hello " <> c.customerName      -- no selector in scope, and none needed
```

`c.customerName` desugars to `getField @"customerName" c`, so it works with `DuplicateRecordFields` and with any `HasField` instance — including one you write for a type that is not a record at all.

The nested update that people reach for `RecordWildCards` to avoid is worth seeing written out, because it is one line and unambiguous:

```haskell
bumpSeats :: Booking -> Booking
bumpSeats b = b { seats = (seats b) { count = count (seats b) + 1 } }
```

`RecordWildCards` would let you write `b { .. }` and pull every field into scope; it also silently keeps a stale local binding when a field is added, which is why `-Wall` warns and why some shops ban it outright.

**JSON is where records meet the world**, and the trap there is a one-word extension. With `DeriveAnyClass` in scope, `deriving (FromJSON)` produces an *empty* instance that falls back to aeson's generic default: field names come from the selectors, and any `Options` you intended are ignored. GHC warns (`-Wderiving-defaults`) only when `DeriveAnyClass` and `DeriveGeneric` are both on. The two forms that do what you mean:

```haskell
{-# LANGUAGE DeriveGeneric #-}
{-# LANGUAGE OverloadedStrings #-}

import Data.Aeson
import GHC.Generics (Generic)

data Entry = Entry
  { entryName   :: !Text
  , entryAmount :: !Int
  } deriving stock (Show, Eq, Generic)

-- explicit, with the wire format spelled out: a field rename becomes a diff
instance FromJSON Entry where
  parseJSON = withObject "Entry" $ \o ->
    Entry <$> o .: "name"
          <*> o .: "amount"

instance ToJSON Entry where
  toJSON e = object
    [ "name"   .= entryName e
    , "amount" .= entryAmount e
    ]
```

Write the instance by hand for anything that crosses a boundary you do not own. Generic derivation is right for internal round-trips and wrong for an API where a field rename is a breaking change you cannot see in the diff.

Two more habits worth adopting early. Make every field strict unless there is a reason not to (`!Text`, `!Int`), so a decoded record cannot hold a thunk that explodes later inside an unrelated request. And derive `Eq` on records you compare in tests — comparing two `Double` fields for exact equality is a test that fails on a different machine, and an `Eq` instance makes that visible instead of hiding it behind a `show`-string comparison.

## Extensions and language editions

GHC's extensions are the language's real specification: the report has been frozen since 2010 and everything since arrives as a `{-# LANGUAGE #-}` pragma. Two things follow. A module's pragma header is part of its interface, and "which extensions does this project use" has a correct answer — a *language edition*.

`GHC2021` (GHC 9.2 onward) bundles roughly sixty extensions that were uncontroversial by then: `BangPatterns`, `DeriveGeneric`, `DeriveFunctor`, `DeriveTraversable`, `DeriveFoldable`, `ExplicitForAll`, `FlexibleContexts`, `FlexibleInstances`, `GADTSyntax`, `GeneralizedNewtypeDeriving`, `ImportQualifiedPost`, `InstanceSigs`, `KindSignatures`, `MultiParamTypeClasses`, `NamedFieldPuns`, `NumericUnderscores`, `RankNTypes`, `ScopedTypeVariables`, `StandaloneDeriving`, `StandaloneKindSignatures`, `TupleSections`, `TypeApplications`, `TypeOperators` and the rest. `GHC2024` extends that set — `DataKinds`, `DerivingStrategies`, `GADTs`, `LambdaCase`, `TypeFamilies` among them; read the editions appendix of the GHC User's Guide for the exact list rather than a blog post, because the difference is exactly what makes a module compile on one machine and not another.

Set the edition once, in the manifest:

```text
library
  default-language: GHC2021
```

and add per-module pragmas only for what the edition does not include:

```haskell
{-# LANGUAGE DerivingVia #-}
{-# LANGUAGE OverloadedStrings #-}
{-# LANGUAGE TypeApplications #-}
```

Sort the pragmas (ormolu and fourmolu do it for you) so a header diff is reviewable, and never write a pragma for an extension the edition already gives you — a redundant pragma hides which ones are load-bearing.

Extensions worth adding deliberately, and what each costs:

| Extension | Buys | Costs |
|---|---|---|
| `DataKinds`, `TypeFamilies` | types that encode invariants; type-level routing in `servant` | error messages that run to pages |
| `GADTs` | constructors with refined result types; interpreters that cannot be partial | weaker inference; annotations creep in |
| `DerivingVia` | one `newtype` reusing another type's instance behaviour | a reader has to know the carrier type |
| `LinearTypes` | compiler-checked "used exactly once" for resources | infects signatures; thin ecosystem support |
| `TemplateHaskell` | generated instances, `lens` derivation | recompilation cascades; awkward cross-compilation |
| `OverloadedStrings` | `Text`/`ByteString` literals that look like literals | ambiguous literals wherever no type pins them |

The extensions that should need a review comment: `UndecidableInstances` (you have told the compiler to stop checking that instance resolution terminates), `IncoherentInstances` (instance choice becomes arbitrary), `OverlappingInstances` (deprecated — use per-instance `OVERLAPPING`/`OVERLAPPABLE` pragmas so the choice stays local), `UnsafeCoerce` (a cast with no check), `-XStrict` project-wide (changes evaluation semantics and hides the laziness bugs you wanted to find), and `ImpredicativeTypes` (inference becomes unpredictable).

Warnings are the same decision viewed from the other side. `-Wall` is the floor; add `-Wcompat`, `-Wincomplete-uni-patterns`, `-Wincomplete-record-updates`, `-Wredundant-constraints`, `-Wmissing-export-lists`, `-Wmissing-deriving-strategies`, `-Wunused-type-patterns`. Turn on `-Werror` in CI only, and give every `-Wno-...` in a header a comment naming the bug it suppresses — an unexplained `-Wno` is the most common way a codebase quietly loses its type safety.

## Project structure

```text
myproj/
  myproj.cabal              manifest: library/executable/test-suite stanzas, build-depends, ghc-options
  cabal.project             workspace root: packages:, index-state, constraints, shared flags
  cabal.project.freeze      exact versions from `cabal freeze`; commit it for applications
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

A manifest that encodes the warnings once, so nobody has to remember flags:

```text
cabal-version:      3.0
name:               tally
version:            0.1.0.0
synopsis:           Sum a CSV of amounts
build-type:         Simple

common warnings
  ghc-options: -Wall -Wcompat -Wincomplete-uni-patterns
               -Wincomplete-record-updates -Wredundant-constraints

library
  import:           warnings
  hs-source-dirs:   src
  exposed-modules:  Tally
  build-depends:    base >=4.18 && <5, text >=2.0 && <2.2
  default-language: GHC2021

executable tally
  import:           warnings
  hs-source-dirs:   app
  main-is:          Main.hs
  build-depends:    base, text, tally
  default-language: GHC2021
  ghc-options:      -threaded -rtsopts -with-rtsopts=-N

test-suite spec
  import:           warnings
  type:             exitcode-stdio-1.0
  hs-source-dirs:   test
  main-is:          Spec.hs
  build-depends:    base, text, tally, hspec >=2.11, QuickCheck >=2.14
  default-language: GHC2021
```

Stack replaces `cabal.project` with `stack.yaml` (`resolver: lts-…`) and usually `package.yaml` (hpack), which generates the `.cabal` file — never edit both. The three placement mistakes that cost the most time: logic in `app/Main.hs`, where no test can reach it; a new module under `src/` missing from `exposed-modules` (or `other-modules`), which fails as "hidden module" at the import site; and test-only modules in the library, so they ship to users.

## Toolchain

```bash
# toolchain
ghcup install ghc 9.12.5 && ghcup install cabal latest && ghcup set ghc 9.12.5
cabal update

# create a project
cabal init                 # interactive: library + executable + test-suite
stack new myproj           # alternative: stack.yaml + package.yaml + app/ + src/ + test/

# dependencies: edit build-depends in myproj.cabal, then
cabal build --only-dependencies
cabal gen-bounds           # suggest version ranges for build-depends

# build, run, test
cabal build
cabal build -w ghc-9.12.5                  # pick the compiler for this build
cabal build --enable-optimization=2
cabal list-bin tally                       # absolute path of the built executable
cabal run tally -- data.csv
cabal repl                                 # GHCi with the library loaded
cabal repl tally:test:spec
cabal test
cabal test --test-show-details=direct
cabal bench
cabal outdated                             # deps with newer versions available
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
cabal run tally -- +RTS -p -s                   # tally.prof + RTS stats
cabal run tally -- +RTS -hT -l -RTS             # heap by type + eventlog
```

Stack equivalents: `stack build`, `stack build --profile`, `stack test`, `stack ghci`, `stack exec tally`, `stack bench`, `stack build --file-watch`. `ghc -fno-code` is the single most useful command in this list: it type-checks a module tree in a fraction of a full build's time and gives you the same errors.

## Idioms that matter

- Put `-Wall -Wcompat -Wincomplete-uni-patterns -Werror` in the `.cabal` stanza, not in your shell history, and keep `-Wincomplete-record-updates` with it so a partial record update is a compile error rather than a runtime pattern-match failure.
- Parse, don't validate: convert untrusted input once into a type that cannot represent the invalid case (`newtype Email = Email Text` with a smart constructor), and every downstream partial function becomes unnecessary.
- `foldl'` from `Data.List`, never `foldl`. `foldl` builds a thunk chain the length of the input; `foldl'` forces the accumulator at each step.
- Mark accumulating fields strict: `data Acc = Acc { count :: !Int, total :: !Double }`. Laziness is right for data you may not use and wrong for data you are definitely building.
- `throwIO` for IO errors, `throw` only in pure code, and force the value inside the handler: `try (evaluate x)` catches a lazy exception, `try (return x)` does not.
- `bracket`/`finally` for every acquire-release pair, `mask` when you take two resources, `onException` for cleanup that must not swallow the original error.
- `Text` at the IO boundary, `ByteString` for bytes, `String` only for literals and `show` in diagnostics. Add `-XOverloadedStrings` so `Text` literals look like literals.
- `Data.Map.Strict` and `Data.HashMap.Strict` unless you deliberately want a thunk per key. The lazy variants are a common source of resident-set growth that no profiler labels as a leak.
- Build output with `Data.Text.Lazy.Builder` or `ByteString.Builder` and one final `toLazyText`/`toLazyByteString`, not with `<>` inside a loop.
- Separate expected failure from programmer error: `Either`/`ExceptT` for "the input was bad", exceptions for "the invariant broke". Mixing them makes every caller guess.
- STM (`TVar`, `atomically`, `retry`, `orElse`) for shared mutable state; `MVar` only for one-slot handoff; `mapConcurrently`/`race` from `async` for parallelism — all of it single-core until you compile with `-threaded -with-rtsopts=-N`.
- Give every top-level binding a signature: it checks your own intent, improves error messages, and `-Wmissing-signatures` enforces it.

## Common tasks, with code

**Reading a file safely, with the handle closed before you use the value:**

```haskell
import qualified Data.Text as T
import qualified Data.Text.IO as TIO

loadLines :: FilePath -> IO [T.Text]
loadLines path = do
  contents <- TIO.readFile path      -- strict Text: fully read, handle closed
  pure (filter (not . T.null) (map T.strip (T.lines contents)))
```

**Shared state that composes**, where two readers and one writer cannot interleave badly:

```haskell
import Control.Concurrent.STM

newtype Counter = Counter (TVar Int)

newCounter :: IO Counter
newCounter = Counter <$> newTVarIO 0

bump :: Counter -> STM ()
bump (Counter ref) = modifyTVar' ref (+ 1)

readCounter :: Counter -> IO Int
readCounter (Counter ref) = readTVarIO ref

-- block until the counter reaches a threshold, without polling
waitFor :: Counter -> Int -> IO ()
waitFor (Counter ref) n = atomically $ do
  v <- readTVar ref
  if v >= n then pure () else retry
```

**A worker pool with a bound**, instead of one `forkIO` per request:

```haskell
import Control.Concurrent.Async (mapConcurrently)
import Control.Concurrent.QSem

withBound :: Int -> (a -> IO b) -> [a] -> IO [b]
withBound n f xs = do
  sem <- newQSem n
  mapConcurrently (\x -> bracket_ (waitQSem sem) (signalQSem sem) (f x)) xs
```

**Streaming instead of accumulating**, when the input does not fit in memory: replace `map`/`filter`/`foldl'` over a list with `conduit`'s `sourceFile`, `C.map`, `C.filter` and `C.fold`, or `streamly`'s `S.mapM` and `S.fold`, and the residency becomes constant by construction rather than by discipline.

## Testing and CI

`hspec` for behaviour, QuickCheck or Hedgehog for invariants, `tasty` when you want one runner over several frameworks:

```haskell
{-# LANGUAGE OverloadedStrings #-}

module Main (main) where

import Test.Hspec
import Test.QuickCheck
import Tally

main :: IO ()
main = hspec $ do
  describe "parseLine" $ do
    it "parses a well-formed line" $
      parseLine "coffee,250" `shouldBe` Right (Entry "coffee" 250)

    it "rejects a non-numeric amount" $
      parseLine "coffee,abc" `shouldBe` Left "bad amount: abc"

    it "rejects the wrong field count" $
      parseLine "coffee" `shouldBe` Left "expected 2 fields: coffee"

  describe "total" $ do
    it "is zero on no entries" $
      total [] `shouldBe` 0

    it "adds every amount" $
      total [Entry "a" 250, Entry "b" 100] `shouldBe` 350

  describe "parseLine / total" $ do
    it "round-trips through rendering" $
      property $ \xs ->
        let rows = [Entry "x" n | n <- xs]
        in total rows == sum xs
```

Three properties are worth more than thirty examples: a round-trip (`render` then `parse` gives back the original), an invariant (`total` is unchanged by reordering), and an agreement check (the fast path equals the obvious path). `hedgehog` adds integrated shrinking, which is why some teams prefer it: a failing case shrinks to a minimal example instead of a 200-element list.

A CI job that is honest about the two things that break Haskell builds:

```yaml
# .github/workflows/ci.yml
name: ci
on: [push, pull_request]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: haskell-actions/setup@v2
        with:
          ghc-version: "9.12.5"
          cabal-version: "3.18.1.0"
      - run: cabal update
      - run: cabal build all --enable-tests
      - run: cabal test all --test-show-details=direct
      - run: cabal build all --ghc-options="-Werror"
      - run: cabal sdist all && cabal check
```

Two details make that reproducible. Pin `index-state` in `cabal.project` (`index-state: 2026-11-01T00:00:00Z`) so a Hackage upload mid-week cannot change your build, and commit `cabal.project.freeze` for applications so a solver bump is a reviewable diff. Libraries should *not* freeze: their `build-depends` ranges are the contract, and `cabal gen-bounds` is how you keep them honest.

## Ecosystem and libraries

- **Core data**: `text` (2.x, UTF-8 internally), `bytestring`, `containers` (`Map`, `Set`, `Seq`), `unordered-containers`, `vector` (`boxed` and `Unboxed`), `array`, `hashable`.
- **Encoding**: `aeson` for JSON (2.x is the current line), `cassava` for CSV, `yaml`, `toml-reader`, `binary`, `serialise` (CBOR), `persistent`/`beam`/`postgresql-simple`/`rel8` for databases.
- **Web**: `wai` + `warp` as the substrate, `servant` for type-level APIs, `scotty` for small services, `http-client`/`http-client-tls` for clients.
- **CLI and config**: `optparse-applicative`, `envy` or `envparse` for environment config, `logging-effect`/`co-log` for structured logs.
- **Streaming**: `conduit`, `pipes`, `streamly` — pick one; the type errors from mixing two are not worth it.
- **Benchmarks**: `criterion`, `tasty-bench`, `gauge`; `weeder` finds dead exports.
- **Effects**: `mtl` (constraint style), `effectful` (fast, modern), `polysemy`, and `ReaderT` over `IO` for the majority of applications.
- **Static analysis and docs**: `hlint`, `ormolu`/`fourmolu`, `stan`, `haddock`.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Thunk accumulation in an accumulator | RSS climbs linearly, `+RTS -s` shows huge allocation and max residency, then OOM | `foldl'`, bang patterns, `!` on record fields, `seq`/`evaluate` at the step |
| Partial functions (`head`, `fromJust`, `!!`, `read`, `last`, `maximum`) | `Prelude.head: empty list`, `Maybe.fromJust: Nothing` at runtime | pattern match, `maybe`/`either`, `readMaybe`, `Data.List.NonEmpty` |
| Lazy exception escapes the handler | `catch`/`try` "doesn't work"; the error appears far from the call | `throwIO`, `evaluate`, `force`/`deepseq` before returning from the handler |
| `String` in a hot path | 10-50x slower than `Text`, allocation dominated by cons cells | `Data.Text`/`Data.ByteString`, `-XOverloadedStrings`, builders |
| Missing strictness on a record field | A `Maybe`/list field holds a growing thunk; memory flat then spikes | `!` field, `Data.Map.Strict`, `deepseq` at the boundary |
| `Int` overflow | Silent wraparound to a negative number | `Integer` for sizes and ids, or check the bound before multiplying |
| `length`/`!!` on a list in a loop | O(n) per step, invisible quadratic | keep the count alongside, use `Vector` for indexed access |
| Binary compiled without `-threaded` | `forkIO` and `async` never use more than one core | `ghc-options: -threaded -rtsopts -with-rtsopts=-N` |
| Orphan instance | two packages disagree about a type's behaviour; behaviour changes on import | move the instance to the type's module, or use a `newtype` |
| STM `retry` with no alternative | the transaction blocks forever, thread silently idle | add a timeout `TVar`, or `orElse` with a second branch |

## Debugging

Attach the debugger through GHCi: `cabal repl`, then `:break MyProj.Core.parse`, `:step`, `:list`, `:show bindings`, `:continue`. `:set -fbreak-on-exception` stops at the throw site instead of the catch site, which is how you find a lazy exception that a handler swallowed. For production, `ghc-debug` attaches to a running binary built with `-g` and lets you walk the heap.

What a trace tells you: GHC's default runtime exception carries only a message and the source span of the `error` call. Recent `base` versions evaluate and record backtraces at the moment the exception is thrown rather than when it is displayed, which makes `error` considerably more useful than it used to be — but for a real stack you still want `HasCallStack` in the signature of every function on the path, or `-prof -fprof-auto`, where cost-centre stacks appear in the profile. A span pointing at a `let` binding or a record field with no call in it means the error was thrown lazily and forced there.

```bash
cabal repl                                   # then :break, :step, :trace, :show bindings
cabal run tally -- +RTS -s                   # allocation, residency, GC % at exit
cabal run tally -- +RTS -hT -RTS             # heap by type -> tally.hp
hp2ps -c tally.hp && ps2pdf tally.ps         # or read the .hp numbers directly
cabal run tally -- +RTS -p -RTS              # cost centres, needs --enable-profiling
cabal run tally -- +RTS -l -RTS              # eventlog for eventlog2html / threadscope
cabal build --ghc-options=-ddump-simpl       # is the loop actually unboxed and fused?
```

`+RTS -s` is worth reading field by field rather than glancing at: "bytes allocated in the heap" is total work done (it should be roughly linear in your input), "maximum residency" is what you actually held at the peak (a thunk leak shows here), and "GC time" as a percentage of "Total time" is the tax you paid — above roughly 30% with low productivity, fix allocation before touching the algorithm's constant factors.

The three tells. One: `+RTS -s` shows allocation per iteration roughly constant but max residency climbing across a long run — a thunk chain in an accumulator, not a cache. Two: GC time above about 30% of total with low productivity means the allocation area is too small or residency is too high; try `-A16m`/`-A64m` before rewriting code. Three: a crash whose span is a field access or a `let`, with no partial function on that line — a lazily-thrown `error`/`undefined` from earlier in the pipeline.

A session, because the mechanics are worth seeing once. Symptom: `tally data.csv` prints a correct total and then dies with `tally: Prelude.read: no parse`, on a file whose every line parses when tested by hand.

```text
$ cabal repl tally
ghci> :set -fbreak-on-exception
ghci> :main data.csv
350
*** Exception: Prelude.read: no parse
```

The total printed before the exception is the giveaway: the failure is lazy, thrown at a demand site long after the code that built the thunk returned. Now break where the demand happens:

```text
ghci> :break Tally.total
ghci> :main data.csv
Stopped in Tally.total, /home/dev/tally/src/Tally.hs:34:1-26
_result :: [Entry] = _
ghci> :step
Stopped in Tally.total, /home/dev/tally/src/Tally.hs:34:12-26
_result :: Entry = _
ghci> :show bindings
e :: Entry = _
ghci> :list
33  total :: [Entry] -> Int
34  total = foldl' (\acc e -> acc + entryAmount e) 0
```

`:show bindings` printing `_` for a field is the tell: the value is a thunk, and stepping forces it. `:history` then `:back` walks the reduction chain backwards to the frame that created it, which is the one that called `read` rather than `readMaybe`. In this case the caller was a `map parseLine` variant that returned `Right (Entry name (read raw))` — the `read` sat inside the `Right`, so the parse failure was deferred until `total` forced the amount.

The fix is a one-liner in the parser (`readMaybe` and a `Left` on `Nothing`), and the general lesson is that `:break` on the *consumer* beats `:break` on the producer when an exception is lazy. Two more GHCi habits worth keeping: `:set -fbreak-on-error` stops at the `error` call rather than the `throw`, and `:force` inside a breakpoint forces a thunk so `:show bindings` prints a value instead of `_`.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Couldn't match type 'X' with 'Y'` | Two types were unified that cannot be; the useful part is the "Expected/Actual" pair and the `Relevant bindings` list | Read bottom-up: the reported site is usually fine and the mistake is in the argument that fed it |
| `No instance for (Show Foo) arising from a use of 'show'` | A missing `deriving` clause | add `deriving (Show)` (or `stock`), or don't `show` it |
| `Ambiguous type variable 'a0' … prevents the constraint … from being solved` | Nothing in scope pins the concrete type, typically after a `read` or an `mempty` | add a type annotation or `TypeApplications` (`read @Int`) |
| `Variable not in scope: foo` | Typo, missing import, or a module not in `build-depends` | import it, or add the package to the `.cabal` file |
| `Couldn't match expected type '[Char]' with actual type 'Text'` | `-XOverloadedStrings` is off, or you mixed `String` and `Text` | enable the extension per module, or `T.pack` once at the boundary |
| `parse error on input 'x'` | Layout problem: a `let`/`where`/`do` block is misaligned, or a missing `in`/`=` | re-align the block; check that the previous line ends where you think |
| `Occurs check: cannot construct the infinite type` | A function is applied to itself somewhere, usually a self-referential definition missing an argument | add the missing parameter or the recursive call's argument |
| `Prelude.head: empty list` / `Maybe.fromJust: Nothing` | A partial function got the empty case | pattern match or use `maybe`/`either`; move the check to the parse boundary |
| `The IO action 'main' is not defined in module 'Main'` | The executable stanza names a `main-is` file that has no `main` | add `main :: IO ()` or fix `main-is` in the `.cabal` file |

## Where it hurts at scale

**Compile time is the first wall.** GHC compiles one module at a time with an interface file per module, so a change to a widely imported module recompiles everything downstream. In a 400-module codebase a change to the types module is a four-minute rebuild, and the usual causes are a module that re-exports the world, `TemplateHaskell` (which forces splices to re-run and often re-typechecks dependents), and `-O2` everywhere. The fixes: keep a small types module that rarely changes, isolate TH in a leaf module, and read `-ddump-timings` before blaming the machine. `-fwrite-ide-info` plus `hiedb` answers "who imports this" in seconds.

**Laziness becomes a production problem in a long-running service.** A batch job that leaks 2 GB and exits hides the leak in its exit code; a server handling a million requests holds every thunk any request ever created. The discipline that scales: strict fields on every record that outlives a request, `foldl'` and `modifyTVar'`, `Data.Map.Strict`, `deepseq` where a value is handed to a queue or a cache, and a heap profile (`-hT`, or `ghc-debug` against the live process) taken under real traffic rather than in a benchmark.

**Dependency bounds are a social problem, not a technical one.** The PVP says a library's first two version components are its API, so `>= 1.4 && < 1.5` is an honest bound and `>= 1.4` is a promise nobody can keep. Libraries publish wide bounds and test against several GHC versions; applications pin with `cabal.project.freeze` and an `index-state`. The failure mode is a solver that works today and cannot find a plan after one dependency bumps, which is why `cabal build all --dry-run` in CI earns its ten seconds.

**Orphans compound.** An orphan instance in a utility package is invisible until two packages define one for the same pair of types, and then your program's behaviour depends on which module GHC loaded. `-Worphans` in CI, plus a rule that an instance lives in the module defining the type or the class, keeps this from becoming a mystery at 2 a.m.

**Memory during compilation.** `ghc -j` parallelises across modules and multiplies peak RSS: a 16-core build of a large project wants 16–32 GB, and an 8 GB runner gets OOM-killed rather than a clean failure. Cap with `-j4` and `+RTS -M4g -RTS`, and cache `~/.cabal/store` between runs — a warm store turns a forty-minute cold build into five.

**Test suites.** `hspec` with hundreds of `it` blocks is cheap; the cost is properties. QuickCheck's default of 100 cases per property, times 400 properties, times a slow generator, is minutes. Raise `maxSuccess` only where it is needed, expose it as a knob for CI, and keep generators small — a generator that builds a 10,000-element list turns a shrinking failure into an unreadable one.

**Team scaling.** The type system carries design decisions, so a codebase with heavy type-level programming has a real onboarding cost: a `servant` API type, a `HasField`-driven record layer and a `free`-monad DSL in one repository means three idioms to learn before the first pull request. Pick one style per layer, and write the choice down where the next hire will find it.

## Performance

The cost is almost never where the source says it is: it is in allocation (thunks, `String` cons cells, boxed tuples), in GC pressure caused by residency you did not intend, and in a data structure with the wrong asymptotics. Measure in this order: `+RTS -s` for the allocation rate and residency shape, `-hT` to see which type owns the heap, then `-p` cost centres to find the function, then `-l`/eventlog when you suspect parallelism rather than single-thread speed.

If `+RTS -s` shows residency flat and GC time low, the program is compute-bound and the profile is the right next step; if residency grows with input, stop optimising and find the retaining structure first, because no micro-optimisation survives an O(n) heap.

1. Fix the algorithm and the data structure first: `Map` to `HashMap` for `Text` keys, list to `Vector` for indexing, `foldl'` for accumulation. This is usually 10x and it costs nothing at runtime.
2. Replace `String` with `Text`/`ByteString` and use builders for output. Watch for `pack`/`unpack` inside the hot loop.
3. Add strictness exactly where you accumulate: bang patterns, `!` fields, `Data.Map.Strict`, `deepseq` at module boundaries.
4. Turn on `-O2` and check the simplifier did its job (`-ddump-simpl`); add `{-# INLINE #-}` only to tiny wrappers the inliner refuses, and `{-# SPECIALISE #-}` for the concrete types you actually call with.
5. Unbox: `Data.Vector.Unboxed`/`primitive`, `Int`/`Word` instead of `Integer`, `Data.Array.Unboxed` for dense numeric work.
6. Tune the RTS: `-A` (allocation area), `-H` (suggested heap), `-N` (capabilities) — worth 20-30% with no code change. Only then reach for the LLVM backend or a hand-written `ST` kernel, and measure both sides.

The waste of time: turning on `-XStrict` project-wide, or hand-inserting `seq` and `{-# INLINE #-}` everywhere, before you have a profile. GHC's strictness analyser and inliner already do most of it, `StrictData` changes semantics in ways that hide real bugs, and `INLINE` on anything larger than a wrapper makes compilation slower and code bigger for no runtime gain.

## Security

- **Shell injection through `System.Process`.** `callCommand`/`shell` pass a string to `/bin/sh`. Use `proc "git" ["log", "--oneline", ref]` or `callProcess`, which take an argument list and never invoke a shell.
- **SQL injection through `postgresql-simple`'s `formatQuery`.** It splices values into SQL text and is documented as unsafe; `query conn "SELECT … WHERE id = $1" (Only uid)` is the parameterised path. Any `Query` built with `<>` is the same bug.
- **Deserialisation with `read`.** `read` on untrusted input is both a crash and a CPU/memory denial of service (it happily builds a huge structure). Use `readMaybe` for trivial cases and a real schema (`aeson` with explicit `.:` fields) for anything from the network.
- **Silent field defaults in `FromJSON`.** `.:?` with `Maybe`/default turns a missing auth field into `Nothing` that later code treats as "allowed". Make security-relevant fields required and fail the parse.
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

## Style and conventions

Formatting is solved; everything else is not. `ormolu` (no configuration, no choices) or `fourmolu` (same output, configurable) settles layout, and `stylish-haskell` handles import grouping if you want it. Run the formatter as a CI check, not as a hook that fights a developer's editor.

What a reviewer should actually enforce:

- **Explicit export lists.** `module MyProj.Core (Entry(..), parseLine, total) where` — without one, every helper is public API and the Haddock is unreadable. `-Wmissing-export-lists` makes it mandatory.
- **One module per concept, named for the concept** rather than the layer: `MyProj.Invoice`, not `MyProj.Utils`, and not `MyProj.Types`. A `Types` module everything imports is a recompilation bomb.
- **Qualified imports with a short alias and, for large modules, an explicit list**: `import qualified Data.Map.Strict as Map (Map, insert, lookup)`. `ImportQualifiedPost` (`import Data.Text qualified as T`) reads better in a long header; pick one style and stay in it.
- **Every top-level binding has a signature**, directly above the definition, one blank line between bindings. It is documentation the compiler checks, and it is what makes an error message point at your intent rather than at a lambda.
- **Haddock on every export** with a `-- |` line, `-- ^` only for record fields, and a module header `{- | ... -}` stating the invariant. One good module header beats ten per-function comments.
- **`where` for local helpers, `let` for values used in one expression**, and no point-free definitions past two arguments — `f = g . h . i` is fine; `f = foldr ((+) . k) 0 . map j . filter l` is a puzzle.
- **Constructor names read as values**: `EntryManual`, `EntryAuto`, not `A`/`B`. Pattern matches repeat constructor names more often than any other identifier.
- **`case` over `if` past two branches**, and no bare `if` inside a `do` block without a comment — layout ambiguity there is a genuine source of misreading.
- **`Text` in signatures**, `String` only next to `show`, and no `pack`/`unpack` in a body that is not at an IO boundary.
- **Errors are values**: `data ParseError = MissingField Text | BadAmount Text Text` with a `Display` instance, so a caller can match on the failure instead of grepping a message string.

Module layout, in order: pragmas (sorted), module header with the export list, imports grouped `base` / external / project, types, instances, public functions in export-list order, private helpers. Readers navigate by that order, and reviewers notice when it is broken.

Test files mirror the source tree: `src/MyProj/Core.hs` is tested by `test/MyProj/CoreSpec.hs`, one `describe` per exported function, property tests at the bottom of each `describe` rather than in a separate module. `test/Spec.hs` is one line of `hspec-discover` and nothing else, so adding a spec file is not a build change.

## History and versions

Haskell 1.0 was specified in 1990; the Haskell 98 report froze the language for a decade and remains the baseline every compiler still accepts; Haskell 2010 added the FFI and a handful of extensions to that baseline. GHC then moved faster than the report: 7.10 (2015) made `Applicative` a superclass of `Monad`, which broke a lot of code once and improved everything after; 9.0 (2021) shipped `LinearTypes`; 9.2 (2021) added `OverloadedRecordDot`; 9.4 (2022) added `DeepSubsumption` and moved `text` to 2.0, changing its internal encoding to UTF-8; 9.8 (2024) added `RequiredTypeArguments` and `TypeAbstractions`; recent GHCs add a `GHC2024` language edition on top of `GHC2021`, and `base` has been split so internals live in `ghc-internal` — 9.12.5 ships `base-4.21.3.0`, `ghc-internal-9.1205.0` and Cabal 3.14.2.0 in its package database.

On the tooling side, Stack arrived in 2015 and made reproducible builds routine by pinning to Stackage snapshots; cabal-install's `v2-build` landed in 3.0 (2019) and made `cabal.project` the workspace model; `ghcup` made installing and switching GHC versions a one-liner. Lockfiles are still the weakest part of the ecosystem, which is why `index-state` plus `cabal.project.freeze` is the pattern this file recommends.

## Primary sources and version checks

- [Haskell documentation](https://www.haskell.org/documentation/)
- [GHC User's Guide release notes](https://downloads.haskell.org/ghc/9.12-latest/docs/users_guide/release-notes.html)
- [Cabal User's Guide](https://cabal.readthedocs.io/en/stable/)
- [Hackage package index](https://hackage.haskell.org/)
- [GHCup](https://www.haskell.org/ghcup/)
- [Stack documentation](https://docs.haskellstack.org/en/stable/)
