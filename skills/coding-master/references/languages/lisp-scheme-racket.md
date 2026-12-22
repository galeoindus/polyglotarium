# Lisp / Scheme / Racket

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm, homoiconic, macro-extensible. Dynamically typed; Racket offers gradual typing as `#lang typed/racket`, and Common Lisp ships optional `declaim` type declarations the compiler may use |
| Runtime or VM | Dialect-specific. Racket CS is Chez Scheme underneath (since Racket 8.0); SBCL is a native compiler with no interpreter in the default path; Guile 3 has a JIT; Chicken compiles through C; MIT Scheme is a bytecode interpreter |
| Package and build tool | Racket: `raco pkg` plus `info.rkt`, with `raco make` for compilation. Common Lisp: Quicklisp plus ASDF (`asdf:load-system`). Scheme: implementation-specific, often nothing at all |
| Test runner | Racket `raco test` with `rackunit`; Common Lisp `asdf:test-system` with FiveAM or Rove; Scheme SRFI-64 (`test-begin`/`test-equal`) |
| Linter | No standard one anywhere. `raco make` plus compiler warnings, SBCL's warnings at high safety, and `syntax-parse` at compile time are what you get |
| Formatter | Racket `raco fmt` (package `fmt`); elsewhere structural editing with paredit or parinfer, since indentation is the only formatting that matters |
| Debugger | DrRacket's stepper and `raco expand`; the SBCL debugger with numbered restarts; `(trace f)`; SLIME/SLY inspector; Guile's `(debug)` REPL |
| Profiler | Racket `(require profile)` and `raco profile`; SBCL `sb-sprof`; Guile `(statprof)`; Chicken `-profile` |
| Release cadence | Racket ships roughly twice a year on the 9.x line (9.0 in October 2025 added parallel threads, 9.3 on 13 August 2026); SBCL and Guile release when they release; the Scheme standard itself is R7RS-small (2013), with SRFIs and the R7RS-large editions as the ongoing extension channel. Check the current release of whichever implementation you target |
| Where it is used | Symbolic AI, planning and rule engines (Common Lisp), language-oriented programming and DSLs (Racket), teaching (HtDP, SICP), GNU Guix's extension language (Guile), Emacs (Emacs Lisp), audio and live-coding (SBCL, Chicken) |
| Reading the code samples | Every sample names its dialect in the fence tag: `racket`, `lisp` (SBCL/Common Lisp), or `scheme` (R7RS). Where a construct is dialect-specific the prose says so |

## Snapshot

Every dialect here rests on one idea: a program is a list. `read` produces data, `eval` consumes it, and a macro is an ordinary function from forms to forms that runs at compile time. That makes the language extensible without a parser generator — `syntax-rules`/`syntax-case`/`syntax-parse` in Scheme and Racket, `defmacro` with quasiquote in Common Lisp — at the price that every abstraction you build is invisible to the next reader unless it is documented.

The dialects diverge on what they guarantee, and the divergence is what matters in practice.

**Scheme is small and specifies proper tail calls.** R7RS says a call in tail position must run in constant space, so a tail-recursive loop is a loop by standard, not by compiler kindness. First-class continuations via `call/cc` with `dynamic-wind` for unwinding are also required. The standard is deliberately minimal; the SRFI process fills the gaps, and implementations differ on libraries, on numeric tower completeness, and on how much of `call/cc` is actually cheap.

**Common Lisp is large and standardised** (ANSI X3.226-1994, unchanged since). CLOS with multiple dispatch and method combination, conditions and restarts as a mechanism separate from exceptions, `setf` places, a full numeric tower with rationals and complex numbers, and a condition system designed so that a handler can run *before* the stack unwinds. It is the only language here with a standardised, portable, interactive debugger protocol in practice.

**Racket is a Scheme with engineering added**: a real module system, contracts, `#lang` as a first-class concept, immutable pairs by default, a package manager, and libraries from web servers to a typed sister language. Racket CS (the default runtime since 8.0) is Chez Scheme with Racket's libraries, which is why startup and numeric performance improved markedly at that release.

You run these as a compiled artefact or a script. `racket main.rkt` after `raco make main.rkt` (which produces `.zo`), `sbcl --script` or a saved core image, `guile main.scm`, `csc` for Chicken. In Common Lisp and in Chez the normal workflow is to build an image once and dump it, which is why startup can be milliseconds in deployment even though the source is huge.

## Dialect map

| Question | R7RS Scheme | Racket | Common Lisp |
|---|---|---|---|
| Tail calls | Required in tail position | Required, including through `let`/`when` bodies | Not required by the standard; SBCL does it with `(declaim (optimize (debug 0)))` in practice, but do not rely on it |
| Macros | `syntax-rules` (hygienic, pattern-based) | `syntax-rules`, `syntax-case`, `syntax-parse` | `defmacro` (unhygienic, arbitrary code at expansion time) |
| Module system | Libraries via `define-library`; implementations vary | `module`, `provide`/`require`, `#lang` | Packages with `defpackage`, symbol-based, no file mapping |
| Namespaces | One | One | Two: value and function cells, plus separate keyword and class namespaces |
| Boolean and empty list | `#t`/`#f`, `'()` distinct from `#f` | `#t`/`#f`, `'()` distinct from `#f` | `t`/`nil`, and `nil` is also the empty list |
| Continuations | Full, via `call/cc` | Full, via `call/cc` and delimited `call-with-composable-continuation` | Not first-class; use `block`/`return-from` or conditions |
| Numeric tower | Optional beyond integers and reals | Rationals and complex numbers supported | Required by the standard, including rationals and complex |
| Concurrency | Not specified | Places, futures, threads | Implementation-specific (SBCL threads, Bordeaux Threads as a portability layer) |

