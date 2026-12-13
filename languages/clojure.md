# Clojure

**एक नज़र में (हिंदी):** JVM पर Lisp — immutable डेटा, REPL-आधारित विकास। जटिल concurrency में शांत दिमाग़।

| | |
|---|---|
| पहला रिलीज़ | 2007 — Rich Hickey |
| Paradigm | Functional, Lisp dialect, with persistent data structures |
| Typing | Dynamic, strong; optional spec/schema |
| Memory | JVM (or CLR / JS) garbage collection; structural sharing |
| File extension | `.clj, .cljs, .cljc, .edn` |
| Current version | 1.12 (2024–26) |
| TIOBE, Dec 2026 | not in top 50 |

## 1. What it is and where it is used

Clojure is a modern Lisp on the JVM built around immutable, persistent data structures and REPL-driven development. Code is data (homoiconic), so you compose with functions rather than classes, and state changes are explicit via atoms, refs and agents.

**Used for:** data processing and ETL, backend services, streaming, financial systems, DSLs, frontend via ClojureScript.

## 2. Syntax foundations

```clojure
(def gst 0.18)

(def orders
  [{:id "A1" :amount 1000 :status "paid"}
   {:id "A2" :amount 500  :status "cancelled"}])

(defn total [orders]
  (when (empty? orders)
    (throw (ex-info "no orders" {})))
  (->> orders
       (remove #(= "cancelled" (:status %)))
       (map :amount)
       (reduce +)
       (* (+ 1 gst))))

(println "Total:" (total orders))
```

`(fn args body)` is a call; the first element is the operator. `def` binds, `defn` defines a function. `->>` threads a value through forms. Keywords (`:status`) act as functions on maps.

## 3. Syntax highlighting — this language's tokens

How Clojure source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Clojure | Colour |
|---|---|---|
| Keyword | `defn, def, let, fn` | #569CD6 blue / #C678DD purple |
| Control keyword | `if, when, loop, recur` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `; note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `defrecord` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `orders` | #9CDCFE light blue / #E06C75 red |
| Operator | `->>` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Clojure's parentheses are punctuation, not keywords — rainbow brackets help enormously. Keywords (`:status`) are usually coloured as constants.

## 4. Strengths

- Immutable data by default, so concurrency bugs are rare.
- REPL workflow gives very fast feedback on real systems.
- Lisp macros allow genuine language extension.
- Runs on the JVM with full Java interop, plus JS via ClojureScript.
- Small, stable language core.

## 5. Weaknesses and traps

- Very small hiring pool.
- Parenthesis-heavy syntax alienates newcomers.
- Stack traces from JVM interop are hard to read.
- Startup time and memory on the JVM.
- Fewer libraries and examples than mainstream languages.

## 6. Common mistakes

- Using mutable Java collections instead of Clojure's persistent ones.
- Writing loops where `map`/`reduce` belong.
- Overusing macros when a function suffices.
- Ignoring laziness — unrealised sequences never run.
- Treating `nil` and `false` differently from other falsy values.

## 7. Best practices in 2026

- Keep functions small and data-oriented; use maps at boundaries.
- Use `clojure.spec` or Malli to validate at the edges.
- Structure projects with `deps.edn`; use `clj-kondo` for linting.
- Test with `clojure.test` and REPL-driven development.
- Use `cljfmt` for formatting and `tools.build` for builds.
- Prefer atoms over locks; model state transitions explicitly.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Build | deps.edn, Leiningen, tools.build |
| Web | Ring, Compojure, Reitit, Pedestal |
| Data | core.async, transducers, Datomic/XTDB |
| Lint / format | clj-kondo, cljfmt |
| Testing | clojure.test, kaocha |
| Frontend | ClojureScript, Reagent, re-frame |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Clojure idiom: data-oriented design, threading macros and the REPL | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you want immutable data, fast REPL feedback and Lisp power on the JVM.
- **Avoid when:** large hiring needs, Android or iOS apps, or teams uncomfortable with prefix syntax.
- **Compared with:** more practical than Common Lisp, less typed than Scala, far more immutable than Java; tiny ecosystem but very high leverage per line.
