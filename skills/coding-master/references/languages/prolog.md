# Prolog

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Declarative logic programming: Horn clauses, SLD resolution with backtracking, unification; untyped — one type, the term |
| Runtime or VM | WAM-derived bytecode VM with first-argument indexing; SWI-Prolog 11 is the mainstream implementation, Scryer and GNU Prolog are the portable/ISO-minded ones |
| Package and build tool | SWI packs (`pack_install/1`, `pack.pl`); no build tool — load with `swipl`, or compile to a `.qlf` / saved state |
| Test runner | `library(plunit)` — `begin_tests/1`, `end_tests/1`, `run_tests/0` |
| Linter | No dedicated linter: compiler warnings, singleton-variable warnings, and `library(prolog_xref)` |
| Formatter | None standard; `portray_clause/1` prints a term in canonical layout but does not reformat source |
| Debugger | `trace/0`, `gtrace/0` (XPCE graphical tracer), `leash/1`, `spy/1`, `debug/3` topic tracing |
| Profiler | `profile/1` from `library(prolog_profile)`, plus `statistics/2` counters |

## Snapshot

There is no type system: every value is a term — atom, number, compound, list, string, or a variable — and types are enforced at runtime by `must_be/2`, `library(error)` and `type_error` exceptions, or by convention in mode comments. Memory is automatic: the global, local and trail stacks grow and are garbage-collected, and SWI 11 collects generational stack garbage by default, reclaims functors, and can reclaim runtime-created predicates with `gc_code`; long-running servers are bounded with `--stack-limit` and inference limits rather than hand-tuned allocation. Concurrency is threads (`thread_create/3`, `concurrent/3`) with separate stacks and explicit sharing — `thread_shared/1`, message queues, mutexes — since the logical variable is not safe to share blindly across threads. You run a file with `swipl file.pl` (consult, then query), `swipl -O -g main -t halt` for a batch run, or `qsave_program/2` to build a saved state or standalone executable. It is used today for rule and policy engines, scheduling and configuration, grammar and NLP work (DCGs, `library(pcre)`), static analysis and program transformation, ontology and RDF tooling (`library(semweb)`), Datalog-style querying with tabling, and teaching.

## Project structure

```
myapp/
├── pack.pl                  # pack manifest: name, version, dependencies, exported modules
├── prolog/
│   ├── myapp.pl             # :- module(myapp, [main/1]).  the entry point
│   ├── store.pl             # one module per concern, with an explicit export list
│   └── store/
│       └── query.pl         # :- module(store_query, [...]).
├── test/
│   └── test_store.pl        # :- begin_tests(store). ... :- end_tests(store).
├── data/
│   └── facts.pl             # data as facts, loaded — not asserted
└── README.md
```

Beginners forget `:- module/2`, so every predicate lands in `user` and two files quietly collide on the same name. They put `:- initialization(main)` inside a *library* module, which then runs on every load — the entry point belongs in the top file, as `initialization(main, main)`. And they write tests as bare queries instead of `begin_tests/end_tests` blocks, so `run_tests` cheerfully reports that it ran nothing.

## Toolchain

```bash
# create / load
swipl                                   # REPL
swipl app.pl                            # consult, then query at ?-
swipl -q -s app.pl                      # load quietly, stay interactive
swipl -O -q -g main -t halt app.pl      # optimised compile, run main/0, exit

# build a distributable
swipl -q -g "qsave_program('myapp', [goal(main), stand_alone(true)])" -t halt app.pl
./myapp

# run
swipl -q -g main -t halt app.pl
swipl -q -g "main" -t "halt" app.pl
swipl --stack-limit=8g -q -g main -t halt app.pl   # raise the stack ceiling for big terms

# test (plunit)
swipl -q -g "run_tests" -t halt
swipl -q -g "run_tests(store)" -t halt
swipl -q -g "run_tests(store:all)" -t halt

# debug
swipl -q -g "trace, main" -t halt app.pl
swipl -q -g "profile(main)" -t halt app.pl
```

