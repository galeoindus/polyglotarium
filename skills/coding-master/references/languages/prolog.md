# Prolog

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Declarative logic programming: Horn clauses, SLD resolution with backtracking, unification. Untyped — there is one type, the term (atom, number, compound, list, string, variable) |
| Runtime or VM | A WAM-derived bytecode VM with first-argument indexing and last-call optimisation. SWI-Prolog is the mainstream implementation; GNU Prolog is the ISO-conformant compiler; Scryer and SICStus are the other serious choices |
| Package and build tool | SWI packs (`pack_install/1`, `pack.pl`, the `swipl pack` subcommands). No build tool — load with `swipl`, or compile a `.qlf` / saved state for startup-sensitive programs |
| Test runner | `library(plunit)` — `begin_tests/1`, `end_tests/1`, `run_tests/0,1` |
| Linter | No dedicated linter: compiler warnings, singleton-variable and discontiguous-predicate warnings, and `library(prolog_xref)` for undefined and unused predicates |
| Formatter | None standard; `portray_clause/1` prints a term in canonical layout but does not reformat source |
| Debugger | `trace/0`, `gtrace/0` (XPCE graphical tracer), `leash/1`, `spy/1`, and `debug/3` topic tracing |
| Profiler | `profile/1` from `library(prolog_profile)`, plus `statistics/2` counters for inferences, time and choice points |
| Release cadence | SWI-Prolog has no fixed calendar: stable releases roughly every six to nine months, with `-devel` builds in between. Check the download page for the current version rather than trusting any number in a document |
| Standard | ISO/IEC 13211-1 (Core) and 13211-2 (Modules). Conformance varies: GNU Prolog and SICStus are close, SWI deliberately extends well past it |
| Where it is used | Rule and policy engines, configuration and scheduling, grammar and NLP work, static analysis and program transformation, semantic-web and RDF tooling, Datalog-style querying with tabling, and teaching |
| Entry point | `swipl file.pl` to consult and query, `swipl -g main -t halt` for a batch run, `qsave_program/2` or `swipl -o` for a distributable |

## Snapshot

There is no type system. Every value is a term, and "types" are enforced at runtime by `must_be/2`, `library(error)` and `type_error` exceptions, or by convention in mode comments. That is not a gap to be worked around — it is what makes a predicate work in several directions: `append/3` splits a list, joins two lists, or enumerates every split of a list, from the same three lines.

A program is a set of clauses, and computation is proof search. You state what is true, and the engine tries to prove your query by resolving it against the clauses, unifying variables as it goes, and backtracking when a branch fails. Control flow is implicit in clause order, goal order, and the cut.

Memory is automatic. The global, local and trail stacks grow as needed and are garbage-collected; atoms and functors are reclaimed in recent SWI versions, and runtime-created predicates can be reclaimed too. Long-running servers are bounded with `--stack-limit` and inference limits rather than hand-tuned allocation, because the usual way to exhaust memory in Prolog is a non-terminating recursion, not a large data structure.

Concurrency is threads (`thread_create/3`, `concurrent/3`) with separate stacks and explicit sharing — `thread_shared/1`, message queues, mutexes — because a logical variable is not safe to share blindly across threads.

The practical cost model is search, not arithmetic: no first-argument indexing means every clause is tried, a choice point that is never cut means work is repeated on backtracking, and `append/3` in a loop means quadratic copying. Almost every Prolog performance problem is one of those three.

## History and versions

| Year | Event |
|---|---|
| 1972 | Prolog created at Marseille (Colmerauer, Roussel) for natural-language processing; the Marseille interpreter follows |
| 1983 | The Warren Abstract Machine paper defines the instruction set that every fast implementation still derives from |
| 1995 | ISO/IEC 13211-1 (Core) published; 13211-2 (Modules) in 2000. Corrigenda in 2007 and 2012 |
| 1987– | SWI-Prolog starts at the University of Amsterdam; becomes the de facto open-source implementation, now maintained from Nijmegen |
| 2001– | SICStus Prolog 4.x, a commercial ISO implementation with a long record in telecom and scheduling |
| 2019– | Scryer Prolog, a Rust implementation aiming at ISO conformance and performance; GNU Prolog continues as the small, fast, ISO-strict compiler |

What the implementations differ on, which is what actually matters when you port:

- **`double_quotes` flag.** SWI 7+ defaults it to `string`, so `"abc"` is a string object, not a code list. Older code and most ISO-conformant systems treat `"abc"` as `[0'a,0'b,0'c]`. This one flag explains most "works on SWI, breaks elsewhere" reports.
- **Strings and dicts.** SWI has native strings and `_{a:b}` dicts; neither is ISO, and neither exists in GNU Prolog.
- **Tabling.** SWI and XSB provide SLG tabling; GNU Prolog does not. A program that depends on `:- table` is not portable.
- **CLP(FD).** Every implementation has it, none with identical syntax. `library(clpfd)` in SWI and SICStus are close; GNU Prolog's is `library(fd)` with a different surface.
- **Extensions.** `library(semweb)`, `library(http)`, `library(pcre)` and the pack ecosystem are SWI-only, and a program built on them is SWI-only by construction. That is often the right call, made explicitly.

## Language tour

**Terms.** An atom (`foo`, `'hello world'`), a number (`42`, `3.14`, `0'a`), a compound `f(A, B)` with a functor and arity, a list `[a, b|T]` (syntactic sugar for `'.'(a, '.'(b, T))`), a string (`"abc"` in SWI), or a variable (`X`, `_`, `_Name`). Arity is part of the identity: `foo/1` and `foo/2` are different predicates.

**Unification.** `=/2` makes two terms identical by binding variables. It is symmetric, it can bind on either side, and it never evaluates anything. `X = 1+2` binds `X` to the compound term `1+2`, unevaluated — `is/2` is what computes. `\=/2` succeeds only if the terms cannot be unified *now*; `dif/2` posts a constraint that survives later bindings.

```prolog
?- X = f(Y), Y = 2.
X = f(2), Y = 2.

?- X = 1+2, Y is X.
X = 1+2, Y = 3.

?- X \= Y.            % fails: they unify, so they are not "not unifiable"
false.

?- dif(X, Y), X = 1, Y = 1.
false.                % the constraint catches it later
```

