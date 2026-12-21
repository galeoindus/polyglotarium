# Gleam

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Functional, statically typed with full inference; no typeclasses, no `null`, exhaustive `case`, `Result` for errors |
| Runtime or VM | BEAM (Erlang VM) or JavaScript (Node, Deno, Bun) — chosen per package |
| Package and build tool | `gleam` CLI (Rust) + Hex; `gleam.toml` + locked `manifest.toml` |
| Test runner | `gleam test`, which calls `main` in `<package>_test`; `gleeunit` by default |
| Linter | None official; compiler warnings plus `gleam format --check` |
| Formatter | `gleam format`, built into the CLI |
| Debugger | `echo` / `io.debug`; `gleam shell` for an Erlang REPL with `:observer` and `:dbg` |
| Profiler | Erlang `:eprof` / `:fprof` / `eflame` via `gleam shell`; `node --prof` on the JS target |

## Snapshot

Gleam is a statically typed functional language with whole-program type inference, no `null`, no exceptions and no typeclasses: absence is `Option`, failure is `Result`, and every `case` must be exhaustive, so the compiler rejects the errors most languages defer to run time. It compiles to Erlang source for the BEAM and to JavaScript for Node, Deno and Bun, which means it inherits an existing runtime rather than shipping one — on the BEAM that is preemptive lightweight processes with per-process heaps and generational copying GC. Immutability is the default, and because the compiler emits Erlang, data is shared with Erlang and Elixir libraries without a serialisation boundary. Concurrency on the BEAM is OTP: `gleam/otp/actor` and supervisors over processes, with message passing instead of locks; on JavaScript it is the host's single-threaded event loop. The `gleam` CLI resolves Hex packages, writes `manifest.toml`, and drives `erlc` or a JS bundler; it is used today for web services (`wisp`, `mist`), front ends (`lustre`), CLI tools and Erlang/Elixir-adjacent back ends.

## Project structure

```
my_app/
├── gleam.toml               # package name, version, target = "erlang" | "javascript", deps
├── manifest.toml            # exact locked versions and hashes — commit this
├── src/
│   ├── my_app.gleam         # module named after the package; pub fn main() is the entry point
│   └── my_app/
│       ├── user.gleam       # module my_app/user, imported as `my_app/user`
│       └── web.gleam        # module my_app/web
├── test/
│   └── my_app_test.gleam    # pub fn main() runs gleeunit; any pub fn ending _test is a test
├── build/                   # compiler output: build/dev/erlang|javascript (gitignored)
├── .github/workflows/test.yml   # generated CI: gleam test on both targets
├── README.md
└── .gitignore
```

Beginners most often expect `src/my_app/user.gleam` to be imported as `user` — the module name is the full path from `src`, so it is `my_app/user`, and a name that does not match the path is a compile error. The second mistake is putting helpers in `test/` and importing them from `src/`: test modules are not a dependency of the package, so `src` cannot see them. The third is committing `build/` (large, machine-specific) while forgetting `manifest.toml`, which is the file that actually makes builds reproducible.

## Toolchain

```bash
# create a project (Erlang target by default; --template javascript for the JS target)
gleam new my_app
gleam new my_app --template javascript

cd my_app

# dependencies: Hex, pinned in manifest.toml; --dev for test-only packages
gleam add lustre
gleam add gleeunit --dev
gleam add wisp@2

# fetch exactly what manifest.toml says (what CI should run)
gleam deps download

# type-check only: no optimisation, no code generation — the fast loop
gleam check

# build (target comes from gleam.toml, or pass --target)
gleam build
gleam build --target javascript

# run: main in the package module, or a specific module
gleam run
gleam run -m my_app/cli
gleam run --target javascript --runtime deno

# tests: runs main in test/<package>_test.gleam
gleam test
gleam test --target javascript --runtime bun

# format, and verify formatting in CI
gleam format
gleam format --check

# an Erlang REPL with the package loaded — Erlang syntax, not Gleam
gleam shell

# docs and release artefacts
gleam docs build
gleam export erlang-shipment        # self-contained release directory for the BEAM
gleam export javascript

# dependency hygiene and publishing
gleam deps outdated
gleam publish
```

