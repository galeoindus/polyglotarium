# PostScript — A to Z (complete reference)

**एक नज़र में (हिंदी):** PostScript में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 23 |
| Operators and punctuation | 8 |
| Number / literal forms | 6 |
| Data types | 8 |
| Built-ins listed | 8 |
| Official reference | https://www.adobe.com/jp/printpostscript.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Keyword | #569CD6 blue / #C678DD purple |

PostScript describes printed pages as programs: coordinates, curves and text drawn by stack operations.

---

## Part 1 — Keywords, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `begin / end` | Keyword | Enter and leave a dictionary | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `closepath` | Built-in function | Close the current path | #DCDCAA yellow / #61AFEF blue |
| `curveto` | Built-in function | Draw a Bézier curve | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `def` | Keyword | Bind a name to a value | #569CD6 blue / #C678DD purple |
| `dict` | Keyword | Create a dictionary | #569CD6 blue / #C678DD purple |
| `dup` | Built-in function | Duplicate the top value | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `exch` | Built-in function | Exchange the top two values | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fill` | Built-in function | Fill the current path | #DCDCAA yellow / #61AFEF blue |
| `findfont` | Built-in function | Look up a font | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `grestore` | Built-in function | Restore the graphics state | #DCDCAA yellow / #61AFEF blue |
| `gsave` | Built-in function | Save the graphics state | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lineto` | Built-in function | Draw a line to a point | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `moveto` | Built-in function | Move the current point | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `pop` | Built-in function | Discard the top value | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `rotate` | Built-in function | Rotate the coordinate system | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `scale` | Built-in function | Scale the coordinate system | #DCDCAA yellow / #61AFEF blue |
| `scalefont` | Built-in function | Scale a font | #DCDCAA yellow / #61AFEF blue |
| `setfont` | Built-in function | Select a font | #DCDCAA yellow / #61AFEF blue |
| `setrgbcolor` | Built-in function | Set the fill colour | #DCDCAA yellow / #61AFEF blue |
| `show` | Built-in function | Draw a string | #DCDCAA yellow / #61AFEF blue |
| `showpage` | Built-in function | Output the page and start a new one | #DCDCAA yellow / #61AFEF blue |
| `stroke` | Built-in function | Draw the outline of a path | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `translate` | Built-in function | Move the origin | #DCDCAA yellow / #61AFEF blue |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic on the stack | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `< > ` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `[ ]` | Operator | Array construction | #D4D4D4 grey / #56B6C2 cyan |
| `{ }` | Operator | Procedure literal | #D4D4D4 grey / #56B6C2 cyan |
| `%` | Operator | Comment | #D4D4D4 grey / #56B6C2 cyan |
| `/name` | Operator | Name literal | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `72` | Points per inch | #569CD6 blue / #D19A66 orange |
| `612 792` | US Letter page size in points | #569CD6 blue / #D19A66 orange |
| `595 842` | A4 page size in points | #569CD6 blue / #D19A66 orange |
| `0.18` | Real number | #569CD6 blue / #D19A66 orange |
| `(text)` | String literal | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `integer` | Whole number | #4EC9B0 teal / #E5C07B yellow |
| `real` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `string` | Sequence of bytes | #4EC9B0 teal / #E5C07B yellow |
| `name` | Symbol such as /Page | #4EC9B0 teal / #E5C07B yellow |
| `array` | Ordered collection | #4EC9B0 teal / #E5C07B yellow |
| `dictionary` | Key-value store | #4EC9B0 teal / #E5C07B yellow |
| `procedure` | Executable array in braces | #4EC9B0 teal / #E5C07B yellow |
| `file` | Open stream | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `def` | Built-in function | Bind a name to a value | #DCDCAA yellow / #61AFEF blue |
| `dict / begin / end` | Built-in function | Create and enter a dictionary | #DCDCAA yellow / #61AFEF blue |
| `dup / pop / exch` | Built-in function | Manipulate the stack | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fill / stroke` | Built-in function | Paint a path | #DCDCAA yellow / #61AFEF blue |
| `findfont / setfont` | Built-in function | Select a font | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `moveto / lineto` | Built-in function | Move and draw the current point | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `show` | Built-in function | Draw a string | #DCDCAA yellow / #61AFEF blue |
| `showpage` | Built-in function | Output the page | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.ps`, `.eps` |
| Encoding | ASCII, or binary for images |
| Comment | `%`; `%!` must be the first line |
| Tooling | Ghostscript, ps2pdf, printers |
| Model | Stack-based, page description |

## Part 7 — What the machine actually runs

PostScript is interpreted by a raster image processor (RIP) in the printer or by Ghostscript, which executes the program and produces a bitmap or PDF. Coordinates are real numbers in points, and a page is 72 points per inch — so a 1-point rounding error is visible in print. There is no floating-point safety net: every coordinate is a double.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Graphics operators` | moveto, lineto, curveto, arc, closepath, fill, stroke |
| `Text operators` | show, ashow, widthshow, charpath, setfont, findfont |
| `State operators` | gsave, grestore, setlinewidth, setgray, setrgbcolor |
| `Path construction` | newpath, moveto, rlineto, rcurveto, rectclip |
| `Coordinate system` | translate, rotate, scale, concat |
| `Dictionary operators` | dict, begin, end, def, load, where, undef |
| `Stack operators` | dup, pop, exch, roll, index, clear, count |
| `String operators` | length, get, put, getinterval, putinterval, search |
| `File operators` | file, read, write, closefile, run, print |
| `Page operators` | showpage, setpagedevice, erasepage |
| `Image operators` | image, colorimage, imagemask |
| `Error handling` | stopped, stop, errordict, handleerror |
