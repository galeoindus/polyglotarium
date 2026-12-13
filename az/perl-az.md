# Perl — A to Z (complete reference)

**एक नज़र में (हिंदी):** Perl में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 39 |
| Operators and punctuation | 14 |
| Number / literal forms | 14 |
| Data types | 6 |
| Built-ins listed | 15 |
| Official reference | https://perldoc.perl.org/perlfunc |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Perl has about **30 keywords** and a large set of named operators. Sigils (`$`, `@`, `%`) tell you the data type at a glance.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `and` | Operator | Low-precedence AND | #D4D4D4 grey / #56B6C2 cyan |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `cmp` | Operator | String comparison | #D4D4D4 grey / #56B6C2 cyan |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do` | Control keyword | Block or file inclusion | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `elsif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `eq` | Operator | String equality | #D4D4D4 grey / #56B6C2 cyan |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `for` | Control keyword | C-style loop | #C586C0 mauve / #C678DD purple |
| `foreach` | Control keyword | Iterate a list | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `goto` | Control keyword | Jump to a label | #C586C0 mauve / #C678DD purple |
| `gt` | Operator | String greater than | #D4D4D4 grey / #56B6C2 cyan |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `last` | Control keyword | Break out of the loop | #C586C0 mauve / #C678DD purple |
| `local` | Keyword | Temporarily localise a global | #569CD6 blue / #C678DD purple |
| `lt` | Operator | String less than | #D4D4D4 grey / #56B6C2 cyan |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `m` | Operator | Regex match | #D4D4D4 grey / #56B6C2 cyan |
| `my` | Keyword | Declare a lexical variable | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ne` | Operator | String inequality | #D4D4D4 grey / #56B6C2 cyan |
| `next` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |
| `not` | Operator | Low-precedence negation | #D4D4D4 grey / #56B6C2 cyan |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `or` | Operator | Low-precedence OR | #D4D4D4 grey / #56B6C2 cyan |
| `our` | Keyword | Declare a package variable | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `package` | Keyword | Declare a namespace | #569CD6 blue / #C678DD purple |
| `print` | Built-in function | Write to a filehandle | #DCDCAA yellow / #61AFEF blue |

### Q

| Word | Category | What it does | Colour |
|---|---|---|---|
| `q` | Operator | Literal string | #D4D4D4 grey / #56B6C2 cyan |
| `qq` | Operator | Interpolated string | #D4D4D4 grey / #56B6C2 cyan |
| `qw` | Operator | List of words | #D4D4D4 grey / #56B6C2 cyan |
| `qx` | Operator | Run a command | #D4D4D4 grey / #56B6C2 cyan |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `redo` | Control keyword | Repeat the iteration | #C586C0 mauve / #C678DD purple |
| `return` | Control keyword | Leave the subroutine | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `s` | Operator | Substitution | #D4D4D4 grey / #56B6C2 cyan |
| `say` | Built-in function | Print with a newline | #DCDCAA yellow / #61AFEF blue |
| `sub` | Keyword | Define a subroutine | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `tr` | Operator | Transliteration | #D4D4D4 grey / #56B6C2 cyan |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `undef` | Literal / constant | Undefined value | #569CD6 blue / #D19A66 orange |
| `unless` | Control keyword | Negated conditional | #C586C0 mauve / #C678DD purple |
| `until` | Control keyword | Loop until true | #C586C0 mauve / #C678DD purple |
| `use` | Keyword | Load a module or pragma | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Loop while true | #C586C0 mauve / #C678DD purple |

### X

| Word | Category | What it does | Colour |
|---|---|---|---|
| `xor` | Operator | Exclusive OR | #D4D4D4 grey / #56B6C2 cyan |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / % **` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Numeric equality | #D4D4D4 grey / #56B6C2 cyan |
| `eq` | Operator | String equality | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | String concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `=~` | Operator | Bind a regex or substitution | #D4D4D4 grey / #56B6C2 cyan |
| `!~` | Operator | Negated regex match | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Low-precedence logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Fat comma, a quoted comma | #D4D4D4 grey / #56B6C2 cyan |
| `.. / ...` | Operator | Range and flip-flop | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Method or dereference call | #D4D4D4 grey / #56B6C2 cyan |
| `\` | Operator | Take a reference | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary literal | #569CD6 blue / #D19A66 orange |
| `0755` | Octal, leading zero | #569CD6 blue / #D19A66 orange |
| `0xFF` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Float, IEEE-754 double | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `1_000_000` | Underscore separator | #569CD6 blue / #D19A66 orange |
| `"text"` | Interpolated string | #569CD6 blue / #D19A66 orange |
| `'text'` | Literal string | #569CD6 blue / #D19A66 orange |
| `q{text}` | Quoted string, any delimiter | #569CD6 blue / #D19A66 orange |
| `qq{$x}` | Interpolated string | #569CD6 blue / #D19A66 orange |
| `/regex/` | Regex literal | #569CD6 blue / #D19A66 orange |
| `s/a/b/g` | Substitution | #569CD6 blue / #D19A66 orange |
| `undef` | Undefined value | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `scalar ($)` | A single value | #4EC9B0 teal / #E5C07B yellow |
| `array (@)` | Ordered list | #4EC9B0 teal / #E5C07B yellow |
| `hash (%)` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `reference (\)` | Pointer to a data structure | #4EC9B0 teal / #E5C07B yellow |
| `glob (*)` | Symbol table entry | #4EC9B0 teal / #E5C07B yellow |
| `subroutine (&)` | Callable code | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `chomp` | Built-in function | Remove a trailing newline | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `die` | Built-in function | Abort with an error | #DCDCAA yellow / #61AFEF blue |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `join` | Built-in function | Join a list into text | #DCDCAA yellow / #61AFEF blue |

### K

| Word | Category | What it does | Colour |
|---|---|---|---|
| `keys / values` | Built-in function | Hash keys and values | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map / grep` | Built-in function | Transform and filter | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `open` | Built-in function | Open a file handle | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Write to output | #DCDCAA yellow / #61AFEF blue |
| `push / pop` | Built-in function | Add and remove at the end | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `say` | Built-in function | Print with a newline | #DCDCAA yellow / #61AFEF blue |
| `scalar` | Built-in function | Force scalar context | #DCDCAA yellow / #61AFEF blue |
| `shift / unshift` | Built-in function | Add and remove at the front | #DCDCAA yellow / #61AFEF blue |
| `sort` | Built-in function | Sort a list | #DCDCAA yellow / #61AFEF blue |
| `split` | Built-in function | Split text into a list | #DCDCAA yellow / #61AFEF blue |
| `sprintf` | Built-in function | Formatted string | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.pl`, `.pm` modules, `.t` tests |
| Source encoding | `use utf8;` for UTF-8 source |
| Comment | `#`, and POD blocks |
| Entry point | Top-to-bottom execution |
| Packages | CPAN, cpanm |

