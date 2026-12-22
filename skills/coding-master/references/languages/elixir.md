# Elixir

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Functional, immutable, dynamically typed, with pattern matching, protocols and behaviours. Gradual typing via the compiler's set-theoretic type inference (from 1.17) plus Dialyzer success typing; structs and behaviours stand in for classes |
| Runtime or VM | BEAM, the Erlang VM: preemptive reduction-based scheduling, one scheduler per core, per-process generational GC, millions of lightweight processes, no shared mutable state |
| Package and build tool | `mix` with Hex (`mix.exs`, `mix.lock`); `mix release` produces a self-contained OTP release with the ERTS bundled |
| Test runner | ExUnit (`mix test`), `stream_data` for property tests, `mox` for behaviours, `bypass` for HTTP fakes, `Ecto.Adapters.SQL.Sandbox` for database tests |
| Linter | Credo (`mix credo --strict`) plus `mix compile --warnings-as-errors`; Dialyzer for type errors; `mix xref` for dependency hygiene |
| Formatter | `mix format`, built in, configured by `.formatter.exs`; `import_deps` pulls Phoenix and Ecto rules in |
| Debugger | IEx (`IEx.pry`, `break!`), `dbg/2` and `dbg/1` pipelines, `:sys.get_state/trace/log`, `:observer.start()`, `:recon` in production |
| Profiler | `mix profile.fprof`, `:eprof`, `:tprof` (OTP 27+), `:cprof`; `:recon` for process and memory ranking; `:telemetry` for per-query timing |
| Release cadence | Elixir ships minor releases a few times a year with a supported OTP range; OTP itself ships roughly yearly. Pin both in `mix.exs` and CI, and check the current release before relying on a new type-inference warning |
| Where it is used | Phoenix web apps and LiveView, real-time and presence systems, IoT and embedded (Nerves), messaging pipelines, and backends where one node holds hundreds of thousands of connections |

## Snapshot

Elixir is functional and immutable, running on the BEAM, Erlang's virtual machine. There are no objects: data is maps, lists, tuples and structs, and `=` is a match, not an assignment. State does not live in a mutable location — it lives inside a process, and you change it by sending a message that produces a new state.

Failure is a design principle rather than an exception to be avoided. A process crashes, a supervisor restarts it with a known-good state, and the rest of the system never notices; that is what "let it crash" means in practice. Concurrency is cheap enough to be the default structuring tool — a process per connection, per job, per cache entry — with preemptive scheduling, so no process can starve the VM and a tight loop in one request does not stop the others.

Two honest caveats up front. The type system is dynamic: the compiler's newer inference catches provable mismatches and Dialyzer catches more, but nothing here is a proof, so the discipline that replaces static types is pattern matching at every boundary and `{:ok, _}`/`{:error, _}` tuples rather than bare values. And per-node throughput on CPU-bound work is roughly one core's worth per scheduler with no JIT — the BEAM's advantage is concurrency and fault isolation, not arithmetic, so a hot loop belongs in a NIF or another service.

Code is compiled to BEAM bytecode by `mix` and shipped as an OTP release. It is used for Phoenix applications, real-time systems over channels and LiveView, IoT and embedded with Nerves, and high-concurrency backends.

## History and versions

Elixir's version matters in two directions at once: the language, and the OTP it runs on. A feature you read about may need both. Dates below are release dates; check the changelog for the detail before you quote it in a design doc.

| Version | Date | What it changed that still matters |
|---|---|---|
| Elixir 1.0 | September 2014 | The first stable release; `mix`, `ExUnit`, protocols and behaviours were already there |
| Elixir 1.5 | July 2017 | `@impl true` on callbacks, the `Calendar` modules, `Exception.blame` for readable errors |
| Elixir 1.6 | January 2018 | `mix format` and `.formatter.exs`, `defguard`, `DynamicSupervisor`, `@deprecated` |
| Elixir 1.7 | July 2018 | `__STACKTRACE__` in `catch`/`rescue`, `Logger` metadata, `:logger` integration |
| Elixir 1.9 | June 2019 | `mix release` in core, replacing Distillery; the `Config` module and `config/runtime.exs` |
| Elixir 1.11 | October 2020 | `Application.compile_env/3`, `is_struct/1`, logger handlers replacing backends |
| Elixir 1.12 | May 2021 | Stepped ranges (`1..10//2`), `Mix.install/2` for single-file scripts |
| Elixir 1.14 | September 2022 | `dbg/2` pipelines, `PartitionSupervisor` for partitioning a process across cores |
| Elixir 1.15 | June 2023 | Charlists inspected and written as `~c"..."`, handler-based logging as the default |
| Elixir 1.17 | June 2024 | Gradual set-theoretic types: the compiler now infers and reports type mismatches |
| Elixir 1.18 | December 2024 | Type checking extended to function calls; a built-in `JSON` module alongside `Jason` |
| OTP 24 | May 2021 | The JIT (BEAM-as-Erlang compiler to native code) on x86-64, then ARM64 |
| OTP 27 | May 2024 | Native `:json` module, `:tprof`, and multiple trace sessions |

Two things this table is good for. When a blog post says "just use `config/runtime.exs`", it is post-1.9 material — before that, releases read config from `REPLACE_OS_VARS` and the answer was different. And when someone proposes a type-checking story, the honest answer is that 1.17 onwards catches provable mismatches at compile time, Dialyzer catches whole-program success typing, and neither is a static type system; the two together plus pattern matching at every boundary is the actual practice.

`mix.exs` should pin both sides explicitly, because the compiler and the VM are separate upgrade decisions:

```elixir
def project do
  [
    app: :my_app,
    version: "0.4.0",
    elixir: "~> 1.17",
    elixirc_options: [warnings_as_errors: Mix.env() != :dev],
    start_permanent: Mix.env() == :prod,
    deps: deps()
  ]
end
```

`elixir: "~> 1.17"` means 1.17 or newer within 1.x, which is what you want for a library; `"~> 1.17.0"` would cap at 1.18 and is what you want for an application you have actually tested. And `elixirc_options: [warnings_as_errors: true]` in test and prod makes the compiler's unreachable-clause and unused-variable warnings into build failures, which is the cheapest quality gate in the ecosystem.

