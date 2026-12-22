# Verilog / VHDL

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Concurrent hardware description; 4-state logic (`0`, `1`, `X`, `Z`). Verilog/SystemVerilog is loosely typed and implicitly sized; VHDL is strongly typed and resolved (`std_logic`, `numeric_std`) |
| Standards | Verilog-2005 (IEEE 1364-2005), SystemVerilog (IEEE 1800-2023), VHDL-2008 (IEEE 1076-2008), VHDL-2019 (IEEE 1076-2019) |
| Runtime or VM | No VM. An event-driven simulator with delta cycles during design; a clocked circuit in hardware |
| Package and build tool | `iverilog`/`verilator` plus a Makefile and a filelist; VHDL `ghdl` or `nvc`; synthesis `yosys`, Vivado, Quartus |
| Test runner | A testbench run by `vvp`, `ghdl -r` or `nvc -r`; `cocotb` for Python-driven testbenches |
| Linter | `verilator --lint-only -Wall`; `verible-verilog-lint`; GHDL/NVC elaboration warnings |
| Formatter | `verible-verilog-format` for Verilog/SV; `vsg` (VHDL Style Guide) |
| Debugger | Waveform viewer (`gtkwave`, `surfer`) over VCD/FST; `verilator --gdb` on the generated C++ model |
| Profiler | Synthesis and static timing reports — Fmax, WNS, LUT/FF/BRAM/DSP counts, power |
| Release cadence | No release train. Tool versions matter: Verilator 5.x, GHDL 6.x, NVC 1.23.x, Icarus 13.x as of late 2026 |
| Where it is used | FPGA acceleration and prototyping, ASIC RTL, high-speed interfaces (PCIe, Ethernet, DDR), DSP pipelines, and the verification models around all of those |
| Source files | `.v` (Verilog), `.sv`/`.svh` (SystemVerilog), `.vhd`/`.vhdl` (VHDL); one module or entity-architecture pair per file |

## Snapshot

You are describing a circuit, not writing a program. Every `assign` and every `always` block is a piece of hardware that exists simultaneously, and the only sequencing is what a clock imposes. Values carry four states, and `X` (unknown) and `Z` (high impedance) are meaningful: a design that "works" in simulation because `X` happened to behave like `0` fails in silicon.

Three phases are routinely conflated:

- **Elaboration** — parameters resolved, `generate` expanded, `for` loops unrolled, instances bound. This is where a width or a port mismatch is caught.
- **Simulation** — event-driven, delta-cycled, driven by your testbench. Time is a number you choose; ordering is defined by the scheduler.
- **Synthesis** — the tool infers gates, flops, memories and DSP slices from a *subset* of the language. A construct that simulates perfectly can synthesise into something else entirely, or nothing.

Concurrency is total. Two `always` blocks driving one signal is contention, not a race you can win. Clock-domain crossings are the one place where correctness cannot be established by simulation alone, no matter how long you run it.

The two languages are not dialects of each other. SystemVerilog won the verification market (UVM, constrained-random, assertions) and is now where most new RTL is written. VHDL retains strong support in European defence, aerospace and telecom programmes, where its type system and explicit port maps are treated as a safety property rather than a nuisance. Mixed-language projects are normal, through a simulator that supports both.

## The two languages, side by side

| Concern | Verilog / SystemVerilog | VHDL |
|---|---|---|
| Top-level unit | `module` with a port list | `entity` (interface) plus `architecture` (body) |
| Types | `wire`, `logic`, `reg`, `bit`, packed/unpacked arrays, `struct` (SV) | `std_logic`, `std_logic_vector`, `unsigned`/`signed`, records, arrays |
| Arithmetic | built-in operators on any width; signedness by `$signed`/`$unsigned` | only via `ieee.numeric_std` (`to_unsigned`, `resize`, `+`, `*`) |
| Assignment | `=` blocking, `<=` non-blocking, `assign` continuous | `<=` signal (scheduled), `:=` variable (immediate), concurrent `<=` outside a process |
| Combinational block | `always_comb` / `always @(*)` | `process(all)` |
| Sequential block | `always_ff @(posedge clk)` | `process(clk)` with `if rising_edge(clk)` |
| Parameterisation | `parameter` / `localparam`, `#(...)` | `generic`, `generic map` |
| Generate | `generate`/`endgenerate`, `for`, `if` | `for ... generate`, `if ... generate` |
| Verification | classes, `rand`, constraints, SVA, UVM, DPI | PSL or VHDL-2008 assertions, OSVVM, UVVM, VUnit |
| Failure mode | silent width truncation, implicit nets, latch inference | type mismatch at elaboration, range reversal, ambiguous operator |
| Strength | terseness, ecosystem, verification power | strong typing, explicit interfaces, tool longevity |

Choose by what the team will maintain for a decade, not by taste: SystemVerilog if you need UVM or constrained-random verification; VHDL if the programme's reviewers, tooling and safety case already speak it. Writing new RTL in Verilog-2005 in 2026 is a choice to forgo `always_ff`, `logic` and interfaces for no benefit.

## Verilog and SystemVerilog

What actually matters in the language, in the order it bites:

- **`wire` is a net, `reg` is a variable, `logic` is either.** In SystemVerilog, declare everything `logic` and let the tool complain if a signal is driven from two places. Never declare a `reg` and assign it with `assign`.
- **Widths are explicit and implicit truncation is silent.** `logic [7:0] a; logic [15:0] b; assign a = b;` truncates the top eight bits without a word of complaint unless lint is on.
- **Signedness is a property of the expression, not the variable.** `logic signed [7:0] x;` plus `x < 0` works, but `x < 8'd0` is an unsigned comparison because the literal is unsigned. `$signed()` and `$unsigned()` are casts you will need.
- **Part-selects and indexed parts**: `bus[7:0]`, `bus[i +: 8]` (ascending), `bus[i -: 8]` (descending). The `+:` form is the one that survives a parameterised base.
- **`generate` is elaboration, not runtime.** `for (genvar i = 0; i < N; i++)` unrolls at elaboration; a `for` inside `always_comb` is a runtime loop that the synthesiser unrolls into parallel hardware.
- **Interfaces and `modport`** (SV) group a bundle of signals with directions; they remove the twenty-port module header and the port-map mistakes that come with it.
- **`$clog2`, `$bits`, `$size`** are elaboration-time functions; use them instead of hand-computed constants.
- **Packages** (`package bus_pkg; ... endpackage`) hold typedefs, enums and `localparam`s, imported with `import bus_pkg::*;`. Compile order matters: the package must be compiled before anything that imports it, which is what a filelist is for.
- **`typedef enum logic [1:0] {IDLE, RUN, DONE} state_t;`** gives you a state type the waveform viewer and the linter both understand, instead of bare `2'b01`.