Read every section below with that table in mind: a claim about tail calls is a claim about Scheme and Racket, not about Common Lisp; a claim about `provide` is Racket-only.

## Language tour

**Definitions and bodies.** `define` at module level; `let`/`let*`/`letrec` for local bindings. A function body is a sequence of expressions; the last one's value is the result.

```racket
#lang racket/base
(require racket/list)

(define (mean xs)
  (define n (length xs))
  (if (zero? n)
      +nan.0
      (/ (for/sum ([x (in-list xs)]) x) n)))

(mean '(1 2 3 4))    ; 2.5
```

**Structs.** `struct` gives a constructor, predicate, accessors and (with `#:transparent`) printable equality — in Racket, structural equality on opaque structs is identity.

```racket
(struct point (x y) #:transparent #:mutable)
(define p (point 1 2))
(point-x p)              ; 1
(set-point-x! p 10)      ; requires #:mutable
```

In Common Lisp the equivalent is `defstruct` (single inheritance, `:conc-name`, `:include`) or `defclass` when you want CLOS dispatch.

**Pattern matching is the idiom, not the exception.** Racket's `match` replaces most `cond` chains over structs and lists.

```racket
(define (shape-area s)
  (match s
    [(list 'circle r)         (* pi r r)]
    [(list 'rect w h)         (* w h)]
    [(point x y)              (sqrt (+ (* x x) (* y y)))]
    [_                        (error 'shape-area "unknown shape: ~a" s)]))
```

**Iteration is `for` comprehensions with sequence types**, and they compose with `#:when`, `#:unless`, and multiple clauses.

```racket
(for/list ([x (in-range 10)] #:when (even? x)) (* x x))    ; '(0 4 16 36 64)
(for/fold ([acc 0]) ([x (in-vector #(1 2 3))]) (+ acc x))  ; 6
```

**Equality has five levels and picking wrong is a real bug.** `eq?` is identity, `eqv?` identity for numbers and characters, `equal?` structural, `=` numeric value, `string=?` text. In Racket, `equal?` on immutable structures is structural and hashable, which is why `#:transparent` matters for `hash` keys.

**Errors and conditions are different things.** Racket raises exceptions (`raise`, `error`, `raise-user-error`) with `with-handlers`; Common Lisp *signals conditions*, and handlers may run before unwinding, which is what makes restarts possible.

```lisp
;; Common Lisp: retry a parse with a restart, no unwinding of the caller's stack
(define-condition bad-record (error)
  ((line :initarg :line :reader bad-record-line)))

(defun parse-line (line)
  (handler-bind ((bad-record
                   (lambda (c)
                     (declare (ignore c))
                     (invoke-restart 'skip-line))))
    (restart-case (really-parse line)
      (skip-line () nil))))
```

**Modules and namespaces differ.** Racket: `provide`/`require` at module level, and a module path is a file path. Common Lisp: `defpackage` with `:use`/`:export`/`:import-from`, and symbol identity is global and permanent.

**Macros are the extension mechanism**, covered separately below.

## Macros

A macro is a function from syntax to syntax, run between reading and compiling. Racket and Scheme make it hygienic by default: identifiers a macro introduces are renamed so they cannot capture the caller's bindings. Common Lisp's `defmacro` is unhygienic and hands you the raw forms.

```racket
;; Pattern-based, hygienic, no runtime cost. `tmp` cannot clash with the caller's `tmp`.
(define-syntax-rule (swap! a b)
  (let ([tmp a])
    (set! a b)
    (set! b tmp)))
```

```racket
;; When the pattern is not enough, syntax-parse gives errors at the call site.
(require syntax/parse/define)

(define-syntax-parse-rule (with-timing label body ...)
  #:with (t0) (generate-temporaries #'(label))
  (let ([t0 (current-inexact-milliseconds)])
    (begin0 (begin body ...)
            (eprintf "~a: ~ams\n" label (- (current-inexact-milliseconds) t0)))))
```

`generate-temporaries` is the escape hatch when you need a name that is guaranteed fresh; in plain `syntax-rules` you get that automatically, and `syntax-case` gives you `with-syntax` for the same purpose.

```lisp
;; Common Lisp: unhygienic, so every introduced name must be gensym'd
(defmacro with-retry ((times) &body body)
  (let ((attempt (gensym "ATTEMPT")))
    `(loop for ,attempt from 1 to ,times
           do (handler-case (progn ,@body)
                (error (e)
                  (when (= ,attempt ,times) (error e)))))))
```

Four rules that keep macros from becoming the problem:

- **Expand once and read it.** `raco expand file.rkt` prints the fully expanded program; if you cannot read the expansion, the macro is too clever. In Common Lisp, `(macroexpand-1 '(form))` and `(macroexpand '(form))`.
- **Never expand to a bare `define` in an expression position.** Racket will reject it with `define: bad syntax`, and the fix is a `define-syntax` that produces a definition context (`begin` at module level, or `define-syntaxes`).
- **Keep the expansion small.** A macro that expands to forty lines per call site multiplies compile time and makes the debugger's frames meaningless.
- **Reject bad call sites at expansion time.** `syntax-parse` with `#:literals` and a `~!` in the pattern reports the error at the caller's line with the caller's source, which is the difference between a macro that teaches and one that produces an error inside your module. In Common Lisp, check the arguments with `(destructuring-bind ...)` in the macro body and `(error "with-retry: expected a positive integer, got ~a" times)`.

## Project structure

Racket, the layout `raco pkg` expects:

```text
my-pkg/
  info.rkt                package metadata: deps, build deps, test-command, scribblings
  main.rkt                #lang racket/base, provides the public API
  private/
    parse.rkt             internal module, never exported
  tests/
    main.rkt              rackunit tests, run by `raco test .`
  scribblings/
    my-pkg.scrbl          docs, built by `raco setup`
  compiled/               .zo output - gitignore this
```

