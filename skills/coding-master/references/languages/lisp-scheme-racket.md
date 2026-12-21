# Lisp / Scheme / Racket

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm, homoiconic, macro-extensible; dynamically typed, with gradual typing available as `#lang typed/racket` |
| Runtime or VM | Dialect-specific: Racket CS (Chez Scheme based), SBCL native compiler, Guile 3 JIT, Chez, Chicken (compiles to C) |
| Package and build tool | Racket: `raco pkg` plus `info.rkt`. Common Lisp: Quicklisp plus ASDF. Scheme: implementation-specific |
| Test runner | Racket `raco test`; CL `asdf:test-system` with FiveAM or Rove; Scheme SRFI-64 |
| Linter | No standard one: `raco make` plus compiler warnings, and SBCL warnings at high safety, are what you get |
| Formatter | Racket `raco fmt` (package `fmt`); elsewhere structural editing with paredit or parinfer |
| Debugger | DrRacket's stepper; the SBCL debugger with numbered restarts; `(trace f)`; SLIME/SLY inspector |
| Profiler | Racket `(require profile)`; SBCL `sb-sprof`; Guile `(statprof)` |

## Snapshot

Every dialect here is built on the same idea: a program is a list, so `read` produces data, `eval` consumes it, and a macro is an ordinary function from forms to forms that runs at compile time. That makes the language extensible without a parser generator — `syntax-rules`/`syntax-case` in Scheme and Racket, `defmacro` with quasiquote in Common Lisp — at the price that every abstraction you build is invisible to the next reader unless it is documented. Memory is a tracing garbage collector: precise in Racket CS and Chez, precise on the heap in SBCL with a conservative stack scan in places, conservative in several older Schemes.

The dialects diverge on what they guarantee. Scheme is minimal and specifies proper tail calls (R7RS), so a tail-recursive loop runs in constant space by standard, and it has first-class continuations via `call/cc` with `dynamic-wind` for unwinding. Common Lisp is large and standardised (ANSI X3.226-1994): CLOS with multiple dispatch, conditions and restarts as a separate mechanism from exceptions, `setf` places, and a full numeric tower with rationals and complex numbers. Racket is a Scheme with a real module system, contracts, `#lang` as a first-class concept, and libraries for everything from web servers to a typed sister language.

You run these as a compiled image or a script: `racket main.rkt` (compiling to `.zo` with `raco make` first), `sbcl --script` or a saved core, `guile main.scm`, `csc` for Chicken. Today SBCL carries symbolic AI, planning and heavy numeric-symbolic work; Racket is the standard teaching language for HtDP-style courses and the tool of choice for language-oriented programming and DSLs; Guile is the extension language of Guix and much GNU software; Clojure, Emacs Lisp and Fennel are separate dialects with their own idioms.

## Project structure

Racket, the layout `raco pkg` expects:

```
my-pkg/
  info.rkt                package metadata: deps, build deps, test-command, scribblings
  main.rkt                #lang racket, provides the public API
  private/
    parse.rkt             internal module, never exported
  tests/
    main.rkt              rackunit tests, run by `raco test .`
  scribblings/
    my-pkg.scrbl          docs, built by `raco setup`
  compiled/               .zo output - gitignore this
```

Common Lisp with ASDF:

```
my-system.asd             system definition: components, dependencies, test-op
src/package.lisp          defpackage forms, loaded first
src/main.lisp
t/main.lisp               test system, or a :test-op on the main system
```

Beginners load `package.lisp` after the file that uses its symbols, which fails at read time with an unbound symbol before any of the code runs. In Racket they put tests in `(module+ test ...)` inside files that `raco test` never reaches — it only walks the paths you give it — or they write a `main.rkt` with top-level side effects so `raco test` executes it as a script. And they commit `compiled/` and `*.fasl`.

## Toolchain

```bash
# Racket
raco pkg install --auto --link .     # register the current directory as a package (dev loop)
raco pkg install --auto my-pkg       # from the package catalog
raco pkg show
raco make main.rkt                   # compile to .zo - the single biggest speed win
racket main.rkt
raco test .                          # run every (module+ test ...) under .
raco test -x .                       # only files that really have a test submodule
raco expand main.rkt                 # see what your macros actually produce
raco setup --check-pkg-deps --pkgs my-pkg
raco fmt -i main.rkt                 # package `fmt`
raco docs
raco pkg remove my-pkg
```

```bash
# Common Lisp (SBCL). Quicklisp is loaded from ~/.sbclrc.
sbcl --script run.lisp
sbcl --non-interactive \
     --eval '(asdf:load-system :my-system)' \
     --eval '(asdf:test-system :my-system)'
sbcl --load my-system.asd --eval '(asdf:load-system :my-system)'
```

