# Racket

**एक नज़र में (हिंदी):** Scheme से बनी teaching भाषा — भाषाएँ बनाने की भाषा, बहुत अच्छी documentation के साथ।

| | |
|---|---|
| पहला रिलीज़ | 1995 — Matthias Felleisen, Robert Bruce Findler, Matthew Flatt and PLT |
| Paradigm | Functional, multi-paradigm, language-oriented (macros and #lang) |
| Typing | Dynamic by default; Typed Racket optional |
| File extension | `.rkt, .rktl` |

## 1. What it is

Racket is a Scheme descendant built for language creation: `#lang` chooses a dialect, and macros let you define new languages with their own syntax and semantics. Its teaching languages power the HtDP curriculum.

**Used for:** teaching programming and language design, research languages, scripting, web apps (Racket web server), DSLs.

## 2. Syntax at a glance

```racket
#lang racket

(define gst 0.18)

(define (total amounts)
  (* (apply + amounts) (+ 1 gst)))

(displayln (total '(1000 500)))
```

Everything is a parenthesised form. `#lang` at the top selects the dialect. `define` binds; `displayln` prints. Contracts can guard module boundaries.

## 3. Token colours

| Token | Example in Racket | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `define, lambda, let` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `; note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `struct` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `gst` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Best-in-class for teaching and building languages; excellent documentation and IDE.

**Weak at:** Small industry presence; parentheses and prefix syntax deter teams.

## 5. Use it when

- **Use it when:** you teach, build DSLs, or experiment with language design.
- **Avoid when:** mainstream product development.

## 6. Ecosystem

Tools: DrRacket, raco package manager, Typed Racket, Scribble docs.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
