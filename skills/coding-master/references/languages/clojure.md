# Clojure

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Functional Lisp over persistent data; dynamically typed, with `clojure.spec` or Malli contracts as opt-in validation |
| Runtime or VM | JVM (also ClojureScript on JS engines, Babashka on GraalVM native-image for scripts) |
| Package and build tool | `deps.edn` with the `clojure` CLI (tools.deps); Leiningen still common; `tools.build` for artefacts |
| Test runner | `clojure.test` driven by `clojure -X:test` (cognitect test-runner alias) or `lein test`; kaocha for suites |
| Linter | clj-kondo (`clj-kondo --lint src test`) |
| Formatter | cljfmt (`cljfmt fix src`); zprint for data-shaped printing |
| Debugger | the REPL itself, `tap>` with Portal, `(clojure.repl/pst)`, JDWP attach on port 5005 |
| Profiler | criterium for benchmarks, clj-async-profiler for flame graphs, JFR for allocation and GC |

## Snapshot

Clojure is a Lisp on the JVM whose core data structures — list, vector, map, set — are immutable and persistent, implemented as tries with structural sharing, so `assoc` on a 10k-entry map allocates a path of about log32(n) nodes and leaves the original usable. Values are immutable; identity and time are explicit, which is the reason for the reference types: `atom` for uncoordinated synchronous change, `ref` with `dosync` for coordinated transactional change (STM), `agent` for asynchronous change, plus `future`, `promise`, `delay` and core.async channels. Type checking is dynamic, and the compiler is really a macro expander: `defmacro` runs at compile time against your own code as data.

Concurrency is JVM threads underneath — `future`, `pmap` and `send-off` run on a cached pool, `go` blocks are compiled into a parked state machine on a fixed pool, so blocking IO inside `go` starves it. Startup costs about a second because the runtime boots the JVM and loads `clojure.core`; Babashka exists to remove that for scripts and CLI tasks. It is used today for data pipelines and ETL, backend services (Nubank, Walmart, CircleCI, Metabase), financial and trading systems, and increasingly for scripting with Babashka and for the frontend through ClojureScript.

## Project structure

```
myapp/
  deps.edn                  deps, aliases (:dev, :test, :build), :paths
  bb.edn                    Babashka tasks, optional
  build.clj                 tools.build script for jar/uberjar
  src/
    myapp/core.clj          namespace myapp.core  (dashes become underscores in the path)
    myapp/db.clj
  test/
    myapp/core_test.clj     mirrors src, on the :test alias classpath
  dev/
    user.clj                REPL-only helpers, :dev alias only, never shipped
  resources/                files on the classpath (config, templates, static)
  .clj-kondo/config.edn     linter configuration
```

Beginners break the namespace-to-path rule first: `myapp.core` must live at `src/myapp/core.clj` and `my-app.core` at `src/my_app/core.clj`, and a mismatch produces a `FileNotFoundException: Could not locate ...` rather than anything about names. Second, `dev/` and `test/` get put on the main `:paths` instead of into aliases, so test helpers and dev-time servers end up in the uberjar. Third, `.cpcache/` and `target/` get committed, and `resources/` gets used for things that are code.

## Toolchain

```bash
# create: deps-new, installed once as a tool named `new`
clojure -Ttools install-latest :lib io.github.seancorfield/deps-new :as new
clojure -Tnew app :name myorg/myapp

# dependencies (deps.edn is the source of truth)
clojure -P                     # download everything without running anything
clojure -Stree                 # resolved dependency tree
clojure -X:deps list           # versions of everything on the classpath
clojure -M:dev                 # REPL with the :dev alias
clojure -M -m myapp.core       # run -main
clojure -M:dev -i dev/user.clj # REPL with your helpers loaded

# build and package (tools.build in build.clj)
clojure -T:build jar
clojure -T:build uber
clojure -T:build ci             # tests plus the AOT-compiled uberjar

# test
clojure -X:test                # cognitect test-runner under the :test alias
clojure -X:test :nses '[myapp.core-test]'
lein test                      # if the project is Leiningen

# lint and format
clj-kondo --lint src test
cljfmt check src test
cljfmt fix src test

# debug
clojure -J-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005 -M:dev
```

Leiningen equivalents, for projects that still use it:

```bash
lein new app myapp
lein deps
lein test
lein run
lein uberjar
lein cljfmt fix
lein eastwood
```

A `deps.edn` alias is what makes the commands above work; the shape for tests and build:

```clojure
{:paths ["src" "resources"]
 :deps  {org.clojure/clojure {:mvn/version "1.12.0"}}
 :aliases
 {:dev  {:extra-paths ["dev"]}
  :test {:extra-paths ["test"]
         :extra-deps  {io.github.cognitect-labs/test-runner
                       {:git/tag "v0.5.1" :git/sha "dfb30dd"}}
         :main-opts   ["-m" "cognitect.test-runner"]
         :exec-fn     cognitect.test-runner.api/test}
  :build {:deps       {io.github.clojure/tools.build {:mvn/version "0.10.5"}}
          :ns-default build}}}
```

## Idioms that matter

- Keep data in maps and functions over them. A "record" is a map with a documented key set, and `select-keys`, `update`, `merge` and destructuring then work without a class per concept.
- `nil` is not `false`. `(if nil ...)` and `(if false ...)` behave alike but `(get m :k)` returning `nil` is indistinguishable from absent — use `contains?` when presence matters, and `get` with a default at boundaries.
- Default at the boundary, not in the middle. Destructure with `:or`, `(get m :k default)` and `(or x ::none)` once, at the edge where data enters; internal code can then assume shape.
- Use `recur`, not the function name, for loops. `recur` is a jump and cannot overflow the stack; calling your own name from the tail position in a `fn` is a StackOverflowError waiting for the one input that is big.
- Prefer `reduce` and transducers to `map`/`filter`/`concat` chains in a pipeline that crosses a boundary. Transducers remove the intermediate seqs and are the honest answer when profiling shows allocation.
- `doall` or `vec` when a lazy seq escapes. A lazy seq returned from a `with-open` block, or dereferenced after its source changed, produces "stream closed" bugs that look impossible.
- Never put side effects in a lazy seq. Realisation is chunked at 32 elements, so `(map println ...)` can print 32 lines before you ask for one, and `(for ...)` does nothing at all until consumed — `doseq` and `run!` exist for effects.
- `swap!` functions must be pure. `swap!` may retry the function, so a side effect inside it can run several times; use `swap-vals!` when you need old and new, and do the effect after.
- Keep mutable state in one place and pass it explicitly. A `def` rebindable at runtime plus a `defn` closing over the old value is the classic REPL-vs-production divergence; prefer a component/system map.
- Do not block inside `go`. The `go` pool is sized to cores and a parked block is not a thread; blocking IO belongs in `thread`, `future` or a dedicated executor.
- Type-hint interop and keep `*warn-on-reflection*` on. Reflection resolves a method by name at every call; one hint turns a hot loop from milliseconds into microseconds.
- `clojure.edn/read-string` for data, never `read-string`. `read-string` honours `*read-eval*` and will evaluate `#=(...)` in whatever you feed it.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `nil` from a missing key | NullPointerException deep inside a `->` chain or an interop call | `get` with a default, `some->`, `:or` destructuring at the boundary |
| Holding the head of a lazy seq in a loop | Heap grows until OutOfMemoryError, though each item looks small | `doall` per iteration, or `reduce`/`into` with a transducer instead of `map` |
| Lazy seq realised twice | Duplicate HTTP calls or SQL queries, side effects doubled | Bind to a `vec` or `doall` once and reuse the value |
| Chunked realisation of side effects | Effects happen for 32 items at a time, or not at all with `for` | `doseq`/`run!` for effects; keep lazy seqs pure |
| Impure `swap!` function | A counter increments twice, a log line appears twice | Keep the function pure; effects after the swap, or `swap-vals!` |
| Blocking inside `go` | Throughput collapses to the pool size; everything parks | `thread`/`future` for blocking work, `<!` only on channel ops |
| `assoc` on `nil` | A map is silently created, the real missing value hidden | Check the value first, or use `(update m k (fnil inc 0))` deliberately |
| Reflection in a hot loop | Milliseconds per call where microseconds are expected | `^String`, `^long`, `^"[Ljava.lang.String;"` hints; `(set! *warn-on-reflection* true)` |
| `def` inside a function | Global state, races between threads, stale value after reload | `let` locals; state in an atom or a component |
| Non-`recur` recursion | StackOverflowError on large input | `recur`, `loop`, or `reduce` |
| `concat` inside a loop | Quadratic work and deeply nested lazy seqs | `into` with `cat`, or `reduce`/transducers |
| `apply concat` on a big collection | Slow, or an argument-list/stack blowup | `(into [] cat coll)` |
| Shared mutable Java object | Intermittent wrong results under load | Confine it to one thread, wrap in an `atom`, or copy at the boundary |
| Exception swallowed in a `future` | Work silently never happened | Deref it, or `(deref f 1000 ::timeout)` and handle the value |
| Namespace/path mismatch | `FileNotFoundException: Could not locate my_app/core__init.class` | `my-app.core` lives at `src/my_app/core.clj`; dashes become underscores |
| Redefining a var under a running system | Old closures keep the old function; behaviour differs per call site | `alter-var-root`, or a system library (integrant/mount) that restarts components |
| `count`/`last` on a lazy seq | The whole sequence is realised, often unexpectedly | `count` on a collection; `bounded-count` when you only need "more than n" |
| Big map in one atom, hot updates | `swap!` retries spin, latency spikes under contention | `volatile!` for thread-local accumulation, batch the swap |