There is no separate lint or type-check binary: `gleam check` is the type check, and `gleam build --warnings-as-errors` is the CI gate that turns every warning into a failure.

## Idioms that matter

- **`use` turns callbacks into straight-line code.** `use user <- result.try(fetch_user(id))` desugars to a trailing callback, so the error path is handled once and the happy path reads top to bottom. The callback is always the last parameter, which is why `use` composes with `|>`.
- **The pipe inserts into the first argument.** `x |> f(a)` means `f(x, a)`, so Gleam code puts the subject first by convention; use `_` to place it elsewhere — `"1" |> string.append("2") |> string.append("3", _)`.
- **`let assert` is a panic, not a check.** It is for invariants the type system cannot express but you have proven; on data from outside the process it converts a handled error into a crash.
- **`todo` is a compile-time-allowed runtime panic.** It is a placeholder, not an error value — `gleam publish` refuses a package that still contains one, as it does for `echo`.
- **Errors are values, so they travel.** Return `Result(a, MyError)` from the boundary and `result.try` between steps; keep `panic` for programmer error, never for input validation.
- **Opaque types carry invariants.** `pub opaque type Email { Email(String) }` hides the constructor so the only way to build one is a smart constructor that validates.
- **No typeclasses means explicit dictionaries.** Where another language reaches for a trait, pass a record of functions (`type Codec(a) { Codec(encode: fn(a) -> String, decode: fn(String) -> Result(a, Nil)) }`).
- **Prefer `list.fold` and explicit accumulators over naive recursion.** Both targets optimise self-recursive tail calls into loops, so an accumulator is O(1) stack; `list.append` inside a loop is O(n²) however it is written.
- **Build strings with `string_builder`, not `<>` in a loop.** `<>` allocates a new binary each time; the builder collects iodata and flattens once.
- **Pattern matching is the control flow.** Model states as custom types and match on them; a `_ ->` catch-all in a `case` over your own type is the same defect as in any ML, it just hides better.
- **`@external` is the only door to the host.** Wrap every Erlang or JavaScript call in a typed Gleam function that converts shapes at the boundary, so a `badarg` never escapes into your domain code.
- **Target differences are real.** `Int` is 64-bit on the BEAM but a JS number on the JavaScript target, and `gleam/erlang` does not exist there — decide the target in `gleam.toml` before writing target-specific code.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `let assert` on external input | Process dies with `{badmatch, ...}` and takes the request with it | Pattern match and return a `Result`; keep `let assert` for proven invariants only |
| `todo` left in a code path | Panic at run time in the branch nobody exercised | Implement it, or return a typed error; CI should grep for `todo` |
| `case` with a `_ ->` catch-all over an owned type | A new variant silently takes the default branch | List every variant; the compiler already enforces exhaustiveness |
| Integer division and zero | `/` on `Int` truncates, and division by zero panics | Convert to `Float` for fractional results; check the divisor at the boundary |
| `Int` overflow on the JavaScript target | A value above 2^53 loses precision on JS but is exact on the BEAM | Keep ids and counters as `String` or `BitArray`; test both targets |
| Erlang interop returning an unexpected shape | `{badarg, ...}` or `function_clause` from a call that type-checked | Wrap with `@external`, match the real shape, and convert to a Gleam type at the boundary |
| Blocking work inside an actor or request handler | Timeouts, growing mailboxes, `observer` shows one process pegged | Move the work to a `gleam/otp/task` or a separate actor; keep handlers short |
| Building lists with `append` in a loop | Memory climbs and time is quadratic | Prepend and reverse, or `list.fold`, or `list.append` once at the end |
| String concatenation in a loop | Allocation churn, GC pressure, slow responses | `string_builder`/iodata, flattened once |
| Shadowing a binding with `let` | The old value is gone and a later branch uses the wrong one | Rename the binding; a shadow that differs in type is the dangerous one |
| Comparing floats with `==` | Equality that is never true for computed values | Compare with an epsilon, or keep money in `Int` minor units |
| `pub` on every function | No module boundary; everything becomes API you cannot change | Expose only what the module is for; keep helpers private |
| Sub-binary holding a large parent | A small slice keeps a megabyte binary alive | `binary.copy` the slice when you keep it long-term |
| `gleam/javascript` code in a BEAM package | Compile error, or a target that silently lacks the function | Guard with `@target`, or split the package per target |
| Committing `build/` and not `manifest.toml` | Builds differ per machine; CI resolves different versions | Gitignore `build/`, commit `manifest.toml` |
| Unbounded `BitArray` accumulation | Memory grows with input size | Stream in chunks; cap the input length before decoding |
| `echo`/`io.debug` shipped to production | Every request prints payloads, including personal data | Remove before release; the build tool warns on publish, not on deploy |

