# Lua — A to Z (complete reference)

**एक नज़र में (हिंदी):** Lua में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 11 |
| Number / literal forms | 12 |
| Data types | 9 |
| Built-ins listed | 16 |
| Official reference | https://www.lua.org/manual/5.4/manual.html#3.1 |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |
| Keyword | #569CD6 blue / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Lua has exactly **22 keywords** — one of the smallest complete languages. Everything else is a table, a function or a library call.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `and` | Operator | Logical AND | #D4D4D4 grey / #56B6C2 cyan |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do` | Control keyword | Start a block | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `elseif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close any block | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Numeric or generic loop | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `goto` | Control keyword | Jump to a label | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `in` | Operator | Part of the generic for | #D4D4D4 grey / #56B6C2 cyan |
| `ipairs` | Built-in function | Iterate the array part | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `local` | Keyword | Scope a variable to the block | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |
| `not` | Operator | Logical negation | #D4D4D4 grey / #56B6C2 cyan |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `or` | Operator | Logical OR | #D4D4D4 grey / #56B6C2 cyan |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `pairs` | Built-in function | Iterate all table keys | #DCDCAA yellow / #61AFEF blue |
| `print` | Built-in function | Write a line to stdout | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `repeat` | Control keyword | Repeat until true | #C586C0 mauve / #C678DD purple |
| `require` | Built-in function | Load a module | #DCDCAA yellow / #61AFEF blue |
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `self` | Keyword | Implicit receiver in method syntax | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | Separator after a condition | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `until` | Control keyword | End of a repeat loop | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / % ^` | Operator | Arithmetic; `^` is power | #D4D4D4 grey / #56B6C2 cyan |
| `//` | Operator | Floor division, Lua 5.3+ | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality, no coercion between types | #D4D4D4 grey / #56B6C2 cyan |
| `~=` | Operator | Not equal | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical, returns one of the operands | #D4D4D4 grey / #56B6C2 cyan |
| `..` | Operator | String concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `#` | Operator | Length of a string or table | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ~ << >>` | Operator | Bitwise, Lua 5.3+ | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | Table field access | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Method call with self | #D4D4D4 grey / #56B6C2 cyan |
| `-> (no)` | Operator | Not used | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, 64-bit | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary, Lua 5.3+ | #569CD6 blue / #D19A66 orange |
| `3.14` | Float, IEEE-754 double | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `math.huge` | Infinity | #569CD6 blue / #D19A66 orange |
| `0/0` | NaN | #569CD6 blue / #D19A66 orange |
| `'text'` | String, single or double quotes | #569CD6 blue / #D19A66 orange |
| `[[text]]` | Long string, no escapes | #569CD6 blue / #D19A66 orange |
| `\n \t \\ \65` | Escapes, decimal codes | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |
| `nil` | No value | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `nil` | Absence of a value | #4EC9B0 teal / #E5C07B yellow |
| `boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `number` | Integer or float | #4EC9B0 teal / #E5C07B yellow |
| `string` | Byte string, immutable | #4EC9B0 teal / #E5C07B yellow |
| `table` | Array, map and object | #4EC9B0 teal / #E5C07B yellow |
| `function` | Callable value | #4EC9B0 teal / #E5C07B yellow |
| `userdata` | Host data | #4EC9B0 teal / #E5C07B yellow |
| `thread` | Coroutine | #4EC9B0 teal / #E5C07B yellow |
| `integer / float` | Subtypes since 5.3 | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ipairs` | Built-in function | Iterate the array part | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `math.floor / ceil` | Built-in function | Round down and up | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `pairs` | Built-in function | Iterate all keys | #DCDCAA yellow / #61AFEF blue |
| `pcall` | Built-in function | Call protected, catch errors | #DCDCAA yellow / #61AFEF blue |
| `print` | Built-in function | Write a line | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `require` | Built-in function | Load a module | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `setmetatable` | Built-in function | Attach behaviour to a table | #DCDCAA yellow / #61AFEF blue |
| `string.find` | Built-in function | Pattern search | #DCDCAA yellow / #61AFEF blue |
| `string.format` | Built-in function | Formatted string | #DCDCAA yellow / #61AFEF blue |
| `string.sub` | Built-in function | Substring | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `table.concat` | Built-in function | Join into text | #DCDCAA yellow / #61AFEF blue |
| `table.insert` | Built-in function | Add to an array | #DCDCAA yellow / #61AFEF blue |
| `table.remove` | Built-in function | Remove from an array | #DCDCAA yellow / #61AFEF blue |
| `table.sort` | Built-in function | Sort an array | #DCDCAA yellow / #61AFEF blue |
| `tostring / tonumber` | Built-in function | Convert between text and numbers | #DCDCAA yellow / #61AFEF blue |
| `type` | Built-in function | Type name of a value | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.lua` |
| Source encoding | Bytes; UTF-8 by convention |
| Comment | `--`, `--[[ ]]` for blocks |
| Entry point | Top-level code; `lua file.lua` |
| Runtime | Lua 5.4, LuaJIT, Luau (Roblox) |

## Part 7 — What the machine actually runs

Lua compiles source to **bytecode** for its register-based virtual machine, which is why it starts fast and has a tiny footprint. Numbers are 64-bit integers and IEEE-754 doubles since 5.3, and arithmetic between them follows clear rules. Strings are immutable byte arrays with a length prefix, so `#s` is a byte count — `utf8.len` counts characters.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `base` | print, type, tostring, tonumber, pairs, ipairs, pcall |
| `string` | format, sub, find, gsub, rep, byte, char |
| `table` | insert, remove, sort, concat, unpack, pack |
| `math` | floor, ceil, abs, max, min, random, huge |
| `io` | open, read, write, lines, close |
| `os` | time, date, clock, getenv, exit, remove, rename |
| `coroutine` | create, resume, yield, status, wrap |
| `utf8` | len, char, codes, offset, codepoint |
| `debug` | traceback, getinfo, sethook |
| `package` | loadlib, path, cpath, preload |

## Reading tip

Indexing starts at 1 and tables are both arrays and maps. `~=` means not equal, and `..` concatenates strings — both are operators, not keywords.
