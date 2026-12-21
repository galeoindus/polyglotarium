# Verilog / VHDL

## Snapshot
Hardware description languages: you are describing circuits, not writing a program. Everything happens in parallel unless you explicitly sequence it; a `for` loop unrolls at elaboration time. Two dialects per language: Verilog/SystemVerilog and VHDL-93/2008. Simulation is your only realistic debugging tool.

## Commands
```bash
# Verilog / SystemVerilog (Icarus, Verilator, commercial sims)
iverilog -g2012 -o sim tb.v design.v && vvp sim
verilator --lint-only -Wall design.v
verilator --binary --timing tb.sv -o simobj
# VHDL (GHDL)
ghdl -a --std=08 design.vhd tb.vhd && ghdl -e tb && ghdl -r tb --vcd=wave.vcd
# synthesis
yosys -p "read_verilog design.v; synth; stat"
```

## The defects that matter
| Defect | Shows as | Fix |
|---|---|---|
| **Latch inferred** | works in sim, wrong/glitchy in hardware | every combinational branch assigns every output (`default:` in `case`, complete `if/else`) |
| Blocking (`=`) in a sequential block | simulation/synthesis mismatch, races | `<=` (non-blocking) in `always_ff`/clocked processes |
| Non-blocking (`<=`) in a combinational block | simulation-only value | `=` in `always_comb` |
| Missing sensitivity list | sim differs from synthesis | `always_comb`/`always @(*)` (Verilog), `process(all)` (VHDL) |
| Multiple drivers on one signal | X in simulation, contention in hardware | one driver per signal; use a mux |
| Width mismatch | silent truncation | explicit widths, `-Wall`/lint |
| Unsigned/signed mix | wrong comparison | `$signed`, `signed`/`unsigned` casts |
| Clock domain crossing without synchroniser | metastability, rare field failures | 2-flop synchroniser, or an async FIFO |
| Reset not asserted asynchronously when needed | startup in an unknown state | `always_ff @(posedge clk or negedge rst_n)` |
| `initial` block in synthesised logic | works in sim, not in hardware | testbench only |
| Combinational loop | sim hangs, synthesis error | break the loop |
| Testbench with no clock | nothing happens | generate the clock explicitly |
| Race between two `always` blocks on one variable | nondeterministic | one driver, or handshake |

## Debugging
Waveforms are the debugger: dump VCD/FSDB (`$dumpfile`/`$dumpvars`, or `--vcd`) and look at the signal at the failing cycle. `$display`/`report` with `$time` for event ordering. `$assert`/SVA assertions catch protocol violations as they happen. Verilator's `--lint-only -Wall` and GHDL's `-Wbinding`-style checks catch most width and latch issues statically. Bisect by disabling blocks until the symptom disappears.

## Error decoder
`Latch inferred for signal` → an incomplete combinational assignment. `X` in simulation → uninitialised register or multiple drivers. `Port width mismatch` → an explicit width bug. `Signal 'x' has multiple drivers` → two assignments. `Simulation timeout` → a clock not toggling or a deadlock in a handshake. Full table: `../core/error-message-decoder.md`.

## Review checklist
1. No inferred latches: every combinational path assigns every output.
2. `<=` in clocked blocks, `=` in combinational blocks; never mixed.
3. One driver per signal.
4. All widths explicit; lint (`verilator --lint-only -Wall`) clean.
5. Reset strategy documented and consistent; CDC crossings synchronised.
6. Testbench has a clock, a reset, timeouts, and self-checking assertions.
7. Simulation and synthesis both run, and the resource report is reviewed.
8. `initial` blocks only in testbenches.