## Debugging

The compiler is the primary debugger: exhaustive matching and no implicit conversions mean most defects are rejected before the program runs, and the messages name the expected and found types with a hint. What remains is runtime behaviour, and print debugging is the idiomatic first move — `echo` prints the value *and* the file and line, and returns the value so it drops into any expression or pipeline. When the question is about processes rather than values, drop into the BEAM.

```bash
# print any expression with its source location, and keep the value
#   [1, 2, 3] |> echo |> list.map(fn(x) { x * 2 })
gleam run

# type-check fast without codegen while bisecting a compile error
gleam check

# Erlang REPL with the package loaded — inspect live processes
gleam shell
#   :observer.start()
#   :dbg.tracer()
#   :sys.get_state(pid)

# turn every warning into an error so nothing is missed in CI
gleam build --warnings-as-errors

# per-call timing, from the shell or from a test
#   :timer.tc(fn -> my_app/work() end)

# JavaScript target under the Node inspector
gleam build --target javascript
node --inspect-brk build/dev/javascript/my_app/my_app.mjs

# profile on the BEAM (from gleam shell)
#   :eprof.start(); :eprof.profile(fn -> ... end); :eprof.analyze()
```

A stack trace on the BEAM is not a stack trace in the Java sense: you get an error tuple (`{badmatch, {error, econnrefused}}`) plus a stacktrace of `{Module, Function, Arity, Location}` frames in *Erlang* names, because the Gleam module compiled to `my_app@user`. Read the reason in the tuple first — it names the failed match, the missing clause or the bad argument — and treat the frames as confirmation of which generated function raised.

Three tells:

1. **`{badmatch, X}`** — a `let assert` did not match. The payload `X` is the actual value; the fix is almost always at the call site that produced it, not at the assert.
2. **`{case_clause, X}` or `function_clause`** — data arrived in a shape no pattern covers, usually from Erlang/JS interop or from JSON that was decoded too loosely.
3. **A timeout with a healthy CPU graph and a growing mailbox** — one actor is doing blocking work; `:observer.start()` shows which process's queue is climbing, and `:sys.get_state/1` shows what it is holding.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Type mismatch` with `Expected type: ..., found: ...` | Two types that must unify do not | Fix the innermost expression; the hint usually names the function whose signature you misread |
| `Unknown module` | The import path does not exist, or the file is not under `src/` | Module path is relative to `src` (`import my_app/user`); check the file name matches |
| `Unknown variable` | The name is not in scope or is private in the other module | Import it explicitly, or make it `pub` in its module |
| `Unknown record field` | The field is not on that type, or the type is a different variant | Check the custom type definition; records are single-constructor types in Gleam |
| `This case expression does not have a pattern for all possible values` | A `case` misses a variant | Add the branch the compiler lists; do not add `_ ->` |
| `Unused variable: x` (warning) | A binding is never read | Prefix with `_` if intentional, otherwise it is a bug |
| `Unused imported module` (warning) | A dead import, often after a refactor | Remove the import; with `--warnings-as-errors` CI catches these |
| `Duplicate definition` | Two functions or types share a name in one module | Rename one; Gleam has no overloading |
| `This feature is not supported on the JavaScript target` | BEAM-only API (`gleam/erlang`, some `BitArray` ops) in a JS build | Guard with `@target`, or move the code behind a target-specific module |
| `gleam.toml not found` | The command ran outside a package root | `cd` to the directory holding `gleam.toml` |
| `There is a version conflict` | Two dependencies require incompatible versions of a third | Loosen the constraint in `gleam.toml`, or `gleam add` the shared package explicitly |
| `Failed to download` from Hex | Network, or a package name that does not exist | Check the name and `HEXPM_READ_API_KEY`/network; `gleam deps download` to retry |
| `{badarg, ...}` at run time | An interop call got the wrong Erlang shape | Read the argument in the tuple; fix the conversion at the `@external` boundary |
| `1 test failed` from `gleam test` | A `gleeunit` assertion or a panic inside a test | Run the module directly with `gleam run -m my_app_test` for the full output |

