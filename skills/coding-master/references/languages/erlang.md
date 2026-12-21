# Erlang

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Concurrent, functional, single-assignment; dynamically typed, with Dialyzer success-types for optional static checking |
| Runtime or VM | BEAM (ERTS): preemptive per-process scheduling, per-process generational GC, an idle process costs a few hundred words of heap |
| Package and build tool | rebar3, dependencies from hex.pm, lockfile `rebar.lock` |
| Test runner | EUnit (`rebar3 eunit`) for units, Common Test (`rebar3 ct`) for system tests, PropEr for properties |
| Linter | `rebar3 xref` (undefined/unused calls), `rebar3 dialyzer` (types), `elvis` escript for style |
| Formatter | `erlfmt` (`erlfmt -w src/*.erl`); `rebar3 fmt` once erlfmt or rebar3_format is in `project_plugins` |
| Debugger | `observer:start()`, `debugger:start()` plus `int:i(Mod)`, `dbg` tracing, `erl_crash.dump` |
| Profiler | `recon` on live nodes, `fprof`/`eprof` for one process, `msacc` for VM time distribution |

## Snapshot

Erlang is a strict, dynamically typed functional language built around processes rather than objects: a process is a few hundred words of heap with its own mailbox, scheduled preemptively by the BEAM, and it can only affect the world by sending messages or by dying. Data is immutable and assignment is single, so "update" always means "build a new term that shares structure"; garbage collection is per-process, which is why a node with a million processes has no global pause. Fault tolerance comes from OTP: supervisors restart children into a known-good state, so the code is written to crash on the unexpected rather than defend against it. Concurrency is therefore cheap and isolation is the default, which is why the same model also buys hot code reloading and per-process introspection in production.

It is built with rebar3 into a release — an ERTS plus your compiled beams plus `sys.config` and `vm.args` — and run as a long-lived node, not a script. Today it is the substrate for messaging and realtime systems (RabbitMQ, ejabberd, CouchDB, WhatsApp's and Discord's message fan-out), telecom and payment infrastructure, and anything where "one connection goes bad" must not take the node down. Elixir is a different surface syntax on the same VM, so the runtime, tooling instincts and defects below transfer almost unchanged.

## Project structure

```
myapp/
  rebar.config              deps, profiles, dialyzer/xref/erlfmt options
  rebar.lock                resolved versions - commit this
  src/
    myapp.app.src           application resource: modules, required apps, env (template for ebin/myapp.app)
    myapp_app.erl           application behaviour: start/2 and stop/1 only
    myapp_sup.erl           top-level supervisor - the whole tree hangs off this
    myapp_worker.erl        gen_server / gen_statem holding the real logic
  include/                  headers (.hrl) used by other applications
  priv/                     static files shipped with the app, no .erl here
  test/
    myapp_worker_tests.erl  EUnit tests (test profile only)
    myapp_SUITE.erl         Common Test suite
  config/
    sys.config              runtime application env
    vm.args                 node name, cookie, scheduler flags
  _build/                   build output - never commit
```

Beginners put business logic in `myapp_app.erl`, which is only the application callback — it should start the supervisor and nothing else. They hand-edit `_build/.../ebin/myapp.app` instead of `src/myapp.app.src`, which is regenerated on every compile. They put shared records in `src/*.hrl` when another application needs them (`include/` is the public surface), and they commit `_build/` while forgetting that `rebar.lock` is the file that makes builds reproducible.

## Toolchain

```bash
# create
rebar3 new app myapp          # OTP application with a supervisor
rebar3 new lib mylib          # library, no application callback
rebar3 new release myrel      # application plus a release definition
rebar3 new escript mycli      # escript entry point

# dependencies  (rebar.config: {deps, [{jsx, "3.1.0"}]}.)
rebar3 compile                # fetches deps, then compiles
rebar3 tree                   # resolved dependency tree
rebar3 upgrade jsx            # bump one dep, rewriting rebar.lock

# build and run
rebar3 compile
rebar3 shell --apps myapp     # shell with your app started; reloads on compile
erl -pa _build/default/lib/*/ebin -s myapp

# test
rebar3 eunit
rebar3 eunit --module=myapp_worker_tests
rebar3 ct
rebar3 ct --suite=test/myapp_SUITE
rebar3 cover                  # coverage for eunit and ct runs
rebar3 proper                 # PropEr properties, when proper is a dep

# lint and type-check
rebar3 xref                   # undefined calls, unused exports
rebar3 dialyzer               # builds the PLT on first run (minutes), fast after

# format
erlfmt -w 'src/*.erl' 'test/*.erl'
rebar3 fmt                    # needs erlfmt or rebar3_format in project_plugins

# package
rebar3 as prod release        # release tree in _build/prod/rel/myapp
rebar3 as prod tar            # tarball to copy to the server
rebar3 hex publish            # publish to hex.pm (via rebar3_hex)
```

