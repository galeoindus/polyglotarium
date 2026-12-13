# Zsh — A to Z (complete reference)

**एक नज़र में (हिंदी):** Zsh में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 28 |
| Operators and punctuation | 12 |
| Number / literal forms | 7 |
| Data types | 5 |
| Built-ins listed | 8 |
| Official reference | https://zsh.sourceforge.io/Doc/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Control keyword | #C586C0 mauve / #C678DD purple |
| Keyword | #569CD6 blue / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Zsh is a POSIX-compatible shell with better globbing, spelling correction, themes and plugins. It is macOS's default shell since 2019.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `autoload` | Built-in function | Load a function on first use | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do` | Control keyword | Start the loop body | #C586C0 mauve / #C678DD purple |
| `done` | Control keyword | Close a loop | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `elif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `esac` | Control keyword | Close a case | #C586C0 mauve / #C678DD purple |
| `exit` | Control keyword | End the shell | #C586C0 mauve / #C678DD purple |
| `export` | Built-in function | Pass to child processes | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fi` | Control keyword | Close an if | #C586C0 mauve / #C678DD purple |
| `for` | Control keyword | Loop over a list | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `in` | Keyword | List to iterate or match | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `local` | Built-in function | Local variable in a function | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `repeat` | Control keyword | Repeat n times | #C586C0 mauve / #C678DD purple |
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `select` | Control keyword | Menu loop | #C586C0 mauve / #C678DD purple |
| `setopt` | Built-in function | Enable a shell option | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `time` | Keyword | Time a pipeline | #569CD6 blue / #C678DD purple |
| `typeset` | Built-in function | Declare a variable with attributes | #DCDCAA yellow / #61AFEF blue |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unsetopt` | Built-in function | Disable a shell option | #DCDCAA yellow / #61AFEF blue |
| `until` | Control keyword | Loop until true | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

### Z

| Word | Category | What it does | Colour |
|---|---|---|---|
| `zstyle` | Built-in function | Configure completion behaviour | #DCDCAA yellow / #61AFEF blue |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | String equality inside [[ ]] | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `-eq -ne -lt -gt` | Operator | Numeric comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `$(( ))` | Operator | Arithmetic expansion | #D4D4D4 grey / #56B6C2 cyan |
| `$( )` | Operator | Command substitution | #D4D4D4 grey / #56B6C2 cyan |
| `${var:-x}` | Operator | Default if unset | #D4D4D4 grey / #56B6C2 cyan |
| `${var%x} / ${var#x}` | Operator | Trim suffix or prefix | #D4D4D4 grey / #56B6C2 cyan |
| `*(.)` | Operator | Glob qualifier: regular files only | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Negate a glob pattern | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Pipe | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, 64-bit signed | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal in arithmetic | #569CD6 blue / #D19A66 orange |
| `0755` | Octal, file modes | #569CD6 blue / #D19A66 orange |
| `$((2**10))` | Arithmetic with power | #569CD6 blue / #D19A66 orange |
| `1.5` | No floats — use zsh/mathfunc or awk | #569CD6 blue / #D19A66 orange |
| `"text"` | String, expands variables | #569CD6 blue / #D19A66 orange |
| `'text'` | Literal string | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `string` | The only real type | #4EC9B0 teal / #E5C07B yellow |
| `integer` | Only in arithmetic expansion | #4EC9B0 teal / #E5C07B yellow |
| `array` | 1-indexed list of strings | #4EC9B0 teal / #E5C07B yellow |
| `associative array` | Key-value map with typeset -A | #4EC9B0 teal / #E5C07B yellow |
| `glob pattern` | Pattern matched against paths | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `autoload` | Built-in function | Load a function on first use | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `emulate` | Built-in function | Run with another shell's behaviour | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Write output | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `read` | Built-in function | Read a line into a variable | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `setopt` | Built-in function | Enable a shell option | #DCDCAA yellow / #61AFEF blue |
| `source` | Built-in function | Run a file in this shell | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `typeset` | Built-in function | Declare a variable with attributes | #DCDCAA yellow / #61AFEF blue |

### Z

| Word | Category | What it does | Colour |
|---|---|---|---|
| `zstyle` | Built-in function | Configure completion behaviour | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.zsh`, `.zshrc`, `.zsh-theme` |
| Encoding | UTF-8 |
| Comment | `#` |
| Config | `~/.zshrc`, `~/.zprofile` |
| Plugins | oh-my-zsh, zinit, zsh-syntax-highlighting |

## Part 7 — What the machine actually runs

Zsh is an interpreter written in C: it expands each command (parameters, globs, substitutions) and runs it as a process. Arithmetic happens in 64-bit signed integers and wraps silently; there are no floats in the language itself. Arrays are 1-indexed, unlike bash — a difference that breaks scripts ported between the two.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Builtins` | print, read, typeset, local, setopt, autoload |
| `Globbing` | Extended patterns with qualifiers and negation |
| `Parameter expansion` | ${var:-default}, ${var%pattern}, ${(U)var} |
| `Arrays` | 1-indexed arrays with subscripts and slices |
| `Prompt` | PROMPT, RPROMPT, promptsubst |
| `Completion` | compdef, compadd, zstyle |
| `Zle` | Line editor widgets and keymaps |
| `Modules` | zsh/mathfunc, zsh/datetime, zsh/stat, zsh/zutil |
| `Hooks` | chpwd, precmd, preexec |
| `Themes` | prompt themes and plugin frameworks |
