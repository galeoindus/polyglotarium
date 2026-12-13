# GDScript — A to Z (complete reference)

**एक नज़र में (हिंदी):** GDScript में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 29 |
| Operators and punctuation | 15 |
| Number / literal forms | 10 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Literal / constant | #569CD6 blue / #D19A66 orange |

GDScript is Godot's built-in language: Python-like syntax, a script per node, and signals for communication.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `await` | Control keyword | Wait for a signal or coroutine | #C586C0 mauve / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `class_name` | Keyword | Register a global class name | #569CD6 blue / #C678DD purple |
| `const` | Keyword | Declare a constant | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `elif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Keyword | Declare an enumeration | #569CD6 blue / #C678DD purple |
| `export` | Keyword | Expose a property in the inspector | #569CD6 blue / #C678DD purple |
| `extends` | Keyword | Set the base class of the script | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Loop over a range or collection | #C586C0 mauve / #C678DD purple |
| `func` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `load` | Built-in function | Load a resource at run time | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Control keyword | Pattern branch | #C586C0 mauve / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `null` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `onready` | Keyword | Initialise after the node is ready | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `pass` | Keyword | Do nothing | #569CD6 blue / #C678DD purple |
| `preload` | Built-in function | Load a resource at compile time | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `self` | Keyword | Current instance | #569CD6 blue / #C678DD purple |
| `signal` | Keyword | Declare a signal | #569CD6 blue / #C678DD purple |
| `static` | Modifier / annotation | Class-level member | #569CD6 blue / #E06C75 red |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `tool` | Keyword | Run the script inside the editor | #569CD6 blue / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Declare a variable | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yield` | Control keyword | Legacy coroutine yield | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical, or use and/or/not | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Word forms of the logical operators | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `in` | Operator | Membership test | #D4D4D4 grey / #56B6C2 cyan |
| `is` | Operator | Type check | #D4D4D4 grey / #56B6C2 cyan |
| `as` | Operator | Cast | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Return type | #D4D4D4 grey / #56B6C2 cyan |
| `:=` | Operator | Inferred declaration | #D4D4D4 grey / #56B6C2 cyan |
| `$` | Operator | Shorthand for get_node() | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 64-bit | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary | #569CD6 blue / #D19A66 orange |
| `3.14` | float, 64-bit | #569CD6 blue / #D19A66 orange |
| `0.18` | float | #569CD6 blue / #D19A66 orange |
| `"text"` | String | #569CD6 blue / #D19A66 orange |
| `&"name"` | StringName, faster for engine calls | #569CD6 blue / #D19A66 orange |
| `^"path"` | NodePath | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |
| `null` | No value | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | 64-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `float` | 64-bit IEEE-754 | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `String` | UTF-32 text internally | #4EC9B0 teal / #E5C07B yellow |
| `Vector2 / Vector3` | Engine maths types | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Dynamic array | #4EC9B0 teal / #E5C07B yellow |
| `Dictionary` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `Node` | Base of the scene tree | #4EC9B0 teal / #E5C07B yellow |
| `Resource` | Serialisable data object | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abs / min / max` | Built-in function | Numeric helpers | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `int / float` | Built-in function | Convert numbers | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `len` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `preload / load` | Built-in function | Load a resource | #DCDCAA yellow / #61AFEF blue |
| `print` | Built-in function | Write to the output panel | #DCDCAA yellow / #61AFEF blue |
| `push_error` | Built-in function | Report an error | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `range` | Built-in function | Generate a sequence | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `str` | Built-in function | Convert to text | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.gd`, `.tscn` scenes, `.tres` resources |
| Encoding | UTF-8 |
| Comment | `#` |
| Entry point | Node callbacks: `_ready`, `_process`, `_physics_process` |
| Runtime | Godot 4 |

## Part 7 — What the machine actually runs

GDScript is compiled to bytecode and run on Godot's virtual machine, with typed code generating faster paths; heavy work belongs in C# or GDExtension. Numbers are 64-bit integers and doubles. `Vector2` uses 32-bit floats, so physics calculations accumulate small errors — that is why Godot recommends `is_equal_approx` rather than `==` for floats.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `@GlobalScope` | print, str, int, float, range, abs, min, max |
| `Vector2 / Vector3` | 2D and 3D maths with dot, cross, length, normalize |
| `Transform2D / Transform3D` | Position, rotation and scale |
| `Node` | Scene tree access, signals, groups |
| `Node2D / Node3D` | 2D and 3D transforms and drawing |
| `Control` | UI layout and input |
| `Resource` | Serialisable data objects |
| `PackedScene` | Scene instancing |
| `Input` | Keyboard, mouse and action mapping |
| `Physics` | Physics bodies, shapes, raycasts |
| `AnimationPlayer / Tween` | Animation and tweening |
| `AudioStreamPlayer` | Sound playback |
| `FileAccess / DirAccess` | File and directory access |
| `JSON / ConfigFile` | Data serialisation |
| `Time / OS` | Time and platform information |
| `RandomNumberGenerator` | Seeded random values |
| `HTTPRequest` | HTTP client |
| `MultiplayerAPI` | Networking |
