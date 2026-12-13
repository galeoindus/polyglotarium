# Lisp

**एक नज़र में (हिंदी):** 1958 की भाषा, आज भी ज़िंदा — कोड ही डेटा है, इसलिए भाषा खुद को बदल सकती है। Emacs और AI शोध की जड़।

| | |
|---|---|
| पहला रिलीज़ | 1958 — John McCarthy, MIT |
| Paradigm | Functional, symbolic, homoiconic (code as data), macro-extensible |
| Typing | Dynamic, strong |
| Memory | Garbage collected — Lisp invented GC |
| File extension | `.lisp, .lsp, .cl, .el, .scm, .rkt` |
| Current version | Common Lisp (ANSI 1994), Scheme (R7RS), Racket 8.x, Emacs Lisp 29+ |
| TIOBE, Dec 2026 | 34 (0.36%) |

## 1. What it is and where it is used

Lisp is the second-oldest high-level language still in use, built on symbolic lists and the idea that code and data share one representation. That gives macros — programs that write programs — and made it the research language for AI, compilers and symbolic mathematics.

**Used for:** Emacs configuration and packages (Emacs Lisp), symbolic AI and research, DSLs, compiler and language work, Racket teaching, some fintech and CAD systems.

## 2. Syntax foundations

```lisp
(defparameter *gst* 0.18)

(defstruct order id amount status)

(defun total (orders)
  (when (null orders) (error "no orders"))
  (let ((live (remove-if (lambda (o) (string= (order-status o) "cancelled")) orders)))
    (* (reduce #'+ live :key #'order-amount) (+ 1 *gst*))))

(format t "Total: ~,2f~%" 
        (total (list (make-order :id "A1" :amount 1000 :status "paid")
                     (make-order :id "A2" :amount 500  :status "cancelled"))))
```

Every form is a list: `(function arg1 arg2)`. Prefix notation throughout. `defun` defines a function, `let` binds locals, `quote`/`'` stops evaluation. Macros transform code before it runs.

## 3. Syntax highlighting — this language's tokens

How Lisp source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Lisp | Colour |
|---|---|---|
| Keyword | `defun, defparameter, let, lambda` | #569CD6 blue / #C678DD purple |
| Control keyword | `if, when, cond, return` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `; note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `defstruct` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `*gst*` | #9CDCFE light blue / #E06C75 red |
| Operator | `#'+` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Parentheses dominate; rainbow brackets are almost essential. Special forms and macros get keyword colour, and the `#'` function-quote is a distinctive operator token.

## 4. Strengths

- Macros let you extend the language itself.
- Homoiconic structure makes metaprogramming natural.
- Interactive development against a live image.
- Elegant for symbolic and rule-based problems.
- Ideas from Lisp — GC, REPL, conditionals, closures — are now everywhere.

## 5. Weaknesses and traps

- Very small industry market outside Emacs and a few niches.
- Parenthesis-heavy syntax is hard for newcomers.
- Fragmented dialects (Common Lisp, Scheme, Racket, Clojure).
- Fewer modern libraries and frameworks.
- Tooling is idiosyncratic.

## 6. Common mistakes

- Using `setq` on undeclared variables and creating globals.
- Deep recursion without tail calls (Common Lisp does not guarantee TCO).
- Overusing macros for what a function does fine.
- Confusing `eq`, `eql`, `equal` and `equalp`.
- Mutating quoted literal data.

## 7. Best practices in 2026

- Develop against a live REPL and reload definitions rather than restarting.
- Keep macros small and expand them (`macroexpand`) to check output.
- Use ASDF/Quicklisp (CL) or Racket's package system for structure.
- Write documentation strings on every public function.
- Prefer pure functions and immutable data where practical.
- Test with FiveAM or RackUnit.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Implementations | SBCL, CCL, ECL, Racket, Guile, Emacs Lisp |
| Packages | Quicklisp, ASDF, Racket pkg |
| Editors | Emacs + SLIME/SLY, VS Code + Alive |
| Testing | FiveAM, RackUnit |
| Web | Hunchentoot, Caveman2 (CL), Racket web-server |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Lisp idiom: list forms, recursion and macro-based abstraction | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you extend Emacs, write DSLs or symbolic tools, teach programming theory, or need macro-level control.
- **Avoid when:** mainstream product development, mobile apps, or teams needing a large hiring pool.
- **Compared with:** the ancestor of Clojure, Scheme and Racket; more powerful than most languages at metaprogramming; far smaller ecosystem than any mainstream choice.
