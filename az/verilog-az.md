# Verilog — A to Z (complete reference)

**एक नज़र में (हिंदी):** Verilog में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 25 |
| Operators and punctuation | 12 |
| Number / literal forms | 8 |
| Data types | 6 |
| Built-ins listed | 7 |
| Official reference | https://www.isi.edu/~pedro/Teaching/CSCI565-Spring15/Resources/verilog.pdf |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Type / class | #4EC9B0 teal / #E5C07B yellow |

Verilog describes digital circuits: modules with ports, combinational logic with `assign`, and sequential logic with clocked `always` blocks.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `always` | Control keyword | Block that re-runs when signals change | #C586C0 mauve / #C678DD purple |
| `assign` | Keyword | Continuous combinational assignment | #569CD6 blue / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `begin` | Control keyword | Start a block | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Multi-way branch, becomes a decoder | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close a block | #C586C0 mauve / #C678DD purple |
| `endcase` | Control keyword | Close a case | #C586C0 mauve / #C678DD purple |
| `endgenerate` | Control keyword | Close a generate block | #C586C0 mauve / #C678DD purple |
| `endmodule` | Control keyword | Close a module | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `for` | Control keyword | Loop, unrolled at elaboration | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `generate` | Control keyword | Elaborate repeated hardware | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional, becomes a multiplexer | #C586C0 mauve / #C678DD purple |
| `initial` | Control keyword | Block that runs once at time zero | #C586C0 mauve / #C678DD purple |
| `inout` | Modifier / annotation | A bidirectional port | #569CD6 blue / #E06C75 red |
| `input` | Modifier / annotation | A port that receives a signal | #569CD6 blue / #E06C75 red |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `localparam` | Keyword | Module-local constant | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `module` | Keyword | Define a hardware module | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `negedge` | Control keyword | Falling clock edge | #C586C0 mauve / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `output` | Modifier / annotation | A port that drives a signal | #569CD6 blue / #E06C75 red |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `parameter` | Keyword | Compile-time constant | #569CD6 blue / #C678DD purple |
| `posedge` | Control keyword | Rising clock edge | #C586C0 mauve / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `reg` | Type / class | A variable that holds its value | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `task` | Keyword | Declare a task | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `wire` | Type / class | A net, driven continuously | #4EC9B0 teal / #E5C07B yellow |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic, synthesised as hardware | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Logical equality | #D4D4D4 grey / #56B6C2 cyan |
| `===` | Operator | Case equality, includes X and Z | #D4D4D4 grey / #56B6C2 cyan |
| `!= ` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise, each gate costs silicon | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts, free if by a constant | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Blocking assignment, combinational | #D4D4D4 grey / #56B6C2 cyan |
| `<=` | Operator | Non-blocking assignment, sequential | #D4D4D4 grey / #56B6C2 cyan |
| `?` | Operator | Ternary, becomes a multiplexer | #D4D4D4 grey / #56B6C2 cyan |
| `{}` | Operator | Concatenation of buses | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `4'b1010` | Four-bit binary literal | #569CD6 blue / #D19A66 orange |
| `8'hFF` | Eight-bit hexadecimal | #569CD6 blue / #D19A66 orange |
| `16'd10000` | Sixteen-bit decimal | #569CD6 blue / #D19A66 orange |
| `32'sd-1` | Signed decimal | #569CD6 blue / #D19A66 orange |
| `1'b1` | Single bit, one | #569CD6 blue / #D19A66 orange |
| `1'bx` | Unknown value | #569CD6 blue / #D19A66 orange |
| `1'bz` | High impedance | #569CD6 blue / #D19A66 orange |
| `0.18` | Real, simulation only, not synthesisable | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `wire` | Net driven continuously | #4EC9B0 teal / #E5C07B yellow |
| `reg` | Variable holding its value | #4EC9B0 teal / #E5C07B yellow |
| `integer` | 32-bit signed, for testbenches | #4EC9B0 teal / #E5C07B yellow |
| `real / time` | Floating point and time, simulation only | #4EC9B0 teal / #E5C07B yellow |
| `bit vectors` | Declared widths such as [7:0] | #4EC9B0 teal / #E5C07B yellow |
| `array` | Memory or vector array | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `$display` | Built-in function | Print a formatted line | #DCDCAA yellow / #61AFEF blue |
| `$dumpfile / $dumpvars` | Built-in function | Record waveforms | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `$finish` | Built-in function | End the simulation | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `$monitor` | Built-in function | Print when a signal changes | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `$random` | Built-in function | Random number | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `$signed / $unsigned` | Built-in function | Change the interpretation of bits | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `$time` | Built-in function | Current simulation time | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.v`, `.vh` |
| Encoding | ASCII source |
| Comment | `//`, `/* */` |
| Tooling | Icarus Verilog, Verilator, Vivado, Quartus, Questa |
| Model | Concurrent hardware description, not sequential code |

## Part 7 — What the machine actually runs

Verilog is not executed as a program: synthesis turns modules into a netlist of gates and flip-flops, then place-and-route maps that onto the chip, producing a bitstream or a mask set. Every signal has a declared width, so `8'hFF + 1` wraps to zero in eight bits — the single most common hardware bug. `<=` in a clocked block builds flip-flops; `=` there builds something else entirely, which is why the two are never interchangeable.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Gate primitives` | and, or, not, nand, nor, xor, xnor, buf |
| `Continuous assignment` | assign for combinational logic |
| `Procedural blocks` | always, initial, begin/end |
| `Timing controls` | #delay, @(posedge clk), wait |
| `System tasks` | $display, $monitor, $finish, $dumpfile, $dumpvars |
| `File I/O` | $readmemh, $readmemb, $fopen, $fwrite |
| `Parameters` | parameter and localparam for constants |
| `Generate` | generate/endgenerate for repeated hardware |
| `User-defined primitives` | primitive/endprimitive truth tables |
| `Specify blocks` | specify for timing constraints |
