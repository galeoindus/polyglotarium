# Verilog / VHDL

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Concurrent hardware description; 4-state logic (`0`, `1`, `X`, `Z`); Verilog/SystemVerilog is loosely typed and implicitly sized, VHDL is strongly typed (`std_logic`, `numeric_std`) |
| Runtime or VM | No VM — an event-driven simulator with delta cycles during design, a clocked circuit in hardware |
| Package and build tool | `iverilog`/`verilator` + Makefile and a filelist; VHDL `ghdl` or `nvc`; synthesis `yosys`, Vivado, Quartus |
| Test runner | A testbench run by `vvp`, `ghdl -r` or `nvc -r`; `cocotb` for Python-driven testbenches |
| Linter | `verilator --lint-only -Wall`; `verible-verilog-lint`; GHDL/NVC elaboration warnings |
| Formatter | `verible-verilog-format` (Verilog/SV); `vsg` (VHDL Style Guide) |
| Debugger | Waveform viewer (`gtkwave`, `surfer`) over a VCD/FST dump; `verilator --gdb` on the C++ model |
| Profiler | Synthesis and static timing reports — Fmax, LUT/FF/BRAM/DSP counts, power |

## Snapshot

You are describing a circuit, not writing a program: every `assign` and every `always` block is a piece of hardware that exists simultaneously, and the only sequencing is what a clock imposes. Values carry four states, and `X` (unknown) and `Z` (high-impedance) are meaningful — a design that works in simulation because `X` happened to behave like a `0` will fail in silicon. There are three distinct phases and beginners conflate them: elaboration (parameters resolved, `generate` expanded, loops unrolled), simulation (event-driven, delta cycles, your testbench), and synthesis (the tool infers gates, flops, memories and DSPs from a synthesizable subset). Concurrency is real and total — two `always` blocks driving one signal is contention, not a race you can win — and clock domain crossings are the one place where correctness cannot be proven by simulation alone. It is used today for FPGA-based acceleration, ASIC RTL, high-speed interfaces, DSP pipelines, and the verification models around all of those.

## Project structure

```
rtl/
  top.sv                    synthesizable design only, one module per file
  fifo.sv
  pkg/bus_pkg.sv            SystemVerilog packages: typedefs, enums, localparams
  vhdl/top.vhd              VHDL sources kept in their own tree, own library
tb/
  tb_top.sv                 testbench — never synthesized, never in rtl/
  models/                   behavioural models: RAM, PHY, external device
  assertions/               SVA bind files
constraints/
  top.xdc                   clocks, I/O delays, false paths — one per target
synth/
  build.tcl                 Vivado/Quartus batch script
  filelist.f                source order for tools that care (iverilog)
sim/
  Makefile                  one target per testbench, VCD/FST output
scripts/
  lint.sh
docs/
  block diagram, register map
```

Beginners put the testbench in `rtl/`, and it then gets synthesized (or silently breaks the build because of `$display` and `initial`). Second slip: no `filelist.f`, so source order is baked into a shell command and packages are compiled after the files that import them. Third: one flat directory mixing VHDL and Verilog, which forces `ghdl` and `iverilog` to share a working library they cannot share — keep them in separate trees with separate library directories.

## Toolchain