## Language tour

**Pattern matching everywhere.** `=` matches the left pattern against the right value and binds what is unbound. `{:ok, user} = Repo.insert(changeset)` is an assertion: a mismatch raises `MatchError` with the value printed.

```elixir
%{status: status, lines: [first | _]} = order
{:ok, %User{id: id}} = fetch_user(email)
```

**Function heads dispatch on shape.** Multiple clauses, guarded, in order. This is the replacement for `if` chains and for most type checks.

```elixir
def size([]), do: 0
def size([_ | rest]), do: 1 + size(rest)
def status(%{state: :paid} = _invoice), do: :settled
def status(%{state: state}) when state in [:void, :refunded], do: :closed
```

**Pipes** pass the left value as the first argument of the right call, for readable data flow rather than wrapping every call: a two-step pipeline is clearer inline.

**Structs are maps with a name and defaults**, and they enforce their own keys. `%User{}` in a pattern documents the type and fails fast on the wrong shape, where `Map.get(map, :id)` defers the failure.

**Protocols** are open dispatch on the first argument's type: `String.Chars`, `Enumerable`, `Inspect`, `Jason.Encoder`. Implement one and your type works with `to_string`, `Enum` and the JSON encoder without touching those modules.

**Behaviours** are interfaces with callbacks: `GenServer`, `Plug`, `Ecto.Type`, `Mix.Task`. `@impl true` on each callback makes a signature mismatch a warning rather than a runtime surprise.

**`with`** chains the happy path and leaves the rest to `else`. It is the readable form of nested `case` on `{:ok, _}`.

**Comprehensions** cover `for x <- enum, filter, into: %{}` — filter, transform, accumulate — including over streams. Immutability has a cost shape: `++` copies its left operand, `Enum` materialises, `Stream` does not, and `Map.update` on a large map is a hash update rather than a copy of every value.

## The BEAM, honestly

What the runtime gives you, and what it costs.

**Preemptive scheduling by reduction count.** Each process gets a time slice of roughly 4000 reductions before the scheduler switches. A process cannot hog a core by looping forever, which is why a runaway function degrades rather than freezes the node. The exception is a NIF: native code runs without reduction accounting, so a slow NIF blocks its scheduler thread.

**Per-process garbage collection.** Each process has its own heap and is collected independently, so there are no global stop-the-world pauses of the kind a shared-heap VM produces. The trade is copying: a large term sent between processes is copied (except refcounted binaries over 64 bytes), so message design is data design.

**Processes are cheap but not free.** A few kilobytes each, and the default cap is 262144 processes (`+P` raises it). A million processes is a configuration decision, not a default.

**Isolation through links and monitors.** A crash propagates through links to the supervisor, which restarts according to its strategy (`:one_for_one`, `:one_for_all`, `:rest_for_one`). Anything holding state that must survive a crash needs either a supervisor above it or external storage.

**Hot code reloading** exists at the module level (`:code.purge/1`, `:code.load_file/2`, `:sys.change_code`), and release upgrades via `relup`/`appup` work but require discipline across every dependency. Most teams redeploy and drain instead.

**Distribution is a design decision, not a default.** Nodes cluster over EPMD and a shared cookie, with no authentication beyond that cookie and no encryption unless you add it. A cluster gives you `:global`, `Registry`, `Horde` and process placement; it also gives you split-brain, so pick a topology deliberately.

**What the BEAM does not give you:** backpressure (a mailbox is unbounded by default), flow control across a cluster, strong consistency, or fast numeric computing. Those are library or architecture problems.

## OTP in practice

The supervision tree is the application's architecture, and it is the file most reviewers skim. Get the shape right and failures localise; get it wrong and one crash takes the node down or a stuck process takes the queue with it.

**A tree with the pieces most services need.** Order matters only in that later children may call earlier ones during their own `init/1`.

```elixir
defmodule MyApp.Application do
  use Application

  @impl true
  def start(_type, _args) do
    children = [
      MyApp.Repo,
      {Phoenix.PubSub, name: MyApp.PubSub},
      {Registry, keys: :unique, name: MyApp.JobRegistry},
      {Task.Supervisor, name: MyApp.TaskSupervisor},
      {DynamicSupervisor, name: MyApp.JobSupervisor, strategy: :one_for_one,
       max_children: 5_000},
      {MyApp.Cache, []},
      MyAppWeb.Endpoint
    ]

    Supervisor.start_link(children,
      strategy: :one_for_one,
      max_restarts: 10,
      max_seconds: 5,
      name: MyApp.Supervisor
    )
  end
end
```

`max_restarts`/`max_seconds` is the circuit breaker: more than ten restarts of the same child in five seconds and the supervisor gives up and takes its parent with it, which is correct — a child crash-looping is not going to heal.

**A worker that does its slow work after `start_link` returns.** `init/1` runs inside the supervisor's start, so anything slow there blocks every later child and the supervisor's own timeout. `handle_continue/2` is the fix, not a `spawn`.

```elixir
defmodule MyApp.Job do
  use GenServer, restart: :transient

  require Logger

  def start_link(args), do: GenServer.start_link(__MODULE__, args)

  @impl true
  def init(args) do
    Process.flag(:trap_exit, true)
    {:ok, %{id: args.id, step: :queued}, {:continue, :run}}
  end

  @impl true
  def handle_continue(:run, state) do
    result = MyApp.Work.perform(state.id)
    {:stop, :normal, %{state | step: {:done, result}}}
  end

  @impl true
  def terminate(reason, state) do
    Logger.warning("job ended", id: state.id, step: inspect(state.step), reason: inspect(reason))
    :ok
  end
end
```

`:transient` means restart on abnormal exit but not on `:normal`, which is exactly the semantics of a one-shot job. `:temporary` would mean never restart — right for fire-and-forget work where a retry belongs in the queue, not the supervisor. `Process.flag(:trap_exit, true)` is what makes `terminate/2` run on a supervisor shutdown; without it, a killed process never gets to clean up.