**Resolution.** A query is a goal list. The engine picks the leftmost goal, finds clauses whose head unifies with it, and replaces the goal with the body of the first matching clause, applying the unifier. If the body fails, it backtracks to the most recent choice point and tries the next clause. `?- ancestor(X, Y)` against `ancestor(A, B) :- parent(A, B).` and `ancestor(A, B) :- parent(A, C), ancestor(C, B).` explores the second clause's recursion depth-first and returns every solution on `;`.

The order of goals inside a clause is the search strategy, and it is your job. `parent(X, Z), parent(Z, Y)` binds `Z` before the second call can use it; the reverse order leaves `Z` unbound at the first call and enumerates the whole relation. The rule of thumb: **generate before you test**.

**Backtracking and determinism.** A predicate that can return several solutions leaves choice points; a predicate that cannot is deterministic. `member/2` is non-deterministic, `memberchk/2` is deterministic. `once(Goal)` takes the first solution and cuts the rest. Determinism is measurable: `statistics(choicepoints, N)` before and after.

**The cut.** `!` always succeeds and discards every choice point created since the *parent goal* was entered — the alternatives of the current clause and any choice points made by goals to its left. It does not affect choice points outside that invocation, and it is opaque to `call/1`: a cut inside a meta-call only prunes within that meta-call.

```prolog
max(X, Y, X) :- X >= Y, !.
max(_, Y, Y).
```

Without the cut, `max(3, 1, M)` on backtracking would answer `M = 1` from the second clause, which is wrong. With it, the predicate is deterministic and correct. The three idiomatic alternatives, in order of preference:

- `->` (if-then-else): `( Cond -> Then ; Else )`. Commits to the first solution of `Cond` and, if `Cond` fails, runs `Else`. Note that `->` binds tighter than `;`, so `A -> B ; C` is `(A->B) ; C` and `A, B -> C ; D` is `A, (B->C) ; D`.
- `*->` (soft cut): commits to the first solution of `Cond` if it succeeds, but runs `Else` if it fails — the difference from `->` is that `->` fails when `Cond` succeeds but its `Then` fails.
- `once/1` where "first solution only" is the whole intent.

**Negation.** `\+/1` is "not provable": it calls the goal, and if the goal succeeds it fails, discarding bindings. It is only sound on a goal that is ground enough for the answer to be decided. `\+ member(X, [a,b])` with `X` unbound is a question about whether `X` *can* be a member, so it fails — which is not what the author meant.

**Arithmetic.** `is/2` evaluates and requires everything on the right to be bound. `=:=`, `=\=`, `<`, `>`, `=<`, `>=` compare arithmetic values. `==`, `\==`, `@<`, `@>` compare terms by standard order. `=:=` and `==` are not interchangeable, and neither are `=` and `is`.

**DCGs.** `Head --> Body.` is sugar for a predicate taking two extra arguments: the list before and the list after. `phrase/2,3` calls it.

```prolog
sentence --> noun_phrase, verb_phrase.
noun_phrase --> det, noun.
verb_phrase --> verb, noun_phrase.
det --> [the]. det --> [a].
noun --> [cat]. noun --> [dog].
verb --> [chases].

?- phrase(sentence, [the, cat, chases, a, dog]).
true.
```

**Tabling.** `:- table pred/N` memoises solutions and uses SLG resolution, which turns left recursion and DAG-shaped grammars into terminating evaluation. Reach for it before restructuring a recursive definition by hand.

**The all-solutions predicates are not interchangeable.** `findall/3` copies every
solution into a list and never fails (the list may be empty). `bagof/3` fails when there
are no solutions and groups solutions by the free variables in the goal — which is why a
`bagof` that "returns nothing" is usually a `bagof` whose free variable was bound by an
outer goal. `setof/3` is `bagof/3` plus `sort/2`, so it deduplicates and sorts by standard
order of terms. `^` existentially quantifies a variable so it does not become a grouping
key: `bagof(X, Y^edge(X, Y, _), Ls)`.

```prolog
?- findall(X, member(X, [b,a,b]), L).      L = [b,a,b].
?- setof(X, member(X, [b,a,b]), L).        L = [a,b].
?- bagof(X, member(X, []), L).             false.
?- findall(X, member(X, []), L).           L = [].
```

**Strings, atoms and code lists are three different things.** In SWI 7+ `"abc"` is a
string object; `abc` is an atom; `[0'a,0'b,0'c]` is a code list. Convert explicitly and
only at boundaries: `atom_string/2`, `string_codes/2`, `atom_codes/2`, `number_string/2`,
`term_string/2`. `atom_length/2` counts characters, `string_length/2` likewise, but
`length/2` on a code list counts elements and will happily generate one. An atom is
global and never garbage collected in older versions, so never build atoms from user input
in a loop — `atom_string/2` on a fresh string per request is an atom-table leak.

**Exceptions.** `throw/1` with any term, `catch/3` to handle it, and the convention is
`error(Formal, Context)`: `throw(error(type_error(integer, X), context(foo/2, 'expected a count')))`.
`must_be/2` from `library(error)` throws exactly that shape for you. Never use `catch/3`
to implement control flow — it is not backtrackable through, and a `catch` around a
generator silently truncates the solutions you were about to enumerate.

**`forall/2` is a disguised negation.** `forall(Cond, Action)` is
`\+ (Cond, \+ Action)` — it succeeds when every solution of `Cond` satisfies `Action`, it
never binds anything visible, and it is deterministic. That makes it right for assertions
and wrong for generation.

## Constraint logic programming

`library(clpfd)` is the reason to use Prolog for scheduling, configuration and anything
with arithmetic in the search. It replaces "generate and test" with propagation: you state
the constraints, the solver prunes the domains, and `labeling/2` does the search only at
the end.

```prolog
:- use_module(library(clpfd)).

send_more_money([S,E,N,D,M,O,R,Y]) :-
    Vars = [S,E,N,D,M,O,R,Y],
    Vars ins 0..9,
    all_different(Vars),
    S #\= 0, M #\= 0,
              1000*S + 100*E + 10*N + D
    +         1000*M + 100*O + 10*R + E
    #=       10000*M + 1000*O + 100*N + 10*E + Y,
    labeling([], Vars).

?- send_more_money(Sol).
Sol = [9,5,6,7,1,0,8,2].
```