## Part 7 — What the machine actually runs

Perl compiles the source to an **opcode tree** and walks it, so it is interpreted rather than machine-compiled. Numbers are stored as IV (integer), NV (float) or PV (string) and convert silently between them — which is convenient and the source of subtle bugs. Integers are 64-bit and overflow silently; `use bigint` switches to arbitrary precision.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `strict / warnings` | Compiler safety checks, always use both |
| `Carp` | croak and confess for better errors |
| `Data::Dumper` | Serialise data for debugging |
| `File::Path / File::Basename` | Create directories, split paths |
| `File::Temp` | Temporary files and directories |
| `Getopt::Long` | Command-line option parsing |
| `List::Util` | sum, min, max, first, any, all |
| `Scalar::Util` | blessed, looks_like_number, weaken |
| `JSON::PP` | JSON encode and decode, core module |
| `Time::HiRes` | High-resolution time and sleep |
| `POSIX` | Standard C library functions |
| `Encode` | Character encoding conversion |
| `Digest::SHA` | SHA hashes |
| `MIME::Base64` | Base64 encoding |
| `IO::Handle` | Object interface to file handles |
| `Text::CSV` | CSV parsing, from CPAN |
| `DBI` | Database access, from CPAN |

## Reading tip

`$_` is the implicit topic variable and `=~` applies a regex — the two tokens that make Perl terse. `$`, `@` and `%` sigils colour as part of the variable.