```elixir
{:ok, pid} = DynamicSupervisor.start_child(MyApp.JobSupervisor, {MyApp.Job, %{id: id}})
```

**One process per key, without a global lock.** `Registry` plus a `:via` name gives you serialisation per entity and a clean answer to "two requests for the same account arrived at once".

```elixir
defmodule MyApp.AccountWorker do
  use GenServer

  def child_spec(%{account_id: id} = arg) do
    %{id: {__MODULE__, id}, start: {__MODULE__, :start_link, [arg]}, restart: :temporary}
  end

  def start_link(%{account_id: id} = arg) do
    GenServer.start_link(__MODULE__, arg, name: {:via, Registry, {MyApp.JobRegistry, id}})
  end

  @impl true
  def init(arg), do: {:ok, arg}
end

# callers block behind one worker per account, and different accounts run in parallel
def run(account_id) do
  case Registry.lookup(MyApp.JobRegistry, account_id) do
    [{pid, _}] -> GenServer.call(pid, :run, 30_000)
    [] -> {:error, :not_running}
  end
end
```

**Choosing a strategy.** `:one_for_one` is the default and almost always right: siblings are independent. `:rest_for_one` is for a chain where a later child depends on an earlier one — a connection pool that must restart when its configuration owner restarts. `:one_for_all` is for a group that only makes sense together, and it is a blunt instrument that turns one bad child into a full-group restart storm.

**Shutdown is a timeout, and it is short.** The default `shutdown: 5000` gives `terminate/2` five seconds before `:brutal_kill`. A `GenServer` that flushes a buffer in `terminate/2` needs that budget raised explicitly (`shutdown: 30_000`), and one that owns an ETS table does not need it at all — the table dies with the process regardless.

**Instrument the tree, do not guess at it.** `:telemetry.span/3` around the unit of work gives you duration and outcome per call, which is what turns "the API is slow" into "the pricing call at p99 is 2.4 s".

```elixir
def handle_event(event, payload) do
  :telemetry.span([:my_app, :job], %{event: event}, fn ->
    result = do_work(payload)
    {result, %{outcome: :ok}}
  end)
end
```

## Project structure

```text
my_app/
  mix.exs                    project, deps, aliases, elixirc_paths per env
  mix.lock                   exact resolved versions — commit it, always
  config/config.exs          compile-time config, imported by every environment
  config/runtime.exs         runtime config read at boot (secrets, System.get_env)
  config/test.exs            per-env overrides, imported from config.exs
  lib/my_app.ex              the top-level module / public API
  lib/my_app/application.ex  the supervision tree — children are started here
  lib/my_app/repo.ex         Ecto repo (if the app has a database)
  lib/my_app_web/            Phoenix: endpoint.ex, router.ex, controllers/, live/, components/
  priv/repo/migrations/      Ecto migrations, timestamped
  test/test_helper.exs       ExUnit.start() and Ecto sandbox mode
  test/support/              test-only modules; must be in elixirc_paths(:test)
  .formatter.exs             formatter inputs and import_deps (phoenix, ecto)
  _build/ deps/              generated; git-ignore both
```

The three misplacements that bite: writing logic in `router.ex` or `application.ex`, where it is untestable in isolation; putting mutable state in a module attribute (`@counter`) or a bare `Agent` instead of a supervised process under the tree; and calling `System.get_env/1` in `config/config.exs`, which is evaluated at compile time, so a release bakes in whatever the environment held on the build machine.

Test helpers that live in `test/support/` but are not listed in `elixirc_paths(:test)` fail with `UndefinedFunctionError` for a function that visibly exists.

## Toolchain

```bash
# create
mix new my_app --sup                  # OTP application with a supervision tree
mix new my_app --umbrella             # apps/ layout for several deployables
mix phx.new my_app --database postgres

# dependencies
mix deps.get
mix deps.tree
mix hex.outdated

# build, run, test
mix compile
mix compile --warnings-as-errors
mix run --no-halt
iex -S mix
mix test
mix test test/my_app_test.exs:42      # single test by line
mix test --failed
mix test --stale
mix test --cover

# quality gates
mix format
mix format --check-formatted
mix credo --strict
mix dialyzer                          # needs {:dialyxir, only: [:dev], runtime: false}
mix hex.audit                         # retired packages
mix deps.audit                        # known CVEs, needs {:mix_audit, ...}
mix xref graph --label compile-connected   # compile-time dependency cycles
mix xref callers MyApp.Repo

# database
mix ecto.create && mix ecto.migrate
mix ecto.gen.migration add_index_to_users
mix ecto.rollback

# docs, profile, ship
mix docs                              # ex_doc
mix profile.fprof --mfa "MyApp.Worker.run/0" --warmup true
MIX_ENV=prod mix release
MIX_ENV=prod mix release --overwrite
```

A release build sequence, in order, is worth knowing by heart:

```bash
MIX_ENV=prod mix deps.get --only prod
MIX_ENV=prod mix compile
MIX_ENV=prod mix assets.deploy        # Phoenix only
MIX_ENV=prod mix release
_build/prod/rel/my_app/bin/my_app start
_build/prod/rel/my_app/bin/my_app remote    # a shell on the running node
_build/prod/rel/my_app/bin/my_app eval "MyApp.Release.migrate()"
```

Two toolchain notes. `mix compile --warnings-as-errors` in CI is the cheapest quality gate you have, because the compiler's unused-variable and unreachable-clause warnings catch real bugs. And Dialyzer's first run builds a PLT, which takes minutes; cache `priv/plts` in CI or nobody will keep it green.

## Common tasks, with code

**A complete program.** Streaming means a 2 GB file never fits in memory; `Enum.reduce` is where laziness ends.

```elixir
defmodule WordCount do
  @moduledoc "Top N words in a file, streaming line by line."

  @spec top(Path.t(), pos_integer()) :: [{String.t(), pos_integer()}]
  def top(path, limit \\ 10) do
    path
    |> File.stream!([], :line)
    |> Stream.flat_map(&String.split(&1, ~r/[^\p{L}\p{N}']+/u, trim: true))
    |> Stream.map(&String.downcase/1)
    |> Enum.reduce(%{}, fn word, acc -> Map.update(acc, word, 1, &(&1 + 1)) end)
    |> Enum.sort_by(fn {word, count} -> {-count, word} end)
    |> Enum.take(limit)
  end
end

IO.inspect(WordCount.top("README.md", 5))
```