The operators: `#=` `#\=` `#<` `#=<` `#>`, `#>=` for arithmetic constraints; `ins` to
narrow a domain (`X in 1..9`, `X in 1\/3\/5`); `all_different/1` and `all_distinct/1`
(the latter propagates harder); `sum/3`, `scalar_product/4`, `element/3` for
`List[Index] #= Value`; `min/2`/`max/2` as constraints. Reification turns a constraint into
a 0/1 variable: `B #<==> (X #> 3)`, then `#/\`, `#\/`, `#\`, `#==>`, `#<==` combine them.
That is how you write "if this shift is on, that person must rest".

**`labeling/2` options decide whether it finishes.** `labeling([], Vars)` is leftmost,
smallest-first and fine for small problems. `ff` (first-fail, smallest domain first) is the
general-purpose winner; `ffc` adds a degree tie-break; `min(Expr)`/`max(Expr)` optimise
(branch and bound, and you read the optimum from the final solution); `bisect` splits a
domain and is what you want for large ranges; `up`/`down` pick the value order;
`enum`/`step` control whether it tries every value or jumps.

```prolog
% n-queens: constrain first, search once
queens(N, Qs) :-
    length(Qs, N),
    Qs ins 1..N,
    safe_queens(Qs),
    labeling([ff], Qs).

safe_queens([]).
safe_queens([Q|Qs]) :- safe_queens(Qs, Q, 1), safe_queens(Qs).

safe_queens([], _, _).
safe_queens([Q|Qs], Q0, D0) :-
    Q0 #\= Q,
    abs(Q0 - Q) #\= D0,
    D1 #= D0 + 1,
    safe_queens(Qs, Q0, D1).

?- queens(8, Qs), Qs = [A|_].
A = 1.
```

Eight queens is 92 solutions out of 16 million placements because the diagonal constraints
prune before a single queen is placed; the same program written with `is/2` and
`permutation/2` explores all of them.

**When not to use it.** Floats are not in `clpfd`; `library(clpr)` does linear real
arithmetic and is much weaker (no `all_different`, poor propagation on nonlinear terms). If
the arithmetic is one-way and ground — a cost accumulator, a counter — plain `is/2` is
faster and simpler. Reach for constraints when a variable appears on both sides of a
comparison, when you need to enumerate or optimise, or when the natural statement of the
problem is a set of inequalities.

## Project structure

```text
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

Two more: a `data/facts.pl` that is `consult`ed gets recompiled on every load and cannot be indexed properly, so a large fact file belongs as a compiled `.qlf` built once; and a `pack.pl` with no explicit `exports` makes the pack unusable as a library, because nothing is visible to `use_module`.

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
swipl --stack-limit=8g -q -g main -t halt app.pl   # raise the stack ceiling for big terms

# test (plunit)
swipl -q -g "run_tests" -t halt
swipl -q -g "run_tests(store:all)" -t halt

# debug
swipl -q -g "profile(main)" -t halt app.pl
```

```prolog
% dependencies and packages
?- pack_install(some_pack).

% static check: there is no type checker, so this is warnings + cross reference
?- make.                                  % recompile changed files, print every warning
?- use_module(library(prolog_xref)).
?- xref_source('prolog/myapp.pl').        % undefined and unused predicates

% canonical print of a clause (the closest thing to a formatter)
?- portray_clause((foo(X) :- bar(X), baz(X))).

% inspect a term in full rather than with the toplevel's ellipsis

% trace
?- trace, main.                           % creep through every port
?- gtrace, main.                          % graphical tracer (needs XPCE; `swipl xpce`)
?- spy(member/2).                         % stop only on this predicate
?- debug(myapp), main.                    % topic tracing, driven by debug/3 calls in the code

% measure
?- profile(main).                         % per-predicate time and call counts
?- statistics(runtime, [T0|_]), main, statistics(runtime, [T1|_]), T is T1-T0.
?- call_with_time_limit(5, main).
?- call_with_inference_limit(main, 1_000_000, Result).
```

There is no `swipl --warn=...` equivalent worth memorising: warnings are on by default, `make/0` re-prints them for every file it recompiles, and `set_prolog_flag(unknown, error)` turns an undefined predicate from a silent failure into an error — the single highest-value one-line setting in a codebase. Pair it with `set_prolog_flag(double_quotes, string)` (already the SWI default) so nobody has to guess what `"abc"` is.

`swipl -o out -c file.pl` builds a saved state without the `qsave_program/2` dance, and `--stand_alone=true` (or `stand_alone(true)`) embeds the runtime so the result runs without SWI installed — at the cost of tens of megabytes and no ability to load new Prolog files at runtime.

## Idioms that matter

- Write relations, not functions: name the predicate after what is true (`parent/2`, `path/3`), and document the mode — `% +List, -Item` — because argument order *is* the interface.
- Put the discriminating argument first. First-argument indexing is the only indexing you get for free, and a variable in argument one defeats it entirely.
- Keep a pure core and an effectful shell: `main/1` does IO and calls predicates that take and return terms. Purity is what makes `findall`, tabling and tests work at all.
- Guard the boundary with `must_be/2` and explicit `type_error`. Without it a wrong argument becomes an `instantiation_error` ten calls deep with no indication of who passed it.
- `dif/2` for disequality that must survive later bindings; `\=/2` only tests the current state and silently becomes wrong after the next unification.
- `\+/1` only on a sufficiently instantiated goal. On an unbound variable it can succeed, fail, or throw, and all three are "correct" as far as the engine is concerned.
- Use DCGs (`-->`) with `phrase/2,3` for anything that parses, and `library(dcg/high_order)` for lists of things — it replaces most manual accumulator plumbing.
- Use `library(clpfd)` for integer constraints. `is/2` is one-way and throws on an unbound argument; `#=` is relational and can run backwards.
- Commit deliberately and rarely: `->` commits to the condition's first solution, `*->` is the soft cut, `once/1` says "first solution only", and a bare `!` needs a comment saying which choice points it removes.
- Never put `:- initialization/1` in a library module; in the main file use `initialization(main, main)` so it runs only when that file is the entry point.
- `:- table pred/N` turns left recursion and DAG-shaped grammars into terminating, memoised evaluation — reach for it before restructuring a recursive definition by hand.
- Prefer `memberchk/2` to `member/2` when the first solution is the only one you want, and `nth0/3`/`nth1/3` to hand-rolled index arithmetic.
- Keep data in loaded fact files, not `assert`ed clauses. `assert` is not backtrackable, is slow, and turns a declarative program into a database with none of a database's guarantees.