```lisp
;; in the REPL
(ql:quickload "my-system")            ; fetch if missing, then load
(asdf:load-asd "my-system.asd")       ; register a system from a path
(asdf:test-system :my-system)
(compile-file "src/main.lisp")        ; compile one file, warnings on the terminal
```

```bash
# other Schemes
guile -L . main.scm
guild compile main.scm                # Guile bytecode
csc -O2 main.scm                      # Chicken, compiles through C
chicken-install my-egg
chez --script main.scm
```

```racket
;; Racket debug and profile, from the REPL
(require racket/trace) (trace my-fn)
(require profile) (profile (work))
```

## Idioms that matter

- Tail position is a guarantee in Scheme, not a hint. A loop written as a tail-recursive accumulator with `recur`-style self-calls runs in constant space; the same loop with a `cons` after the recursive call grows, and in SBCL it exhausts the control stack.
- Pick the right equality. `eq?` is identity, `eqv?` numbers and characters, `equal?` structure, `=` numeric value, `string=?` text. `(eq? "abc" "abc")` is allowed to be false, so a string compared with `eq?` fails intermittently.
- Quasiquote for templates. `` `(if ,test ,then ,else) `` states the shape of the form you are building; `list`/`cons` chains state it in reverse and are unreadable at four levels.
- Macros must be hygienic. `syntax-rules`, `syntax-case` and `syntax-parse` rename the bindings a macro introduces, which is why the bug "it broke when the caller had a variable called `tmp`" never happens with them and always happens with hand-rolled `gensym`.
- `defvar` versus `defparameter` in Common Lisp. `defvar` does not rebind a variable that already has a value, so re-evaluating the form after editing it changes nothing; `defparameter` always does. Choosing the wrong one makes the REPL lie to you.
- Know your binding form. `let` bindings cannot see each other, `let*` see the previous ones, `letrec`/`letrec*` see all of them and must not be used before initialisation. Most "unbound identifier" reports are a `let` that should have been a `let*`.
- `set!` only for real state. Accumulator arguments put the loop's state in its signature, where a reviewer can see it; a `set!` buried three forms deep hides the same state from everyone.
- In Common Lisp, `sort` is destructive. `(sort xs #'<)` may reorder the caller's list in place; `(sort (copy-list xs) #'<)` is the version you want unless you own the list. `nreverse` versus `reverse` is the same distinction.
- In Common Lisp, `(car nil)` is `nil`, not an error. `nil` is the empty list and false at once, so a missing element looks like a legitimate `nil`; check with `null`/`endp` before you trust the shape.
- Contracts at module boundaries in Racket, not inside loops. A `provide/contract` on the exported function costs one check per call; the same contract applied per element inside a loop is the usual reason contracted Racket underperforms.
- Multiple values instead of tuples. `values` with `let-values`/`call-with-values` avoids consing a pair that is immediately destructured, and it makes the number of results part of the interface.
- `eval` is a compiler invocation. Inside a loop it recompiles every iteration, and over data from a request it is remote code execution. Compile once into a closure, or interpret the data yourself.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| One pair of parentheses too many | `application: not a procedure; expected a procedure that can be applied to arguments, given: 1` | Reindent the form; the extra `(` is visible once the arguments line up |
| `car`/`first` of an empty list | Racket: `car: contract violation, expected: pair?, given: '()`; CL: silently `nil` | Check `null?`/`empty?`/`endp` before, or use `(if (null? xs) ...)` at the top of the loop |
| Non-tail recursion on growing input | SBCL: `Control stack exhausted`; Racket: heap growth and GC thrash rather than a crash | Accumulator argument and a self-call in tail position, or `foldl`/`for/fold` |
| `eq?` used for value comparison | Comparison returns `#f` for values that print the same | `equal?` for structure, `string=?`/`=` for text and numbers |
| Unbalanced parentheses | `read-syntax: expected a ")" to close "("`, reported at the end of the file rather than at the bug | Structural editing (paredit/parinfer); run `raco expand` to find the unclosed form |
| `let` binding referring to a sibling | `unbound identifier; also, no #%top syntax transformer is bound` | `let*` when a binding depends on an earlier one |
| Shadowing a builtin | Contract violations or wrong results far from the `define` that caused it | Rename; do not rebind `list`, `map`, `length`, `count` |
| Mutating a literal or shared list | Works, then silently corrupts a caller's data or crashes the GC | Copy first (`copy-list`, `list-copy`), and treat quoted data as read-only |
| `hash-ref` on a missing key | `hash-ref: no value found for key` | Pass a failure thunk `(hash-ref h k (lambda () #f))`, or guard with `hash-has-key?` |
| Improper list from `cons` chains | `map`/`length`/`sort` fail deep inside the library | Build with `list`/`append`; only `cons` onto a list |
| Re-defining a function in a running image | Old closures keep the old code; two call sites behave differently | Re-`load` the file, or restart the image; keep redefinition to the REPL |
| `set!` on a never-defined variable | Silently creates a global in some implementations, errors in others | `define` first; keep mutable state in one place |
| Unhygienic macro | Breaks only when the caller happens to use the same name | `syntax-rules`/`syntax-parse`, or `gensym` for every introduced binding |
| `sort` with a non-strict comparator | Elements vanish or order is arbitrary with `<=` or a predicate that returns non-booleans | Use a strict `<`-style predicate that never returns true for equal elements |
| Exact versus inexact arithmetic | `(/ 1 3)` is a rational, `(= 1 1.0)` is true, `(eqv? 1 1.0)` is false | Use `=` for numeric comparison; convert with `exact->inexact` deliberately |
| `require`/`load` inside a function body | Slow first call, or a compile-time error in Racket | Top-of-module `require`; `dynamic-require` only when it is genuinely optional |
| Two packages defining the same symbol name | `unbound variable` or the wrong function silently | Qualify with the package, or `:import-from` the exact symbol |

## Debugging

The image is the debugger. Get the system into the failing state once, then evaluate subforms of the failing expression in place, from the innermost outward — in every dialect the error names a form and a value, and the innermost form that evaluates to something unexpected is the bug. Racket adds two things worth knowing: DrRacket's stepper shows the reduction sequence one step at a time (the fastest way to teach or to debug a macro), and `raco expand` prints the fully expanded program, which is the only honest way to see what a macro did.

```racket
(require racket/trace) (trace my-fn)     ; print every call and result
(require profile) (profile (work))       ; flat profile with call counts
raco expand main.rkt                     ; the expanded program
raco test -t .                           ; summary table: pass and fail counts
```

```lisp
(sb-debug:print-backtrace)               ; at the debugger, or after a condition
(trace my-fn)                            ; CL trace: entry and return values
(describe 'my-fn)                        ; what is bound, and to what
(sb-sprof:with-profiling (:max-samples 1000 :report :flat) (work))
```

SBCL's debugger is the reason people stay: a condition signals *before* the stack unwinds, offers numbered `restart`s — `ABORT`, `CONTINUE`, `RETRY`, or your own from `restart-case` — and you pick one by number. That turns "reproduce it again" into "fix it where it broke"; `(invoke-restart 'retry)` does the same from code. A backtrace there lists frames from innermost out, with argument values when the frame is still live, which is more than most debuggers give you.

The three tells: `application: not a procedure` is almost always a stray pair of parentheses, so reindent before reading logic; `unbound identifier` or `The variable X is unbound` is a scope or spelling problem, not a value problem, so look at the enclosing `let`/`define` rather than the value; `contract violation` names the boundary that was crossed, so the caller is passing the wrong type and the callee is innocent.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `application: not a procedure ... given: 1` (Racket) | A non-function is in call position: extra parens, or a value where a function was expected | Reindent; check the operator of the form |
| `car: contract violation, expected: pair?, given: '()` | You took the head of an empty list | Guard with `null?`/`empty?`, or restructure with `match` |
| `unbound identifier; also, no #%top syntax transformer is bound` (Racket) | A name is not in scope: typo, missing `require`, or wrong `let` | `let*` for dependent bindings; check the module's `require`s |
| `The variable X is unbound` (CL) | Same, with the CL reader having interned the symbol | `defvar`/`defparameter`/`let` it, or fix the package |
| `read-syntax: expected a ")" to close "("` (Racket) / `end of file while reading` (CL) | Unbalanced parentheses | Structural editing; `raco expand` to locate the open form |
| `hash-ref: no value found for key` | Missing key with no failure thunk | `hash-has-key?` or a failure thunk |
| `Control stack exhausted` (SBCL) | Non-tail recursion too deep, or a runaway recursion | Accumulator and tail call; check the base case |
| `The value NIL is not of type ...` (SBCL) | A `nil` reached a typed or `the`-declared position | Find the function that returned `nil`; check `car`/`gethash` results |
| `no #%module-begin binding in the module's language` | `#lang` missing or wrong at the top of the file | Add the `#lang` line the project uses |
| `define: bad syntax` / `bad syntax in: ...` | A `define` in a position where definitions are not allowed, or a macro misuse | Move it to a body position; read the reported form |
| `send: no applicable method` (CLOS) | No method matches the argument classes | `(describe obj)`; check the generic function's methods |
| `Cannot find package` / `raco pkg install` failure | The collection is not installed or not linked | `raco pkg install --auto --link .` in the package root |
| `LOAD: file does not exist` / `cannot open` | Wrong path, or a relative path resolved against the wrong directory | Use `(build-path (current-directory) ...)` or an absolute path |