**A GenServer that owns an ETS table.** The table must be created by a process that stays alive, so the server's `init/1` is the only correct place. Reads bypass the server entirely.

```elixir
defmodule MyApp.Cache do
  use GenServer

  def start_link(opts \\ []), do: GenServer.start_link(__MODULE__, opts, name: __MODULE__)

  def get(key) do
    case :ets.lookup(__MODULE__, key) do
      [{^key, value}] -> value
      [] -> nil
    end
  end

  def put(key, value), do: GenServer.call(__MODULE__, {:put, key, value})

  @impl true
  def init(_opts) do
    table = :ets.new(__MODULE__, [:named_table, :public, read_concurrency: true])
    {:ok, table}
  end

  @impl true
  def handle_call({:put, key, value}, _from, table) do
    true = :ets.insert(table, {key, value})
    {:reply, :ok, table}
  end
end
```

**`with` for an expected-failure chain**, with the `else` arms naming each failure the caller can act on.

```elixir
def charge(cart_id, token) do
  with {:ok, cart} <- fetch_cart(cart_id),
       {:ok, total} <- Pricing.total(cart),
       {:ok, receipt} <- Gateway.charge(token, total),
       :ok <- Orders.record(cart, receipt) do
    {:ok, receipt}
  else
    {:error, :not_found} -> {:error, :cart_not_found}
    {:error, :declined} -> {:error, :payment_declined}
    {:error, reason} -> {:error, reason}
  end
end
```

**A bounded fan-out.** Unbounded `Task.async` inside a `map` is how a queue drains the node's memory.

```elixir
def enrich_all(ids) do
  ids
  |> Task.async_stream(&Enrich.one/1,
    max_concurrency: 8,
    timeout: 15_000,
    on_timeout: :kill_task,
    ordered: false
  )
  |> Enum.reduce({[], []}, fn
    {:ok, {:ok, value}}, {oks, errs} -> {[value | oks], errs}
    {:ok, {:error, reason}}, {oks, errs} -> {oks, [{:error, reason} | errs]}
    {:exit, reason}, {oks, errs} -> {oks, [{:exit, reason} | errs]}
  end)
end
```

**An Ecto query that does not N+1.** `preload: [:lines, customer: :address]` issues a bounded set of queries; a `Repo.get` inside a `map` over results issues one per row. `Repo.stream/2` is the answer for exports that must not load everything at once.

**A test that starts the process it needs** and asserts on the table rather than sleeping.

```elixir
defmodule MyApp.CacheTest do
  use ExUnit.Case, async: true

  setup do
    start_supervised!(MyApp.Cache)
    :ok
  end

  test "put then get round-trips" do
    assert MyApp.Cache.get("a") == nil
    assert :ok = MyApp.Cache.put("a", 1)
    assert MyApp.Cache.get("a") == 1
  end

  test "the ETS table is owned by the supervised process" do
    assert :ets.whereis(MyApp.Cache) != :undefined
  end
end
```

**An idiom, before and after: building a list.** The left is quadratic because `++` copies its left operand every iteration.

```elixir
# before: O(n^2), invisible on ten items, fatal on a hundred thousand
Enum.reduce(items, [], fn item, acc -> acc ++ [transform(item)] end)

# after: prepend and reverse once
items |> Enum.map(&transform/1) |> Enum.reverse()
```

## Idioms that matter

- Match on the shapes you accept and let anything else crash at the function head. A `FunctionClauseError` naming the unexpected value is a better bug report than a `nil` propagating through six layers.
- Use `{:ok, value}` / `{:error, reason}` for expected failure and `with` to chain them; use `!` functions (`Repo.insert!`, `Map.fetch!`) only where failure is genuinely a bug.
- Never call `String.to_atom/1` on external input. Atoms are not garbage collected and the table is finite (about one million by default), so user-controlled atoms are a remote kill switch. Use `String.to_existing_atom/1` or keep keys as strings.
- Config is evaluated at compile time. Anything that can differ between build and run — secrets, hostnames, pool sizes, ports — belongs in `config/runtime.exs`; `Application.compile_env/3` makes a compile-time dependency explicit when you want one.
- Keep `handle_call/3` fast. Anything slow (HTTP, a big query, a file) goes in a `Task`, in `handle_continue/2`, or in a separate process; a blocked GenServer serialises every caller behind it and they time out at 5 seconds by default.
- Bound every fan-out: `Task.async_stream(enum, fun, max_concurrency: 10, timeout: 15_000, on_timeout: :kill_task)`.
- `Stream` for pipelines over large or infinite data, `Enum` only when you need the whole result.
- `++` copies its left argument, so building a list with `list ++ [x]` in a loop is quadratic. Prepend and `Enum.reverse/1` at the end.
- Supervise everything that owns state, including ETS tables: a table created with `:ets.new/2` dies with its creating process.
- Pattern match structs, not maps, at boundaries: `%User{} = user` documents the type and fails fast.
- Log with metadata, not interpolation: `Logger.info("job done", job_id: id)` keeps the message static and lets the level filter drop the cost.
- Prefer `Enum.reduce/3` over threading an accumulator through a `for` comprehension; the comprehension's `into:` is for building a collectable, not for carrying state.

## Style and conventions

`mix format` fixes layout, so the conventions that matter are the ones it cannot see.

