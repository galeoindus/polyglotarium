# Gleam

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Functional, statically typed with whole-module inference; no typeclasses, no `null`, no exceptions, exhaustive `case`, `Result` for errors |
| Runtime or VM | BEAM (the Erlang VM) or JavaScript (Node, Deno, Bun) — chosen per package in `gleam.toml`; the compiler ships no runtime of its own |
| Package and build tool | The `gleam` CLI (a single Rust binary) plus Hex; `gleam.toml` declares, `manifest.toml` locks |
| Test runner | `gleam test`, which calls `main` in `<package>_test`; `gleeunit` by default |
| Linter | None official; the compiler's warnings plus `gleam build --warnings-as-errors` and `gleam format --check` |
| Formatter | `gleam format`, built into the CLI |
| Debugger | `echo` (prints value, file and line, and returns the value); `gleam shell` for an Erlang shell with the project loaded, giving `:observer`, `:dbg`, `:sys` |
| Profiler | Erlang `:eprof` / `:fprof` / `:timer.tc` through `gleam shell`; `node --prof` and the inspector on the JavaScript target |
| Release cadence | Frequent, roughly every three weeks; latest stable 1.19.2 (12 October 2026), with 1.20 in release candidate as of December 2026 |
| Where it is used | Web services (`wisp`, `mist`), front ends (`lustre`), CLI tools, and Erlang/Elixir-adjacent back ends that want static types on the BEAM |
| Targets | `erlang` (default) and `javascript`; a package can support one or both, and target-specific code is gated with `@target` or `if erlang { }` |
| Interop story | `@external` into Erlang or JavaScript with a hand-written type; data crosses without serialisation on the BEAM because the representations are the same |

## Snapshot

Gleam is a statically typed functional language with whole-module type inference, no `null`, no exceptions and no typeclasses: absence is `Option`, failure is `Result`, and every `case` must be exhaustive, so the compiler rejects the errors most languages defer to run time. It compiles to Erlang for the BEAM and to JavaScript for Node, Deno and Bun, which means it inherits an existing runtime rather than shipping one — on the BEAM that is preemptive lightweight processes with per-process heaps and a generational copying GC.

Immutability is the default, and because the Erlang backend emits the same data shapes Erlang and Elixir use, a Gleam list or map is passed to an Erlang library without conversion. Concurrency on the BEAM is OTP: `gleam/otp/actor` and supervisors over processes, message passing instead of locks. On JavaScript it is the host's single-threaded event loop, so the same program has different concurrency characteristics depending on target.

The `gleam` CLI resolves Hex packages, writes `manifest.toml`, and drives the Erlang compiler or a JS toolchain. Since Gleam 1.19 the Erlang backend hands abstract forms straight to the Erlang compiler instead of generating Erlang source text first, which is why BEAM crash reports now carry line numbers that point back into your Gleam files.

## History and versions

- 2016-2019: Louis Pilfold starts Gleam; early releases target the BEAM only, written in Rust.
- 2020-2023: the JavaScript target, `use` expressions, labelled arguments, `gleam/otp`, and a growing Hex ecosystem. LSP support ships in the compiler itself.
- 2024: Gleam 1.0 on 4 March, the first stability commitment.
- 2025: continued monthly-ish minors; `internal_modules` in `gleam.toml`, package-level visibility, and steady `gleam_stdlib` growth.
- 2026: 1.19 (5 October) rewrites the Erlang code generator to emit abstract forms directly; 1.19.2 (12 October) fixes generated code that could crash Dialyzer. 1.20 is in release candidate as of 19 December 2026. Check the release notes for the version you are on — this is a language that still moves every few weeks.

The practical rule: pin `gleam` in CI to an exact version and let the compiler version be a reviewed change, because compiler upgrades are where the breaking changes arrive and the error messages between versions differ.

## Language tour

Everything is an expression; there is no statement/expression split. Functions are declared with `fn`, and type annotations are optional everywhere, including on public functions, though a library should annotate its public API.

```gleam
import gleam/io
import gleam/int
import gleam/string

pub fn greet(name: String) -> String {
  "hello, " <> string.trim(name)
}

pub fn main() {
  io.println(greet("  world  "))
  io.println(int.to_string(2 + 3 * 4))
}
```

Custom types are the only way to define data, and a record is just a custom type with one constructor. Fields are positional unless labelled, and construction and pattern matching use the same shape.

```gleam
pub type Line {
  Line(sku: String, quantity: Int, unit_paise: Int)
}

pub type Discount {
  NoDiscount
  Percent(Int)
  Flat(paise: Int)
}

pub fn describe(discount: Discount) -> String {
  case discount {
    NoDiscount -> "none"
    Percent(p) if p > 50 -> "large"
    Percent(p) -> "percent"
    Flat(paise:) -> "flat " <> int.to_string(paise)
  }
}
```

`Result(a, e)` and `Option(a)` are ordinary library types, not language constructs, and `result.try` plus `use` is how you sequence them:

```gleam
import gleam/result

pub fn parse_port(raw: String) -> Result(Int, String) {
  use n <- result.try(int.parse(raw))
  case n > 0 && n < 65536 {
    True -> Ok(n)
    False -> Error("port out of range: " <> int.to_string(n))
  }
}
```

The pipe inserts its left side as the *first* argument, so the subject goes first by convention, and `_` places it elsewhere:

```gleam
"1" |> string.append("2") |> string.append("3", _)
```

Lists are linked lists, immutable, and built by prepending with `[x, ..rest]`. There is no `for` loop; recursion and `list.fold` are the loops, and both targets optimise self-recursive tail calls.

```gleam
import gleam/list

pub fn double_all(xs: List(Int)) -> List(Int) {
  list.map(xs, fn(x) { x * 2 })
}

pub fn total(xs: List(Int)) -> Int {
  list.fold(over: xs, from: 0, with: fn(acc, x) { acc + x })
}
```

Strings are UTF-8. On the BEAM a `String` is a binary; on JavaScript it is a JS string, so `string.length` counts graphemes on both, but byte-level operations belong to `gleam/bit_array` and behave differently per target.

