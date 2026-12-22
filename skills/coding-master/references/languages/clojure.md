# Clojure

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Functional Lisp over persistent data. Dynamically typed; `clojure.spec` or Malli schemas are opt-in validation, not a type system |
| Runtime or VM | The JVM, always. ClojureScript compiles to JavaScript for browsers and Node; Babashka is a GraalVM native-image interpreter for scripts with ~10 ms startup |
| Package and build tool | `deps.edn` read by the `clojure` CLI (tools.deps). Leiningen is still common in older projects; `tools.build` produces jars and uberjars |
| Test runner | `clojure.test` driven by `clojure -X:test` with cognitect-labs/test-runner, or `lein test`. kaocha for suites with fixtures, focus and a watch mode |
| Linter | `clj-kondo --lint src test`, configured in `.clj-kondo/config.edn`; it also lints `#_` forms and unused bindings |
| Formatter | `cljfmt check` / `cljfmt fix`; `zprint` when you want data-shaped pretty printing of maps and config |
| Debugger | The REPL itself, `tap>` with Portal, `(clojure.repl/pst)`, and a JDWP agent on port 5005 for a real breakpoint debugger |
| Profiler | criterium for benchmarks, clj-async-profiler for flame graphs from a live REPL, JFR for allocation and GC |
| Current release | 1.12.8 was the stable release on the downloads page checked 2026-12-21; 1.13.0-alpha12 was in development and requires Java 17+. Recommended JDK for 1.12.x is Java 25, minimum Java 8 |
| Release cadence | Roughly one minor release a year, with `-alphaN` and `-betaN` prereleases published to Maven first. Patch releases (`1.12.x`) carry fixes only. Check the current release before pinning |
| Where it is used | Data pipelines and ETL, backend services (Nubank, Walmart, CircleCI, Metabase), financial and trading systems, and scripting via Babashka; ClojureScript on the frontend |
| Data structures | `list`, `vector`, `map`, `set` are immutable and persistent — bit-partitioned tries with structural sharing, so `assoc` on a 10k-entry map allocates about log32(n) nodes |
| Concurrency | `atom` for uncoordinated synchronous change, `ref` + `dosync` for STM, `agent` for asynchronous change, plus `future`, `promise`, `delay` and core.async channels. Threads underneath are JVM threads |
| Namespaces and files | `my-app.core` lives at `src/my_app/core.clj`; dashes become underscores and dots become directories. A mismatch is a `FileNotFoundException`, not a naming error |

## Snapshot

Clojure is a Lisp on the JVM whose core data structures — list, vector, map, set — are immutable and persistent, implemented as tries with structural sharing. `assoc` on a 10 000-entry map allocates a path of about log32(n) nodes and leaves the original usable, so "copy the map and change one key" is cheap enough to do everywhere. Values are immutable; identity and time are explicit, which is the entire reason for the reference types: `atom` for uncoordinated synchronous change, `ref` with `dosync` for coordinated transactional change, `agent` for asynchronous change, plus `future`, `promise`, `delay` and core.async channels.

Type checking is dynamic, and the compiler is really a macro expander: `defmacro` runs at compile time against your own code as data, which is why the language can add `->`, `cond->`, `with-open` and `go` without a compiler change. The cost is that nothing is verified until a form is evaluated, and a typo in a rarely called branch is a production exception rather than a compile error.

Concurrency is JVM threads underneath. `future`, `pmap` and `send-off` run on a cached pool; `go` blocks are compiled into a parked state machine on a small fixed pool sized off the core count, so blocking IO inside `go` starves it. Startup costs about a second because the runtime boots the JVM and loads `clojure.core`; Babashka exists to remove that for scripts and CLI tasks.

Numbers deserve their own paragraph because they are where dynamic typing costs you. `42` is a `java.lang.Long`, `42N` a `clojure.lang.BigInt`, `42.0` a `Double`, `1/3` a `clojure.lang.Ratio`, and `(+ Long/MAX_VALUE 1)` throws `ArithmeticException: integer overflow` rather than wrapping — Clojure's `+` is checked, unlike Java's. `unchecked-add`, `unchecked-multiply` and the `*unchecked-math*` var opt out when a hot loop needs it. `=` is structural equality and `(= 1 1.0)` is `false`, because a `Long` and a `Double` are different types; `==` is numeric equality and returns `true`. Mixing the two is a classic bug in a filter predicate. Ratios stay exact until they are printed or coerced, which is why `(/ 1 3)` is `1/3` and not `0.333...`.

## History and versions

| Version | What it added |
|---|---|
| 1.0 (2009) | The language as released: persistent collections, refs and STM, multimethods, protocols absent, `clojure.contrib` as the grab-bag library |
| 1.2 (2010) | Protocols, `deftype`, `defrecord`, `defprotocol` — the abstraction layer everything since is built on |
| 1.3 (2011) | Primitive type support and `^long`-style hints, `reduce` promoted into core, `clojure.reflect` |
| 1.5 (2013) | Reducers, `clojure.core.reducers/fold`, reader literals for tagged data |
| 1.6 (2014) | `clojure.edn`, `update`, `mapv`/`filterv` family growth, `:refer-clojure :exclude` handling |
| 1.7 (2015) | Transducers, reader conditionals and `.cljc`, `update`, `clojure.spec` groundwork |
| 1.8 (2016) | `volatile!`, `string?`, `:direct-linking` for faster startup and smaller call sites |
| 1.9 (2017) | `clojure.spec.alpha`, map namespace syntax `#:foo{:bar 1}`, `nil`-valued keys in maps |
| 1.10 (2018) | `tap>` and `add-tap`, `requiring-resolve`, `ex-info`/`ex-data` polish, error messages with `:clojure.error/phase` |
| 1.11 (2022) | `update-keys`, `update-vals`, `parse-long`, `parse-double`, `parse-uuid`, `random-uuid`, `iteration` |
| 1.12 (2024) | Qualified method names `(String/.length s)`, method values `String/.length`, array class hints `^"[Ljava.lang.String;"`, `add-lib`, `clojure.repl` improvements |
| 1.13 (alpha) | In development as of 2026-12-21, requires Java 17+. Do not target it for anything you have to ship |

Two version facts that change code. `:direct-linking` (1.8) is a compiler flag that bypasses var indirection; it makes production faster and the REPL useless, so set it only in the uberjar build. And 1.12's qualified method names let you write `(String/.length s)` instead of `(.length ^String s)`, which removes the reflection warning without a hint.

## Language tour