- **Naming:** `snake_case` for functions and variables, `CamelCase` for modules, `?` for boolean-returning functions (`valid?/1`), `!` for the raising variant of a function that also has a non-raising form (`Repo.insert!`).
- **One module per file, file path mirroring the module name.** `MyApp.Billing.Invoice` lives at `lib/my_app/billing/invoice.ex`.
- **`@moduledoc` on every public module and `@doc` on every public function** that is not self-evident; `mix docs` is the API surface other people read.
- **Typespecs where they pay:** public boundaries, callbacks, and anything Dialyzer needs to be useful. `@spec` on private helpers is usually noise.
- **Pipes at boundaries, not inside.** Start a pipeline with a bare value, end it with a plain call; avoid piping into a function whose first argument is not the subject.
- **`alias` liberally, `import` narrowly.** A bare `import MyApp.Helpers` makes every function's origin invisible; import only the macros and operators you need.
- **`use` is a macro, not a mixin.** Prefer `import` plus explicit calls; `use MyApp.Schema` that hides twenty functions is a module you cannot read.
- **Keep modules under a few hundred lines** and split by responsibility, not by type (`lib/my_app/accounts/user.ex` beats `lib/my_app/models/`).

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Unhandled value shape at a function head | `FunctionClauseError` / `CaseClauseError` in production logs, often on a `nil` | Add the clause, or match the struct at the boundary so the wrong shape fails at the call site |
| `String.to_atom/1` on user input | VM dies with `system_limit`, atom table full, unrecoverable | `String.to_existing_atom/1`, or keep keys as binaries |
| Config read at compile time | The release has the build machine's database URL or an empty secret | Move to `config/runtime.exs`, read with `System.fetch_env!` |
| Slow work inside `handle_call/3` | Callers time out after 5s, `GenServer.call` exits, mailbox grows | `Task`, `handle_continue/2`, or a separate worker process |
| Unbounded process or task spawning | Memory and scheduler pressure, then the whole node degrades | `Task.async_stream` with `max_concurrency`, `Task.Supervisor`, or a `PartitionSupervisor` |
| ETS table owned by a short-lived process | `ArgumentError: the table identifier does not refer to an existing ETS table` | Create it in a supervised `GenServer`'s `init/1` |
| N+1 queries in Ecto | A list endpoint issues one query per row | `preload`, `join`, `Repo.preload/3` |
| `Map.get/2` then use the result | `nil` reaches a function that cannot take it | `Map.fetch!/2`, `Map.get(map, key, default)`, or match `%{key: v}` |
| `++` or `length/1` inside a loop | Quadratic time on real data, invisible in tests | Prepend plus `Enum.reverse/1`, keep the count in the accumulator |
| Silent `rescue`/`try` around everything | Errors disappear, the caller gets a wrong-but-plausible result | Rescue only errors you can act on, log with context, otherwise let it crash |
| `handle_info/2` without a catch-all | A stray `:DOWN` or `:timeout` message crashes the server | Add a catch-all that logs and ignores, or subscribe to only what you handle |
| Unsupervised `Task.async` in a request path | Orphaned processes, no restart, crashes lost | `Task.Supervisor.async_nolink/3` under the tree |
| `Process.sleep/1` to wait for async work | Flaky tests, slow suites | `assert_receive`, `:sys.get_state`, or a synchronous handshake |

## Debugging

Attach IEx to the running system: `iex -S mix` in development, `iex --sname debug --remsh app@host` for a release. `require IEx; IEx.pry()` inside a function drops you into a shell with every binding in scope and blocks that process only; `break! MyApp.Worker.handle_call/3` sets a breakpoint without editing code. On a live node, `:sys.get_state(pid)`, `:sys.trace(pid, true)` and `:sys.log(pid)` inspect a GenServer without stopping it, and `:observer.start()` gives a GUI over processes, memory and the supervision tree.

```bash
iex -S mix                                  # then IEx.pry / break! / dbg()
iex --sname debug --remsh my_app@localhost  # attach to a running node
mix test test/my_app_test.exs:42            # isolate one failing test
mix test --failed                           # rerun only what failed
mix test --trace                            # sequential, verbose, for ordering bugs
mix profile.fprof --mfa "MyApp.run/0"       # where the time goes, per call
:erlang.process_info(pid, :message_queue_len)   # in IEx: is the consumer behind?
:sys.get_state(pid)                         # what the GenServer actually holds
:observer.start()                           # process tree, memory, scheduler load
```

An Elixir stack trace is usually less informative than the failing value: the exception message shows the exact term that failed to match (`no function clause matching in MyApp.parse/1` followed by the argument). Read the argument first, the clause second, and the stack last — the frame that matters is the first one in your own code.

Three tells. A `FunctionClauseError` whose argument is `nil` or `:error` means an earlier `{:ok, _}` was matched loosely or ignored, so the failure is upstream at the call that returned it. `GenServer.call` timeouts together with a rising `message_queue_len` mean one slow clause in `handle_call/3`, not a network problem. Memory climbing with a flat object count means a sub-binary pinning a large parent, or an ETS table nobody deletes from; check `:ets.all()` and `:recon.bin_leak/1` before blaming the database.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `** (FunctionClauseError) no function clause matching in MyApp.parse/1` | No clause accepted the argument; the message prints the value | Read the argument, add the clause or fix the caller |
| `** (MatchError) no match of right hand side value: {:error, ...}` | A pattern match on `=` failed, usually `{:ok, x} = Repo.insert(cs)` | Handle both tuples, or use `Repo.insert!/1` where failure is a bug |
| `** (CaseClauseError) no case clause matching: ...` | A `case` has no arm for the value | Add the arm; the value shown is the fix |
| `** (WithClauseError) no with clause matching: ...` | A `with` fell through to `else` and no clause matched | Add an `else` arm for that shape |
| `** (KeyError) key :id not found in: %{...}` | Map access `map.id` on a map without the key | `Map.fetch/2`, `Map.get/3`, or match the key |
| `** (UndefinedFunctionError) function Foo.bar/1 is undefined` | The module did not compile, or the name/arity is wrong | Check arity, `mix compile`, and that the module is in `lib/` |
| `** (exit) :noproc` | The process is not alive — never started, or crashed unsupervised | Start it under the tree; in tests use `start_supervised!/1` |
| `** (exit) {:timeout, {GenServer, :call, [...]}}` | The call exceeded its 5s default | Make the handler fast, or pass an explicit timeout and rethink the design |
| `** (DBConnection.ConnectionError) connection not available and request was dropped` | The Ecto pool is exhausted or the DB is slow | Fix the slow query, raise `pool_size`, check for leaked checkouts |
| `** (Ecto.NoResultsError) expected at least one result but got none` | `Repo.get!`/`Repo.one!` found nothing | Use the non-`!` variant and handle `nil` |
| `** (Ecto.ChangeError) value ... does not match type :integer` | A changeset field got the wrong type before hitting the DB | Validate and cast in the changeset, not in the controller |
| `** (Protocol.UndefinedError) protocol String.Chars not implemented for: ...` | Interpolation or `to_string` on a struct or map | Implement the protocol, or use `inspect/1` |
| `** (CompileError) undefined function foo/1 (there is no such import)` | A missing `import`/`alias`, or a dep not in `mix.exs` | Add the dependency or the import, then `mix deps.get` |

