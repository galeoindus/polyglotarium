# SystemVerilog — A to Z (complete reference)

**एक नज़र में (हिंदी):** SystemVerilog में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 28 |
| Operators and punctuation | 12 |
| Number / literal forms | 7 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://standards.ieee.org/ieee/1800/7743/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Modifier / annotation | #569CD6 blue / #E06C75 red |

SystemVerilog adds verification power to Verilog: classes, randomisation, functional coverage, assertions and interfaces.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `always_comb` | Control keyword | Combinational block | #C586C0 mauve / #C678DD purple |
| `always_ff` | Control keyword | Clock-triggered block | #C586C0 mauve / #C678DD purple |
| `always_latch` | Control keyword | Latch inference block | #C586C0 mauve / #C678DD purple |
| `assert` | Keyword | Assert a property | #569CD6 blue / #C678DD purple |
| `assign` | Keyword | Continuous assignment | #569CD6 blue / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `bit` | Type / class | Two-state signal type | #4EC9B0 teal / #E5C07B yellow |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Declare a verification class | #569CD6 blue / #C678DD purple |
| `constraint` | Keyword | Constrain random values | #569CD6 blue / #C678DD purple |
| `covergroup` | Keyword | Define functional coverage | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `endmodule` | Control keyword | Close a module | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `for` | Control keyword | Loop, unrolled at elaboration | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `initial` | Control keyword | Run once at time zero | #C586C0 mauve / #C678DD purple |
| `interface` | Keyword | Bundle signals between modules | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `logic` | Type / class | Four-state signal type | #4EC9B0 teal / #E5C07B yellow |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `modport` | Keyword | Direction view of an interface | #569CD6 blue / #C678DD purple |
| `module` | Keyword | Define a hardware module | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `package` | Keyword | Group declarations | #569CD6 blue / #C678DD purple |
| `posedge / negedge` | Control keyword | Clock edge specification | #C586C0 mauve / #C678DD purple |
| `program` | Keyword | Declare a verification program | #569CD6 blue / #C678DD purple |
| `property` | Keyword | Declare a temporal property | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `rand` | Modifier / annotation | Randomisable field | #569CD6 blue / #E06C75 red |
| `reg` | Type / class | Legacy variable type | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `task` | Keyword | Declare a task | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `wire` | Type / class | Net, driven continuously | #4EC9B0 teal / #E5C07B yellow |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic, synthesised as hardware | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Logical equality | #D4D4D4 grey / #56B6C2 cyan |
| `===` | Operator | Case equality, includes X and Z | #D4D4D4 grey / #56B6C2 cyan |
| `!= !==` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Blocking assignment | #D4D4D4 grey / #56B6C2 cyan |
| `<=` | Operator | Non-blocking assignment, or less-or-equal | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Implication in an assertion | #D4D4D4 grey / #56B6C2 cyan |
| `##` | Operator | Cycle delay in a sequence | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `4'b1010` | Four-bit binary literal | #569CD6 blue / #D19A66 orange |
| `8'hFF` | Eight-bit hexadecimal | #569CD6 blue / #D19A66 orange |
| `16'd10000` | Sixteen-bit decimal | #569CD6 blue / #D19A66 orange |
| `32'sd-1` | Signed decimal | #569CD6 blue / #D19A66 orange |
| `0.18` | Real, for simulation only | #569CD6 blue / #D19A66 orange |
| `'0 / '1` | All zeros or all ones, any width | #569CD6 blue / #D19A66 orange |
| `1step` | One time unit | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `bit` | Two-state signal | #4EC9B0 teal / #E5C07B yellow |
| `logic` | Four-state signal, the default | #4EC9B0 teal / #E5C07B yellow |
| `reg / wire` | Legacy variable and net types | #4EC9B0 teal / #E5C07B yellow |
| `int / integer` | 32-bit signed | #4EC9B0 teal / #E5C07B yellow |
| `byte / shortint / longint` | 8, 16, 64-bit signed | #4EC9B0 teal / #E5C07B yellow |
| `real / shortreal` | 64 and 32-bit floating point | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text, for testbenches | #4EC9B0 teal / #E5C07B yellow |
| `struct / union` | Grouped fields | #4EC9B0 teal / #E5C07B yellow |
| `class` | Verification object | #4EC9B0 teal / #E5C07B yellow |
| `interface` | Bundle of signals | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `$display` | Built-in function | Print a formatted line | #DCDCAA yellow / #61AFEF blue |
| `$dumpvars` | Built-in function | Dump waveforms | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `$finish` | Built-in function | End the simulation | #DCDCAA yellow / #61AFEF blue |
| `$fopen / $fwrite` | Built-in function | Write to a file | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `$monitor` | Built-in function | Print when a value changes | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `$random` | Built-in function | Random number | #DCDCAA yellow / #61AFEF blue |
| `$readmemh` | Built-in function | Load memory from a file | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `$time` | Built-in function | Current simulation time | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.sv`, `.svh`, `.sva` |
| Encoding | ASCII source |
| Comment | `//`, `/* */` |
| Tooling | VCS, Questa, Xcelium, Verilator, Vivado |
| Methodology | UVM for verification |

## Part 7 — What the machine actually runs

SystemVerilog is not compiled to a program: synthesis turns the RTL into a netlist of gates and flip-flops, then place-and-route maps that to the chip. Literals carry an explicit width, so `8'hFF + 1` wraps to zero in eight bits — the single most common hardware bug. `always_ff` with `<=` describes flip-flops; using `=` there silently builds something else.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Verification classes` | class, extends, rand, randc, constraint, new |
| `Assertions` | assert property, assume, cover, sequence, property |
| `Functional coverage` | covergroup, coverpoint, bins, cross |
| `Interfaces` | interface, modport, clocking block |
| `Randomisation` | randomize(), std::randomize, constraints with dist |
| `UVM (methodology)` | uvm_component, uvm_sequence, uvm_driver, uvm_monitor |
| `DPI` | import/export DPI for C interop |
| `Mailboxes and semaphores` | mailbox, semaphore for testbench synchronisation |
| `Packages and imports` | package, import, $unit |
| `SVA system functions` | $rose, $fell, $stable, $past, $sampled |
