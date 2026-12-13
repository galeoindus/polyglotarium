# Verilog

**एक नज़र में (हिंदी):** हार्डवेयर डिज़ाइन की भाषा — कोड चिप के अंदर सर्किट बन जाता है। FPGA और ASIC की दुनिया।

| | |
|---|---|
| पहला रिलीज़ | 1984 (Verilog-XL); SystemVerilog standard 2005+ — Phil Moorby, Gateway Design Automation |
| Paradigm | Hardware description: modules, concurrent assignments, event-driven simulation |
| Typing | Static with four-state logic (0, 1, X, Z) and bit widths |
| Memory | Describes wires and registers, not software memory |
| File extension | `.v, .sv, .svh, .vhd (VHDL)` |
| Current version | IEEE 1800-2023 (SystemVerilog) |
| TIOBE, Dec 2026 | not ranked separately (SystemVerilog at 0.18%) |

## 1. What it is and where it is used

Verilog describes digital circuits: modules with ports, combinational logic with `assign`, and sequential logic with clocked `always` blocks. Everything runs in parallel, which is the mental shift for software developers.

**Used for:** FPGA development, ASIC design, chip verification (UVM testbenches), embedded hardware, teaching digital electronics.

## 2. Syntax foundations

```verilog
module billing #(parameter GST_BPS = 1800) (
    input  logic [15:0] amount,
    output logic [17:0] total
);
    // total = amount * (1 + 18%) = amount * 118 / 100
    assign total = (amount * (16'd10000 + GST_BPS)) / 16'd10000;
endmodule
```

`assign` is continuous combinational logic. `always_ff @(posedge clk)` describes registers. Bit widths matter: `[15:0]` is a 16-bit bus. Blocks execute concurrently, not top to bottom.

## 3. Syntax highlighting — this language's tokens

How Verilog source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Verilog | Colour |
|---|---|---|
| Keyword | `module, input, output, logic` | #569CD6 blue / #C678DD purple |
| Control keyword | `always, if, case, posedge` | #C586C0 mauve / #C678DD purple |
| String | `"string"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `16'd10000` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `assign` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `module` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amount` | #9CDCFE light blue / #E06C75 red |
| Operator | `<=` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Literals carry width and base (`16'd10000`, `4'b1010`) and are a distinct token — misreading the width is a common bug. `<=` means non-blocking assignment, not comparison.

## 4. Strengths

- Industry standard for digital design and verification.
- Concurrent semantics map naturally onto hardware.
- Huge tool ecosystem from all major EDA vendors.
- SystemVerilog adds classes and assertions for verification.
- Open-source toolchains exist (Verilator, Yosys, Icarus).

## 5. Weaknesses and traps

- Not a software language — writing software logic in it produces broken hardware.
- Easy to write code that simulates but does not synthesise.
- Verification is often more work than design.
- Tool licences are extremely expensive.
- Steep learning curve for software engineers.

## 6. Common mistakes

- Using blocking `=` where non-blocking `<=` is needed in clocked logic.
- Incomplete sensitivity lists causing simulation/synthesis mismatch.
- Latch inference from an incomplete `if`/`case`.
- Ignoring clock domain crossings and metastability.
- Mismatched bit widths causing silent truncation.

## 7. Best practices in 2026

- Use SystemVerilog with `logic`, `always_ff`, `always_comb`.
- Write self-checking testbenches; add assertions (SVA).
- Lint with Verilator and synthesise early to catch unsynthesizable code.
- Handle clock domain crossings with proper synchronisers.
- Version control testbenches alongside RTL; run regressions in CI.
- Document timing assumptions and constraints (SDC).

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Simulators | Verilator, Questa, VCS, Xcelium, Icarus |
| Synthesis | Vivado, Quartus, Yosys, Design Compiler |
| Verification | UVM, cocotb (Python), SVA |
| Formal | SymbiYosys, JasperGold |
| Boards | Xilinx, Intel/Altera, Lattice, open FPGA toolchains |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Verilog idiom: modules, concurrency, clocked vs combinational logic | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you design or verify digital hardware, FPGAs or ASICs.
- **Avoid when:** any software task — the semantics are fundamentally different.
- **Compared with:** VHDL is the other major HDL, stricter and more verbose; Chisel and Amaranth generate HDL from Scala and Python.
