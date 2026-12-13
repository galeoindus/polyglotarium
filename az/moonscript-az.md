# MoonScript — A to Z (complete reference)

**एक नज़र में (हिंदी):** MoonScript में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 21 |
| Operators and punctuation | 12 |
| Number / literal forms | 8 |
| Data types | 6 |
| Built-ins listed | 7 |
| Official reference | https://moonscript.org/reference/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Literal / constant | #569CD6 blue / #D19A66 orange |

MoonScript compiles to Lua with indentation-based syntax, implicit returns and classes. It is used in some Love2D and OpenResty projects.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do` | Control keyword | Start a block | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `elseif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `extends` | Keyword | Inherit a class | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Import names from a module | #569CD6 blue / #C678DD purple |
| `in` | Operator | Iterate a list | #D4D4D4 grey / #56B6C2 cyan |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unless` | Control keyword | Negated conditional | #C586C0 mauve / #C678DD purple |
| `using` | Keyword | Import all exports | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |
| `with` | Keyword | Scope a value for a block | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `~=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `..` | Operator | String concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `#` | Operator | Length | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function arrow | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Fat arrow, binds self | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Operator | Shorthand for self.name | #D4D4D4 grey / #56B6C2 cyan |
| `*` | Operator | Splat argument | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, Lua 5.3+ | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Float, double | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `"text"` | String, interpolated | #569CD6 blue / #D19A66 orange |
| `'text'` | Literal string | #569CD6 blue / #D19A66 orange |
| `"#{x}"` | Interpolation | #569CD6 blue / #D19A66 orange |
| `[[text]]` | Long string | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `number` | Integer or double | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `table` | Array, map and object in one | #4EC9B0 teal / #E5C07B yellow |
| `function` | Callable value | #4EC9B0 teal / #E5C07B yellow |
| `nil` | No value | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ipairs` | Built-in function | Iterate the array part | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `pairs` | Built-in function | Iterate all table keys | #DCDCAA yellow / #61AFEF blue |
| `print` | Built-in function | Write a line | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `require` | Built-in function | Load a module | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `tonumber` | Built-in function | Convert to a number | #DCDCAA yellow / #61AFEF blue |
| `tostring` | Built-in function | Convert to text | #DCDCAA yellow / #61AFEF blue |
| `type` | Built-in function | Type name of a value | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.moon` |
| Encoding | UTF-8 |
| Comment | `--`, `--[[ ]]` |
| Build | moonc compiler, MoonRocks packages |
| Compiles to | Lua source |

## Part 7 — What the machine actually runs

MoonScript compiles to plain Lua, so the machine sees Lua bytecode on the Lua VM. Numbers are whatever Lua provides: 64-bit integers and doubles since 5.3. Because it is a source-to-source compiler, debugging needs the line map, and stack traces refer to Lua unless you keep the generated file alongside.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Literals` | Numbers, strings, long strings, tables |
| `Comprehensions` | List and table comprehensions |
| `Classes` | class, extends, super |
| `Slices` | List slicing and destructuring |
| `with / using` | Scoped access and imports |
| `String interpolation` | "#{expression}" |
| `Implicit return` | The last expression is returned |