## Debugging

The REPL is the debugger, and the loop is: get the system into the failing state once, then evaluate forms against it. `(require 'myapp.db :reload)` recompiles one namespace without losing state; `(in-ns 'myapp.db)` puts you in it. For values, `tap>` sends anything to registered taps and Portal renders a navigable tree of the whole structure — far better than `println` for nested maps.

```clojure
(clojure.repl/pst)                     ; stack trace of *e, the last exception
(clojure.repl/source myapp.db/query)   ; the definition, from source metadata
(clojure.repl/doc myapp.db/query)      ; arglists and docstring
(tap> {:req req :rows rows})           ; to Portal or any tap
(clojure.spec.alpha/instrument)        ; validate instrumented fdefs at call time
(set! *warn-on-reflection* true)       ; at the top of the ns, before the defns
(require '[clj-async-profiler.core :as prof])   ; flame graphs from a live REPL
```

A Clojure stack trace is a JVM trace with `Caused by` chains, and the frames below yours are `clojure.lang.LazySeq`/`AFn` machinery — the useful frame is the first one in your namespace, and the deepest `Caused by` is usually the real exception. Lazy seqs destroy provenance: by the time a seq throws, the code that created it has returned, so the trace shows `LazySeq.invoke` rather than your function. That is why `doall` at boundaries makes traces readable.

The three tells: `NullPointerException` at an interop call means a `nil` travelled through a `->` chain — find the first `get` that could be missing; `ArityException: Wrong number of args (2) passed to: myapp.db/query` means the call site disagrees with the definition, usually after a refactor; `IllegalArgumentException: Don't know how to create ISeq from: java.lang.Long` means a non-collection reached a seq function, typically a map passed where its `:rows` was meant.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `NullPointerException` | `nil` reached an interop call or a `.method` on a nil | Walk the `->` chain; add `some->` or a default at the boundary |
| `ArityException: Wrong number of args (2) passed to: myapp/f` | Call site and definition disagree | Check the arglist with `(doc ...)`; look for a stale `defn` after reload |
| `IllegalArgumentException: Don't know how to create ISeq from: java.lang.Long` | A non-seq value was passed to `map`/`first`/`seq` | Pass the collection, not the map that contains it |
| `ClassCastException: class java.lang.Long cannot be cast to class clojure.lang.IFn` | Something that is not a function is in call position, often a shadowed name | Find the local that shadows the function |
| `CompilerException ... Unable to resolve symbol: foo` | Typo, missing `require`, or wrong namespace | `:require` it with an alias and use the alias |
| `FileNotFoundException: Could not locate my_app/core__init.class` | Namespace and file path disagree, or the path is not on the classpath | `my-app.core` must be `src/my_app/core.clj`; check `:paths` |
| `Syntax error reading source at ... EOF while reading` | Unbalanced parentheses, or a `#` reader form that is incomplete | Reindent the form; use structural editing |
| `StackOverflowError` | Deep non-`recur` recursion, or an infinite lazy seq being realised | `recur`/`reduce`; `(take n)` before realising |
| `OutOfMemoryError: GC overhead limit exceeded` | A lazy seq is being held by its head, or a huge result is realised | `doall` per iteration, stream with `reduce`, raise `-Xmx` only as a stopgap |
| `ExceptionInfo ... {:reason ...}` | Your own `ex-info`; the data is in `ex-data` | `(ex-data e)` and read the map, not the message |
| `IllegalStateException: Attempting to call unbound fn` | A `declare`d var was never defined, or load order is wrong | Define it, or fix the `require` order |
| `ConcurrentModificationException` | A Java collection was mutated while being iterated | Copy it, or use a Clojure persistent collection |
| `IndexOutOfBoundsException` from `nth` | The collection is shorter than assumed | `get` with a default, or `(nth coll i nil)` |
| `IllegalArgumentException: No value supplied for key: :foo` (from `hash-map`/`assoc`) | An odd number of forms reached a map constructor | Find the missing value; usually a `nil` filtered out of an argument list |

