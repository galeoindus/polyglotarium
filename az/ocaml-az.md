# OCaml — A to Z (complete reference)

**एक नज़र में (हिंदी):** OCaml में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 29 |
| Operators and punctuation | 14 |
| Number / literal forms | 11 |
| Data types | 11 |
| Built-ins listed | 9 |
| Official reference | https://ocaml.org/docs/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Literal / constant | #569CD6 blue / #D19A66 orange |

OCaml is a pragmatic functional language with an exceptionally strong module system (functors) and fast native compilation.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `begin` | Control keyword | Group expressions | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do` | Control keyword | Start the loop body | #C586C0 mauve / #C678DD purple |
| `done` | Control keyword | Close a loop | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close a construct | #C586C0 mauve / #C678DD purple |
| `exception` | Keyword | Declare an exception | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Counted loop | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Match-based function | #569CD6 blue / #C678DD purple |
| `functor` | Keyword | Module parameterised by another module | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `include` | Keyword | Include a module's contents | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Bind a value or function | #569CD6 blue / #C678DD purple |
| `let rec` | Keyword | Recursive binding | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Control keyword | Pattern match | #C586C0 mauve / #C678DD purple |
| `module` | Keyword | Define a module | #569CD6 blue / #C678DD purple |
| `module type` | Keyword | Define a module signature | #569CD6 blue / #C678DD purple |
| `mutable` | Modifier / annotation | Allow a record field to change | #569CD6 blue / #E06C75 red |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `None` | Literal / constant | Empty option | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `open` | Keyword | Bring module contents into scope | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `raise` | Control keyword | Raise an exception | #C586C0 mauve / #C678DD purple |
| `ref` | Type / class | Mutable cell | #4EC9B0 teal / #E5C07B yellow |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Some` | Literal / constant | Present option | #569CD6 blue / #D19A66 orange |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |
| `type` | Keyword | Define a type | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |
| `with` | Control keyword | Start the branches | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Integer arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `+. -. *. /.` | Operator | Float arithmetic, dot suffix | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Float exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Structural equality | #D4D4D4 grey / #56B6C2 cyan |
| `===` | Operator | Physical equality | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | Structural inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `\|>` | Operator | Pipe | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function type | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Cons onto a list | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Operator | List append | #D4D4D4 grey / #56B6C2 cyan |
| `<-` | Operator | Assignment to a mutable field | #D4D4D4 grey / #56B6C2 cyan |
| `;` | Operator | Sequence expressions | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 63-bit on 64-bit builds | #569CD6 blue / #D19A66 orange |
| `42L` | int64 | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0o755` | Octal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `3.14` | float, double | #569CD6 blue / #D19A66 orange |
| `3.14` | float is 64-bit | #569CD6 blue / #D19A66 orange |
| `1_000` | Underscore separator | #569CD6 blue / #D19A66 orange |
| `"text"` | String, immutable | #569CD6 blue / #D19A66 orange |
| `'A'` | char | #569CD6 blue / #D19A66 orange |
| `{a = 1}` | Record | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | 63-bit integer on a 64-bit build | #4EC9B0 teal / #E5C07B yellow |
| `int64 / int32` | Fixed-width integers | #4EC9B0 teal / #E5C07B yellow |
| `float` | 64-bit floating point | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `char` | One byte | #4EC9B0 teal / #E5C07B yellow |
| `string` | Immutable bytes | #4EC9B0 teal / #E5C07B yellow |
| `bytes` | Mutable bytes | #4EC9B0 teal / #E5C07B yellow |
| `list` | Immutable linked list | #4EC9B0 teal / #E5C07B yellow |
| `array` | Mutable fixed-size array | #4EC9B0 teal / #E5C07B yellow |
| `option / result` | Optional and fallible | #4EC9B0 teal / #E5C07B yellow |
| `record / variant` | Named fields and alternatives | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Array.length` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `failwith` | Built-in function | Raise an exception | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `int_of_string` | Built-in function | Text to integer | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `List.fold_left` | Built-in function | Fold a list | #DCDCAA yellow / #61AFEF blue |
| `List.map` | Built-in function | Transform a list | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print_endline` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |
| `print_string` | Built-in function | Print text | #DCDCAA yellow / #61AFEF blue |
| `Printf.printf` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `string_of_int` | Built-in function | Integer to text | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.ml`, `.mli` interface, `.mll` and `.mly` for lexers and parsers |
| Encoding | UTF-8 |
| Comment | `(* *)` nested |
| Build | dune, opam |
| Entry point | Top-level code, or `let () = ...` |

## Part 7 — What the machine actually runs

OCaml compiles to native machine code through its own back end (and to bytecode for scripts). Integers are 63-bit on a 64-bit build because one bit is reserved for the garbage collector tag — a real difference from C, and a silent wrap if you overflow. Floats are boxed or unboxed doubles; `+.` is the float addition operator.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Stdlib` | Lists, arrays, strings, hashes, buffers, printf |
| `List / Array / String` | Collection operations |
| `Map / Set / Hashtbl` | Ordered and hashed collections |
| `Printf / Format` | Formatted output |
| `Unix` | Files, processes, sockets, time |
| `Str` | Regular expressions |
| `Random` | Pseudo-random numbers |
| `Sys` | Arguments, environment, exit |
| `Filename` | Path manipulation |
| `Lazy / Seq` | Lazy values and sequences |
| `Thread / Mutex` | Threads with the systhreads library |
| `Domain` | Parallel domains, OCaml 5 |
| `Big_int / ZArith` | Arbitrary-precision integers |
| `Yojson / Ezjsonm` | JSON, from opam |
| `Lwt / Async / Eio` | Concurrency libraries, from opam |
