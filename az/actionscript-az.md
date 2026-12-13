# ActionScript — A to Z (complete reference)

**एक नज़र में (हिंदी):** ActionScript में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 28 |
| Operators and punctuation | 9 |
| Number / literal forms | 9 |
| Data types | 8 |
| Built-ins listed | 6 |
| Official reference | https://help.adobe.com/en_US/FlashPlatform/reference/actionscript/3/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

ActionScript 3 is ECMAScript-based and dead as a platform since Flash Player reached end of life on 31 December 2020.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit a loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `catch` | Control keyword | Handle an error | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |
| `const` | Keyword | Compile-time constant | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `extends` | Keyword | Inherit a class | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `implements` | Keyword | Implement an interface | #569CD6 blue / #C678DD purple |
| `import` | Keyword | Load a class | #569CD6 blue / #C678DD purple |
| `interface` | Keyword | Declare an interface | #569CD6 blue / #C678DD purple |
| `internal` | Modifier / annotation | Visible in the package | #569CD6 blue / #E06C75 red |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `new` | Operator | Create an instance | #D4D4D4 grey / #56B6C2 cyan |
| `null` | Literal / constant | No reference | #569CD6 blue / #D19A66 orange |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `package` | Keyword | Group classes into a namespace | #569CD6 blue / #C678DD purple |
| `private` | Modifier / annotation | Visible in the class | #569CD6 blue / #E06C75 red |
| `protected` | Modifier / annotation | Visible to subclasses | #569CD6 blue / #E06C75 red |
| `public` | Modifier / annotation | Visible everywhere | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `static` | Modifier / annotation | Class-level member | #569CD6 blue / #E06C75 red |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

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
| `===` | Operator | Strict equality, type and value | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Type annotation | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Return type of a function | #D4D4D4 grey / #56B6C2 cyan |
| `?.` | Operator | Unsupported, unlike modern JS | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 32-bit | #569CD6 blue / #D19A66 orange |
| `42.0` | Number, a double | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Number | #569CD6 blue / #D19A66 orange |
| `0.18` | Number | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |
| `null` | No value | #569CD6 blue / #D19A66 orange |
| `undefined` | Never assigned | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | 32-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `uint` | 32-bit unsigned integer | #4EC9B0 teal / #E5C07B yellow |
| `Number` | IEEE-754 double | #4EC9B0 teal / #E5C07B yellow |
| `String` | UTF-16 text | #4EC9B0 teal / #E5C07B yellow |
| `Boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Sparse ordered list | #4EC9B0 teal / #E5C07B yellow |
| `Object` | Dynamic property bag | #4EC9B0 teal / #E5C07B yellow |
| `void` | No return value | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `clearTimeout` | Built-in function | Cancel a delayed call | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `getTimer` | Built-in function | Milliseconds since start | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `parseFloat` | Built-in function | Text to number | #DCDCAA yellow / #61AFEF blue |
| `parseInt` | Built-in function | Text to integer | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `setTimeout` | Built-in function | Run a function later | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `trace` | Built-in function | Print to the debug console | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.as`, `.fla` project |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Runtime | Flash Player / AIR, both discontinued |

## Part 7 — What the machine actually runs

ActionScript 3 compiled to **ABC bytecode** for the ActionScript Virtual Machine inside Flash Player, which JIT-compiled hot code to native. All numbers were IEEE-754 doubles, so integer IDs above 2^53 lost precision — a real bug source in Flash games.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `flash.display` | Stage, Sprite, MovieClip, Bitmap |
| `flash.events` | Event, EventDispatcher, MouseEvent |
| `flash.text` | TextField, TextFormat, fonts |
| `flash.media` | Sound, Video, Microphone |
| `flash.net` | URLLoader, URLRequest, Socket, SharedObject |
| `flash.utils` | Timer, getTimer, ByteArray, Dictionary |
| `flash.geom` | Point, Rectangle, Matrix, ColorTransform |
| `flash.system` | Capabilities, System, LoaderContext |
| `flash.filters` | Blur, Glow, DropShadow filters |
| `flash.external` | Call JavaScript from Flash |
| `flash.ui` | Keyboard, Mouse, ContextMenu |
| `flash.accessibility` | Screen reader support |
| `mx.*` | Flex framework controls and containers |
| `spark.*` | Flex 4 skins and components |