## VHDL

- **Entity is the interface, architecture is the implementation**, and one entity can have several architectures (`rtl`, `behavioural`, `sim`) selected at elaboration. That separation is the reason large VHDL codebases age well.
- **`std_logic` is a resolved type with nine values** (`'U'`, `'X'`, `'0'`, `'1'`, `'Z'`, `'W'`, `'L'`, `'H'`, `'-'`); two drivers on one signal resolve by the resolution function rather than by contention. `'U'` (uninitialised) is distinct from `'X'` and appears at time zero — a useful diagnostic.
- **Use `ieee.numeric_std` and nothing else.** `std_logic_arith`, `std_logic_unsigned` and `std_logic_signed` are non-standard vendor libraries whose operators disagree with each other and with synthesis. `numeric_std` gives `unsigned`, `signed`, `to_unsigned`, `to_signed`, `resize`, and the arithmetic operators.
- **`rising_edge(clk)`**, not `clk'event and clk = '1'`. The latter also fires on an `X` or `Z` to `1` transition, so a glitchy or uninitialised clock produces extra edges.
- **`process(all)`** (VHDL-2008) derives the sensitivity list; a hand-written list that misses a signal desynchronises simulation from synthesis.
- **Ranges are explicit and directional**: `(7 downto 0)` for a bus, `(0 to 7)` for an array. Mixing them in a port map produces a null range or a reversed bus, and it is silent.
- **Aggregates need `others`**: `(others => '0')`, and named association `(clk => clk, rst => rst_n)` in port maps — positional maps break the day someone inserts a port.
- **`generic` is the parameter mechanism**; `generic map (WIDTH => 32, DEPTH => 16)` at instantiation. VHDL-2008 allows generics of type `integer`, `boolean`, `string`, `real` and `time`, plus package generics.
- **`severity` levels on `assert`** (`note`, `warning`, `error`, `failure`) let a testbench fail the run instead of printing a line; `--assert-level=error` makes them fatal in GHDL.

## Simulation versus synthesis

The synthesizable subset is smaller than the language, and the gap is where careers are made.

| Construct | Simulates | Synthesizes |
|---|---|---|
| `always_ff`/`always_comb`, `assign`, `generate` | yes | yes, to flops, LUTs, muxes |
| `initial` block | yes | FPGA: often sets power-on register values; ASIC: no |
| `#10` delay, `wait for` | yes | no — ignored or rejected |
| `$display`, `$fatal`, `$random` | yes | no |
| `real`, `time`, unbounded `while` | yes | no |
| `force`/`release`, hierarchical references | yes | no |
| `casex` | yes | yes, but masks `X` and hides bugs |
| File I/O (`$fopen`, `textio`) | yes | no |
| Assertions (SVA/PSL) | yes | no — stripped, or bound in formal only |

Two consequences worth internalising. First, a testbench and the RTL it tests must be in different directories with different filelists, because nothing in `tb/` is allowed near a synthesis run. Second, "it simulates" proves nothing about hardware: an inferred latch, an uninitialised register or a `casex` that swallowed an `X` all simulate cleanly.

Verilator adds a wrinkle: it is a **2-state** simulator by default. `X` does not exist unless you ask for it, so a design that depends on `X` propagation to expose an uninitialised state will look fine. `--x-assign` and `--x-initial` control the behaviour, and `-Wno-fatal` is not the answer; read the warnings.

## Testbenches

A testbench is a module with no ports that instantiates the DUT, generates a clock, applies stimulus and *checks*. The difference between a testbench and a demo is the checking: a self-checking bench fails the run with `$fatal`, so a regression is an exit code rather than a waveform somebody must read.

Rules that remove whole classes of flakiness:

- **Drive on one clock edge, sample on the other.** Drive stimulus at `negedge`, sample at `posedge`, or the reverse — but never both in the same task, and never `#1` after a clock edge as a "fix".
- **Always have a clock, a reset and a watchdog.** `initial begin #(CLK_PERIOD*10000); $fatal(1, "timeout"); end` turns a hang into a failure.
- **Reset for a few cycles before anything else**, and check the reset state explicitly rather than assuming it.
- **Compare against a behavioural model, not against constants**, for anything with state (a FIFO, a cache, a CRC).
- **Print a single `PASS` line and `$finish`**; a bench that ends by running out of stimulus is a bench that silently passed.
- **Use `cocotb` when the checking logic is easier in Python** — a queue, a randomiser, a reference model from a library. It drives any of the simulators above through VPI.

## Timing and constraints

Timing is a budget, not a feeling. Four numbers decide whether a design works:

- **Setup slack** — data arrives before the next clock edge by more than the setup time plus clock uncertainty. Negative slack means the path is too slow.
- **Hold slack** — data does not change too soon after the edge. Negative hold slack is worse than setup: it cannot be fixed by slowing the clock.
- **Fmax** — the frequency at which the worst setup path closes. `1000 / (period - WNS)` gives the achievable number.
- **WNS/TNS** — worst negative slack and total negative slack across all paths; a design with WNS 0 and TNS 0 closes.

Without constraints there is no timing analysis at all, and a synthesis report that says nothing is not a pass.

```tcl
# Vivado XDC: one clock, I/O timing, and a declared asynchronous crossing
create_clock -name clk -period 10.000 [get_ports clk]
set_clock_uncertainty 0.150 [get_clocks clk]
set_input_delay  -clock clk 2.000 [get_ports {din[*]}]
set_output_delay -clock clk 2.000 [get_ports {dout[*]}]
set_clock_groups -asynchronous -group [get_clocks clk] -group [get_clocks clk_axi]
set_max_delay -datapath_only -from [get_cells cdc_sync_reg*] -to [get_cells cdc_meta_reg*] 2.000
```

```tcl
# SDC equivalent for a generic flow (yosys/OpenSTA, Quartus)
create_clock -name clk -period 10.000 [get_ports clk]
set_false_path -from [get_ports rst_n]
set_max_delay 2.0 -datapath_only -from [get_pins cdc_sync_reg*/C] -to [get_pins cdc_meta_reg*/D]
```

Rules: constrain every clock including generated ones (`create_generated_clock`), never use `set_false_path` to silence a real path, and declare each CDC with `set_clock_groups -asynchronous` *plus* `set_max_delay -datapath_only`. Asynchronous reset deassert must be synchronised per clock domain, or flops leave reset on different cycles.