## Common tasks, with code

A complete, runnable program: a small fact store, a recursive relation with tabling, a deterministic lookup, and an entry point.

```prolog
:- module(myapp, [main/1, reachable/2, shortest/3]).
:- use_module(library(apply)).
:- use_module(library(aggregate)).
:- use_module(library(lists)).

% --- facts: a directed graph as edges/2 ---
edge(a, b, 4).
edge(a, c, 2).
edge(c, b, 1).
edge(b, d, 5).
edge(c, d, 8).

% --- transitive closure, tabled so cycles terminate ---
:- table reachable/2.

reachable(X, Y) :- edge(X, Y, _).
reachable(X, Y) :- reachable(X, Z), edge(Z, Y, _).

% --- deterministic: exactly one answer, no leftover choice point ---
cheapest_edge(From, To, Cost) :-
    aggregate_all(min(C), edge(From, To, C), Cost).

% --- cheapest path: minimise over every path, not over the first one found ---
shortest(From, To, Cost) :-
    aggregate_all(min(C), path(From, To, 0, [From], C), Cost).

path(X, X, Acc, _, Acc).
path(X, Y, Acc, Visited, Cost) :-
    edge(X, Z, W),
    \+ memberchk(Z, Visited),
    Acc1 is Acc + W,
    path(Z, Y, Acc1, [Z|Visited], Cost).

main(_Argv) :-
    findall(Y, reachable(a, Y), Reachable),
    format("reachable from a: ~w~n", [Reachable]),
    shortest(a, d, Cost),
    format("shortest a->d: ~w~n", [Cost]).

:- initialization(main, main).
```

Three things to notice: `:- table reachable/2` is what makes the recursive clause terminate on a cyclic graph; `\+ memberchk(Z, Visited)` is the correct negation because `memberchk/2` is deterministic and `Visited` is a proper list; and `initialization(main, main)` means loading this file from a test does not run `main`. Note also that `once(path(...))` would have returned the *first* path found (9 here), not the cheapest — "first solution" and "best solution" are different questions, and only the aggregate answers the second.

```prolog
?- shortest(a, d, C).
C = 8.

?- findall(Y, reachable(a, Y), L).
L = [b, c, d].
```

**A DCG for a small config format**, which is the other thing people actually write:

```prolog
:- use_module(library(dcg/basics)).
:- use_module(library(dcg/high_order)).

kv(K, V) --> blanks, string_without("=", Cs), "=", string_without("\n", Vs),
             { string_codes(K, Cs), string_codes(V, Vs) }.

config(Pairs) --> sequence(kv, Pairs), blanks.

?- phrase(config(P), "host=db1\nport=5432\n").
P = [host-"db1", port-"5432"].
```

`library(dcg/basics)` gives you `blanks//0`, `string_without//2`, `integer//1`, `rest//1`; `library(dcg/high_order)` gives you `sequence//2,3`, `foreach//2`, `optional//2`. Between them they replace most hand-written recursive-descent plumbing, and unlike a hand-rolled parser they compose.

## Testing and CI

`library(plunit)` is the test framework, and it is small enough to read in one sitting. `begin_tests/1` and `end_tests/1` bracket a block named after the module or feature; `test/2,3` declares a case; `run_tests/0,1` runs them.

```prolog
:- module(test_store, []).
:- use_module(library(plunit)).
:- use_module('../prolog/myapp').

:- begin_tests(shortest, [cleanup(forall(edge(A,B,W), retract(edge(A,B,W))))]).

test(direct_edge, [true(Cost == 8)]) :-
    shortest(a, d, Cost).

test(no_path, [fail]) :-
    shortest(d, a, _).

test(cost_is_integer, [true(integer(C))]) :-
    shortest(a, b, C).

test(all_edges, [true(Count == 6), setup(assertz(edge(e, f, 1)))]) :-
    aggregate_all(count, edge(_, _, _), Count).

:- end_tests(shortest).
```

Options that earn their keep: `true(Goal)` is the assertion, `fail` asserts failure, `throws(E)` asserts an exception, `nondet` asserts that solutions remain after the first, `all(L == Expected)` compares the whole solution list — the one that actually exercises backtracking — and `blocked(Reason)` marks a case as known-broken without failing the run.

```bash
# the CI invocation
swipl -q -p library=. -g "run_tests" -t halt test/test_store.pl
```

`-t halt` is what makes the exit status meaningful; without it the process stays in the toplevel after the tests and the CI job hangs. `run_tests` exits non-zero when a test fails, so the shell `&&` chain works.

What to test: each public predicate's success *and* failure case, the non-deterministic ones through `all(...)` so backtracking is exercised, and every cut with a test that would catch its removal. What not to test: the engine's own `append/3`, and `assert`/`retract` bookkeeping that a `setup`/`cleanup` pair already covers.

## Modules, meta-predicates and higher order

**A module is a namespace plus an export list.** `:- module(billing, [invoice_total/2, apply_discount/3]).`
exports exactly those predicates; everything else is private to the file. `use_module(library(lists))`
imports all exports, `use_module(library(lists), [member/2])` imports one, and
`reexport/1` forwards another module's exports through yours so a caller needs one import.
Without a module declaration everything lands in `user`, and two files defining `helper/1`
collide silently — the second load replaces the first.

**Meta-predicates need `meta_predicate/1`.** When a predicate calls a goal it was given, the
goal must be resolved in the *caller's* module, or it will not see the caller's predicates.
That is what `meta_predicate/1` declares:

```prolog
:- module(runner, [run_all/2]).
:- meta_predicate run_all(?, 1).   % the 1 means "call this argument as a goal"

run_all([], _).
run_all([G|Gs], M) :-
    call(G),
    run_all(Gs, M).
```