```erlang
%% debug: attach to a live node with the same cookie
erl -sname dbg -setcookie COOKIE -remsh myapp@host
%% then, in that shell
observer:start().
```

## Idioms that matter

- Let it crash. A supervisor restart into a known-good state is more reliable than defensive code around every call; handle only failures you can actually recover from.
- Match in the function head, not the body. `handle_call({get, Key}, _From, S)` gives you `function_clause` naming the offending term; the same match in the body gives `badmatch` with no idea which function was entered.
- Binaries for text, charlists only at the IO boundary. `<<"abc">>` is what every library expects; comparing a charlist to a binary is silently false and fails far from the bug.
- Never `catch Expr`. The `catch` expression discards the class and the stack trace; `try ... of ... catch Class:Reason:Stacktrace` keeps the only information that makes the report useful.
- Give every `gen_server:call` an explicit timeout. The 5 s default turns one stuck server into a 5 s stall for every caller; decide what a timeout means at the call site.
- Never do slow work in a callback. One `gen_server` handles one message at a time; spawn the work and call `gen_server:reply/2` later, or every caller queues behind it.
- Use `gen_statem` for state machines. A `gen_server` with `State = normal | waiting` loses the legal-transition check and the per-state timeout that `gen_statem` provides.
- Single assignment is a design tool. Naming each intermediate (`X1`, `X2`) is not noise — it is the data flow, and it is what makes `-spec` and Dialyzer pay off.
- `-spec` on every exported function. Dialyzer finds crashes without specs and wrong return types only with them; the first PLT build is slow and every later run is not.
- ETS for read-mostly shared state. A `gen_server:call` copies the request and the reply and serialises all callers; `ets:lookup` copies once and runs concurrently.
- Monitors over polling. `erlang:monitor(process, Pid)` plus a `'DOWN'` message is exact; `timer:sleep` plus a check is a race with latency attached.
- Records for fixed internal data, maps for open data. Records compile to tuples and are checked at compile time; maps survive a schema change without a rebuild.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Pattern that cannot match | `no function clause matching mymod:f(42)` at runtime | Read the argument in the report and add the clause, or fix the caller that sent the wrong shape |
| Match in the body instead of the head | `{badmatch, Value}` with no function name | Move the pattern into the head, or match explicitly and report the value |
| Non-exhaustive `case` | `no case clause matching {error, enoent}` | Add a catch-all that logs the unexpected value; silence is the defect, not the crash |
| Wrong type to a binary/list operation | `bad argument` with `{badarg, [{erlang, binary_to_integer, ...}]}` | Decide binary versus list at the boundary and match the shape there; convert once, not per call |
| Unbounded mailbox | `message_queue_len` climbs, latency climbs, node memory climbs | Bound producers, add backpressure, `{message_queue_data, off_heap}` for huge messages |
| Blocking a `gen_server` callback | One slow request stalls all callers; queue grows | Offload, reply later with `gen_server:reply/2`, keep the callback O(1) |
| Server not in the tree | `{noproc, {gen_server, call, ...}}` | Start it under the supervisor with the right strategy; never `spawn` production processes |
| Deadlock through calls | `{timeout, {gen_server, call, ...}}`, both processes waiting | Break the cycle: one direction uses `cast` or a monitor, never `call` back |
| Atom from external data | Node dies at `system_limit` once the atom table hits ~1,048,576 | `binary_to_existing_atom/2` inside a `try`, or keep the value a binary |
| `++` in a loop | Quadratic time on long lists, GC pressure | Accumulate reversed and `lists:reverse/1`, or build an iolist and `iolist_to_binary/1` |
| Sub-binary retaining a parent | Memory does not drop although the data looks small | `binary:copy/1` when you keep a small slice of a big binary, since the slice holds the whole parent |
| Improper list | `badarg` deep inside `lists:` functions | Build lists with comma syntax such as `[A, B]`; a cons tail is only for a real improper list |
| Polling with `timer:sleep` | Latency plus wasted wakeups | Messages, monitors and `receive ... after` instead |
| Process leak | Node memory and process count grow monotonically | `link`/`monitor` the worker and clean up on `'DOWN'` |
| Ignored `{error, Reason}` | A silent no-op that only surfaces much later | Match the tuple, log the reason, decide the retry policy at the call site |
| Unsafe variable in `case` | Compile error `variable 'X' unsafe in 'case'` | Bind the variable before the `case`, not inside one branch only |
| Hot upgrade with changed records | Old processes crash on new tuple shapes after a reload | `code_change/3` plus `-record` versioning, or restart the process instead |
| `os:cmd/1` with request data | Shell metacharacters execute | `open_port({spawn_executable, Path}, [{args, Args}])` |

