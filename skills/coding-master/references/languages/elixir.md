# Elixir

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Functional, immutable, dynamically typed with pattern matching and protocols; optional success typing via Dialyzer; structs + behaviours instead of classes |
| Runtime or VM | BEAM (Erlang/OTP): preemptive reduction-based scheduling, one scheduler per core, per-process GC, millions of lightweight processes |
| Package and build tool | `mix` + Hex (`mix.exs`, `mix.lock`); `mix release` for OTP releases |
| Test runner | ExUnit (`mix test`); `stream_data` for property tests; `bypass`/`mox` for external calls and behaviours |
| Linter | Credo (`mix credo --strict`) plus `mix compile --warnings-as-errors`; Dialyzer for type errors |
| Formatter | `mix format` (built in, configured by `.formatter.exs`) |
| Debugger | IEx (`IEx.pry`, `break!`), `dbg/2`, `:sys.get_state/trace`, `:observer.start()`, `:recon` in production |
| Profiler | `mix profile.fprof`, `:eprof`, `:tprof` (OTP 27+), `:cprof`; `:recon` for process and memory ranking |

## Snapshot

Elixir is a functional, immutable language running on the BEAM, Erlang's virtual machine, which is why the type system is dynamic but the runtime is unusually robust. There are no objects: data is immutable maps, lists, tuples and structs, and `=` is a match, not an assignment. State does not exist in a mutable location — it lives inside a process, and you change it by sending a message that produces a new state. Failure is a design principle: a process crashes, a supervisor restarts it with a known-good state, and the rest of the system never notices, which is what "let it crash" means in practice. Concurrency is cheap enough to be the default structuring tool — a process per connection, per job, per cache entry — with preemptive scheduling, so no process can starve the VM. Code is compiled to BEAM bytecode by `mix` and shipped as an OTP release, and it is used today for Phoenix web applications, real-time and presence systems (channels, LiveView), IoT and embedded (Nerves), and high-concurrency backends where a single node should hold hundreds of thousands of connections.

## Project structure

```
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

The three misplacements that bite: writing logic in `router.ex` or `application.ex`, where it is untestable in isolation; putting mutable state in a module attribute (`@counter`) or a bare `Agent`, instead of a supervised process under the tree; and calling `System.get_env/1` in `config/config.exs`, which is evaluated at compile time, so a release bakes in whatever the environment held on the build machine. Test helpers that live in `test/support/` but are not listed in `elixirc_paths(:test)` fail with `UndefinedFunctionError` for the same reason.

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
mix deps.unlock --check-unused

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
```

```bash
# quality gates
mix format
mix format --check-formatted
mix credo --strict
mix dialyzer                          # needs {:dialyxir, only: [:dev], runtime: false}
mix hex.audit                         # retired packages
mix deps.audit                        # known CVEs, needs {:mix_audit, ...}
mix xref graph --label compile-connected   # compile-time dependency cycles
mix compile --force --warnings-as-errors

# database
mix ecto.create && mix ecto.migrate
mix ecto.gen.migration add_index_to_users
mix ecto.rollback

# package and ship
MIX_ENV=prod mix release
MIX_ENV=prod mix release --overwrite
mix docs                              # ex_doc

# profile
mix profile.fprof --mfa "MyApp.Worker.run/0" --warmup true
mix profile.eprof -e "MyApp.Worker.run()"
```

## Idioms that matter

