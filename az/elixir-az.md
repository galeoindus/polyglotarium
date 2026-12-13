# Elixir — A to Z (complete reference)

**एक नज़र में (हिंदी):** Elixir में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 40 |
| Operators and punctuation | 14 |
| Number / literal forms | 15 |
| Data types | 12 |
| Built-ins listed | 16 |
| Official reference | https://hexdocs.pm/elixir/Kernel.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Elixir has about **20 reserved words**; most of what looks like syntax is actually a macro from `Kernel`.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `after` | Control keyword | Always-run block | #C586C0 mauve / #C678DD purple |
| `alias` | Keyword | Short name for a module | #569CD6 blue / #C678DD purple |
| `and` | Operator | Boolean AND | #D4D4D4 grey / #56B6C2 cyan |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Match on value | #C586C0 mauve / #C678DD purple |
| `catch` | Control keyword | Handle a throw | #C586C0 mauve / #C678DD purple |
| `cond` | Control keyword | First true condition | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `def` | Keyword | Define a public function | #569CD6 blue / #C678DD purple |
| `defdelegate` | Keyword | Delegate to another module | #569CD6 blue / #C678DD purple |
| `defexception` | Keyword | Define an exception | #569CD6 blue / #C678DD purple |
| `defguard` | Keyword | Define a guard | #569CD6 blue / #C678DD purple |
| `defimpl` | Keyword | Implement a protocol | #569CD6 blue / #C678DD purple |
| `defmacro` | Keyword | Define a macro | #569CD6 blue / #C678DD purple |
| `defmodule` | Keyword | Define a module | #569CD6 blue / #C678DD purple |
| `defp` | Keyword | Define a private function | #569CD6 blue / #C678DD purple |
| `defprotocol` | Keyword | Define a protocol | #569CD6 blue / #C678DD purple |
| `defstruct` | Keyword | Define a struct | #569CD6 blue / #C678DD purple |
| `do` | Control keyword | Start a block | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Fallback branch | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close a block | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `fn` | Keyword | Anonymous function | #569CD6 blue / #C678DD purple |
| `for` | Control keyword | Comprehension | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Import functions | #569CD6 blue / #C678DD purple |
| `in` | Operator | Membership | #D4D4D4 grey / #56B6C2 cyan |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |
| `not` | Operator | Boolean negation | #D4D4D4 grey / #56B6C2 cyan |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `or` | Operator | Boolean OR | #D4D4D4 grey / #56B6C2 cyan |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `raise` | Control keyword | Raise an exception | #C586C0 mauve / #C678DD purple |
| `receive` | Control keyword | Wait for a message | #C586C0 mauve / #C678DD purple |
| `require` | Keyword | Make a macro available | #569CD6 blue / #C678DD purple |
| `rescue` | Control keyword | Handle an exception | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `send` | Built-in function | Send a message to a process | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `throw` | Control keyword | Throw a value | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unless` | Control keyword | Negated conditional | #C586C0 mauve / #C678DD purple |
| `use` | Keyword | Inject a module's code | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Operator | Guard clause | #D4D4D4 grey / #56B6C2 cyan |
| `with` | Control keyword | Chain happy-path matches | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic; `/` always returns a float | #D4D4D4 grey / #56B6C2 cyan |
| `div / rem` | Operator | Integer division and remainder | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Value equality, 1 == 1.0 is true | #D4D4D4 grey / #56B6C2 cyan |
| `===` | Operator | Strict equality, type matters | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Strict boolean operators | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Boolean operators that require booleans | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | String concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `++ / --` | Operator | List concatenation and difference | #D4D4D4 grey / #56B6C2 cyan |
| `\|>` | Operator | Pipe into the next call | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Pattern match and bind | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Anonymous function clause | #D4D4D4 grey / #56B6C2 cyan |
| `<-` | Operator | Generator or filter in a comprehension | #D4D4D4 grey / #56B6C2 cyan |
| `\\` | Operator | Default argument | #D4D4D4 grey / #56B6C2 cyan |
| `..` | Operator | Range | #D4D4D4 grey / #56B6C2 cyan |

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
| `?A` | Character code point | #569CD6 blue / #D19A66 orange |
| `"text"` | UTF-8 binary string | #569CD6 blue / #D19A66 orange |
| `~s"text"` | Sigil string | #569CD6 blue / #D19A66 orange |
| `~r/regex/` | Regex sigil | #569CD6 blue / #D19A66 orange |
| `#{}` | Map or struct literal | #569CD6 blue / #D19A66 orange |
| `nil` | No value | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |
| `:atom` | Named constant | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `integer` | Arbitrary precision | #4EC9B0 teal / #E5C07B yellow |
| `float` | IEEE-754 double | #4EC9B0 teal / #E5C07B yellow |
| `atom` | Named constant | #4EC9B0 teal / #E5C07B yellow |
| `binary / string` | UTF-8 bytes | #4EC9B0 teal / #E5C07B yellow |
| `list` | Linked list | #4EC9B0 teal / #E5C07B yellow |
| `tuple` | Fixed-size group | #4EC9B0 teal / #E5C07B yellow |
| `map` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `struct` | Map with a fixed schema | #4EC9B0 teal / #E5C07B yellow |
| `keyword list` | Options list | #4EC9B0 teal / #E5C07B yellow |
| `PID` | Process identifier | #4EC9B0 teal / #E5C07B yellow |
| `function` | Closure | #4EC9B0 teal / #E5C07B yellow |
| `nil` | Absence | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Enum.filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |
| `Enum.group_by` | Built-in function | Partition by a function | #DCDCAA yellow / #61AFEF blue |
| `Enum.map` | Built-in function | Transform a collection | #DCDCAA yellow / #61AFEF blue |
| `Enum.reduce` | Built-in function | Fold a collection | #DCDCAA yellow / #61AFEF blue |
| `Enum.sort_by` | Built-in function | Sort by a key | #DCDCAA yellow / #61AFEF blue |
| `Enum.sum` | Built-in function | Total numbers | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `inspect` | Built-in function | Value to text | #DCDCAA yellow / #61AFEF blue |
| `IO.inspect` | Built-in function | Print a debug representation | #DCDCAA yellow / #61AFEF blue |
| `IO.puts` | Built-in function | Print a line | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |
| `List.first` | Built-in function | First element | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Map.get` | Built-in function | Read a key | #DCDCAA yellow / #61AFEF blue |
| `Map.put` | Built-in function | Set a key | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `send / receive` | Built-in function | Process messaging | #DCDCAA yellow / #61AFEF blue |
| `String.length` | Built-in function | Characters in a string | #DCDCAA yellow / #61AFEF blue |
| `String.to_integer` | Built-in function | Text to integer | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.ex`, `.exs` scripts, `.heex` templates |
| Source encoding | UTF-8 |
| Comment | `#`, `@moduledoc` and `@doc` for docs |
| Build | mix, hex packages |
| Entry point | `mix run`, or an OTP application |