```racket
;; info.rkt
#lang info
(define collection 'multi)
(define deps '("base" "rackunit-lib"))
(define build-deps '("scribble-lib" "racket-doc"))
(define test-command '("raco" "test" "tests"))
(define scribblings '(("scribblings/my-pkg.scrbl" ())))
```

Common Lisp with ASDF:

```text
my-system.asd             system definition: components, dependencies, test-op
src/package.lisp          defpackage forms, loaded first
src/main.lisp
t/main.lisp               test system, or a :test-op on the main system
```

```lisp
;; my-system.asd
(asdf:defsystem "my-system"
  :version "0.1.0"
  :depends-on ("alexandria" "cl-ppcre")
  :serial t
  :components ((:file "src/package") (:file "src/main"))
  :in-order-to ((test-op (test-op "my-system/tests"))))

(asdf:defsystem "my-system/tests"
  :depends-on ("my-system" "fiveam")
  :components ((:file "t/main"))
  :perform (test-op (o c) (symbol-call :fiveam :run! :my-system)))
```

Beginners get these wrong in a reliable order. They load `package.lisp` after the file that uses its symbols, which fails at read time with an unbound symbol before any code runs. They put tests in `(module+ test ...)` inside files that `raco test` never reaches — it only walks the paths you give it. They write a `main.rkt` with top-level side effects, so `raco test` executes it as a script. They commit `compiled/` and `*.fasl`. And in ASDF, they put `:serial t` nowhere and then wonder why `defpackage` runs after its first use.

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
raco test -t .                       # summary table with pass and fail counts
raco expand main.rkt                 # see what your macros actually produce
raco setup --check-pkg-deps --pkgs my-pkg
raco fmt -i main.rkt                 # package `fmt`
raco exe -o my-pkg main.rkt          # standalone executable
raco distribute dist my-pkg          # bundle it with its shared libraries
raco pkg remove my-pkg
```

```bash
 # Common Lisp (SBCL). Quicklisp is loaded from ~/.sbclrc.
sbcl --script run.lisp
sbcl --non-interactive \
     --eval '(asdf:load-system :my-system)' \
     --eval '(asdf:test-system :my-system)'
sbcl --load my-system.asd --eval '(asdf:load-system :my-system)'
sbcl --eval "(sb-ext:save-lisp-and-die \"app\" :toplevel #'main :executable t)"
```

```lisp
;; in the REPL
(ql:quickload "my-system")            ; fetch if missing, then load
(asdf:load-asd "my-system.asd")       ; register a system from a path
(asdf:test-system :my-system)
(compile-file "src/main.lisp")        ; compile one file, warnings on the terminal
(load "src/main.fasl")
```

```bash
 # other Schemes