## Testing and CI

ExUnit is a plain test framework with no magic: `describe` groups, `test` names a case, `setup` returns a context map. `async: true` runs the module concurrently with others, which is safe because processes are isolated — and unsafe the moment a test touches global state, an ETS table with a fixed name, or the database without the sandbox.

Practices that keep an Elixir suite honest:

- **`start_supervised!/1` instead of `GenServer.start_link` in a test.** The child is registered under the test supervisor, so it is stopped and its state discarded after the test, even on failure.
- **`assert_receive` instead of `Process.sleep`.** A sleep is either too short (flaky) or too long (slow), and both hide the real ordering.
- **`mox` for behaviours**, with the mock defined in `test/support/mocks.ex` and `Mox.defmock/2` at the module level, not inside a test.
- **`stream_data` for anything with a shape invariant:** a codec round-trip, a normaliser, a parser. Property tests find the `nil` and the empty list that hand-written examples miss.

CI order: `mix format --check-formatted`, `mix compile --warnings-as-errors`, `mix credo --strict`, `mix test`, then `mix dialyzer` with a cached PLT, then `mix hex.audit` and `mix deps.audit`. Put the fast checks first so a style failure reports in seconds rather than after the suite.

## Phoenix and LiveView

Phoenix is a request pipeline plus a channel layer; LiveView is a process per connected browser tab that re-renders on the server and ships a diff. Both reward keeping the boundary between web code and domain code explicit.

**Contexts are the boundary.** `MyApp.Billing` exposes functions that take and return domain structs; the controller translates HTTP into those calls and the result into a response. A controller that builds an `Ecto.Query` is a controller that cannot be tested without the web layer.

```elixir
defmodule MyAppWeb.InvoiceController do
  use MyAppWeb, :controller

  alias MyApp.Billing

  def show(conn, %{"id" => id}) do
    case Billing.fetch_invoice(id, conn.assigns.current_scope) do
      {:ok, invoice} -> render(conn, :show, invoice: invoice)
      {:error, :not_found} -> conn |> put_status(:not_found) |> json(%{error: "not found"})
      {:error, :forbidden} -> conn |> put_status(:forbidden) |> json(%{error: "forbidden"})
    end
  end
end
```

**The pipeline is a list of plugs** and it is where auth, body parsing and rate limiting belong, not inside actions:

```elixir
pipeline :api do
  plug :accepts, ["json"]
  plug :fetch_session
  plug MyAppWeb.AuthPlug
  plug Plug.Telemetry, event_prefix: [:my_app, :plug]
end
```

**LiveView lifecycle, and the trap in it.** `mount/3` runs twice: once for the static HTTP render and once over the WebSocket. `connected?/1` distinguishes them, and it is the only correct place to decide whether to open a subscription or start a timer, because doing it unconditionally in the disconnected pass wastes the work and can double-subscribe.

```elixir
defmodule MyAppWeb.InvoiceLive.Index do
  use MyAppWeb, :live_view

  @impl true
  def mount(_params, _session, socket) do
    if connected?(socket), do: MyApp.Billing.subscribe()

    {:ok, stream(socket, :invoices, MyApp.Billing.list_invoices())}
  end

  @impl true
  def handle_event("delete", %{"id" => id}, socket) do
    :ok = MyApp.Billing.delete_invoice(id)
    {:noreply, stream_delete(socket, :invoices, %MyApp.Billing.Invoice{id: id})}
  end

  @impl true
  def handle_info({:invoice_created, invoice}, socket) do
    {:noreply, stream_insert(socket, :invoices, invoice, at: 0)}
  end
end
```

`stream/4` is the answer for any list that can grow: the assigns hold a stream reference, not the collection, so a thousand rows are not kept in socket state and re-diffed on every event. It needs `phx-update="stream"` on the container and a stable `id` per item. Without streams, every LiveView list is a memory line item — a few hundred kilobytes per socket times a hundred thousand sockets is a capacity plan, not a detail.

**Where LiveView is the wrong tool.** Anything with heavy client-side state and no server round trip (a drawing canvas, a spreadsheet, an offline-capable form) fights the model. Anything with per-keystroke server work needs `phx-debounce` and `phx-throttle` on the input or the socket becomes a load generator. And a page that must work with JavaScript disabled is not a LiveView page — the static render exists but nothing is interactive until the socket connects.

**PubSub and Presence.** `MyAppWeb.Endpoint.subscribe("invoices")` from a process, `Phoenix.PubSub.broadcast/3` from anywhere; `Phoenix.Presence` tracks who is connected with a CRDT so two nodes converge without a coordinator. Subscribe in `connected?` only, unsubscribe is automatic when the process dies — which is why the process-per-tab model is safe.

**Uploads** go through `allow_upload/3` with an explicit `:max_entries`, `:max_file_size` and an `accept:` list of MIME types, then `consume_uploaded_entries/3` in the event handler. Validating in the browser is a convenience; validating `entry.client_type` and `entry.client_size` server-side is the control.

## Performance

The cost is rarely CPU in your Elixir code: it is a blocked process serialising a queue, unbounded concurrency, an N+1 query, or data copying you did not see (`++` on a growing list, a sub-binary pinning a large parent, `Enum` materialising a stream). Measure by finding the slow process first (`:recon`, `:observer`, mailbox lengths), then the slow function (`mix profile.fprof`, `:eprof`, `:tprof`), then the query (Ecto telemetry, `Repo` logs).

