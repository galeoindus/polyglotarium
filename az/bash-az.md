# Bash — A to Z (complete reference)

**एक नज़र में (हिंदी):** Bash में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 31 |
| Operators and punctuation | 13 |
| Number / literal forms | 10 |
| Data types | 5 |
| Built-ins listed | 15 |
| Official reference | https://www.gnu.org/software/bash/manual/bash.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Keyword | #569CD6 blue / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Bash has about **25 reserved words**. Everything else is a builtin, a command or an external program.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `alias` | Built-in function | Shortcut for a command | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit a loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |
| `coproc` | Keyword | Run a command in the background | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `declare` | Built-in function | Declare with attributes | #DCDCAA yellow / #61AFEF blue |
| `do` | Control keyword | Start a loop body | #C586C0 mauve / #C678DD purple |
| `done` | Control keyword | Close a loop | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `elif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `esac` | Control keyword | Close a case | #C586C0 mauve / #C678DD purple |
| `eval` | Built-in function | Evaluate a string as code | #DCDCAA yellow / #61AFEF blue |
| `exit` | Control keyword | End the shell | #C586C0 mauve / #C678DD purple |
| `export` | Built-in function | Pass to child processes | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fi` | Control keyword | Close an if | #C586C0 mauve / #C678DD purple |
| `for` | Control keyword | Loop over a list | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Define a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `in` | Operator | List after for, case or select | #D4D4D4 grey / #56B6C2 cyan |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `local` | Built-in function | Variable local to a function | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `readonly` | Built-in function | Cannot be reassigned | #DCDCAA yellow / #61AFEF blue |
| `return` | Control keyword | Leave a function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `select` | Control keyword | Menu loop | #C586C0 mauve / #C678DD purple |
| `shift` | Built-in function | Drop the first positional parameter | #DCDCAA yellow / #61AFEF blue |
| `source` | Built-in function | Run a file in this shell | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | Body of a true branch | #C586C0 mauve / #C678DD purple |
| `time` | Keyword | Time a pipeline | #569CD6 blue / #C678DD purple |
| `trap` | Built-in function | Handle a signal | #DCDCAA yellow / #61AFEF blue |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unset` | Built-in function | Remove a variable | #DCDCAA yellow / #61AFEF blue |
| `until` | Control keyword | Loop until true | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Loop while true | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `= / ==` | Operator | String equality inside [[ ]] | #D4D4D4 grey / #56B6C2 cyan |
| `!= / < >` | Operator | String comparison | #D4D4D4 grey / #56B6C2 cyan |
| `-eq -ne -lt -gt` | Operator | Numeric comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Command chaining and negation | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Pipe output to the next command | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | Run in the background | #D4D4D4 grey / #56B6C2 cyan |
| `> >> <` | Operator | Redirect output and input | #D4D4D4 grey / #56B6C2 cyan |
| `2> 2>&1` | Operator | Redirect standard error | #D4D4D4 grey / #56B6C2 cyan |
| `$(( ))` | Operator | Arithmetic expansion | #D4D4D4 grey / #56B6C2 cyan |
| `$( ) / ``` | Operator | Command substitution | #D4D4D4 grey / #56B6C2 cyan |
| `${var:-x}` | Operator | Default if unset | #D4D4D4 grey / #56B6C2 cyan |
| `${var%x} / ${var#x}` | Operator | Trim suffix or prefix | #D4D4D4 grey / #56B6C2 cyan |
| `* ? [ ]` | Operator | Globbing and pattern tests | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, 64-bit signed | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal in arithmetic context | #569CD6 blue / #D19A66 orange |
| `0755` | Octal, used for file modes | #569CD6 blue / #D19A66 orange |
| `$((2**10))` | Arithmetic with exponent | #569CD6 blue / #D19A66 orange |
| `1.5` | Bash has no floats — use awk or bc | #569CD6 blue / #D19A66 orange |
| `"text"` | String; double quotes allow expansion | #569CD6 blue / #D19A66 orange |
| `'text'` | Literal string, no expansion | #569CD6 blue / #D19A66 orange |
| `$'text'` | String with escape interpretation | #569CD6 blue / #D19A66 orange |
| `\n \t \\` | Escapes, but echo needs -e | #569CD6 blue / #D19A66 orange |
| `true / false` | Commands that set the exit status | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `string` | The only real type | #4EC9B0 teal / #E5C07B yellow |
| `integer` | For arithmetic expansion only | #4EC9B0 teal / #E5C07B yellow |
| `array` | Indexed list, `declare -a` | #4EC9B0 teal / #E5C07B yellow |
| `associative array` | Hash map, `declare -A` | #4EC9B0 teal / #E5C07B yellow |
| `exit status` | 0 to 255, 0 is success | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `cd / pwd` | Built-in function | Change and show directory | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `declare` | Built-in function | Declare with attributes | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `echo / printf` | Built-in function | Write output | #DCDCAA yellow / #61AFEF blue |
| `eval` | Built-in function | Evaluate a string as code | #DCDCAA yellow / #61AFEF blue |
| `export` | Built-in function | Pass a variable to children | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `getopts` | Built-in function | Parse command-line options | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `local` | Built-in function | Variable scoped to a function | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `mapfile` | Built-in function | Read lines into an array | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `printf -v` | Built-in function | Store formatted output in a variable | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `read` | Built-in function | Read a line into variables | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set` | Built-in function | Change shell options | #DCDCAA yellow / #61AFEF blue |
| `shift` | Built-in function | Drop the first argument | #DCDCAA yellow / #61AFEF blue |
| `source` | Built-in function | Run a file in this shell | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `test / [[ ]]` | Built-in function | Evaluate a condition | #DCDCAA yellow / #61AFEF blue |
| `trap` | Built-in function | Handle a signal | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.sh`, `.bash`; no extension for executables |
| Shebang | `#!/usr/bin/env bash` |
| Encoding | Bytes; UTF-8 in practice, locale dependent |
| Comment | `#` |
| Strict mode | `set -euo pipefail` |
| Exit code | `$?` after every command |

## Part 7 — What the machine actually runs

Bash is an interpreter: it reads a script, expands words (variables, globs, substitutions), then runs each command as a process via `execve`. There is no compilation and no numeric type — arithmetic happens in a 64-bit signed integer context, and overflow wraps silently. Text is a byte string, so Indic text is fine as bytes but substring operations are byte-based, not character-based.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `builtins` | echo, printf, read, cd, pwd, export, declare, local |
| `test / [[ ]]` | String, numeric and file tests |
| `trap / signal` | Handle signals and cleanup |
| `getopts` | Parse short command-line options |
| `mapfile / readarray` | Read lines into an array |
| `source / eval` | Run code in the current shell |
| `exec` | Replace the shell process |
| `shift` | Drop positional parameters |
| `coreutils` | ls, cp, mv, rm, grep, sed, awk, find, sort, cut |
| `jq` | JSON processing, installed separately |
| `curl / wget` | HTTP requests |
| `tar / gzip` | Archives and compression |
| `cron / systemd` | Scheduling and service management |

## Reading tip

`$?`, `$1`, `${var}` and `$( )` are expansions, not keywords. `[[ ]]` is the modern test construct. Quoting is not a keyword but it is the most important thing in the language.
