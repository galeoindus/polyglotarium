# Haskell

**एक नज़र में (हिंदी):** शुद्ध functional भाषा — सब कुछ immutable, side effect भी type से घोषित। सीखना कठिन, सोच बदल देती है।

| | |
|---|---|
| पहला रिलीज़ | 1990 (report), GHC era from 1992 — Haskell committee (named after Haskell Curry) |
| Paradigm | Purely functional, lazy, with a very strong static type system |
| Typing | Static, strong, inferred (Hindley–Milner plus extensions) |
| Memory | Garbage collected (GHC runtime) |
| File extension | `.hs, .lhs, .cabal` |
| Current version | GHC 9.x (2025–26) |
| TIOBE, Dec 2026 | 41 (0.24%) |

## 1. What it is and where it is used

Haskell is the reference pure functional language: functions have no side effects, values are immutable and lazy, and effects are described explicitly with monads. Its ideas — type classes, immutability, ADTs, pure functions — have leaked into almost every modern language.

**Used for:** compilers and language tooling, financial modelling, formal verification, high-assurance systems, research, blockchain (Cardano), niche web services.

## 2. Syntax foundations

```haskell
data Order = Order
  { orderId :: String
  , amount  :: Double
  , status  :: String
  } deriving (Show)

gst :: Double
gst = 0.18

total :: [Order] -> Either String Double
total [] = Left "no orders"
total orders = Right $ sum (map amount live) * (1 + gst)
  where live = filter ((/= "cancelled") . status) orders

main :: IO ()
main = print $ total [Order "A1" 1000 "paid", Order "A2" 500 "cancelled"]
```

No loops: recursion and higher-order functions (`map`, `foldr`) do the work. `::` reads as 'has type'. Effects live in `IO`, `Maybe`, `Either` or `State` and are sequenced with `>>=` / `do`. Laziness means nothing is computed until needed.

## 3. Syntax highlighting — this language's tokens

How Haskell source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Haskell | Colour |
|---|---|---|
| Keyword | `data, where, deriving, class` | #569CD6 blue / #C678DD purple |
| Control keyword | `if, then, else, case` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `-- note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `orders` | #9CDCFE light blue / #E06C75 red |
| Operator | `$` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: `::` type signatures and `$`/`.` operators dominate Haskell's visual texture; a well-themed editor colours type names distinctly, which helps a lot.

## 4. Strengths

- Compile-time guarantees that catch whole classes of bugs.
- Immutability and purity make concurrency much safer.
- Type classes give principled, reusable abstraction.
- Excellent for compilers, parsers and domain modelling.
- Laziness allows elegant composition of infinite structures.

## 5. Weaknesses and traps

- Steep learning curve: monads, functors and category theory vocabulary.
- Laziness causes space leaks that are hard to diagnose.
- Small industry job market.
- Library churn and fragmented tooling historically.
- Error messages can be long and intimidating.

## 6. Common mistakes

- Using `foldl` instead of `foldl'` and leaking memory.
- Fighting the type checker instead of following the types.
- Over-abstracting with monad transformers on day one.
- Ignoring strictness annotations in performance-critical code.
- Assuming `String` is efficient — it is a linked list of characters.

## 7. Best practices in 2026

- Start with `data` types and total functions; let types guide the design.
- Prefer `Text` over `String`, `Vector` over lists for large data.
- Use `-Wall -Wcompat` and `hlint`; format with `ormolu` or `fourmolu`.
- Keep effects at the edges; pure core, IO shell.
- Test with HUnit, QuickCheck and property-based invariants.
- Pin dependencies with a `cabal.project.freeze` or Stackage snapshot.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Build | cabal, Stack |
| Editor | HLS (Haskell Language Server) |
| Testing | HUnit, QuickCheck, tasty |
| Web | Servant, Yesod, Scotty |
| Effects | mtl, transformers, effectful |
| Format / lint | ormolu, fourmolu, hlint |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Haskell idiom: pure functions, ADTs, type classes and monadic effects | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** correctness matters more than delivery speed, or you build compilers, parsers, DSLs and verification tooling.
- **Avoid when:** rapid product delivery, teams new to FP, or simple CRUD services.
- **Compared with:** stricter and purer than Scala, Clojure or F#; slower to become productive than any of them; the source of features other languages keep adopting.
