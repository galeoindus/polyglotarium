# Scheme

**एक नज़र में (हिंदी):** Lisp की सबसे छोटी और शुद्ध किस्म — SICP किताब से दुनिया भर में पढ़ाई जाती है।

| | |
|---|---|
| पहला रिलीज़ | 1975 — Gerald Jay Sussman and Guy L. Steele Jr. |
| Paradigm | Functional, minimal Lisp dialect, with continuations |
| Typing | Dynamic, strong |
| File extension | `.scm, .ss, .sls` |

## 1. What it is

Scheme is a minimalist Lisp: a tiny core, lexical scoping, proper tail calls and first-class continuations. Its clarity made it the teaching language of SICP and the base for many research languages.

**Used for:** teaching computer science, interpreter and compiler courses, research languages, scripting in Guile and Chicken.

## 2. Syntax at a glance

```scheme
(define gst 0.18)

(define (total amounts)
  (* (apply + amounts) (+ 1 gst)))

(display (total '(1000 500)))
(newline)
```

Prefix notation, `define` for values and functions, `lambda` for anonymous ones. Tail calls are guaranteed, so recursion replaces loops.

## 3. Token colours

| Token | Example in Scheme | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `define, lambda, let` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `; note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `define-record-type` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `gst` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** The cleanest teaching language; minimal and uniform.

**Weak at:** Fragmented implementations; small industry use; few libraries.

## 5. Use it when

- **Use it when:** you teach fundamentals or study interpreters.
- **Avoid when:** product development.

## 6. Ecosystem

Tools: Guile, Chez, Racket, Chicken, MIT/GNU Scheme.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