## Performance

On the BEAM the cost is allocation and copying: every message copies its payload, every `<>` allocates, and every process has its own heap, so the wins are about allocation volume rather than instruction count. On the JavaScript target the same code can behave differently because there is one heap and no preemption.

Measure first with `:timer.tc` around the suspect function, then `:eprof` or `:fprof` for call counts and inclusive time, and `:observer.start()` for process counts, run queues and memory. If a single request is slow, measure that request; if throughput is low, look at the run queue and the schedulers before touching the code.

Wins, in order:

1. Replace `<>` chains and `list.append` in loops with `string_builder` / prepend-and-reverse. This is the single most common quadratic in Gleam code.
2. Stop copying big payloads between processes on every hop; send once, or hand over a reference to where the data already lives.
3. `binary.copy` long-lived slices so a small value does not retain a large parent binary.
4. Move blocking work out of the request process into a `task`; a stalled handler shows up as latency for every caller on that actor.
5. Put read-heavy shared state in ETS rather than funnelling every read through one actor's mailbox.
6. Shard a single global actor into one per entity, so unrelated callers stop serialising behind each other.
7. On the JS target, keep lists as iterators/streams where the collection is large, and avoid rebuilding whole arrays per step.

The waste of time: micro-tuning pattern matches, or hand-writing tail-recursive loops that `list.fold` already compiles to. The allocator, the mailbox and the query dominate; the shape of the recursion does not.

## Security

- **Atom creation from user input.** Atoms are never garbage collected; converting request data to atoms (via an Erlang interop call such as `binary_to_atom`) lets an attacker exhaust the atom table and kill the VM. Keep user data as `String` and match against a fixed set of atoms.
- **`let assert` and `todo` on the request path.** Unvalidated input becomes a crash, and a crash loop is a denial of service. Validate at the boundary and return `Result`.
- **String-built SQL.** Gleam has no string interpolation safety net: passing a concatenated string to a database driver is injection. Use the driver's parameterised query API with typed arguments.
- **Loose JSON decoding.** Decoding into records with defaults for missing fields turns an absent `role` into a privileged one. Require the fields and reject unknown shapes.
- **Secrets printed by `echo` / `io.debug`.** Both write to stderr and both survive into production if nobody removes them. Strip before deploy; log through a logger with levels instead.
- **Session and cookie secrets left at defaults.** `wisp` and `mist` need an explicit secret key and secure cookie flags; a default or empty key makes sessions forgeable.
- **Open distribution on the BEAM.** A node started with a known cookie and a listening distribution port exposes `:rpc` — full remote code execution. Bind to localhost, set a real cookie, and never expose the epmd port.
- **`@external` straight into `eval` or `innerHTML` on the JS target.** The type system stops at the interop boundary; a DOM write of user data is XSS. Keep JS-side writes to `textContent`.

## Review checklist

1. No `let assert` or `todo` on data that came from outside the process.
2. Every `Result` is either propagated or explicitly converted; no `let assert Ok(_)` shortcut.
3. No `_ ->` added to a `case` over a type the project owns.
4. Recursion uses accumulators or `list.fold`; no `list.append` or `<>` inside a loop.
5. Interop calls are wrapped in a typed function that converts shapes, with a test for the failure shape.
6. New `@external` declarations carry the correct arity and are covered by a test on each supported target.
7. Target-specific code is behind `@target`, and CI builds both targets if the package claims both.
8. `pub` is used deliberately; module internals stay private.
9. `manifest.toml` is updated and committed alongside `gleam.toml`.
10. `gleam format --check` and `gleam build --warnings-as-errors` pass.
11. Tests cover the `Error` branch, not only the `Ok` path.
12. Nothing new logs request payloads, tokens or personal data.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://gleam.run/documentation/](https://gleam.run/documentation/)