## Debugging

Attach rather than reproduce: `erl -sname dbg -setcookie COOKIE -remsh myapp@host` gives you a shell inside the running node, and `observer:start()` draws the supervision tree, process count and memory so you can see which subtree is wrong before reading any code. Tracing with `dbg` needs no recompile, which is the whole point on a release you cannot rebuild.

```erlang
observer:start().
recon:proc_window(5, message_queue_len, 3).   % five busiest processes by queue
sys:get_state(myapp_worker).                  % what a gen_server is holding
sys:get_status(myapp_worker).                 % including the pending callback
dbg:tracer(), dbg:p(all, c), dbg:tpl(myapp_worker, '_', x).
process_info(Pid, [current_stacktrace, message_queue_len, reductions]).
msacc:start(1000), msacc:print().             % scheduler time: emulator vs port vs sleep
fprof:apply(myapp_worker, handle, [Req]), fprof:analyse([{dest, "fprof.analysis"}]).
```

A stack trace in Erlang is a list of `{Module, Function, Arity, Props}` frames, and the top frame is where the exception was raised — but the frame that matters is usually the caller below it, because the crash is the *consequence*. When the process died because of an exit rather than an error you get `{Reason, Stacktrace}` and the reason names the process that exited. `erl_crash.dump` (written in the CWD on VM death) is the only postmortem you get: read the slogan first, then the crashing process's stack, then `=memory` and the longest message queues.

The three tells: `{badmatch, Value}` or `function_clause` with an argument you did not expect means the caller is wrong, not the crashing function; `noproc` or `timeout` on a `call` means the process is missing from the tree or stuck in a callback, so check `sys:get_state` and the child list before touching the caller; `message_queue_len` climbing while `reductions` stays flat means the consumer is starved (blocked in a call, a NIF, or IO) and adding workers will not help.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `{badmatch, Value}` | A pattern on the left of `=` in a function body did not match | Inspect `Value`; move the pattern to the head or match and report explicitly |
| `no function clause matching mod:f(42)` | No clause accepted that argument | Add the clause, or fix the caller — the argument names the bug |
| `no case clause matching {error, enoent}` | The `case` had no branch for that value | Add a branch that logs the unexpected value |
| `bad argument ... {badarg, [{erlang, binary_to_integer, ...}]}` | Wrong type passed to a BIF | Convert at the boundary; match `<<_/binary>>` vs a list |
| `{noproc, {gen_server, call, [myapp_worker, ...]}}` | The server is not running or already dead | Add it to the supervision tree; check why it terminated |
| `{timeout, {gen_server, call, [Srv, Req, 5000]}}` | No reply within the timeout: busy, deadlocked, or crashed silently | `sys:get_state/1` the server; look for a `call` cycle |
| `{already_started, Pid}` | Something with that registered name or child id exists | Reuse `Pid`, or `supervisor:terminate_child/2` first |
| `{undef, [{mymod, f, [1], []}]}` | Module not loaded or function/arity missing | `code:which(mymod)`; check it is in `modules` of the `.app` file |
| `system_limit` | Atom table full, too many processes, or a term over the size limit | Never create atoms from input; check process counts with `erlang:system_info(process_count)` |
| `badarith` | Arithmetic on an atom, or division by zero | Guard the operands; `case D of 0 -> ...` |
| `{error, {not_started, myapp}}` at boot | A dependency is missing from `applications` in the `.app.src` | Add it there, in dependency order |
| `{error, {bad_return_value, Other}}` | An OTP callback returned the wrong shape, usually `init/1` | Return `{ok, State}` or `{stop, Reason}` exactly |
| `variable 'X' unsafe in 'case'` (compile) | `X` was bound in only one branch, then used after | Bind before the `case`, or bind in every branch |
| `{error, closed}` / `{error, eaddrinuse}` | Peer closed the socket / port already bound | Treat `closed` as normal termination; find the holder of the port |

## Performance