Without the declaration, `run_all([my_pred], M)` from another module fails with
`Unknown procedure: my_pred/0`, because the goal is looked up in `runner` rather than in the
caller. The integer in the declaration is the extra-arguments count: `0` for a plain goal,
`1` for a closure that still needs one argument (what `maplist/2` takes), `2` for two.

**Higher order, from `library(apply)`.** `maplist/2` through `maplist/8`, `include/3`,
`exclude/3`, `partition/4`, `foldl/4` through `foldl/6`, `scanl/4`. These replace almost
every hand-written recursive list walk:

```prolog
?- maplist(atom_length, [a, bb, ccc], Ls).        Ls = [1,2,3].
?- include([X]>>(X > 2), [1,2,3,4], Big).         Big = [3,4].
?- foldl([X,A0,A]>>(A is A0+X), [1,2,3], 0, Sum). Sum = 6.
```

The `[X]>>Goal` syntax is `library(yall)`: a lambda with explicit free variables. It is
clearer than a named auxiliary predicate for a one-line use and worse for anything reused,
because the lambda cannot be tested or documented on its own.

**Closures with `call/N`.** `call(G, A)` appends an argument to the goal; `call(G, A, B)`
appends two. So `maplist(plus(1), [1,2], Ls)` works if `plus/3` exists, and
`maplist(format('~w~n'), Items)` needs `library(lambda)` or an explicit `yall` lambda,
because `format/2`'s arguments are in the wrong order for partial application. This is the
one place where argument order in the standard library hurts.

**Macros.** `term_expansion/2` rewrites clauses at load time and `goal_expansion/2`
rewrites goals at compile time. `library(dcg/basics)` and `library(clpfd)` both use
`goal_expansion/2` to compile their syntax into calls. Writing your own is powerful and
makes stack traces point at code nobody wrote; keep expansions local to one module and
document them, because a reader who does not know the macro cannot debug the result.

## Interop and embedding

**A Prolog component is usually a service, not a library.** The embedding interfaces exist
and work, but the operational shape that survives contact with a team is a small HTTP
server around the rule base, because the failure modes (nontermination, memory) are
contained by a process boundary and a timeout.

**HTTP, in the box.** `library(http/http_server)` plus `library(http/http_dispatch)`:

```prolog
:- use_module(library(http/thread_httpd)).
:- use_module(library(http/http_dispatch)).
:- use_module(library(http/http_json)).

:- http_handler(root(quote), quote_handler, []).

quote_handler(Request) :-
    http_read_json_dict(Request, In),
    (   quote(In.sku, Price)
    ->  reply_json_dict(_{sku: In.sku, price: Price})
    ;   reply_json_dict(_{error: "unknown sku"}, [status(404)])
    ).

server(Port) :-
    http_server(http_dispatch, [port(Port)]).

:- initialization(server(8080), main).
```

`http_server/2` starts a pool of worker threads (`http_workers` sets the count);
`http_handler/3` binds a path to a predicate; `http_read_json_dict/2` and
`reply_json_dict/1,2` are the whole JSON layer. `library(http/http_open)` is the client
side. Add `library(http/http_cors)` and an authentication handler before exposing it
anywhere, and wrap the rule call in `call_with_time_limit/2` — a rule base that loops must
return a 500, not hang a worker.

**Calling out.** `library(process)` provides `process_create/3` with an argument *vector*,
so no shell quoting: `process_create(path(git), ['-C', Dir, 'status', '--porcelain'], [stdout(Pipe)])`.
`library(ffi)` (SWI 9.1+) loads a C library and calls it with declared types; it is the
same trade as PHP's FFI — fast, and a segfault takes the whole process down.

**Embedding in other languages.** `janus_swi` is the supported bridge from Python:

```python
import janus_swi as janus
janus.consult("rules.pl")
sol = janus.query_once("eligible(X, premium)", {"max_age": 65})
print(sol["X"], sol["truth"])
```

`pyswip` is the older alternative with a smaller feature set. From C, link `libswipl` and
call `PL_initialise(argc, argv)` then `PL_call_predicate`; that is how the saved-state
runtime works, and it is the path for embedding in a game engine or a native app. From
JavaScript, `pengines` exposes a Prolog query endpoint over HTTP with a JavaScript client
(`pengines.js`), which is the practical way to put a rule engine behind a browser form.

**Shipping it.** `qsave_program/2` writes the loaded state plus the runtime into one
executable: `swipl -O -q -g "qsave_program('myapp', [goal(main), stand_alone(true)])" -t halt app.pl`.
`stand_alone(true)` embeds the runtime so the target needs no SWI install, at the cost of a
50–100 MB binary and no ability to load new Prolog files at run time — which is exactly
what you want for a fixed rule base, and exactly what you do not want for a system whose
rules are edited in production. Without `stand_alone`, the saved state needs a matching
`swipl` on the target, and a version mismatch fails at startup with a message about the
state file, not about your program.

## Where it is used in practice

Prolog earns its keep where the *rules* are the artefact — they change often, someone who is not a programmer maintains them, and the system has to explain an answer rather than just produce one. Outside that, the ideas travel further than the language does.

- **Rule and policy engines.** Eligibility, pricing, access and compliance rules where the rule set is edited by a business analyst and the audit trail is "which clause fired". A Prolog rule base is inspectable in a way a pile of `if` statements is not, and `clause/2` plus the tracer give an explanation facility for free.
- **Configuration and scheduling.** Product configurators, course timetabling, shift rostering, network and build dependency resolution. `library(clpfd)` and its relatives are where Prolog beats a general-purpose language outright, because the search is declarative and the propagation is in the library.
- **Grammars and NLP.** DCGs are a first-class parsing notation, and `phrase/3` composes them. `library(pcre)` for the lexical layer, `library(dcg/high_order)` for repetition, `library(http/http_server)` for the service around it. SWI ships `library(semweb/rdf_db)` and ClioPatria, its semantic-web stack, which is used for RDF stores and SPARQL endpoints.
- **Static analysis and program transformation.** Reading a source file into terms with `read_term/3`, analysing, and writing it back is a handful of lines — SWI's own `library(prolog_xref)`, `library(prolog_source)` and pack manager are written this way. `library(prolog_coverage)` and `library(prolog_breakpoints)` exist for the same reason.
- **Datalog in production.** The tabling subset of Prolog is Datalog, and Datalog engines are in wide use: Soufflé (from Oracle Labs) compiles Datalog to C++ and is used for points-to analysis over large Java codebases; Datomic, many graph databases and `WITH RECURSIVE` in SQL all expose a Datalog-flavoured query. Knowing Prolog makes those query languages obvious.
- **Teaching.** It remains the standard vehicle for logic, unification, search and the declarative idea, which is why `swi-prolog` is packaged in Debian and Ubuntu.