## Project structure

```text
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
├── .github/workflows/test.yml   # generated CI: gleam test on the target in gleam.toml
├── README.md
└── .gitignore
```

A `gleam.toml` with both targets and an internal module:

```toml
name = "my_app"
version = "0.1.0"
target = "erlang"
internal_modules = ["my_app/internal/*"]

[dependencies]
gleam_stdlib = ">= 0.44.0 and < 2.0.0"
gleam_otp = ">= 1.0.0 and < 2.0.0"
wisp = ">= 2.0.0 and < 3.0.0"

[dev-dependencies]
gleeunit = ">= 1.0.0 and < 2.0.0"

[javascript]
runtime = "node"
```

Beginners most often expect `src/my_app/user.gleam` to be imported as `user` — the module name is the full path from `src`, so it is `my_app/user`, and a name that does not match the path is a compile error. The second mistake is putting helpers in `test/` and importing them from `src/`: test modules are not a dependency of the package, so `src` cannot see them. The third is committing `build/` (large, machine-specific) while forgetting `manifest.toml`, which is the file that actually makes builds reproducible.

## Toolchain

```bash
  # create a project (Erlang target by default)
gleam new my_app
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
gleam build --warnings-as-errors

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

  # an Erlang shell with the package loaded — Erlang syntax, not Gleam
gleam shell

  # docs and release artefacts
gleam docs build
gleam export erlang-shipment        # self-contained release directory for the BEAM
gleam export javascript

  # dependency hygiene and publishing
gleam deps list
gleam publish
```

There is no separate lint or type-check binary: `gleam check` is the type check, and `gleam build --warnings-as-errors` is the CI gate that turns every warning into a failure. `gleam format --check` covers the other half, because it fails on any file the formatter would change.

Two toolchain notes. `gleam build` is incremental per module, so the first build of a package with many dependencies is slow and later ones are not — CI should cache `build/` if it caches anything. And `gleam export erlang-shipment` produces a directory containing the compiled BEAM files plus the ERTS boot scripts for a release; it is not a single binary, so your deployment artifact is a tarball plus a `bin/<name>` start script.

## The compiler's design choices

These are the decisions that shape every line of Gleam you write, and knowing them explains most error messages.

- **Compilation to an existing runtime, not a new one.** The compiler emits Erlang abstract forms (since 1.19) or JavaScript modules. There is no GC, no scheduler and no standard library runtime to ship: `gleam_stdlib` is a set of Gleam and Erlang/JS functions. The benefit is interoperability with a 30-year-old ecosystem; the cost is that behaviour differs by target.
- **No typeclasses.** There is no `Monad`, no `Show`, no operator overloading. Where another language reaches for a trait, you pass a record of functions or call a module function. This keeps inference simple and error messages short, and it means generic code is written per-type more often than in Haskell.
- **No `null`, no exceptions, no implicit conversions.** Absence is `Option`, failure is `Result`, and an `Int` is never silently a `Float`. Every `case` is checked for exhaustiveness, and there is no `default` escape hatch unless you write `_ ->` yourself.
- **No macros, no metaprogramming.** Code generation happens outside the language: a script that writes `.gleam` files, or `use` for callback sugar. This is why the compiler can be fast and the diagnostics precise.
- **Modules are files, packages are namespaces.** `src/my_app/user.gleam` is `my_app/user`, one module per file, no nested modules, no re-exports. Import paths are resolved from `src` and from dependencies, and a name that does not match the path is an error.
- **Errors are the product.** Diagnostics carry a span, the expected and found types, and usually a hint. The compiler is designed so that a type error tells you which expression to change rather than which constraint failed, which is the main reason people describe Gleam as easy to learn.
- **No runtime reflection.** There is no type information at run time, so serialisation is always explicit: `gleam/json` decoders, `gleam/dynamic`, or a hand-written codec. Nothing deserialises into a custom type by magic.

## Idioms that matter

- **`use` turns callbacks into straight-line code.** `use user <- result.try(users.find(id))` desugars to a trailing callback, so the error path is handled once and the happy path reads top to bottom. The callback is always the last parameter, which is why `use` composes with `|>`.
- **The pipe inserts into the first argument.** `x |> f(a)` means `f(x, a)`, so Gleam code puts the subject first by convention; use `_` to place it elsewhere.
- **`let assert` is a panic, not a check.** It is for invariants the type system cannot express but you have proven; on data from outside the process it converts a handled error into a crash that takes the caller with it.
- **`todo` is a runtime panic that compiles.** It is a placeholder, not an error value, so it survives review and fires in the branch nobody exercised. Grep for it in CI.
- **Errors are values, so they travel.** Return `Result(a, MyError)` from the boundary and `result.try` between steps; keep `panic` for programmer error, never for input validation.
- **Opaque types carry invariants.** `pub opaque type Email { Email(String) }` hides the constructor so the only way to build one is a smart constructor that validates.
- **No typeclasses means explicit dictionaries.** Where another language reaches for a trait, pass a record of functions: `type Codec(a) { Codec(encode: fn(a) -> String, decode: fn(String) -> Result(a, Nil)) }`.
- **Prefer `list.fold` and explicit accumulators over naive recursion.** Both targets optimise self-recursive tail calls into loops, so an accumulator is O(1) stack; `list.append` inside a loop is O(n²) however it is written.
- **Build strings with `string_builder`, not `<>` in a loop.** `<>` allocates a new binary each time; the builder collects iodata and flattens once.
- **Pattern matching is the control flow.** Model states as custom types and match on them; a `_ ->` catch-all in a `case` over your own type is the same defect as in any ML, it just hides better.
- **`@external` is the only door to the host.** Wrap every Erlang or JavaScript call in a typed Gleam function that converts shapes at the boundary, so a `badarg` never escapes into your domain code.
- **Target differences are real.** `Int` is 64-bit on the BEAM but a JS number on the JavaScript target, and `gleam/erlang` does not exist there — decide the target in `gleam.toml` before writing target-specific code.

Before and after, the same three-step function written the obvious way and then with `use`:

```gleam
// before: a nested case for every fallible step
pub fn create_order(user_id: String, sku: String) -> Result(Order, Error) {
  case users.find(user_id) {
    Error(e) -> Error(e)
    Ok(user) ->
      case inventory.reserve(sku, user) {
        Error(e) -> Error(e)
        Ok(reservation) ->
          case payments.charge(user, reservation) {
            Error(e) -> Error(e)
            Ok(payment) -> Ok(Order(user.id, sku, reservation.id, payment.id))
          }
      }
  }
}

// after: the error path appears once, the happy path reads top to bottom
pub fn create_order(user_id: String, sku: String) -> Result(Order, Error) {
  use user <- result.try(users.find(user_id))
  use reservation <- result.try(inventory.reserve(sku, user))
  use payment <- result.try(payments.charge(user, reservation))
  Ok(Order(user.id, sku, reservation.id, payment.id))
}
```

## Common tasks, with code

A complete module: validate at the boundary with an opaque type, price an order, and keep the error channel typed.

```gleam
// src/my_app/pricing.gleam
import gleam/list
import gleam/string

pub opaque type Email {
  Email(String)
}

pub fn email_from_string(raw: String) -> Result(Email, String) {
  let trimmed = string.trim(raw)
  case string.contains(trimmed, "@") {
    True -> Ok(Email(trimmed))
    False -> Error("not an email: " <> trimmed)
  }
}

pub fn email_to_string(email: Email) -> String {
  let Email(value) = email
  value
}

pub type Line {
  Line(sku: String, quantity: Int, unit_paise: Int)
}

pub type PricingError {
  EmptyOrder
  BadDiscount(Int)
  NegativeQuantity(String)
}

pub fn total(lines: List(Line), discount_percent: Int) -> Result(Int, PricingError) {
  case discount_percent < 0 || discount_percent > 100 {
    True -> Error(BadDiscount(discount_percent))
    False ->
      case list.try_find(lines, fn(line) { line.quantity <= 0 }) {
        Ok(bad) -> Error(NegativeQuantity(bad.sku))
        Error(Nil) ->
          case lines {
            [] -> Error(EmptyOrder)
            _ -> {
              let gross =
                list.fold(over: lines, from: 0, with: fn(acc, line) {
                  acc + line.quantity * line.unit_paise
                })
              Ok(gross - gross * discount_percent / 100)
            }
          }
      }
  }
}
```

A `main` that parses two command-line arguments, using `gleam/erlang/os` for the arguments and printing a typed result:

```gleam
// src/my_app.gleam
import gleam/int
import gleam/io
import gleam/list
import gleam/string
import my_app/pricing
import my_app/pricing.{BadDiscount, EmptyOrder, Line, NegativeQuantity}

pub fn main() {
  let lines = [Line("A-1", 2, 1000), Line("B-2", 1, 550)]

  case pricing.total(lines, 10) {
    Ok(paise) -> io.println("total: " <> int.to_string(paise))
    Error(EmptyOrder) -> io.println("no lines")
    Error(BadDiscount(p)) -> io.println("bad discount: " <> int.to_string(p))
    Error(NegativeQuantity(sku)) -> io.println("bad quantity for " <> sku)
  }

  io.println(
    list.map(["1", "2", "x"], fn(raw) {
      case int.parse(raw) {
        Ok(n) -> int.to_string(n * 2)
        Error(Nil) -> "?"
      }
    })
    |> string.join(_, ","),
  )
}
```

An actor with a typed message protocol, the shape every stateful Gleam service uses:

```gleam
// src/my_app/counter.gleam
import gleam/erlang/process
import gleam/otp/actor

pub type CounterMessage {
  Add(Int)
  Read(reply_to: process.Subject(Int))
}

fn handle(message: CounterMessage, count: Int) -> actor.Next(Int, CounterMessage) {
  case message {
    Add(n) -> actor.continue(count + n)
    Read(reply_to) -> {
      process.send(reply_to, count)
      actor.continue(count)
    }
  }
}

pub fn start() {
  actor.new(0)
  |> actor.on_message(handle)
  |> actor.start
}
```

Tests with `gleeunit`; any `pub fn` whose name ends in `_test` is a test, and `main` runs them:

```gleam
// test/my_app_test.gleam
import gleam/result
import gleeunit
import gleeunit/should
import my_app/pricing
import my_app/pricing.{BadDiscount, EmptyOrder, Line, NegativeQuantity}

pub fn main() {
  gleeunit.main()
}

pub fn discount_test() {
  pricing.total([Line("A-1", 2, 1000), Line("B-2", 1, 550)], 10)
  |> should.equal(Ok(2295))
}

pub fn empty_order_test() {
  pricing.total([], 0)
  |> should.equal(Error(EmptyOrder))
}

pub fn bad_discount_test() {
  pricing.total([Line("A-1", 1, 100)], 150)
  |> should.equal(Error(BadDiscount(150)))
}

pub fn negative_quantity_test() {
  pricing.total([Line("A-1", 0, 100)], 0)
  |> should.equal(Error(NegativeQuantity("A-1")))
}

pub fn email_is_trimmed_test() {
  pricing.email_from_string("  a@b.co ")
  |> result.map(pricing.email_to_string)
  |> should.equal(Ok("a@b.co"))
}
```

## Concurrency and OTP in practice

On the BEAM, concurrency is not a library feature bolted onto the language: a process is a few hundred bytes of heap and a mailbox, the scheduler preempts on reduction count, and one process crashing cannot corrupt another. Gleam's job is to put types on that model, and `gleam/otp` is the part you actually use.

An actor is a process with a typed message union. The message type is the protocol, so an actor that accepts `Add(Int)` and `Get(reply_to: Subject(Int))` cannot be sent anything else — the compiler rejects it at the call site, which is a guarantee Erlang and Elixir cannot give you.