```prolog
% dependencies and packages
?- pack_install(some_pack).
?- pack_info(some_pack).

% static check: there is no type checker, so this is warnings + cross reference
?- make.                                  % recompile changed files, print every warning
?- use_module(library(prolog_xref)).
?- xref_source('prolog/myapp.pl').        % undefined and unused predicates

% canonical print of a clause (the closest thing to a formatter)
?- portray_clause((foo(X) :- bar(X), baz(X))).

% inspect a term in full rather than with the toplevel's ellipsis
?- print_term(Term, [quoted(true), portray(true)]).

% trace
?- trace, main.                           % creep through every port
?- gtrace, main.                          % graphical tracer (needs XPCE; `swipl xpce` or the IDE)
?- spy(member/2).                         % stop only on this predicate
?- leash(-all), trace, main.              % run without stopping at each port
?- debug(myapp), main.                    % topic tracing, driven by debug/3 calls in the code

% measure
?- profile(main).                         % per-predicate time and call counts
?- statistics(runtime, [T0|_]), main, statistics(runtime, [T1|_]), T is T1-T0.
?- call_with_time_limit(5, main).
?- call_with_inference_limit(main, 1_000_000, Result).
```

There is no `swipl --warn=...` equivalent worth memorising: warnings are on by default, `make/0` re-prints them for every file it recompiles, and `set_prolog_flag(unknown, error)` turns an undefined predicate from a silent failure into an error — the single highest-value one-line setting in a codebase.

## Idioms that matter

- Write relations, not functions: name the predicate after what is true (`parent/2`, `path/3`), and document the mode — `% +List, -Item` — because argument order *is* the interface.
- Put the discriminating argument first. First-argument indexing is the only indexing you get for free, and a variable in argument one defeats it entirely.
- Keep a pure core and an effectful shell: `main/1` does IO and calls predicates that take and return terms. Purity is what makes `findall`, tabling and tests work at all.
- Guard the boundary with `must_be/2` and explicit `type_error`. Without it a wrong argument becomes an `instantiation_error` ten calls deep with no indication of who passed it.
- `dif/2` for disequality that must survive later bindings; `\=/2` only tests the current state and silently becomes wrong after the next unification.
- `\+/2` only on a sufficiently instantiated goal. On an unbound variable it can succeed, fail, or throw, and all three are "correct" as far as the engine is concerned.
- Reach for `maplist/N`, `foldl/N`, `include/3`, `exclude/3`, `partition/4` and `library(aggregate)` instead of hand-written recursion: they are indexed, tested, and shorter than what you will write.
- Use DCGs (`-->`) with `phrase/2,3` for anything that parses, and `library(dcg/high_order)` for lists of things — it replaces most manual accumulator plumbing.
- Use `library(clpfd)` for integer constraints. `is/2` is one-way and throws on an unbound argument; `#=` is relational and can run backwards.
- Commit deliberately and rarely: `->` commits to the condition's first solution, `*->` is the soft cut, `once/1` says "first solution only", and a bare `!` needs a comment saying which choice points it removes.
- Never put `:- initialization/1` in a library module; in the main file use `initialization(main, main)` so it runs only when that file is the entry point.
- `:- table pred/N` turns left recursion and DAG-shaped grammars into terminating, memoised evaluation — reach for it before restructuring a recursive definition by hand.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Left recursion | The goal loops before producing any answer | Reorder so the recursive call comes after a binding goal, or `:- table` the predicate |
| Singleton variable typo | A goal silently fails, or succeeds for the wrong reason; only a warning marks it | Read every `Singleton variables: [X]` warning; use `_` only when the value is genuinely unused |
| Missing base case | The first answer is right, then `;` hangs forever | Add and order the base case first; test with `findall` so backtracking is exercised |
| `is/2` with an unbound argument | `Arguments are not sufficiently instantiated` | Bind first, or use `library(clpfd)` for reversible arithmetic |
| `=/2` where `is/2` was meant | `X = 1+2` leaves the term unevaluated; comparisons then fail mysteriously | `is` evaluates, `=` unifies — they are not interchangeable |
| `\+/2` on a non-ground goal | Answers that change depending on instantiation | Ensure the goal is ground, or use `dif/2` and constraints |
| Cut in the wrong place | Missing solutions, or a predicate that answers differently in a different context | Prefer `->`/`once`; justify every `!` in a comment |
| Correctness that depends on clause order | Works until someone reorders or adds a clause | Make each clause's guard mutually exclusive |
| `assert`/`retract` inside a loop | Growing memory, no backtracking, slow | Pass state as an argument, or use `library(redis)`-style external state deliberately |
| `findall/3` over a non-terminating goal | Hangs with no output and no error | `findnsols/4`, `call_with_inference_limit/3`, or fix termination first |
| `append/3` in an accumulator loop | Quadratic copying on large lists | Difference lists, an accumulator argument, or `library(dcg/high_order)` |
| No `:- module/2` | Two files clash on a predicate name; everything is global | Declare the module and an explicit export list |
| `:- initialization/1` in a library | Side effects fire on load, and again inside tests | Move it to the entry file; use `initialization(Goal, main)` |
| `1/2` treated as integer division | `is` yields `0.5`, and a count becomes a float | `//` for integer division, `div` for floored, and keep counts integral |
| Atom, string and code-list confusion | `type_error` from `atom_codes`, or output with quotes you did not expect | Know the flag: SWI 7+ has `double_quotes` set to `string`; convert explicitly at boundaries |
| `~w` where `~q` was needed | Output that cannot be read back by `read_term/2` | `~q` quotes atoms and strings; `~w` writes them raw |
| Choicepoint leak | `statistics/2` memory and choicepoints climb on every call | Add `once/1` or a cut where only one solution can exist |