- Match on the shapes you accept and let anything else crash at the function head. A `FunctionClauseError` naming the unexpected value is a better bug report than a `nil` propagating through six layers.
- Use `{:ok, value}` / `{:error, reason}` for expected failure and `with` to chain them; use `!` functions (`Repo.insert!`, `Map.fetch!`) only where a failure is genuinely a bug.
- Never call `String.to_atom/1` on external input. Atoms are not garbage collected and the table is finite (about one million by default), so user-controlled atoms are a remote kill switch. Use `String.to_existing_atom/1` or keep keys as strings.
- Config is evaluated at compile time. Anything that can differ between build and run — secrets, hostnames, pool sizes, ports — belongs in `config/runtime.exs`; `Application.compile_env/3` makes the compile-time dependency explicit when you want it.
- Keep `handle_call/3` fast. Anything slow (HTTP, a big query, a file) goes in a `Task`, in `handle_continue/2`, or in a separate process; a blocked GenServer serialises every caller behind it and they time out at 5 seconds by default.
- Bound every fan-out: `Task.async_stream(enum, fun, max_concurrency: 10, timeout: 15_000, on_timeout: :kill_task)`. Unbounded `Task.async` in a `map` is how a queue drains the VM's memory.
- `Stream` for pipelines over large or infinite data, `Enum` only when you need the whole result. `Stream` composes and stays lazy; `Enum.map` materialises.
- `++` copies its left argument, so building a list in a loop with `list ++ [x]` is quadratic. Prepend and `Enum.reverse/1` at the end, or use `Enum.reduce` with an accumulator.
- Supervise everything that owns state, including ETS tables: a table created with `:ets.new/2` dies with its creating process, so create it in a `GenServer`'s `init/1` under the tree.
- Store times as UTC (`DateTime.utc_now/0`), convert to a time zone only for display. `NaiveDateTime` is a wall-clock value with no zone and silently compares wrong across zones and DST.
- Pattern match structs, not maps, at boundaries: `%User{} = user` documents the type and fails fast on the wrong shape; `Map.get(map, :id)` defers the failure.
- Log with metadata, not interpolation: `Logger.info("job done", job_id: id)` keeps the message static and lets the level filter drop the cost; `"job #{inspect(id)} done"` pays for the string every time.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Unhandled value shape at a function head | `FunctionClauseError` / `CaseClauseError` in production logs, often on a `nil` | add the clause, or match the struct at the boundary so the wrong shape fails at the call site |
| `String.to_atom/1` on user input | VM dies with `system_limit`, atom table full, unrecoverable | `String.to_existing_atom/1`, or keep keys as binaries |
| Config read at compile time | the release has the build machine's database URL / empty secret | move to `config/runtime.exs`, read with `System.fetch_env!` |
| Slow work inside `handle_call/3` | callers time out after 5s, `GenServer.call` exits, mailbox grows | `Task`, `handle_continue/2`, or a separate worker process |
| Unbounded process or task spawning | memory and scheduler pressure, then the whole node degrades | `Task.async_stream` with `max_concurrency`, `Task.Supervisor`, or a `PartitionSupervisor` |
| ETS table owned by a short-lived process | `ArgumentError: the table identifier does not refer to an existing ETS table` | create it in a supervised `GenServer`'s `init/1` |
| N+1 queries in Ecto | a list endpoint issues one query per row | `preload`, `join`, `Repo.preload/3` |
| `Map.get/2` then use the result | `nil` reaches a function that cannot take it | `Map.fetch!/2`, `Map.get(map, key, default)`, or match `%{key: v}` |
| `++` or `length/1` inside a loop | quadratic time on real data, invisible in tests | prepend + `Enum.reverse/1`, keep the count in the accumulator |
| Charlist vs binary confusion | `FunctionClauseError` on a list where a binary was expected | use `~s`/`"..."` and `<>`; charlists only for `:erlang` interop, written as `~c"..."` |
| Silent `rescue`/`try` around everything | errors disappear, the caller gets a wrong-but-plausible result | rescue only errors you can act on, log with context, otherwise let it crash |
| `handle_info/2` without a catch-all | a stray `:DOWN` or `:timeout` message crashes the server | add a catch-all that logs and ignores, or subscribe to only what you handle |
| `Application.get_env/2` cached in a module attribute | value changes at runtime have no effect | call it per use, or `Application.compile_env/3` if compile-time is intended |
| Sub-binary holding a large binary alive | memory far above the data you think you keep (a 100-byte slice pins a 10MB binary) | `:binary.copy/1` on the small part before storing it |
| Unsupervised `Task.async` in a request path | orphaned processes, no restart, crashes lost | `Task.Supervisor.async_nolink/3` under the tree |
| Test helpers not compiled | `UndefinedFunctionError` for a function that exists | add `"test/support"` to `elixirc_paths(:test)` |
| `Process.sleep/1` to wait for async work | flaky tests, slow suites | `assert_receive`, `:sys.get_state`, or a synchronous handshake |
| `NaiveDateTime` for stored times | wrong ordering across zones, DST bugs | `DateTime.utc_now/0`, store UTC, convert on display |

## Debugging

Attach IEx to the running system: `iex -S mix` for dev, `iex --sname debug --remsh app@host` for a release. `require IEx; IEx.pry()` inside a function drops you into a shell with every binding in scope and blocks that process only; `break! MyApp.Worker.handle_call/3` sets a breakpoint without editing code. In a live node, `:sys.get_state(pid)`, `:sys.trace(pid, true)` and `:sys.log(pid)` inspect and trace a GenServer without stopping it, and `:observer.start()` gives a GUI over processes, memory and the supervision tree.

