# Assembly (x86-64)

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative, unstructured, register machine. No types: operand *widths* only (b/w/d/q); signedness is a property of each instruction |
| Runtime or VM | None. An ELF process on the kernel ABI; libc is optional (`_start` + `syscall`) |
| Package and build tool | GNU `as` or NASM plus `ld`; or emit it with `gcc -S`; `make`/CMake to drive the build |
| Test runner | No framework — a C harness comparing against a reference implementation, run from `make check` or `ctest` |
| Linter | None. `objdump`/`readelf` review, and `-Wall -Wextra` on the C side |
| Formatter | None standard |
| Debugger | `gdb` (or `lldb`) — `layout asm`, `layout regs`, `si`/`ni`, `x/16i $pc` |
| Profiler | `perf record` / `perf report` / `perf annotate`; `perf stat` for counters |

## Snapshot

Machine code with names. There is no type system at all — an operand is 1, 2, 4, 8, 16, 32 or 64 bytes wide and whether it is signed depends entirely on which instruction you pick, so `jl` and `jb` read the same flags differently. Memory is a flat address space of bytes; the register file is 16 general-purpose registers, and the stack is just memory addressed by `rsp`, with the ABI imposing the discipline. Concurrency is whatever the kernel gives you — there is no threading model in the language, only shared memory and the atomic instruction prefixes you choose. It is not built and run in any special sense: `as` turns text into an object file, `ld` links it, and the kernel maps it as a process. Today it is read far more often than written — optimised compiler output, crash dumps, sanitizer reports, security research and hot loops the compiler refuses to vectorise.

## Project structure

```
src/
├── kernel.s            # the hand-written part; one file per concern, heavily commented
├── kernel.h            # extern "C" prototypes — the C side never sees assembly
├── main.c              # portable reference path: #ifdef HAVE_AVX2 ... #else scalar
└── Makefile
tests/
├── test_kernel.c       # compares the asm result against the C reference, all edge cases
└── run.sh              # driven by make check / ctest
bench/
└── bench_kernel.c      # the timing harness whose number the commit message quotes
```

Beginners put a block of `asm volatile` inline in the middle of a C function for something a compiler builtin already does better, so it is neither portable nor faster and cannot be tested on its own. They ship no fallback path, so the build fails the first time it meets an arm64 machine or a CPU without the extension. And they forget the `.note.GNU-stack` section, which links the binary with an executable stack.

## Toolchain

```bash
# read what the compiler emits
gcc -O2 -S -masm=intel kernel.c -o kernel.s
gcc -O2 -fverbose-asm -S -masm=intel kernel.c -o -   # with C names in comments

# assemble and link standalone, no libc
as --64 kernel.s -o kernel.o
ld kernel.o -o kernel
# NASM equivalent
nasm -f elf64 kernel.asm -o kernel.o && ld kernel.o -o kernel

# assemble into a normal C build
gcc -c kernel.s -o kernel.o && gcc main.c kernel.o -o app

# disassemble and inspect
objdump -d -M intel app                 # Intel syntax
objdump -d -S -M intel app              # interleaved with source (needs -g)
objdump -d --no-show-raw-insn app       # mnemonic and operands only
readelf -sW app | grep kernel           # symbol table and sizes
readelf -n app                          # notes: GNU property, IBT, shadow stack
# which of these instructions are actually in the binary
grep -o -E 'avx2|avx512f|bmi2' /proc/cpuinfo | sort -u   # can this CPU run it

# test
make check      # or: cc -O2 tests/test_kernel.c kernel.o -o t && ./t
# the harness that proves the assembly, not the one that proves the C
cc -g -O1 -fsanitize=address,undefined tests/test_kernel.c kernel.o -o t && ./t
# compare your loop against the compiler's version of the same source
objdump -d -M intel --disassemble=vec_add app

# debug
gdb -q ./app -ex 'set disassembly-flavor intel' -ex 'layout asm' -ex 'layout regs' -ex start
# in gdb: si, ni, finish, x/16i $pc, info registers, b *main+42, display/i $pc

# profile
perf record -g -- ./app && perf report
perf annotate --stdio
perf stat -e branch-misses,cache-misses,instructions ./app

# package and verify the artefact
gcc -static -O2 main.c kernel.o -o app  # no libc dependency at run time
strip --strip-debug app                 # symbols out of the release binary
readelf -lW app | grep GNU_STACK        # expect RW; RWE means an executable stack
readelf -dW app | grep BIND_NOW         # full RELRO, when the toolchain enabled it
```

## Idioms that matter