## Project structure

```text
rtl/
  top.sv                    synthesizable design only, one module per file
  fifo.sv
  pkg/bus_pkg.sv            SystemVerilog packages: typedefs, enums, localparams
  vhdl/top.vhd              VHDL sources in their own tree with their own library
tb/
  tb_sync_fifo.sv           testbench — never synthesized, never in rtl/
  models/                   behavioural models: RAM, PHY, external device
  assertions/               SVA bind files
constraints/
  top.xdc                   clocks, I/O delays, false paths — one per target
synth/
  build.tcl                 Vivado/Quartus batch script
  filelist.f                source order for tools that care (iverilog, yosys)
sim/
  Makefile                  one target per testbench, VCD/FST output
scripts/lint.sh
docs/                       block diagram, register map
```

Three structural mistakes. The testbench in `rtl/`, where it gets synthesised or breaks the build with `$display` and `initial`. No `filelist.f`, so compile order lives in a shell command and packages compile after the files that import them. And one flat directory mixing VHDL and Verilog, which forces `ghdl` and `iverilog` to share a working library they cannot share — separate trees, separate library directories.

## Toolchain

```bash
# create: no scaffolder, just directories and a filelist
mkdir -p rtl tb sim constraints synth
printf 'rtl/pkg/bus_pkg.sv\nrtl/sync_fifo.sv\nrtl/top.sv\n' > synth/filelist.f

# install the open-source toolchain
sudo apt install iverilog verilator ghdl gtkwave
pip install cocotb

# elaborate / compile
iverilog -g2012 -o sim/tb.vvp -s tb_sync_fifo tb/tb_sync_fifo.sv -f synth/filelist.f
verilator --binary --timing -j 4 --top-module tb_sync_fifo -o sim/tb_sim \
  tb/tb_sync_fifo.sv -f synth/filelist.f
ghdl -a --std=08 rtl/vhdl/*.vhd tb/tb_top.vhd && ghdl -e --std=08 tb_top
nvc --std=2008 -a rtl/vhdl/*.vhd tb/tb_top.vhd && nvc -e tb_top

# run
vvp sim/tb.vvp
./sim/tb_sim
ghdl -r --std=08 tb_top --vcd=sim/wave.vcd --stop-time=100us
nvc -r --wave=sim/wave.fst tb_top
gtkwave sim/wave.vcd &

# lint / type-check: lint IS the type check in this domain
verilator --lint-only -Wall -Wno-fatal --top-module top rtl/*.sv
verible-verilog-lint rtl/*.sv
ghdl -a --std=08 rtl/vhdl/top.vhd

# format
verible-verilog-format --inplace rtl/top.sv
vsg -f rtl/vhdl/top.vhd --fix

# synthesize, then place and route
yosys -p "read_verilog -sv rtl/sync_fifo.sv rtl/top.sv; synth -top top; stat"
vivado -mode batch -source synth/build.tcl -nojournal -log synth/build.log
quartus_sh --flow compile top

# debug and formal
verilator --binary --timing --trace-fst --gdbbt -o sim/dbg tb/tb_sync_fifo.sv -f synth/filelist.f
sby -f prop.sby
```

GHDL 6.0 (March 2026) added initial VHDL-2019 support behind `--std=19`; `--std=08` remains the safe default for RTL. NVC 1.23.1 implements almost all of IEEE 1076-2008 and is faster on large designs; GHDL has the better synthesis story through `ghdl --synth`.

## Common tasks, with code

### A synthesizable FIFO

```systemverilog
`default_nettype none

