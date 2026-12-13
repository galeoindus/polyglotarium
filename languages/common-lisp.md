# Common Lisp

**एक नज़र में (हिंदी):** Lisp का मानक रूप (ANSI 1994) — आज भी असली programs चलते हैं, macro power अद्वितीय।

| | |
|---|---|
| पहला रिलीज़ | 1984 (ANSI standard 1994) — ANSI X3J13 committee; lineage from Maclisp and Lisp 1.5 |
| Paradigm | Multi-paradigm: functional, procedural, object-oriented (CLOS), macro-based |
| Typing | Dynamic, strong; optional declarations for speed |
| File extension | `.lisp, .lsp, .cl, .asd` |

## 1. What it is

Common Lisp is the standardised, industrial Lisp: CLOS for objects, conditions for error handling, the loop macro for iteration, and a macro system that lets libraries extend the language. Implementations compile to native code.

**Used for:** symbolic AI, planning and scheduling systems, CAD and graphics (AutoCAD lineage), music composition, long-lived research systems.

## 2. Syntax at a glance

```common-lisp
(defparameter *gst* 0.18)

(defun total (amounts)
  (* (reduce #'+ amounts) (+ 1 *gst*)))

(format t "Total: ~,2f~%" (total '(1000 500)))
```

`defun`, `defparameter`, `let`, `loop`. Functions are compiled, not just interpreted. `~,2f` formats a float to two decimals.

## 3. Token colours

| Token | Example in Common Lisp | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `defun, defparameter, let` | #569CD6 blue / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `; note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `defclass` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `*gst*` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Extremely powerful macro system; incremental compilation; CLOS is still one of the best object systems.

**Weak at:** Small community; fragmented implementations; few modern libraries.

## 5. Use it when

- **Use it when:** you need metaprogramming, symbolic reasoning, or to maintain existing Lisp systems.
- **Avoid when:** web products or teams needing a large hiring pool.

## 6. Ecosystem

Implementations: SBCL, CCL, ECL, LispWorks; packages via Quicklisp.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