```bash
# create a project: no scaffolder, just directories and a filelist
mkdir -p rtl tb sim constraints synth && printf 'rtl/pkg/bus_pkg.sv\nrtl/fifo.sv\nrtl/top.sv\n' > synth/filelist.f

# install the open-source toolchain
sudo apt install iverilog verilator ghdl gtkwave
pip install cocotb                       # Python-driven testbenches

# build / elaborate (compile is not a separate step from elaboration)
iverilog -g2012 -o sim/top.vvp -s tb_top tb/tb_top.sv -f synth/filelist.f
verilator --binary --timing -j 4 --top-module tb_top -o sim/top_sim \
  tb/tb_top.sv -f synth/filelist.f
ghdl -a --std=08 rtl/vhdl/*.vhd tb/tb_top.vhd && ghdl -e --std=08 tb_top
nvc --std=2008 -a rtl/vhdl/*.vhd tb/tb_top.vhd && nvc -e tb_top

# run
vvp sim/top.vvp
./sim/top_sim
ghdl -r --std=08 tb_top --vcd=sim/wave.vcd --stop-time=100us
nvc -r --wave=sim/wave.fst tb_top
gtkwave sim/wave.vcd

# test (self-checking testbenches plus cocotb)
make -C sim test
cocotb-config --version && make SIM=icarus          # with a cocotb Makefile

# lint / type-check: lint IS the type check in this domain
verilator --lint-only -Wall -Wno-fatal --top-module top rtl/*.sv
verible-verilog-lint rtl/*.sv
ghdl -a --std=08 rtl/vhdl/top.vhd                   # elaboration warnings

# format
verible-verilog-format --inplace rtl/top.sv
vsg -f rtl/vhdl/top.vhd --fix

# package: synthesize, then place and route
yosys -p "read_verilog -sv rtl/fifo.sv rtl/top.sv; synth -top top; stat"
vivado -mode batch -source synth/build.tcl -nojournal -log synth/build.log
quartus_sh --flow compile top

# debug
verilator --binary --timing --trace-fst --gdbbt -o sim/dbg tb/tb_top.sv -f synth/filelist.f
verilator --gdb --binary --timing -o sim/dbg2 tb/tb_top.sv -f synth/filelist.f
# formal, for the properties simulation will not reach
sby -f prop.sby
```

## Idioms that matter

- **Put `` `default_nettype none `` at the top of every Verilog file.** It turns a typo'd signal name from a silent 1-bit wire into a compile error, which is the single highest-value line in the language.
- **`<=` in clocked blocks, `=` in combinational blocks, never mixed in one block.** Non-blocking assignment models a flop's simultaneous update; blocking assignment in a clocked block creates an order-dependent simulation that will not match synthesis.
- **Use `always_comb`/`always_ff` (SystemVerilog) or `process(all)` (VHDL-2008).** The tool derives the sensitivity list, so a forgotten signal cannot silently desynchronise simulation from hardware.
- **One driver per signal, from one block.** Two `always` blocks writing one register is a `MULTIDRIVEN` error in lint and contention in silicon; resolve with a mux inside a single block.
- **`localparam` for every width, never a literal.** `localparam int W = 32;` makes a width change one edit instead of a hunt, and lint stops flagging truncation.
- **`unique case` when the cases are truly exclusive, `casez`/`casex` only with a written reason.** `casex` treats `X` as don't-care, which hides the exact bugs you need simulation to find.
- **VHDL: use `ieee.numeric_std` and nothing else.** `std_logic_arith` and `std_logic_unsigned` are non-standard vendor libraries whose operators disagree with each other and with synthesis.
- **VHDL: `rising_edge(clk)`, not `clk'event and clk = '1'`.** The latter also fires on an `X` or `Z` to `1` transition, so a glitchy or uninitialised clock produces extra edges.
- **Synchronise every crossing with two flops, and never pass a multi-bit bus through them.** Bits arrive on different cycles, so multi-bit values need gray coding or an async FIFO with a handshake.
- **One reset style for the whole design: asynchronous assert, synchronous deassert.** Mixed styles produce `SYNCASYNCNET` warnings and flops that leave reset on different cycles.
- **Assertions belong in the RTL, not only the testbench.** An SVA property on a handshake fires at the cycle the protocol was violated, which is worth a thousand waveform scrolls.
- **Keep `initial`, `#delay`, `real` and unbounded `while` out of RTL.** They simulate and do not synthesize (with the FPGA exception that `initial` sets power-on register values on some vendors, and nothing on ASIC).

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Inferred latch | Works in simulation, fails or glitches in hardware; synthesis warns "inferring latch" | Assign every output on every path: `default:` in `case`, complete `if/else`, default values at the top of the block |
| Blocking assignment in a clocked block | Simulation/synthesis mismatch, or a shift register that shifts in one cycle | `<=` in `always_ff`; run lint with `BLKSEQ` enabled |
| Non-blocking assignment in a combinational block | A one-delta-delayed value; simulation-only behaviour | `=` in `always_comb`; lint `COMBDLY` |
| Missing sensitivity list | Simulation disagrees with synthesis after an edit | `always_comb` / `process(all)` |
| Multiple drivers on one signal | `X` in simulation, contention in hardware | One driver; move the mux inside that block |
| Implicit width truncation | A counter that wraps at 16 instead of 1024 | Explicit widths everywhere, `verilator -Wall` (`WIDTH`), `localparam` for sizes |
| Signed/unsigned mix | A comparison that is false for negative values | `$signed()` in Verilog, `signed`/`unsigned` casts in `numeric_std` |
| Unsynchronised CDC | Rare field failures, metastability, no simulation symptom | Two-flop synchroniser per bit; gray code or async FIFO for buses |
| Multi-bit bus through a 2FF synchroniser | Torn values that appear once in a million cycles | Gray coding, handshake, or an async FIFO |
| Combinational loop | Simulator hangs or settles on an arbitrary value; `UNOPTFLAT` | Break the loop with a register |
| `initial` block in synthesizable RTL | Simulates; the ASIC comes up in an unknown state | Reset-driven initialisation; `initial` in testbenches only |
| Non-synthesizable construct | Simulates perfectly, synthesis errors or drops it | `#delay`, `real`, `$random`, unbounded loops out of RTL |
| Testbench with no clock or no timeout | The run hangs and nobody notices | Explicit clock generator plus a watchdog `$fatal` after N cycles |
| Testbench sampling race | Checks fail or pass depending on simulator | Sample with `@(posedge clk)` then read, and drive with non-blocking assignments |
| Wrong `downto`/`to` range | A null range or a reversed bus, silently | Match the port's direction exactly; lint the range |
| Asynchronous reset deasserted asynchronously | Flops leave reset on different cycles, first-cycle corruption | Async assert, synchronous deassert |
| Mixing `std_logic_arith` and `numeric_std` | Ambiguous operator errors, or silently different results | `numeric_std` only, everywhere |
| Unregistered block RAM read | Distributed RAM instead of BRAM, huge LUT blowup | Register the read data (synchronous read) to infer BRAM |

