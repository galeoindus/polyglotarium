# Erlang

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Concurrent, functional, single-assignment, actor-shaped; dynamically typed with success types checked by Dialyzer as an opt-in static layer |
| Runtime or VM | BEAM (ERTS): preemptive per-process scheduling, per-process generational copying GC, JIT to native code since OTP 24 on x86-64 and aarch64 |
| Current release | OTP 29.0 shipped 13 May 2026 on the annual May train, with maintenance releases 29.1 (16 September 2026) and 29.2 (9 December 2026); check erlang.org/downloads before quoting a version |
| Package and build tool | rebar3; dependencies from hex.pm; resolved versions pinned in `rebar.lock` |
| Test runner | EUnit (`rebar3 eunit`) for unit tests, Common Test (`rebar3 ct`) for system tests, PropEr or QuickCheck for properties |
| Linter | `rebar3 xref` (undefined and unused calls), `rebar3 dialyzer` (types and impossible clauses), `elvis` escript for style |
| Formatter | `erlfmt -w` (WhatsApp's formatter); `rebar3 fmt` once `erlfmt` or `rebar3_format` is in `project_plugins` |
| Debugger | `observer:start()`, `debugger:start()` with `int:i(Mod)`, `dbg` tracing without recompiling, `erl_crash.dump` as postmortem |
| Profiler | `recon` for live nodes, `fprof`/`eprof`/`cprof` for a single process, `msacc` for where scheduler time goes |
| Error handling | Exceptions (`error`/`throw`/`exit`) plus supervision: crash the process and let a supervisor rebuild the state |
| Release cadence | One major OTP release per year, in May; OTP 27 was May 2024 and OTP 28 May 2025 — check the current release |
| Where it is used | RabbitMQ, ejabberd, CouchDB, Riak, WhatsApp's and Discord's message fan-out, telecom signalling, payment switches |

## Snapshot

Erlang is a strict, dynamically typed functional language built around processes rather than objects. A process is a few hundred words of heap with its own mailbox, scheduled preemptively by the BEAM; it can only affect the world by sending a message, by dying, or by writing to ETS. Data is immutable and assignment is single, so "update" always means "build a new term that shares structure with the old one". Garbage collection is per-process, which is why a node running a million processes has no global pause: one process's collection never touches another's heap.

Fault tolerance is not a library you add; it is the OTP structure you start with. A supervisor starts children in order, watches links, and restarts a dead child into a known-good initial state. The code is therefore written to crash on the unexpected rather than to defend against every branch — the restart is the recovery path, and it is tested by killing processes in the test suite rather than by covering every defensive branch.

The build product is a release — an ERTS plus your compiled beams plus `sys.config` and `vm.args` — run as a long-lived node, not a script. Elixir is a different surface syntax on the same VM, so everything below about the runtime, the toolchain and the failure modes applies to Elixir projects too.

## History and versions

Erlang came out of Ericsson's CS-Lab in 1986 for telephone switches, was open-sourced in 1998, and moved to an annual May release cadence under the OTP umbrella. The versions that changed how the language is written:

- R16 and 17 (2013) introduced maps and the `-spec` syntax Dialyzer reads today; OTP 21 (2018) replaced `error_logger` with `logger` and added `persistent_term`; OTP 24 (2021) shipped the JIT for x86-64 and deprecated `simple_one_for_one`.
- OTP 25 (2022) made the JIT available on aarch64 and introduced `maybe` as an experimental feature.
- OTP 26 (2023) turned `maybe` on by default, and changed the `ssl` client default to `{verify, verify_peer}` so a bare `ssl:connect/3` no longer silently skips certificate checks.
- OTP 27 (2024) added nominal types to the type language, process labels for crash reports, and a built-in `json` module.
- OTP 28 (2025) continued the annual train; check the release notes for the specifics that matter to your project.

Version-sensitive things worth pinning in a review: whether your node's `ssl` verifies by default (26+), whether `maybe` needs a feature flag (25 only), whether `simple_one_for_one` is available at all (deprecated from 24), and whether the JIT is present (24+; OTP 23 and earlier interpret).

## Language tour

Terms, not objects. There are a handful of term types and they nest freely:

```erlang
42.                                  % integer, arbitrary precision
3.14.                                % float, 64-bit IEEE
an_atom.                             % atom - interned, capped at ~1,048,576
<<"bytes">>.                          % binary
[1, 2, 3].                           % list, singly linked
{ok, [1, 2], #{a => 1}}.             % tuple (fixed arity, contiguous)
#{a => 1, <<"b">> => 2}.             % map (any key, O(log n) lookup)
fun(X) -> X * 2 end.                 % fun, closes over its environment
self().                              % a pid
make_ref().                          % a unique reference
```

Pattern matching is the only destructuring mechanism and it works in `case`, `receive`, function heads, `=`, and list comprehensions:

```erlang
handle({get, Key}, #{table := T}) when is_binary(Key) ->
    case ets:lookup(T, Key) of
        [{_, Value}] -> {reply, {ok, Value}};
        []           -> {reply, {error, not_found}}
    end;
handle({put, _Key, _Value}, _State) ->
    {reply, {error, read_only}}.
```

Guards (`when`) restrict matching to built-in predicates — `is_binary/1`, `is_integer/1`, `element/2`, `map_get/2`, comparisons — because they must be side-effect free and cheap. A user function cannot appear in a guard; if you need one, compute the value before the head or use a `case`.

Two string types coexist and this is the single most common source of confusion. `"abc"` is a list of integers `[97,98,99]`; `<<"abc">>` is a binary. Every modern library takes binaries, `io:format/2` takes either, and `==` between the two is simply false — no error, no warning. Pick binaries at every boundary and convert once.

Punctuation carries meaning: `,` separates expressions, `.` ends a function, `;` separates clauses, and a stray `.` mid-function reports "syntax error before: '.'" several lines away. `=` is match, not assignment: `{ok, X} = f()` binds or raises `badmatch`, and `X = 1, X = 2` is a `badmatch`. `_` discards; `_Name` discards but documents and silences the unused-variable warning.

Records are compile-time sugar over tuples and are the right tool for fixed-shape internal data:

```erlang
-record(user, {id :: integer(), name :: binary(), roles = [] :: [atom()]}).
%% #user{id = 1, name = <<"ada">>} compiles to {user, 1, <<"ada">>, []}
```

Because the tag is the first element, two records with the same field order are indistinguishable at runtime and a version change to the tuple shape breaks every process holding an old term. That is why records shared across applications belong in `include/` and why a hot upgrade that changes a record needs a `code_change/3` that rewrites the state.

## Project structure

```text
myapp/
  rebar.config              deps, profiles, dialyzer/xref/erlfmt options
  rebar.lock                resolved versions - commit this
  src/
    myapp.app.src           application resource: modules, required apps, env (template for ebin/myapp.app)
    myapp_app.erl           application behaviour: start/2 and stop/1 only
    myapp_sup.erl           top-level supervisor - the whole tree hangs off this
    myapp_worker.erl        gen_server / gen_statem holding the real logic
    myapp.hrl               internal records (not shared outside the app)
  include/                  headers (.hrl) other applications are allowed to use
  priv/                     static files shipped with the app, no .erl here
  test/
    myapp_worker_tests.erl  EUnit tests (test profile only)
    myapp_SUITE.erl         Common Test suite
  config/
    sys.config              runtime application env
    vm.args                 node name, cookie, scheduler flags
  _build/                   build output - never commit
```

The three mistakes that recur:

1. Business logic in `myapp_app.erl`. That module is the application callback: `start/2` starts the top-level supervisor and returns `{ok, Pid}`, `stop/1` returns `ok`. Nothing else belongs there, because nothing else can be restarted independently.
2. Hand-editing `_build/default/lib/myapp/ebin/myapp.app`. It is generated from `src/myapp.app.src` on every compile and your edit disappears. If a module is missing from `modules`, the fix is in the `.app.src`.
3. Shared records in `src/*.hrl`. `include/` is the published surface and `src/` is private; a downstream application including a `src/` header breaks on your next refactor without warning.

## Toolchain

```bash
 # create
rebar3 new app myapp          # OTP application with a supervisor
rebar3 new lib mylib          # library, no application callback
rebar3 new release myrel      # application plus a release definition
rebar3 new escript mycli      # escript entry point

 # dependencies  (rebar.config: {deps, [{jsx, "3.1.0"}]}.)
rebar3 compile                # fetches deps, then compiles
rebar3 upgrade jsx            # bump one dep, rewriting rebar.lock

 # build and run
rebar3 compile
rebar3 shell --apps myapp     # shell with your app started; reloads modules on compile
erl -pa _build/default/lib/*/ebin -s myapp

 # test
rebar3 eunit
rebar3 eunit --module=myapp_worker_tests
rebar3 ct
rebar3 ct --suite=test/myapp_SUITE
rebar3 proper                 # PropEr properties, when proper is a dep

 # lint and type-check
rebar3 xref                   # undefined calls, unused exports, deprecated calls
rebar3 dialyzer               # builds the PLT on first run (minutes), fast after

 # format
erlfmt -w 'src/*.erl' 'test/*.erl'
rebar3 fmt                    # needs erlfmt or rebar3_format in project_plugins

 # package
rebar3 as prod release        # release tree in _build/prod/rel/myapp
rebar3 as prod tar            # tarball to copy to the server
rebar3 hex publish            # publish to hex.pm (via the rebar3_hex plugin)
```

A `rebar.config` that carries the checks people forget to run by hand:

```erlang
{erl_opts, [debug_info, warnings_as_errors]}.

{deps, [{jsx, "3.1.0"}]}.

{profiles, [
    {test, [{erl_opts, [debug_info, nowarn_export_all]}]},
    {prod, [{erl_opts, [no_debug_info]}]}
]}.

{dialyzer, [{warnings, [unmatched_returns, error_handling, underspecs]},
            {plt_apps, top_level_deps}]}.

{xref_checks, [undefined_function_calls, deprecated_function_calls,
               locals_not_used, exports_not_used]}.

{project_plugins, [erlfmt]}.
```

`warnings_as_errors` is the highest-value single line in that file: it turns "unused variable" and "clause cannot match" into build failures before they reach a review.

## OTP behaviours and the supervision tree

An OTP behaviour is a callback module plus a generic process that owns the loop. You implement the callbacks; the behaviour implements the protocol, the error reporting, the sys messages, the code-change handshake and the shutdown sequence. Writing the loop yourself is how you lose `sys:get_state/1` in production.

| Behaviour | You implement | It gives you |
|---|---|---|
| `gen_server` | `init/1`, `handle_call/3`, `handle_cast/2`, `handle_info/2`, `terminate/2`, `code_change/3` | synchronous and asynchronous calls, a timeout per call, `sys` introspection |
| `gen_statem` | `init/1`, `callback_mode/0`, `StateName/3`, `terminate/3`, `code_change/4` | named states, per-state timeouts, transition checks, postponing events |
| `supervisor` | `init/1` returning child specs and a strategy | restart intensity, ordered shutdown, child introspection |
| `application` | `start/2`, `stop/1` | boot ordering, env, the top of the tree |
| `gen_event` | handler callbacks | a multicast event bus (mostly superseded by `gen_server` fan-out) |

A complete `gen_server` — the shape nearly every Erlang service is a variation of:

```erlang
-module(kv).
-behaviour(gen_server).

-export([start_link/0, put/3, get/2]).
-export([init/1, handle_call/3, handle_cast/2, handle_info/2]).

-define(TABLE, ?MODULE).
-define(TIMEOUT, 5000).

start_link() ->
    gen_server:start_link({local, ?MODULE}, ?MODULE, [], []).

%% reads bypass the server entirely: one copy, no serialisation
get(Key, Default) ->
    Now = erlang:monotonic_time(millisecond),
    case ets:lookup(?TABLE, Key) of
        [{_, Value, infinity}] -> Value;
        [{_, Value, Expiry}] when Expiry > Now -> Value;
        _ -> Default
    end.

put(Key, Value, TTL) -> gen_server:call(?MODULE, {put, Key, Value, TTL}, ?TIMEOUT).

init([]) ->
    ets:new(?TABLE, [named_table, protected, set,
                     {read_concurrency, true}, {write_concurrency, auto}]),
    {ok, #{started => erlang:monotonic_time(millisecond)}}.

handle_call({put, Key, Value, TTL}, _From, State) ->
    Expiry = case TTL of
                 infinity -> infinity;
                 Ms when is_integer(Ms), Ms > 0 ->
                     erlang:monotonic_time(millisecond) + Ms
             end,
    true = ets:insert(?TABLE, {Key, Value, Expiry}),
    {reply, ok, State};
handle_call(Request, _From, State) ->
    {reply, {error, {unknown_call, Request}}, State}.

handle_cast(_Msg, State) -> {noreply, State}.
handle_info(_Msg, State)  -> {noreply, State}.
```

Three deliberate decisions in that listing: reads go straight to ETS so they run concurrently; writes go through the server so there is exactly one writer per key; the catch-all `handle_call` returns an error instead of raising, because an unknown call is a caller bug that should be visible in the caller's stack trace, not a crash of the shared server.

The supervisor that owns it:

```erlang
-module(myapp_sup).
-behaviour(supervisor).
-export([start_link/0, init/1]).

start_link() -> supervisor:start_link({local, ?MODULE}, ?MODULE, []).

init([]) ->
    SupFlags = #{strategy => one_for_one, intensity => 5, period => 10},
    Children = [
        #{id => kv,
          start => {kv, start_link, []},
          restart => permanent,
          shutdown => 5000,
          type => worker,
          modules => [kv]}
    ],
    {ok, {SupFlags, Children}}.
```

Strategies and when each is right:

- `one_for_one` — children are independent. The default and the correct choice for most trees.
- `one_for_all` / `rest_for_one` — children are coupled: all share state that is only valid together, or the later ones depend on the earlier ones. In `rest_for_one` the child list order *is* the dependency declaration.
- `simple_one_for_one` — deprecated since OTP 24. Use a `supervisor` with `supervisor:start_child/2` for dynamic children, or `dynamic_supervisor` patterns from a library.

Restart intensity (`intensity` restarts in `period` seconds) is a real setting, not a formality. Too low and a flapping dependency takes the whole node down through escalation; too high and a permanent crash loop burns CPU forever. Five in ten seconds is a reasonable default for a leaf; a top-level supervisor should be tighter because its failure means the application is unusable.

## The shell

The shell is the development environment. Everything below runs inside `rebar3 shell` or a plain `erl`.

```erlang
%% bind and inspect
{ok, Bin} = file:read_file("data.txt").
byte_size(Bin).
X = 1 + 1.                  % X = 2

%% the shell's own variables
v(3).                       % the value of the third command's result
f().                        % forget every binding
f(X).                       % forget one

%% explore loaded code
m(kv).                      % every exported function with its -spec
m(kv, handle_call).         % one function's clauses and types
rr("include/myapp.hrl").    % load record definitions so #user{} works in the shell
rd(user, {id, name}).       % define a record ad hoc
rf(user).                   % forget it

%% runtime introspection
i().                        % all processes: memory, reductions, queue
i(self()).                  % one process in detail
process_info(self(), [current_stacktrace, message_queue_len, reductions]).
sys:get_state(kv).          % the live state of a gen_server
sys:get_status(kv).         % state plus the callback in progress
observer:start().           % GUI: supervision tree, process list, memory, ETS

%% remote: attach to a production node with the same cookie
%% erl -sname dbg -setcookie COOKIE -remsh myapp@host
nodes().
rpc:call(myapp@host, sys, get_state, [kv]).

%% tracing without a recompile
dbg:tracer().
dbg:p(all, c).                          % trace calls, print to the shell
dbg:tpl(kv, handle_call, 3, x).         % return values too
dbg:stop_clear().

%% coverage from a shell session
cover:start(), cover:compile_beam_directory("_build/default/lib/myapp/ebin").
cover:analyse(kv, coverage, module).
```

`Ctrl+G` opens the user-switch menu, where you can start, list and kill shell jobs. `h()` prints a module's help, `q().` halts cleanly, and an exception prints a class/reason/stacktrace you can paste into a bug report.

## Distribution and clustering

Two nodes talk when they share a secret and can reach each other's epmd. `erl -name a@10.0.0.1 -setcookie SECRET` uses long names, which need DNS or a literal IP; `-sname` is short names, resolvable only inside one domain. Port 4369 is epmd, and the distribution port is dynamic unless you pin it with `-kernel inet_dist_listen_min 9100 inet_dist_listen_max 9105`. Pin both in a container or the scheduler cannot route to your pod.

```erlang
node().                       % a@host
nodes().                      % currently connected peers
net_adm:ping('b@host').       % pong | pang
erlang:get_cookie().          % never log or print this
```

Full mesh is the default and it does not scale. Every connected pair keeps a TCP connection and a monitor, so 100 nodes is 4,950 links and a `nodes()` call that walks the whole set on every use. Past roughly 20–30 nodes, stop connecting everything to everything:

```text
%% vm.args
-name myapp@10.0.0.7
-setcookie ${COOKIE}
-kernel connect_all false
```

Then `net_kernel:connect_node/1` only the peers a node actually needs, and use `pg` (OTP 23+) for membership rather than `global`. `global` serialises name registration across the cluster and takes a lock to do it; `pg` is eventually consistent, cheap, and answers the question you actually have — who can do this work.

```erlang
pg:join(myapp_workers, self()),
pg:get_members(myapp_workers).
```

Netsplits are the real design constraint. `net_ticktime` (default 60 s) decides how long a silent node stays "up"; when it expires you get `nodedown` and every process monitoring that peer gets a `'DOWN'`. Both halves of a split cluster then believe the other is dead, so anything requiring a single owner — a singleton `gen_server`, a `global` lock, a `mnesia` master node — needs a quorum check before it acts. The cheap version is to compare `length(nodes()) + 1` against a configured minimum and refuse writes below it.

```erlang
-module(cluster_mon).
-behaviour(gen_server).
-export([start_link/0]).
-export([init/1, handle_call/3, handle_cast/2, handle_info/2]).

start_link() -> gen_server:start_link({local, ?MODULE}, ?MODULE, [], []).

init([]) ->
    ok = net_kernel:monitor_nodes(true, [nodedown_reason]),
    {ok, #{up => sets:new([{version, 2}])}}.

handle_call(_Req, _From, S) -> {reply, {error, unknown_call}, S}.
handle_cast(_Msg, S) -> {noreply, S}.

handle_info({nodeup, Node, _Info}, S = #{up := Up}) ->
    logger:notice("node up: ~p", [Node]),
    {noreply, S#{up := sets:add_element(Node, Up)}};
handle_info({nodedown, Node, Info}, S = #{up := Up}) ->
    logger:warning("node down: ~p reason ~p", [Node, Info]),
    {noreply, S#{up := sets:del_element(Node, Up)}}.
```

The `nodedown_reason` option gives you `noconnection` versus `connection_closed` versus `net_kernel`, which is the difference between "the peer crashed" and "the network hiccuped". Log the reason and branch on it; do not retry identically for both.

Distribution is authenticated only by the cookie and is not encrypted. Anything crossing a network you do not own needs `-proto_dist inet_tls` with certificates, or a tunnel. Treat that as a security decision made at deployment, not a performance knob.

## ETS in practice

ETS is the shared-memory layer: a table owned by one process, readable by any process, with no message passing and no serialisation. Four types, and picking the wrong one is the most common ETS mistake.

| Type | Keys | Lookup | Use for |
|---|---|---|---|
| `set` | one value per key | O(1) | the default: caches, registries, counters |
| `ordered_set` | one value per key | O(log n) | range scans, `ets:next/2`, sorted iteration |
| `bag` | many objects per key, no duplicates | O(1) per object | a work queue per key |
| `duplicate_bag` | many objects, duplicates kept | O(1) | rarely; fan-in where repeats matter |

Access is `private` (owner only), `protected` (owner writes, anyone reads — the right default) or `public` (anyone writes, which is almost always a design error). Options worth setting deliberately: `named_table` so the atom works instead of the tid, `read_concurrency` for read-heavy tables, `write_concurrency` (or `auto` from OTP 25) when writes spread across keys, `decentralized_counters` (OTP 22+) so a fixed-size table's size counter stops contending, and `compressed` for big cold values.

```erlang
Tab = ets:new(sessions, [named_table, protected, set,
                         {read_concurrency, true},
                         {write_concurrency, auto},
                         {decentralized_counters, true}]),

%% atomic increment with a default: no read-modify-write race, no server
ets:update_counter(sessions, hits, {2, 1}, {hits, 0}),

%% select copies only the columns you asked for, in chunks of 500
MS = [{{'$1', '$2', '$3'}, [{'>', '$3', Now}], [{{'$1', '$2'}}]}],
ets:select(sessions, MS, 500).
```

Three facts decide most ETS bugs.

- **The table dies with its owner.** Create it in the `init/1` of a supervised `gen_server` and it survives restarts of the workers that use it; create it inside a `spawn` and it vanishes at the first crash. `ets:give_away/3` and the `{heir, Pid, Data}` option are the escape hatches.
- **Every read copies.** `ets:lookup` copies the whole object into the caller's heap, so a 10 MB value read on every request is 10 MB of copying per request. Store keys and keep payloads elsewhere, or accept that big values do not belong in ETS.
- **`ets:tab2list/1` is a memory bomb.** It copies the entire table into one list. `ets:foldl/3`, `ets:select/3` with a limit, or `ets:first/2` plus `ets:next/2` all stream instead.

`ordered_set` compares keys with `==` semantics in term order, so `1` and `1.0` are the same key — a genuine surprise when an id arrives from JSON as a float. Range scans walk with `ets:next/2`:

```erlang
%% every {ts, event} with From =< ts < To, without copying the table
range(Tab, From, To) -> range(Tab, ets:next(Tab, From), To, []).

range(_Tab, '$end_of_table', _To, Acc) -> lists:reverse(Acc);
range(Tab, K, To, Acc) when K < To ->
    range(Tab, ets:next(Tab, K), To, [ets:lookup_element(Tab, K, 2) | Acc]);
range(_Tab, _K, _To, Acc) -> lists:reverse(Acc).
```

Two smaller ones: `ets:info(Tab, memory)` is in **words**, not bytes — multiply by `erlang:system_info(wordsize)` before you believe it; and a `bag` or `duplicate_bag` lookup returns objects in no defined order, so never build logic on insertion order there.

Writes through one owning process plus reads straight from ETS is the pattern that carries most Erlang services: exactly one writer per key, unlimited concurrent readers, and no `gen_server` in the read path.

## Idioms that matter

- Let it crash. A supervisor restart into a known-good state is more reliable than defensive code around every call; handle only the failures you can actually recover from, and let the rest escalate.
- Match in the function head, not the body. `handle_call({get, Key}, _From, S)` gives you `function_clause` naming the offending term; the same match in the body gives `badmatch` with no idea which function was entered.
- Binaries for text, charlists only at the IO boundary. `<<"abc">>` is what every library expects; comparing a charlist to a binary is silently false and fails far from the bug.
- Never `catch Expr`. The `catch` expression discards the class and the stack trace; `try ... of ... catch Class:Reason:Stacktrace` keeps the only information that makes the report useful.
- Give every `gen_server:call` an explicit timeout. The 5 s default turns one stuck server into a 5 s stall for every caller; decide at the call site what a timeout means — retry, degrade, or fail.
- Never do slow work in a callback. One `gen_server` handles one message at a time; spawn the work and `gen_server:reply/2` later, or every caller queues behind it.
- `-spec` on every exported function. Dialyzer finds crashes without specs and wrong return types only with them; the first PLT build is slow and every later run is not.
- ETS for read-mostly shared state. A `gen_server:call` copies the request and the reply and serialises all callers; `ets:lookup` copies once and runs concurrently.
- Monitors over polling. `erlang:monitor(process, Pid)` plus a `'DOWN'` message is exact; `timer:sleep` plus a check is a race with latency attached.
- Records for fixed internal data, maps for open data. Records compile to tuples and are checked at compile time; maps survive a schema change without a rebuild.

## Common tasks, with code

A supervised worker that does slow work without blocking its caller:

```erlang
handle_call({fetch, Url}, From, State) ->
    _ = spawn_link(fun() ->
            Result = case httpc:request(get, {Url, []}, [{timeout, 10_000}], []) of
                         {ok, {{_, 200, _}, _H, Body}} -> {ok, Body};
                         Other                          -> {error, Other}
                     end,
            gen_server:reply(From, Result)
        end),
    {noreply, State#{inflight => maps:get(inflight, State, 0) + 1}};
```

The `From` term is the reply channel; keeping it in the spawned fun is what makes the reply arrive at the right caller even though the callback returned immediately. The `spawn_link` is deliberate: a crash in the fetch takes the server down and the supervisor restarts it, instead of leaving the caller waiting for a reply that will never come.

`gen_statem` is the right behaviour the moment a process has more than one mode. A circuit breaker — `closed`, `open`, `half_open` — is the canonical case: each state function receives `{call, From}`, info, and `state_timeout` events, and the transition is expressed by returning `{next_state, Name, Data, Actions}`. The action `{state_timeout, Ms, cool}` is cancelled automatically when the state changes, which is precisely the semantics a `gen_server` with a `timer` reference in its state gets wrong. `callback_mode() -> state_functions` names each state as its own function; `handle_event_function` collapses them into one and is the better choice when the states are data rather than modes.

When you fan work out yourself, spawn with `spawn_monitor` rather than `spawn_link`, keep a deadline from `erlang:monotonic_time(millisecond)`, and return an explicit `{error, {timeout, Pending}}` from the `receive ... after Remaining ->` clause. The library `pmap` helpers usually hide both the deadline and what a timeout returns.

Writing a file that must not be half-written: write to `Path ++ ".tmp"` with `[raw, sync]`, then `file:rename/2`. The rename is atomic on one filesystem, which is the only reason the pattern is safe.

The before/after shape of the same fix, which is most of what Erlang performance work looks like:

```erlang
%% before: 10k calls, 10k copies in each direction, 10k chances to time out
lists:foreach(fun(Id) -> ok = store:put(Id, fetch(Id)) end, Ids).

%% after: one call, one copy, one timeout to reason about
ok = store:put_many([{Id, fetch(Id)} || Id <- Ids]).
```

The same trade appears with ETS: a `gen_server:call` in a loop over rows is a copy and a round trip per row, while one `ets:select/3` is a single copy of the answer.

## Testing and CI

EUnit covers a module in the same file or a `_tests` module; the `?_assert*` macros are the useful part because they name the failing expression.

```erlang
-module(kv_tests).
-include_lib("eunit/include/eunit.hrl").

kv_test_() ->
    {setup,
     fun() -> {ok, Pid} = kv:start_link(), Pid end,
     fun(Pid) -> gen_server:stop(Pid) end,
     fun(_Pid) ->
         [?_assertEqual(default, kv:get(missing, default)),
          ?_assertEqual(ok, kv:put(a, 1, infinity)),
          ?_assertEqual(1, kv:get(a, default)),
          ?_assertMatch({error, {unknown_call, _}}, gen_server:call(kv, nonsense))]
     end}.
```

Common Test is for the things EUnit cannot express: a whole application booted from `sys.config`, ports and sockets, timing, and `init_per_suite`/`end_per_testcase` fixtures with real teardown.

Common Test is the only place you can assert the restart path: `exit(whereis(kv), kill)`, wait a moment, then assert that a *different* pid owns the registered name. That is the one test teams skip and the one that proves the supervisor is wired.

Property tests with PropEr find the input you would not have written:

```erlang
prop_roundtrip() ->
    ?FORALL(Bin, binary(),
            begin
                {ok, Enc} = jsx:encode(#{<<"k">> => Bin}),
                {ok, #{<<"k">> := Out}} = jsx:decode(Enc, [return_maps]),
                Out =:= Bin
            end).
```

A CI sequence that fails fast and in the right order:

```bash
rebar3 compile
rebar3 xref
rebar3 fmt --check
rebar3 eunit
rebar3 ct
rebar3 dialyzer
rebar3 as prod release
rebar3 as prod tar
```

Put `dialyzer` after the tests: it is the slowest step, and a failing unit test should not wait for a PLT build. Cache `_build/default/rebar3_*_plt` between CI runs or every job pays the multi-minute PLT cost.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Unbounded mailbox | `message_queue_len` climbs, latency climbs, node memory climbs | Bound producers, add backpressure, `{message_queue_data, off_heap}` for huge messages |
| Blocking a `gen_server` callback | One slow request stalls all callers; queue grows | Offload, reply later with `gen_server:reply/2`, keep the callback O(1) |
| Server not in the tree | `{noproc, {gen_server, call, ...}}` | Start it under the supervisor with the right strategy; never `spawn` production processes |
| Deadlock through calls | `{timeout, {gen_server, call, ...}}`, both processes waiting | Break the cycle: one direction uses `cast` or a monitor, never `call` back |
| Atom from external data | Node dies at `system_limit` once the atom table hits ~1,048,576 | `binary_to_existing_atom/2` inside a `try`, or keep the value a binary |
| `++` in a loop | Quadratic time on long lists, GC pressure | Accumulate reversed and `lists:reverse/1`, or build an iolist and `iolist_to_binary/1` |
| Hot upgrade with changed records | Old processes crash on new tuple shapes after a reload | `code_change/3` plus `-record` versioning, or restart the process instead |
| `os:cmd/1` with request data | Shell metacharacters execute | `open_port({spawn_executable, Path}, [{args, Args}])` |

## Debugging

Attach rather than reproduce: `erl -sname dbg -setcookie COOKIE -remsh myapp@host` gives you a shell inside the running node, and `observer:start()` draws the supervision tree, process count and memory so you can see which subtree is wrong before reading any code. Tracing with `dbg` needs no recompile, which is the whole point on a release you cannot rebuild.

```erlang
observer:start().
recon:proc_window(5, message_queue_len, 3).   % five busiest processes by queue
recon:info(kv).                               % memory, queue, reductions, stack
sys:get_state(kv).                            % what a gen_server is holding
sys:get_status(kv).                           % including the pending callback
dbg:tracer(), dbg:p(all, c), dbg:tpl(kv, '_', x).
process_info(Pid, [current_stacktrace, message_queue_len, reductions]).
msacc:start(1000), msacc:print().             % scheduler time: emulator vs port vs sleep
```

A stack trace in Erlang is a list of `{Module, Function, Arity, Props}` frames, and the top frame is where the exception was raised — but the frame that matters is usually the caller below it, because the crash is the consequence, not the cause. When the process died because of an exit rather than an error you get `{Reason, Stacktrace}` and the reason names the process that exited.

`erl_crash.dump` (written in the CWD on VM death, or wherever `ERL_CRASH_DUMP` points) is the only postmortem you get. Read it in this order: the slogan line at the top, then the crashing process's stack, then `=memory` for which allocator grew, then the longest message queues, then `=proc` for the process count against `=system_info`'s process limit.

A session that finds the usual bug — a node that is slow and not busy:

```erlang
%% 1. which process is holding the queue: observer's Processes tab, sorted
observer:start().

%% 2. what is it holding, and how big is it
sys:get_state(myapp_worker).            % a 200 MB map is the answer

%% 3. who is filling it: trace messages into that one pid
dbg:tracer(), dbg:p(whereis(myapp_worker), m).

%% 4. and what is it waiting on
process_info(whereis(myapp_worker), [current_stacktrace, status]).
```

Step 2 settles most of these before you read a line of source. A process whose `reductions` are flat while `message_queue_len` climbs is not slow — it is starved, and adding workers upstream makes it worse.

The three tells:

- `{badmatch, Value}` or `function_clause` with an argument you did not expect means the caller is wrong, not the crashing function.
- `noproc` or `timeout` on a `call` means the process is missing from the tree or stuck in a callback, so check `sys:get_state` and the child list before touching the caller.
- `message_queue_len` climbing while `reductions` stays flat means the consumer is starved (blocked in a call, a NIF, or IO) and adding workers will not help.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `{badmatch, Value}` | A pattern on the left of `=` in a function body did not match | Inspect `Value`; move the pattern to the head or match and report explicitly |
| `no function clause matching mod:f(42)` | No clause accepted that argument | Add the clause, or fix the caller — the argument names the bug |
| `bad argument ... {badarg, [{erlang, binary_to_integer, ...}]}` | Wrong type passed to a BIF | Convert at the boundary; match `<<_/binary>>` versus a list |
| `{noproc, {gen_server, call, [myapp_worker, ...]}}` | The server is not running or already dead | Add it to the supervision tree; check why it terminated |
| `{timeout, {gen_server, call, [Srv, Req, 5000]}}` | No reply within the timeout: busy, deadlocked, or crashed silently | `sys:get_state/1` the server; look for a `call` cycle |
| `{undef, [{mymod, f, [1], []}]}` | Module not loaded or function/arity missing | `code:which(mymod)`; check it is in `modules` of the `.app` file |
| `{error, {not_started, myapp}}` at boot | A dependency is missing from `applications` in the `.app.src` | Add it there, in dependency order |

## Performance

The cost is almost never in Erlang arithmetic. It is in message copying (sending a term copies it), in per-process GC of short-lived terms, in serialisation through a single `gen_server`, and in time the scheduler spends outside the emulator — NIFs, ports, IO. Measure in that order: `msacc:start(1000)` to see where VM time goes, `recon:proc_window/3` to find the processes that matter, `fprof` on one process only, and `cprof` for cheap call counts.

1. Fix the shape of the work first: a `gen_server:call` inside a loop over 10k rows is 10k copies and 10k round trips. Batch into one call, or send and collect.
2. Add backpressure. A growing mailbox slows every process on the node because of memory and scheduler pressure; bound the producer or make it demand-driven before micro-tuning anything.
3. Replace chatty `call`s with ETS. `ets:lookup` copies once and runs concurrently; set `{read_concurrency, true}` for read-heavy tables and `{write_concurrency, auto}` where writes are spread.
4. Build text with binaries and iolists. `++` on a growing list is quadratic; `iolist_to_binary/1` over a list of fragments is linear and avoids the intermediate copies.
5. Stop copying big terms. Pass keys and keep the data in ETS; a refc binary (over 64 bytes) is shared between processes, but a small sub-binary keeps its whole parent alive — `binary:copy/1` the slice you retain.
6. Use `persistent_term` for read-mostly configuration read on every request: reads are free, writes are a global operation, so write once at boot. Only then touch the VM — `+S` scheduler count, `+sbwt` busy-wait — and only with `msacc` output showing the cost you are removing.

The second wasted effort is chasing `-compile(native)`: HiPE was removed in OTP 24 and the JIT has already done that work. The first is GC tuning — `min_heap_size`, `fullsweep_after`, `hibernate` — on processes that never appear in `recon:proc_window/3`; neither shows up in a benchmark, because neither is where the time went.

## Where it hurts at scale

Erlang's scaling story is genuine but it has edges, and a review should name them. A message between nodes is serialised with `term_to_binary`, sent, and copied again on arrival, so a chatty cross-node protocol is 10–100x slower than the same calls in-process: keep the hot path node-local. A container with a CPU limit but a visible core count needs `+S` set explicitly, or the VM schedules against cores it will never get.

- **No shared memory across nodes, by design.** A cluster needs a data plane — a replicated store, `mnesia`, or an external database — and every one of those is a consistency decision, not a library call.
- **A single `gen_server` is a single core.** The commonest ceiling in an Erlang system is one process holding all the writes. Shard it by key hash, or move the state into ETS with one writer per shard.
- **Large binaries live outside the per-process heap** and are reference counted; a process that holds a sub-binary of a 100 MB download keeps the whole 100 MB alive. This is the most common memory leak in an Erlang service and it does not show in `process_info(Pid, memory)`.

## Building and running in production

A release is ERTS plus your beams plus a boot script plus `sys.config` and `vm.args`. `rebar3 release` builds it through relx; the default `dev_mode` symlinks back into `_build`, which is convenient locally and broken in a tarball.

```erlang
%% rebar.config
{relx, [
    {release, {myapp, "1.0.0"}, [myapp, sasl]},
    {dev_mode, false},
    {include_erts, true},
    {extended_start_script, true},
    {sys_config, "./config/sys.config"},
    {vm_args, "./config/vm.args"}
]}.
```

```bash
rebar3 as prod release
_build/prod/rel/myapp/bin/myapp foreground      # what systemd Type=simple wants
_build/prod/rel/myapp/bin/myapp remote_console  # a shell on the running node
_build/prod/rel/myapp/bin/myapp stop
rebar3 as prod tar                              # the artefact you ship
```

`vm.args` holds node identity and scheduler policy, and the scheduler lines are the ones people copy without reading:

```text
-name myapp@10.0.0.7
-setcookie ${COOKIE}
+K true
+A 32
+sbwt none
+sbwtdcpu none
+sbwtdio none
-kernel inet_dist_listen_min 9100 inet_dist_listen_max 9105
```

The `+sbwt` triple disables busy-wait, which is right on a container with a CPU quota and wrong on a dedicated machine. A VM that sees 64 cores on a host that gives it 2 starts 64 schedulers and thrashes; set `+S 2:2` explicitly, or pass `ERL_FLAGS="+S $(nproc):$(nproc)"` from the entrypoint. Getting this wrong looks like a memory and latency problem and is neither.

Secrets do not go in `sys.config`. Use `${VAR}` substitution with `REPLACE_OS_VARS=true` in the start script, keep the file readable only by the service user, and remember the release tarball ships whatever is in `config/`.

Logging: `logger` writes to stdout by default, which is what a container runtime wants. For a file handler:

```erlang
[{kernel, [{logger_level, info},
           {logger, [{handler, default, logger_std_h,
                      #{config => #{file => "/var/log/myapp/erlang.log"},
                        formatter => {logger_formatter,
                                      #{single_line => true,
                                        template => [time, " ", level, " ", msg, "\n"]}}}]}]}]}].
```

Shutdown: `init:stop()` runs `prep_stop/1` on every application, then `stop/1`, then halts. Give each child a `shutdown` timeout at least as long as its `terminate/2` actually takes, and make the container's grace period longer than the sum. A `SIGKILL` at 10 s against a 15 s drain is a data-loss bug wearing an ops costume.

Hot upgrade is real: `release_handler` loads a new version and calls `code_change/3`. It is also almost never worth it. The cost is an `.appup` per application, a `code_change` path for every state change, and a test that actually exercises the upgrade — and the thing that breaks is records in state and in ETS, which is exactly the state you cannot see in a diff. Unless you have a hard uptime requirement, a rolling restart behind a load balancer is cheaper and far easier to reason about.

Health and readiness: answer from a process that lives in the tree, not from a static handler. A node that returns 200 while its supervision tree is crash-looping is worse than no check at all.

## Interop and FFI

Ports and NIFs are the two doors out of the VM and they have very different risk profiles.

- **Ports** run an external program and talk over stdin/stdout with a length-prefixed protocol. They cannot crash the VM, they are isolated, and the cost is a copy plus a context switch. `open_port({spawn_executable, Path}, [{args, Args}, binary, {packet, 4}, exit_status])` is the safe form; `{spawn, Command}` goes through a shell.
- **NIFs** are C functions called in-process. They are fast and they can take the whole VM down: a NIF that blocks holds a scheduler thread, and a NIF that segfaults kills the node with no Erlang-level stack trace. Since OTP 22, `enif_schedule_nif` with `ERL_NIF_DIRTY_JOB_IO_BOUND` or `ERL_NIF_DIRTY_JOB_CPU_BOUND` moves long work to a dirty scheduler, which is the difference between "one request is slow" and "the node stops".
- **`erlang:open_port` with `{fd, ...}`** lets an existing file descriptor be adopted, which is how a socket from a supervisor-managed listener becomes a port.

The C side of a NIF needs `ERL_NIF_INIT`, an `ErlNifFunc` table, and an `-on_load` hook on the Erlang side that calls `erlang:load_nif/2`. If that call fails the module still loads and every stub function raises `nif_not_loaded` — a much better failure than a boot crash, but only if a test checks it.

## Security

- Atoms from request data. `binary_to_atom/2` on user input lets anyone fill the atom table (about 1,048,576 entries) and kill the VM. Use `binary_to_existing_atom/2` in a `try`, or keep the value a binary and compare against a whitelist.
- `binary_to_term/1` on untrusted bytes. Decoding can create atoms, funs and enormous terms. Use `binary_to_term(Bin, [safe])` and bound the input size before decoding.
- TLS that does not verify. Since OTP 26 the `ssl` client defaults to `{verify, verify_peer}` and needs `cacerts` or a `verify_fun`; on older releases a bare `ssl:connect(Host, Port, [])` performs no peer verification. Set `{server_name_indication, Host}` explicitly so the hostname check has something to check.
- `os:cmd/1` with interpolated strings. Any request value containing `;`, `|` or `$()` is command execution. Use `open_port({spawn_executable, Path}, [{args, ArgList}])`, which passes an argument vector and never a shell.
- Distribution exposed with a weak cookie. A reachable epmd (port 4369) plus a guessable cookie is remote code execution through `rpc:call`. Use a long random cookie, bind distribution with `-kernel inet_dist_use_interface`, firewall the distribution ports, or run TLS distribution.
- `public` ETS tables. Any process, including a compromised dependency, can write or delete rows. Keep tables `protected` and owned by a supervised process.
- Secrets in `sys.config`. The release tarball ships them and git keeps them. Use `${VAR}` substitution at boot with `REPLACE_OS_VARS=true`, and keep the values in the environment.

## Style and conventions

- One module per file, the file name equal to the `-module` name, snake_case throughout. A module is the unit of hot upgrade and of `xref` checking, so split by lifecycle — a worker, its supervisor, a codec — rather than by noun.
- Header order: `-module`, `-behaviour`, `-export`, `-export_type`, `-include`/`-include_lib`, `-define`, `-record`, `-type`/`-opaque`, then functions with their `-spec`. Somebody reading the first forty lines should know what the module is for.
- Public API first, callbacks second, internals last, each internal marked with a `%% internal` comment. `-export` lists the API only; `-compile(export_all)` never ships.
- Tagged results: `{ok, Value}` and `{error, Reason}` for anything that can fail, with `Reason` naming the failure — `{error, {http, 503}}`, not a formatted string. A side effect that cannot fail returns `ok`.
- Predicates are named `is_*` or `has_*` and return `true`/`false`, never `{ok, true}`. Mixing the two shapes is how callers end up matching the wrong thing.
- Records for internal fixed-shape data, maps for anything crossing a boundary or arriving from JSON. A record in a public API is a tuple with good manners and it breaks on the next field.
- `-spec` on every exported function, `-type` for every repeated shape, `-opaque` for anything whose representation is yours to change. Dialyzer's value is proportional to how much of this you wrote.
- No `-ifdef(TEST)` inside production logic. Put test-only helpers in the `_tests` module, or behind a behaviour you swap in the `test` profile.
- Log with `logger` and structured metadata: `logger:warning("retry failed", #{attempt => N, url => Url})`. Never concatenate values into the message — the metadata is what a log pipeline can filter on.
- `erlfmt` at 100 columns, no tabs, and let the tool own the layout. Hand-formatting Erlang is a tax with no return, and a formatting argument in review is a review wasted.
- Atoms are lowercase with underscores, variables are `CamelCase`, macros are `UPPER_CASE`. A capitalised atom in a `-define` is a bug the compiler will not catch.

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

Two checks before quoting any of this in a review. First, confirm the release the node actually runs:

```bash
erl -noshell -eval 'io:format("~s~n", [erlang:system_info(otp_release)]), halt().'
```

Second, read the release notes for *that* version rather than the documentation for the newest one. The manual on erlang.org describes the current OTP, so a function added in OTP 27 reads as if it has always existed and `xref` will happily pass a `-spec` written against the wrong edition. The release notes are the only place that says when a behaviour changed — `ssl` verifying by default in 26, `simple_one_for_one` deprecated in 24 — and those are exactly the facts a version-sensitive review turns on.

- [Erlang/OTP documentation](https://www.erlang.org/doc/)
- [Erlang/OTP downloads and release history](https://www.erlang.org/downloads)
- [Erlang/OTP release notes on GitHub](https://github.com/erlang/otp/releases)
- [gen_server reference manual](https://www.erlang.org/doc/apps/stdlib/gen_server.html)
- [supervisor reference manual](https://www.erlang.org/doc/apps/stdlib/supervisor.html)
- [Dialyzer reference manual](https://www.erlang.org/doc/apps/dialyzer/dialyzer.html)
- [rebar3 documentation](https://rebar3.org/docs/)
- [erlfmt, the Erlang formatter](https://github.com/WhatsApp/erlfmt)
