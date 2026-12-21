# Elixir

## Snapshot
Functional, immutable, on the BEAM VM: lightweight processes, preemptive scheduling, supervision trees, "let it crash". Pattern matching and the pipe operator are the core idioms. No mutable state — state lives in a process and is changed by messages.

## Commands
```bash
mix deps.get
mix compile --warnings-as-errors
mix test
mix test test/app_test.exs:42
mix format --check-formatted
mix credo --strict
mix dialyzer
mix deps.audit && mix hex.audit
iex -S mix                # REPL with the app loaded
iex -S mix phx.server
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Match failure on a struct/tuple | `FunctionClauseError` / `MatchError` | handle the unexpected shape explicitly; let it crash where a supervisor restarts |
| `Map.get` returning nil, then a call | `KeyError` or a nil crash | pattern match `%{key: v}`, or `Map.fetch`/`fetch!` |
| Silent `rescue` | lost error | log with context, or let it crash |
| Unbounded process spawning | memory/process explosion | `Task.async_stream` with `max_concurrency`, or a pool |
| Blocking a GenServer | whole server stalls | do the slow work outside, or `handle_continue` |
| Shared state in module attributes | stale values | `@` is compile-time; use a process or ETS |
| ETS table not owned by a long-lived process | table vanishes | create it in a supervised GenServer |
| N+1 queries with Ecto | slow | `preload`, `join`, `Repo.preload` |
| Atom creation from user input | atom table exhaustion (VM crash) | never `String.to_atom/1` on input; use `to_existing_atom` |
| String vs charlist confusion | wrong function clause | `~s`/binaries everywhere; charlists only for Erlang interop |
| Timezone-less `NaiveDateTime` | wrong times | `DateTime.utc_now()`, store UTC |
| OTP app not started in test | `:noproc` errors | `start_supervised!` |

## Debugging
`IEx.pry()` inside code with `iex -S mix` for a breakpoint; `:observer.start()` for a live process view; `:sys.get_state(pid)` to inspect a GenServer; `Process.info(pid)` for mailbox size (a growing mailbox is the classic sign of a slow consumer). `:erlang.process_info` and `:recon` for production. Errors in Elixir are usually pattern mismatches — read the value that failed to match, not the stack.

## Error decoder
`FunctionClauseError` → no clause matched the arguments; the message shows the value. `KeyError` → a missing map key. `** (exit) :noproc` → the process is not running (not started or crashed). `could not compile dependency` → a version/OTP mismatch. `(DBConnection.ConnectionError)` → the pool is exhausted. Full table: `../core/error-message-decoder.md`.

## Performance
`:fprof`/`:eprof` sparingly; `:telemetry` plus `:observer` in practice. Wins: `Task.async_stream` with bounded concurrency, `Stream` instead of `Enum` for large data, `:ets` for hot read-mostly state, `preload` in Ecto, avoid building huge lists (use streams), binary pattern matching instead of regex where possible, and check mailbox lengths before blaming the database.

## Review checklist
1. Every function head handles the shapes it can actually receive.
2. No `String.to_atom` on external input.
3. GenServers do not block; slow work is off the critical path.
4. Concurrency is bounded; no unbounded `Task` spawning.
5. Ecto preloads present on list endpoints.
6. Supervisors restart the right things; `:temporary` where a restart loop would be worse.
7. `mix format`/`credo`/`dialyzer` clean; warnings as errors.
8. Tests use `start_supervised!` and cover the failure path.
