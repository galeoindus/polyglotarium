# Lisp — A to Z (complete reference)

**एक नज़र में (हिंदी):** Lisp में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 40 |
| Operators and punctuation | 13 |
| Number / literal forms | 11 |
| Data types | 12 |
| Built-ins listed | 16 |
| Official reference | http://www.lispworks.com/documentation/HyperSpec/Front/index.htm |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Common Lisp has about **50 special operators**; everything else is a function or a macro. Names may contain hyphens and asterisks, which mark special variables.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `append` | Built-in function | Join lists | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `car` | Built-in function | First element of a list | #DCDCAA yellow / #61AFEF blue |
| `case` | Control keyword | Branch on a value | #C586C0 mauve / #C678DD purple |
| `cdr` | Built-in function | Rest of a list | #DCDCAA yellow / #61AFEF blue |
| `cond` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `cons` | Built-in function | Prepend an element | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `defclass` | Keyword | Define a class | #569CD6 blue / #C678DD purple |
| `defconstant` | Keyword | Define a constant | #569CD6 blue / #C678DD purple |
| `defmacro` | Keyword | Define a macro | #569CD6 blue / #C678DD purple |
| `defmethod` | Keyword | Define a method | #569CD6 blue / #C678DD purple |
| `defpackage` | Keyword | Define a package | #569CD6 blue / #C678DD purple |
| `defparameter` | Keyword | Define and set a variable | #569CD6 blue / #C678DD purple |
| `defstruct` | Keyword | Define a structure type | #569CD6 blue / #C678DD purple |
| `defun` | Keyword | Define a function | #569CD6 blue / #C678DD purple |
| `defvar` | Keyword | Define a variable if unbound | #569CD6 blue / #C678DD purple |
| `do` | Control keyword | General iteration | #C586C0 mauve / #C678DD purple |
| `dolist` | Control keyword | Iterate a list | #C586C0 mauve / #C678DD purple |
| `dotimes` | Control keyword | Repeat n times | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `error` | Built-in function | Signal an error | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `format` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |
| `function` | Keyword | Refer to a function object | #569CD6 blue / #C678DD purple |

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
| `let*` | Keyword | Sequential local bindings | #569CD6 blue / #C678DD purple |
| `list` | Built-in function | Build a list | #DCDCAA yellow / #61AFEF blue |
| `loop` | Control keyword | Iteration macro | #C586C0 mauve / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `mapcar` | Built-in function | Apply a function to each element | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | Empty list and false | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `&optional` | Keyword | Optional parameters | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `progn` | Keyword | Sequence of forms | #569CD6 blue / #C678DD purple |

### Q

| Word | Category | What it does | Colour |
|---|---|---|---|
| `quote` | Keyword | Return a form unevaluated | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `&rest` | Keyword | Remaining arguments | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `setf` | Keyword | Assign to a place | #569CD6 blue / #C678DD purple |
| `setq` | Keyword | Assign to a variable | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `t` | Literal / constant | True | #569CD6 blue / #D19A66 orange |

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
| `< > <=` | Operator | Numeric ordering | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical forms | #D4D4D4 grey / #56B6C2 cyan |
| `cons / car / cdr` | Operator | Build and take apart lists | #D4D4D4 grey / #56B6C2 cyan |
| `list / append` | Operator | Build and join lists | #D4D4D4 grey / #56B6C2 cyan |
| `setf / setq` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `quote '` | Operator | Do not evaluate | #D4D4D4 grey / #56B6C2 cyan |
| `function #'` | Operator | Refer to a function | #D4D4D4 grey / #56B6C2 cyan |
| `lambda` | Operator | Anonymous function | #D4D4D4 grey / #56B6C2 cyan |
| `` ,` | Operator | Backquote and comma for templates | #D4D4D4 grey / #56B6C2 cyan |
| `format` | Operator | Formatted output directive | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `#x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `#b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `#o755` | Octal | #569CD6 blue / #D19A66 orange |
| `3.14` | Single-float | #569CD6 blue / #D19A66 orange |
| `3.14d0` | Double-float | #569CD6 blue / #D19A66 orange |
| `1/3` | Ratio, exact fraction | #569CD6 blue / #D19A66 orange |
| `(complex 1 2)` | Complex number | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `#\A` | Character | #569CD6 blue / #D19A66 orange |
| `t / nil` | True and false | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `integer` | Arbitrary precision | #4EC9B0 teal / #E5C07B yellow |
| `ratio` | Exact fraction | #4EC9B0 teal / #E5C07B yellow |
| `float` | Single or double | #4EC9B0 teal / #E5C07B yellow |
| `complex` | Complex number | #4EC9B0 teal / #E5C07B yellow |
| `character` | A single character | #4EC9B0 teal / #E5C07B yellow |
| `string` | Vector of characters | #4EC9B0 teal / #E5C07B yellow |
| `symbol` | Name, possibly bound | #4EC9B0 teal / #E5C07B yellow |
| `cons` | A pair, the list cell | #4EC9B0 teal / #E5C07B yellow |
| `array / vector` | Indexed collection | #4EC9B0 teal / #E5C07B yellow |
| `hash-table` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `function` | Callable object | #4EC9B0 teal / #E5C07B yellow |
| `structure / class` | User-defined type | #4EC9B0 teal / #E5C07B yellow |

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

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `defclass / make-instance` | Built-in function | Define and create objects | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `error` | Built-in function | Signal an error | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `format` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `gethash` | Built-in function | Read a hash table | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |
| `list` | Built-in function | Build a list | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `make-hash-table` | Built-in function | Create a hash table | #DCDCAA yellow / #61AFEF blue |
| `mapcar` | Built-in function | Apply a function to each element | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print / princ` | Built-in function | Print a value | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `read` | Built-in function | Read a Lisp form | #DCDCAA yellow / #61AFEF blue |
| `reduce` | Built-in function | Fold a list | #DCDCAA yellow / #61AFEF blue |
| `remove-if` | Built-in function | Filter a list | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sort` | Built-in function | Sort a sequence | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.lisp`, `.lsp`, `.cl`, `.asd` system definitions |
| Encoding | UTF-8 in modern implementations |
| Comment | `;` line, `#\| \|#` block |
| Build | ASDF, Quicklisp |
| Entry point | Any top-level form; images are saved |

## Part 7 — What the machine actually runs

Implementations compile each function to native machine code as you define it, which is why Lisp feels interpreted but runs fast. Integers are arbitrary precision by default. Floats are IEEE-754, single or double. The image model means the running system *is* the program state — you can redefine a function while the program runs, and the change takes effect immediately.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `CL standard functions` | car, cdr, cons, list, append, mapcar, reduce |
| `CLOS` | defclass, defgeneric, defmethod, make-instance |
| `Condition system` | handler-case, handler-bind, restart-case |
| `format` | Directives for formatted output |
| `pathnames` | Pathname manipulation and file access |
| `streams` | Stream operations and with-open-file |
| `hash tables` | make-hash-table, gethash, maphash |
| `ASDF` | System definition and dependency management |
| `Quicklisp` | Library installation and loading |

## Reading tip

`#'` refers to a function, `'` quotes a form, and backquote `` ` `` with `,` builds templates. Asterisks around a name (`*gst*`) mark a special variable by convention.