```clojure
;; Literals. Commas are whitespace, which is why maps can be lined up.
{:name "ada" :langs [:c :clojure] :active? true}
#{1 2 3}                       ; a set
'(1 2 3)                       ; a list, quoted so it is data not a call
[1 2 3]                        ; a vector, the default sequential structure

;; A function, a docstring, arities, destructuring.
(defn greet
  "Return a greeting for a person map."
  ([person] (greet person "Hello"))
  ([{:keys [name] :or {name "stranger"}} greeting]
   (str greeting ", " name "!")))

(greet {})                     ;=> "Hello, stranger!"
(greet {:name "ada"} "Hi")     ;=> "Hi, ada!"

;; Threading macros read top to bottom.
(->> (range 10)
     (filter odd?)
     (map #(* % %))
     (reduce +))               ;=> 165

;; Immutability is the default; the original is untouched.
(def m {:a 1})
(assoc m :b 2)                 ;=> {:a 1, :b 2}
m                              ;=> {:a 1}

;; A protocol: open extension without inheritance.
(defprotocol Shape
  (area [s]))

(defrecord Circle [r]
  Shape
  (area [_] (* Math/PI r r)))

(area (->Circle 2.0))          ;=> 12.566370614359172

;; recur is a jump, not a call — no stack growth.
(defn sum-to [n]
  (loop [i n acc 0]
    (if (zero? i)
      acc
      (recur (dec i) (+ acc i)))))

;; Errors carry data, not just a string.
(ex-info "bad row" {:row 7 :field :amount} (IllegalArgumentException. "negative"))
```

The three things that surprise people coming from other languages: `nil` is not `false` (only `nil` and `false` are falsey, `0` and `""` are truthy); a keyword is a function, so `(:name person)` and `(person :name)` both work and the first is idiomatic; and a map is a function of its keys, so `({:a 1} :a)` is `1`.

## Project structure

```text
myapp/
  deps.edn                  deps, aliases (:dev, :test, :build), :paths
  bb.edn                    Babashka tasks, optional
  build.clj                 tools.build script for jar and uberjar
  src/
    myapp/core.clj          namespace myapp.core
    myapp/db.clj
  test/
    myapp/core_test.clj     mirrors src, on the :test alias classpath
  dev/
    user.clj                REPL-only helpers, :dev alias only, never shipped
  resources/                files on the classpath (config, templates, static)
  .clj-kondo/config.edn     linter configuration
  .cpcache/                 tools.deps classpath cache; never commit
```

Beginners break the namespace-to-path rule first: `myapp.core` must live at `src/myapp/core.clj` and `my-app.core` at `src/my_app/core.clj`, and a mismatch produces `FileNotFoundException: Could not locate my_app/core__init.class or my_app/core.clj on classpath` rather than anything about names. Second, `dev/` and `test/` get put on the main `:paths` instead of into aliases, so test helpers and dev-time servers end up inside the uberjar. Third, `.cpcache/` and `target/` get committed, and `resources/` is used for things that are code.

## Toolchain

```bash
# create — deps-new, installed once as a tool named `new`
clojure -Ttools install-latest :lib io.github.seancorfield/deps-new :as new
clojure -Tnew app :name myorg/myapp

# dependencies (deps.edn is the source of truth)
clojure -P                     # download everything without running anything
clojure -Stree                 # resolved dependency tree
clojure -Spath                 # the computed classpath, one string
clojure -X:deps list           # versions of everything on the classpath
clojure -M:dev                 # REPL with the :dev alias
clojure -M -m myapp.core       # run -main
clojure -X:test                # call the :exec-fn of the :test alias
clojure -T:build jar           # run a tool: no project deps on the classpath

# build and package (tools.build in build.clj)
clojure -T:build ci            # clean, tests, uberjar — one command for CI
clojure -T:build uber
clojure -T:build install       # into the local Maven repo

# lint and format
clj-kondo --lint src test
cljfmt check src test
cljfmt fix src test

# debug
clojure -J-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005 -M:dev
clojure -J-Dclojure.main.report=stderr -M -m myapp.core   # full error reports
```

`-M`, `-X` and `-T` are three different ways to invoke the same alias and they are not interchangeable. `-M:alias` adds the alias to the classpath and runs `:main-opts`. `-X:alias` calls the alias's `:exec-fn` with a map from `:exec-args` plus `key value` pairs on the command line. `-T:alias` does what `-X` does but *removes the project's own `:paths` and `:deps`* and adds `.` — which is exactly what a build tool wants and exactly what breaks if you forget and your build script calls into `src`.

A `deps.edn` that supports all of it:

```clojure
{:paths ["src" "resources"]
 :deps  {org.clojure/clojure {:mvn/version "1.12.8"}}
 :aliases
 {:dev  {:extra-paths ["dev"]}
  :test {:extra-paths ["test"]
         :extra-deps  {io.github.cognitect-labs/test-runner
                       {:git/tag "v0.5.1" :git/sha "SHA"}}   ; pin the sha from the release page
         :main-opts   ["-m" "cognitect.test-runner"]
         :exec-fn     cognitect.test-runner.api/test}
  :build {:deps       {io.github.clojure/tools.build {:git/tag "TAG" :git/sha "SHA"}}
          :ns-default build}}}
```

Leiningen equivalents, for projects that still use `project.clj`:

```bash
lein new app myapp
lein deps
lein test
lein run
lein uberjar
lein cljfmt fix
lein eastwood
```

## Idioms that matter

- **Keep data in maps and functions over them.** A "record" is a map with a documented key set, and `select-keys`, `update`, `merge` and destructuring then work without a class per concept.
- **`nil` is not `false`.** `(if nil ...)` and `(if false ...)` behave alike, but `(get m :k)` returning `nil` is indistinguishable from absent — use `contains?` when presence matters, and `get` with a default at boundaries.
- **Default at the boundary, not in the middle.** Destructure with `:or`, `(get m :k default)` and `(or x ::none)` once, at the edge where data enters; internal code can then assume shape.
- **Use `recur`, not the function name, for loops.** `recur` is a jump and cannot overflow the stack; calling your own name from the tail position in a `fn` is a `StackOverflowError` waiting for the one input that is big.
- **Prefer `reduce` and transducers to `map`/`filter`/`concat` chains** in a pipeline that crosses a boundary. Transducers remove the intermediate seqs and are the honest answer when profiling shows allocation.
- **`doall` or `vec` when a lazy seq escapes.** A lazy seq returned from a `with-open` block, or dereferenced after its source changed, produces "stream closed" bugs that look impossible.
- **Never put side effects in a lazy seq.** Realisation is chunked at 32 elements, so `(map println ...)` can print 32 lines before you ask for one, and `(for ...)` does nothing at all until consumed — `doseq` and `run!` exist for effects.
- **`swap!` functions must be pure.** `swap!` may retry the function, so a side effect inside it can run several times; use `swap-vals!` when you need old and new, and do the effect after.
- **Keep mutable state in one place and pass it explicitly.** A `def` rebindable at runtime plus a `defn` closing over the old value is the classic REPL-versus-production divergence; prefer a component/system map.
- **Do not block inside `go`.** The `go` pool is small and a parked block is not a thread; blocking IO belongs in `thread`, `future` or a dedicated executor.
- **Type-hint interop and keep `*warn-on-reflection*` on.** Reflection resolves a method by name at every call; one hint turns a hot loop from milliseconds into microseconds.
- **`clojure.edn/read-string` for data, never `read-string`.** `read-string` honours `*read-eval*` and will evaluate `#=(...)` in whatever you feed it.