Where it does not earn its keep: anything I/O-bound or string-heavy at scale, anything where the team will not learn modes and determinism, and anything that needs a large library ecosystem. A Prolog component is usually a service behind an HTTP boundary, not the whole system.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Left recursion | The goal loops before producing any answer | Reorder so the recursive call comes after a binding goal, or `:- table` the predicate |
| Singleton variable typo | A goal silently fails, or succeeds for the wrong reason; only a warning marks it | Read every `Singleton variables: [X]` warning; use `_` only when the value is genuinely unused |
| Missing base case | The first answer is right, then `;` hangs forever | Add and order the base case first; test with `findall` so backtracking is exercised |
| `is/2` with an unbound argument | `Arguments are not sufficiently instantiated` | Bind first, or use `library(clpfd)` for reversible arithmetic |
| `=/2` where `is/2` was meant | `X = 1+2` leaves the term unevaluated; comparisons then fail mysteriously | `is` evaluates, `=` unifies — they are not interchangeable |
| `\+/1` on a non-ground goal | Answers that change depending on instantiation | Ensure the goal is ground, or use `dif/2` and constraints |
| Correctness that depends on clause order | Works until someone reorders or adds a clause | Make each clause's guard mutually exclusive |
| `assert`/`retract` inside a loop | Growing memory, no backtracking, slow | Pass state as an argument, or use an external store deliberately |
| `findall/3` over a non-terminating goal | Hangs with no output and no error | `findnsols/4`, `call_with_inference_limit/3`, or fix termination first |
| `append/3` in an accumulator loop | Quadratic copying on large lists | Difference lists, an accumulator argument, or `library(dcg/high_order)` |
| No `:- module/2` | Two files clash on a predicate name; everything is global | Declare the module and an explicit export list |
| `:- initialization/1` in a library | Side effects fire on load, and again inside tests | Move it to the entry file; use `initialization(Goal, main)` |
| `1/2` treated as integer division | `is` yields `0.5`, and a count becomes a float | `//` for integer division, `div` for floored, and keep counts integral |
| Atom, string and code-list confusion | `type_error` from `atom_codes`, or output with quotes you did not expect | Know the flag: SWI 7+ has `double_quotes` set to `string`; convert explicitly at boundaries |
| `~w` where `~q` was needed | Output that cannot be read back by `read_term/2` | `~q` quotes atoms and strings; `~w` writes them raw |

## Debugging

Prolog has the best built-in debugger of any language in this collection and the worst error messages, so use the first to compensate for the second. `trace/0` enters the four-port model — call, exit, redo, fail — and every line names the goal, the port, and the instantiation of its arguments. `leash/1` decides which ports stop: `leash(-all)` runs to completion while still printing, which is often enough to see the shape of the search. `gtrace/0` opens the XPCE graphical tracer with the search tree drawn out, and is the fastest way to understand why a query has no solution.

Attach a breakpoint without editing code with `spy(Pred/Arity)`; for larger systems, put `debug(topic, "Format", Args)` calls in the code and enable them with `debug(topic)` — this is logging that respects backtracking and can be switched on at runtime.

A Prolog stack trace is not a call stack: `Resource error: insufficient memory` or `Stack limit exceeded` with a repeating predicate name is a non-terminating recursion, and the useful information is *which* predicate repeats, not the frames. A plain `false` from a query has no trace at all — that is why `trace` exists.

```bash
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
?- statistics(choicepoints, N0), goal, statistics(choicepoints, N1).   % determinism check
```

Three tells identify the usual culprit. The first answer is correct and `;` hangs: a missing base case or left recursion — confirm with `findnsols/4`. A goal you expect to succeed returns `false` with no error: a singleton-variable typo, or arguments in the wrong order for a predicate whose mode you assumed. An `instantiation_error` points at a mode-sensitive built-in (`is/2`, `>/2`, `atom_length/2`, `=..`) receiving an unbound variable, which almost always means an argument-order mistake upstream rather than a missing binding.

**A trace, read line by line.** This is the output of `?- trace, max(3, 1, M).` with
`leash` left at its default, and every part of it means something:

```text
 Call: (10) max(3, 1, _3824) ? creep
 Call: (11) 3>=1 ? creep
 Exit: (11) 3>=1 ? creep
 Exit: (10) max(3, 1, 3) ? creep
M = 3.
```

The number in brackets is the invocation's depth, not a line number. `Call:` means the
engine entered the goal, `Exit:` means it succeeded with the bindings shown, `Redo:` means
backtracking re-entered it for another solution, `Fail:` means it ran out. The variable
names (`_3824`) are the internal ones, so read the goal's structure rather than the names.
Type `creep` (or Enter) to step, `skip` to run to the exit or fail of the current goal,
`leap` to run until the next breakpoint, `retry` to restart the current goal, `fail` to
force it to fail (the fastest way to test the next clause), and `h` for the menu.

**Finding the loop.** When a query hangs, the useful output is the repeating pattern, and
the way to get it is `leash(-all)` — print every port without stopping:

```bash
swipl -q -g "leash(-all), trace, main" -t halt app.pl 2>&1 | head -60
```

If the same predicate appears with a growing argument every few lines, that is the
recursion that does not terminate: the base case is missing, or the decreasing argument is
not decreasing, or the recursive goal is left of the goal that binds its input. If the
arguments are identical, it is a cycle and `:- table` (or a visited list) is the fix.

**The two questions the tracer answers that a stack trace cannot.** Why did this succeed
when I expected failure (follow the `Exit:` line and check the bindings it reported), and
why did this fail when I expected success (the `Fail:` line names the exact goal, and
`spy` on the predicate just above it narrows the search in one step).