```gleam
import gleam/erlang/process
import gleam/otp/actor

pub type Message {
  Add(Int)
  Get(reply_to: process.Subject(Int))
  Stop
}

fn handle(message: Message, count: Int) -> actor.Next(Int, Message) {
  case message {
    Add(n) -> actor.continue(count + n)
    Get(reply_to) -> {
      process.send(reply_to, count)
      actor.continue(count)
    }
    Stop -> actor.stop()
  }
}

pub fn start() -> Result(actor.Started(Int, Message), actor.StartError) {
  actor.new(0)
  |> actor.on_message(handle)
  |> actor.start
}

pub fn increment(counter, n: Int) -> Nil {
  actor.send(counter, Add(n))
}

// request/reply with a deadline: a wedged actor fails the caller instead of hanging it
pub fn read(counter) -> Result(Int, Nil) {
  actor.call(counter, with: fn(reply_to) { Get(reply_to) }, timeout: 5_000)
}
```

`actor.send` is fire-and-forget and returns `Nil` — there is no delivery guarantee to a dead process, and no error to check, because sending to a dead pid is legal and silent. `actor.call` is the request/reply form and its timeout is mandatory: without one, a caller blocks forever behind an actor that is stuck on a slow call of its own. That is the shape of most BEAM outages — one serialisation point, then a queue, then a timeout cascade.

Supervision is how a crash becomes a restart instead of an incident. A supervisor owns children and a strategy: `OneForOne` restarts only the failed child, `OneForAll` restarts all of them when one dies, `RestForOne` restarts the failed child and everything started after it. The choice is a statement about dependencies — a cache and the process that owns its ETS table must be `RestForOne`, because restarting the owner alone leaves readers pointing at a dead table. Wiring is three lines with `gleam/otp/static_supervisor`, and the helper that turns an `actor.new` builder into a child specification has been renamed across `gleam_otp` minors: copy it from hexdocs for the version you pinned rather than from a blog post.

Long-running work belongs in a `gleam/otp/task`, not in the actor that received the message:

```gleam
import gleam/otp/task

pub fn report() -> Result(String, Nil) {
  task.async(fn() { expensive_query() })
  |> task.await(30_000)
}
```

A `task` is a process, so a panic in it does not take down the caller — it takes down the task, and `await` returns `Error(Nil)` when the task died or the timeout fired. That is the difference between "this request failed" and "this service fell over", and it is why blocking work inside a request handler is a defect rather than a style preference: the handler's process is the unit of latency for everyone queued behind it.

Shared read-heavy state belongs in ETS, not behind an actor's mailbox. An actor serialises every read through one process; an ETS table with `read_concurrency` lets thousands of processes read in parallel, with one owner process holding the table and restarting it on crash. The rule of thumb: a mailbox is for writes and for state with invariants; a table is for lookups.

Three failure modes worth recognising by shape:

- **Growing mailbox, flat CPU.** One actor is doing blocking work (a synchronous HTTP call, a big list operation) and its queue is climbing. `:observer.start()` shows which process; `:sys.get_state/1` shows what it holds.
- **Restart loop.** A supervisor restarts a child that dies immediately on start — usually a bad config value or a missing table. BEAM's default intensity (a few restarts in a few seconds) eventually gives up and takes the supervisor with it, which surfaces as a crashed application rather than a slow one.
- **Timeout cascade.** One slow dependency, then every caller's timeout fires at once and the retries arrive in a burst. The fix is backpressure at the boundary — a bounded queue and a fast rejection — not a longer timeout.

On the JavaScript target none of this exists. There is one thread, no preemption, and `task.async` runs on the same event loop, so a `while` loop that never yields freezes the tab or the server. Code that is correct on the BEAM is not automatically correct on JavaScript, and concurrency is the largest place the two diverge.

## Testing and CI

`gleam test` compiles the package and its `test/` modules, then calls `main` in `<package>_test.gleam`. `gleeunit` runs every `pub fn` ending in `_test` and reports failures with the assertion that failed. Assertions come from `gleeunit/should`: `should.equal`, `should.be_true`, `should.fail`, `should.contain`.

```bash
gleam format --check
gleam build --warnings-as-errors
gleam test
gleam test --target javascript --runtime node   # if the package claims both targets
```

```yaml
name: ci
on:
  push:
    branches: [main]
  pull_request:
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: erlef/setup-beam@v1
        with:
          otp-version: "27"
      - uses: gleam-lang/setup-gleam@v1
        with:
          gleam-version: "1.19.2"
      - run: gleam deps download
      - run: gleam format --check
      - run: gleam build --warnings-as-errors
      - run: gleam test
```

Two CI notes. Pin the compiler version explicitly — an unpinned `gleam` means a new release can turn a green build red on a Monday, and the compiler's warnings do change between minors. And `gleam deps download` before `gleam build` makes the dependency step visible in the log; when a Hex resolution fails, that is the step you want to read.

## Style and conventions

The formatter is the arbiter of layout, so the conventions that matter are the ones it does not decide: naming, module boundaries, and how errors are shaped.

- **`snake_case` for functions, variables and module names; `PascalCase` for types and constructors.** `pub fn parse_port`, `pub type PortError`, `Line(sku:, quantity:)`.
- **Module names follow the path.** `src/my_app/user_store.gleam` is `my_app/user_store`. Underscores in file names are fine; hyphens are not.
- **`pub` is a decision, not a default.** Everything public is API you cannot change without a major version. Helpers stay private, and `internal_modules` in `gleam.toml` marks whole subtrees as "not for consumers" so the compiler enforces it.
- **Errors are custom types, never `String`.** `pub type ValidationError { EmptyName MissingEmail(String) }` matches and maps to a status code; `Error("invalid")` gets parsed with `string.contains` six months later.
- **Label boolean and numeric arguments at the call site.** `list.fold(over: xs, from: 0, with: f)` is readable; `resize(list, true, 3)` is not. Gleam allows labelled arguments in the definition and requires them at the call site, which makes a two-boolean function legible by construction.
- **`use` at the top of the function, never buried in a `case`.** The point of `use` is that the happy path reads linearly; a `use` inside a branch is a nested callback with nicer syntax.
- **Pipes for transformations, `case` for decisions.** Three or more stages is a pipe; a `case` in the middle of a pipe is usually a named function waiting to be extracted.
- **`////` for module and function docs**, `//` for the reason behind a line. Doc comments are what `gleam docs build` publishes to Hex, so a public function without one is undocumented on hexdocs.
- **Name the domain, not the type.** `pub fn charge(card, paise)` beats `pub fn process(x, y)`; `unit_paise` beats `amount` when there are three currencies in the codebase.
- **One responsibility per module, and the module name should be a noun or a verb phrase** — `order`, `pricing`, `parse_csv` — not `utils`, `helpers` or `common`.

