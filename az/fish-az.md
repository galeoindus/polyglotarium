# Fish — A to Z (complete reference)

**एक नज़र में (हिंदी):** Fish में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 26 |
| Operators and punctuation | 9 |
| Number / literal forms | 7 |
| Data types | 4 |
| Built-ins listed | 8 |
| Official reference | https://fishshell.com/docs/current/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Fish is a friendly interactive shell, deliberately not POSIX-compatible. Scripts written for bash will not run in it.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `and` | Operator | Run the next command if this succeeded | #D4D4D4 grey / #56B6C2 cyan |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `begin` | Control keyword | Start a block | #C586C0 mauve / #C678DD purple |
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |
| `builtin` | Keyword | Run a builtin explicitly | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `command` | Keyword | Run an external command, skip functions | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `emit` | Built-in function | Emit an event | #DCDCAA yellow / #61AFEF blue |
| `end` | Control keyword | Close a block | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `for` | Control keyword | Iterate a list | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Define a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `in` | Keyword | List to iterate | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `math` | Built-in function | Arithmetic evaluation | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `not` | Operator | Invert the exit status | #D4D4D4 grey / #56B6C2 cyan |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `or` | Operator | Run the next command if this failed | #D4D4D4 grey / #56B6C2 cyan |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set` | Keyword | Assign a variable | #569CD6 blue / #C678DD purple |
| `set -g` | Keyword | Global variable | #569CD6 blue / #C678DD purple |
| `set -l` | Keyword | Local variable | #569CD6 blue / #C678DD purple |
| `set -x` | Keyword | Export to child processes | #569CD6 blue / #C678DD purple |
| `status` | Built-in function | Query shell state | #DCDCAA yellow / #61AFEF blue |
| `string` | Built-in function | String manipulation | #DCDCAA yellow / #61AFEF blue |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `=` | Operator | Assignment in set | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | String equality in test | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `-gt -lt -ge -le` | Operator | Numeric comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\|` | Operator | Accepted for compatibility | #D4D4D4 grey / #56B6C2 cyan |
| `> >> <` | Operator | Redirection | #D4D4D4 grey / #56B6C2 cyan |
| `2> &>` | Operator | Error and combined redirection | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Pipe | #D4D4D4 grey / #56B6C2 cyan |
| `;` | Operator | Command separator | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, 64-bit | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | No floats — use math or string | #569CD6 blue / #D19A66 orange |
| `0.18` | Handled as text unless computed | #569CD6 blue / #D19A66 orange |
| `"text"` | String, variables expand | #569CD6 blue / #D19A66 orange |
| `'text'` | Literal string | #569CD6 blue / #D19A66 orange |
| `$var` | Variable expansion | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `string` | The only value type | #4EC9B0 teal / #E5C07B yellow |
| `list` | Variables can hold several values | #4EC9B0 teal / #E5C07B yellow |
| `integer` | Only inside math | #4EC9B0 teal / #E5C07B yellow |
| `status code` | 0 to 255 from the last command | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `contains` | Built-in function | Membership test | #DCDCAA yellow / #61AFEF blue |
| `count` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `echo` | Built-in function | Print text | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `math` | Built-in function | Evaluate an arithmetic expression | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `printf` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `read` | Built-in function | Read a line of input | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set` | Built-in function | Assign a variable | #DCDCAA yellow / #61AFEF blue |
| `string` | Built-in function | String manipulation commands | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.fish` |
| Encoding | UTF-8 |
| Comment | `#` |
| Config | `~/.config/fish/config.fish` |
| Compatibility | Not POSIX; bash scripts need `bash -c` |

## Part 7 — What the machine actually runs

Fish is an interpreter written in Rust and C++; it expands and runs each command as a process. There are no numeric types in the language itself — `math` does the arithmetic, and it uses doubles, so currency work should be done in a real language. Command substitution uses `( )`, not backticks.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `set / set -x` | Variables and exports |
| `string` | split, join, replace, match, sub, upper |
| `math` | Arithmetic evaluation with floating point |
| `status` | Query shell state and exit codes |
| `path` | Path manipulation: basename, dirname, extension |
| `test / [ ]` | Condition tests |
| `command / builtin` | Control which implementation runs |
| `functions` | Define, list and erase functions |
| `abbr` | Abbreviations |
| `bind` | Key bindings |
| `history` | Command history |
| `complete` | Command completions |
| `count / contains` | Utility predicates on lists |
| `read / printf` | Input and formatted output |