**Instrumenting instead of tracing.** For a server, tracing is not an option — the output
goes to a terminal nobody is watching. `debug/3` with a topic is: put
`debug(quote, "sku=~w price=~w", [Sku, Price])` in the code, then enable it at runtime with
`?- debug(quote).` (or `swipl -g "debug(quote),main"`). The calls cost almost nothing when
the topic is off, respect backtracking, and can be switched on in production for one
request without a redeploy. `library(prolog_trace)` plus `trace/1` on a *running* thread
(`?- thread_signal(Id, trace)`) is the heavier option when the problem only reproduces
under load.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Arguments are not sufficiently instantiated` | A built-in that needs a bound argument got a variable | Bind before `is/2`, comparisons and `atom_*`; or switch to `library(clpfd)` |
| `Unknown procedure: foo/2` | A predicate is not loaded or not exported, and `unknown` is set to `error` | Load the file, check the module export list; keeping `unknown` at `error` is what you want in production |
| `Warning: Singleton variables: [X]` | A variable appears once — almost always a typo | Fix the name, or replace with `_` if it is genuinely unused |
| `Stack limit exceeded` / `Resource error: insufficient memory` | Non-terminating recursion, or a genuinely huge term | Find the repeating predicate with the tracer; then `--stack-limit` if the term is legitimately large |
| `Syntax error: Operator expected` | A missing operand, or an operator used as a functor without quotes | Check the clause around the reported position; quote atoms that look like operators |
| `Warning: Goal (directive) failed: ...` | An `:- initialization/1` directive failed at load | Fix the directive; a silent load-time failure is how broken modules ship |
| `ERROR: format/2: Format error` | A `~` sequence does not match the argument list | Count the `~` directives against the arguments; `~w`/`~q`/`~a` differ in quoting |
| `ERROR: Unhandled exception: error(existence_error(procedure, foo/2), context(...))` | Called a predicate that is not defined or not exported, with `unknown` at `error` | Load the module, check its export list |
| `ERROR: Type error: 'callable' expected, found 42` | A meta-predicate was given a non-goal, often an argument-order mistake | Check the closure; `call/1` needs a callable |
| `ERROR: No permission to modify static procedure 'foo/2'` | `assert`/`retract` on a predicate defined in a loaded file | Declare `:- dynamic foo/2.` in the file, or keep mutable state elsewhere |
| `ERROR: Arguments are not sufficiently instantiated` from `clpfd` | A constraint variable has no domain | Add `X ins 0..9` (or `X in 1..sup`) before the constraint |
| `ERROR: Out of global stack` | Recursion with growing terms, or a `findall` of an infinite generator | Make it tail-recursive with an accumulator, or `library(solution_sequences)` |
| `Warning: Singleton variables: [X]` in a `bagof` | The free variable is the grouping key, whether you meant it or not | Bind it with `^` if it should not group |
| `Warning: Clauses of foo/2 are not together in the source file` | A discontiguous predicate — the second block may be miscompiled or unindexed | Move the clauses together, or declare `:- discontiguous foo/2.` |

## Performance

The cost in Prolog is search, not arithmetic. Three things dominate: no first-argument indexing (every clause is tried), choice points created and never cut (work is repeated on backtracking), and data structures that copy — `append/3` building a list, `findall/3` copying terms, `assert` growing the database. Allocation of terms is the next tier, and arithmetic is almost never the problem.

Measure first with `profile/1`, which reports time and call counts per predicate, and with `statistics/2` for inferences and wall time around a phase. Then check determinism: a predicate that should be deterministic but leaves choice points is where the time goes.

1. Fix indexing: keep the key argument first and instantiated, and split a predicate whose first argument is usually a variable.
2. Add `once/1` or a cut where only one solution can exist — this removes the choice point and everything after it.
3. Replace `append/3`-in-a-loop with an accumulator or a difference list; O(n²) copying is the most common quadratic in Prolog code.
4. Use `memberchk/2` instead of `member/2` when the first solution is the only one you want.
5. `:- table` for DAGs, left-recursive grammars and repeated subgoals — memoisation turns exponential into polynomial.
6. Aggregate in the engine: `aggregate_all(count, Goal, N)` instead of `findall` plus `length`.
7. Compile with `-O` and build a `.qlf` for startup-sensitive programs; interpreted clauses cost load time on every run.
8. Keep large data in `library(ordsets)`/`library(assoc)` or a sorted structure, and avoid `assert` for anything read in a loop.

The optimisation that wastes time is rewriting predicates as tail-recursive accumulator versions before checking determinism. A tail-recursive predicate that still leaves choice points is not faster, and most of the win people attribute to "tail recursion" is really the cut or `once/1` they added in the same commit. Measure inferences with `profile/1`, not vibes.

**What to read out of `statistics/2`.** The counters that matter, with the key names you
pass:

| Key | Gives you | Why it matters |
|---|---|---|
| `inferences` | Logical inferences since start | The language-neutral cost unit; compare before and after |
| `runtime [Since, Thread]` | CPU time in ms | Compare with `walltime` to see I/O wait |
| `walltime` | Elapsed ms | The number a user experiences |
| `choicepoints` | Choice points currently open | Determinism check: it should not grow per call |
| `global_stack` / `local_stack` / `trail` | Bytes in use | Where a leak shows up |
| `atoms` | Atom table size | A growing count means atoms are being created per request |
| `table_space` | Tabling memory | The one to watch on a tabled service |

```prolog
bench(Goal) :-
    statistics(inferences, I0),
    statistics(runtime, [T0|_]),
    call(Goal),
    statistics(runtime, [T1|_]),
    statistics(inferences, I1),
    Inferences is I1 - I0, Ms is T1 - T0,
    format("~w: ~D inferences, ~D ms~n", [Goal, Inferences, Ms]).