A module with the shape the conventions produce:

```gleam
//// Parsing and validation for order lines arriving from the CSV import.
////
//// Every function here is total: bad input becomes an `Error`, never a panic.

import gleam/int
import gleam/string

pub type Line {
  Line(sku: String, quantity: Int, unit_paise: Int)
}

pub type LineError {
  WrongFieldCount(found: Int)
  BadQuantity(raw: String)
  EmptySku
}

/// Parses one CSV row. The header row must be dropped by the caller.
pub fn parse_row(row: String) -> Result(Line, LineError) {
  case string.split(row, ",") {
    [sku, quantity, unit_paise] -> {
      let sku = string.trim(sku)
      use quantity <- result.try(parse_quantity(quantity))
      use unit_paise <- result.try(parse_paise(unit_paise))
      case sku {
        "" -> Error(EmptySku)
        _ -> Ok(Line(sku:, quantity:, unit_paise:))
      }
    }
    fields -> Error(WrongFieldCount(list.length(fields)))
  }
}

fn parse_quantity(raw: String) -> Result(Int, LineError) {
  case int.parse(string.trim(raw)) {
    Ok(n) if n > 0 -> Ok(n)
    _ -> Error(BadQuantity(raw))
  }
}

fn parse_paise(raw: String) -> Result(Int, LineError) {
  case int.parse(string.trim(raw)) {
    Ok(n) if n >= 0 -> Ok(n)
    _ -> Error(BadQuantity(raw))
  }
}
```

Two details in that snippet are idiomatic rather than incidental. The `use ... <- result.try(...)` chain keeps the success path at one indentation level while every failure short-circuits to the same `Result` type — no `try` block, no exception, and the error type is in the signature. And `case int.parse(...) { Ok(n) if n > 0 -> ...; _ -> ... }` is the compact form of "parse and validate": the `_` is acceptable here because the scrutinee is a standard-library `Result` whose shape will not grow, which is exactly the case where a catch-all is not hiding anything.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `let assert` on external input | Process dies with `{badmatch, ...}` and takes the request with it | Pattern match and return a `Result`; keep `let assert` for proven invariants only |
| `todo` left in a code path | Panic at run time in the branch nobody exercised | Implement it, or return a typed error; CI should grep for `todo` |
| `case` with a `_ ->` catch-all over an owned type | A new variant silently takes the default branch | List every variant; the compiler already enforces exhaustiveness |
| Integer division and zero | `/` on `Int` truncates, and division by zero panics | Convert to `Float` for fractional results; check the divisor at the boundary |
| `Int` overflow on the JavaScript target | A value above 2^53 loses precision on JS but is exact on the BEAM | Keep ids and counters as `String` or `BitArray`; test both targets |
| Erlang interop returning an unexpected shape | `{badarg, ...}` or `function_clause` from a call that type-checked | Wrap with `@external`, match the real shape, convert to a Gleam type at the boundary |
| Blocking work inside an actor or request handler | Timeouts, growing mailboxes, `observer` shows one process pegged | Move the work to a `gleam/otp/task` or a separate actor; keep handlers short |
| Building lists with `append` in a loop | Memory climbs and time is quadratic | Prepend and reverse, or `list.fold`, or `list.append` once at the end |
| String concatenation in a loop | Allocation churn, GC pressure, slow responses | `string_builder`/iodata, flattened once |
| `pub` on every function | No module boundary; everything becomes API you cannot change | Expose only what the module is for; keep helpers private |
| Sub-binary holding a large parent | A small slice keeps a megabyte binary alive | `binary.copy` the slice when you keep it long-term |
| `gleam/javascript` code in a BEAM package | Compile error, or a target that silently lacks the function | Guard with `@target`, or split the package per target |
| Committing `build/` and not `manifest.toml` | Builds differ per machine; CI resolves different versions | Gitignore `build/`, commit `manifest.toml` |

## Debugging

The compiler is the primary debugger: exhaustive matching and no implicit conversions mean most defects are rejected before the program runs, and the messages name the expected and found types with a hint. What remains is runtime behaviour, and print debugging is the idiomatic first move — `echo` prints the value *and* the file and line, and returns the value so it drops into any expression or pipeline. When the question is about processes rather than values, drop into the BEAM.

```bash
  # print any expression with its source location, and keep the value
  #   [1, 2, 3] |> echo |> list.map(fn(x) { x * 2 })
gleam run

  # type-check fast without codegen while bisecting a compile error
gleam check

  # Erlang shell with the package loaded — inspect live processes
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

A stack trace on the BEAM is not a stack trace in the Java sense: you get an error tuple (`{badmatch, {error, econnrefused}}`) plus a stacktrace of `{Module, Function, Arity, Location}` frames in *Erlang* names, because a Gleam module `my_app/user` compiles to the Erlang module `my_app@user`. Read the reason in the tuple first — it names the failed match, the missing clause or the bad argument — and treat the frames as confirmation of which generated function raised. Since 1.19 the location points at the Gleam line, which makes the frames far more useful than they used to be.

Three tells:

1. **`{badmatch, X}`** — a `let assert` did not match. The payload `X` is the actual value; the fix is almost always at the call site that produced it, not at the assert.
2. **`{case_clause, X}` or `function_clause`** — data arrived in a shape no pattern covers, usually from Erlang/JS interop or from JSON decoded too loosely.
3. **A timeout with a healthy CPU graph and a growing mailbox** — one actor is doing blocking work; `:observer.start()` shows which process's queue is climbing, and `:sys.get_state/1` shows what it is holding.

A worked session on a failing test, because `gleam test` output is terse by design and the useful part is knowing where to look next. Symptom: a green suite on a laptop, one red test in CI, on the JavaScript target only.

```bash
gleam test
# 1 test failed
#   my_app_test.negative_quantity_test
#     expected Ok(Error(NegativeQuantity("A-1"))), got Ok(Ok(0))

