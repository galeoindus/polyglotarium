# Erlang — A to Z (complete reference)

**एक नज़र में (हिंदी):** Erlang में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 35 |
| Operators and punctuation | 14 |
| Number / literal forms | 10 |
| Data types | 10 |
| Built-ins listed | 15 |
| Official reference | https://www.erlang.org/doc/reference_manual/expressions.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Keyword | #569CD6 blue / #C678DD purple |
| Preprocessor / macro | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Erlang has about **27 reserved words**. Modules, functions and atoms are lowercase; variables are uppercase — a rule the compiler enforces.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `after` | Control keyword | Timeout or cleanup clause | #C586C0 mauve / #C678DD purple |
| `and` | Operator | Boolean AND | #D4D4D4 grey / #56B6C2 cyan |
| `andalso` | Operator | Short-circuit AND | #D4D4D4 grey / #56B6C2 cyan |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `band` | Operator | Bitwise AND | #D4D4D4 grey / #56B6C2 cyan |
| `begin` | Control keyword | Group expressions | #C586C0 mauve / #C678DD purple |
| `bnot` | Operator | Bitwise NOT | #D4D4D4 grey / #56B6C2 cyan |
| `bor` | Operator | Bitwise OR | #D4D4D4 grey / #56B6C2 cyan |
| `bsl` | Operator | Bit shift left | #D4D4D4 grey / #56B6C2 cyan |
| `bsr` | Operator | Bit shift right | #D4D4D4 grey / #56B6C2 cyan |
| `bxor` | Operator | Bitwise XOR | #D4D4D4 grey / #56B6C2 cyan |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Match on a value | #C586C0 mauve / #C678DD purple |
| `catch` | Control keyword | Catch an exception | #C586C0 mauve / #C678DD purple |
| `cond` | Control keyword | First true guard | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `define` | Preprocessor / macro | Define a macro constant | #C586C0 mauve / #C678DD purple |
| `div` | Operator | Integer division | #D4D4D4 grey / #56B6C2 cyan |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `end` | Control keyword | Close a block | #C586C0 mauve / #C678DD purple |
| `error` | Literal / constant | Failure atom | #569CD6 blue / #D19A66 orange |
| `export` | Preprocessor / macro | Expose functions | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `fun` | Keyword | Anonymous function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional with guards | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Binding in a comprehension | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `module` | Preprocessor / macro | Declare the module | #C586C0 mauve / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `not` | Operator | Boolean NOT | #D4D4D4 grey / #56B6C2 cyan |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `of` | Control keyword | Case clause separator | #C586C0 mauve / #C678DD purple |
| `ok` | Literal / constant | Success atom | #569CD6 blue / #D19A66 orange |
| `or` | Operator | Boolean OR | #D4D4D4 grey / #56B6C2 cyan |
| `orelse` | Operator | Short-circuit OR | #D4D4D4 grey / #56B6C2 cyan |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `receive` | Control keyword | Wait for a message | #C586C0 mauve / #C678DD purple |
| `record` | Preprocessor / macro | Define a record | #C586C0 mauve / #C678DD purple |
| `rem` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Operator | Guard clause | #D4D4D4 grey / #56B6C2 cyan |

### X