- Establish the syntax mode before reading a single line: AT&T is `op src, dst` with `%`-prefixed registers and `$` immediates, Intel is `op dst, src`, and reading one as the other inverts every assignment in the listing. `cmp` is the trap inside the trap — it computes destination minus source, so AT&T `cmp %rax, %rbx` subtracts `rax` from `rbx`, the opposite order from `sub`'s operands.
- A memory operand is `disp(base, index, scale)` = `base + index*scale + disp`. That is array indexing, and `lea` evaluates the whole expression without touching memory — which is why `lea` shows up doing multiply-by-constant.
- A write to a 32-bit register zero-extends into its 64-bit parent: `mov eax, 0` clears all of `rax`, but a write to `al` leaves the rest alone. `xor eax, eax` is the idiomatic zeroing because it is one byte shorter than `mov eax, 0` and breaks the dependency chain — it does still write the flags.
- Extension is always explicit. `movsx`/`movsxd`/`cdqe` sign-extend, `movzx` zero-extends; a plain `mov` from a 32-bit to a 64-bit register zero-extends, and from 8/16 bits it does nothing to the upper bits. There is no implicit conversion anywhere.
- The ABI requires `rsp % 16 == 0` immediately *before* a `call`, which means `rsp % 16 == 8` at function entry because the return address was pushed. Every alignment bug and every `sub rsp, N` value follows from that one fact.
- `rax, rcx, rdx, rsi, rdi, r8-r11` are caller-saved; `rbx, rbp, r12-r15, rsp` are callee-saved. A value you need across a `call` lives in a callee-saved register, on the stack, or nowhere.
- Flags do not survive anything. `cmp` followed by any intervening arithmetic destroys the comparison, so the `jcc` must be the very next flag-consuming instruction.
- `div`/`idiv` take `rdx:rax` as the dividend, so sign-extend first — `cqo` for 64-bit, `cdq` for 32-bit, `cwd` for 16-bit. Overflow of the quotient also traps, so check the divisor's range, not just for zero.
- Leaf functions may use the 128-byte red zone below `rsp`; a function that makes a call, or that a signal handler can interrupt, must not.
- On Linux, `syscall` takes its number in `rax`, arguments in `rdi, rsi, rdx, r10, r8, r9`, returns in `rax`, and clobbers `rcx` and `r11`. Note `r10` where the C ABI would use `rcx`.
- Two pieces of housekeeping decide whether your function is usable at all: `endbr64` at every address reachable by an indirect call when CET/IBT is enabled, and `vzeroupper` before returning from any function that dirtied 256-bit AVX registers, or the caller's SSE code pays a transition penalty on every call.
- The compiler already does the obvious thing. Read its output, confirm with `perf annotate` that the line is hot, and only then consider hand-writing it.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Stack misaligned at a `call` | Crash inside libc on a `movaps` or `vmovaps`, nowhere near your code | Keep `rsp % 16 == 0` before every `call`; audit each `sub rsp, N` |
| Clobbering a callee-saved register | The caller's variable changes silently, often several frames later | Push/pop `rbx, rbp, r12-r15`, or do not use them |
| AT&T versus Intel operand order | Assignments inverted; the value you load overwrites the destination | State the mode; `set disassembly-flavor intel` in gdb |
| `idiv` without `cqo`/`cdq` | Garbage quotient, or `SIGFPE` on plausible input | Sign-extend into `rdx` immediately before dividing |
| Assuming a caller-saved register survives a `call` | A loop counter resets or jumps after a library call | Move it to a callee-saved register or the stack |
| Signed versus unsigned branch | Negative values take the wrong path — `jl` on a huge unsigned | Choose `jl`/`jg` for signed, `jb`/`ja` for unsigned, and comment it |
| Flags consumed by an intervening instruction | A conditional jump that fires "randomly" | Keep `cmp`/`test` adjacent to the jump |
| Red zone used in a non-leaf function or handler | Stack corruption only under signals or deep calls | Reserve the space with `sub rsp` instead |
| 32-bit write where 64-bit was meant | Pointer truncated to 32 bits; upper half zeroed or stale | Use the 64-bit form, `movsxd` when sign-extending |
| 32-bit index not sign-extended before scaling | A negative index zero-extends into a huge offset — wild read or write | `movsxd` the index, then `[base + index*scale]` |
| `mov` versus `lea` | You store an address where a value was wanted, or vice versa | `lea` for addresses, `mov` for contents |
| Unaligned `movaps`/`vmovaps`/`movdqa` | `#GP` fault on a stack buffer that is 8-byte aligned | Use `movups`/`vmovdqu`, or align the buffer to 16/32 |
| `rep movsb` with the direction flag set | Copies backwards, or walks off the buffer | `cld` first; the ABI says DF is clear on entry, do not assume it later |
| `syscall` clobbers `rcx` and `r11` | A return address or counter vanishes after a syscall | Treat both as destroyed; save them if needed |
| No `vzeroupper` after AVX | A measurable slowdown in the *caller*, not your function | Emit it on every exit path that used `ymm` |
| `.note.GNU-stack` missing | Linker warns about an executable stack; NX is disabled | `.section .note.GNU-stack,"",@progbits` in every `.s` file |
| No bounds check in a copy loop | Off-by-one writes past the buffer; heap corruption | Bounds-check in the assembly and test with a sanitizer harness |
| Symbol not `.globl`, or wrong `.type`/`.size` | `undefined reference`, or a broken symbol table and backtrace | `.globl name`, `.type name,@function`, `.size name,.-name` |