## Debugging

Prolog has the best built-in debugger of any language on this list and the worst error messages, so use the first to compensate for the second. `trace/0` enters the four-port model — call, exit, redo, fail — and every line names the goal, the port, and the instantiation of its arguments. `leash/1` decides which ports stop: `leash(-all)` runs to completion while still printing, which is often enough to see the shape of the search. `gtrace/0` opens the XPCE graphical tracer with the search tree drawn out, and is the fastest way to understand why a query has no solution.

Attach a breakpoint without editing code with `spy(Pred/Arity)`; for larger systems, put `debug(topic, "Format", Args)` calls in the code and enable them with `debug(topic)` — this is logging that respects backtracking and can be switched on at runtime.

A Prolog stack trace is not a call stack: `Resource error: insufficient memory` or `Stack limit exceeded` with a repeating predicate name is a non-terminating recursion, and the useful information is *which* predicate repeats, not the frames. A plain `false` from a query has no trace at all — that is why `trace` exists.

```bash
swipl -q -g "trace, main" -t halt app.pl     # batch run under the tracer
swipl -q -g "leash(-all), trace, main" -t halt app.pl   # trace without stopping
swipl --stack-limit=8g -q -g main -t halt app.pl        # is it really memory, or a loop?
```

```prolog
?- trace, main.                        % step through
?- gtrace, main.                       % see the search tree
?- spy(some_pred/3).                   % break only there
?- some_goal(X).                       % test each sub-goal on its own at the toplevel
?- findall(X, some_goal(X), L), length(L, N).   % all solutions, and how many
?- findnsols(3, X, some_goal(X), L).   % bounded: proves non-termination, does not hang
?- profile(main).                      % where the inferences go
?- call_with_inference_limit(main, 100000, R).  % R = inference_limit_exceeded tells you it loops
?- statistics(runtime, [T0|_]), main, statistics(runtime, [T1|_]), T is T1-T0.
```

