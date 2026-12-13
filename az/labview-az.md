# LabVIEW — A to Z (complete reference)

**एक नज़र में (हिंदी):** LabVIEW में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 20 |
| Operators and punctuation | 6 |
| Number / literal forms | 6 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://www.ni.com/docs/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Control keyword | #C586C0 mauve / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Variable / register | #9CDCFE light blue / #E06C75 red |

LabVIEW is a graphical dataflow language: nodes connected by wires, where data flow triggers execution. It has no text syntax.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Array` | Type / class | Indexed collection | #4EC9B0 teal / #E5C07B yellow |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Block Diagram` | Keyword | The code of a VI | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Case Structure` | Control keyword | Multi-way branch on a value | #C586C0 mauve / #C678DD purple |
| `Cluster` | Type / class | Grouped values, like a struct | #4EC9B0 teal / #E5C07B yellow |
| `Control` | Type / class | An input on the front panel | #4EC9B0 teal / #E5C07B yellow |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Event Structure` | Control keyword | Handle user or system events | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `For Loop` | Control keyword | Run a body a fixed number of times | #C586C0 mauve / #C678DD purple |
| `Formula Node` | Keyword | Text maths inside a diagram | #569CD6 blue / #C678DD purple |
| `Front Panel` | Keyword | The user interface of a VI | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Indicator` | Type / class | An output on the front panel | #4EC9B0 teal / #E5C07B yellow |
| `Invoke Node` | Built-in function | Call a method on an object | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Local Variable` | Variable / register | Read or write a control's value | #9CDCFE light blue / #E06C75 red |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `MathScript Node` | Keyword | MATLAB-style text in a diagram | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Property Node` | Built-in function | Access an object's properties | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Sequence Structure` | Control keyword | Force execution order | #C586C0 mauve / #C678DD purple |
| `Shift Register` | Variable / register | Pass a value between loop iterations | #9CDCFE light blue / #E06C75 red |
| `SubVI` | Built-in function | Reusable function, a saved VI | #DCDCAA yellow / #61AFEF blue |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Variant` | Type / class | Any data type | #4EC9B0 teal / #E5C07B yellow |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `While Loop` | Control keyword | Run until a condition is met | #C586C0 mauve / #C678DD purple |
| `Wire` | Variable / register | Carries typed data between nodes | #9CDCFE light blue / #E06C75 red |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Numeric functions, wired as nodes | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Comparison functions | #D4D4D4 grey / #56B6C2 cyan |
| `& \|` | Operator | Boolean functions, AND and OR | #D4D4D4 grey / #56B6C2 cyan |
| `[ ]` | Operator | Array indexing | #D4D4D4 grey / #56B6C2 cyan |
| `( )` | Operator | Cluster bundling and unbundling | #D4D4D4 grey / #56B6C2 cyan |
| `-> ` | Operator | Wire direction, data flow | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `DBL` | Double-precision float, the default | #569CD6 blue / #D19A66 orange |
| `I32` | 32-bit signed integer | #569CD6 blue / #D19A66 orange |
| `U8` | 8-bit unsigned, for bytes | #569CD6 blue / #D19A66 orange |
| `0.18` | Double constant | #569CD6 blue / #D19A66 orange |
| `FXP` | Fixed-point, exact, for FPGA targets | #569CD6 blue / #D19A66 orange |
| `T / F` | Boolean true and false | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `DBL` | 64-bit floating point | #4EC9B0 teal / #E5C07B yellow |
| `SGL` | 32-bit floating point | #4EC9B0 teal / #E5C07B yellow |
| `I32 / U32` | 32-bit signed and unsigned integers | #4EC9B0 teal / #E5C07B yellow |
| `I16 / U8` | Narrower integers | #4EC9B0 teal / #E5C07B yellow |
| `Boolean` | True or False | #4EC9B0 teal / #E5C07B yellow |
| `String` | Text | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Indexed collection of one type | #4EC9B0 teal / #E5C07B yellow |
| `Cluster` | Grouped mixed values | #4EC9B0 teal / #E5C07B yellow |
| `Variant` | Any type at run time | #4EC9B0 teal / #E5C07B yellow |
| `Waveform` | Time-series data with timing info | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Array Size` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Build Array` | Built-in function | Combine values into an array | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Concatenate Strings` | Built-in function | Join text | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Format Into String` | Built-in function | Build formatted text | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Index Array` | Built-in function | Read one element | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Mean` | Built-in function | Average of an array | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Tick Count` | Built-in function | Milliseconds since start | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Wait (ms)` | Built-in function | Pause execution | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.vi`, `.lvproj`, `.ctl` |
| Encoding | Binary project files, not text |
| Comment | Free labels on the diagram |
| Tooling | LabVIEW, TestStand, VeriStand |
| Version control | Binary diffs — a real pain point |

## Part 7 — What the machine actually runs

LabVIEW compiles the block diagram to machine code for the target: Windows, a real-time Linux target, or an FPGA bitstream. Numeric types are explicit and fixed (DBL is IEEE-754, I32 is two's complement), and the FPGA target supports fixed-point (`FXP`) so an exact decimal can be guaranteed on hardware without a floating-point unit.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Numeric palette` | Add, subtract, multiply, divide, compound arithmetic |
| `Comparison palette` | Equal, greater, less, select |
| `String palette` | Concatenate, format into string, scan from string |
| `Array palette` | Index, build, reshape, sort, search |
| `Cluster palette` | Bundle, unbundle, bundle by name |
| `File I/O palette` | Open, read, write, close, TDMS, spreadsheet |
| `Timing palette` | Wait, tick count, elapsed time |
| `Dialog palette` | One button dialog, prompt, file dialog |
| `Instrument I/O` | VISA read and write, serial, GPIB |
| `Data acquisition (DAQmx)` | Analog and digital input and output |
| `Signal processing` | Filters, FFT, spectral analysis |
| `Connectivity` | TCP, UDP, HTTP, database, .NET |
| `Report generation` | Word and Excel report toolkits |
