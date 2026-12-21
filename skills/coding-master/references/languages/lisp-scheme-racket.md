# Lisp / Scheme / Racket

## Snapshot
S-expressions, prefix notation, code as data (homoiconic), macros for syntactic abstraction, garbage collected, usually dynamically typed (Racket has gradual typing). `Common Lisp` is a large standardised language; `Scheme` is minimal with continuations; `Racket` is a Scheme with a strong module system and teaching languages. Emacs Lisp is a separate dialect for editor config.

## Commands
```bash
# Racket
racket file.rkt
raco test .
raco fmt -i file.rkt
# Scheme (Guile / Chez / Chicken)
guile -l file.scm
# Common Lisp (SBCL)
sbcl --script file.lisp
(load "file.lisp")   ; in the REPL
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Deep non-tail recursion | stack overflow | accumulator + tail call, or `do`/`for/fold` |
| `car`/`cdr` of an empty list | error | check `null?`/`empty?` first |
| Mutation of shared structure | action at a distance | functional updates (`cons`, `assoc` on a copy) |
| `eq?` vs `equal?` | comparison fails on equal-but-distinct values | `equal?` for structure, `eq?` for identity |
| Macro hygiene problems | variable capture | `syntax-rules`/`syntax-parse`, gensyms |
| `set!` on an unbound variable | silently global (in some dialects) | `define` first, keep state in one place |
| Improper list | error deep in a call | build with `list`/`append`, not `cons` chains |
| Shadowing a builtin | confusing behaviour | rename |
| Reading a file with the wrong encoding | mojibake | explicit UTF-8 |
| Parenthesis mismatch | confusing error at EOF | an editor with structural editing (paredit) |

## Debugging
The REPL is the debugger — evaluate subexpressions in the running image. `(trace f)` (SBCL/Racket) prints calls and results. Racket: `(debug)` / DrRacket's stepper for beginners, `raco test` for the suite. SBCL: `(sb-debug:print-backtrace)` and the restarts list (the `0]`, `1]` options) which is genuinely the fastest recovery path in any language. Errors name the form and the value; read the innermost form first.

## Error decoder
`application: not a procedure` (Racket) → calling a non-function, usually an extra pair of parentheses. `car: contract violation, expected: pair?, given: '()` → an empty list. `unbound identifier` → a typo or a missing `require`/`use-package`. `undefined variable` (CL) → a missing `defvar`/`let`. Full table: `../core/error-message-decoder.md`.

## Performance
Racket: `raco make` for compiled zo files, `racket -y` for a JIT-friendly run, typed/racket for hot modules, and avoid `list-ref` in loops (O(n) per access). CL: SBCL compiles by default; declare types (`(declare (fixnum x))`) for numeric hot loops, use `(optimize (speed 3) (safety 1))` deliberately. Scheme: tail calls are guaranteed in R7RS; use them.

## Review checklist
1. Tail recursion where depth can grow.
2. No `car`/`cdr` on possibly-empty lists without a check.
3. `equal?` for structural comparison.
4. Macros hygienic; no accidental capture.
5. State confined (`set!`/`defvar` in one module).
6. Typed modules where the project uses them.
7. Tests run via `raco test`/the project's runner.
8. Formatting consistent (paredit or the project's formatter).
