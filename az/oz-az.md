# Oz — A to Z (complete reference)

**एक नज़र में (हिंदी):** Oz में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 26 |
| Operators and punctuation | 9 |
| Number / literal forms | 8 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://mozart.github.io/mozart-v1/doc-1.4.0/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Oz unifies several paradigms around dataflow variables: a thread suspends until the variable it needs is bound.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `attr` | Keyword | Declare an attribute | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Pattern branch | #C586C0 mauve / #C678DD purple |
| `catch` | Control keyword | Handle an exception | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Define a class | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `declare` | Keyword | Introduce a statement | #569CD6 blue / #C678DD purple |
| `do` | Control keyword | Start the loop body | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `elseif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close a construct | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `finally` | Control keyword | Always-run block | #C586C0 mauve / #C678DD purple |
| `for` | Control keyword | Loop over a range | #C586C0 mauve / #C678DD purple |
| `fun` | Keyword | Define a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `in` | Keyword | Start the body | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `local` | Keyword | Declare local variables | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `meth` | Keyword | Define a method | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | Empty list | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `of` | Control keyword | Case branches | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `proc` | Keyword | Define a procedure | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `raise` | Control keyword | Raise an exception | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `skip` | Keyword | Do nothing | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `thread` | Keyword | Start a concurrent thread | #569CD6 blue / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `\u00ac= / \=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Bind a dataflow variable | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Cons onto a list | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Case alternative | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Type or field annotation | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Float | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `1.0e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `[1 2 3]` | List | #569CD6 blue / #D19A66 orange |
| `r(1:2)` | Record | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `integer` | Arbitrary-precision whole number | #4EC9B0 teal / #E5C07B yellow |
| `float` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `atom` | Symbolic constant | #4EC9B0 teal / #E5C07B yellow |
| `string` | List of characters | #4EC9B0 teal / #E5C07B yellow |
| `record` | Labelled tuple | #4EC9B0 teal / #E5C07B yellow |
| `list` | Linked list | #4EC9B0 teal / #E5C07B yellow |
| `tuple` | Fixed group | #4EC9B0 teal / #E5C07B yellow |
| `procedure / function` | Callable values | #4EC9B0 teal / #E5C07B yellow |
| `cell` | Mutable reference | #4EC9B0 teal / #E5C07B yellow |
| `port` | External I/O channel | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |
| `FoldL` | Built-in function | Fold from the left | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `IsDet` | Built-in function | Is the variable bound | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Length` | Built-in function | Length of a list | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Map` | Built-in function | Apply a function to each element | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Show` | Built-in function | Print a value | #DCDCAA yellow / #61AFEF blue |
| `System.showInfo` | Built-in function | Print information | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Wait` | Built-in function | Wait until a variable is bound | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.oz` |
| Encoding | UTF-8 |
| Comment | `%` |
| Tooling | Mozart Programming System 2, Ozmo |
| Model | Dataflow, constraint, concurrent |

## Part 7 — What the machine actually runs

Oz runs on the Mozart virtual machine, which implements dataflow variables and constraint stores rather than a simple stack. Integers are arbitrary precision. Concurrency is declarative: a thread blocks on an unbound variable instead of racing, which removes most of the bugs that locks exist to prevent.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Base library` | Integers, floats, strings, lists, records |
| `List module` | map, filter, foldL, sort, length |
| `Dictionary module` | Key-value store |
| `String module` | String manipulation |
| `Record module` | Field access and arity |
| `System module` | Show, print, gc, exit |
| `OS module` | File and process access |
| `Time module` | Delay and timing |
| `Thread module` | Concurrency control |
| `Space module` | Computation spaces and search |
| `FD / finite domain` | Constraint programming over integers |
| `Open distribution` | Distributed programming |
