# Processing — A to Z (complete reference)

**एक नज़र में (हिंदी):** Processing में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 30 |
| Operators and punctuation | 10 |
| Number / literal forms | 7 |
| Data types | 7 |
| Built-ins listed | 8 |
| Official reference | https://processing.org/reference/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Variable / register | #9CDCFE light blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Processing wraps Java in a sketch model: `setup()` runs once and `draw()` runs every frame. It is aimed at visual artists and designers.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `background` | Built-in function | Fill the background | #DCDCAA yellow / #61AFEF blue |
| `boolean` | Type / class | true or false | #4EC9B0 teal / #E5C07B yellow |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `colorMode` | Built-in function | Set the colour model | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `draw` | Built-in function | Runs every frame | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ellipse` | Built-in function | Draw an ellipse | #DCDCAA yellow / #61AFEF blue |
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `fill` | Built-in function | Set the fill colour | #DCDCAA yellow / #61AFEF blue |
| `float` | Type / class | 32-bit float | #4EC9B0 teal / #E5C07B yellow |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `frameCount` | Variable / register | Number of frames drawn | #9CDCFE light blue / #E06C75 red |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `image` | Built-in function | Draw an image | #DCDCAA yellow / #61AFEF blue |
| `int` | Type / class | 32-bit integer | #4EC9B0 teal / #E5C07B yellow |

### K

| Word | Category | What it does | Colour |
|---|---|---|---|
| `keyPressed` | Variable / register | Whether a key is down | #9CDCFE light blue / #E06C75 red |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `line` | Built-in function | Draw a line | #DCDCAA yellow / #61AFEF blue |
| `loadImage` | Built-in function | Load an image file | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `mouseX / mouseY` | Variable / register | Current mouse position | #9CDCFE light blue / #E06C75 red |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `noStroke` | Built-in function | Disable outlines | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `rect` | Built-in function | Draw a rectangle | #DCDCAA yellow / #61AFEF blue |
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `setup` | Built-in function | Runs once at start-up | #DCDCAA yellow / #61AFEF blue |
| `size` | Built-in function | Set the canvas size | #DCDCAA yellow / #61AFEF blue |
| `String` | Type / class | Text | #4EC9B0 teal / #E5C07B yellow |
| `stroke` | Built-in function | Set the outline colour | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `text` | Built-in function | Draw text | #DCDCAA yellow / #61AFEF blue |
| `textSize` | Built-in function | Set the text size | #DCDCAA yellow / #61AFEF blue |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `void` | Type / class | No return value | #4EC9B0 teal / #E5C07B yellow |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `+=` | Operator | Add and assign | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Not used; Processing is Java syntax | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 32-bit | #569CD6 blue / #D19A66 orange |
| `42.0` | float, 32-bit | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `#FF8800` | Colour literal | #569CD6 blue / #D19A66 orange |
| `0.18` | float | #569CD6 blue / #D19A66 orange |
| `255` | Maximum colour channel value | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | 32-bit integer | #4EC9B0 teal / #E5C07B yellow |
| `float` | 32-bit floating point | #4EC9B0 teal / #E5C07B yellow |
| `boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `char` | One character | #4EC9B0 teal / #E5C07B yellow |
| `String` | Text | #4EC9B0 teal / #E5C07B yellow |
| `PImage / PGraphics` | Image and drawing surface | #4EC9B0 teal / #E5C07B yellow |
| `PVector` | 2D or 3D vector | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `background` | Built-in function | Fill the background | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `constrain` | Built-in function | Clamp a value | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fill / stroke` | Built-in function | Set colours | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Rescale a value between ranges | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `random` | Built-in function | Random number | #DCDCAA yellow / #61AFEF blue |
| `rect / ellipse / line` | Built-in function | Draw shapes | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `size` | Built-in function | Set the canvas size | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `text` | Built-in function | Draw text | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.pde`, plus a `data/` folder |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Tooling | Processing IDE, p5.js for the web, py5 for Python |
| Entry point | `setup()` then `draw()` |

## Part 7 — What the machine actually runs

Processing compiles to Java bytecode and runs on the JVM, so `int` is 32-bit two's complement and `float` is 32-bit IEEE-754 — noticeably less precise than a double, which shows up as jitter in long-running animations. p5.js runs the same sketch in JavaScript, where every number is a double, so behaviour differs subtly between the two.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Core` | size, draw, setup, frameRate, noLoop, redraw |
| `Shape` | rect, ellipse, line, triangle, beginShape, vertex |
| `Colour` | fill, stroke, noFill, colorMode, lerpColor |
| `Transform` | translate, rotate, scale, pushMatrix, popMatrix |
| `Typography` | text, textSize, textFont, textAlign, loadFont |
| `Image` | loadImage, image, tint, filter, save |
| `Input` | mouseX, mouseY, keyPressed, mousePressed |
| `Math` | random, map, constrain, dist, lerp, noise |
| `Data` | loadStrings, loadTable, loadJSONObject, loadXML |
| `Time` | millis, second, minute, hour, day |
| `Sound` | Minim library: audio playback and analysis |
| `Video` | Video library: capture and playback |
| `3D` | P3D renderer: translate, rotate, box, sphere |