## Debugging

Attach with `gdb ./app`, then `layout asm` and `layout regs` to see instructions and register values together; `si` steps one instruction and follows calls, `ni` steps over them, `finish` runs to the return. For a running process, `gdb -p PID` (subject to `ptrace_scope`). For a crash, `ulimit -c unlimited`, reproduce, then `coredumpctl gdb` — the core keeps the exact register state at fault.

- `x/16i $pc` — the next 16 instructions, so you can see the whole basic block rather than guessing.
- `info registers` — all GPRs plus `rip` and `eflags`; the flags word tells you what the last `cmp` actually concluded.
- `x/8xg $rsp` — the return address and saved registers, which is how you spot a smashed stack.
- `b *0x401136` or `b *main+42` — break at an address when there is no line information.
- `display/i $pc` — re-print the current instruction after every step, so you never lose your place.
- `objdump -d -M intel app | less` plus `addr2line -f -C -e app 0x401136` — map a raw address from a crash report back to a function and line.
- `perf record -g -- ./app && perf annotate` — the percentage of samples per instruction, which settles arguments about what is hot.
- `handle SIGSEGV stop print` — make gdb stop on the first fault instead of after a library swallowed it.

A stack trace here is a list of return addresses, so its usefulness is entirely a question of symbols: with `-g` you get function and line, without it you get addresses to feed to `addr2line`, and with a stripped binary you get `??` and must fall back to `info symbol $pc`. In optimised code the frame you are looking at may be inlined away, so trust the instruction pointer over the frame list.

Three tells that identify the usual culprit: the faulting address is tiny — `0x0`, `0x8`, `0x18` — so a field is being loaded through a NULL pointer; look at the base register of the faulting instruction. The fault is on `movaps`/`vmovaps`/`movdqa` with a general-protection error, which is misalignment, not a bad pointer. Or `rip` is not inside any mapped module after a `ret`, which is a smashed return address from a buffer overrun.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Program received signal SIGSEGV, Segmentation fault. 0x0000000000000000 in ?? ()` | Dereference of NULL, or a jump through a NULL function pointer | `info registers`, then `x/i $pc` for the base register |
| `SIGFPE, Arithmetic exception` on `idiv`/`div` | Division by zero, or a quotient too large for the destination | Test the divisor; `cqo`/`cdq` before dividing |
| `SIGILL, Illegal instruction` | CPU lacks the feature (AVX-512 on an older chip), or execution ran into data | Check `/proc/cpuinfo` flags; use `-march` matching the target |
| `SIGBUS` | Misaligned access on a strict platform, or an `mmap` read past the end of the file | Fix alignment; size the mapping to the file |
| `*** stack smashing detected ***: terminated` | A canary was overwritten — a write past a stack buffer | Find the loop bound; rerun with ASan |
| `malloc(): corrupted top size` / `free(): invalid pointer` | Heap metadata overwritten, usually by a one-byte overflow | ASan on the C harness; check the copy length |
| `relocation R_X86_64_32S against '.data' can not be used when making a PIE object` | Absolute 32-bit addressing in position-independent code | `lea rax, [rip+sym]`, or build with `-fPIE -pie` |
| `undefined reference to 'printf'` when linking with `ld` | `ld` does not add libc for you | Link with `gcc`, or add `-lc` and `-dynamic-linker` |
| `undefined reference to 'main'` | No `main`, or `_start` and a C runtime were mixed | Use `_start` alone with `ld`, or `main` with the C runtime |
| `Assembler messages: Error: no such instruction: 'endbr64'` | binutils older than the instruction | Upgrade binutils, or drop it and disable IBT |
| `Error: operand type mismatch for 'mov'` | Register widths differ and no extension was written | Match widths, or use `movsx`/`movzx` |
| `Error: junk at end of line, first unrecognized character is ...` | A stray character, or a missing comment marker (`#` vs `;`) | Check the comment syntax for your assembler |
| `warning: missing .note.GNU-stack section implies executable stack` | No stack note, so the linker marks the stack executable | Add the `.note.GNU-stack` section |
| `Cannot access memory at address 0x...` in gdb | The address is unmapped — bad pointer, or past the end of an array | Check the index and the base; `info proc mappings` |

