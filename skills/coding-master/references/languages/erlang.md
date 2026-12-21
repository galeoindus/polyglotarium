# Erlang

## Snapshot
Functional, immutable, dynamically typed, on the BEAM: millions of lightweight processes, message passing, supervision, hot code reloading. Syntax ends statements with `.`, functions with `;` between clauses. Designed for fault tolerance, not for beginners.

## Commands
```bash
rebar3 compile
rebar3 eunit
rebar3 ct                 # common_test
rebar3 dialyzer
rebar3 shell
erl -sname node1 -setcookie secret
observer:start().
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Clause not matching | `function_clause` error | read the offending argument in the error |
| `badarg` on a binary/list op | wrong type | pattern match on `<<_/binary>>` vs `[_|_]` |
| Unbounded mailbox | memory grows, latency climbs | bound producers, use `gen_server:call` with timeouts |
| `catch` swallowing exits | hidden crash | let it crash, or `try ... of ... catch Class:Reason:Stack` |
| Atom from external data | atom table exhaustion | `binary_to_existing_atom`, or keep it a binary |
| No supervision | a crash takes down the node | put processes under a supervisor with the right strategy |
| Blocking a `gen_server` | serialised bottleneck | do slow work in a spawned process |
| `timer:sleep` polling | latency and waste | messages and monitors |
| Improper lists | `badarg` deep in a call | never build `[a|b]` unless you mean it |
| Process leaks | node memory grows | link/monitor and clean up on `'DOWN'` |

## Debugging
`observer:start()` for the process tree, `process_info(Pid, [message_queue_len, current_function, stacktrace])` for a live look. `dbg:tracer()`/`dbg:p/2` for tracing calls without recompiling. `sys:get_state/1` for a `gen_server`. `erl_crash.dump` is written on a VM crash — read the slogan and the stack of the crashing process first. `error_logger`/`logger` output names the process and the reason.

## Error decoder
`{badmatch, Value}` → a pattern did not match. `{badarg, ...}` → wrong argument type. `function_clause` → no clause matched. `noproc` → the process is dead or not started. `timeout` from a `gen_server:call` → the server is busy or deadlocked. Full table: `../core/error-message-decoder.md`.

## Performance
`:fprof`/`eprof` for hotspots; `recon` in production (`recon:proc_window/3` for the busiest processes). Wins: avoid copying big binaries (use refc binaries / sub-binaries carefully), `ets` for shared reads, `binary` pattern matching over list traversal, bound process counts, tune `+K`/scheduler flags only with evidence, and check mailbox length before optimising anything.

## Review checklist
1. Every `gen_server` callback handles the unexpected message (or explicitly logs and drops it).
2. Processes are supervised; no unsupervised `spawn` in production paths.
3. Timeouts on every `call`.
4. No `atom` creation from external input.
5. Binaries, not charlists, for text.
6. `dialyzer` clean; `xref` clean.
7. Tests cover the crash-and-restart path.
8. Logs include the process id and the reason.
