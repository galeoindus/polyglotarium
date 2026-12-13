# Erlang

**एक नज़र में (हिंदी):** टेलीकॉम के लिए बनी भाषा — 99.9999999% uptime का रिकॉर्ड। Elixir इसी VM पर चलती है।

| | |
|---|---|
| पहला रिलीज़ | 1986 (open sourced 1998) — Joe Armstrong, Robert Virding, Mike Williams — Ericsson |
| Paradigm | Functional, concurrent (actor model), fault-tolerant by design |
| Typing | Dynamic, strong; optional dialyzer typespecs |
| Memory | Per-process garbage collection on the BEAM |
| File extension | `.erl, .hrl, .beam` |
| Current version | OTP 27–28 (2025–26) |
| TIOBE, Dec 2026 | not in top 50 |

## 1. What it is and where it is used

Erlang was built for telephone switches: millions of lightweight processes, message passing instead of shared memory, and supervision trees that keep a system running while parts fail. Its runtime, the BEAM, is the reason WhatsApp could serve huge user counts with a small team.

**Used for:** telecom and messaging infrastructure, chat backends, distributed databases (CouchDB, Riak), payment systems, IoT platforms, Erlang/Elixir libraries.

## 2. Syntax foundations

```erlang
-module(billing).
-export([total/1]).

-define(GST, 0.18).

total([]) -> {error, no_orders};
total(Orders) ->
    Sum = lists:sum([A || #{amount := A, status := S} <- Orders, S =/= <<"cancelled">>]),
    {ok, Sum * (1 + ?GST)}.
```

Every file is a module; functions are exported explicitly. Statements end with a full stop, clauses with a semicolon. Pattern matching in function heads and list comprehensions replace loops. Variables are single-assignment — `X = 1` is a match, not an assignment.

## 3. Syntax highlighting — this language's tokens

How Erlang source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Erlang | Colour |
|---|---|---|
| Keyword | `-module, -export, -define` | #569CD6 blue / #C678DD purple |
| Control keyword | `case, of, receive, end` | #C586C0 mauve / #C678DD purple |
| String | `<<"cancelled">>` | #CE9178 orange / #98C379 green |
| Comment | `% note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `-module` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `Orders` | #9CDCFE light blue / #E06C75 red |
| Operator | `->` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Atoms (`ok`, `error`) are a distinct token and usually coloured like constants; the `->` clause arrow is the visual rhythm of Erlang code.

## 4. Strengths

- Unmatched fault tolerance and uptime in production.
- Extremely lightweight processes — hundreds of thousands per node.
- Hot code loading without stopping the system.
- Distribution and clustering are built into the runtime.
- Mature OTP libraries for supervision, logging and upgrades.

## 5. Weaknesses and traps

- Unusual syntax that deters newcomers.
- Small ecosystem and talent pool.
- Not for compute-heavy numeric work.
- Tooling feels dated compared with modern languages.
- Most new projects now choose Elixir instead.

## 6. Common mistakes

- Using `length/1` on large lists inside loops.
- Ignoring the `{ok, _}` / `{error, _}` return convention.
- Uncontrolled message queues in a process.
- Treating variables as mutable.
- Skipping dialyzer and shipping type mismatches.

## 7. Best practices in 2026

- Design with OTP behaviours (gen_server, supervisor) from the start.
- Let processes crash; supervise and restart.
- Use dialyzer with type specs in CI.
- Format with `erlfmt`; test with EUnit and Common Test.
- Keep messages small and bounded.
- Document modules with edoc.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Build | rebar3 |
| Packages | Hex |
| Web | Cowboy |
| Data | Mnesia, ETS |
| Testing | EUnit, Common Test, PropEr |
| Tooling | dialyzer, observer, erlfmt |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Erlang idiom: pattern matching, processes and OTP supervision | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you need extreme availability, soft real-time behaviour, or massive concurrent connections.
- **Avoid when:** numeric computing, GUIs, or teams that need a large hiring pool; prefer Elixir for new work.
- **Compared with:** the same runtime as Elixir with harder syntax; more battle-tested; less friendly tooling; the origin of the actor model in industry.