## Debugging

There is no stack trace. The "debugger" is a waveform and a cycle number, and the closest thing to a breakpoint is `verilator --gdb`, which puts gdb on the generated C++ model so you can break where a signal is assigned.

- `$dumpfile("wave.vcd"); $dumpvars(0, tb_top);` in the testbench, or `--trace-fst` for Verilator, `--vcd=`/`--wave=` for GHDL/NVC; then `gtkwave` or `surfer`. Look at the cycle where the symptom appears and walk backwards.
- `$display("%0t: state=%b cnt=%0d", $time, state, cnt)` with `$time` — the timestamps are what let you align a log with a waveform; `$fatal`, `$error` and `$warning` carry severity and stop or continue the run.
- `verilator --lint-only -Wall -Wno-fatal` first, always: `LATCH`, `WIDTH`, `MULTIDRIVEN`, `BLKSEQ`, `UNOPTFLAT` and `CASEINCOMPLETE` catch the majority of defects statically, before a single cycle runs.
- `ghdl -r --std=08 tb_top --stop-time=100us` bounds a hanging run; `--assert-level=error` makes assertions fatal.
- Self-checking testbenches: compare against a behavioural model and `$fatal` on mismatch, so a regression is a failing exit code rather than a waveform someone must read.
- `sby -f prop.sby` for formal proof of a small property — the only way to establish "this FIFO never overflows" rather than "it did not overflow in these thousand cycles".
- Bisect by `` `ifdef ``: comment out blocks until the symptom disappears, then re-enable one at a time.
- Synthesis the design and read the resource and timing report — a design that simulates correctly and misses timing is not correct.

The three tells: it simulates but fails in hardware (an inferred latch, an `initial` block, or a `X` that simulation treated as `0`); `X` appears at time zero before any clock edge (an uninitialised register or two drivers on one net); it only fails for the first few cycles after reset (reset polarity, or an asynchronous deassert that releases flops on different cycles).

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `%Warning-LATCH: Latch inferred for signal` | A combinational block does not assign an output on every path | Add `default:`/`else`, and assign a default at the top of the block |
| `%Warning-WIDTH: Operator ASSIGNW expects 8 bits ... but 16 bits` | A silent truncation or extension | Size both sides explicitly; use `localparam` widths |
| `%Warning-MULTIDRIVEN: Signal has multiple drivers` | Two blocks assign the same signal | Merge into one block with a mux |
| `%Warning-BLKSEQ: Blocking assignment in sequential block` | `=` inside a clocked `always` | Change to `<=` |
| `%Warning-UNOPTFLAT: Signal unoptimizable: circular combinational logic` | A combinational loop | Insert a register, or check the feedback path |
| `%Warning-CASEINCOMPLETE: Case values incompletely covered` | A `case` with no default and missing states | Add `default:`, or use `unique case` deliberately |
| `%Warning-SYNCASYNCNET: Signal is used as both async set/clear and clocked` | Reset style mixed between blocks | One reset strategy, applied consistently |
| `%Error: Exiting due to N warning(s)` | `-Wall` with fatal warnings | Fix them; do not reach for `-Wno-fatal` in CI |
| `error: Unable to bind wire/reg/memory 'x' in 'tb'` (iverilog) | A signal that does not exist — usually a typo, or a file missing from the filelist | Check the filelist and the port name |
| `[Synth 8-327] inferring latch for variable` (Vivado) | Same latch problem, at synthesis | Complete the assignment paths |
| `bound check failure` / `overflow detected` (GHDL runtime) | An out-of-range index or arithmetic overflow in simulation | It is a real defect; fix the range, do not disable checks |
| `signal 'x' has multiple drivers` (VHDL elaboration) | An unresolved type driven from two places | One driver, or use a resolved type with a real resolution function |
| `ERROR: Module 'x' referenced in module 'y' is not part of the design` (Yosys) | A missing source file or wrong `-top` | Add it to the filelist; check `hierarchy -check` |
| `Warning: Wire 'x' is used but has no driver` (Yosys) | A signal read but never assigned | It will be tied to `X`/`0`; fix the driver |

## Performance

In RTL, "performance" means three separate budgets: timing (does the critical path close at the target clock), area (LUTs, flip-flops, block RAM, DSP slices), and power. The cost is almost always the critical path, and it is almost always in wide arithmetic, deep comparator chains, large fan-out nets, or an unregistered path between two modules. Measure with static timing analysis first — `report_timing_summary` in Vivado, `report_timing` in Quartus, `sta` over a Yosys netlist — because a design with no constraints has no measurable performance at all. Then read the utilization report, since a design that is 95% LUTs has a very different problem from one that is 40% LUTs and missing timing.

Wins, in order:

1. **Write the constraints before optimising.** `create_clock -period 10.000 [get_ports clk]` plus input/output delays turns an opinion into a number; without it nothing you do can be evaluated.
2. **Pipeline the critical path.** Inserting one register stage in the longest path is usually worth more than any RTL micro-edit; retiming moves existing registers automatically if the tool supports it.
3. **Register every module boundary.** Inputs and outputs of a module should come from and go to flops, which cuts the paths crossing between blocks.
4. **Map arithmetic onto DSP slices with pipeline registers.** A multiply followed by an adder with no registers in between will not reach the slice's rated frequency.
5. **Infer block RAM with a synchronous read.** A registered read data output is what makes the tool choose BRAM over a LUT-based memory that consumes thousands of LUTs.
6. **Replace priority `if/else` chains with a parallel `case`** when the conditions are mutually exclusive — a priority chain is a cascade of LUTs, a parallel case is one level.
7. **Reduce high fan-out.** A reset or enable driving every flop in the design needs a dedicated buffer tree; replicate the driver rather than letting the router stretch it.
8. **Use a clock enable, not a gated clock.** Gating a clock through logic creates glitches and unroutable clock nets; `if (en) q <= d;` maps to the flop's enable input for free.

The common waste of time is hand-tuning LUT counts and sprinkling `(* keep *)` or `max_fanout` attributes to chase area, when the design is actually failing timing or BRAM-bound. Read the report first: if the block RAM count is the limit, LUT-level tricks change nothing, and if timing fails on one path, area work on the other 90% of the design changes nothing either.

## Security

- **Debug interfaces left enabled in production.** JTAG and the vendor debug bridge can read back internal state, including keys held in registers or BRAM. Fix: disable or permanently fuse off debug in the production bitstream, and verify it on a real device, not in the project settings.
- **Keys in RTL or in the bitstream.** A `localparam` key is extractable from the bitstream, and an unencrypted bitstream is readable off the flash. Fix: key storage in BBRAM or eFuse, encrypted bitstreams with authenticated boot, and no secrets in source.
- **No readback or rollback protection.** An attacker clones the design or loads an older, vulnerable image. Fix: bitstream encryption with authentication and a monotonic version counter enforced by the boot logic.
- **Non-constant-time comparison in hardware.** Comparing a MAC or password with `==` produces a combinational path whose delay depends on the matching prefix, leaking through timing and power. Fix: constant-time comparison, or accumulate the XOR difference and test it once at the end.
- **Glitch and fault injection on security state machines.** A voltage or clock glitch skips a check state because the encoding allows it. Fix: one-hot or otherwise redundant state encoding, explicit illegal-state recovery, and duplicated checks on the critical decision.
- **Unprotected CDC on a security signal.** A lock bit or privilege flag crossing domains without a synchroniser can be sampled in an inconsistent state. Fix: synchronise every crossing, and treat security state as a single handshaked word, never as separate bits.
- **Unvalidated bus master.** A DMA-capable peripheral or an external debug master can write kernel memory. Fix: an IOMMU/MPU in front of every untrusted master, and address-range checks in the interconnect.
- **Unconstrained timing on a security path.** A path that "works" because the router was fast today fails at a different voltage or temperature. Fix: constrain and review the timing of every security-critical path, and do not let `set_false_path` cover one.

## Review checklist

1. Every combinational block assigns every output on every path — no latch, confirmed by `verilator --lint-only -Wall` (`LATCH`, `CASEINCOMPLETE`).
2. `<=` in every clocked block, `=` in every combinational block, never both in one block (`BLKSEQ`, `COMBDLY` clean).
3. One driver per signal; every mux lives inside a single block (`MULTIDRIVEN` clean).
4. All widths come from `localparam`, both sides of every assignment match, and signedness is explicit (`WIDTH`, `WIDTHCONCAT` clean).
5. `` `default_nettype none `` at the top of every Verilog file; no implicit nets.
6. Every clock domain crossing goes through a synchroniser, multi-bit buses use gray code or an async FIFO, and the constraints declare those paths.
7. Reset is consistent across the design (async assert, sync deassert) and every flop that needs a defined power-on value is reset.
8. No `initial`, `#delay`, `real`, `$random` or unbounded loop in synthesizable code; those live in `tb/` only.
9. Testbench has a clock, a reset, a watchdog timeout, and self-checking assertions that fail the run rather than print a warning.
10. VHDL uses `numeric_std` only, `rising_edge(clk)`, `others =>` in every aggregate, and matching `to`/`downto` ranges on every port map.
11. Both simulation and synthesis have been run on this diff, and the resource and timing reports were read — not just "it compiles".
12. Constraints were updated for any new clock, port or crossing introduced by the change.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://standards.ieee.org/standard/1800-2023.html](https://standards.ieee.org/standard/1800-2023.html)
- [https://standards.ieee.org/standard/1076-2019.html](https://standards.ieee.org/standard/1076-2019.html)