1. Fix the query: `preload` instead of per-row lookups, an index for the filter, `Repo.stream` for large exports. This is usually the whole problem.
2. Bound concurrency with `Task.async_stream/5` and an explicit `max_concurrency`; more parallelism is not faster once the DB or an external API is the bottleneck.
3. Stop blocking GenServers: move slow work to `handle_continue/2` or a `Task` and let the caller return immediately.
4. Make the pipeline lazy: `Stream` instead of `Enum`, `Enum.reduce` instead of repeated `++`.
5. Use ETS for read-mostly shared state (`read_concurrency: true`, `write_concurrency: true`) instead of asking a GenServer for the same value on every request.
6. Only then tune the VM: `:erlang.memory()`, scheduler utilisation, the binary allocator, and whether the node is simply undersized.

The waste of time: micro-optimising pure functions and swapping `Enum` for hand-written recursion before you have a profile. Per-process GC and cheap function calls mean the arithmetic rarely matters, and rewriting a readable pipeline into recursion costs readability while the real cost — a query per row, or a blocked GenServer — stays in place.

## Where it hurts at scale

**Distribution is the hard part.** A single node scales further than most people expect; the pain starts when you add a second one. `:global` and `Registry` give you cluster-wide names, `Horde` gives you a distributed supervisor, and all of them need a story for netsplits. Decide the topology before the first deploy: one writer per key, a quorum, or sticky routing by consistent hash.

**Hot upgrades are rarely worth it.** `relup`/`appup` works and requires discipline across every dependency, including ones you do not control. Redeploying a release with a rolling drain is simpler, and it is what most teams do.

**No static types means discipline instead.** Dialyzer is whole-program and slow, and it reports success typing, so it says "no crash here" rather than "this is correct". The compiler's newer type inference narrows some of that gap; neither replaces pattern matching at every boundary.

**LiveView memory is per connection.** A few hundred kilobytes per socket times a hundred thousand users is a capacity plan, not a detail. Long lists need `phx-update="stream"` with pagination.

**A bad NIF crashes the node.** Native code bypasses the scheduler's preemption and the process's isolation: a segfault in a NIF takes down the whole VM. Keep NIFs small, wrap them in a separate process pool if they are slow, and prefer ports or an external service for anything untrusted.

**Deployment and releases.** A release bundles the ERTS, so the image is larger and the build must match the target architecture. `MIX_ENV=prod` config at build time versus `runtime.exs` at boot is the single most common release bug.

## Ecosystem and libraries

- **Web:** Phoenix for HTTP, LiveView for server-rendered interactive pages over a WebSocket, `Bandit` or `Cowboy` as the server, `Plug` for the middleware layer.
- **Data:** Ecto for schemas, changesets and queries; `Postgrex`/`MyXQL`/`Ecto.SQLite3` adapters; `Oban` for background jobs on Postgres; `Ecto.Multi` for transactional multi-step writes.
- **HTTP clients:** `Req` (built on `Finch`) for most calls, `Finch` directly for pools and streaming, `Tesla` in older codebases. Always set a receive timeout.
- **JSON:** `Jason` remains the default; OTP 27 ships a native `:json` module, which is faster for simple encode/decode and does not do structs.
- **Pipelines:** `Broadway` for multi-stage, backpressured processing over SQS, Kafka or RabbitMQ; `GenStage` underneath it.
- **Property and test:** `stream_data`, `mox`, `bypass`, `ex_machina` or plain factory functions.
- **Quality:** `credo`, `dialyxir`, `ex_doc`, `mix_audit`, `sobelow` for Phoenix security checks.
- **Native:** `rustler` for Rust NIFs, `zigler` for Zig, `elixir_make` for wrapping a C build.

Two ecosystem facts: Hex is small and mostly high quality, so an abandoned package is easy to spot — check the last release date and whether it tracks the current Elixir and OTP. And Phoenix is not the language: a plain `mix new --sup` app with `Plug` is often the right size for a service, and pulling in Phoenix for a JSON API adds a dependency surface you then have to keep patched.

## Interop and FFI

**Erlang interop is direct.** Call `:crypto.hash(:sha256, data)`, `:ets`, `:gen_server`, `:os`, `:timer`. The friction is representational: Erlang strings are charlists (lists of integers), so a function returning `'abc'` will not match a `"abc"` binary. Write charlists as `~c"abc"` so the intent is visible.

**NIFs** are the fast and dangerous path. `@on_load` plus `:erlang.load_nif/2`, or `Rustler`'s `rustler::init!` with `#[rustler::nif]`. Rules: a NIF runs on a scheduler thread with no preemption, so anything long-running must be declared dirty (`ERL_NIF_DIRTY_JOB_CPU_BOUND` or IO); any panic or segfault takes the VM with it; and every returned term must be constructed through the NIF API, not leaked from a raw pointer.

**Ports** are the safe path: an external OS process talking over stdin/stdout with the `{packet, 4}` framing convention. Slower per call, fully isolated — a crash kills the port, not the node. `Port.open({:spawn_executable, path}, [:binary, packet: 4])`.

**`System.cmd/3`** runs a program with an argument list and no shell, which is what you want; `:os.cmd/1` goes through a shell and any interpolated string into it is injectable.

**Protocols as an extension point.** `defimpl Jason.Encoder, for: MyStruct` and `defimpl String.Chars` let your types work with the ecosystem without wrappers; `defimpl Inspect` makes logs readable.

## Data modelling with Ecto

Ecto is not an ORM: a schema is a description of a row, a changeset is a validated set of changes, and a query is a data structure you compose before it reaches the database.

**Schemas describe, changesets decide.**

```elixir
defmodule MyApp.Billing.Invoice do
  use Ecto.Schema
  import Ecto.Changeset

  schema "invoices" do
    field :number, :string
    field :amount_paise, :integer
    field :status, Ecto.Enum, values: [:draft, :issued, :paid, :void], default: :draft
    field :issued_at, :utc_datetime_usec
    belongs_to :customer, MyApp.Accounts.Customer
    has_many :lines, MyApp.Billing.InvoiceLine
    timestamps(type: :utc_datetime_usec)
  end

  def changeset(invoice, attrs) do
    invoice
    |> cast(attrs, [:number, :amount_paise, :issued_at])
    |> validate_required([:number, :amount_paise])
    |> validate_number(:amount_paise, greater_than: 0)
    |> unique_constraint(:number)
    |> foreign_key_constraint(:customer_id)
    |> check_constraint(:amount_paise, name: :amount_positive)
  end
end
```

