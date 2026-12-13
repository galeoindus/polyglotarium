# Ruby — A to Z (complete reference)

**एक नज़र में (हिंदी):** Ruby में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 43 |
| Operators and punctuation | 13 |
| Number / literal forms | 14 |
| Data types | 10 |
| Built-ins listed | 14 |
| Official reference | https://docs.ruby-lang.org/en/master/keywords_rdoc.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Ruby has about **41 keywords**. Most control flow is a method call or a modifier, which is why Ruby code reads like English.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `alias` | Keyword | Second name for a method | #569CD6 blue / #C678DD purple |
| `and` | Operator | Low-precedence logical AND | #D4D4D4 grey / #56B6C2 cyan |
| `attr_accessor` | Built-in function | Generate reader and writer | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `BEGIN` | Keyword | Run before the program starts | #569CD6 blue / #C678DD purple |
| `begin` | Control keyword | Start a block with rescue or ensure | #C586C0 mauve / #C678DD purple |
| `break` | Control keyword | Exit a loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Multi-way branch with when | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Declare or reopen a class | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `def` | Keyword | Define a method | #569CD6 blue / #C678DD purple |
| `defined?` | Operator | True if the expression is defined | #D4D4D4 grey / #56B6C2 cyan |
| `do` | Control keyword | Start a block | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `elsif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `END` | Keyword | Run at program exit | #569CD6 blue / #C678DD purple |
| `end` | Control keyword | Close any block | #C586C0 mauve / #C678DD purple |
| `ensure` | Control keyword | Always-run cleanup | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `__FILE__` | Literal / constant | Path of the current file | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop over a collection | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `in` | Operator | Pattern binding since Ruby 3 | #D4D4D4 grey / #56B6C2 cyan |
| `include` | Built-in function | Mix a module into a class | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `__LINE__` | Literal / constant | Current line number | #569CD6 blue / #D19A66 orange |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `module` | Keyword | Declare a module | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `next` | Control keyword | Skip to the next iteration | #C586C0 mauve / #C678DD purple |
| `nil` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |
| `not` | Operator | Logical negation | #D4D4D4 grey / #56B6C2 cyan |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `or` | Operator | Low-precedence logical OR | #D4D4D4 grey / #56B6C2 cyan |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `redo` | Control keyword | Repeat the current iteration | #C586C0 mauve / #C678DD purple |
| `require` | Built-in function | Load a library | #DCDCAA yellow / #61AFEF blue |
| `rescue` | Control keyword | Handle an exception | #C586C0 mauve / #C678DD purple |
| `retry` | Control keyword | Retry the begin block | #C586C0 mauve / #C678DD purple |
| `return` | Control keyword | Leave the method | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `self` | Keyword | Current object | #569CD6 blue / #C678DD purple |
| `super` | Keyword | Call the parent implementation | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | Separator after a condition | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `undef` | Keyword | Remove a method | #569CD6 blue / #C678DD purple |
| `unless` | Control keyword | Conditional negation | #C586C0 mauve / #C678DD purple |
| `until` | Control keyword | Loop until true | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Case branch | #C586C0 mauve / #C678DD purple |
| `while` | Control keyword | Loop while true | #C586C0 mauve / #C678DD purple |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yield` | Control keyword | Call the block given to the method | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / % **` | Operator | Arithmetic; `/` on integers floors | #D4D4D4 grey / #56B6C2 cyan |
| `== !=` | Operator | Value equality | #D4D4D4 grey / #56B6C2 cyan |
| `equal?` | Operator | Object identity | #D4D4D4 grey / #56B6C2 cyan |
| `<=>` | Operator | Spaceship comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Low-precedence logical | #D4D4D4 grey / #56B6C2 cyan |
| `=~` | Operator | Regex match | #D4D4D4 grey / #56B6C2 cyan |
| `<<` | Operator | Append to a collection | #D4D4D4 grey / #56B6C2 cyan |
| `.. / ...` | Operator | Inclusive and exclusive ranges | #D4D4D4 grey / #56B6C2 cyan |
| `&.` | Operator | Safe navigation | #D4D4D4 grey / #56B6C2 cyan |
| `\|\|=` | Operator | Assign if nil or false | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Hash key-value pair | #D4D4D4 grey / #56B6C2 cyan |
| `::` | Operator | Constant or namespace lookup | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary literal | #569CD6 blue / #D19A66 orange |
| `0o755` | Octal literal | #569CD6 blue / #D19A66 orange |
| `0xFF` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `1_000_000` | Underscore separator | #569CD6 blue / #D19A66 orange |
| `3.14` | Float, IEEE-754 double | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `42r` | Rational number | #569CD6 blue / #D19A66 orange |
| `:symbol` | Symbol, interned string | #569CD6 blue / #D19A66 orange |
| `"text"` | Interpolated double-quoted string | #569CD6 blue / #D19A66 orange |
| `'text'` | Literal single-quoted string | #569CD6 blue / #D19A66 orange |
| `#{expr}` | Interpolation inside a string | #569CD6 blue / #D19A66 orange |
| `nil` | No value | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Integer` | Whole numbers, any size | #4EC9B0 teal / #E5C07B yellow |
| `Float` | IEEE-754 double | #4EC9B0 teal / #E5C07B yellow |
| `Rational / Complex` | Exact fractions and complex | #4EC9B0 teal / #E5C07B yellow |
| `String` | Mutable byte text with encoding | #4EC9B0 teal / #E5C07B yellow |
| `Symbol` | Interned identifier | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Ordered collection | #4EC9B0 teal / #E5C07B yellow |
| `Hash` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `Range` | Sequence between two values | #4EC9B0 teal / #E5C07B yellow |
| `Proc / Lambda` | Callable block | #4EC9B0 teal / #E5C07B yellow |
| `nil` | Absence | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `attr_accessor` | Built-in function | Generate reader and writer | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `each` | Built-in function | Iterate a collection | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `format` | Built-in function | Formatted string | #DCDCAA yellow / #61AFEF blue |
| `freeze` | Built-in function | Make an object immutable | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `gets` | Built-in function | Read a line from stdin | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Transform elements | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `p` | Built-in function | Print with inspection | #DCDCAA yellow / #61AFEF blue |
| `puts` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `reduce` | Built-in function | Fold a collection | #DCDCAA yellow / #61AFEF blue |
| `require` | Built-in function | Load a library | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `select` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |
| `sort_by` | Built-in function | Sort with a key | #DCDCAA yellow / #61AFEF blue |
| `sum` | Built-in function | Total of a collection | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `to_s / to_i` | Built-in function | Convert to text or integer | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.rb`, `Gemfile`, `Rakefile` |
| Source encoding | UTF-8 by default since Ruby 2.0 |
| Comment | `#`, and `=begin ... =end` for blocks |
| Entry point | Top-to-bottom execution of the file |
| Runtime | MRI, JRuby, TruffleRuby; YJIT in modern MRI |