An Elixir stack trace is usually less informative than the failing value: the exception message shows the exact term that failed to match (`no function clause matching in MyApp.parse/1` followed by the argument). Read the argument first, the clause second, and the stack last — the frame that matters is the first one in your own code.

```bash
iex -S mix                                  # then IEx.pry / break! / dbg()
iex --sname debug --remsh my_app@localhost  # attach to a running node
mix test test/my_app_test.exs:42            # isolate one failing test
mix test --failed                           # rerun only what failed
MIX_ENV=test mix test --trace               # sequential, verbose, for ordering bugs
mix profile.fprof --mfa "MyApp.run/0"       # where the time goes, per call
:erlang.process_info(pid, :message_queue_len)   # in IEx: is the consumer behind?
:sys.get_state(pid)                         # what the GenServer actually holds
:observer.start()                           # process tree, memory, scheduler load
:recon.proc_count(:memory, 10)              # top memory consumers in production
```

The three tells. One: a `FunctionClauseError` whose argument is `nil` or `:error` — an earlier `{:ok, _}` result was matched loosely or ignored, so the failure is upstream at the call that returned it. Two: `GenServer.call` timeouts together with a rising `message_queue_len` — one slow clause in `handle_call/3`, not a network problem. Three: memory climbing with a flat object count — a sub-binary pinning a large parent, or an ETS table nobody is deleting from; check `:ets.all()` and `:recon.bin_leak/1` before blaming the database.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `** (FunctionClauseError) no function clause matching in MyApp.parse/1` | No clause accepted the argument; the message prints the value | read the argument, add the clause or fix the caller |
| `** (MatchError) no match of right hand side value: {:error, ...}` | A pattern match on `=` failed, usually `{:ok, x} = Repo.insert(cs)` | handle both tuples, or use `Repo.insert!/1` where failure is a bug |
| `** (CaseClauseError) no case clause matching: ...` | A `case` has no arm for the value | add the arm; the value shown is the fix |
| `** (WithClauseError) no with clause matching: ...` | A `with` fell through to its `else` and no clause matched | add an `else` arm for that shape |
| `** (KeyError) key :id not found in: %{...}` | A map access `map.id` on a map without the key | `Map.fetch/2`, `Map.get/3`, or match the key |
| `** (UndefinedFunctionError) function Foo.bar/1 is undefined (module Foo is not available)` | The module did not compile, or the name/arity is wrong | check arity, `mix compile`, and that the module is in `lib/` |
| `** (exit) :noproc` | The process is not alive — never started, or crashed and is not supervised | start it under the tree; in tests use `start_supervised!/1` |
| `** (exit) {:timeout, {GenServer, :call, [...]}}` | The call exceeded its 5s default | make the handler fast, or pass an explicit timeout and rethink the design |
| `** (DBConnection.ConnectionError) connection not available and request was dropped` | The Ecto pool is exhausted or the DB is slow | fix the slow query, raise `pool_size`, check for leaks of checked-out connections |
| `** (Ecto.NoResultsError) expected at least one result but got none` | `Repo.get!`/`Repo.one!` found nothing | use the non-`!` variant and handle `nil` |
| `** (Ecto.ChangeError) value ... does not match type :integer` | A changeset field got the wrong type before hitting the DB | validate/cast in the changeset, not in the controller |
| `** (ArgumentError) errors were found at the given arguments: * 1st argument: the table identifier does not refer to an existing ETS table` | The ETS owner died | own the table from a supervised process |
| `** (Protocol.UndefinedError) protocol String.Chars not implemented for: ...` | Interpolation or `to_string` on a struct/map | implement the protocol, or use `inspect/1` |
| `** (CompileError) ... undefined function foo/1 (there is no such import)` | A missing `import`/`alias`, or a dep not in `mix.exs` | add the dependency or the import, then `mix deps.get` |

## Performance

The cost is rarely CPU in your Elixir code: it is a blocked process serialising a queue, unbounded concurrency, an N+1 query, or data copying you did not see (`++` on a growing list, a sub-binary pinning a large parent, `Enum` materialising a stream). Measure by finding the slow process first (`:recon`, `:observer`, mailbox lengths), then the slow function (`mix profile.fprof`, `:eprof`, `:tprof`), then the query (`Ecto` telemetry, `Repo` logs).