Three tells identify the usual culprit. The first answer is correct and `;` hangs: a missing base case or left recursion — confirm with `findnsols/4`. A goal you expect to succeed returns `false` with no error: a singleton-variable typo, or arguments in the wrong order for a predicate whose mode you assumed. An `instantiation_error` points at a mode-sensitive built-in (`is/2`, `>/2`, `atom_length/2`, `=..`) receiving an unbound variable, which almost always means an argument-order mistake upstream rather than a missing binding.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Arguments are not sufficiently instantiated` | A built-in that needs a bound argument got a variable | Bind before `is/2`, comparisons and `atom_*`; or switch to `library(clpfd)` |
| `Type error: 'callable' expected, found ...` | `call/1` or a meta-predicate got a non-callable term | Check what was passed: a list, an atom misspelled, or an unbound variable |
| `Type error: 'integer' expected, found a` | Arithmetic on an atom or string | Convert with `atom_number/2` or `number_codes/2` at the boundary |
| `Arithmetic: evaluation error: zero_divisor` | Division by zero inside `is/2` | Guard the divisor; a zero here is usually a defaulted counter |
| `Undefined procedure: foo/2 (Did you mean ...)` | Not loaded, misspelled, or not exported | Load the file, check the module export list, read the suggestion |
| `Unknown procedure: foo/2` | Same, with `unknown` set to `error` | Same fix; this setting is what you want in production |
| `Warning: Singleton variables: [X]` | A variable appears once — almost always a typo | Fix the name, or replace with `_` if it is genuinely unused |
| `Stack limit exceeded` / `Resource error: insufficient memory` | Non-terminating recursion, or a genuinely huge term | Find the repeating predicate with the tracer; then `--stack-limit` if the term is legitimately large |
| `Syntax error: Operator expected` | A missing operand, or an operator used as a functor without quotes | Check the clause around the reported position; quote atoms that look like operators |
| `Syntax error: Unexpected end of file` | A clause is not terminated with a full stop | Every clause and directive ends with `.` followed by whitespace |
| `No permission to modify static procedure 'foo/2'` | Redefining a built-in, or a predicate already defined as a directive target | Rename, or use the library's extension hook instead of redefining |
| `Warning: Discontiguous predicate foo/1` | Clauses of one predicate are separated by other clauses | Group them, or declare `:- discontiguous foo/1.` |
| `Warning: Goal (directive) failed: ...` | An `:- initialization/1` or a `:- Goal` directive failed at load | Fix the directive; a silent load-time failure is how broken modules ship |
| `ERROR: format/2: Format error` | `~` sequence does not match the argument list | Count the `~` directives against the arguments; `~w`/`~q`/`~a` differ in quoting |

## Performance

The cost in Prolog is search, not arithmetic. Three things dominate: no first-argument indexing (every clause is tried), choice points that are created and never cut (work is repeated on backtracking), and data structures that copy — `append/3` building a list, `findall/3` copying terms, `assert` growing the database. Allocation of terms is the next tier, and actual arithmetic is almost never the problem.

Measure first with `profile/1`, which reports time and call counts per predicate and shows the call tree in SWI 11, and with `statistics/2` for inferences and wall time around a phase. Then check determinism: `?- statistics(choicepoints, N0), goal, statistics(choicepoints, N1).` A predicate that should be deterministic but leaves choice points is where the time goes.

1. Fix indexing: keep the key argument first and instantiated, and split a predicate whose first argument is usually a variable.
2. Add `once/1` or a cut where only one solution can exist — this removes the choice point and everything after it.
3. Replace `append/3`-in-a-loop with an accumulator or a difference list; O(n²) copying is the most common quadratic in Prolog code.
4. Use `memberchk/2` instead of `member/2` when the first solution is the only one you want.
5. `:- table` for DAGs, left-recursive grammars and repeated subgoals — memoisation turns exponential into polynomial, and SWI 11's tabling is substantially faster than earlier versions.
6. Aggregate in the engine: `aggregate_all(count, Goal, N)` instead of `findall` plus `length`.
7. Compile with `-O` and build a `.qlf` for startup-sensitive programs; interpreted clauses cost load time on every run.
8. Keep data in `library(ordsets)`/`library(assoc)` or a sorted structure when it is large, and avoid `assert` for anything read in a loop.

The optimisation that wastes time is rewriting predicates as tail-recursive accumulator versions before checking determinism. A tail-recursive predicate that still leaves choice points is not faster, and most of the win people attribute to "tail recursion" is really the cut or `once/1` they added in the same commit. Measure inferences with `profile/1`, not vibes.

## Security

- Reading a term and calling it is arbitrary goal execution: `read_term/2` or `atom_to_term/3` followed by `call/1` lets an attacker send `halt.` or `shell('rm -rf /')`. Fix: never `call/1` a term from input; parse into a restricted data structure and interpret it with an explicit allowlist of operations.
- The sandbox is not on by default. `library(sandbox)` only protects goals you route through it, and its safety is a moving target — SWI 11.0.3 had to tighten it because goals stored for later execution (as in `listen/2,3` and `at_halt/1`) ran outside the sandbox. Fix: declare `safe_primitive/1` for exactly what you allow, never expose `assert`/`retract` beyond the sandbox module, and upgrade promptly when a sandbox advisory lands.
- Meta-calling through output. `format/2` with `~@` calls an argument as a goal, and `write_term/2` with `portray(true)` invokes user-defined `portray/1` — printing attacker-influenced terms can execute code. Fix: never format untrusted terms with `~@`, and use `write_term/2` with `portray(false)` on anything from outside.
- `shell/1`, `process_create/3` and `open/4` with concatenated or user-supplied paths are command injection and path traversal. Fix: pass an argument vector to `process_create/3`, validate paths against a base directory with `absolute_file_name/3` and `path_canonical`, and never interpolate into a shell string.
- `load_files/2` and `consult/1` on a user-supplied path loads arbitrary code into your process. Fix: allowlist the loadable modules at startup and reject anything else.
- Denial of service is the default outcome of accepting a goal from a user: a non-terminating query hangs the worker. Fix: `call_with_time_limit/2` and `call_with_inference_limit/3` around every externally supplied goal, plus a memory ceiling.
- Untrusted terms can be enormous. `read_term/2` will happily allocate a term that exhausts memory before any of your code runs. Fix: bound the input size before parsing, and cap `--stack-limit` and the global stack per worker.

## Review checklist

1. Every recursive predicate has a base case and a decreasing argument, and the base case is tried first.
2. Goal order binds before it tests: no uninstantiated argument reaching `is/2`, `>/2` or an `atom_*` built-in.
3. `is` is used for evaluation and `=` for unification, and every arithmetic comparison uses `=:=`/`<` rather than `==`/`@<`.
4. Every cut is justified in a comment, and `->`/`once/1` was considered first.
5. `\+/2` appears only on goals that are ground at that point.
6. Every file declares `:- module/2` with an explicit export list, and no `:- initialization/1` in a library module.
7. `must_be/2` (or an explicit `type_error`) guards the entry point of each public predicate.
8. No `assert`/`retract` in a loop or in anything called per request; state is passed or held deliberately.
9. Tests live in `begin_tests/end_tests` blocks, cover failure and non-determinism (via `findall`), and `run_tests` reports a non-zero count.
10. `make/0` reports no singleton-variable, discontiguous or failed-directive warnings on a clean load.
11. No `call/1`, `~@`, `shell/1` or `load_files/2` on anything that came from outside the process, and externally supplied goals are time- and inference-limited.
12. Data lives in loaded fact files rather than in `assert`ed clauses, and large lookups use an indexed first argument or an ordered structure.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://www.swi-prolog.org/pldoc/doc_for?object=manual](https://www.swi-prolog.org/pldoc/doc_for?object=manual)