gleam test --target javascript --runtime node
# same failure — so it is not the target
```

The test called `pricing.total([Line("A-1", 0, 100)], 0)` and expected a rejection; it got a total of zero. Reading `pricing.total`, the guard is `list.try_find(lines, fn(line) { line.quantity <= 0 })` — which should have found the line. Unless the list is not what the test thinks it is.

```gleam
// a scratch module, run with: gleam run -m my_app/debug
import gleam/io
import my_app/pricing
import my_app/pricing.{Line}

pub fn main() {
  let lines = [Line("A-1", 0, 100)]
  io.debug(lines)                       // [Line("A-1", 0, 100)] — the shape is right
  io.debug(pricing.total(lines, 0))     // Ok(0)
  io.debug(list.try_find(lines, fn(l) { l.quantity <= 0 }))  // Error(Nil)?!
}
```

`list.try_find` returning `Error(Nil)` for a list whose only element matches means the predicate is not being applied to the element the code thinks. In this case the constructor was positional in one place and labelled in another: `Line(sku: "A-1", quantity: 0, unit_paise: 100)` in the test file, `Line("A-1", 0, 100)` in the scratch module — same thing, so the real cause was upstream: `pricing.total` had been refactored to take `List(Line)` of *validated* lines, and the validation that rejected zero quantities had moved to a caller that the test bypassed. The test was asserting behaviour the function no longer had, and it passed locally because a stale `build/` still held the previous module.

`gleam clean` before re-running is the two-minute habit that would have ended the session at the first line. Two other tells from that afternoon: when a test fails on one target only, the first command is `gleam test --target javascript --runtime node` when the red run was on the BEAM, to prove the divergence is the target and not the machine. And when a `case` seems to take the wrong branch, `io.debug` the scrutinee before the `case` — Gleam's exhaustive matching means the wrong branch is nearly always the wrong value, not the wrong pattern.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Type mismatch` with `Expected type: ..., found: ...` | Two types that must unify do not | Fix the innermost expression; the hint names the function whose signature you misread |
| `Unknown module` | The import path does not exist, or the file is not under `src/` | Module path is relative to `src` (`import my_app/user`); check the file name matches |
| `Unknown variable` | The name is not in scope, or is private in the other module | Import it explicitly, or make it `pub` in its module |
| `Unknown record field` | The field is not on that type, or the type is a different variant | Check the custom type definition; records are single-constructor types |
| `This case expression does not have a pattern for all possible values` | A `case` misses a variant | Add the branch the compiler lists; do not add `_ ->` |
| `Unused variable: x` (warning) | A binding is never read | Prefix with `_` if intentional, otherwise it is a bug |
| `Duplicate definition` | Two functions or types share a name in one module | Rename one; Gleam has no overloading |
| `This feature is not supported on the JavaScript target` | A BEAM-only API (`gleam/erlang`, some `BitArray` ops) in a JS build | Guard with `@target`, or move the code behind a target-specific module |
| `There is a version conflict` | Two dependencies require incompatible versions of a third | Loosen the constraint in `gleam.toml`, or `gleam add` the shared package explicitly |
| `Failed to download` from Hex | Network, credentials, or a package name that does not exist | Check the name and your Hex token; `gleam deps download` to retry |
| `{badarg, ...}` at run time | An interop call got the wrong Erlang shape | Read the argument in the tuple; fix the conversion at the `@external` boundary |
| `1 test failed` from `gleam test` | A `gleeunit` assertion or a panic inside a test | Run the module directly with `gleam run -m my_app_test` for the full output |

## Performance

On the BEAM the cost is allocation and copying: every message copies its payload, every `<>` allocates, and every process has its own heap, so the wins are about allocation volume rather than instruction count. On the JavaScript target the same code can behave differently because there is one heap and no preemption.

Measure first with `:timer.tc` around the suspect function, then `:eprof` or `:fprof` for call counts and inclusive time, and `:observer.start()` for process counts, run queues and memory. If a single request is slow, measure that request; if throughput is low, look at the run queue and the schedulers before touching the code.

1. Replace `<>` chains and `list.append` in loops with `string_builder` or prepend-and-reverse. This is the single most common quadratic in Gleam code.
2. Stop copying big payloads between processes on every hop; send once, or hand over a reference to where the data already lives.
3. `binary.copy` long-lived slices so a small value does not retain a large parent binary.
4. Move blocking work out of the request process into a `task`; a stalled handler shows up as latency for every caller on that actor.
5. Put read-heavy shared state in ETS rather than funnelling every read through one actor's mailbox.
6. Shard a single global actor into one per entity, so unrelated callers stop serialising behind each other.
7. On the JavaScript target, keep large collections as iterators or streams, and avoid rebuilding whole arrays per step.

The waste of time: micro-tuning pattern matches, or hand-writing tail-recursive loops that `list.fold` already compiles to. The allocator, the mailbox and the query dominate; the shape of the recursion does not.

## Ecosystem and libraries

Gleam's own ecosystem is small and the BEAM's is thirty years old, so the honest map has two halves: what is written in Gleam, and what you reach through `@external`.