1. Fix the query: `preload` instead of per-row lookups, an index for the filter, and `Repo.stream` for large exports. This is usually the whole problem.
2. Bound concurrency with `Task.async_stream/5` and an explicit `max_concurrency`; more parallelism is not faster once the DB or an external API is the bottleneck.
3. Stop blocking GenServers: move slow work to `handle_continue/2` or a `Task`, and let the caller return immediately.
4. Make the pipeline lazy: `Stream` instead of `Enum`, `Enum.reduce` instead of repeated `++`, avoid building the full list when you only need a fold.
5. Use ETS for read-mostly shared state (`read_concurrency: true`, `write_concurrency: true`) instead of asking a GenServer for the same value on every request.
6. Release binaries: `:binary.copy/1` on any small slice you keep, and avoid holding on to request bodies.
7. Only then tune the VM: `:erlang.memory()`, scheduler utilisation, and the binary allocator, and check whether the node is simply undersized.

The waste of time: micro-optimising pure functions and swapping `Enum` for hand-written recursion before you have a profile. Elixir's per-process GC and cheap function calls mean the arithmetic rarely matters, and rewriting a readable pipeline into recursion usually costs readability and buys nothing while the real cost — a query per row, or a blocked GenServer — stays in place.

## Security

- **Atom exhaustion via `String.to_atom/1`.** Atoms are permanent and the table is finite, so any endpoint that converts user input to atoms can be used to kill the VM. Use `String.to_existing_atom/1`, or keep keys as binaries and compare strings.
- **Deserialising untrusted terms.** `:erlang.binary_to_term/1` can create atoms and, with the wrong payload, be a code-execution gadget. Pass `[:safe]`, and prefer `Plug.Crypto.non_executable_binary_to_term/2` for anything from a cookie or a request body. Never `Code.eval_string/1` on data.
- **SQL injection through `fragment/1` and raw SQL.** Interpolating into the fragment string bypasses parameterisation: `fragment("x = #{value}")` is injectable, `fragment("x = ?", ^value)` is not. Ecto's `^` pin is the only safe path.
- **XSS through `raw/1`.** Phoenix escapes by default; every `raw/1` (or `Phoenix.HTML.raw/1`) on user content is an XSS you opted into. Sanitise with a real HTML sanitiser, or render the escaped value.
- **Leaked `secret_key_base`.** It signs and encrypts cookies, so a leak means forged sessions. Keep it in `config/runtime.exs` from the environment, never in `config.exs` or the repo, and rotate it (invalidating all sessions) if exposed.
- **Exposed distribution.** EPMD on port 4369 and `--sname`/`--name` with a weak `-setcookie` give anyone who reaches them remote code execution on the node. Never publish those ports; use a strong cookie and a private network.
- **Shell injection.** `System.cmd/3` runs the program directly, but `:os.cmd/1` goes through a shell — and any string built by interpolation into a shell command is injectable. Prefer `System.cmd/3` with an argument list.
- **Non-constant-time token comparison.** Comparing secrets with `==` leaks length and prefix through timing. Use `Plug.Crypto.secure_compare/2` for tokens, MACs and API keys.
- **Stale dependencies.** Most real Elixir breaches are an unpatched library (Phoenix, Plug, Ecto, Jason). Run `mix hex.audit` and `mix deps.audit` in CI and fail the build on findings.

## Review checklist

1. Every new function head handles the shapes it can actually receive; no `nil` reaching a clause that cannot take it.
2. No `String.to_atom/1`, `Code.eval_string/1` or bare `binary_to_term/1` on external input.
3. Config added here belongs in `config/runtime.exs`, not `config.exs`, if it can differ between build and run.
4. No slow work in `handle_call/3`; anything blocking is in `Task`, `handle_continue/2`, or another process.
5. Every fan-out is bounded (`max_concurrency`, `Task.Supervisor`) and every long-lived process or ETS table is under the supervision tree.
6. New Ecto code preloads or joins; no query inside a `map` over a result set.
7. `{:ok, _}`/`{:error, _}` results are matched, not ignored; no `try/rescue` that swallows a reason.
8. Times are UTC (`DateTime.utc_now/0`); no `NaiveDateTime` crossing a boundary where zones matter.
9. `mix format --check-formatted`, `mix credo --strict` and `mix compile --warnings-as-errors` pass; Dialyzer has no new warnings.
10. Tests cover the error path and use `start_supervised!/1` plus `assert_receive` rather than `Process.sleep/1`.
11. No `raw/1` on user content, no interpolated `fragment`, no secrets committed.
12. `mix.lock` is committed and `mix hex.audit` / `mix deps.audit` are clean.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://hexdocs.pm/elixir/](https://hexdocs.pm/elixir/)
