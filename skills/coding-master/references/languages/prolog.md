# Prolog

## Snapshot
Declarative logic programming: facts, rules, and a resolution engine with backtracking and unification. No assignment, no loops — you describe what is true. The hard part is termination: a logically correct program can loop forever depending on clause order.

## Commands
```bash
swipl -q -g main -t halt prog.pl
swipl prog.pl            # then: ?- goal.
swipl -g "trace, goal" -t halt prog.pl
```
```prolog
% a fact and a rule
parent(tom, bob).
grandparent(X, Z) :- parent(X, Y), parent(Y, Z).
```

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Left recursion | infinite loop | reorder goals, or use a table (`:- table`) |
| Singleton variable | a typo silently becomes a new variable | `-Wall`-style warnings; use `_` deliberately |
| Missing base case | non-termination | add the base case first |
| Cut (`!`) in the wrong place | wrong answers, lost solutions | justify every cut; prefer `->` for if-then-else |
| `is` vs `=` | arithmetic not evaluated | `is` for evaluation, `=` for unification |
| Unbound arithmetic | `instantiation_error` | ensure arguments are bound before `is` |
| `assert`/`retract` in a loop | slow, non-logical state | keep state in a data structure passed along |
| Negation as failure on unbound vars | surprising success | ensure the variable is bound before `\+` |

## Debugging
`trace`/`leash`, `gtrace` (graphical) to watch the search tree. `?- goal.` at the REPL to test each sub-goal separately. `?- findall(X, goal(X), L).` to see all solutions and detect a missing base case. `:- set_prolog_flag(toplevel_print_options, ...)` to see whole terms. A program that gives the right first answer but loops on backtracking is the classic signature of a missing base case.

## Review checklist
1. Every recursive rule has a base case and a decreasing argument.
2. Goal order puts the most binding goal first.
3. Cuts are few and commented.
4. `is` for arithmetic, `=` for unification.
5. No reliance on clause order for correctness.
6. Tests use `findall` to check all solutions, not just the first.