| Problem | Package | Notes |
|---|---|---|
| Standard library | `gleam_stdlib` | `list`, `string`, `int`, `float`, `result`, `option`, `dict`, `json`, `dynamic`, `bit_array`, `string_builder`, `uri` |
| OTP | `gleam_otp` | `actor`, `task`, `supervisor`, `static_supervisor` |
| Erlang primitives | `gleam_erlang` | `process`, `os`, `application`, `atom`; BEAM-only |
| HTTP server | `wisp` (handlers and middleware), `mist` (the actual server) | `wisp` gives you `Request`/`Response` values and routing helpers; `mist` is a Gleam HTTP server on the BEAM |
| HTTP client | `gleam_httpc`, `gleam_fetch` | `httpc` wraps Erlang's `httpc`; `gleam_fetch` wraps the JS `fetch` API |
| HTTP types | `gleam_http` | `Request`, `Response`, `Method`, `Status` shared by the client and server packages |
| JSON | `gleam_json`, `thoas` | `gleam_json` for encoding and decoding with the stdlib decoders; `thoas` for a decoder-combinator style |
| Front end | `lustre` | MVU framework with a virtual DOM; runs on the JavaScript target |
| Postgres | `gleam_pgo` (or `pog`) | Typed queries over the Postgres wire protocol, no NIF |
| SQLite | `sqlight` | NIF-backed, so it is BEAM-only and pins your build to a C toolchain |
| Files and paths | `simplifile`, `filepath` | `simplifile` for reads and writes, `filepath` for joins and normalisation |
| CLI arguments | `argv`, `glint` | `argv` parses; `glint` builds the command tree and help text |
| Testing | `gleeunit`, `gleeunit/should` | Any `pub fn` ending in `_test` is a test |
| Property tests | `gleam_qcheck`-style ports, or Erlang's `proper` via `@external` | Check Hex for the maintained one; the space moves |
| Dev tooling | `gleam_community` packages, `glentities` | Assorted small utilities; read the source, they are short |

Two structural facts about this list. First, most of the packages are small: `gleam_stdlib` is a few thousand lines, and reading the source of a dependency is normal and takes twenty minutes — do it, because the type signatures do not tell you whether a function copies a large binary. Second, the BEAM half of the world is reachable but untyped: `:cowboy`, `:telemetry`, `:jsx`, `:ssl`, Ecto and Phoenix are all callable, each through a hand-written `@external` declaration whose type you assert and whose failures arrive as `badarg` at run time.

```gleam
// The shape of every wrapper you will write over an Erlang library:
// a typed declaration, then one small function that is the only caller.
import gleam/bit_array
import gleam/bool

@external(erlang, "crypto", "strong_rand_bytes")
fn strong_rand_bytes(size: Int) -> BitArray

/// A URL-safe random token. Refuses anything shorter than 16 bytes.
pub fn token(bytes: Int) -> Result(String, Nil) {
  use <- bool.guard(when: bytes < 16, return: Error(Nil))
  strong_rand_bytes(bytes)
  |> bit_array.base64_url_encode(False)
  |> Ok
}
```

The `@external` is private and one function calls it; that is what keeps a `badarg` out of the domain. The type on the declaration is an assertion, not a check — `strong_rand_bytes` returns a binary, and if a future OTP release changed that, the compiler would still believe the annotation.

Judging a Hex package: does it build on both targets if you claim both, does it use a NIF (which means a C compiler at build time and a BEAM-only artifact), is it maintained against the compiler version you pinned, and does its API return `Result` rather than panicking. A package whose functions panic on bad input moves the crash into your process, which is the opposite of what the type system was for.

The gap worth naming: there is no Gleam equivalent of Rails or Phoenix, and no ORM. `wisp` plus `mist` plus `gleam_pgo` gives you a service and you write the glue — perhaps two hundred lines, which is the point. Anything larger you would be borrowing from Elixir anyway, and then the type boundary is yours to maintain.

## Where it hurts at scale

- **Ecosystem size.** The standard library is good and the surrounding set is small; anything beyond HTTP, JSON and OTP means writing an `@external` wrapper over an Erlang or Elixir library, and then you own the type boundary.
- **No typeclasses.** Generic containers and codecs cannot be written once for all types. You either duplicate, pass a record of functions, or generate code — and each choice shows up in the codebase's shape.
- **Interop is where the types stop.** Erlang and Elixir libraries are untyped from Gleam's point of view, so every call needs a hand-written type and a conversion. A large Elixir dependency becomes a large hand-written binding layer.
- **Target divergence.** `Int`, `String` and concurrency differ between BEAM and JavaScript. A package that supports both needs tests on both, and code that is correct on one target can be wrong on the other in ways the compiler cannot see.
- **Debugging is BEAM-shaped.** Crash reports, `observer` and `:sys` are Erlang tools with Erlang vocabulary; a team without BEAM experience spends its first incident learning them.
- **Deployment is not a single binary.** `gleam export erlang-shipment` gives a release directory with boot scripts, so containerising means shipping ERTS or depending on the host's Erlang installation.
- **The language still moves.** Minors land every few weeks, compiler warnings change, and the code generator has been rewritten within the last year. Pin the compiler and read the release notes on upgrade.

## Security

- **Atom creation from user input.** Atoms are never garbage collected; converting request data to atoms (via an Erlang interop call such as `binary_to_atom`) lets an attacker exhaust the atom table and kill the VM. Keep user data as `String` and match against a fixed set of atoms.
- **`let assert` and `todo` on the request path.** Unvalidated input becomes a crash, and a crash loop is a denial of service. Validate at the boundary and return `Result`.
- **String-built SQL.** Gleam has no interpolation safety net: passing a concatenated string to a database driver is injection. Use the driver's parameterised query API with typed arguments.
- **Loose JSON decoding.** Decoding into records with defaults for missing fields turns an absent `role` into a privileged one. Require the fields and reject unknown shapes.
- **Secrets printed by `echo` / `io.debug`.** Both write to stderr and both survive into production if nobody removes them. Strip before deploy; log through a logger with levels instead.
- **Session and cookie secrets left at defaults.** `wisp` and `mist` need an explicit secret key and secure cookie flags; a default or empty key makes sessions forgeable.
- **Open distribution on the BEAM.** A node started with a known cookie and a listening distribution port exposes `:rpc` — full remote code execution. Bind to localhost, set a real cookie, and never expose the epmd port.
- **`@external` straight into `eval` or `innerHTML` on the JS target.** The type system stops at the interop boundary; a DOM write of user data is XSS. Keep JS-side writes to `textContent`.

## Interop and FFI

`@external` is the only door out of Gleam, and it is deliberately explicit: you state the target, the module and the function name, and you supply the type. Nothing checks that the type matches reality — that is your job, and the conversion belongs in one small function.