## Part 7 — What the machine actually runs

Elixir compiles to **BEAM bytecode** and runs on the Erlang virtual machine, where every process has its own tiny heap and garbage collection. Integers are arbitrary precision, so no overflow. Strings are UTF-8 binaries, and `String.length/1` counts grapheme clusters — correct for Devanagari — while `byte_size/1` counts bytes.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Kernel` | Core operators, if, case, def, raise, send |
| `Enum` | map, filter, reduce, group_by, sort_by, chunk_every |
| `Stream` | Lazy composable enumeration |
| `Map / MapSet` | Key-value and unique collections |
| `List` | Keyword and list helpers, zip, flatten |
| `String` | UTF-8 aware split, trim, pad, replace |
| `Integer / Float` | Numeric parsing and formatting |
| `IO / File` | Console, files, directories, paths |
| `Path` | Path manipulation |
| `Process` | spawn, send, receive, monitor, link |
| `Agent / GenServer` | Stateful processes |
| `Supervisor` | Supervision trees |
| `Task` | Async work and Task.async_stream |
| `Registry` | Process registry |
| `Date / Time / DateTime` | Date and time with time zones |
| `Regex` | Regular expressions |
| `Logger` | Structured logging |
| `Application` | Application lifecycle and configuration |
| `JSON` | Built-in JSON encoding and decoding since 1.18 |
| `Mix` | Build tool, tasks and releases |

## Reading tip

`|>` is the pipe operator and the signature token of idiomatic Elixir. `@attr` module attributes and sigils (`~s`, `~r`) have their own colours.
