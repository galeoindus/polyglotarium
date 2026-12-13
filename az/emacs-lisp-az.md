# Emacs Lisp — A to Z (complete reference)

**एक नज़र में (हिंदी):** Emacs Lisp में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 26 |
| Operators and punctuation | 11 |
| Number / literal forms | 7 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://www.gnu.org/software/emacs/manual/html_node/elisp/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Emacs Lisp is the extension language of GNU Emacs: buffers, windows and keymaps are Lisp objects you can redefine while the editor runs.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `buffer-string` | Built-in function | Contents of a buffer | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `catch / throw` | Control keyword | Non-local exit | #C586C0 mauve / #C678DD purple |
| `cond` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `defalias` | Keyword | Create a command alias | #569CD6 blue / #C678DD purple |
| `defcustom` | Keyword | Define a user option | #569CD6 blue / #C678DD purple |
| `defgroup` | Keyword | Define a customisation group | #569CD6 blue / #C678DD purple |
| `defmacro` | Keyword | Define a macro | #569CD6 blue / #C678DD purple |
| `defsubst` | Keyword | Inline a function | #569CD6 blue / #C678DD purple |
| `defun` | Keyword | Define a function | #569CD6 blue / #C678DD purple |
| `defvar` | Keyword | Define a variable | #569CD6 blue / #C678DD purple |
| `dolist` | Control keyword | Iterate a list | #C586C0 mauve / #C678DD purple |
| `dotimes` | Control keyword | Repeat n times | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `insert` | Built-in function | Add text to the buffer | #DCDCAA yellow / #61AFEF blue |
| `interactive` | Keyword | Make a command callable by key | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lambda` | Keyword | Anonymous function | #569CD6 blue / #C678DD purple |
| `let` | Keyword | Bind local variables | #569CD6 blue / #C678DD purple |
| `let*` | Keyword | Sequential bindings | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `message` | Built-in function | Print in the echo area | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `save-excursion` | Keyword | Restore point and buffer | #569CD6 blue / #C678DD purple |
| `setq` | Keyword | Assign a variable | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unless` | Control keyword | Body if false | #C586C0 mauve / #C678DD purple |
| `unwind-protect` | Control keyword | Always-run cleanup | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Body if true | #C586C0 mauve / #C678DD purple |
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |
| `with-temp-buffer` | Keyword | Temporary working buffer | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic; `/` is integer division when both are ints | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Numeric equality | #D4D4D4 grey / #56B6C2 cyan |
| `equal` | Operator | Structural equality | #D4D4D4 grey / #56B6C2 cyan |
| `eq / eql` | Operator | Identity comparison | #D4D4D4 grey / #56B6C2 cyan |
| `< > <=` | Operator | Ordering | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical forms | #D4D4D4 grey / #56B6C2 cyan |
| `setq` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `quote '` | Operator | Suppress evaluation | #D4D4D4 grey / #56B6C2 cyan |
| `#'` | Operator | Function reference | #D4D4D4 grey / #56B6C2 cyan |
| `` ,` | Operator | Backquote template | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Operator | Comma-at splicing | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, 62-bit on 64-bit builds | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Float | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `?A` | Character literal | #569CD6 blue / #D19A66 orange |
| `t / nil` | True and false | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `integer` | Whole number, 62-bit fixnum then bignum | #4EC9B0 teal / #E5C07B yellow |
| `float` | Double-precision number | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text, mutable | #4EC9B0 teal / #E5C07B yellow |
| `symbol` | Named object, often a variable | #4EC9B0 teal / #E5C07B yellow |
| `cons` | Pair, the list cell | #4EC9B0 teal / #E5C07B yellow |
| `vector` | Indexed array | #4EC9B0 teal / #E5C07B yellow |
| `hash-table` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `buffer` | Editable text container | #4EC9B0 teal / #E5C07B yellow |
| `marker` | Position that moves with edits | #4EC9B0 teal / #E5C07B yellow |
| `window / frame` | Display structures | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `buffer-string` | Built-in function | Contents of the buffer | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `format` | Built-in function | Formatted string | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `insert` | Built-in function | Insert text at point | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Length of a sequence | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `message` | Built-in function | Print in the echo area | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `point / goto-char` | Built-in function | Read and move the cursor | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `read-string` | Built-in function | Parse a Lisp expression | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `string-match` | Built-in function | Regex search in a string | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.el`, compiled to `.elc` |
| Encoding | UTF-8 |
| Comment | `;` line, `#\| \|#` block |
| Entry point | Any form; evaluated in the running editor |
| Loading | `load-file`, `require`, `use-package` |

## Part 7 — What the machine actually runs

Emacs Lisp is compiled to **bytecode** (`.elc`) for a stack VM inside Emacs, and native compilation to machine code is available since Emacs 28. Integers are 62-bit fixnums that promote to bignums on overflow, so they never wrap silently. Buffer text is stored as UTF-8 internally, which is why Indic text works but `string-width` matters for alignment.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `subr` | Core primitives: car, cdr, cons, +, if, while |
| `cl-lib` | Common Lisp style helpers: cl-loop, cl-defun, cl-letf |
| `seq` | Sequence operations across lists, vectors and strings |
| `string / subr-x` | String manipulation and convenience macros |
| `buffer / window` | Buffer and window manipulation |
| `files` | Read, write and query files |
| `process` | Run subprocesses and filter output |
| `json` | JSON parsing and serialisation, built in since 27 |
| `url` | URL parsing and building |
| `text-property-search` | Work with text properties |
| `timer / time-date` | Timers and date arithmetic |
| `dired` | Directory editor and file management |
| `org` | Outline, agenda and literate programming |
| `use-package` | Declarative package configuration |
| `package / package-vc` | Package installation |