?- bench(findall(Y, reachable(a, Y), _)).
?- bench(aggregate_all(count, reachable(a, _), _)).
```

Inferences are the number to quote in a comparison, because wall time on a shared machine
is noise. A rewrite that halves inferences is a real improvement; one that halves
milliseconds and not inferences usually moved work to the C built-ins, which is also fine
but is a different claim.

**Determinism, measured.** `statistics(choicepoints, N0), goal, statistics(choicepoints, N1), N is N1 - N0`
gives a number that should be zero for a deterministic predicate. If it is not, the
predicate leaves a choice point that every caller pays for — the classic is a `member/2`
where `memberchk/2` was meant, or a clause whose head does not discriminate and relies on a
guard in the body.

## Security

- **Reading a term and calling it is arbitrary goal execution.** `read_term/2` or `atom_to_term/3` followed by `call/1` lets an attacker send `halt.` or `shell('rm -rf /')`. Fix: never `call/1` a term from input; parse into a restricted data structure and interpret it with an explicit allowlist of operations.
- **The sandbox is not on by default.** `library(sandbox)` only protects goals you route through it, and its safety is a moving target — SWI has had to tighten it more than once because goals stored for later execution ran outside it. Fix: declare `safe_primitive/1` for exactly what you allow, never expose `assert`/`retract` beyond the sandbox module, and upgrade promptly when a sandbox advisory lands.
- **Meta-calling through output.** `format/2` with `~@` calls an argument as a goal, and `write_term/2` with `portray(true)` invokes a user-defined `portray/1` — printing attacker-influenced terms can execute code. Fix: never format untrusted terms with `~@`, and use `write_term/2` with `portray(false)` on anything from outside.
- **`shell/1`, `process_create/3` and `open/4`** with concatenated or user-supplied paths are command injection and path traversal. Fix: pass an argument vector to `process_create/3`, validate paths against a base directory with `absolute_file_name/3` and `path_canonical`, and never interpolate into a shell string.
- **`load_files/2` and `consult/1`** on a user-supplied path loads arbitrary code into your process. Fix: allowlist the loadable modules at startup and reject anything else.
- **Denial of service is the default outcome of accepting a goal.** A non-terminating query hangs the worker. Fix: `call_with_time_limit/2` and `call_with_inference_limit/3` around every externally supplied goal, plus a memory ceiling.
- **Untrusted terms can be enormous.** `read_term/2` will allocate a term that exhausts memory before any of your code runs. Fix: bound the input size before parsing, and cap `--stack-limit` and the global stack per worker.

## Where it hurts at scale

**Search cost is exponential and the exponent is a property of your clause order.** The
same declarative specification runs in milliseconds or never, depending on goal order and
indexing. Before scaling anything, `profile/1` a realistic input and read the call counts:
a predicate whose call count grows faster than the input is the problem, and no amount of
hardware fixes it.

**Every thread has its own stacks.** `thread_create/3` with default limits costs tens of
megabytes of address space, and the practical ceiling is the number of threads the
`--stack-limit` allows, not the number of cores. `thread_create(Goal, Id, [stack_limit(64_000_000)])`
bounds a worker. A server with 16 workers each allowed 1 GB is a 16 GB commitment on
paper; set the limits deliberately, because the default is generous and a runaway
recursion in one thread will take the process down rather than fail one request.

**Tabling trades time for memory, unboundedly.** `:- table p/2` memoises every answer of
every call. On a graph with a million reachable pairs that is a million terms held for the
lifetime of the table, plus the answer subsumption bookkeeping. Use `:- table p/2 as
subsumptive` or `as incremental` where appropriate, and check `statistics(table_space, N)`
before and after a load test. An untabled left recursion hangs; a tabled one can exhaust
memory — both are failures, and the second is slower to notice.

**`assert` is a database with none of a database's guarantees.** Asserted clauses grow the
global database, are not garbage collected on backtracking, are invisible to tabling, and
serialise badly across threads (`with_mutex/2` around every write). For state that must
survive between requests, use `library(persistency)`, a real database, or a
`thread_local/1` value per worker; for anything else, pass it as an argument.

**Term copying is the hidden cost.** `findall/3` copies every solution; so does sending a
term to another thread; so does `copy_term/2`. A `findall` over a large structure is
O(size × solutions), which is where a query that "should be instant" spends its time.
`aggregate_all/3` avoids the intermediate list, and `library(solution_sequences)` gives
`limit/2`, `offset/2` and `distinct/1` as constraints over the generator rather than
materialised lists.

**No type system means no compiler check on a large team.** Mode errors, argument-order
mistakes and atom typos surface at run time, in production, on one branch. The mitigations
are cheap and worth enforcing: `set_prolog_flag(unknown, error)`, `must_be/2` at every
public boundary, mode comments (`% +List, -Item`) on every exported predicate, and a test
per predicate that exercises the wrong-argument case.

## Review checklist

1. Every recursive predicate has a base case and a decreasing argument, and the base case is tried first.
2. Goal order binds before it tests: no uninstantiated argument reaching `is/2`, `>/2` or an `atom_*` built-in.
3. `is` is used for evaluation and `=` for unification, and every arithmetic comparison uses `=:=`/`<` rather than `==`/`@<`.
4. Every cut is justified in a comment, and `->`/`once/1` was considered first.
5. `\+/1` appears only on goals that are ground at that point.
6. Every file declares `:- module/2` with an explicit export list, and no `:- initialization/1` in a library module.
7. `must_be/2` (or an explicit `type_error`) guards the entry point of each public predicate.
8. No `assert`/`retract` in a loop or in anything called per request; state is passed or held deliberately.
9. Tests live in `begin_tests/end_tests` blocks, cover failure and non-determinism (via `all(...)` or `findall`), and `run_tests` reports a non-zero count.
10. `make/0` reports no singleton-variable, discontiguous or failed-directive warnings on a clean load.
11. No `call/1`, `~@`, `shell/1` or `load_files/2` on anything that came from outside the process, and externally supplied goals are time- and inference-limited.
12. Data lives in loaded fact files rather than in `assert`ed clauses, and large lookups use an indexed first argument or an ordered structure.

## Primary sources and version checks

- [SWI-Prolog reference manual](https://www.swi-prolog.org/pldoc/doc_for?object=manual)
- [SWI-Prolog release notes and change log](https://www.swi-prolog.org/ChangeLog)
- [SWI-Prolog downloads and current stable version](https://www.swi-prolog.org/download/stable)
- [SWI-Prolog pack list](https://www.swi-prolog.org/pack/list)
- [library(plunit) documentation](https://www.swi-prolog.org/pldoc/man?section=plunit)
- [GNU Prolog manual](https://www.gnu.org/software/gprolog/manual.html)
- [Scryer Prolog](https://www.scryer.pl/)
- [ISO/IEC 13211-1, Information technology — Programming languages — Prolog](https://www.iso.org/standard/21413.html)