guile -L . main.scm
guild compile main.scm                # Guile bytecode
csc -O2 main.scm                      # Chicken, compiles through C
chicken-install my-egg
chez --script main.scm
mit-scheme --load main.scm
```

```racket
;; Racket debug and profile, from the REPL
(require racket/trace) (trace my-fn)
(require profile) (profile (work))
```

Two flags carry most of the operational weight. `raco make` before running anything you will run twice: an interpreted `.rkt` re-expands every macro on every start, and the difference on a large module graph is seconds. `--script` (SBCL, Chez) skips the interactive debugger, which is what you want in CI and never what you want at the REPL.

## Idioms that matter

- **Tail position is a guarantee in Scheme and Racket, not a hint.** A loop written as a tail-recursive accumulator runs in constant space; the same loop with a `cons` after the recursive call grows, and in SBCL it exhausts the control stack.
- **Pick the right equality.** `eq?` identity, `eqv?` numbers and characters, `equal?` structure, `=` numeric value, `string=?` text. `(eq? "abc" "abc")` is allowed to be false, so a string compared with `eq?` fails intermittently.
- **Macros must be hygienic.** `syntax-rules`, `syntax-case` and `syntax-parse` rename what a macro introduces, which is why "it broke when the caller had a variable called `tmp`" never happens with them and always happens with hand-rolled `gensym`.
- **`defvar` versus `defparameter` in Common Lisp.** `defvar` does not rebind a variable that already has a value, so re-evaluating the form after editing it changes nothing; `defparameter` always does. Choosing wrong makes the REPL lie to you.
- **Know your binding form.** `let` bindings cannot see each other, `let*` see the previous ones, `letrec`/`letrec*` see all of them and must not be used before initialisation. Most "unbound identifier" reports are a `let` that should have been a `let*`.
- **In Common Lisp, `sort` is destructive.** `(sort xs #'<)` may reorder the caller's list; `(sort (copy-list xs) #'<)` is what you want unless you own the list. `nreverse` versus `reverse` is the same distinction.
- **In Common Lisp, `(car nil)` is `nil`, not an error.** `nil` is the empty list and false at once, so a missing element looks like a legitimate `nil`; check with `null`/`endp` before trusting the shape.
- **Contracts at module boundaries in Racket, not inside loops.** A `provide/contract` on the exported function costs one check per call; the same contract applied per element inside a loop is the usual reason contracted Racket underperforms.
- **`eval` is a compiler invocation.** Inside a loop it recompiles every iteration, and over data from a request it is remote code execution. Compile once into a closure, or interpret the data yourself.
- **Prefer `match` over nested `car`/`cdr` tests.** It states the shape once, reports a failed match as one error, and the compiler generates the same tests you would have written.

## Common tasks, with code

### A complete Racket program

Reads `id,kwh` lines, aggregates per meter, and prints a report. Run with `racket meter.rkt readings.csv`.

```racket
#lang racket/base
(require racket/list racket/string racket/format racket/file)

(struct reading (id kwh) #:transparent)

(define (parse-line line)
  (match (string-split line ",")
    [(list id kwh) (reading (string-trim id) (string->number (string-trim kwh)))]
    [_ (error 'parse-line "bad row: ~a" line)]))

(define (load-readings path)
  (define lines (file->lines path))
  (for/list ([line (in-list (rest lines))]          ; drop the header
             #:unless (string=? "" (string-trim line)))
    (parse-line line)))

(define (by-meter rs)
  (for/fold ([acc (hash)]) ([r (in-list rs)])
    (hash-update acc (reading-id r)
                 (lambda (ks) (cons (reading-kwh r) ks))
                 '())))

(define (summarise path)
  (for/list ([(id ks) (in-hash (by-meter (load-readings path)))])
    (define total (for/sum ([k (in-list ks)]) k))
    (format "~a ~a kWh across ~a readings" id (~r total #:precision 2) (length ks))))

(define (main args)
  (cond
    [(empty? args) (eprintf "usage: racket meter.rkt <csv>\n") 1]
    [else (for ([line (in-list (summarise (car args)))]) (displayln line)) 0]))

(main (vector->list (current-command-line-arguments)))
```

What is Racket rather than Scheme-with-libraries: `match` for the row shape, `for/fold` with a hash accumulator instead of a `set!` loop, `#:transparent` so structs compare structurally in tests, and `~r` for formatting. Note the explicit `(rest lines)` rather than `cdr`, which fails loudly on an empty file instead of silently returning `'()`.

### The same shape in Common Lisp

```lisp
(defstruct reading id kwh)

(defun parse-line (line)
  (destructuring-bind (id kwh) (uiop:split-string line :separator ",")
    (make-reading :id (string-trim " " id)
                  :kwh (or (parse-number:parse-number kwh)
                           (error "bad row: ~a" line)))))

(defun summarise (path)
  (let ((totals (make-hash-table :test #'equal)))
    (with-open-file (s path :direction :input)
      (read-line s nil)                          ; header
      (loop for line = (read-line s nil)
            while line
            for r = (parse-line line)
            do (incf (gethash (reading-id r) totals 0) (reading-kwh r))))
    (loop for id being the hash-keys of totals using (hash-value total)
          do (format t "~a ~,2f kWh~%" id total))))
```

`loop` is the Common Lisp iteration idiom and reads as English once you know the keywords; `with-open-file` closes on unwind, including on a signal. `parse-number` is a Quicklisp library — the standard's `read-from-string` would accept arbitrary Lisp syntax and is not a number parser.

## Testing and CI

```racket
;; tests/main.rkt
#lang racket/base
(require rackunit "../main.rkt")

(define (check-mean)
  (check-equal? (mean '(1 2 3)) 2)
  (check-= (mean '(1 2)) 1.5 1e-9)
  (check-exn exn:fail? (lambda () (parse-line "junk"))))

(check-mean)
```

`raco test .` finds `(module+ test ...)` submodules and, for a `#lang racket` test file, runs the module itself. `check-=` with an explicit epsilon is the numeric comparison to use; `check-equal?` on floats is the same mistake as `==` anywhere else.

```lisp
;; FiveAM, wired through asdf:test-system
(def-suite my-system :description "core")
(in-suite my-system)

(test mean-basics
  (is (= 2 (mean '(1 2 3))))
  (signals error (parse-line "junk")))
```

```yaml
 # .github/workflows/ci.yml
name: CI
on: [push, pull_request]
jobs:
  racket:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: Bogdanp/setup-racket@v1.11
        with:
          distribution: 'full'
          version: 'stable'
      - run: raco pkg install --auto --batch
      - run: raco make main.rkt tests/main.rkt
      - run: raco test -x .
  sbcl:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: sudo apt-get install -y sbcl
      - run: |
          sbcl --non-interactive \
            --eval '(require :asdf)' \
            --eval '(asdf:load-asd (truename "my-system.asd"))' \
            --eval '(asdf:test-system :my-system)'
```

Compile before testing in CI (`raco make`). A green test run against interpreted code tells you nothing about whether the compiled artefacts build, and the two failure modes are different.

## Ecosystem and libraries

**Racket.** Packages come from the catalog via `raco pkg`, and the distribution ships a large set of collections that are not in `racket/base`. What a project actually pulls in:

| Need | Collection | Note |
|---|---|---|
| Core language | `racket/base` | Much smaller initial environment than `racket`; use it in library modules |
| Contracts | `racket/contract` | `provide/contract`, `contract-out`; checks at the boundary only |
| Testing | `rackunit-lib` | `check-equal?`, `check-=`, `check-exn` |
| Docs | `scribble-lib`, `racket-doc` | `scribble/manual`, `@racket[...]`, `raco setup` builds it |
| Data | `data-lib` | `data/collection`, `data/queue`, `data/heap` |
| Maths | `math-lib` | Distributions, statistics, `math/bigfloat` |
| Web | `web-server-lib`, `racket/place` | `#lang web-server` for stateless servlets |
| Database | `db-lib` | `db:sqlite3`, `db:postgresql` via `db-lib`'s connection layer |
| GUI | `gui-lib`, `draw-lib` | DrRacket's own toolkit |
| Plots | `plot-lib` | Static and interactive; Makie-equivalent for Racket |
| Typed | `typed-racket-lib` | `#lang typed/racket`, `typed/racket/unsafe` |

Other `#lang`s are packages, not modes: `#lang scribble/manual` for documentation, `#lang rhombus` (a Racket-adjacent syntax on the same runtime), `#lang datalog`, `#lang racket/base` plus `syntax/parse` for DSLs. That is the language-oriented programming story in practice: a DSL is a package with a `#lang` line, and its users never see the macro layer.

**Common Lisp.** Quicklisp is the distribution channel: `(ql:quickload "alexandria")` fetches from the current dist and installs into `~/quicklisp/local-projects` or the dist directory. The libraries a project depends on in practice are stable and old — `alexandria` (utility macros), `cl-ppcre` (regex), `closer-mop` (portable MOP), `bordeaux-threads` (portability over SBCL threads), `lparallel` (work queues), `hunchentoot` or `woo` (HTTP), `dexador` (client), `jonathan`/`jzon` (JSON), `local-time`, `cffi`, and one of `fiveam`/`rove`/`parachute` for tests. `serapeum`, `trivia` (pattern matching) and `str` are the modern conveniences.

The gap versus other ecosystems is version pinning. Quicklisp ships one version per library per dist, so "the version we tested" is "the dist we had". Reproducible builds need `qlot` (a per-project dist and `quicklisp` file) or CLPM; a Docker image pinned to a dist date is the pragmatic answer.

**Scheme.** There is no package ecosystem in the usual sense: the standard extension channel is the SRFI process, and implementations ship their own libraries. Guile has modules under `(srfi srfi-N)` and `(ice-9 ...)`; Chicken has eggs via `chicken-install`; Chez has almost nothing beyond the standard, deliberately. Portability across Schemes is a genuine research project, which is why most production Scheme is single-implementation by design.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| One pair of parentheses too many | `application: not a procedure; expected a procedure that can be applied to arguments, given: 1` | Reindent the form; the extra `(` is visible once the arguments line up |
| `car`/`first` of an empty list | Racket: `car: contract violation, expected: pair?, given: '()`; CL: silently `nil` | Check `null?`/`empty?`/`endp` first, or use `match` |
| Non-tail recursion on growing input | SBCL: `Control stack exhausted`; Racket: heap growth and GC thrash rather than a crash | Accumulator argument and a self-call in tail position, or `for/fold` |
| `let` binding referring to a sibling | `unbound identifier; also, no #%top syntax transformer is bound` | `let*` when a binding depends on an earlier one |
| Shadowing a builtin | Contract violations or wrong results far from the `define` that caused it | Rename; do not rebind `list`, `map`, `length`, `count` |
| Mutating a literal or shared list | Works, then silently corrupts a caller's data or crashes the GC | Copy first (`copy-list`, `list-copy`); treat quoted data as read-only |
| `hash-ref` on a missing key | `hash-ref: no value found for key` | A failure thunk `(hash-ref h k (lambda () #f))`, or `hash-has-key?` |
| Unhygienic macro | Breaks only when the caller happens to use the same name | `syntax-rules`/`syntax-parse`, or `gensym` for every introduced binding |
| Exact versus inexact arithmetic | `(/ 1 3)` is a rational, `(= 1 1.0)` is true, `(eqv? 1 1.0)` is false | Use `=` for numeric comparison; convert with `exact->inexact` deliberately |
| `require`/`load` inside a function body | Slow first call, or a compile-time error in Racket | Top-of-module `require`; `dynamic-require` only when genuinely optional |

## Debugging

The image is the debugger. Get the system into the failing state once, then evaluate subforms of the failing expression in place, from the innermost outward — in every dialect the error names a form and a value, and the innermost form that evaluates to something unexpected is the bug. Racket adds two things worth knowing: DrRacket's stepper shows the reduction sequence one step at a time, and `raco expand` prints the fully expanded program, which is the only honest way to see what a macro did.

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
(macroexpand-1 '(with-retry (3) (work))) ; one step of expansion
```

SBCL's debugger is the reason people stay: a condition signals *before* the stack unwinds, offers numbered `restart`s — `ABORT`, `CONTINUE`, `RETRY`, or your own from `restart-case` — and you pick one by number. That turns "reproduce it again" into "fix it where it broke"; `(invoke-restart 'retry)` does the same from code. A backtrace there lists frames from innermost out, with argument values while the frame is live, which is more than most debuggers give you. Racket has no equivalent restart protocol, so the substitute is `with-handlers` plus a re-raise that preserves the original exception as the cause.

### A debugging session, step by step

**Racket: the CSV that was fine until it was empty.** The report script works on every fixture in `tests/` and dies on the first production file.

```bash
$ racket meter.rkt readings.csv
meter.rkt:24:0: rest: contract violation
  expected: pair?
  given: '()
  context...:
   /home/dev/my-pkg/meter.rkt: [running body]
```

The error names `rest` and an empty list, so the shape assumption is the bug, not the arithmetic. Read line 24 with the caller in mind: `(rest lines)` drops the header, and a file with only a header — or a zero-byte file — has no pair to drop.

```racket
;; before
(define (load-readings path)
  (define lines (file->lines path))
  (for/list ([line (in-list (rest lines))] ...) (parse-line line)))

;; after: the empty case is a value, not an exception
(define (load-readings path)
  (match (file->lines path)
    ['() '()]                                     ; empty file
    [(cons _header rows)                          ; drop exactly the header
     (for/list ([line (in-list rows)] #:unless (string=? "" (string-trim line)))
       (parse-line line))]))
```

Then pin it with a test that fails on the old code, which is the only part of the session that survives:

```racket
(module+ test
  (check-equal? (load-readings (make-temporary-file)) '())
  (check-equal? (length (load-readings "tests/header-only.csv")) 0))
```

**SBCL: the report that exhausted the control stack.** A recursive tree walk over a 200k-node structure dies with `Control stack exhausted`. At the debugger, the first ten frames all name the same function with a growing argument — the tell for a non-tail recursion:

```lisp
* (sb-debug:print-backtrace :count 10 :stream *standard-output*)
0: (WALK-TREE #<NODE 0x1234>)
1: (WALK-TREE #<NODE 0x1298>)
...
```

The fix is an explicit accumulator with the self-call in tail position (or `loop` over a worklist, which is what you want if the tree can be deeper than the stack can ever be):

```lisp
(defun walk-tree (root fn)
  (loop with stack = (list root)
        while stack
        for node = (pop stack)
        do (funcall fn node)
           (setf stack (nconc (node-children node) stack))))
```

What SBCL gives you that nothing else here does is the restart list at the moment of failure. A malformed record mid-file does not need a rerun: bind a `handler-bind` that offers `skip-line`, and the debugger prints `0: [SKIP-LINE] skip this record` above the backtrace. Choosing `0` resumes inside the loop that signalled, with the surrounding stack intact — the parse continues on the next line, and you see how many bad records there are in one pass instead of one per run.

The three tells: `application: not a procedure` is almost always a stray pair of parentheses, so reindent before reading logic; `unbound identifier` (Racket) or `The variable X is unbound` (SBCL) is a scope or spelling problem, not a value problem, so look at the enclosing `let`/`define`; `contract violation` names the boundary that was crossed, so the caller is passing the wrong type and the callee is innocent.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `application: not a procedure ... given: 1` (Racket) | A non-function is in call position: extra parens, or a value where a function was expected | Reindent; check the operator of the form |
| `car: contract violation, expected: pair?, given: '()` | You took the head of an empty list | Guard with `null?`/`empty?`, or restructure with `match` |
| `unbound identifier; also, no #%top syntax transformer is bound` (Racket) | A name is not in scope: typo, missing `require`, or the wrong `let` | `let*` for dependent bindings; check the module's `require`s |
| `The variable X is unbound` (CL) | Same, with the CL reader having interned the symbol | `defvar`/`defparameter`/`let` it, or fix the package |
| `read-syntax: expected a ")" to close "("` (Racket) | Unbalanced parentheses | Structural editing; `raco expand` to locate the open form |
| `hash-ref: no value found for key` | Missing key with no failure thunk | `hash-has-key?` or a failure thunk |
| `Control stack exhausted` (SBCL) | Non-tail recursion too deep, or runaway recursion | Accumulator and tail call; check the base case |
| `The value NIL is not of type ...` (SBCL) | A `nil` reached a typed or `the`-declared position | Find the function that returned `nil`; check `car`/`gethash` results |
| `no #%module-begin binding in the module's language` | `#lang` missing or wrong at the top of the file | Add the `#lang` line the project uses |
| `define: bad syntax` | A `define` where definitions are not allowed, or a macro misuse | Move it to a body position; read the reported form |
| `Cannot find package` on `raco pkg install` | The collection is not installed or not linked | `raco pkg install --auto --link .` in the package root |

## Performance

Cost lives in three places: compilation that never happened (an interpreted `.rkt` re-expands macros on every run), allocation of list cells in loops that should use vectors or accumulators, and generic arithmetic that boxes numbers. Measure with the dialect's own profiler before touching anything — `(require profile)` reports call counts and cumulative time per function in Racket, and `sb-sprof` is a statistical sampler cheap enough to run on a real workload.

1. Compile. `raco make` produces `.zo` files; without them every `racket file.rkt` run pays macro expansion again. For a script, `raco make` once and ship the compiled form.
2. Use `#lang racket/base` rather than `#lang racket` in library modules: it loads a much smaller initial environment, which is most of the startup time.
3. Replace `list-ref`/`car`-`cdr` walks with vectors and `for` loops over `in-vector`, or with `for/fold` over the right sequence type. `list-ref` is O(n) per access, so a naive index loop is quadratic.
4. Make the loop tail-recursive with an accumulator, or use `foldl`/`for/fold`. In SBCL this is also what keeps you off the control stack.
5. Type the hot module only: `#lang typed/racket` removes boxing and adds static checks inside it, while the boundary keeps contracts. In SBCL, `(declaim (optimize (speed 3) (safety 1)))` with `(the fixnum ...)` declarations and `(declare (dynamic-extent ...))` for rest lists does the same job.
6. Stop consing per element. Avoid `&rest`/`apply` in hot CL loops, prefer `aref` on specialised arrays over generic `elt`, and build output into a string port rather than appending strings.

### Before and after: the quadratic walk

The loop that reads like a translation of a `for` loop from another language, and the one that fits the data structure.

```racket
;; before: list-ref is O(n), so the loop is O(n^2), and cons builds garbage
(define (scale-all xs k)
  (for/list ([i (in-range (length xs))])
    (* k (list-ref xs i))))
```

```racket
;; after: one pass, no indexing, no intermediate length
(define (scale-all xs k)
  (for/list ([x (in-list xs)]) (* k x)))

;; and when you genuinely need an index, walk the vector, not the list
(define (scale-vector v k)
  (for/vector #:length (vector-length v) ([x (in-vector v)]) (* k x)))
```

```racket
> (time (length (scale-all (make-list 5000 1.0) 2.0)))
cpu time: 38 ms, real time: 39 ms          ; before: ~12.5M list-ref steps
> (time (length (scale-all (make-list 5000 1.0) 2.0)))
cpu time: 1 ms, real time: 1 ms            ; after: 5000 conses
```

The gap widens with input size, which is the point: doubling the list length quadruples the first number and doubles the second. The Common Lisp equivalent is the same lesson with a different idiom: `(loop for x in xs collect (* k x))` is linear, while `(loop for i below (length xs) collect (* k (nth i xs)))` is not, and `nth` on a long list is the single most common performance defect in ported CL code. When the access pattern really is indexed, the data structure should be a `simple-vector` with `aref`, not a list — `elt` on a list is still `nth`.

Two more shapes worth recognising. Building a result with `append` inside a loop is quadratic in the same way: use `cons` and `reverse` once, or `for/fold` with a `cons`, or a string port for text. And a `set!`-driven accumulator across a `for` loop is usually a `for/fold` waiting to be written, which also makes the loop's result explicit rather than a side effect of mutation.

The wasted effort is converting an entire Racket program to `#lang typed/racket` to speed up one numeric loop. Every boundary crossing gains a contract check, the untyped/typed split forces wrappers, and the measured gain is often negative; type the hot module and leave the rest alone.

## Interop and FFI

All three dialects call C directly; the mechanism differs, and so does the amount of ceremony.

**Racket: `ffi/unsafe` plus a definer.** Types are described with `_`-prefixed ctypes, and `_fun` builds a callable wrapper with automatic conversion.

```racket
#lang racket/base
(require ffi/unsafe ffi/unsafe/define)

(define-ffi-definer define-libm (ffi-lib "libm"))
(define-libm hypot (_fun _double _double -> _double))
(hypot 3.0 4.0)                                  ; 5.0

(define-ffi-definer define-libc (ffi-lib #f))    ; #f: symbols of the running process
(define-libc strlen (_fun _string/utf-8 -> _ulong))   ; a Racket string, copied in
(define-libc memcpy (_fun _pointer _pointer _ulong -> _pointer))

;; a struct by value: the ctype must match the C layout field for field
(define-cstruct _timespec ([tv-sec _long] [tv-nsec _long]))
(define-libc clock_gettime (_fun _int (_ptr o _timespec) -> _int))
(define-values (rc ts) (clock_gettime 0))         ; rc is the int; ts comes from the out-pointer
(timespec-tv-sec ts)
```

The `o` in `(_ptr o _timespec)` is an output argument: the wrapper allocates the struct, passes a pointer, and returns the filled value alongside the function's own result. `_ptr i` for input, `_ptr io` for both. Callbacks use `_cprocedure`, and anything the C side keeps beyond the call must be allocated with `malloc` or kept alive explicitly — Racket's collector moves objects, so a bare pointer into a Racket byte string is valid only for the duration of the call.

**SBCL: `sb-alien`.** Alien types are real types in the compiler, so a `sap-ref` with the wrong type is a crash rather than a conversion.

```lisp
(load-shared-object "libm.so.6")
(define-alien-routine ("hypot" c-hypot) double (x double) (y double))
(c-hypot 3.0 4.0)                                  ; 5.0d0

(define-alien-type timespec
  (struct timespec (sec long) (nsec long)))
(with-alien ((ts (struct timespec)))
  (alien-funcall (extern-alien "clock_gettime" (function int int (* (struct timespec))))
                 0 (addr ts))
  (slot ts 'sec))
```

SBCL's GC moves objects, so a pointer taken with `sb-sys:vector-sap` is valid only until the next allocation. `sb-sys:with-pinned-objects` is the guard, and it is required whenever C retains the pointer across a call.

**CFFI** is the portable Common Lisp answer, at a small conversion cost:

```lisp
(cffi:define-foreign-library libm (:unix (:or "libm.so.6" "libm.so")))
(cffi:use-foreign-library libm)
(cffi:defcfun ("hypot" hypot) :double (x :double) (y :double))
(cffi:defcfun ("strlen" strlen) :size-t (s :string))
(cffi:with-foreign-string (s "hello")
  (format t "~a~%" (strlen s)))
```

Four rules hold across all of them. Strings cross as UTF-8 bytes and the callee does not own the memory unless you allocated it. Errors come back as codes or `errno`, never as exceptions — check and translate. A callback into Lisp from a C thread must be registered as such (`sb-thread:make-thread` on a trampoline, `(ffi/unsafe) #:atomic? #t` in Racket), or the runtime will be in an inconsistent state when it allocates. And measure: a foreign call is 20-200 ns of overhead, so a per-element `ccall` in a loop is the wrong shape — pass the array and let C do the loop.

## Where it hurts at scale

- **Hiring and handover.** The dialects are rare, and the cost of a codebase nobody else can read is real. Mitigate with documentation of the macro surface, not with a style crusade.
- **Long-running images.** A Common Lisp deployment is usually a saved image, so state accumulates: caches, interned symbols, redefined functions, old closures. Restart on a schedule, and keep `*package*` and the readtable out of application code.
- **`intern` and the symbol table.** Interned symbols are permanent. Parsing millions of distinct user-supplied strings into symbols is a memory leak that never recovers; keep them as strings.
- **Racket startup.** A `#lang racket` script can take a few hundred milliseconds before your code runs, which matters for CLI tools. `#lang racket/base`, `raco make`, and `raco exe` are the three levers.
- **Concurrency.** Racket's places are separate processes with message passing; futures help only for numeric code; SBCL threads share everything. None of these is a story for a CPU-bound service with shared state, so design around message passing or independent workers.

## History and versions

| Year | Event |
|---|---|
| 1958 | Lisp 1 on the IBM 704: `eval`, `cons`, garbage collection, and code as data in one paper |
| 1975 | Scheme, from Sussman and Steele's Actor experiments: lexical scope and proper tail calls |
| 1984 | *Common Lisp the Language* (CLtL1); 1990 CLtL2 adds CLOS and the condition system |
| 1994 | ANSI X3.226-1994 standardises Common Lisp. It has not been revised since, and does not need to be |
| 1998 | R5RS: the small, widely implemented Scheme report |
| 2007 | R6RS: libraries, `syntax-case`, and a standard that split the community |
| 2013 | R7RS-small: the current small standard, with `define-library` and a renewed focus on portability |
| 1995-2010 | PLT Scheme becomes Racket (2010); `#lang`, contracts, and a real module system |
| 2020 | Guile 3.0 ships a JIT compiler; Guix is built on it |
| 2021 | Racket 8.0 replaces the BC runtime with Racket CS (Chez Scheme underneath) |
| 2025 | Racket 9.0 (October) adds parallel threads via `#:pool`, plus `black-box` for honest benchmarks |
| 2026 | Racket 9.3 (July) refines `raco pkg install` and ships the `ffi2` groundwork |

The R7RS-large process is the live standardisation effort: it assembles SRFIs into named editions (Red, Tangerine), so "R7RS-large" is a growing set of libraries rather than one document. Racket ships roughly twice a year on the current major line; SBCL and Guile release when they release, and both are stable enough that distribution packages are fine.

What this history means for a decision today. **Common Lisp is frozen by design** — the standard is 1994 and the ecosystem compensated with libraries and implementation extensions, so your portability budget is "SBCL plus a handful of portability libraries", not "any conforming implementation". **Scheme is a family, not a language**: pick an implementation (Guile for embedding and Guix, Chez for speed and Racket's core, Chicken for C compilation, MIT for teaching) and treat its library set as the platform. **Racket is the one with an engineering budget** behind the whole stack — package manager, docs, IDE, typed sister language — which is why it is the right default for a new project in this family. Check the current release of whichever you target before pinning; the version numbers above are a map, not a promise.

## Style and conventions

- **Indentation is the syntax.** Two spaces for a body, arguments aligned under the first argument when the form is a call whose first element is a known function. Editors do this with paredit; a diff that reindents a whole file is a review failure, not a style choice.
- **Names.** `kebab-case` in Scheme and Racket, `lisp-case` with `*earmuffs*` for special variables and `+plus+` for constants in Common Lisp. Predicates end in `?` (Racket) or `-p` (CL); mutators end in `!` (Racket) or are named `set-`/`n`-prefixed (CL).
- **One module, one purpose.** `provide` only what the module's name promises; `(provide (all-defined-out))` in a library is how internal helpers become accidental API.
- **Contracts or `:type` at every public boundary**, and nowhere else. A contract inside a loop is a performance decision disguised as documentation.
- **Comments carry three levels.** `;;;` for a file or section header, `;;` for a block explaining a non-obvious decision, `;` aligned to the right of a line for a single form. A comment that restates the code is noise; a comment naming the RFC, the tolerance, or the reason a loop is destructive earns its line.
- **One `#lang` line, first line, no exceptions.** A file without it is not a module, and the error (`no #%module-begin binding in the module's language`) appears far from the cause. In Common Lisp the equivalent discipline is `(in-package :my-system)` as the first form after the `defpackage` is loaded, so the reader interns symbols in the right package.
- **Do not reindent code you are not changing.** A diff that moves 200 lines because an editor disagreed about alignment hides the four lines that matter. Structural editing (paredit, parinfer, `raco fmt`) keeps the diff honest; a formatter run belongs in its own commit.
- **`set!`/`setf` is a design smell, not a sin.** Loops written with an accumulator and `for/fold` or `loop` state the result explicitly; a `set!` inside a `for` body usually wants to be one. Where mutation is genuinely the point — a cache, an atomically updated counter — say so in the docstring.

Naming and formatting are the easy part and the source of most review comments. The rule that settles arguments: match the surrounding module, and let the project's tool enforce it, so no review comment is ever about whitespace.

## Security

- **`read` with `*read-eval*` enabled in Common Lisp.** `#.(...)` is evaluated at read time, so parsing an untrusted config or network payload is arbitrary code execution. Bind `*read-eval*` to `nil` around every `read` of external data.
- **`eval` of data from a request, in any dialect.** There is no safe way to do this in-process; interpret the data with your own functions, or run untrusted code in `racket/sandbox`, which enforces memory and time limits.
- **Shell interpolation.** `(system "convert ...")` runs `/bin/sh` and any request value containing `;` or `$(...)` executes. Use `system*` with separate argument strings, or `subprocess` with an argument list.
- **`intern` on user-supplied strings in Common Lisp.** Interned symbols live for the life of the image and are never collected, so a few million distinct inputs is a memory-exhaustion denial of service. Keep them as strings.
- **Loading code from a directory you do not control.** ASDF loads an `.asd` from the current directory, `guile -l` and `load` take relative paths, and `~/.sbclrc` runs at startup — a hostile working directory or home file is code execution.
- **Secrets in `info.rkt`, or in `*features*`-guarded debug branches that ship with the package.** Keep credentials in the environment and read them at the edge.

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

Check versions per implementation, not per language: `racket --version`, `sbcl --version`, `guile --version`, and for Racket the package catalog's declared dependencies. A construct described here may be Racket-only, an SRFI an implementation happens to ship, or a Common Lisp extension SBCL provides and the standard does not. The reference manuals below are the authority, and the Racket release notes are the only place that lists what changed between the versions this file mentions. Everything here was checked against the documentation in late 2026.

- [Racket reference manual](https://docs.racket-lang.org/reference/)
- [Racket guide](https://docs.racket-lang.org/guide/)
- [raco: the Racket command-line tool](https://docs.racket-lang.org/raco/)
- [Racket language site and release announcements](https://racket-lang.org/)
- [Racket downloads and release notes](https://download.racket-lang.org/)
- [SBCL manual](https://www.sbcl.org/manual/)
- [GNU Guile reference manual](https://www.gnu.org/software/guile/manual/)
- [R7RS-small standard](https://small.r7rs.org/)
- [ASDF manual](https://asdf.common-lisp.dev/)
- [MIT/GNU Scheme documentation](https://www.gnu.org/software/mit-scheme/documentation/)