An idiom before and after — the same transformation, lazy and then transduced:

```clojure
;; before: three intermediate seqs, and the whole pipeline is lazy
(defn big-orders [orders]
  (->> orders
       (map :amount)
       (filter #(> % 1000))
       (map #(* % 1.18))))

;; after: one pass, no intermediate collections, usable on a stream
(def big-order-xf
  (comp (map :amount)
        (filter #(> % 1000))
        (map #(* % 1.18))))

(into [] big-order-xf orders)
(transduce big-order-xf + 0.0 orders)
(sequence big-order-xf orders)      ; lazy again, but only one stage deep
```

## Common tasks, with code

A complete program: word frequency across files, one pass, transducers, no intermediate sequences.

```clojure
(ns wordcount.core
  "Count words across files. clojure -M -m wordcount.core README.md"
  (:require [clojure.java.io :as io]
            [clojure.string :as str]))

(defn tokens
  "Seq of lower-cased word tokens from one path, or from stdin for \"-\"."
  [path]
  (->> (slurp (if (= path "-") *in* (io/file path)))
       (re-seq #"[\p{L}\p{N}']+")
       (map str/lower-case)))

(def word-xf
  "Transducer: every token of every path, keeping words of 3+ characters."
  (comp (mapcat tokens) (filter #(<= 3 (count %)))))

(defn tally
  "Map of word -> count over all paths. One pass, no intermediate seqs."
  [paths]
  (transduce word-xf
             (completing (fn [acc w] (update acc w (fnil inc 0))))
             {}
             paths))

(defn top-n
  "The n highest-count entries, ties broken alphabetically."
  [counts n]
  (take n (sort-by (fn [[w c]] [(- c) w]) counts)))

(defn -main
  [& args]
  (let [paths (or (seq args) ["-"])]
    (doseq [[w c] (top-n (tally paths) 20)]
      (println (format "%7d  %s" c w)))))
```

`(fn [[w c]] [(- c) w])` sorts on a two-element vector: count descending first, then word ascending, so the output is deterministic and two runs never disagree. `slurp` on `*in*` reads the whole of stdin, which is fine for a CLI and wrong for a stream — for that, wrap `(io/reader *in*)` and read line by line with `line-seq`.

### A Ring handler, the shortest useful web service

```clojure
(ns myapp.web
  (:require [ring.adapter.jetty :as jetty]
            [ring.util.response :as resp]
            [clojure.data.json :as json]))

(defn handler
  [{:keys [uri request-method params]}]
  (case [request-method uri]
    [:get "/health"] (resp/response "ok")
    [:get "/echo"]   (-> (resp/response (json/write-str params))
                         (resp/content-type "application/json"))
    (-> (resp/response "not found") (resp/status 404))))

(defn -main [& _]
  (jetty/run-jetty handler {:port 3000 :join? true}))
```

The handler is a plain function of a request map, which is why Ring tests are just function calls — no server, no port, no mocking framework.

### JSON, and the one thing that bites

```clojure
(require '[clojure.data.json :as json])

(json/write-str {:id 1 :tags ["a" "b"]})        ;=> "{\"id\":1,\"tags\":[\"a\",\"b\"]}"
(json/read-str "{\"id\":1}" :key-fn keyword)    ;=> {:id 1}
```

Without `:key-fn keyword` you get string keys, and then `(:id parsed)` is `nil` and the bug is invisible until something downstream cares. Set it at the boundary, once.

## REPL-driven development

The REPL is not a scratchpad in Clojure, it is the build loop: you start the system once, connect an editor to the running JVM, and evaluate forms in the namespace you are editing. A change is compiled and loaded into the live process in milliseconds, against real data and a real connection pool, and the tests you write afterwards encode what you just proved by hand.

The loop that works:

1. `clojure -M:dev -m myapp.dev` or your editor's jack-in starts the process with `:dev` and `:test` aliases on the classpath.
2. Start the system once — `(integrant.repl/go)` or `(reset)` — so a database, a queue and an HTTP server are live.
3. `(in-ns 'myapp.core)` and edit. Every `defn` you evaluate replaces the var, and every caller that resolves the var sees the new function, because calls go through the var unless `:direct-linking` is on.
4. `(refresh)` (tools.namespace) or `(clj-reload.core/reload)` re-loads changed namespaces in dependency order and un-maps deleted vars.
5. When the behaviour is right, paste the form into a `deftest` and assert it.

A session, as it actually looks, against the word-count program above:

```clojure
;; in the REPL, at the user=> prompt
user=> (require '[wordcount.core :as wc] :reload)
nil
user=> (wc/tokens "README.md")
("clojure" "is" "a" "lisp" "on" "the" "jvm")
user=> (wc/tally ["README.md"])
{"clojure" 1, "lisp" 1, "jvm" 1}
;; a result looks wrong, so look at the definition that produced it
user=> (require '[clojure.repl :refer [source doc]])
nil
user=> (source wc/tally)
(defn tally
  [paths]
  (transduce word-xf (completing (fn [acc w] (update acc w (fnil inc 0)))) {} paths))
nil
;; an exception: *e is always the last one, and pst prints the trace
user=> (wc/tally ["nope.txt"])
Execution error (FileNotFoundException) at wordcount.core/tokens (core.clj:8).
No such file or directory: nope.txt
user=> (pst *e)
FileNotFoundException No such file or directory: nope.txt
	at clojure.java.io$fn__11726$fn__11727.invoke(io.clj:73)
	at clojure.java.io$fn__11726.invokeStatic(io.clj:66)
	...
;; check the shape of a value without printing 40 000 lines
user=> (set! *print-length* 5)
5
user=> (wc/tally ["big.txt"])
{"the" 812, "of" 501, "and" 470, "to" 402, "a" 391, ...}
```