`unique_constraint` and `check_constraint` do nothing on their own — they translate a database error into a changeset error, and they only work if the database actually has that unique index or check constraint. A changeset with `unique_constraint(:number)` and a migration without the index is a race that will bite under load and never in tests.

**Migrations own the invariants.** Constraints and indexes belong in the migration, and on a large table an index needs `CONCURRENTLY` outside a transaction:

```elixir
defmodule MyApp.Repo.Migrations.AddNumberIndex do
  use Ecto.Migration

  @disable_ddl_transaction true
  @disable_migration_lock true

  def change do
    create unique_index(:invoices, [:number], concurrently: true)
    create constraint(:invoices, :amount_positive, check: "amount_paise > 0")
  end
end
```

**Several writes that must all land: `Ecto.Multi`.** It names each step so the failure tells you which one broke, and it runs in one transaction.

```elixir
def issue(invoice, actor) do
  Ecto.Multi.new()
  |> Ecto.Multi.update(:invoice, Ecto.Changeset.change(invoice, status: :issued, issued_at: DateTime.utc_now()))
  |> Ecto.Multi.insert(:audit, %MyApp.Audit.Entry{action: "issued", actor_id: actor.id})
  |> Ecto.Multi.run(:notify, fn _repo, %{invoice: inv} -> MyApp.Mailer.invoice_issued(inv) end)
  |> MyApp.Repo.transaction()
end
```

`Multi.run/3` inside a transaction is where side effects go wrong: the mailer has already sent when a later step rolls back. Either put the effect after the transaction commits, or make it idempotent and driven from the audit row.

**Big reads.** `Repo.stream/2` inside a transaction for exports; `preload` for associations, never a lookup per row; `select` only the columns you use, because `Repo.all` of a schema with a large `text` column is a memory event.

```elixir
MyApp.Repo.transaction(fn ->
  MyApp.Repo.stream(from i in MyApp.Billing.Invoice, where: i.status == :paid, select: {i.number, i.amount_paise})
  |> Stream.chunk_every(1_000)
  |> Stream.each(&write_csv_chunk/1)
  |> Stream.run()
end, timeout: :infinity)
```

**Time is UTC in the database.** `:utc_datetime_usec` everywhere, `DateTime.utc_now()` in code, and conversion to a zone at the presentation boundary only. A `NaiveDateTime` that crosses into business logic is a bug that appears once a year, in the one week when the offset changes, and nobody can reproduce it.

## Security

- **Atom exhaustion via `String.to_atom/1`.** Atoms are permanent and the table is finite, so any endpoint that converts user input to atoms can kill the VM. Use `String.to_existing_atom/1`, or keep keys as binaries.
- **Deserialising untrusted terms.** `:erlang.binary_to_term/1` can create atoms and, with the wrong payload, be a code-execution gadget. Pass `[:safe]`, and prefer `Plug.Crypto.non_executable_binary_to_term/2` for anything from a cookie or a request body. Never `Code.eval_string/1` on data.
- **SQL injection through `fragment/1` and raw SQL.** Interpolating into the fragment string bypasses parameterisation: `fragment("x = #{value}")` is injectable, `fragment("x = ?", ^value)` is not. Ecto's `^` pin is the only safe path.
- **XSS through `raw/1`.** Phoenix escapes by default; every `raw/1` on user content is an XSS you opted into. Sanitise with a real HTML sanitiser, or render the escaped value.
- **Exposed distribution.** EPMD on port 4369 and `--sname`/`--name` with a weak `-setcookie` give anyone who reaches them remote code execution on the node. Never publish those ports; use a strong cookie and a private network.
- **Shell injection.** `System.cmd/3` runs the program directly; `:os.cmd/1` goes through a shell, and any interpolated string into it is injectable.

## Review checklist

1. Every new function head handles the shapes it can actually receive; no `nil` reaching a clause that cannot take it.
2. No `String.to_atom/1`, `Code.eval_string/1` or bare `binary_to_term/1` on external input.
3. Config added here belongs in `config/runtime.exs`, not `config.exs`, if it can differ between build and run.
4. No slow work in `handle_call/3`; anything blocking is in a `Task`, `handle_continue/2`, or another process.
5. Every fan-out is bounded and every long-lived process or ETS table is under the supervision tree.
6. New Ecto code preloads or joins; no query inside a `map` over a result set.
7. `{:ok, _}`/`{:error, _}` results are matched, not ignored; no `try/rescue` that swallows a reason.
8. Times are UTC (`DateTime.utc_now/0`); no `NaiveDateTime` crossing a boundary where zones matter.
9. `mix format --check-formatted`, `mix credo --strict` and `mix compile --warnings-as-errors` pass; Dialyzer has no new warnings.
10. Tests cover the error path and use `start_supervised!/1` plus `assert_receive` rather than `Process.sleep/1`.
11. No `raw/1` on user content, no interpolated `fragment`, no secrets committed.

## Primary sources and version checks

- [Elixir documentation](https://hexdocs.pm/elixir/)
- [Elixir getting started guide](https://elixir-lang.org/getting-started/introduction.html)
- [Elixir release notes](https://github.com/elixir-lang/elixir/releases)
- [Mix.Tasks.Release](https://hexdocs.pm/mix/Mix.Tasks.Release.html)
- [GenServer behaviour](https://hexdocs.pm/elixir/GenServer.html)
- [Task and async_stream](https://hexdocs.pm/elixir/Task.html)
- [ExUnit documentation](https://hexdocs.pm/ex_unit/ExUnit.html)
- [Ecto documentation](https://hexdocs.pm/ecto/Ecto.html)
- [Erlang/OTP documentation](https://www.erlang.org/doc/)
- [Phoenix framework guides](https://hexdocs.pm/phoenix/overview.html)