## Performance

The cost is in allocation and in crossing the JVM boundary, not in Clojure's dispatch. Persistent updates allocate path nodes, lazy pipelines allocate a seq cell per element per stage, boxed numbers allocate on every arithmetic op, and reflection turns a field access into a lookup. Startup (about a second for the JVM plus `clojure.core`) dominates anything short-lived.

1. Measure with criterium, never `time`. JIT warm-up and dead-code elimination make a single `time` meaningless, and criterium reports the confidence interval you need to know whether a change is real.
2. Turn on `*warn-on-reflection*` and hint every interop call on a hot path. This is usually the largest single win in code that touches Java APIs.
3. Replace chained lazy seqs with transducers or `reduce` in hot paths: `(into [] (comp (map f) (filter g)) coll)` allocates no intermediate sequences.
4. Use `transient` for building large collections in a loop, then `persistent!` once — `conj` in a loop on a persistent vector is fine, but `assoc` in a loop on a large map is not.
5. Reach for primitive arrays and `^long` hints plus `(set! *unchecked-math* :warn-on-boxed)` in numeric kernels; boxed math is the difference between a tight loop and an allocation storm.
6. Index vectors with `nth`, not `first`/`rest` walks: `nth` on a vector is log32, on a seq it is linear.
7. Fix startup separately: AOT for the uberjar, `-XX:+UseSerialGC -Xmx` tuning for short-lived jobs, or Babashka for CLI scripts where a second of JVM boot is the whole runtime.

The wasted effort is `pmap`. It exists, it is bounded by a pool tied to the core count, and for anything that is not already a large CPU-bound collection it adds coordination cost and reorders results — people reach for it to "parallelise" a loop that is dominated by one slow call, where a `future` per slow call is what they wanted.

## Security

- `read-string` on untrusted input. It honours `*read-eval*`, so `#=(...)` in the payload is arbitrary code execution. Use `clojure.edn/read-string` and keep `*read-eval*` bound to false in production.
- `eval` of data from a request. Same class of bug with a friendlier name. Model the operation as a data DSL interpreted by your own functions; if you truly must evaluate untrusted code, do it in a separate process.
- SQL built by string concatenation into `next.jdbc`/`clojure.java.jdbc`. Use `?` placeholders and a params vector, or `:params` in a map query — the driver escapes them, string building never does.
- Java deserialisation of untrusted bytes. `ObjectInputStream` on attacker-controlled bytes gives gadget-chain RCE. Use EDN, JSON or Transit for anything crossing a trust boundary.
- Ring session and CSRF defaults left alone. Set `:secure true`, `:same-site :lax` on the session cookie, and add `ring.middleware.anti-forgery` to any state-changing endpoint.
- TLS verification disabled to make a call work. `:insecure? true` in clj-http, or a `TrustManager` that accepts everything, silently converts every outbound call into a MITM target. Fix the trust store instead.
- ClojureScript DOM injection. Reagent hiccup escapes text, so `[:div user-input]` is safe and `:dangerouslySetInnerHTML` is not; sanitise HTML before it goes anywhere near it.
- Secrets in logs and in `resources/`. `(log/info (pr-str req))` writes auth headers and cookies to disk. Redact at the logging boundary and read secrets from the environment.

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

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://clojure.org/reference/documentation](https://clojure.org/reference/documentation)
