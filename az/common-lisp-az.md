# Common Lisp — A to Z (complete reference)

**एक नज़र में (हिंदी):** Common Lisp में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 30 |
| Operators and punctuation | 9 |
| Number / literal forms | 8 |
| Data types | 10 |
| Built-ins listed | 9 |
| Official reference | http://www.lispworks.com/documentation/HyperSpec/Front/index.htm |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |

Common Lisp is the ANSI-standardised Lisp: CLOS for objects, conditions for errors, and macros that let libraries extend the language.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `block` | Keyword | Named exit point | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Branch on a value | #C586C0 mauve / #C678DD purple |
| `cond` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `declare` | Keyword | Compiler hints | #569CD6 blue / #C678DD purple |
| `defclass` | Keyword | Define a class | #569CD6 blue / #C678DD purple |
| `defconstant` | Keyword | Define a constant | #569CD6 blue / #C678DD purple |
| `defgeneric` | Keyword | Define a generic function | #569CD6 blue / #C678DD purple |
| `defmacro` | Keyword | Define a macro | #569CD6 blue / #C678DD purple |
| `defmethod` | Keyword | Define a method | #569CD6 blue / #C678DD purple |
| `defpackage` | Keyword | Define a package | #569CD6 blue / #C678DD purple |
| `defparameter` | Keyword | Define and set a variable | #569CD6 blue / #C678DD purple |
| `defstruct` | Keyword | Define a structure | #569CD6 blue / #C678DD purple |
| `defun` | Keyword | Define a function | #569CD6 blue / #C678DD purple |
| `defvar` | Keyword | Define a variable if unbound | #569CD6 blue / #C678DD purple |
| `do` | Control keyword | General iteration | #C586C0 mauve / #C678DD purple |
| `dolist` | Control keyword | Iterate a list | #C586C0 mauve / #C678DD purple |
| `dotimes` | Control keyword | Repeat n times | #C586C0 mauve / #C678DD purple |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `handler-case` | Keyword | Handle conditions | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |

### K

| Word | Category | What it does | Colour |
|---|---|---|---|
| `&key` | Keyword | Keyword parameters | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lambda` | Keyword | Anonymous function | #569CD6 blue / #C678DD purple |
| `let` | Keyword | Bind local variables | #569CD6 blue / #C678DD purple |
| `let*` | Keyword | Sequential bindings | #569CD6 blue / #C678DD purple |
| `loop` | Control keyword | Iteration macro | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `progn` | Keyword | Sequence of forms | #569CD6 blue / #C678DD purple |

### Q

| Word | Category | What it does | Colour |
|---|---|---|---|
| `quote` | Keyword | Return a form as data | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return-from` | Control keyword | Exit a named block | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `setf` | Keyword | Assign to a place | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unless` | Control keyword | Body if false | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Body if true | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic, arbitrary precision | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Numeric equality | #D4D4D4 grey / #56B6C2 cyan |
| `eq / eql / equal` | Operator | Identity, number and structural equality | #D4D4D4 grey / #56B6C2 cyan |
| `< > <=` | Operator | Ordering | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical forms | #D4D4D4 grey / #56B6C2 cyan |
| `setf / setq` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `quote / '` | Operator | Suppress evaluation | #D4D4D4 grey / #56B6C2 cyan |
| `#'` | Operator | Function reference | #D4D4D4 grey / #56B6C2 cyan |
| `` ,` | Operator | Template construction | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `#x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `#b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `3.14` | Single-float | #569CD6 blue / #D19A66 orange |
| `3.14d0` | Double-float | #569CD6 blue / #D19A66 orange |
| `1/3` | Ratio, exact fraction | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `t / nil` | True and false | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `integer` | Arbitrary precision | #4EC9B0 teal / #E5C07B yellow |
| `ratio` | Exact fraction | #4EC9B0 teal / #E5C07B yellow |
| `float` | Single or double | #4EC9B0 teal / #E5C07B yellow |
| `complex` | Complex number | #4EC9B0 teal / #E5C07B yellow |
| `character` | One character | #4EC9B0 teal / #E5C07B yellow |
| `string` | Vector of characters | #4EC9B0 teal / #E5C07B yellow |
| `cons` | Pair, the list cell | #4EC9B0 teal / #E5C07B yellow |
| `array` | Indexed collection | #4EC9B0 teal / #E5C07B yellow |
| `hash-table` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `class` | CLOS class | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `append` | Built-in function | Join lists | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `car / cdr` | Built-in function | First element and the rest | #DCDCAA yellow / #61AFEF blue |
| `cons` | Built-in function | Prepend an element | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `format` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `mapcar` | Built-in function | Apply a function to each element | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Print a value | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `reduce` | Built-in function | Fold a sequence | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sort` | Built-in function | Sort a sequence | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.lisp`, `.lsp`, `.cl`, `.asd` |
| Encoding | UTF-8 in modern implementations |
| Comment | `;`, `#\| \|#` blocks |
| Implementations | SBCL, CCL, ECL, LispWorks |
| Packages | Quicklisp, ASDF |

## Part 7 — What the machine actually runs

SBCL and CCL compile every function to native machine code as it is defined, then keep the whole system in a saved image. Integers are arbitrary precision by default; floats are IEEE-754. The image means the running process is the program state, so redefining a function takes effect immediately in production.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `CL standard` | ANSI standardised: no library needed for the basics |
| `CLOS` | Classes, generic functions, methods, MOP |
| `Condition system` | Signal, handler-bind, restart-case |
| `loop macro` | Iteration with for, collect, sum, maximize |
| `format` | Formatted output with directives |
| `pathnames` | Portable file path manipulation |
| `streams` | File, string and network streams |
| `hash tables` | make-hash-table, gethash, maphash |
| `arrays and strings` | Are, aRef, string operations |
| `bordeaux-threads` | Portable threads, from Quicklisp |
| `usocket` | Portable networking, from Quicklisp |
| `drakma / dexador` | HTTP client, from Quicklisp |
| `cl-json / jonathan` | JSON, from Quicklisp |
| `asdf` | System definition and build tool |