module sync_fifo #(
  parameter int unsigned WIDTH = 8,
  parameter int unsigned DEPTH = 16
) (
  input  logic             clk,
  input  logic             rst_n,
  input  logic             wr_en,
  input  logic [WIDTH-1:0] wr_data,
  output logic             full,
  input  logic             rd_en,
  output logic [WIDTH-1:0] rd_data,
  output logic             empty
);

  localparam int unsigned  PTRW    = $clog2(DEPTH);
  localparam logic [PTRW:0] DEPTH_C = (PTRW + 1)'(DEPTH);

  logic [WIDTH-1:0] mem [DEPTH];
  logic [PTRW-1:0]  wr_ptr, rd_ptr;
  logic [PTRW:0]    count;

  assign full    = (count == DEPTH_C);
  assign empty   = (count == '0);
  assign rd_data = mem[rd_ptr];      // asynchronous read: distributed RAM, not BRAM

  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      wr_ptr <= '0;
      rd_ptr <= '0;
      count  <= '0;
    end else begin
      if (wr_en && !full) begin
        mem[wr_ptr] <= wr_data;
        wr_ptr      <= wr_ptr + 1'b1;
      end
      if (rd_en && !empty) begin
        rd_ptr <= rd_ptr + 1'b1;
      end
      case ({wr_en && !full, rd_en && !empty})
        2'b10:   count <= count + 1'b1;
        2'b01:   count <= count - 1'b1;
        default: count <= count;
      endcase
    end
  end

endmodule

`default_nettype wire
```

Note what makes it correct: one `always_ff` driving all three registers (so no `MULTIDRIVEN`), `count` widened to `PTRW+1` so `full` is representable, every branch assigned (so no latch), widths from `localparam`, and an asynchronous assert with synchronous deassert through the reset synchroniser outside this module.

### A self-checking testbench

```systemverilog
`timescale 1ns/1ps
module tb_sync_fifo;

  localparam int unsigned WIDTH = 8;
  localparam int unsigned DEPTH = 16;
  localparam time CLK_PERIOD = 10ns;

  logic clk = 1'b0;
  logic rst_n = 1'b0;
  logic wr_en = 1'b0;
  logic [WIDTH-1:0] wr_data = '0;
  logic full, empty, rd_en = 1'b0;
  logic [WIDTH-1:0] rd_data;

  sync_fifo #(.WIDTH(WIDTH), .DEPTH(DEPTH)) dut (.*);

  always #(CLK_PERIOD/2) clk = ~clk;

  initial begin
    $dumpfile("sim/tb_sync_fifo.vcd");
    $dumpvars(0, tb_sync_fifo);
  end

  initial begin                       // watchdog
    #(CLK_PERIOD * 2000);
    $fatal(1, "timeout: test did not finish");
  end

  task automatic push(input logic [WIDTH-1:0] d);
    @(negedge clk); wr_en = 1'b1; wr_data = d;
    @(negedge clk); wr_en = 1'b0;
  endtask

  task automatic pop(output logic [WIDTH-1:0] d);
    @(negedge clk); rd_en = 1'b1; d = rd_data;
    @(negedge clk); rd_en = 1'b0;
  endtask

  initial begin : main
    logic [WIDTH-1:0] got;
    repeat (3) @(negedge clk);
    rst_n = 1'b1;
    @(negedge clk);
    if (!empty) $fatal(1, "empty not asserted after reset");

    for (int i = 0; i < DEPTH; i++) push(i[WIDTH-1:0]);
    @(negedge clk);
    if (!full) $fatal(1, "full not asserted after %0d writes", DEPTH);

    for (int i = 0; i < DEPTH; i++) begin
      pop(got);
      if (got !== i[WIDTH-1:0]) $fatal(1, "data mismatch: expected %0d got %0d", i, got);
    end
    @(negedge clk);
    if (!empty) $fatal(1, "empty not asserted after drain");

    $display("PASS: %0d words in order", DEPTH);
    $finish;
  end

endmodule
```

`!==` rather than `!=` so an `X` on the bus is a failure and not a pass. Stimulus changes at `negedge`, the DUT samples at `posedge`, and `pop` reads `rd_data` while `rd_en` is high but before `rd_ptr` advances — the standard race-free pattern.

### The same block in VHDL

```vhdl
library ieee;
  use ieee.std_logic_1164.all;
  use ieee.numeric_std.all;

entity pulse_stretch is
  generic (
    CLKS : positive := 8
  );
  port (
    clk    : in  std_logic;
    rst    : in  std_logic;
    tick_i : in  std_logic;
    busy_o : out std_logic
  );
end entity pulse_stretch;

architecture rtl of pulse_stretch is
  signal count : unsigned(15 downto 0) := (others => '0');
  signal busy  : std_logic := '0';
begin

  busy_o <= busy;

  process (clk) is
  begin
    if rising_edge(clk) then
      if rst = '1' then
        count <= (others => '0');
        busy  <= '0';
      elsif count /= 0 then
        count <= count - 1;
        if count = 1 then
          busy <= '0';
        end if;
      elsif tick_i = '1' then
        count <= to_unsigned(CLKS - 1, count'length);
        busy  <= '1';
      end if;
    end if;
  end process;

end architecture rtl;
```

Every signal assigned on every path inside the clocked process, `to_unsigned` with an explicit length, and no `std_logic_arith` anywhere. A VHDL testbench drives it with a clock process and `wait for`:

```vhdl
  stimulus : process is
  begin
    rst <= '1'; tick_i <= '0';
    wait for 100 ns;
    rst <= '0';
    wait until rising_edge(clk);
    tick_i <= '1';
    wait until rising_edge(clk);
    tick_i <= '0';
    for i in 1 to 3 loop
      wait until rising_edge(clk);
    end loop;
    assert busy_o = '1' report "busy dropped early" severity failure;
    wait for 200 ns;
    assert busy_o = '0' report "busy stuck high" severity failure;
    report "PASS" severity note;
    std.env.stop;
  end process;
```

### An assertion that belongs in the RTL

```systemverilog
  property p_req_acked;
    @(posedge clk) disable iff (!rst_n) req |-> ##[0:4] ack;
  endproperty
  assert property (p_req_acked) else $error("req without ack within 5 cycles");
```

A protocol assertion fires on the cycle the protocol broke, which is worth a thousand waveform scrolls. Bind it to the DUT with `bind` so it lives in `tb/assertions/` and never reaches synthesis.

## Idioms that matter

- **`` `default_nettype none `` at the top of every Verilog file.** It turns a typo'd signal name from a silent 1-bit wire into a compile error — the highest-value line in the language. Restore with `` `default_nettype wire `` at the end for the tools that need it.
- **`<=` in clocked blocks, `=` in combinational blocks, never both in one block.** Non-blocking assignment models a flop's simultaneous update; blocking assignment in a clocked block produces an order-dependent simulation that will not match synthesis.
- **`always_comb`/`always_ff` (SV) or `process(all)` (VHDL-2008).** The tool derives the sensitivity list, so a forgotten signal cannot desynchronise simulation from hardware.
- **One driver per signal, from one block.** Two `always` blocks writing one register is `MULTIDRIVEN` in lint and contention in silicon; resolve with a mux inside a single block.
- **`localparam` for every width, never a literal.** `localparam int unsigned W = 32;` makes a width change one edit and stops lint flagging truncation.
- **`unique case` when the cases are truly exclusive; `casez`/`casex` only with a written reason.** `casex` treats `X` as don't-care, which hides exactly the bugs simulation exists to find.
- **VHDL: `numeric_std` only, `rising_edge(clk)`, `others =>` in every aggregate, named port maps.** Four rules that eliminate most VHDL elaboration failures.
- **Synchronise every crossing with two flops, and never pass a multi-bit bus through them.** Bits arrive on different cycles; multi-bit values need gray coding or an async FIFO with a handshake.
- **One reset style for the whole design: asynchronous assert, synchronous deassert.** Mixed styles produce `SYNCASYNCNET` warnings and flops that leave reset on different cycles.
- **Keep `initial`, `#delay`, `real` and unbounded `while` out of RTL.** They simulate and do not synthesise, with the FPGA exception that `initial` sets power-on register values on some vendors and nothing at all on ASIC.
- **Register module outputs.** A module whose outputs come straight from LUTs exports its critical path across the hierarchy, where retiming and floorplanning cannot help.
- **Use a clock enable, not a gated clock.** `if (en) q <= d;` maps to the flop's enable input for free; gating the clock through logic creates glitches and unroutable clock nets.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Inferred latch | Works in simulation, glitches in hardware; synthesis warns "inferring latch" | Assign every output on every path: `default:` in `case`, complete `if/else`, defaults at the top of the block |
| Blocking assignment in a clocked block | Simulation/synthesis mismatch, or a shift register that shifts in one cycle | `<=` in `always_ff`; lint with `BLKSEQ` enabled |
| Non-blocking assignment in a combinational block | A one-delta-delayed value; simulation-only behaviour | `=` in `always_comb`; lint `COMBDLY` |
| Missing sensitivity list | Simulation disagrees with synthesis after an edit | `always_comb` / `process(all)` |
| Multiple drivers on one signal | `X` in simulation, contention in hardware | One driver; move the mux inside that block |
| Implicit width truncation | A counter that wraps at 16 instead of 1024 | Explicit widths everywhere, `verilator -Wall` (`WIDTH`), `localparam` for sizes |
| Signed/unsigned mix | A comparison that is false for negative values | `$signed()` in Verilog, `signed`/`unsigned` casts in `numeric_std` |
| Unsynchronised CDC | Rare field failures, metastability, no simulation symptom | Two-flop synchroniser per bit; gray code or async FIFO for buses |
| Multi-bit bus through a 2FF synchroniser | Torn values that appear once in a million cycles | Gray coding, handshake, or an async FIFO |
| Combinational loop | Simulator hangs or settles on an arbitrary value; `UNOPTFLAT` | Break the loop with a register |
| `initial` block in synthesizable RTL | Simulates; the ASIC comes up in an unknown state | Reset-driven initialisation; `initial` in testbenches only |
| Testbench with no clock or no timeout | The run hangs and nobody notices | Explicit clock generator plus a watchdog `$fatal` after N cycles |
| Testbench sampling race | Checks pass or fail depending on the simulator | Sample after `@(posedge clk)` and drive with non-blocking assignments, or drive at `negedge` |
| Wrong `downto`/`to` range | A null range or a reversed bus, silently | Match the port's direction exactly; lint the range |
| Asynchronous reset deasserted asynchronously | Flops leave reset on different cycles; first-cycle corruption | Async assert, synchronous deassert |
| Mixing `std_logic_arith` and `numeric_std` | Ambiguous operator errors, or silently different results | `numeric_std` only, everywhere |
| Unregistered block RAM read | Distributed RAM instead of BRAM; huge LUT blowup | Register the read data (synchronous read) to infer BRAM |

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `%Warning-LATCH: Latch inferred for signal` | A combinational block does not assign an output on every path | Add `default:`/`else`, and assign a default at the top of the block |
| `%Warning-WIDTH: Operator ASSIGNW expects 8 bits ... but 16 bits` | A silent truncation or extension | Size both sides explicitly; use `localparam` widths |
| `%Warning-MULTIDRIVEN: Signal has multiple drivers` | Two blocks assign the same signal | Merge into one block with a mux |
| `%Warning-BLKSEQ: Blocking assignment in sequential block` | `=` inside a clocked `always` | Change to `<=` |
| `%Warning-UNOPTFLAT: Signal unoptimizable: circular combinational logic` | A combinational loop | Insert a register, or check the feedback path |
| `%Warning-CASEINCOMPLETE: Case values incompletely covered` | A `case` with no default and missing states | Add `default:`, or use `unique case` deliberately |
| `%Error: Exiting due to N warning(s)` | `-Wall` with fatal warnings | Fix them; do not reach for `-Wno-fatal` in CI |
| `error: Unable to bind wire/reg/memory 'x' in 'tb'` (iverilog) | A signal that does not exist — usually a typo, or a file missing from the filelist | Check the filelist and the port name |
| `[Synth 8-327] inferring latch for variable` (Vivado) | The same latch problem, at synthesis | Complete the assignment paths |
| `bound check failure` / `overflow detected` (GHDL runtime) | An out-of-range index or arithmetic overflow in simulation | It is a real defect; fix the range, do not disable checks |
| `signal 'x' has multiple drivers` (VHDL elaboration) | An unresolved type driven from two places | One driver, or a resolved type with a real resolution function |
| `ERROR: Module 'x' referenced in module 'y' is not part of the design` (Yosys) | A missing source file or wrong `-top` | Add it to the filelist; check `hierarchy -check` |

## Debugging

There is no stack trace. The debugger is a waveform and a cycle number, and the closest thing to a breakpoint is `verilator --gdb`, which puts gdb on the generated C++ model so you can break where a signal is assigned.

- `$dumpfile("wave.vcd"); $dumpvars(0, tb_top);` in the testbench, or `--trace-fst` for Verilator, `--vcd=`/`--wave=` for GHDL/NVC; then `gtkwave` or `surfer`. Find the cycle where the symptom appears and walk backwards.
- `$display("%0t: state=%b cnt=%0d", $time, state, cnt)` — the timestamp is what aligns a log with a waveform. `$fatal`, `$error` and `$warning` carry severity and stop or continue the run.
- `verilator --lint-only -Wall -Wno-fatal` first, always: `LATCH`, `WIDTH`, `MULTIDRIVEN`, `BLKSEQ`, `UNOPTFLAT` and `CASEINCOMPLETE` catch most defects statically, before a single cycle runs.
- `ghdl -r --std=08 tb_top --stop-time=100us` bounds a hanging run; `--assert-level=error` makes assertions fatal.
- `sby -f prop.sby` for a formal proof of a small property — the only way to establish "this FIFO never overflows" rather than "it did not overflow in these thousand cycles".
- Bisect with `` `ifdef ``: comment out blocks until the symptom disappears, then re-enable one at a time.
- Synthesise and read the resource and timing report. A design that simulates correctly and misses timing is not correct.

Three tells: it simulates but fails in hardware (an inferred latch, an `initial` block, or an `X` that simulation treated as `0`); `X` appears at time zero before any clock edge (an uninitialised register or two drivers on one net); it fails only for the first few cycles after reset (reset polarity, or an asynchronous deassert that releases flops on different cycles).

## Performance

In RTL, performance means three separate budgets: timing (does the critical path close at the target clock), area (LUTs, flip-flops, block RAM, DSP slices) and power. The cost is almost always the critical path, and it is almost always in wide arithmetic, deep comparator chains, large fan-out nets, or an unregistered path between two modules. Measure with static timing analysis first — `report_timing_summary` in Vivado, `report_timing` in Quartus, `sta` over a Yosys netlist — because a design with no constraints has no measurable performance at all. Then read utilisation: a design at 95% LUTs has a very different problem from one at 40% LUTs that misses timing.

Wins, in order:

1. **Write the constraints before optimising.** `create_clock -period 10.000 [get_ports clk]` plus I/O delays turns an opinion into a number; without it nothing you do can be evaluated.
2. **Pipeline the critical path.** One register stage in the longest path is usually worth more than any RTL micro-edit; retiming moves existing registers automatically if the tool supports it.
3. **Register every module boundary.** Inputs and outputs should come from and go to flops, which cuts the paths crossing between blocks.
4. **Map arithmetic onto DSP slices with pipeline registers.** A multiply followed immediately by an adder will not reach the slice's rated frequency.
5. **Infer block RAM with a synchronous read.** A registered read data output is what makes the tool choose BRAM over a LUT-based memory that consumes thousands of LUTs.
6. **Replace priority `if/else` chains with a parallel `case`** when conditions are mutually exclusive — a priority chain is a LUT cascade, a parallel case is one level.
7. **Reduce high fan-out.** A reset or enable driving every flop needs a buffer tree; replicate the driver rather than letting the router stretch it.

The common waste of time is hand-tuning LUT counts and sprinkling `(* keep *)` or `max_fanout` attributes to chase area while the design actually fails timing or is BRAM-bound. Read the report first: if block RAM is the limit, LUT tricks change nothing.

## Verification and CI

A regression that nobody runs is a regression that does not exist. The minimum useful CI for an RTL repo:

```bash
#!/usr/bin/env bash
set -euo pipefail
verilator --lint-only -Wall --top-module top rtl/*.sv        # static, seconds
verible-verilog-lint rtl/*.sv
make -C sim test                                             # all testbenches, exit code decides
yosys -q -p "read_verilog -sv rtl/*.sv; hierarchy -check -top top; synth -top top; stat"
sby -f prop.sby                                              # bounded proof of the key property
```

Layers worth having, cheapest first: lint on every push; every self-checking testbench on every push with a timeout; coverage collection (`verilator --coverage`, `--coverage-line`, `--coverage-toggle`) so you know what the tests do not touch; formal proofs for FIFO depth, handshake liveness and state-machine reachability; and a synthesis run on every push so a non-synthesizable construct fails in CI rather than in the lab. `cocotb` testbenches plug into the same `make test` through `SIM=verilator` or `SIM=ghdl`, which keeps one entry point for everything.

## Security

Treat RTL as part of the device's security boundary, not merely as functional logic. Start with a threat model for the design's assets, trust boundaries, boot/configuration path, bus masters, DMA-capable blocks, debug/test ports and lifecycle states. Verify that secret-bearing signals cannot flow into non-secure interfaces, that privilege and access-control checks are enforced in the hardware path, and that reset or error recovery cannot expose a partially initialized secure state.

Production debug access must be deliberate: document JTAG, boundary-scan, trace and test-mode behavior; ensure lifecycle controls or authenticated authorization protect interfaces that expose internal state; and test that debug restrictions remain effective after reset, update and fault conditions. Review the bitstream/IP supply chain, synthesis constraints and generated netlists as well as the RTL source. A simulation pass cannot prove resistance to probing, fault injection, power/EM side channels or malicious modifications introduced after synthesis; those require physical-design, implementation and hardware-security testing.

For security-sensitive blocks, combine assertions and formal properties with simulation, coverage review and implementation-level checks. Track confidentiality (where secrets can propagate), integrity (who can change protected state), and availability (whether malformed traffic can deadlock or starve the design). Record assumptions explicitly; an assertion that depends on an unconstrained environment is not a security proof.

Sources: [NIST IR 8532 — device and component supply-chain security](https://nvlpubs.nist.gov/nistpubs/ir/2025/NIST.IR.8532.pdf), [NIST SP 800-193 — platform firmware resiliency](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-193.pdf), [OWASP IoT Security Verification Standard — hardware platform requirements](https://github.com/OWASP/IoT-Security-Verification-Standard-ISVS/blob/master/en/V5-Hardware_Platform_Requirements.md).

## Review checklist

1. Every combinational block assigns every output on every path — no latch, confirmed by `verilator --lint-only -Wall` (`LATCH`, `CASEINCOMPLETE` clean).
2. `<=` in every clocked block, `=` in every combinational block, never both in one block (`BLKSEQ`, `COMBDLY` clean).
3. One driver per signal; every mux lives inside a single block (`MULTIDRIVEN` clean).
4. All widths come from `localparam`, both sides of every assignment match, and signedness is explicit (`WIDTH` clean).
5. `` `default_nettype none `` at the top of every Verilog file; no implicit nets.
6. Every clock-domain crossing goes through a synchroniser, multi-bit buses use gray code or an async FIFO, and the constraints declare those paths.
7. Reset is consistent across the design (async assert, sync deassert) and every flop that needs a defined power-on value is reset.
8. No `initial`, `#delay`, `real`, `$random` or unbounded loop in synthesizable code; those live in `tb/` only.
9. Testbench has a clock, a reset, a watchdog timeout, and self-checking assertions that fail the run rather than print a warning.
10. VHDL uses `numeric_std` only, `rising_edge(clk)`, `others =>` in every aggregate, and matching `to`/`downto` ranges on every port map.
11. Both simulation and synthesis have been run on this diff, and the resource and timing reports were read — not just "it compiles".
12. Constraints were updated for any new clock, port or crossing introduced by the change.

## Clock-domain crossing, in detail

Everything else in this file can be caught by a simulator. CDC cannot. Metastability is a physical probability, not a logic state, and no amount of simulation time establishes that a crossing is safe — only a synchroniser plus a constraint does.

**Single bit: two flops, nothing else on the net.**

```systemverilog
module cdc_bit_sync (
  input  logic clk_dst,
  input  logic rst_dst_n,
  input  logic d_async,
  output logic q_sync
);
  (* ASYNC_REG = "TRUE" *) logic meta, sync;   // Xilinx: keep both in one slice, no retiming
  // Quartus equivalent: (* altera_attribute = "-name SYNCHRONIZER_IDENTIFICATION FORCED_IF_ASYNCHRONOUS" *)

  always_ff @(posedge clk_dst or negedge rst_dst_n) begin
    if (!rst_dst_n) begin
      meta <= 1'b0;
      sync <= 1'b0;
    end else begin
      meta <= d_async;
      sync <= meta;
    end
  end

  assign q_sync = sync;
endmodule
```

Two flops give a mean time between failures that is exponential in the settling time available: `MTBF = exp(t_settle / tau) / (T0 * f_clk * f_data)`. `tau` and `T0` are process constants from the vendor's library, so the useful version of that formula is the vendor's CDC report, not a hand calculation. Three flops are for very fast destination clocks or very high toggle rates; a third flop costs one cycle and nothing else, which is why safety-critical flows specify it.

**Multi-bit: never bit-by-bit.** Two flops per bit does not synchronise a bus. Bit 0 and bit 7 arrive on different cycles and the receiver samples a value that never existed — a torn word, once in millions of cycles, and invisible to every test you will write.

Three legitimate options, in order of preference:

1. **Gray code, when only one bit changes per increment.** A counter crossing a domain as gray code is safe with two flops per bit, because at most one bit is in flight at any edge. Convert back to binary in the destination domain:

```systemverilog
  // source domain: gray-coded pointer, one bit changes per increment
  assign gray_src = (bin_src >> 1) ^ bin_src;
  // destination domain: two flops per bit, then decode
  always_ff @(posedge clk_dst) begin
    gray_meta <= gray_src;
    gray_sync <= gray_meta;
  end
  assign bin_dst = gray_to_bin(gray_sync);   // prefix XOR, combinational
```

2. **A handshake, for arbitrary data at low rate.** Toggle a request bit, synchronise it, capture the bus in the destination domain once the request is seen, then toggle an acknowledge bit back. The bus is stable for many cycles around the capture, so it does not need synchronising — only the single control bit does.

```systemverilog
  // source: hold data stable, toggle req, wait for ack_sync
  always_ff @(posedge clk_src or negedge rst_src_n) begin
    if (!rst_src_n) begin
      req <= 1'b0; data_reg <= '0;
    end else if (send && !busy) begin
      data_reg <= payload;      // stable until ack returns
      req      <= ~req;
    end
  end
  assign busy = (req != ack_sync);
```

3. **An asynchronous FIFO, for streams.** Dual-port memory with gray-coded read and write pointers, each synchronised into the other domain, and full/empty computed from the pointer comparison. Write this once per organisation or instantiate the vendor's FIFO IP; a hand-rolled async FIFO with a wrong `full` condition is a silent data-loss bug that only appears at full bandwidth.

**Reset is a crossing too.** Asynchronous assert, synchronous deassert, per destination clock:

```systemverilog
module reset_sync (
  input  logic clk, input logic arst_n, output logic srst_n
);
  (* ASYNC_REG = "TRUE" *) logic [1:0] sync;
  always_ff @(posedge clk or negedge arst_n) begin
    if (!arst_n) sync <= 2'b00;
    else         sync <= {sync[0], 1'b1};
  end
  assign srst_n = sync[1];
endmodule
```

**Constrain every crossing, and check the report.** `set_clock_groups -asynchronous` stops the tool from trying to time two unrelated clocks against each other; `set_max_delay -datapath_only` on the synchroniser input bounds the routing so the data arrives well inside one destination period. Then read the CDC report — `report_cdc` in Vivado, the Timing Analyzer CDC view in Quartus — and confirm every crossing is either synchronised or explicitly waived with a written reason. A waiver without a reason in the commit message is how a metastability bug ships.

## Formal verification and property checking

Simulation shows that a design works for the cycles you ran. Formal shows that a property holds for all reachable states, or gives you a counterexample trace where it does not. For FIFO depth, handshake liveness, state-machine reachability and arbiter fairness, formal is both cheaper and stronger than a testbench.

**The property belongs in the RTL's own file or a bound file, not in the testbench.** Concurrent assertions (SVA) evaluate on every clock, not only when the bench happens to check.

```systemverilog
module fifo_props #(parameter int unsigned DEPTH = 16) (
  input logic clk, rst_n,
  input logic wr_en, full, rd_en, empty,
  input logic [$clog2(DEPTH):0] count
);
  default clocking cb @(posedge clk); endclocking
  default disable iff (!rst_n);

  // safety: never write when full, never read when empty
  p_no_overflow: assert property (wr_en |-> !full);
  p_no_underflow: assert property (rd_en |-> !empty);

  // safety: count stays in range — this is the property a hand-rolled FIFO breaks
  p_count_range: assert property (count <= DEPTH);

  // liveness-ish: after a write to an empty FIFO, it is no longer empty next cycle
  p_write_visible: assert property ((wr_en && empty && !full) |=> !empty);

  // covers: prove the interesting states are reachable at all
  c_full:  cover property (full);
  c_empty: cover property (empty);

  // environment assumption: the bench or the real upstream never drives both at once
  a_exclusive: assume property (!(wr_en && rd_en));
endmodule
```

```systemverilog
// bind it to the DUT so it lives in tb/assertions/ and never reaches synthesis
bind sync_fifo fifo_props #(.DEPTH(DEPTH)) u_props (.*);
```

**Running it with SymbiYosys.** One `.sby` file per property set, checked into the repo:

```ini
[tasks]
prove
cover

[options]
prove: mode prove
cover: mode cover
depth: 30

[engines]
smtbmc

[script]
read -formal rtl/pkg/bus_pkg.sv
read -formal rtl/sync_fifo.sv
read -formal tb/assertions/fifo_props.sv
prep -top sync_fifo
```

```bash
sby -f fifo.sby            # writes fifo_prove/ and fifo_cover/ with logs and a VCD on failure
```

`mode bmc` checks only up to `depth`; `mode prove` adds temporal induction, which proves unbounded behaviour when it succeeds and is inconclusive when it does not. Start at `depth: 20` and raise it — a counterexample at depth 3 is a real bug, an inconclusive proof at depth 200 is a sign the property needs an invariant (`assume` on unreachable states, or a helper assertion that constrains the search).

**Other checks worth wiring up:**

- **Equivalence.** `equiv_make gold.v gate.v equiv; equiv_simple; equiv_status -assert` in Yosys proves a rewritten or retimed netlist is functionally identical to the original. This is how you accept an optimisation pass or a manual pipelining change.
- **Mutation coverage** with `mcy`: it flips bits in the RTL and reports which mutations your properties fail to catch. A design with 60% mutation coverage has properties that look thorough and are not.
- **GHDL with PSL** for VHDL: `ghdl -a --std=08 --psl rtl/fifo.vhd` and put the property in a comment, `-- psl assert always (wr_en -> not full);`, then `ghdl -r --psl tb_top`. VHDL-2008 also has native `assert` with `severity` and `--assert-level=error` to make a failure fatal.
- **Verilator** supports a useful subset of SVA with `--assert`; if it rejects a property, that is a hint the property uses a construct the tool cannot check, not that it is wrong. Keep the full set for a four-state simulator.

The rule that keeps this honest: every property you write must be able to fail. A `cover property` that never hits and an assertion that passes on an empty trace are both evidence of nothing. Check the cover counters before you trust the proof.

## Interfaces, buses and protocol structure

A twenty-signal port list repeated at every instantiation is where port-map bugs live. SystemVerilog interfaces name the bundle once, and `modport` fixes the direction per role.

```systemverilog
interface axis_if #(parameter int unsigned W = 32) (input logic clk, input logic rst_n);
  logic [W-1:0] tdata;
  logic         tvalid;
  logic         tready;
  logic         tlast;

  modport source (output tdata, tvalid, tlast, input tready, input clk, input rst_n);
  modport sink   (input  tdata, tvalid, tlast, output tready, input clk, input rst_n);

  // protocol rules live with the bundle
  property p_valid_stable;
    @(posedge clk) disable iff (!rst_n) (tvalid && !tready) |=> (tvalid && $stable(tdata));
  endproperty
  assert property (p_valid_stable) else $error("tdata changed while stalled");
endinterface
```

```systemverilog
module axis_passthrough #(parameter int unsigned W = 32) (
  axis_if.sink   s,
  axis_if.source m
);
  assign m.tdata  = s.tdata;
  assign m.tvalid = s.tvalid;
  assign m.tlast  = s.tlast;
  assign s.tready = m.tready;
endmodule
```

The valid/ready rules that make a stream protocol work, and that lint and formal both check:

- **A source must not wait for `tready` to assert `tvalid`.** A combinatorial path from ready to valid turns the whole chain into one long combinational loop through every stage.
- **A sink may wait for `tvalid` before asserting `tready`**, but the ready path must still be registerable; a sink that computes ready from deep state creates a long path back to every upstream source.
- **Data must stay stable while `tvalid && !tready`.** This is the assertion above, and it is the one a stall-and-retry implementation always breaks.
- **`tlast` travels with the data**, never generated independently, or a packet boundary lands on the wrong beat.

When the ready path is the critical path, insert a register slice. The one-entry skid below is the standard AXI register slice: it breaks both the forward valid/data path and the backward ready path, at the cost of one cycle of latency and one beat of storage.

```systemverilog
module axis_reg_slice #(parameter int unsigned W = 32) (
  input  logic clk, rst_n,
  input  logic [W-1:0] s_tdata, input logic s_tvalid, output logic s_tready,
  output logic [W-1:0] m_tdata, output logic m_tvalid, input logic m_tready
);
  logic [W-1:0] buf_data;
  logic         buf_valid, buf_ready;

  assign s_tready = buf_ready;
  assign m_tvalid = s_tvalid | buf_valid;
  assign m_tdata  = buf_valid ? buf_data : s_tdata;

  always_ff @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      buf_valid <= 1'b0;
      buf_data  <= '0;
      buf_ready <= 1'b1;
    end else if (m_tready) begin
      buf_ready <= 1'b1;                      // downstream took the beat, slot free
    end else if (s_tvalid && !buf_valid) begin
      buf_data  <= s_tdata;                   // downstream stalled, capture the beat
      buf_valid <= 1'b1;
      buf_ready <= 1'b0;
    end else if (buf_valid) begin
      buf_ready <= 1'b0;
    end
  end
endmodule
```

The bypass on `m_tdata` (`buf_valid ? buf_data : s_tdata`) is what makes it a one-beat buffer rather than a two-beat FIFO, and it is the line reviewers miss: without it the slice adds a cycle to every beat and halves throughput on a full-rate stream.

For anything bigger than a stream — AXI4, AHB, PCIe — the bundle belongs in a package of interfaces plus a set of protocol assertions bound into every instantiation, and the transaction-level checking belongs in a UVM agent or a `cocotb` scoreboard. Re-implementing the protocol checker per testbench is how two teams disagree about what "correct" means.

## Style and conventions

RTL is read far more often than written, and it is read by people debugging a board at 2 a.m. Conventions exist to make the shape of the hardware visible in the text.

**Naming.**

- Lower `snake_case` for signals, ports and modules: `wr_ptr`, `sync_fifo`, `axi_reg_slice`. Modules and entities get a short domain prefix so `rg` finds the family (`axis_`, `ddr_`, `crc_`).
- `UPPER_SNAKE` for `parameter` and `localparam` — `WIDTH`, `DEPTH`, `PTRW`. Existing code in this file follows that; keep it consistent within a project rather than converting half of it.
- Active-low signals end in `_n` or `_b`: `rst_n`, `cs_n`. Never `rstn`, never `resetbar`, never `RESET_N` in one file and `rst_n` in the next.
- Clocks are `clk` plus a domain: `clk`, `clk_axi`, `clk_ddr`. A clock named `clock_200m` documents a frequency the tool cannot check; name the domain instead.
- VHDL ports carry direction suffixes when the entity has many: `data_i`, `valid_i`, `ready_o`. It is redundant with the mode and it saves a lookup on every port map.
- `gen_` prefix on `generate` blocks, `u_` on instances, `q`/`d` suffixes on registered output and its input when both exist.

**Layout.**

- One module or entity-architecture pair per file, and the filename matches the module or entity name exactly. `rg -l 'module sync_fifo'` then `rg -l 'sync_fifo'` both work; a file called `utils.sv` containing four modules breaks every tool that assumes otherwise.
- ANSI port lists only, one port per line, grouped with a blank line per logical bundle (clock/reset, then each interface). No `input a, b, c;` lines in the body — that is Verilog-95 style and it is where port-direction typos hide.
- Two-space indent, spaces not tabs, `begin`/`end` on their own lines even for one statement. A single-statement `if` without `begin` is where the latch gets added.
- `` `default_nettype none `` first, `` `default_nettype wire `` last. This one line turns an implicit net from a silent 1-bit wire into a compile error.
- Widths as literals only in testbenches. In RTL, every width is a `localparam`; `8'd0` inside a parameterised module is a bug waiting for the parameter to change.
- Use `'0` and `'1` for fill values in SystemVerilog; they take the width of the assignment target and cannot be truncated.

**Comments and lint.**

- A three-line header on every module: what it does, its latency in cycles, and the reset style. Latency is the number a system integrator needs and the one nobody documents.
- Waive lint with the reason on the same line: `// verilator lint_off WIDTH` … `// verilator lint_on WIDTH`, or `// verilator lint_off WIDTH ; justification: data is sign-extended by design`. A waiver with no reason gets reverted in review.
- Never disable a whole check class project-wide. `-Wno-LATCH` is a decision that latch inference is acceptable, and it never is.
- Comments explain the hardware, not the syntax. `// registered output, one cycle latency` is worth writing; `// assign q to d` is not.

**What to read first in a diff.** The port list (any width or direction change is an interface break), then the reset branch of every `always_ff` (a missing reset on a control register is a power-on bug), then every `if`/`case` for a branch that does not assign its output, then the `localparam` block (a changed width propagates everywhere). A diff that touches only the middle of an `always` block and not the port list or the parameters is usually a one-line fix; one that touches all four needs a full regression.

## Primary sources and version checks

- [Verilator User's Guide](https://verilator.org/guide/latest/)
- [GHDL documentation](https://ghdl.github.io/ghdl/)
- [Icarus Verilog documentation](https://steveicarus.github.io/iverilog/)
- [NVC VHDL compiler and simulator](https://www.nickg.me.uk/nvc/)
- [YosysHQ documentation (Yosys, SBY, MCY)](https://yosyshq.readthedocs.io/)
- [Verible SystemVerilog tools](https://chipsalliance.github.io/verible/)
