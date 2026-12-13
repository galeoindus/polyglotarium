# Clojure — A to Z (complete reference)

**एक नज़र में (हिंदी):** Clojure में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 40 |
| Operators and punctuation | 14 |
| Number / literal forms | 15 |
| Data types | 12 |
| Built-ins listed | 16 |
| Official reference | https://clojure.org/reference/reader |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Clojure has very few special forms — about **20**. Everything else is a function or a macro from the core library.

---

## Part 1 — Keywords, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Branch on constant values | #C586C0 mauve / #C678DD purple |
| `catch` | Control keyword | Handle exception | #C586C0 mauve / #C678DD purple |
| `cond` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `def` | Keyword | Define a var | #569CD6 blue / #C678DD purple |
| `defmacro` | Built-in function | Define a macro | #DCDCAA yellow / #61AFEF blue |
| `defmethod` | Built-in function | Implementation per dispatch value | #DCDCAA yellow / #61AFEF blue |
| `defmulti` | Built-in function | Polymorphic dispatch | #DCDCAA yellow / #61AFEF blue |
| `defn` | Built-in function | Define a function | #DCDCAA yellow / #61AFEF blue |
| `defprotocol` | Built-in function | Define a protocol | #DCDCAA yellow / #61AFEF blue |
| `defrecord` | Built-in function | Define a record type | #DCDCAA yellow / #61AFEF blue |
| `deftype` | Built-in function | Define a low-level type | #DCDCAA yellow / #61AFEF blue |
| `do` | Control keyword | Group expressions | #C586C0 mauve / #C678DD purple |
| `doseq` | Built-in function | Iterate for side effects | #DCDCAA yellow / #61AFEF blue |
| `dotimes` | Built-in function | Repeat n times | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `finally` | Control keyword | Always-run block | #C586C0 mauve / #C678DD purple |
| `fn` | Keyword | Anonymous function | #569CD6 blue / #C678DD purple |
| `for` | Built-in function | Lazy sequence comprehension | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `if-let` | Control keyword | Conditional binding | #C586C0 mauve / #C678DD purple |
| `if-not` | Control keyword | Negated conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Import Java classes | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `let` | Keyword | Bind local values | #569CD6 blue / #C678DD purple |
| `letfn` | Built-in function | Mutually recursive functions | #DCDCAA yellow / #61AFEF blue |
| `loop` | Control keyword | Recursion point | #C586C0 mauve / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Transform a collection | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | Absent value | #569CD6 blue / #D19A66 orange |
| `ns` | Keyword | Declare the namespace | #569CD6 blue / #C678DD purple |

### Q