## Performance

Cost lives in three places: compilation that never happened (an interpreted `.rkt` re-expands macros on every run), allocation of list cells in loops that should use vectors or accumulators, and generic arithmetic that boxes numbers. Measure with the dialect's own profiler before touching anything — `(require profile)` reports call counts and cumulative time per function in Racket, `sb-sprof` is a statistical sampler that costs little enough to run on a real workload.

1. Compile. `raco make` produces `.zo` files; without them every `racket file.rkt` run pays macro expansion again. For a script, `raco make` once and ship the compiled form.
2. Use `#lang racket/base` rather than `#lang racket` in library modules: it loads a much smaller initial environment, which is most of the startup time.
3. Replace `list-ref`/`car`-`cdr` walks with vectors and `for` loops over `in-vector`, or with `for/fold` over the right sequence type. `list-ref` is O(n) per access, so a naive index loop is quadratic.
4. Make the loop tail-recursive with an accumulator, or use `foldl`/`for/fold`. In SBCL this is also what keeps you off the control stack.
5. Type the hot module only: `#lang typed/racket` removes boxing and adds static checks inside it, while the boundary keeps contracts. In SBCL, `(declaim (optimize (speed 3) (safety 1)))` with `(the fixnum ...)` declarations and `(declare (dynamic-extent ...))` for rest lists does the same job.
6. Stop consing per element. Avoid `&rest`/`apply` in hot CL loops, prefer `aref` on specialised arrays over generic `elt`, and build output into a string port rather than appending strings.
7. Use `eval` zero times in hot code: compile the form once into a function and call that.