Three instruments beyond `println`. `tap>` (1.10) sends a value to every registered tap, and Portal renders them as browsable data — `(add-tap (requiring-resolve 'portal.api/submit))` once, then `(tap> {:row row :got v :want expected})` anywhere, including inside a deep pipeline where a breakpoint would be useless. `clojure.tools.trace/trace` wraps a var and prints every call with its arguments and return value. And `clojure.spec.alpha/instrument` turns a wrong-typed argument into a spec explanation at the call site instead of a `ClassCastException` four frames down.

What breaks the loop, in order of frequency. A `def` evaluated twice with different values, where a closure captured the first — restart the process, or keep state in the system map and nowhere else. A stale class from an AOT-compiled uberjar earlier on the classpath, which shadows the source you are editing and makes your edit appear to do nothing — delete `target/` and the `:jvm-opts` `-Dclojure.compile.path`. And a namespace that fails to load, which leaves its previously loaded version in place: `refresh` reports the failure, but a bare `require :reload` of a dependent namespace can silently keep running the old code.

## Testing and CI

`clojure.test` is in the language; the runner is not, so you add one through an alias. Tests are plain functions with `is`:

```clojure
(ns wordcount.core-test
  (:require [clojure.test :refer [deftest is testing are]]
            [wordcount.core :as wc]))

(deftest tokenising
  (testing "lower-cases and splits on punctuation"
    (is (= ["hello" "world"] (wc/tokens "test/fixtures/hello.txt")))))

(deftest tallying
  (is (= {"the" 2 "cat" 1} (wc/tally ["test/fixtures/cat.txt"]))))

(deftest top-n-ordering
  (testing "count descending, then word ascending"
    (is (= [["the" 3] ["and" 2]] (wc/top-n {"and" 2 "the" 3} 2)))))

(deftest edge-cases
  (are [in expected] (= expected (wc/tally [in]))
    "test/fixtures/empty.txt" {}
    "test/fixtures/punct.txt" {"and" 1}))
```

Run it, then wire CI around exactly that command:

```bash
clojure -X:test                                   # all tests on the :test alias
clojure -X:test :nses '[wordcount.core-test]'      # one namespace
clojure -X:test :patterns '["integration"]'        # name filter
clojure -M:test -m cognitect.test-runner -d test   # explicit directory
```

```yaml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: '25' }
      - uses: DeLaGuardo/setup-clojure@13
        with: { cli: latest, clj-kondo: latest, cljfmt: latest }
      - run: clojure -P -M:test
      - run: clj-kondo --lint src test
      - run: cljfmt check src test
      - run: clojure -X:test
```

Two things to add once the suite is real. Property tests through `test.check` catch the `nil` and empty-collection cases hand-written examples miss. And `clojure.spec.alpha/instrument` at a trust boundary turns a bad argument into a spec explanation at the call site instead of a `NullPointerException` six frames down.

## Specs, schemas and data validation

Clojure is dynamically typed and there is no compiler to catch a map with the wrong key, so validation is a boundary concern: describe the data once, check it where it enters the system, and let the interior assume the shape. `clojure.spec.alpha` is in the distribution; Malli is the common third-party alternative and is faster, works in ClojureScript, and produces human-readable errors.