The cost is almost never in Erlang arithmetic. It is in message copying (sending a term copies it), in per-process GC of short-lived terms, in serialisation through a single `gen_server`, and in time the scheduler spends outside the emulator — NIFs, ports, IO. Measure in that order: `msacc:start(1000)` to see where VM time goes, `recon:proc_window/3` to find the processes that matter, `fprof` on one process only, and `cprof` for cheap call counts.

1. Fix the shape of the work first: a `gen_server:call` inside a loop over 10k rows is 10k copies and 10k round trips. Batch into one call, or send and collect.
2. Add backpressure. A growing mailbox slows every process on the node because of memory and scheduler pressure; bound the producer or make it demand-driven before micro-tuning anything.
3. Replace chatty `call`s with ETS. `ets:lookup` copies once and runs concurrently; set `{read_concurrency, true}` for read-heavy tables and `{write_concurrency, auto}` where writes are spread.
4. Build text with binaries and iolists. `++` on a growing list is quadratic; `iolist_to_binary/1` over a list of fragments is linear and avoids the intermediate copies.
5. Stop copying big terms. Pass keys and keep the data in ETS; a refc binary (over 64 bytes) is shared between processes, but a small sub-binary keeps its whole parent alive — `binary:copy/1` the slice you retain.
6. Use `persistent_term` for read-mostly configuration read on every request: reads are free, writes are a global operation, so write once at boot.
7. Only then touch the VM: scheduler count, `+sbwt`, and distribution buffer flags, and only with `msacc` output showing the specific cost you are removing.

The wasted effort is GC tuning — `min_heap_size`, `fullsweep_after`, `hibernate` — on processes that never appear in `recon:proc_window/3`. It changes nothing measurable and it is the first thing people reach for.

## Security

- Atoms from request data. `binary_to_atom/2` on user input lets anyone fill the atom table (about 1,048,576 entries) and kill the VM. Use `binary_to_existing_atom/2` in a `try`, or keep the value a binary and compare against a whitelist.
- `binary_to_term/1` on untrusted bytes. Decoding can create atoms, funs and enormous terms. Use `binary_to_term(Bin, [safe])` and bound the input size before decoding.
- `os:cmd/1` with interpolated strings. Any request value containing `;`, `|` or `$()` is command execution. Use `open_port({spawn_executable, Path}, [{args, ArgList}])`, which passes an argument vector and never a shell.
- Distribution exposed with a weak cookie. A reachable epmd (port 4369) plus a guessable cookie is remote code execution through `rpc:call`. Use a long random cookie, bind distribution with `-kernel inet_dist_use_interface`, firewall the distribution ports, or run TLS distribution.
- TLS that does not verify. `ssl:connect(Host, Port, [])` performs no peer verification. Pass `{verify, verify_peer}`, `{cacerts, ...}`, `{server_name_indication, Host}` and the hostname check.
- String-built SQL. `iolist_to_binary` concatenation into an epgsql query is injection. Use `epgsql:equery(C, "select * from t where id = $1", [Id])`.
- `public` ETS tables. Any process, including a compromised dependency, can write or delete rows. Keep tables `protected` and owned by a supervised process.
- Secrets in `sys.config`. The release tarball ships them and git keeps them. Use `${VAR}` substitution at boot with `REPLACE_OS_VARS=true`, and keep the values in the environment.

## Review checklist

1. Every `gen_server`/`gen_statem` callback has a clause for the message it did not expect, and logs it rather than crashing silently.
2. Every long-lived process is started by a supervisor with a deliberate strategy; no bare `spawn` on a request path.
3. Every `gen_server:call` has a timeout, and the caller decides what a timeout means.
4. No slow work inside a callback: no HTTP, no file IO, no `timer:sleep`, no long `lists:` fold over a large term.
5. No `list_to_atom`, `binary_to_atom` or `binary_to_term` without `[safe]` on anything that came from outside.
6. Text is binaries end to end; charlists only where `io_lib` needs them.
7. No `++` accumulating in a loop; no list built by appending to the tail.
8. `-spec` on exported functions, and `rebar3 dialyzer` and `rebar3 xref` are clean in CI.
9. Every `{error, Reason}` is matched, logged with context, and has a stated retry policy.
10. Processes that spawn or monitor others handle `'DOWN'` and `{'EXIT', ...}` and clean up their state.
11. Records shared across modules live in `include/`, and a changed record has a `code_change/3` path.
12. Tests cover the crash-and-restart path, not just the happy path of each callback.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://www.erlang.org/doc/](https://www.erlang.org/doc/)