| Word | Category | What it does | Colour |
|---|---|---|---|
| `quote` | Keyword | Return the form as data | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `recur` | Control keyword | Tail-recurse to the loop | #C586C0 mauve / #C678DD purple |
| `reduce` | Built-in function | Fold a collection | #DCDCAA yellow / #61AFEF blue |
| `require` | Keyword | Load a namespace | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set!` | Operator | Mutate a mutable reference | #D4D4D4 grey / #56B6C2 cyan |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `throw` | Control keyword | Throw an exception | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `use` | Keyword | Require and refer all | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Refer to a var itself | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Body if true, else nil | #C586C0 mauve / #C678DD purple |
| `when-let` | Control keyword | Body if binding is truthy | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic, arbitrary precision integers | #D4D4D4 grey / #56B6C2 cyan |
| `= / not=` | Operator | Structural equality | #D4D4D4 grey / #56B6C2 cyan |
| `identical?` | Operator | Reference identity | #D4D4D4 grey / #56B6C2 cyan |
| `and / or` | Operator | Short-circuit macros | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Thread first | #D4D4D4 grey / #56B6C2 cyan |
| `->>` | Operator | Thread last | #D4D4D4 grey / #56B6C2 cyan |
| `..` | Operator | Java member chaining | #D4D4D4 grey / #56B6C2 cyan |
| `doto` | Operator | Call several methods on one object | #D4D4D4 grey / #56B6C2 cyan |
| `%` | Operator | First argument in an anonymous function | #D4D4D4 grey / #56B6C2 cyan |
| `%1 %2` | Operator | Positional arguments | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | Rest arguments | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Operator | Dereference an atom | #D4D4D4 grey / #56B6C2 cyan |
| `#'` | Operator | Var reference | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Type hint | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Long | #569CD6 blue / #D19A66 orange |
| `42N` | BigInt | #569CD6 blue / #D19A66 orange |
| `42M` | BigDecimal, use for money | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `2/3` | Ratio, exact fraction | #569CD6 blue / #D19A66 orange |
| `3.14` | Double | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `:keyword` | Interned keyword | #569CD6 blue / #D19A66 orange |
| `\a` | Character | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |
| `nil` | No value | #569CD6 blue / #D19A66 orange |
| `[1 2 3]` | Vector | #569CD6 blue / #D19A66 orange |
| `{:k 1}` | Map | #569CD6 blue / #D19A66 orange |
| `#{1 2}` | Set | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `long` | 64-bit integer, the default | #4EC9B0 teal / #E5C07B yellow |
| `bigint` | Arbitrary precision | #4EC9B0 teal / #E5C07B yellow |
| `double` | IEEE-754 | #4EC9B0 teal / #E5C07B yellow |
| `ratio` | Exact fraction | #4EC9B0 teal / #E5C07B yellow |
| `string` | Immutable text | #4EC9B0 teal / #E5C07B yellow |
| `keyword` | Fast interned constant | #4EC9B0 teal / #E5C07B yellow |
| `symbol` | Name, not resolved | #4EC9B0 teal / #E5C07B yellow |
| `vector` | Indexed persistent collection | #4EC9B0 teal / #E5C07B yellow |
| `list` | Linked sequence | #4EC9B0 teal / #E5C07B yellow |
| `map` | Persistent hash map | #4EC9B0 teal / #E5C07B yellow |
| `set` | Persistent set | #4EC9B0 teal / #E5C07B yellow |
| `atom` | Mutable reference | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `assoc` | Built-in function | Add or replace a map key | #DCDCAA yellow / #61AFEF blue |
| `atom / swap!` | Built-in function | Mutable state done safely | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `conj` | Built-in function | Add to a collection | #DCDCAA yellow / #61AFEF blue |
| `count` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `deref` | Built-in function | Read an atom | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |
| `first / rest` | Built-in function | Head and tail | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `get` | Built-in function | Look up a key | #DCDCAA yellow / #61AFEF blue |
| `group-by` | Built-in function | Partition by a function | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Transform a sequence | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `println` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `reduce` | Built-in function | Fold a sequence | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sort / sort-by` | Built-in function | Order a sequence | #DCDCAA yellow / #61AFEF blue |
| `str` | Built-in function | Concatenate into text | #DCDCAA yellow / #61AFEF blue |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `update` | Built-in function | Change a value by function | #DCDCAA yellow / #61AFEF blue |

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `->> / ->` | Built-in function | Thread a value through forms | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.clj`, `.cljs`, `.cljc`, `.edn` |
| Source encoding | UTF-8 |
| Comment | `;` to end of line, `#_` discards a form |
| Build | deps.edn, Leiningen |
| Entry point | `-main` function, or a REPL session |

## Part 7 — What the machine actually runs

Clojure compiles to **JVM bytecode** on the fly and runs on the JVM; ClojureScript compiles to JavaScript. Integers are 64-bit longs by default and silently overflow — `+` throws on overflow while `+'` promotes, and `*'` gives arbitrary precision. Persistent data structures are implemented as 32-way tries, which is why `assoc` on a large map is cheap.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `clojure.core` | Every core function: map, filter, reduce, assoc, conj |
| `clojure.string` | split, join, replace, trim, blank? |
| `clojure.set` | union, intersection, difference |
| `clojure.edn` | Read and write EDN data |
| `clojure.java.io` | File and stream interop |
| `clojure.walk` | Traverse and transform nested data |
| `clojure.zip` | Zipper navigation of trees |
| `clojure.pprint` | Pretty-print data |
| `clojure.test` | Unit testing |
| `clojure.spec` | Data and function specifications |
| `clojure.core.async` | Channels and go blocks |
| `clojure.core.reducers` | Parallel fold and map |
| `clojure.java.shell` | Run external commands |
| `clojure.data` | Diff two data structures |
| `clojure.reflect` | Java reflection |

## Reading tip

Parentheses, square brackets and braces each mean something different: a call, a binding vector, a map. Rainbow brackets are close to essential here.
