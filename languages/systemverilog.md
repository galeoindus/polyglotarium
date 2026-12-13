# SystemVerilog

**एक नज़र में (हिंदी):** Verilog का विस्तार — hardware verification (UVM) और design दोनों के लिए उद्योग मानक।

| | |
|---|---|
| पहला रिलीज़ | 2005 (IEEE 1800) — Accellera, then IEEE (built on Verilog and Superlog) |
| Paradigm | Hardware description plus verification (classes, assertions, coverage) |
| Typing | Static with four-state logic and packed types |
| File extension | `.sv, .svh, .sva` |

## 1. What it is

SystemVerilog adds verification power to Verilog: classes, randomisation, functional coverage, assertions and interfaces. Nearly all modern chip design and verification uses it, usually with the UVM methodology.

**Used for:** ASIC and FPGA design, UVM testbenches, formal property checking, SoC verification, silicon bring-up.

## 2. Syntax at a glance

```systemverilog
module billing #(parameter int GST_BPS = 1800) (
  input  logic [15:0] amount,
  output logic [17:0] total
);
  assign total = (amount * (16'd10000 + GST_BPS)) / 16'd10000;
endmodule
```

`logic` replaces `wire`/`reg`. Interfaces bundle signals; `assert property` states temporal properties; classes with `rand` build constrained-random tests.

## 3. Token colours

| Token | Example in SystemVerilog | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `module, logic, interface` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `16'd10000` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `assign` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `module` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amount` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Design and verification in one language; enormous industry adoption.

**Weak at:** Huge language; simulation-only features can mask synthesis problems; costly tools.

## 5. Use it when

- **Use it when:** you design or verify digital hardware professionally.
- **Avoid when:** software development.

## 6. Ecosystem

Tools: VCS, Questa, Xcelium, Verilator, Vivado, UVM libraries.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
