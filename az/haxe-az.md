# Haxe — A to Z (complete reference)

**एक नज़र में (हिंदी):** Haxe में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 33 |
| Operators and punctuation | 12 |
| Number / literal forms | 9 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://haxe.org/manual/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Haxe compiles one codebase to JavaScript, C++, C#, Java, Python, PHP, Lua and more. Games and cross-platform tools are its main users.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abstract` | Keyword | Zero-cost wrapper type | #569CD6 blue / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `catch` | Control keyword | Handle an exception | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do` | Control keyword | Do-while loop | #C586C0 mauve / #C678DD purple |
| `dynamic` | Modifier / annotation | Allow dynamic field access | #569CD6 blue / #E06C75 red |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Keyword | Declare an algebraic enum | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Declare a method | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load a type | #569CD6 blue / #C678DD purple |
| `inline` | Modifier / annotation | Copy the body into callers | #569CD6 blue / #E06C75 red |
| `interface` | Keyword | Declare an interface | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `macro` | Keyword | Compile-time code | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `null` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `override` | Modifier / annotation | Replace an inherited member | #569CD6 blue / #E06C75 red |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `package` | Keyword | Declare the package | #569CD6 blue / #C678DD purple |
| `private` | Modifier / annotation | Visible in the class | #569CD6 blue / #E06C75 red |
| `public` | Modifier / annotation | Visible everywhere | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `static` | Modifier / annotation | Class-level member | #569CD6 blue / #E06C75 red |
| `switch` | Control keyword | Pattern branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `throw` | Control keyword | Throw a value | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |
| `typedef` | Keyword | Structural type alias | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `using` | Keyword | Add static extensions | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Declare a variable | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Arrow function or map entry | #D4D4D4 grey / #56B6C2 cyan |
| `...` | Operator | Spread and rest | #D4D4D4 grey / #56B6C2 cyan |
| `?.` | Operator | Safe navigation | #D4D4D4 grey / #56B6C2 cyan |
| `??` | Operator | Null coalescing | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Int, target dependent width | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `3.14` | Float | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `'text'` | Single-quoted string | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |
| `null` | No value | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Int` | 32-bit integer on most targets | #4EC9B0 teal / #E5C07B yellow |
| `Float` | Double-precision number | #4EC9B0 teal / #E5C07B yellow |
| `Bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `String` | UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Growable list | #4EC9B0 teal / #E5C07B yellow |
| `Map` | Key-value collection | #4EC9B0 teal / #E5C07B yellow |
| `Dynamic` | No static checking | #4EC9B0 teal / #E5C07B yellow |
| `Null<T>` | Nullable wrapper on static targets | #4EC9B0 teal / #E5C07B yellow |
| `Enum` | Algebraic type with constructors | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Lambda.filter` | Built-in function | Filter an iterable | #DCDCAA yellow / #61AFEF blue |
| `Lambda.map` | Built-in function | Transform an iterable | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Math.round` | Built-in function | Round a number | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Std.parseFloat` | Built-in function | Text to number | #DCDCAA yellow / #61AFEF blue |
| `Std.parseInt` | Built-in function | Text to integer | #DCDCAA yellow / #61AFEF blue |
| `Std.string` | Built-in function | Convert to text | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `throw` | Built-in function | Throw a value | #DCDCAA yellow / #61AFEF blue |
| `trace` | Built-in function | Print to the debug console | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.hx`, `.hxml` build file |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Build | haxe, Haxelib |
| Targets | JS, C++, C#, Java, Python, PHP, Lua, HashLink, Neko |

## Part 7 — What the machine actually runs

Haxe compiles to the target language's own output: JavaScript, C++ that then compiles to machine code, JVM bytecode, or Python source. That means the numeric model depends on the target — `Int` is 32-bit in most targets but a double in JavaScript — so the same source can behave differently for very large integers.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Std` | Type conversions, string parsing, random |
| `String` | String methods and interpolation |
| `Array / Map / List` | Collections |
| `Math` | Mathematical functions |
| `Date` | Dates and times |
| `Sys` | Platform information and process control |
| `File / FileSystem` | File and directory access |
| `Json` | Parsing and stringifying JSON |
| `haxe.Http` | HTTP requests |
| `haxe.io.Bytes` | Binary data |
| `haxe.Timer` | Scheduled callbacks |
| `haxe.ds` | Data structures: Vector, GenericStack, IntMap |
| `haxe.macro` | Compile-time macros |
| `sys.thread` | Threads and mutexes |
