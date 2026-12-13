# Batch — A to Z (complete reference)

**एक नज़र में (हिंदी):** Batch में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 21 |
| Operators and punctuation | 10 |
| Number / literal forms | 5 |
| Data types | 3 |
| Built-ins listed | 8 |
| Official reference | https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/windows-commands |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |

Batch is the cmd.exe script language. Quoting and variable expansion are the two things that cause most bugs.

---

## Part 1 — Keywords, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `call` | Keyword | Run another script and return | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `defined` | Operator | Variable is defined | #D4D4D4 grey / #56B6C2 cyan |
| `do` | Keyword | Start the loop body | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `echo` | Keyword | Print text or toggle command echo | #569CD6 blue / #C678DD purple |
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `endlocal` | Control keyword | Close the local scope | #C586C0 mauve / #C678DD purple |
| `exist` | Operator | File exists test | #D4D4D4 grey / #56B6C2 cyan |
| `exit` | Control keyword | End the script with a code | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `findstr` | Keyword | Search text with patterns | #569CD6 blue / #C678DD purple |
| `for` | Control keyword | Loop over files or values | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `goto` | Control keyword | Jump to a label | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `in` | Keyword | Set to iterate | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `pause` | Keyword | Wait for a keypress | #569CD6 blue / #C678DD purple |
| `pushd / popd` | Keyword | Save and restore the directory | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `rem` | Keyword | Comment | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set` | Keyword | Assign a variable | #569CD6 blue / #C678DD purple |
| `setlocal` | Keyword | Start a local environment scope | #569CD6 blue / #C678DD purple |
| `shift` | Keyword | Drop the first argument | #569CD6 blue / #C678DD purple |
| `start` | Keyword | Launch a program or window | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `type` | Keyword | Print a file's contents | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `= ` | Operator | Assignment in set | #D4D4D4 grey / #56B6C2 cyan |
| `%VAR%` | Operator | Expand a variable | #D4D4D4 grey / #56B6C2 cyan |
| `!VAR!` | Operator | Expand with delayed expansion | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | String equality in if | #D4D4D4 grey / #56B6C2 cyan |
| `equ neq lss gtr` | Operator | Numeric comparison words | #D4D4D4 grey / #56B6C2 cyan |
| `& && \|\|` | Operator | Chain commands, conditionally | #D4D4D4 grey / #56B6C2 cyan |
| `> >> <` | Operator | Redirect output and input | #D4D4D4 grey / #56B6C2 cyan |
| `2>&1` | Operator | Redirect standard error | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Escape character | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Pipe between commands | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, 32-bit signed in set /a | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal in set /a | #569CD6 blue / #D19A66 orange |
| `0.18` | No floats — use PowerShell or awk | #569CD6 blue / #D19A66 orange |
| `%1 %2` | Positional parameters | #569CD6 blue / #D19A66 orange |
| `%~dp0` | Directory of the script | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `string` | The only type; everything is text | #4EC9B0 teal / #E5C07B yellow |
| `integer` | 32-bit signed, only inside set /a | #4EC9B0 teal / #E5C07B yellow |
| `environment variable` | Named string in the environment | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `call` | Built-in function | Run another script | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `echo` | Built-in function | Print text | #DCDCAA yellow / #61AFEF blue |
| `exit /b` | Built-in function | Return with an exit code | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `findstr` | Built-in function | Search text with patterns | #DCDCAA yellow / #61AFEF blue |
| `for /f` | Built-in function | Parse command output | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set /a` | Built-in function | Integer arithmetic | #DCDCAA yellow / #61AFEF blue |
| `set /p` | Built-in function | Prompt for input | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `timeout` | Built-in function | Pause for a number of seconds | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.bat`, `.cmd` |
| Encoding | OEM code page by default; `chcp 65001` for UTF-8 |
| Comment | `REM` or `::` |
| Runtime | cmd.exe |

## Part 7 — What the machine actually runs

cmd.exe interprets the file line by line, expanding variables before executing each line. There are no real types — `set /a` does 32-bit signed integer arithmetic and wraps on overflow, and everything else is a string. That is why money arithmetic in batch files is unreliable and should be done elsewhere.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `echo / set` | Output and environment variables |
| `if / goto / call` | Flow control and subroutine calls |
| `for` | Loop over files, directories or values |
| `set /a` | Integer arithmetic |
| `set /p` | Prompt for input |
| `findstr` | Search text with patterns |
| `type / more` | Display file contents |
| `copy / move / del / ren` | File operations |
| `mkdir / rmdir / pushd / popd` | Directory operations |
| `start` | Launch programs and windows |
| `exit /b` | Return with an exit code |
| `wmic / powershell` | Bridge to richer Windows APIs |
