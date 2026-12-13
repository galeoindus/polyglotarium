# AWK — A to Z (complete reference)

**एक नज़र में (हिंदी):** AWK में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 29 |
| Operators and punctuation | 10 |
| Number / literal forms | 7 |
| Data types | 4 |
| Built-ins listed | 9 |
| Official reference | https://www.gnu.org/software/gawk/manual/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Control keyword | #C586C0 mauve / #C678DD purple |
| Keyword | #569CD6 blue / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Variable / register | #9CDCFE light blue / #E06C75 red |

An AWK program is a set of `pattern { action }` rules applied to every input line. `$0` is the whole line, `$1` the first field.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `BEGIN` | Control keyword | Run before any input is read | #C586C0 mauve / #C678DD purple |
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `delete` | Keyword | Remove an array element | #569CD6 blue / #C678DD purple |
| `do` | Control keyword | Do-while loop | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `END` | Control keyword | Run after all input | #C586C0 mauve / #C678DD purple |
| `exit` | Control keyword | Stop processing | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `for` | Control keyword | Loop, including over array keys | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Define a function | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `getline` | Built-in function | Read the next record | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `in` | Operator | Key exists in an array | #D4D4D4 grey / #56B6C2 cyan |
| `index` | Built-in function | Position of a substring | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Length of a string or array | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Built-in function | Regex match position | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `next` | Control keyword | Skip to the next input line | #C586C0 mauve / #C678DD purple |
| `nextfile` | Control keyword | Skip to the next file | #C586C0 mauve / #C678DD purple |
| `NR / NF` | Variable / register | Line number and field count | #9CDCFE light blue / #E06C75 red |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `OFS / ORS` | Variable / register | Output separators | #9CDCFE light blue / #E06C75 red |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Write a line of output | #DCDCAA yellow / #61AFEF blue |
| `printf` | Built-in function | Formatted output | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `split` | Built-in function | Split into an array | #DCDCAA yellow / #61AFEF blue |
| `split (FS)` | Variable / register | Field separator, default whitespace | #9CDCFE light blue / #E06C75 red |
| `sub / gsub` | Built-in function | Replace text, first or all | #DCDCAA yellow / #61AFEF blue |
| `substr` | Built-in function | Part of a string | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `tolower / toupper` | Built-in function | Change case | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic, all numbers are doubles | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `~ / !~` | Operator | Regex match and non-match | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison, numeric or string by context | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `++ --` | Operator | Increment and decrement | #D4D4D4 grey / #56B6C2 cyan |
| `$` | Operator | Field reference, as in $1 | #D4D4D4 grey / #56B6C2 cyan |
| `\|` | Operator | Pipe to a command | #D4D4D4 grey / #56B6C2 cyan |
| `?:` | Operator | Ternary conditional | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Number, stored as a double | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal in gawk | #569CD6 blue / #D19A66 orange |
| `3.14` | Floating point | #569CD6 blue / #D19A66 orange |
| `0.18` | Floating point | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `(empty)` | Uninitialised variables are empty and zero | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `number` | IEEE-754 double, the only numeric type | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `array` | Associative array, keyed by string | #4EC9B0 teal / #E5C07B yellow |
| `uninitialised` | Acts as both 0 and empty string | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `index` | Built-in function | Position of a substring | #DCDCAA yellow / #61AFEF blue |
| `int` | Built-in function | Truncate to an integer | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Length of a string or array | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Built-in function | Regex match position | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `split` | Built-in function | Split into an array | #DCDCAA yellow / #61AFEF blue |
| `sprintf` | Built-in function | Formatted string | #DCDCAA yellow / #61AFEF blue |
| `sub / gsub` | Built-in function | Replace first or all matches | #DCDCAA yellow / #61AFEF blue |
| `substr` | Built-in function | Part of a string | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `tolower / toupper` | Built-in function | Change case | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.awk`; often written inline in a shell pipeline |
| Encoding | Locale dependent; UTF-8 in modern gawk |
| Comment | `#` |
| Implementations | gawk, mawk, nawk, busybox awk |

## Part 7 — What the machine actually runs

AWK is interpreted: the program is parsed into a syntax tree and walked for each input record. All numbers are IEEE-754 doubles, so large integers lose precision above 2^53 and money arithmetic can drift — `printf "%.2f"` hides it rather than fixing it. `CONVFMT` and `OFMT` decide how numbers become text.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Built-in variables` | NR, NF, FS, OFS, RS, ORS, FILENAME, $0 |
| `String functions` | length, substr, index, split, sub, gsub, match, sprintf |
| `Math functions` | int, sqrt, exp, log, sin, cos, rand, srand |
| `I/O functions` | print, printf, getline, close, system |
| `Arrays` | Associative arrays with delete and in |
| `User functions` | function name(args) { ... } |
| `BEGIN / END` | Pre- and post-processing blocks |
| `gawk extensions` | gensub, strtonum, asort, asorti, PROCINFO, FPAT |
