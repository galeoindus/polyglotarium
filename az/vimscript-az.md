# Vimscript — A to Z (complete reference)

**एक नज़र में (हिंदी):** Vimscript में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 11 |
| Number / literal forms | 7 |
| Data types | 8 |
| Built-ins listed | 8 |
| Official reference | https://vimhelp.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |

Vimscript configures and extends Vim: mappings, autocommands, functions and plugins. Vim9 script modernises it with compilation and types.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abort` | Modifier / annotation | Abort the function on error | #569CD6 blue / #E06C75 red |
| `autocmd` | Keyword | Run a command on an event | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `call` | Keyword | Call a function and ignore the result | #569CD6 blue / #C678DD purple |
| `command` | Keyword | Define a user command | #569CD6 blue / #C678DD purple |
| `const` | Keyword | Immutable binding, Vim9 | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `def` | Keyword | Declare a compiled function, Vim9 | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `elseif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `enddef` | Control keyword | Close a def | #C586C0 mauve / #C678DD purple |
| `endfor` | Control keyword | Close a for loop | #C586C0 mauve / #C678DD purple |
| `endfunction` | Control keyword | Close a function | #C586C0 mauve / #C678DD purple |
| `endif` | Control keyword | Close an if | #C586C0 mauve / #C678DD purple |
| `endwhile` | Control keyword | Close a while loop | #C586C0 mauve / #C678DD purple |
| `execute` | Keyword | Run a string as commands | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `for` | Control keyword | Iterate a list | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `inoremap` | Keyword | Map a key in insert mode | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Assign a value | #569CD6 blue / #C678DD purple |
| `let &option` | Keyword | Set an option through let | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nnoremap` | Keyword | Map a key in normal mode | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `range` | Modifier / annotation | Function accepts a range | #569CD6 blue / #E06C75 red |
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set` | Keyword | Set an option | #569CD6 blue / #C678DD purple |
| `silent` | Modifier / annotation | Suppress messages | #569CD6 blue / #E06C75 red |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Mutable binding, Vim9 | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality, case sensitivity depends on ignorecase | #D4D4D4 grey / #56B6C2 cyan |
| `==# / ==?` | Operator | Explicit case-sensitive or insensitive | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `..` | Operator | String concatenation, Vim9 | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | String concatenation, legacy | #D4D4D4 grey / #56B6C2 cyan |
| `=~ / !~` | Operator | Regex match | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Method call chain | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Dictionary key or scope prefix | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Number, 64-bit | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Float, double | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `'text'` | String, single quotes, literal | #569CD6 blue / #D19A66 orange |
| `"text"` | String, double quotes, with escapes | #569CD6 blue / #D19A66 orange |
| `v:true / v:false` | Boolean values in legacy Vim | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Number` | 64-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `Float` | Double-precision number | #4EC9B0 teal / #E5C07B yellow |
| `String` | Text | #4EC9B0 teal / #E5C07B yellow |
| `List` | Ordered collection | #4EC9B0 teal / #E5C07B yellow |
| `Dictionary` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `Blob` | Binary data | #4EC9B0 teal / #E5C07B yellow |
| `Funcref` | Reference to a function | #4EC9B0 teal / #E5C07B yellow |
| `Channel / Job` | External process handle | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `echom` | Built-in function | Print a message and keep it in history | #DCDCAA yellow / #61AFEF blue |
| `expand` | Built-in function | Expand a filename or wildcard | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `getline` | Built-in function | Read a buffer line | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `len` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `matchstr` | Built-in function | Extract a regex match | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `printf` | Built-in function | Formatted string | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `setline` | Built-in function | Replace a buffer line | #DCDCAA yellow / #61AFEF blue |
| `substitute` | Built-in function | Replace text with a pattern | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.vim`, `.vimrc` |
| Encoding | UTF-8, set with `set encoding=utf-8` |
| Comment | `"` at line start |
| Tooling | Vim, Neovim, vim-plug, lazy.nvim |
| Alternative | Lua for Neovim plugins |

## Part 7 — What the machine actually runs

Vimscript is interpreted by Vim's own evaluator; Vim9 script compiles to bytecode for speed. Numbers are 64-bit signed integers and floats are doubles. Legacy Vimscript has notoriously loose typing — comparing a string to a number silently converts — which is exactly what Vim9's typed, compiled mode was introduced to fix.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Options` | set, setlocal, setglobal, let &option |
| `Mappings` | map, noremap, nnoremap, inoremap, vnoremap |
| `Autocommands` | autocmd with events such as BufWritePre |
| `Functions` | function/endfunction, def/enddef in Vim9 |
| `Buffers and windows` | bufnr, buflist, win_getid, win_execute |
| `Text manipulation` | getline, setline, append, deletebufline |
| `Registers` | getreg, setreg, @" and named registers |
| `Search` | search, searchpair, matchstr, substitute |
| `System` | system, systemlist, job_start |
| `Syntax` | syntax match, highlight, synstack |
| `User commands` | command! with attributes and completion |
| `Plugins` | runtimepath, packadd, plug#begin |