```gleam
import gleam/bit_array
import gleam/dynamic

if erlang {
  @external(erlang, "erlang", "system_time")
  fn system_time() -> Int
}

if javascript {
  @external(javascript, "./clock.mjs", "now")
  fn system_time() -> Int
}

pub fn now_millis() -> Int {
  system_time()
}
```

The rules that keep this safe:

- **One wrapper per external.** Never call an `@external` from domain code; wrap it, convert the result to a Gleam type, and return `Result` where the host can fail.
- **Match the real arity and shape.** Erlang functions are `Module:Function/Arity`; a mismatch is a `function_clause` or `badarg` at run time, not a compile error.
- **`gleam/dynamic` for unknown shapes.** When the host returns `dynamic.Dynamic`, decode it with `dynamic.int`, `dynamic.string` and `dynamic.field` rather than asserting a type.
- **Guard by target.** `if erlang { }` and `if javascript { }` blocks and `@target(erlang)` on a function keep BEAM-only code out of a JS build, so a package can support both without `#if`-style noise.
- **Elixir libraries work the same way.** `@external(erlang, "Elixir.MyApp.Helpers", "run")` calls an Elixir module; the arguments are Erlang terms, so a Gleam `String` is a binary and a Gleam record is a tuple with an atom tag.
- **Callbacks cross both ways.** `gleam/erlang/process` gives you `Subject(msg)` as a typed handle to a process mailbox, which is how Erlang code can call back into a Gleam actor without either side knowing the other's types.

## Deployment and releases

`gleam export erlang-shipment` produces a release directory: compiled BEAM files, the dependency applications, `bin/my_app` and an `entrypoint.sh`. It is not a single binary — the ERTS is not bundled — so your container ships an Erlang runtime or depends on the image's.

```bash
gleam export erlang-shipment
ls build/erlang-shipment
# bin/  entrypoint.sh  lib/  releases/
./build/erlang-shipment/entrypoint.sh run     # start
./build/erlang-shipment/entrypoint.sh eval 'my_app@main.hello()'
```

A two-stage image that keeps the build toolchain out of the runtime:

```dockerfile
FROM erlang:27-alpine AS build
RUN apk add --no-cache git build-base
COPY --from=ghcr.io/gleam-lang/gleam:v1.19.2 /gleam /usr/local/bin/gleam
WORKDIR /app
COPY gleam.toml manifest.toml ./
RUN gleam deps download
COPY src ./src
COPY test ./test
RUN gleam export erlang-shipment

FROM erlang:27-alpine
WORKDIR /app
COPY --from=build /app/build/erlang-shipment ./
ENV RELEASE_COOKIE=change-me-before-deploy
EXPOSE 8000
ENTRYPOINT ["/app/entrypoint.sh", "run"]
```

Four operational rules that the BEAM punishes you for ignoring:

1. **The distribution cookie is a root credential.** A node with a known cookie and a reachable distribution port accepts `:rpc` from anyone, which is remote code execution. Set `RELEASE_COOKIE` from a secret, never the default, and do not publish port 4369 (epmd) or the distribution port outside the pod.
2. **Configuration comes from the environment at start-up, not from a compiled-in file.** Read it once in `main`, validate it into a typed record, and fail loudly — a missing database URL should stop the release, not surface as a `badarg` on the first request.
3. **Health checks need a real endpoint.** A BEAM node answers TCP long before the supervision tree is up; expose a `/healthz` handler in `wisp` that reports readiness, and point the orchestrator at that rather than at the port.
4. **Logs go to stdout as one line per event.** The Erlang logger writes to stderr by default with multi-line reports; configure a single-line formatter, or your log aggregator will split every crash report into twenty events.

For the JavaScript target the artifact is different in kind:

```bash
gleam export javascript
# build/dev/javascript/my_app/ holds ESM modules
npx esbuild build/dev/javascript/my_app/my_app.mjs \
  --bundle --minify --platform=node --format=esm --outfile=dist/app.mjs
node dist/app.mjs
```

`gleam export javascript` writes modules, not a bundle; you still need a bundler for a Node deploy or a browser build, and `esbuild` is the one the Gleam templates use. `gleam.toml`'s `[javascript] runtime = "node" | "deno" | "bun"` decides what the generated code assumes about the host, and getting it wrong produces an `import` that resolves on one runtime and not another.

Two release-hygiene items. Pin the compiler in the image (`v1.19.2` above, not `latest`) so a rebuild six months from now compiles the same source with the same rules. And keep `manifest.toml` in the build context — `gleam deps download` resolves exactly what it says, which is the only thing standing between you and a surprise minor of `gleam_stdlib` on deploy day.

## Review checklist

1. No `let assert` or `todo` on data that came from outside the process.
2. Every `Result` is either propagated or explicitly converted; no `let assert Ok(_)` shortcut.
3. No `_ ->` added to a `case` over a type the project owns.
4. Recursion uses accumulators or `list.fold`; no `list.append` or `<>` inside a loop.
5. Interop calls are wrapped in a typed function that converts shapes, with a test for the failure shape.
6. New `@external` declarations carry the correct arity and are covered by a test on each supported target.
7. Target-specific code is behind `@target` or `if erlang { }`, and CI builds both targets if the package claims both.
8. `pub` is used deliberately; module internals stay private, and `internal_modules` covers anything not meant for consumers.
9. `manifest.toml` is updated and committed alongside `gleam.toml`.
10. `gleam format --check` and `gleam build --warnings-as-errors` pass.
11. Tests cover the `Error` branch, not only the `Ok` path.
12. Nothing new logs request payloads, tokens or personal data.

## Primary sources and version checks

- [Gleam documentation](https://gleam.run/documentation/)
- [The Gleam language tour](https://tour.gleam.run/)
- [Writing Gleam](https://gleam.run/writing-gleam/)
- [Gleam release notes on GitHub](https://github.com/gleam-lang/gleam/releases)
- [gleam_stdlib reference](https://hexdocs.pm/gleam_stdlib/)
- [gleam_otp reference](https://hexdocs.pm/gleam_otp/)