```clojure
(require '[clojure.spec.alpha :as s]
         '[clojure.spec.gen.alpha :as gen])

(s/def ::id      pos-int?)
(s/def ::amount  (s/and number? #(<= 0 % 1e9)))
(s/def ::currency #{:inr :usd :eur})
(s/def ::order   (s/keys :req-un [::id ::amount ::currency]
                         :opt-un [::note]))
(s/def ::note    (s/nilable (s/and string? #(<= (count %) 280))))

(s/valid? ::order {:id 1 :amount 250.0 :currency :inr})   ;=> true
(s/explain-str ::order {:id 1 :amount -5 :currency :inr})
;;=> "In: [:amount] val: -5 fails spec: :user/amount at: [:amount]
;;    predicate: (<= 0 % 1e9)\n"

;; generate examples from the spec — free property-test inputs
(gen/generate (s/gen ::order))
;;=> {:id 42, :amount 3.14, :currency :eur}

;; a function spec, checked at the call site during development only
(s/fdef apply-discount
  :args (s/cat :order ::order :pct (s/and number? #(< 0 % 100)))
  :ret  ::order)
(require '[clojure.spec.test.alpha :as stest])
(stest/instrument `apply-discount)   ; wrap the var; call-time checking
(stest/check `apply-discount)        ; generate args, verify :ret
```

`instrument` is a development tool, not a production guard: it wraps vars, so it costs a call per invocation and it only sees the call sites that resolve through the var. For production, validate explicitly at the edge and return a value that says what was wrong.

Malli expresses the same thing as data, which is why it composes into routes and OpenAPI:

```clojure
(require '[malli.core :as m]
         '[malli.error :as me])

(def Order
  [:map
   [:id       pos-int?]
   [:amount   [:and number? [:>= 0] [:<= 1e9]]]
   [:currency [:enum :inr :usd :eur]]
   [:note     {:optional true} [:maybe [:string {:max 280}]]]])

(m/validate Order {:id 1 :amount 250.0 :currency :inr})   ;=> true
(me/humanize (m/explain Order {:id 0 :amount -5 :currency :gbp}))
;;=> {:id ["should be a positive integer"]
;;    :amount ["should be greater than or equal to 0"]
;;    :currency ["should be one of [:inr :usd :eur]"]}
```

| Concern | `clojure.spec` | Malli |
|---|---|---|
| Where it lives | in `clojure.core` distribution | a dependency, `metosin/malli` |
| Definition form | macros over a global registry | plain data, registrable per schema |
| Error output | `s/explain-str`, terse, aimed at developers | `m/explain` + `malli.error/humanize`, aimed at users |
| Generation | `s/gen`, integrated with `test.check` | `malli.generator`, same idea |
| Beyond validation | function specs, `instrument`, `check` | coercion (`malli.coercion`), transformers, JSON Schema, OpenAPI |
| Cost | slower, reflection-heavy on big maps | noticeably faster; the usual choice in a hot request path |

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `nil` from a missing key | `NullPointerException` deep inside a `->` chain or an interop call | `get` with a default, `some->`, `:or` destructuring at the boundary |
| Holding the head of a lazy seq in a loop | Heap grows until `OutOfMemoryError`, though each item looks small | `doall` per iteration, or `reduce`/`into` with a transducer instead of `map` |
| Lazy seq realised twice | Duplicate HTTP calls or SQL queries, side effects doubled | Bind to a `vec` or `doall` once and reuse the value |
| Chunked realisation of side effects | Effects happen 32 items at a time, or not at all with `for` | `doseq`/`run!` for effects; keep lazy seqs pure |
| Impure `swap!` function | A counter increments twice, a log line appears twice | Keep the function pure; effects after the swap, or `swap-vals!` |
| Blocking inside `go` | Throughput collapses to the pool size; everything parks | `thread`/`future` for blocking work; `<!` only on channel ops |
| `assoc` on `nil` | A map is silently created, hiding the real missing value | Check the value first, or use `(update m k (fnil inc 0))` deliberately |
| Reflection in a hot loop | Milliseconds per call where microseconds are expected | `^String`, `^long`, `^"[Ljava.lang.String;"`; `(set! *warn-on-reflection* true)` |
| `def` inside a function | Global state, races between threads, stale value after reload | `let` locals; state in an atom or a component |
| Non-`recur` recursion | `StackOverflowError` on large input | `recur`, `loop`, or `reduce` |
| `concat` inside a loop | Quadratic work and deeply nested lazy seqs | `into` with `cat`, or `reduce`/transducers |
| Shared mutable Java object | Intermittent wrong results under load | Confine it to one thread, wrap in an `atom`, or copy at the boundary |
| Exception swallowed in a `future` | Work silently never happened | Deref it, or `(deref f 1000 ::timeout)` and handle the value |
| Namespace/path mismatch | `FileNotFoundException: Could not locate my_app/core__init.class` | `my-app.core` lives at `src/my_app/core.clj`; dashes become underscores |
| Redefining a var under a running system | Old closures keep the old function; behaviour differs per call site | `alter-var-root`, or a system library (integrant/mount) that restarts components |
| `count`/`last` on a lazy seq | The whole sequence is realised, often unexpectedly | `count` on a collection; `bounded-count` when you only need "more than n" |
| Big map in one atom, hot updates | `swap!` retries spin, latency spikes under contention | `volatile!` for thread-local accumulation, or batch the swap |
| `=` where `==` was meant | a filter that silently drops every value that arrived as a `Double` | `==` for numbers, `=` for everything else; parse at the boundary so the type is known |
| `Integer/parseInt` on user input | `NumberFormatException` on any malformed value, killing the request | `parse-long`/`parse-double` (1.11) return `nil`; or `(try ... (catch NumberFormatException _ nil))` |
| `into {}` over a seq of non-pairs | `IllegalArgumentException: Don't know how to create ISeq from: Long` | `(into {} (map (juxt :k :v)) xs)` — the pair must be a vector or map entry |
| `sort-by` on a key that can be `nil` | `NullPointerException` inside `compare` | `(sort-by #(or (:k %) 0))`, or `sort-by` on a `[nil? k]` tuple |
| `doseq` used for a value | the body's result is discarded and the caller gets `nil` | `for`/`mapv` for values, `doseq`/`run!` for effects |

## Debugging

The REPL is the debugger, and the loop is: get the system into the failing state once, then evaluate forms against it. `(require 'myapp.db :reload)` recompiles one namespace without losing state; `(in-ns 'myapp.db)` puts you in it. For values, `tap>` sends anything to registered taps and Portal renders a navigable tree of the whole structure — far better than `println` for nested maps.

```clojure
(clojure.repl/pst)                     ; stack trace of *e, the last exception
(clojure.repl/source myapp.db/query)   ; the definition, from source metadata
(clojure.repl/doc myapp.db/query)      ; arglists and docstring
(tap> {:req req :rows rows})           ; to Portal or any registered tap
(clojure.spec.alpha/instrument)        ; validate instrumented fdefs at call time
(set! *warn-on-reflection* true)       ; at the top of the ns, before the defns
(require '[clj-async-profiler.core :as prof])   ; flame graphs from a live REPL
(prof/profile {})                      ; then (prof/serve-files 8080)
```

A Clojure stack trace is a JVM trace with `Caused by` chains, and the frames below yours are `clojure.lang.LazySeq` and `AFn` machinery — the useful frame is the first one in your namespace, and the deepest `Caused by` is usually the real exception. Lazy seqs destroy provenance: by the time a seq throws, the code that created it has returned, so the trace shows `LazySeq.invoke` rather than your function. That is why `doall` at boundaries makes traces readable.

The three tells: `NullPointerException` at an interop call means a `nil` travelled through a `->` chain — find the first `get` that could be missing; `ArityException: Wrong number of args (2) passed to: myapp.db/query` means the call site disagrees with the definition, usually after a refactor; `IllegalArgumentException: Don't know how to create ISeq from: java.lang.Long` means a non-collection reached a seq function, typically a map passed where its `:rows` was meant.

Since 1.10 the top-level error report also names the phase — `:read-source`, `:macroexpansion`, `:compile-syntax-check`, `:compilation`, `:compile-files`, `:init`, `:eval` — which tells you whether the failure is a reader problem, a macro problem, or an ordinary runtime exception before you read a single frame.

A session for the bug that only happens in production, where the exception has already been swallowed by a `future`:

```clojure
;; the symptom: a job reports success and writes nothing
user=> (def f (future (process! batch)))
#'user/f
user=> (deref f 2000 ::timeout)
::timeout
;; the future is still running, or died silently. Ask it directly:
user=> (deref f 5000 ::timeout)
Execution error (ExceptionInfo) at myapp.jobs/process! (jobs.clj:88).
Batch rejected
user=> (ex-data *e)
{:row 41 :reason :missing-account}
;; now find where it was thrown, with the frames that matter
user=> (require '[clojure.stacktrace :as st])
user=> (st/print-cause-trace *e 12)
```

`(deref f timeout default)` is the whole fix for the "work silently never happened" class: an exception thrown inside a `future` is re-thrown on deref, but only if somebody derefs. `(future ...)` returns a value nobody looks at, so the failure disappears.

For a wrong value rather than an exception, bisect the pipeline instead of printing inside it:

```clojure
;; thread-first through a debugging macro of your own
(defmacro spy [x] `(let [v# ~x] (tap> v#) v#))
(->> rows (map :amount) (spy) (filter pos?) (reduce +))
;; Portal now holds every intermediate value, browsable, without touching stdout

;; or step it manually, which is faster than a debugger for pure functions
user=> (def amounts (map :amount rows))
user=> (take 3 amounts)
(250.0 nil -5)
user=> (count (filter nil? amounts))
1
```

The `nil` in the input is the whole bug: `(pos? nil)` throws, and the earlier `(filter pos?)` was silently a `(map identity)` because the predicate was `(comp not nil?)`-shaped in a different version of the code. `clojure.repl/source` on the predicate confirms it in one call.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `NullPointerException` | `nil` reached an interop call or a `.method` on a nil | Walk the `->` chain; add `some->` or a default at the boundary |
| `ArityException: Wrong number of args (2) passed to: myapp/f` | Call site and definition disagree | Check the arglist with `(doc ...)`; look for a stale `defn` after reload |
| `IllegalArgumentException: Don't know how to create ISeq from: java.lang.Long` | A non-seq value reached `map`/`first`/`seq` | Pass the collection, not the map that contains it |
| `ClassCastException: class java.lang.Long cannot be cast to class clojure.lang.IFn` | Something that is not a function is in call position, often a shadowed name | Find the local that shadows the function |
| `CompilerException ... Unable to resolve symbol: foo` | Typo, missing `require`, or wrong namespace | `:require` it with an alias and use the alias |
| `FileNotFoundException: Could not locate my_app/core__init.class` | Namespace and file path disagree, or the path is not on the classpath | `my-app.core` must be `src/my_app/core.clj`; check `:paths` |
| `Syntax error reading source at ... EOF while reading` | Unbalanced parentheses, or an incomplete `#` reader form | Reindent the form; use structural editing |
| `StackOverflowError` | Deep non-`recur` recursion, or an infinite lazy seq being realised | `recur`/`reduce`; `(take n)` before realising |
| `OutOfMemoryError: GC overhead limit exceeded` | A lazy seq is held by its head, or a huge result is realised | `doall` per iteration, stream with `reduce`, raise `-Xmx` only as a stopgap |
| `ExceptionInfo ... {:reason ...}` | Your own `ex-info`; the data is in `ex-data` | `(ex-data e)` and read the map, not the message |
| `IllegalStateException: Attempting to call unbound fn` | A `declare`d var was never defined, or load order is wrong | Define it, or fix the `require` order |
| `ConcurrentModificationException` | A Java collection was mutated while being iterated | Copy it, or use a Clojure persistent collection |
| `IndexOutOfBoundsException` from `nth` | The collection is shorter than assumed | `get` with a default, or `(nth coll i nil)` |
| `Execution error ... clojure.lang.ArityException` from `-X` | The `:exec-fn` was called with a map the function does not accept | Make the fn take a single map, or pass `:exec-args` |
| `ArityException: Wrong number of args (2) passed to: myapp.core/f` | a call with the wrong count, often through `apply` or a redefined var | check the `defn` arities; `(doc f)` prints them |
| `ClassCastException: clojure.lang.PersistentArrayMap cannot be cast to clojure.lang.IFn` | a map used where a function is expected — usually a missing `#` on a lambda | add the `#`, or use `(fn [x] ...)` |
| `Unable to resolve symbol: x in this context` | a typo, or a form evaluated in the wrong namespace | `(in-ns 'the.right.ns)` and `require` the defining namespace |
| `EOF while reading` | unbalanced parentheses or a string left open | `clj-kondo --lint` names the line; most editors show the imbalance live |
| `StackOverflowError` | non-tail recursion, or infinite recursion through `map` over a self-referential lazy seq | `recur`, `loop`, or `reduce` |

## Performance

The cost is in allocation and in crossing the JVM boundary, not in Clojure's dispatch. Persistent updates allocate path nodes, lazy pipelines allocate a seq cell per element per stage, boxed numbers allocate on every arithmetic op, and reflection turns a field access into a lookup. Startup (about a second for the JVM plus `clojure.core`) dominates anything short-lived.

1. **Measure with criterium, never `time`.** JIT warm-up and dead-code elimination make a single `time` meaningless, and criterium reports the confidence interval you need to know whether a change is real.
2. **Turn on `*warn-on-reflection*` and hint every interop call on a hot path.** Usually the largest single win in code that touches Java APIs.
3. **Replace chained lazy seqs with transducers or `reduce`** in hot paths: `(into [] (comp (map f) (filter g)) coll)` allocates no intermediate sequences.
4. **Use `transient` for building large collections in a loop**, then `persistent!` once. `conj` in a loop on a persistent vector is fine; `assoc` in a loop on a large map is not.
5. **Reach for primitive arrays, `^long` hints and `(set! *unchecked-math* :warn-on-boxed)`** in numeric kernels. Boxed math is the difference between a tight loop and an allocation storm.
6. **Index vectors with `nth`**, not `first`/`rest` walks: `nth` on a vector is log32, on a seq it is linear.
7. **Fix startup separately.** AOT for the uberjar, `-XX:+UseSerialGC` and a small `-Xmx` for short-lived jobs, or Babashka for CLI scripts where a second of JVM boot is the whole runtime.

The wasted effort is `pmap`. It exists, it is bounded by a pool tied to the core count, and for anything that is not already a large CPU-bound collection it adds coordination cost and reorders results — people reach for it to "parallelise" a loop dominated by one slow call, where a `future` per slow call is what they wanted. The second wasted effort is raising `-Xmx` to fix an `OutOfMemoryError` caused by holding a lazy seq's head: it buys ten more minutes at ten times the heap.

Boxing is the first thing to look for, because Clojure arithmetic on primitive-looking values goes through `java.lang.Long` unless the compiler can prove otherwise. `(set! *unchecked-math* :warn-on-boxed)` makes the compiler warn at every call site where it boxes, which is the single most useful performance flag in the language; `:warn-on-reflection` catches the other half of the problem. With both on, a hot loop usually collapses to `^long` hints plus `unchecked-add`/`unchecked-multiply`.

Measure with criterium, never with `time`. `(time ...)` measures one run, includes class loading and JIT warmup, and is wrong by an order of magnitude in either direction:

```clojure
(require '[criterium.core :as crit])
(crit/quick-bench (tally ["README.md"]))   ; 6 samples, ~1 s, for iterating
(crit/bench (tally ["README.md"]))         ; proper statistics, mean and percentiles
;; Execution time mean : 412.884 µs
;; Execution time standard deviation : 6.1 %
```

For allocation and GC, Java Flight Recorder (`-XX:StartFlightRecording=duration=60s,filename=app.jfr`) gives an allocation profile by class, which is what tells you whether the cost is boxed longs or retained seqs. `clj-async-profiler/profile` from a live REPL produces a flame graph in `./profiler/` without restarting anything.

## Security

- **`read-string` on untrusted input.** It honours `*read-eval*`, so `#=(...)` in the payload is arbitrary code execution. Use `clojure.edn/read-string` and keep `*read-eval*` bound to false in production.
- **`eval` of data from a request.** Same class of bug with a friendlier name. Model the operation as a data DSL interpreted by your own functions; if you truly must evaluate untrusted code, do it in a separate process.
- **SQL built by string concatenation into `next.jdbc`.** Use `?` placeholders and a params vector, or `:params` in a map query — the driver escapes them, string building never does.
- **Java deserialisation of untrusted bytes.** `ObjectInputStream` on attacker-controlled bytes gives gadget-chain RCE. Use EDN, JSON or Transit for anything crossing a trust boundary.
- **Ring session and CSRF defaults left alone.** Set `:secure true` and `:same-site :lax` on the session cookie, and add `ring.middleware.anti-forgery` to any state-changing endpoint.
- **TLS verification disabled to make a call work.** `:insecure? true` in clj-http, or a `TrustManager` that accepts everything, converts every outbound call into a MITM target. Fix the trust store instead.
- **ClojureScript DOM injection.** Reagent hiccup escapes text, so `[:div user-input]` is safe and `:dangerouslySetInnerHTML` is not; sanitise HTML before it goes anywhere near it.
- **Secrets in logs and in `resources/`.** `(log/info (pr-str req))` writes auth headers and cookies to disk. Redact at the logging boundary and read secrets from the environment.

## Interop and FFI

The JVM is the FFI. Everything you would reach for a C library to do has a Java implementation, and when it does not, you call it through JNI or Panama — from Java, not from Clojure.

```clojure
;; Call a Java method. The hint removes reflection; the interop form is a macro.
(let [sb ^StringBuilder (StringBuilder.)]
  (.append sb "hello")
  (.append sb " world")
  (.toString sb))                     ;=> "hello world"

;; Static call and a constant.
(Math/pow 2 10)                       ;=> 1024.0
Math/PI                               ;=> 3.141592653589793

;; Import once at the top of the ns, then use the short name.
(import '[java.time Instant Duration])
(Instant/now)
(Duration/ofSeconds 30)
```

Implementing a Java interface without a class is what `reify` and `proxy` are for, and the difference matters: `reify` is compiled, fast and cannot be changed after compilation; `proxy` is dynamic and slower but works for classes as well as interfaces.

```clojure
(def closeable
  (reify java.lang.AutoCloseable
    (close [_] (println "closed"))))

(with-open [c closeable] :body)       ; prints "closed" on exit
```

`gen-class` is the other direction — a real JVM class with a `main`, needed only when a framework requires a class name. It needs AOT, so it belongs in the uberjar build, not in the REPL:

```clojure
(ns myapp.Main
  (:gen-class :main true))

(defn -main [& args] ...)
```

For native libraries, prefer an existing binding (`clojure-jna`, `dtype-next`, `tech.ml.dataset` for the columnar stack) over hand-written JNI. When you do write one, remember the boundary is where Clojure's laziness meets Java's eagerness: never hand a lazy seq to a Java API that iterates twice.

## Ecosystem and libraries

Clojure's library culture is small-library-shaped: most of the ecosystem is a function library with no framework and no inversion of control, and you assemble the pieces. Dependencies come from Maven Central and Clojars; `deps.edn` is the manifest and there is no lock file, so a `:mvn/version` is the pin and a git dependency must carry `:git/sha`.

| Layer | The common choice | Why people pick it |
|---|---|---|
| HTTP server | `ring/ring-jetty-adapter`, `http-kit`, `pedestal` | Ring's handler is a function of a request map, so a route is testable without a socket |
| Routing | `reitit`, `compojure`, `bidi` | Reitit routes are data and generate a reverse router and a Swagger document |
| JSON | `cheshire`, `metosin/jsonista`, `org.clojure/data.json` | Cheshire is the default; jsonista is faster via Jackson streaming |
| Serialisation over the wire | `com.cognitect/transit-clj` | Preserves Clojure types — keywords, sets, dates — across the boundary |
| SQL | `com.github.seancorfield/next.jdbc`, `honeysql` / `honey.sql` | `next.jdbc` returns plain maps; HoneySQL builds SQL as data you can compose and test |
| Systems and lifecycle | `integrant`, `com.stuartsierra/component`, `mount` | Start order and shutdown are explicit instead of a global `def` |
| Async | `core.async`, `manifold`, `missionary` | Channels for pipelines and backpressure; Manifold when you are already on Aleph |
| Logging | `com.taoensso/timbre`, `mulog`, `clojure.tools.logging` | Timbre is data-first; tools.logging is the SLF4J-compatible choice for libraries |
| Testing | `kaocha`, `test.check`, `matcher-combinators`, `eftest` | Kaocha for suites and watch mode; `test.check` for generated inputs |
| Build | `tools.build`, `depstar`, `uberjar` via `lein` | `tools.build` is plain Clojure called through `-T`, no plugin API |
| Scripting | Babashka, `babashka.process`, `babashka.cli` | Native binary, ~10 ms startup, the whole `clojure.core` you use in scripts |
| Frontend | ClojureScript with `shadow-cljs` or `figwheel-main`, `reagent`, `re-frame` | Shadow-cljs owns the build; Reagent is React with atoms instead of state containers |

Two ecosystem facts worth knowing before you commit. **The dependency graph is deep and Maven-shaped**, so a conflict resolves to the newest version and surfaces as a `NoSuchMethodError` at run time rather than a build failure — run `clojure -Stree` and look for a library appearing twice at different versions. **Clojars has no gatekeeping** beyond an account, so a group name is not a trust signal; pin a `:git/sha` or a `:mvn/version` and read the source of anything small enough to read.

Libraries that have been abandoned are still installed by transitive dependencies and still work, which is the JVM's virtue and its trap: `clojure.java.jdbc` is superseded by `next.jdbc`, `clj-time` by `java.time` through `clojure.java-time` or plain interop, `cheshire`'s custom encoders by `jsonista`'s mappers. None of them is broken; all of them are what you will find in a 2016 codebase. Check the current release of anything you add rather than trusting a tutorial's version.

## Where it hurts at scale

- **Startup time is a hard floor.** A JVM plus `clojure.core` is roughly a second before your first line runs. Serverless, CLI tools and short batch jobs pay it every invocation. Answers, in order of intrusiveness: `:direct-linking` in the uberjar, AOT compilation, a CDS/AppCDS archive, or Babashka if the program is a script.
- **Nothing is checked until it runs.** A renamed key, a wrong arity in an unexercised branch, a `nil` in a rarely hit path — all of it is a production exception. The mitigation is not a type system bolted on, it is a test suite that covers `nil`, empty collections and one error case per public function, plus spec or Malli at the trust boundaries.
- **The stack trace tells you about the seq, not the code.** Lazy pipelines lose provenance. `doall` at boundaries and transducers in hot paths are as much a debugging decision as a performance one.
- **Var indirection.** Every `defn` call goes through a var unless you use `:direct-linking`, which is why production can be measurably faster than the REPL. The trade is that redefinition no longer takes effect.
- **Memory is a function of what you hold.** A 10 GB file is fine streamed with `line-seq` and fatal `slurp`ed. The `OutOfMemoryError` is almost always a retained head, not an undersized heap.
- **Dependency conflict resolution is "newest wins".** tools.deps picks the newest version of each lib across the tree, and when that is wrong you need `:override-deps` or `:exclusions` — a Maven problem wearing a Clojure hat.
- **The `go` pool is not a thread pool.** A single blocking call inside a `go` block parks a thread that a thousand others needed. Audit `go` blocks for IO the way you would audit a lock.
- **Team onboarding is the real cost.** Macros mean the language you read is not the language the compiler sees; that is a strength and a hiring constraint. Budget for it.
- **Startup is a product decision.** A JVM boot plus `clojure.core` is roughly a second, which is fine for a service and wrong for a CLI. The options are AOT plus `:direct-linking` for a smaller, faster-starting uberjar, `-XX:TieredStopAtLevel=1` plus `-Xshare:auto` for short-lived processes, or Babashka for anything script-shaped. Choose before the tool is in users' hands.
- **The REPL and production diverge unless you engineer against it.** Anything held in a `def` that the running system mutated is invisible to a restart, and anything that only works because a namespace was reloaded in a particular order fails on a clean boot. The discipline is one system map, started by a function, with no state anywhere else — then `(reset)` in development and the real start in production run the same code path.

## Style and conventions

The community style guide is the baseline, `cljfmt` enforces the mechanical half of it, and `clj-kondo` catches the rest. Commit both configurations so a diff shows a change in behaviour and not a change in whitespace.

```clojure
;; naming: kebab-case everywhere; ? for predicates, ! for mutation
(defn valid-order? [o] ...)
(defn reset-cache! [] ...)
(def ^:private retry-limit 3)
(defn- helper-only-in-this-ns [] ...)

;; namespace form: :require with :as, sorted, one per line, :refer sparingly
(ns myapp.orders
  "Order intake. Public fns: place!, cancel!, find."
  (:require [clojure.string :as str]
            [myapp.db :as db])
  (:import (java.time Instant)))

;; threading: ->> when the value is the last argument, -> when it is the first
(->> rows (map :amount) (filter pos?) (reduce +))
(-> conn (db/insert :orders row) (db/one))

;; let over do; bind the intermediate, name it, then use it twice
(let [subtotal (reduce + (map :amount items))
      tax      (* subtotal 0.18)]
  {:subtotal subtotal :tax tax :total (+ subtotal tax)})

;; destructure at the boundary, not in the middle
(defn render [{:keys [id amount currency] :or {currency :inr}}] ...)

;; data literals beat constructors
{:id 1 :tags #{:a :b} :when #inst "2026-12-22T00:00:00.000-00:00"}
```

| Rule | Reason |
|---|---|
| 80–100 column lines | the language is dense; long lines hide the shape of a form |
| One binding per `let` line, aligned | a diff then shows one changed binding, not the whole vector |
| `defn-` for anything not part of the namespace's contract | it documents intent and clj-kondo flags cross-namespace use |
| No `def` inside a function | it is a global, it races, and it survives reloads with the old value |
| `#_` to comment out a form, `(comment ...)` for a scratchpad block | both are read by tooling; `#_` actually removes the form |
| `cond` over nested `if`; `condp` or `case` for a dispatch on a constant | `case` is a hash jump on compile-time constants and warns on a missing default |
| Docstring on every public var, first line a complete sentence | `(doc f)` and `cljdoc` both read only that string |
| `:pre`/`:post` for local invariants, specs at boundaries | conditions are free in production with `*assert*` off |
| No `eval` in library code | it re-enters the compiler, cannot be AOT-compiled, and defeats every static check |

## Review checklist

1. No `nil` propagates silently: defaults and `:or` destructuring sit at the boundary, not scattered through the middle.
2. Every lazy seq that escapes its scope is realised (`doall`/`vec`), and no loop holds the head of a seq it consumes.
3. Side effects are in `doseq`/`run!`, not in `map`/`for`/`filter`.
4. `swap!` functions are pure; state lives in atoms/refs and is passed explicitly rather than in a rebindable `def`.
5. No blocking call inside a `go` block; blocking work is on `thread`, `future` or a named executor.
6. `*warn-on-reflection*` is on for the namespace and there are no reflection warnings on hot paths.
7. `clj-kondo --lint` and `cljfmt check` are clean, and both run in CI.
8. Namespace names match paths, and `dev/`/`test/` are on aliases rather than `:paths`.
9. `clojure.edn/read-string`, not `read-string`, wherever data comes from outside.
10. Public functions at a trust boundary have a spec or Malli schema, and it is instrumented in tests.
11. Every `future`/`promise` is dereferenced somewhere, with a timeout and an error path.
12. Tests cover `nil`, empty collections and one error case per public function.
13. Every boundary — HTTP handler, queue consumer, config loader, file parser — validates its input with a spec or a schema and returns a described error, rather than letting a `nil` travel inward.
14. No lazy seq escapes the scope that owns its source; anything returned from a `with-open` block or stored in a map is `doall`ed or `vec`ed first.
15. `*warn-on-reflection*` and `*unchecked-math* :warn-on-boxed` are enabled in the dev alias, and the build fails on any new warning.

## Primary sources and version checks

These are primary documentation and release entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee or security behaviour, check the exact version used by the target project and record the version and date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [Clojure downloads and current release versions](https://clojure.org/releases/downloads)
- [Clojure reference documentation](https://clojure.org/reference/documentation)
- [deps.edn Reference](https://clojure.org/reference/deps_edn)
- [tools.build Guide](https://clojure.org/guides/tools_build)
- [Transducers](https://clojure.org/reference/transducers)
- [Clojure changelog and release notes](https://github.com/clojure/clojure/blob/master/changes.md)
- [tools.deps and the Clojure CLI](https://clojure.org/reference/clojure_cli)
