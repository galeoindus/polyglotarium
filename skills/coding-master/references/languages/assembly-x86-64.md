# Assembly (x86-64)

## Snapshot
Human-readable machine code. Registers, memory addressing, calling conventions, flags. Reading it is a routine skill for debugging optimised builds, reverse engineering and performance work; writing it is rare and should be justified. AT&T syntax (GNU) puts the source first; Intel syntax puts the destination first — check which you are reading.

## Commands
```bash
gcc -S -O2 -masm=intel file.c -o file.s     # compiler output as Intel syntax
objdump -d -M intel ./binary                 # disassemble
objdump -d -S -M intel ./binary              # with source interleaved (needs -g)
gdb ./binary  →  disassemble /m main, x/16i $pc, info registers, si, ni
perf annotate                                # hot instructions per source line
nasm -f elf64 file.asm && ld file.o -o file
gdb -ex "layout asm" -ex run ./binary
```

## Reading it: the essentials
- **Registers (SysV AMD64):** arguments `rdi, rsi, rdx, rcx, r8, r9`; return in `rax`; callee-saved `rbx, rbp, r12–r15`; stack pointer `rsp`, frame pointer `rbp`.
- **Windows x64:** `rcx, rdx, r8, r9` + shadow space on the stack — a different convention.
- `mov`, `lea` (address arithmetic, often used for multiply-by-constant), `add/sub`, `imul`, `idiv` (uses `rdx:rax`), `cmp` + `jcc`, `test` + `jz/jnz`, `call`/`ret`, `push`/`pop`.
- **Flags:** `cmp a, b` sets flags; `je/jne/jl/jg/jb/ja` branch on them. Signed vs unsigned jump names differ (`jl` vs `jb`).
- **Function prologue:** `push rbp; mov rbp, rsp; sub rsp, N`. Epilogue: `leave; ret`.
- **Optimised code has no frame pointer** (`-fomit-frame-pointer`) — you cannot rely on a clean stack walk; use CFI/unwind info.
- **The PLT/GOT:** `call printf@plt` is an indirect call through the global offset table — a dynamically linked function.

## Top defects (when writing or reviewing assembly)
| Defect | Shows as | Fix |
|---|---|---|
| Stack misalignment before a call | crash inside SSE code (`movaps` fault) | 16-byte alignment at the call site |
| Clobbering a callee-saved register | corruption in the caller | save/restore `rbx, rbp, r12–r15` |
| Wrong operand order (AT&T vs Intel) | inverted logic | check the syntax mode first |
| Signed vs unsigned branch | wrong comparison for negatives | `jl` vs `jb` deliberately |
| `idiv` with `rdx` not set | garbage or `SIGFPE` | `cqo`/`cdq` before dividing |
| Forgetting `red zone` rules | signal handlers corrupt the stack | do not use `[rsp-128]` in a handler |
| Assuming a register survives a call | value changes silently | the ABI says it does not |
| `mov` vs `lea` for addresses | wrong value | `lea` for addresses, `mov` for contents |

## Debugging
`layout asm` + `layout regs` in gdb with `si`/`ni` and `x/16i $pc`. Set a breakpoint on an address (`b *0x401136`). Watch memory (`x/8xg $rsp`), watch a register (`display/i $pc`). `perf annotate` maps hot instructions to source lines — the fastest way to see what the compiler actually did. For a crash, `info registers` plus `bt` gives the faulting address; `x/i $pc` shows the instruction.

## Performance
Look for: loads/stores that could be vectorised, a `call` in a hot loop (function call overhead, unless inlined), unaligned memory access, false sharing (two hot variables on one cache line), branch mispredictions (`perf stat -e branch-misses`), and dependency chains that could be reordered. Realistically: let the compiler do it, and verify with `perf annotate` before hand-writing anything.

## Review checklist
1. ABI respected: callee-saved registers preserved, stack aligned.
2. Correct syntax mode (AT&T vs Intel) stated and consistent.
3. Signedness of comparisons and jumps matches the data.
4. No reliance on registers or flags across a `call`.
5. Hand-written assembly justified by a measurement, and covered by tests.
6. Portable fallback path exists for other architectures.
7. Commented per block: what the code does, not what each mnemonic is.
8. Verified with the sanitizers and a debugger, not only by inspection.