## Performance

The cost is memory latency first, then branch mispredictions, then missed vectorisation; instruction count is rarely the thing. Measure `perf stat` for IPC, `branch-misses` and `cache-misses` before touching code — a low IPC with high cache misses is a data-layout problem, and no instruction-level rewrite fixes it.

1. Fix the algorithm and the data layout. SoA instead of AoS, and a smaller working set, beat any instruction selection.
2. Help the compiler vectorise: `-O3 -march=native`, `restrict` to kill aliasing doubts, and no loop-carried dependency it cannot prove away.
3. Take branches out of the hot loop — `cmov`, `setcc`, or sort the data so the branch predicts.
4. Reduce memory traffic: pack the struct, keep the hot fields on one cache line, and keep per-thread counters on separate lines to avoid false sharing.
5. Use SIMD where the compiler will not: intrinsics first, hand-written assembly only if the intrinsics miss.
6. Unroll and interleave independent chains to hide latency, but only after `perf` shows a dependency stall.
7. Remove calls from the hot loop — inline the leaf, or link with `-fno-plt` to skip the PLT indirection.
8. Prefetch explicitly when the access pattern is strided and the hardware prefetcher cannot follow it.

The classic waste of time is hand-writing scalar assembly to "beat the compiler" on a handful of instructions, or reordering instructions in a loop that `perf annotate` shows at 1% of samples. The second is guessing at `-O2` versus `-O3` instead of measuring both.

A useful discipline: when a hand-written routine is slower than the compiler, the cause is nearly always that it reloads values from memory instead of keeping them in registers across the loop, or that it broke a vectorisation the compiler had managed by introducing an early exit. Diff the two disassemblies with `objdump --disassemble` before rewriting anything.

## Security

- **A missing `.note.GNU-stack`** links an executable stack, which turns a stack overflow from a crash into a code-execution primitive. Add the section to every assembly file.
- **No bounds checking anywhere** means one off-by-one in a copy loop is a direct arbitrary write. Check the length inside the assembly, and test the harness under ASan so the check is exercised.
- **Writing over a return address** on the stack is the ROP setup itself. Keep CFI and CET enabled, keep `endbr64` in place, and never store a code pointer in writable memory you do not have to.
- **Raw `syscall` bypasses libc's hardening** — `openat` with `O_NOFOLLOW`, seccomp filters and fortify checks all live above the ABI. Use the libc wrapper unless the raw ABI is the point, and if it is, apply the same checks yourself.
- **Data-dependent branches and memory indices leak** through the branch predictor and cache. In anything handling secrets, use `cmov` and arithmetic selection, no secret-indexed tables, and verify with a timing harness rather than by inspection.
- **Registers and stack slots still hold secrets after `ret`** — callee-saved registers, spilled values and the red zone persist. Zero them before returning.
- **Hand-written assembly gets no stack protector.** `-fstack-protector` does not apply to it, so the guard page, explicit canaries and bounds checks are the only protection you have.
- **`mmap` with `PROT_WRITE|PROT_EXEC`** for generated code violates W^X and defeats the OS's own mitigation. Map writable, write, then `mprotect` to read-execute.

## Review checklist

1. `rsp` is 16-byte aligned at every `call`; every `sub rsp, N` accounts for the return address already pushed.
2. Every callee-saved register the code writes is pushed on entry and popped on exit, in reverse order.
3. The syntax mode is stated in a comment and is consistent; every operand order was read in that mode.
4. Each comparison's signedness matches the data — `jl`/`jg` for signed, `jb`/`ja` for unsigned.
5. `cqo`/`cdq` precedes every `div`/`idiv`, and the divisor is checked for zero and for quotient overflow.
6. No value is assumed to survive a `call` unless it is in a callee-saved register or on the stack.
7. `.globl`, `.type`, `.size` and `.note.GNU-stack` are all present; the symbol shows the right size in `readelf`.
8. Every buffer access is bounds-checked, and the check is covered by a test that would fail without it.
9. `vzeroupper` appears on every exit path that touched `ymm` registers; `endbr64` is present if IBT is on.
10. The hand-written version is justified by a `perf` measurement in the commit message, and a portable C path exists and is tested.
11. Comments say what the block does and which ABI it assumes, not what each mnemonic means.
12. The change was verified in a debugger and under a sanitizer, not only by reading the listing.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html](https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html)