## Part 7 — What the machine actually runs

Ruby compiles the source to **YARV bytecode** and runs it on a stack virtual machine; YJIT compiles hot paths to machine code. Integers are arbitrary precision, so they never overflow. Strings are mutable and carry an encoding — mixing encodings is a common source of errors when processing Indic text.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Kernel` | puts, gets, require, raise, Integer, Array |
| `Enumerable` | map, select, reduce, each_with_object, group_by |
| `String / Symbol` | Text and interned names |
| `Array / Hash / Set` | Collections with rich methods |
| `File / IO` | Read, write, iterate files |
| `FileUtils` | copy, move, mkdir_p, rm_rf |
| `Pathname` | Object-oriented paths |
| `json` | Parse and generate JSON |
| `yaml` | Parse and generate YAML |
| `csv` | Read and write CSV |
| `net/http` | HTTP client |
| `uri` | URL parsing and encoding |
| `date / time` | Dates, times and durations |
| `securerandom` | Random tokens and UUIDs |
| `digest` | SHA-256 and other hashes |
| `logger` | Application logging |
| `optparse` | Command-line option parsing |
| `tempfile` | Temporary files |
| `open3` | Run external commands and capture output |
| `benchmark` | Measure elapsed time |
| `thread / monitor` | Threads and synchronisation |
| `socket` | Raw network sockets |
| `erb` | Embedded Ruby templating |
| `set` | Set collection |

## Reading tip

Symbols (`:status`) and string interpolation (`#{}`) are the tokens that mark idiomatic Ruby. Method names ending in `?` or `!` are convention, not syntax.