The wasted effort is converting an entire Racket program to `#lang typed/racket` to speed up one numeric loop. Every boundary crossing gains a contract check, the untyped/typed split forces wrappers, and the measured gain is often negative; type the hot module and leave the rest alone.

## Security

- `read` with `*read-eval*` enabled in Common Lisp. `#.(...)` is evaluated at read time, so parsing an untrusted config or network payload is arbitrary code execution. Bind `*read-eval*` to `nil` around every `read` of external data.
- `eval` of data that came from a request, in any dialect. There is no safe way to do this in-process; either interpret the data with your own functions or run untrusted code in `racket/sandbox`, which enforces memory and time limits.
- Shell interpolation. `(system "convert ...")` runs `/bin/sh` and any request value containing `;` or `$()` executes. Use `system*` with separate argument strings, or `subprocess` with an argument list.
- `intern` on user-supplied strings in Common Lisp. Interned symbols live for the life of the image and are not collected, so a few million distinct inputs is a memory-exhaustion denial of service. Keep them as strings.
- TLS that does not verify. Racket's `net/http-client` sends without checking the peer unless you pass a verifying SSL context; the same is true of hand-rolled `openssl` connections. Pass a context built from the system trust store.
- Loading code from a directory you do not control. ASDF will load an `.asd` from the current directory, `guile -l` and `load` take relative paths, and `~/.sbclrc` runs at startup — a hostile working directory or home file is code execution.
- `dynamic-require` on a path derived from input, which compiles and runs whatever it finds. Resolve module paths from a fixed allowlist.
- Secrets in `info.rkt` and in `*features*`-guarded debug branches that ship with the package. Keep credentials in the environment and read them at the edge.

## Review checklist

1. Every loop whose depth depends on input is tail-recursive with an accumulator, or uses `foldl`/`for/fold`.
2. No `car`/`first`/`cadr` on a list that could be empty without a `null?`/`empty?` guard or a `match` pattern.
3. `equal?`/`string=?`/`=` are used for value comparison; `eq?` appears only where identity is genuinely meant.
4. Every macro is `syntax-rules`/`syntax-parse` (or fully `gensym`ed), and its expansion has been read once with `raco expand`.
5. Mutable state is confined: `set!`/`setf` appears in one module, and the mutation is visible in the function's signature or docstring.
6. Nothing destructive (`sort`, `nreverse`, `set-car!`) is applied to a list the function did not create.
7. CL packages are defined before use, exported symbols are deliberate, and no two `:use`d packages collide.
8. Racket modules declare `provide` explicitly, and the public surface has contracts where the boundary is a trust boundary.
9. No `eval`, `read` of untrusted text, `intern` of user strings, or `system` with interpolation anywhere on a request path.
10. Tests live where the runner finds them: `raco test` reaches them, or `asdf:test-system` is wired to a real test system.
11. `compiled/` and `*.fasl` are ignored, and the build compiles (`raco make`) rather than interpreting on every run.
12. Formatting is stable under the project's tool, and parentheses were never the thing under review.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://racket-lang.org/documentation/](https://racket-lang.org/documentation/)
- [https://www.gnu.org/software/mit-scheme/documentation/](https://www.gnu.org/software/mit-scheme/documentation/)