| Word | Category | What it does | Colour |
|---|---|---|---|
| `xor` | Operator | Exclusive OR | #D4D4D4 grey / #56B6C2 cyan |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic; `/` returns a float | #D4D4D4 grey / #56B6C2 cyan |
| `div / rem` | Operator | Integer division and remainder | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality, 1 == 1.0 is true | #D4D4D4 grey / #56B6C2 cyan |
| `=:= / =/=` | Operator | Exact equality and inequality | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Strict boolean operators | #D4D4D4 grey / #56B6C2 cyan |
| `andalso orelse` | Operator | Short-circuit operators | #D4D4D4 grey / #56B6C2 cyan |
| `++ / --` | Operator | List concatenation and difference | #D4D4D4 grey / #56B6C2 cyan |
| `++ (strings)` | Operator | Lists of characters concatenate | #D4D4D4 grey / #56B6C2 cyan |
| `!` | Operator | Send a message to a process | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Pattern match and bind | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Clause arrow | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | List cons separator | #D4D4D4 grey / #56B6C2 cyan |
| `<-` | Operator | Generator in a comprehension | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Type spec annotation | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `16#FF` | Hexadecimal with a base prefix | #569CD6 blue / #D19A66 orange |
| `2#1010` | Binary with a base prefix | #569CD6 blue / #D19A66 orange |
| `3.14` | Float, IEEE-754 double | #569CD6 blue / #D19A66 orange |
| `1.0e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `$A` | Character code point | #569CD6 blue / #D19A66 orange |
| `<<"text">>` | Binary string | #569CD6 blue / #D19A66 orange |
| `"text"` | String, a list of integers | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |
| `ok / error` | Atoms, the usual result tags | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `integer` | Arbitrary precision | #4EC9B0 teal / #E5C07B yellow |
| `float` | IEEE-754 double | #4EC9B0 teal / #E5C07B yellow |
| `atom` | Named constant | #4EC9B0 teal / #E5C07B yellow |
| `binary` | Byte sequence, << >> | #4EC9B0 teal / #E5C07B yellow |
| `list` | Linked list | #4EC9B0 teal / #E5C07B yellow |
| `tuple` | Fixed-size group, { } | #4EC9B0 teal / #E5C07B yellow |
| `map` | Key-value map, #{ } | #4EC9B0 teal / #E5C07B yellow |
| `pid` | Process identifier | #4EC9B0 teal / #E5C07B yellow |
| `reference` | Unique reference | #4EC9B0 teal / #E5C07B yellow |
| `fun` | Closure | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `binary_to_integer` | Built-in function | Binary to integer | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `element / setelement` | Built-in function | Read and write tuple positions | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `integer_to_list` | Built-in function | Integer to text | #DCDCAA yellow / #61AFEF blue |
| `io:format` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |
| `lists:filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |
| `lists:foldl` | Built-in function | Fold a list | #DCDCAA yellow / #61AFEF blue |
| `lists:map` | Built-in function | Transform a list | #DCDCAA yellow / #61AFEF blue |
| `lists:reverse` | Built-in function | Reverse a list | #DCDCAA yellow / #61AFEF blue |
| `lists:sum` | Built-in function | Total numbers | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `maps:get` | Built-in function | Read a map key | #DCDCAA yellow / #61AFEF blue |
| `maps:put` | Built-in function | Set a map key | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `self` | Built-in function | Current process id | #DCDCAA yellow / #61AFEF blue |
| `spawn` | Built-in function | Start a process | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `whereis` | Built-in function | Find a registered process | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.erl` source, `.hrl` headers, `.beam` compiled |
| Source encoding | UTF-8 by default since OTP 20 |
| Comment | `%` |
| Build | rebar3, erlc |
| Entry point | `-module(x). -export([main/0]).` |

## Part 7 — What the machine actually runs

`erlc` compiles to **BEAM bytecode**, executed by a virtual machine designed for millions of lightweight processes. Integers are arbitrary precision. Binaries (`<<"text">>`) are the efficient string type; a quoted `"text"` is actually a list of integers, which is why string performance differs so much between the two.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `kernel` | Processes, files, code loading, application control |
| `stdlib / lists` | map, filter, foldl, sort, seq, zip |
| `stdlib / maps` | get, put, merge, keys, values |
| `stdlib / dict` | Mutable-style dictionary |
| `stdlib / sets` | Set operations |
| `stdlib / string` | Legacy string functions |
| `stdlib / io` | Formatted input and output |
| `stdlib / file` | File operations |
| `stdlib / filename` | Path manipulation |
| `stdlib / timer` | sleep, send_after, apply_after |
| `stdlib / gen_server` | Generic server behaviour |
| `stdlib / supervisor` | Supervision trees |
| `stdlib / ets` | In-memory key-value tables |
| `stdlib / queue` | Double-ended queue |
| `stdlib / proplists` | Property lists |
| `crypto` | Hashes, HMAC, ciphers |
| `ssl` | TLS client and server |
| `inets / httpc` | HTTP client and server |
| `mnesia` | Distributed database |
| `observer` | GUI for system inspection |

## Reading tip

Atoms (`ok`, `error`) are a distinct token and usually colour like constants. `->` separates clauses, and full stops end function definitions — both are easy to miss when reading quickly.
