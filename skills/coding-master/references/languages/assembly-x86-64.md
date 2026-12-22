# Assembly (x86-64)

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative, unstructured, register machine. No types: operand *widths* only (b/w/d/q); signedness is a property of each instruction |
| Runtime or VM | None. An ELF process on the kernel ABI; libc is optional (`_start` plus `syscall`) |
| Package and build tool | GNU `as` or NASM plus `ld`; or emit it with `gcc -S`; `make`/`CMake` drives the build |
| Test runner | No framework — a C harness comparing against a reference implementation, run from `make check` or `ctest` |
| Linter | None. `objdump`/`readelf` review, plus `-Wall -Wextra` on the C side |
| Formatter | None standard; `as` output alignment is a matter of hand layout |
| Debugger | `gdb` (or `lldb`) — `layout asm`, `layout regs`, `si`/`ni`, `x/16i $pc` |
| Profiler | `perf record` / `perf report` / `perf annotate`; `perf stat` for counters |
| Release cadence | No language release. The ABI (System V AMD64 psABI, 1.0 frozen since 2018) and the toolchain (binutils twice a year, GCC annually) move separately |
| Concurrency | Kernel threads (`clone`) over shared memory; `lock`-prefixed instructions and `mfence` are the only primitives the ISA provides |
| Where it is used | Compiler back ends, cryptographic primitives, SIMD kernels in codecs and numeric libraries, bootloaders and kernel entry paths, JIT output, exploit analysis, reverse engineering |

## Snapshot

Machine code with names. There is no type system at all — an operand is 1, 2, 4, 8, 16, 32 or 64 bytes wide, and whether it is signed depends entirely on which instruction you pick, so `jl` and `jb` read the same flags word differently and both are correct for some data. Memory is a flat address space of bytes; the register file is 16 general-purpose registers plus 16 vector registers; the stack is memory addressed by `rsp`, with the ABI imposing the discipline the hardware does not. Concurrency is whatever the kernel gives you — there is no threading model in the language, only shared memory and the atomic prefixes you choose.

It is not built and run in any special sense: `as` turns text into a relocatable object, `ld` links it, the kernel maps it as a process. No runtime to initialise, no garbage collector, no exception machinery, no standard library unless you link one.

The honest framing decides how you treat this file. Hand-written assembly is a specialist tool, and today it is read far more often than written: optimised compiler output, crash dumps, sanitizer reports, security research, disassembly in a debugger, and the handful of hot loops where the compiler will not vectorise. Reading it well is a general engineering skill; writing it is justified in maybe five situations, listed under "Common tasks". If you are choosing between "write this in assembly" and "write it in C and check the codegen", choose the second by default and require a `perf` measurement before overriding it.

## History and versions

x86-64 (AMD's AMD64, Intel's EM64T) shipped in 2003 as a 64-bit extension of 32-bit x86: eight extra general-purpose registers, sixteen vector registers, a flat 64-bit address space, and `syscall` as the fast kernel entry. It kept x86's variable-length encoding and its flags register, which is why one `cmp` produces four independent condition bits that different jumps read differently.

Three version lines matter, and none is a language release. The **ABI**: System V AMD64 psABI 1.0 (draft January 2018, "draft" dropped late 2018) has been effectively frozen since, which is why an object file assembled a decade ago still links; Microsoft's x64 convention is a *different* ABI, diverging on argument registers, shadow space and callee-saved sets. The **instruction set**: extensions are gated by CPUID — SSE2 baseline, AVX (2011), AVX2 (2013), AVX-512 (2017, with F/CD/VL/BW/DQ as separate sub-features), BMI1/BMI2, AES-NI, SHA-NI, and the CET pair IBT plus shadow stack (mainstream in Linux user space from roughly 2023–2024) — so an unguarded AVX-512 path is a `SIGILL` on the machine next to you. The **toolchain**: binutils ships about twice a year and each release adds newly documented mnemonics; `as` from binutils 2.40 (Debian 12, the version every command here was checked against) knows `endbr64`, an older assembler rejects it with `no such instruction`, and GCC majors ship annually and change codegen noticeably — so "the compiler emits X" is always a claim about a version.

## Language tour

Assembly has no abstractions to learn, only a state machine and a mnemonic set.

**The register file.** Sixteen 64-bit general-purpose registers, each addressable at 64, 32, 16 or 8 bits:

| 64-bit | 32-bit | 16-bit | 8-bit | Conventional role |
|---|---|---|---|---|
| `rax` | `eax` | `ax` | `al` | accumulator, return value, syscall number and result |
| `rbx` | `ebx` | `bx` | `bl` | callee-saved scratch |
| `rcx` | `ecx` | `cx` | `cl` | 4th integer argument, shift count, loop counter |
| `rdx` | `edx` | `dx` | `dl` | 3rd argument, high half of `div`/`mul` |
| `rsi` | `esi` | `si` | `sil` | 2nd argument, source pointer for string ops |
| `rdi` | `edi` | `di` | `dil` | 1st argument, destination pointer for string ops |
| `rbp` | `ebp` | `bp` | `bpl` | frame pointer (optional in optimised code) |
| `rsp` | `esp` | `sp` | `spl` | stack pointer |
| `r8`–`r15` | `r8d`–`r15d` | `r8w`–`r15w` | `r8b`–`r15b` | 5th/6th arguments, then scratch |

Plus `rip` (readable only via `lea` or a call), `rflags`, and `xmm0`–`xmm15` with `ymm`/`zmm` views when AVX/AVX-512 are present.

**The flags register.** `cmp a, b` is a subtraction that discards the result and keeps the flags: `ZF` (equal), `SF` (sign), `OF` (signed overflow), `CF` (unsigned borrow), `PF` (parity). Each jump reads a specific subset, and that subset *is* the signed/unsigned distinction:

| Condition | Meaning | Flags |
|---|---|---|
| `je` / `jne` | equal / not equal | `ZF` |
| `jl` / `jge` | signed less / greater-or-equal | `SF != OF` |
| `jle` / `jg` | signed less-or-equal / greater | `ZF` or `SF != OF` |
| `jb` / `jae` | unsigned below / above-or-equal | `CF` |
| `jbe` / `ja` | unsigned below-or-equal / above | `CF` or `ZF` |
| `js` / `jns` | sign set / clear | `SF` |
| `jo` / `jno` | overflow set / clear | `OF` |

`test a, b` is an AND that discards the result — the idiomatic "is this zero / is this bit set", hence `test rax, rax` then `jz` to branch on a null pointer.

**Addressing.** One memory operand form covers everything: `[base + index*scale + disp]` with `scale` in 1, 2, 4, 8. That is array indexing, struct field access (`[rdi+16]`), and stack slots (`[rbp-8]`) in one syntax. Intel syntax spells it `qword ptr [rdi + rcx*8]`; the size prefix is mandatory whenever the width cannot be inferred from a register operand.

**A complete program.** No libc, two syscalls, correct section and symbol hygiene. Assembled with `as --64`, linked with `ld`, it prints `hello` and exits 0.

```asm
# hello.s - Intel syntax, x86-64 System V, no libc
    .intel_syntax noprefix
    .section .rodata
msg:
    .ascii  "hello\n"
    .set    msglen, . - msg

    .section .text
    .globl  _start
    .type   _start, @function
_start:
    mov     eax, 1                  # __NR_write
    mov     edi, 1                  # fd = stdout
    lea     rsi, [rip + msg]        # buffer
    mov     edx, msglen             # byte count
    syscall                         # clobbers rcx and r11
    mov     eax, 60                 # __NR_exit
    xor     edi, edi                # status 0
    syscall
    .size   _start, . - _start

    .section .note.GNU-stack,"",@progbits
```

Three details in eleven instructions. `lea rsi, [rip + msg]` is position-independent addressing — a bare `mov rsi, msg` needs a 32-bit absolute relocation and fails to link in a PIE. `xor edi, edi` is the idiomatic zeroing: one byte shorter than `mov edi, 0`, and it breaks the dependency on the previous value. The `.note.GNU-stack` line is not decoration; without it the linked binary gets no `GNU_STACK` program header and the kernel gives the process an executable stack.

**A leaf function**, `long sum_i64(const long *a, long n)`, following SysV exactly. `objdump -d -M intel --no-show-raw-insn` on the object shows sixteen bytes, no stack frame at all:

```asm
    .intel_syntax noprefix
    .text
    .globl  sum_i64
    .type   sum_i64, @function
# long sum_i64(const long *a, long n);  rdi = a, rsi = n
sum_i64:
    xor     eax, eax                # acc = 0
    test    rsi, rsi
    jle     .Ldone                  # signed test: n <= 0 returns 0
    xor     ecx, ecx                # i = 0
.Lloop:
    add     rax, qword ptr [rdi + rcx*8]
    inc     rcx
    cmp     rcx, rsi
    jl      .Lloop
.Ldone:
    ret
    .size   sum_i64, . - sum_i64
    .section .note.GNU-stack,"",@progbits
```

**More than six arguments**, so the stack-passing rule is visible. Assembled with `as --64` and run; the process exits with status 171, the sum.

```asm
    .intel_syntax noprefix
    .text
    .globl _start
# long f(long a1, ..., long a8);  a7 and a8 arrive on the stack
f:
    lea     rax, [rdi + rsi]
    add     rax, rdx
    add     rax, rcx
    add     rax, r8
    add     rax, r9
    add     rax, [rsp + 8]           # a7 — [rsp] holds the return address
    add     rax, [rsp + 16]          # a8
    ret

_start:
    sub     rsp, 24                  # 16 bytes of arguments, alignment restored
    mov     qword ptr [rsp], 70      # a7
    mov     qword ptr [rsp + 8], 80  # a8
    mov     edi, 1
    mov     esi, 2
    mov     edx, 3
    mov     ecx, 4
    mov     r8d, 5
    mov     r9d, 6
    call    f                        # rax = 1+2+3+4+5+6+70+80 = 171
    mov     edi, eax                 # exit status
    mov     eax, 60
    syscall
    .section .note.GNU-stack,"",@progbits
```

`sub rsp, 24` and not 16: at entry `rsp % 16 == 8`, so 8 + 24 = 32 restores the alignment a `call` requires. Inside `f` the stack arguments sit at `[rsp+8]` and `[rsp+16]` because the call pushed the return address into the first slot; being off by eight reads a saved value instead of an argument, and the number that comes back is plausible enough to survive review.

**A loop and a conversion.** Prints a signed 64-bit integer in decimal with two syscalls and no libc.

```asm
# itoa.s — no libc; formats a signed 64-bit value and writes it
    .intel_syntax noprefix
    .section .bss
    .p2align 4
buf:
    .skip 32

    .section .text
    .globl _start
_start:
    mov     r8, -1234567890          # the value
    lea     rsi, [rip + buf + 32]    # fill the buffer backwards from its end
    mov     rcx, 10
    mov     rax, r8
    test    rax, rax
    jns     .Lpos
    neg     rax                      # abs; INT64_MIN is the one value this breaks
.Lpos:
    mov     r9, rsi                  # where the digits end
.Ldigit:
    xor     edx, edx                 # dividend is rdx:rax, cleared every pass
    div     rcx                      # rax = quotient, rdx = remainder
    add     dl, '0'
    dec     rsi
    mov     [rsi], dl
    test    rax, rax
    jnz     .Ldigit
    test    r8, r8
    jns     .Lwrite
    dec     rsi
    mov     byte ptr [rsi], '-'
.Lwrite:
    mov     byte ptr [r9], 10        # newline after the last digit
    lea     rdx, [r9 + 1]
    sub     rdx, rsi                 # length = end - start
    mov     eax, 1                   # __NR_write
    mov     edi, 1                   # stdout
    syscall
    mov     eax, 231                 # __NR_exit_group
    xor     edi, edi
    syscall
    .section .note.GNU-stack,"",@progbits
```

`xor edx, edx` is inside the loop because `div` leaves the remainder in `rdx` and the next division reads the whole 128-bit dividend — omitting it is a `SIGFPE` or a wildly wrong quotient, not a wrong digit. The buffer fills backwards because division yields the least significant digit first. `neg` on `INT64_MIN` returns `INT64_MIN`, so a correct routine branches on the sign and formats the magnitude as unsigned. And `div` costs tens of cycles, which is why compilers replace it with a multiply by a magic reciprocal.

**Before and after: a branch you cannot predict.** Verified encoding of the second form: `48 0f 4f c1`.

```asm
# before: branch on the sign — mispredicts on random data
    cmp     rcx, 0
    jle     .Lskip
    mov     rax, rcx
.Lskip:

# after: same result, nothing for the predictor to guess
    xor     eax, eax                 # the fallback value, not decoration
    test    rcx, rcx
    cmovg   rax, rcx                 # rax = rcx when rcx > 0
```

The `xor eax, eax` is load-bearing: `cmov` always reads its destination, so the destination must already hold the value wanted when the condition is false. A `cmov` into an uninitialised register is a bug wearing an optimisation's clothes.

## Project structure

```text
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

The shape is not arbitrary: an assembly file is unreadable without a reference implementation beside it, untestable without a C harness, and unjustifiable without a benchmark. Each is a separate file on purpose.

Beginners put `asm volatile` in the middle of a C function for something a builtin already does better, so it is neither portable nor faster and cannot be tested alone. They ship no fallback, so the build fails the first time it meets arm64. They forget `.note.GNU-stack`. And they write one 600-line file where the ABI assumptions are stated nowhere, so nobody can tell which registers are free.

The split that ages well: `.s` files hold only what must be assembly; a `.h` declares the C prototype so the C compiler checks the interface; the C reference is the oracle for tests; the benchmark is its own binary so `perf` is not measuring the harness.

## Toolchain

```bash
# read what the compiler emits — the most useful command in this file
gcc -O2 -S -masm=intel kernel.c -o kernel.s
gcc -O2 -fverbose-asm -S -masm=intel kernel.c -o -   # with C names in comments
gcc -O3 -march=native -fopt-info-vec-missed -S -masm=intel kernel.c -o -

# assemble and link standalone, no libc
as --64 kernel.s -o kernel.o
ld kernel.o -o kernel
nasm -f elf64 kernel.asm -o kernel.o && ld kernel.o -o kernel

# assemble into a normal C build
gcc -c kernel.s -o kernel.o && gcc main.c kernel.o -o app

# disassemble and inspect
objdump -d -M intel app                 # Intel syntax
objdump -d -S -M intel app              # interleaved with source (needs -g)
objdump -d --no-show-raw-insn app       # mnemonic and operands only
objdump -d -M intel --disassemble=vec_add app   # one symbol, not the whole binary
readelf -sW app | grep kernel           # symbol table and sizes
readelf -n app                          # notes: GNU property, IBT, shadow stack
readelf -SW kernel.o | grep GNU-stack   # the note lives in the object, not the binary
readelf -lW app | grep GNU_STACK        # expect RW; RWE means an executable stack
grep -o -E 'avx2|avx512f|bmi2' /proc/cpuinfo | sort -u   # can this CPU run it

# test
make check      # or: cc -O2 tests/test_kernel.c kernel.o -o t && ./t
cc -g -O1 -fsanitize=address,undefined tests/test_kernel.c kernel.o -o t && ./t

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
readelf -dW app | grep BIND_NOW         # full RELRO, when the toolchain enabled it
```

Two flags change what you *write* rather than how you build. `-masm=intel` makes GCC print Intel syntax, the syntax used throughout this file; without it you get AT&T and every operand is reversed. `-mno-red-zone` is mandatory for anything that runs in kernel context or is interrupted by a handler with its own stack use — the 128 bytes below `rsp` are not safe there.

The assembler directives you need are about ten: `.text`, `.data`, `.bss`, `.rodata`, `.section`, `.globl`, `.type`, `.size`, `.p2align`, and the emitters `.byte`/`.word`/`.long`/`.quad`/`.ascii`/`.asciz`. NASM's equivalents are `section .text`, `global`, `db`/`dw`/`dd`/`dq`. GNU `as` also emits CFI directives (`.cfi_startproc`, `.cfi_def_cfa_offset`, `.cfi_endproc`) that exist solely so unwinders can walk your frames — a hand-written function without them terminates a backtrace.

## Calling conventions and the ABI

Every interop bug in assembly is a convention bug, so read this twice.

**Linux, macOS, BSD: System V AMD64.** Integer and pointer arguments go in `rdi, rsi, rdx, rcx, r8, r9`, then on the stack right-to-left. Floating-point arguments go in `xmm0`–`xmm7` as an *independent* sequence — `f(double a, int b, double c)` puts `a` in `xmm0`, `b` in `rdi`, `c` in `xmm1`. Return value in `rax`, second half of a 128-bit return in `rdx`, floats in `xmm0`/`xmm1`. Caller-saved: `rax, rcx, rdx, rsi, rdi, r8, r9, r10, r11` and all `xmm`. Callee-saved: `rbx, rbp, r12, r13, r14, r15`, plus `rsp`.

**Windows x64** differs in four ways that bite: arguments in `rcx, rdx, r8, r9`; 32 bytes of caller-reserved *shadow space*; `rdi` and `rsi` are callee-saved; `xmm0`–`xmm3` carry the first four float arguments. A function written for one ABI and called from the other usually does not crash — it returns a plausible wrong number, which is worse.

The rules that follow, applied by hand:

1. `rsp % 16 == 0` immediately *before* every `call`. At entry it is 8, because `call` pushed the 8-byte return address. Every alignment fault traces to this one sentence.
2. A value you need across a `call` lives in a callee-saved register, on the stack, or nowhere. `r10` and `r11` are the classic casualties: caller-saved, and `syscall` destroys them too.
3. The direction flag `DF` is clear on entry and must be clear on return. `cld` before any `rep movs` you write.
4. For variadic functions `al` holds the number of vector registers used. A hand-written `printf` call that forgets to zero `al` reads garbage from the register save area or faults in the varargs prologue.
5. If you touch `mxcsr` rounding modes or the x87 control word, save and restore them.
6. Signals arrive between any two instructions and the handler sees the register state at that instant. Never rely on the red zone in code a handler can interrupt.

**Frame layout.** With a frame pointer, `[rbp]` holds the saved caller `rbp` and `[rbp+8]` the return address; arguments beyond the sixth sit at `[rbp+16]`, `[rbp+24]`. Locals are at negative offsets. Optimised code drops `rbp` and addresses locals from `rsp`, which is why `-fno-omit-frame-pointer` still exists: it lets `perf` and `gdb` walk stacks cheaply.

**The red zone.** The 128 bytes below `rsp` belong to the current function and no signal handler may touch them — the kernel skips them. Leaf functions can use `[rsp-8]` as scratch without adjusting `rsp`. A function that calls anything, or that a handler can interrupt, must not.

## System calls

`syscall` is the raw kernel entry: number in `rax`, arguments in `rdi, rsi, rdx, r10, r8, r9` — note `r10` where the C ABI uses `rcx` — result in `rax`, with a value in `[-4095, -1]` meaning `-errno`. It destroys `rcx` (the return address) and `r11` (the flags).

| Number | Name | Number | Name |
|---|---|---|---|
| 0 | `read` | 59 | `execve` |
| 1 | `write` | 60 | `exit` |
| 2 | `open` | 61 | `wait4` |
| 3 | `close` | 231 | `exit_group` |
| 9 | `mmap` | 257 | `openat` |
| 10 | `mprotect` | 262 | `newfstatat` |
| 11 | `munmap` | 318 | `getrandom` |
| 12 | `brk` | 332 | `statx` |

`mmap` is the one to know properly: `rdi=addr` (0 for anywhere), `rsi=length`, `rdx=prot` (`PROT_READ=1`, `PROT_WRITE=2`, `PROT_EXEC=4`), `r10=flags` (`MAP_PRIVATE=0x02`, `MAP_ANONYMOUS=0x20`, `MAP_FIXED=0x10`), `r8=fd` (`-1` anonymous), `r9=offset`. It returns the address or a negative errno.

```asm
# void *p = mmap(NULL, 4096, PROT_READ|PROT_WRITE, MAP_PRIVATE|MAP_ANONYMOUS, -1, 0);
    mov     eax, 9
    xor     edi, edi
    mov     esi, 4096
    mov     edx, 3                  # PROT_READ | PROT_WRITE
    mov     r10d, 0x22              # MAP_PRIVATE | MAP_ANONYMOUS
    mov     r8, -1
    xor     r9d, r9d
    syscall
    test    rax, rax
    js      .Lfailed                # negative => -errno in rax
```

Two habits. Check the *sign* of `rax` — a raw syscall does not set `errno`, it returns `-errno`, and comparing it with an unsigned branch (`jb`) is the classic inversion. And prefer the `at` variants (`openat`, `newfstatat`, `statx`), because they work with directory file descriptors and are what every modern libc wrapper calls.

Use the raw ABI only when it is the point — a freestanding program, a sandbox, a syscall-tracing exercise. Otherwise call libc: `O_NOFOLLOW`, seccomp filters, `_FORTIFY_SOURCE` checks and `errno` all live above the ABI, and reimplementing them by hand is how security bugs get written.

## ELF, linking and loading

Assembly you cannot link is a text file. Three object kinds matter: `ET_REL` (a `.o` with unresolved relocations), `ET_EXEC` (fixed load addresses, what `ld` produces by default) and `ET_DYN` (position-independent — a PIE executable or a shared object, and the default for everything `gcc` builds on a current distribution). That default is why a bare `mov rsi, msg` fails to link into a PIE: the instruction needs a 32-bit absolute relocation, and the linker will not bake one into an image mapped at a random address.

Sections hold bytes and names; segments are what the kernel maps, and they do not correspond one-to-one. `readelf -SW` shows sections, `readelf -lW` shows the program headers:

| Program header | What it decides |
|---|---|
| `PT_LOAD` | the mapped ranges and their permissions |
| `PT_INTERP` | the dynamic loader path, e.g. `/lib64/ld-linux-x86-64.so.2` |
| `PT_GNU_STACK` | whether the stack is executable — absent means the kernel assumes it is |
| `PT_GNU_RELRO` | the region made read-only after relocation |
| `PT_DYNAMIC` | `NEEDED` libraries, relocation tables, `BIND_NOW` |

Relocations are the linker's to-do list: `R_X86_64_PC32` (a 32-bit rip-relative displacement, what `lea rax, [rip+sym]` needs), `R_X86_64_PLT32` (a call through the PLT), `R_X86_64_64` (absolute, legal only in a non-PIE), `R_X86_64_32S` (the one in the `can not be used when making a PIE object` error) and `R_X86_64_GOTPCRELX`, which the linker may relax into a direct `lea`. Symbols carry a binding — local, global, weak — and a visibility; `.hidden` on a symbol you do not export lets the linker bind internal calls directly instead of through the PLT. A call into another object goes through the PLT and GOT by default: a stub jumping through a GOT slot the loader fills either lazily or at load time (`-z now`). `-fno-plt` emits `call *foo@GOTPCREL(%rip)` instead — one indirect call, no lazy stub to reason about.

```bash
as --64 kernel.s -o kernel.o
readelf -h kernel.o | grep Type            # REL (relocatable)
readelf -rW kernel.o                       # relocations, before the linker sees them
readelf -sW kernel.o | grep -E 'FUNC|OBJECT'
objdump -dr -M intel kernel.o              # -r interleaves relocations with the code

ld kernel.o -o kernel                      # freestanding: no libc, no PT_INTERP
readelf -lW kernel | grep -E 'INTERP|GNU_STACK|GNU_RELRO'

# what gcc does for you when the program calls libc
ld -o app main.o kernel.o -lc -L/usr/lib/x86_64-linux-gnu \
   --dynamic-linker /lib64/ld-linux-x86-64.so.2
readelf -dW app | grep -E 'NEEDED|BIND_NOW|FLAGS'
```

The consequences that bite, in order:

1. `ld` gives no startup files, no libc, no dynamic loader. A `printf` in an `ld`-linked program is `undefined reference to 'printf'`; link with `gcc` unless you are deliberately freestanding.
2. Full RELRO (`-Wl,-z,relro,-z,now`) makes the GOT read-only after relocation and removes a class of write-what-where attacks. Verify with `BIND_NOW` in `readelf -dW`, not with a flag in your build file.
3. TLS is addressed off `fs`; you meet it as `mov rax, qword ptr fs:0x28`, the stack canary. It exists only in functions with a prologue that loads and compares it, so `-fstack-protector-strong` protects the C files and not the `.s` files beside them.

## Idioms that matter

- Establish the syntax mode before reading a single line: AT&T is `op src, dst` with `%` registers and `$` immediates; Intel is `op dst, src`. Reading one as the other inverts every assignment. `cmp` is the trap inside the trap — it computes destination minus source, so AT&T `cmp %rax, %rbx` subtracts `rax` from `rbx`, the opposite order from `sub`'s operands.
- A memory operand is `disp(base, index, scale)` = `base + index*scale + disp`. That is array indexing, and `lea` evaluates it without touching memory — which is why `lea` does multiply-by-constant: `lea rax, [rdi + rdi*4]` is `rdi * 5` in one instruction, writing no flags.
- A write to a 32-bit register zero-extends into its 64-bit parent: `mov eax, 0` clears all of `rax`, but a write to `al` leaves the rest alone. `xor eax, eax` is the idiomatic zeroing — one byte shorter than `mov eax, 0`, and it breaks the dependency chain. It does still write the flags.
- Extension is always explicit. `movsx`/`movsxd`/`cdqe` sign-extend, `movzx` zero-extends; a plain `mov` from 32 to 64 bits zero-extends, and from 8 or 16 bits it does nothing to the upper bits. There is no implicit conversion anywhere.
- `imul` has a two-operand form that touches nothing but its destination: `imul rax, rcx` is `rax *= rcx`. Only the one-operand `mul`/`imul` write `rdx:rax`, so prefer the multi-operand form and skip the `rdx` bookkeeping entirely.
- `div`/`idiv` take `rdx:rax` as the dividend, so sign-extend first — `cqo` for 64-bit, `cdq` for 32-bit, `cwd` for 16-bit. Quotient overflow traps too, so check the divisor's range, not just for zero.
- Flags do not survive anything. A `jcc` must be the next flag-consuming instruction after its `cmp`. `inc`/`dec` write all flags except `CF`; `lea` writes none, which is why it is safe between a `cmp` and a `jcc` and why compilers use it there.
- The ABI requires `rsp % 16 == 0` immediately *before* a `call`, which means `rsp % 16 == 8` at function entry. Every alignment bug and every `sub rsp, N` value follows from that one fact.
- Two pieces of housekeeping decide whether your function is usable at all: `endbr64` at every address reachable by an indirect call when CET/IBT is on, and `vzeroupper` before returning from anything that dirtied 256-bit AVX registers, or the caller's SSE code pays a transition penalty on every call.
- Prefer `setcc`/`cmovcc` to branches in data-dependent code. `cmov` has no timing dependence on the condition; a branch does, through the predictor. For secret-dependent selection this is a correctness requirement, not an optimisation.
- The compiler already does the obvious thing. Read its output, confirm with `perf annotate` that the line is hot, and only then consider hand-writing it.

## Common tasks, with code

**Prove a hot loop is actually hot.** Never start from the source; start from a profile.

```bash
perf stat -e cycles,instructions,branch-misses,cache-misses ./app
perf record -g -F 999 -- ./app && perf report --stdio | head -40
perf annotate --stdio -s vec_add          # per-instruction sample percentages
```

If `perf annotate` shows your candidate line at 1% of samples, stop. If it shows 60% with high `cache-misses`, the fix is data layout, not instructions.

**Sign-extend an index before scaling.** This is the bug that produces wild reads:

```asm
# before: a negative 32-bit index zero-extends into ~4 billion
    movsxd  rax, dword ptr [rdi]    # index loaded as int32
    mov     eax, eax                # WRONG: truncates and zero-extends
    mov     rdx, qword ptr [rsi + rax*8]

# after
    movsxd  rax, dword ptr [rdi]
    mov     rdx, qword ptr [rsi + rax*8]   # sign-extended, scales correctly
```

**Write the harness that makes the assembly testable.** The C reference is the oracle; the assembly must match it on edge cases, not on one example.

```c
/* tests/test_kernel.c */
#include <assert.h>
#include <stdio.h>

long sum_i64(const long *a, long n);          /* implemented in kernel.s */

static long sum_ref(const long *a, long n) {
    long acc = 0;
    for (long i = 0; i < n; i++) acc += a[i];
    return acc;
}

int main(void) {
    long buf[8] = {1, -2, 3, -4, 5, -6, 7, -8};
    for (long n = 0; n <= 8; n++)
        assert(sum_i64(buf, n) == sum_ref(buf, n));
    assert(sum_i64(buf, -1) == 0);            /* negative n must not read */
    puts("ok");
    return 0;
}
```

Run it three ways: plain, under `-fsanitize=address,undefined`, and under `valgrind --tool=memcheck` if available. A bounds bug in assembly does not announce itself; it corrupts something and fails a test three functions later.

**When writing assembly is the right answer.** Concretely: (a) the operation is one instruction the compiler will not emit, such as a specific `rdseed` sequence or a cache-control instruction; (b) you are implementing the ABI itself — a context switch, a signal trampoline, a `setjmp`; (c) the code runs before any runtime exists, as in a bootloader or `_start`; (d) you need exact instruction sequences for constant-time cryptography, where the compiler is entitled to introduce a branch you forbade; (e) a profiled inner loop is slower than an intrinsics version and you have the measurement. Everything else is a C function with a compiler flag.

## Reading disassembly honestly

Most assembly you read this year was not written by a person. It came out of a compiler and does not look like a hand-written function: registers get reused for three unrelated purposes, values are reloaded from the stack repeatedly, and half the named functions have been inlined into their callers. Learn to read *that*, because it is the actual job.

1. **Find the boundaries.** `objdump -d --no-show-raw-insn -M intel app | less`, then search for the symbol name with a leading `/`. `readelf -sW app | grep FUNC` gives sizes, so you know how far the function runs before you start.
2. **Skip to the branches.** Basic blocks are delimited by labels and jumps. A loop is a backward jump; an `if` is a forward one. Read the jump conditions first and the block structure appears; reading linearly from the top does not work in optimised code.
3. **Identify the arguments.** In SysV, `rdi, rsi, rdx, rcx, r8, r9` on entry and `xmm0`–`xmm7` for floats. A register used before it is written is an argument. A value written to `rax` right before `ret` is the return.
4. **Expect redundant-looking memory traffic.** Stores to `[rsp+N]` and reloads from the same slot are spills, and they are usually the difference between the compiler's version and yours. They are also the most common reason a hand-written routine is *slower*: you kept values in registers across a call the compiler knew could not happen.

The honesty part: disassembly does not tell you intent. A `cmp` against `0x64` could be a length limit, an error code, or an ASCII `'d'`. Write down what the instruction does, mark what you are inferring, and never present a decompiled guess as fact.

## Instruction encoding, decoded honestly

x86-64 instructions are variable length, one to fifteen bytes, in layers: legacy prefixes, an optional REX prefix, the opcode, a ModRM byte, an optional SIB byte, a displacement, an immediate. Every byte in a disassembly listing is a decision you can check by hand, and sometimes must — a hex dump with no `objdump`, a patched binary, a JIT emitting code, a ROP chain read backwards.

| Field | Width | What it does |
|---|---|---|
| legacy prefixes | 0–4 bytes | `66` operand size, `f2`/`f3` REP and SSE, `2e`/`64` segment override, `f0` `lock` |
| REX | 0–1 byte | `0100WRXB`: `W` = 64-bit operand, `R`/`X`/`B` extend reg, index, base to 16 registers |
| opcode | 1–3 bytes | `0f` escapes to two-byte opcodes, `0f 38` / `0f 3a` to three-byte |
| ModRM | 0–1 byte | `mod` (2 bits), `reg` (3), `r/m` (3); `mod = 11` names a register, not memory |
| SIB | 0–1 byte | `scale` (2), `index` (3), `base` (3); present when `r/m == 100` and `mod != 11` |
| displacement | 0, 1, 2 or 4 bytes | sign-extended |
| immediate | 0, 1, 2, 4 or 8 bytes | `movabs` takes eight |

Verified on binutils 2.40 (`as --64`, `objdump -d -M intel`):

| Bytes | Instruction | Why the bytes look like that |
|---|---|---|
| `48 89 e5` | `mov rbp, rsp` | `48` = REX.W, `89` = MOV r/m64, r64, `e5` = mod 11, reg 100 (`rsp`), r/m 101 (`rbp`) |
| `48 8b 44 24 08` | `mov rax, [rsp+8]` | ModRM `44` = mod 01, reg 000, r/m 100 (SIB follows), SIB `24` = no index, base `rsp`, disp8 `08` |
| `48 8b 04 cf` | `mov rax, [rdi+rcx*8]` | SIB `cf` = scale 3 (×8), index `rcx`, base `rdi` |
| `48 83 c0 01` | `add rax, 1` | `83` = group 1 with a sign-extended imm8, the short form |
| `31 c0` | `xor eax, eax` | two bytes, no REX — the reason it beats `mov eax, 0` |
| `48 0f 4f c1` | `cmovg rax, rcx` | `0f 4f` is the two-byte CMOVG opcode |
| `e8 f1 ff ff ff` | `call` | rel32 displacement relative to the *next* instruction, hence negative |
| `f3 0f 1e fa` | `endbr64` | the CET indirect-branch landing pad |
| `0f 05` | `syscall` | two bytes; there is no shorter kernel entry |
| `c5 fc 28 c1` | `vmovaps ymm0, ymm1` | two-byte VEX: `L = 1` selects 256-bit, `28` is the move |
| `c5 f8 77` | `vzeroupper` | VEX, opcode `77` |

The same instruction usually has several valid encodings, so byte-level comparison of two compilations tells you less than you want: `mov rax, 1` has a `c7` form and a longer `b8` form, `add rax, 1` has short and long forms, `rep movsb` is `f3 a4`, and `nop` has a one-byte form plus a family of padding forms (`0f 1f 44 00 00` is the five-byte one compilers use for alignment). The assembler picks by size; the CPU accepts all of them.

Two habits when reading raw bytes. If `mod != 11` and `r/m == 100`, one more byte exists — do not read the next byte as a displacement. And a `call` or `jmp` displacement is relative to the instruction *after* it, so the target is not the address you are standing on plus the immediate.

## SIMD and the vector model

The vector registers are a second register file whose width changed three times: `xmm0`–`xmm15` at 128 bits (SSE), `ymm0`–`ymm15` at 256 (AVX/AVX2), and `zmm0`–`zmm31` at 512 with eight mask registers `k0`–`k7` (AVX-512). The narrow names are views of the wide ones: writing `xmm0` leaves the upper bits of `ymm0` alone, while writing `ymm0` zeroes the upper half of `zmm0`. That asymmetry is where the transition rules come from.

**Alignment is per instruction, not per pointer.** `movaps`/`vmovaps`/`movdqa` fault on a misaligned address; `movups`/`vmovups`/`movdqu` do not, and cost the same on current cores. So the unaligned mnemonic is the safe default and the aligned one is a promise about your own arithmetic; breaking it raises a general-protection fault the kernel reports as `SIGSEGV` on an instruction that looks valid.

**Lane-wise by design.** `vaddps ymm0, ymm1, ymm2` performs eight independent single-precision adds, so one instruction sequence serves any width; only the loop bound changes. Fused multiply-add, `vfmadd231ps ymm0, ymm1, ymm2` (`ymm0 += ymm1 * ymm2`), rounds once, so its result differs in the last bits from a separate multiply and add — a bit-exact comparison against a scalar reference will fail, and a tolerance comparison is the honest test.

**Transitions.** Mixing 256-bit and legacy SSE code leaves the upper halves of `ymm` dirty, and the next SSE instruction pays a penalty. `vzeroupper` (`c5 f8 77`) on every exit path that touched `ymm` is the fix; omitting it slows the *caller*, which is why it survives review.

A verified AVX2 dot product, assembled with `as --64`:

```asm
    .intel_syntax noprefix
    .text
    .globl dot
    .type dot, @function
# float dot(const float *a, const float *b, long n);   rdi = a, rsi = b, rdx = n
dot:
    vxorps  ymm0, ymm0, ymm0            # accumulator = 0.0
    xor     eax, eax
    mov     rcx, rdx
    and     rcx, -8                     # whole vectors of eight floats
.Lvec:
    cmp     rax, rcx
    jae     .Ltail
    vmovups ymm1, [rdi + rax*4]
    vmulps  ymm1, ymm1, [rsi + rax*4]
    vaddps  ymm0, ymm0, ymm1
    add     rax, 8
    jmp     .Lvec
.Ltail:                                 # fold 8 lanes down to 1
    vextractf128 xmm1, ymm0, 1
    vaddps  xmm0, xmm0, xmm1
    vhaddps xmm0, xmm0, xmm0
    vhaddps xmm0, xmm0, xmm0
.Lscalar:                               # remainder, fewer than 8 elements
    cmp     rax, rdx
    jae     .Ldone
    vmovss  xmm1, dword ptr [rdi + rax*4]
    vmulss  xmm1, xmm1, dword ptr [rsi + rax*4]
    vaddss  xmm0, xmm0, xmm1
    inc     rax
    jmp     .Lscalar
.Ldone:
    vzeroupper
    ret
    .size dot, . - dot
    .section .note.GNU-stack,"",@progbits
```

The vector body and the scalar tail are separate loops because masking is an AVX-512 feature; on AVX2 the remainder is always scalar, and forgetting it silently drops the last `n % 8` elements. The horizontal fold is shuffle-and-add because no vector instruction sums all lanes more cheaply. And the function ends in `vzeroupper` even though it returns a scalar, because the caller's code is entitled to assume the upper halves are clean.

**Intrinsics or assembly.** For anything wider than a handful of instructions, use intrinsics from C: the compiler schedules them, allocates registers, handles the prologue and inlines the result. Hand-written vector assembly wins when you need a specific instruction an intrinsic does not map to, or an exact sequence for constant-time work.

**Gate the feature, always.** An AVX-512 instruction on a machine without it is `SIGILL`, not a fallback: call `__builtin_cpu_supports("avx2")` before the AVX2 path, or use an ifunc resolver that picks the implementation at load time. Wide vectors also cost frequency on some Intel parts, so measure the whole program, not the kernel; which parts throttle changes per generation.

## Interop: assembly and C in the same binary

The normal arrangement is one direction: C declares the function, assembly defines it, and every call site is checked against the prototype — which is what makes the assembly testable and keeps the ABI assumptions in one file.

```c
/* kernel.h — the only interface the rest of the program sees */
#ifndef KERNEL_H
#define KERNEL_H
#include <stddef.h>

long sum_i64(const long *a, long n);          /* kernel.s */
void vec_add(float *restrict d, const float *a, const float *b, size_t n);
#endif
```

```make
# Makefile — the .s file goes through the driver, so -g and -march apply to it too
CFLAGS ?= -O2 -g -Wall -Wextra -fno-omit-frame-pointer

app: main.o kernel.o
	$(CC) $(CFLAGS) -o $@ $^

kernel.o: kernel.s
	$(CC) $(CFLAGS) -c -o $@ $<
```

Three facts sit in that example. On ELF there is no name mangling and no leading underscore, so `sum_i64` is the symbol; Mach-O prepends one, so the same source needs `_sum_i64` on macOS. `-g` has to reach the assembler or `objdump -S` cannot interleave source with the disassembly. Compiling `.s` through `$(CC)` rather than calling `as` keeps `-march` and the CFI flags consistent with the build.

**Inline assembly**, for instructions with no intrinsic. The extended syntax is `asm volatile (template : outputs : inputs : clobbers)` and each part is a promise:

```c
#include <stdint.h>

static inline uint64_t rdtsc(void) {
    uint32_t lo, hi;
    __asm__ volatile ("rdtsc" : "=a"(lo), "=d"(hi));   /* rdx:rax -> hi:lo */
    return ((uint64_t)hi << 32) | lo;
}

static inline void cpuid(uint32_t leaf, uint32_t *a, uint32_t *b,
                         uint32_t *c, uint32_t *d) {
    __asm__ volatile ("cpuid"
                      : "=a"(*a), "=b"(*b), "=c"(*c), "=d"(*d)
                      : "a"(leaf), "c"(0));
}
```

The `"=b"` constraint is doing real work: `rbx` is reserved by the compiler in position-independent code, and letting GCC allocate it means GCC saves and restores it around the block. Hand-writing `mov %rbx, ...` is how you get a crash in code that has nothing to do with yours.

The rules that keep inline assembly from becoming a bug generator:

1. Say what you destroy: `"cc"` for flags, `"memory"` if the instruction touches memory the compiler cannot see, and every clobbered register. A missing `"memory"` lets the compiler cache a value across your store.
2. `volatile` stops the block being deleted or reordered against other volatile operations; it is not a memory barrier. For ordering use `__atomic_thread_fence(__ATOMIC_SEQ_CST)`, not a hand-written `mfence`.
3. Prefer builtins: `__builtin_popcountll`, `__builtin_cpu_supports` and the `__atomic_*` family emit the right instruction with the right constraints and port to arm64. A whole function written inline belongs in a `.s` file, where it can be tested.

**Calling libc from assembly.** `printf` is variadic, so `al` must hold the number of vector registers used — `xor eax, eax` when there are none — and `rsp` must be 16-byte aligned at the call. A failure of either shows up inside `printf`'s prologue, which reads as a libc bug until you look at the caller.

**Struct arguments**, the rule hand-written code most often gets wrong: a struct of up to sixteen bytes is passed in registers (two eightbytes, in `rdi`/`rsi` or `xmm0`/`xmm1` depending on field types), anything larger by a hidden pointer in the first argument register and returned through another hidden pointer. That pointer shifts every later argument by one register, so a function that works with scalars and returns garbage with a struct argument is almost always off by one in its argument registers.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Stack misaligned at a `call` | Crash inside libc on a `movaps` or `vmovaps`, nowhere near your code | Keep `rsp % 16 == 0` before every `call`; audit each `sub rsp, N` |
| Clobbering a callee-saved register | The caller's variable changes silently, often several frames later | Push/pop `rbx, rbp, r12-r15`, or do not use them |
| AT&T versus Intel operand order | Assignments inverted; the value you load overwrites the destination | State the mode; `set disassembly-flavor intel` in gdb |
| `idiv` without `cqo`/`cdq` | Garbage quotient, or `SIGFPE` on plausible input | Sign-extend into `rdx` immediately before dividing |
| Assuming a caller-saved register survives a `call` | A loop counter resets or jumps after a library call | Move it to a callee-saved register or the stack |
| Signed versus unsigned branch | Negative values take the wrong path — `jl` on a huge unsigned | `jl`/`jg` for signed, `jb`/`ja` for unsigned, and comment it |
| Flags consumed by an intervening instruction | A conditional jump that fires "randomly" | Keep `cmp`/`test` adjacent to the jump |
| 32-bit index not sign-extended before scaling | A negative index zero-extends into a huge offset — wild read or write | `movsxd` the index, then `[base + index*scale]` |
| `syscall` clobbers `rcx` and `r11` | A return address or counter vanishes after a syscall | Treat both as destroyed; save them if needed |
| Missing `al` count on a variadic call | `printf` prints garbage floats or faults in the varargs prologue | `xor eax, eax` before the call when no vector registers are used |
| No `vzeroupper` after AVX | A measurable slowdown in the *caller*, not your function | Emit it on every exit path that used `ymm` |
| `.note.GNU-stack` missing | The binary gets no `GNU_STACK` header and runs with an executable stack | `.section .note.GNU-stack,"",@progbits` in every `.s` file |

## Debugging

Attach with `gdb ./app`, then `layout asm` and `layout regs` to see instructions and registers together; `si` steps one instruction and follows calls, `ni` steps over them, `finish` runs to the return. For a running process, `gdb -p PID` — subject to `ptrace_scope`, which is `1` by default on most distributions and blocks attaching to non-children. For a crash, `ulimit -c unlimited`, reproduce, then `coredumpctl gdb` on a systemd host; the core keeps the exact register state at fault.

- `x/16i $pc` — the next 16 instructions, so you see the whole basic block rather than guessing.
- `info registers` — all GPRs plus `rip` and `eflags`; the flags word tells you what the last `cmp` concluded.
- `x/8xg $rsp` — the return address and saved registers, which is how you spot a smashed stack.
- `b *0x401136` or `b *main+42` — break at an address when there is no line information.
- `addr2line -f -C -e app 0x401136` — map a raw address from a crash report back to a function and line.

A stack trace here is a list of return addresses, so its usefulness is entirely a question of symbols: with `-g` you get function and line, without it you get addresses to feed to `addr2line`, with a stripped binary you get `??` and must fall back to `info symbol $pc`. In optimised code the frame you are looking at may be inlined away, so trust the instruction pointer over the frame list. A missing frame mid-backtrace almost always means a hand-written function without CFI.

Three tells that identify the usual culprit: the faulting address is tiny — `0x0`, `0x8`, `0x18` — so a field is being loaded through a NULL pointer; look at the base register of the faulting instruction. The fault is on `movaps`/`vmovaps`/`movdqa` with a general-protection error, which is misalignment, not a bad pointer. Or `rip` is not inside any mapped module after a `ret`, which is a smashed return address from a buffer overrun.

For a freestanding binary, `strace -f ./app` is often the fastest debugger: it shows syscall numbers, arguments and return values, so a wrong `mmap` length or a bad `write` pointer is visible without gdb at all.

### A worked session

The shape of the common case: a vector kernel faults, and the fault is the caller's alignment. Addresses are illustrative; the register values and the instruction are what you read.

```text
$ gdb -q ./vec -ex 'set disassembly-flavor intel' -ex run
Program received signal SIGSEGV, Segmentation fault.
0x0000000000401184 in dot () at dot.s:14
14          vmovaps ymm1, [rdi + rax*4]
(gdb) x/i $pc
=> 0x401184 <dot+4>:  vmovaps ymm1,YMMWORD PTR [rdi+rax*4]
(gdb) info registers rdi rax
rdi            0x404060            4210784
rax            0x2                2
(gdb) p/x $rdi + $rax*4
$1 = 0x404068
(gdb) p $rdi % 32
$2 = 0
```

The faulting instruction is a vector move, so the first hypothesis is alignment rather than a bad pointer. `rdi` is 32-byte aligned; `rdi + 2*4` is not; `vmovaps` requires 32-byte alignment for `ymm` and raises a general-protection fault the kernel reports as `SIGSEGV`. The pointer arithmetic broke a guarantee the caller had honoured. Either use `vmovups`, which has no alignment requirement and costs nothing when the address happens to be aligned, or keep `vmovaps` and make alignment a documented precondition that the test harness asserts.

`x/8xg $rsp` completes the picture: a return address outside every loaded module, or arguments that do not match the call you think you made, is the fastest diagnosis of a smashed stack.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Program received signal SIGSEGV ... 0x0000000000000000 in ?? ()` | Dereference of NULL, or a jump through a NULL function pointer | `info registers`, then `x/i $pc` for the base register |
| `SIGFPE, Arithmetic exception` on `idiv`/`div` | Division by zero, or a quotient too large for the destination | Test the divisor; `cqo`/`cdq` before dividing |
| `SIGILL, Illegal instruction` | CPU lacks the feature (AVX-512 on an older chip), or execution ran into data | Check `/proc/cpuinfo`; use `-march` matching the target |
| `relocation R_X86_64_32S against '.data' can not be used when making a PIE object` | Absolute 32-bit addressing in position-independent code | `lea rax, [rip+sym]`, or build with `-fPIE -pie` |
| `undefined reference to 'printf'` when linking with `ld` | `ld` does not add libc for you | Link with `gcc`, or add `-lc` and `-dynamic-linker` |
| `ld: warning: foo.o requires executable stack (because the .note.GNU-stack section is executable)` | The note section is marked executable — usually a copy-pasted `,"x",` | Use `.note.GNU-stack,"",@progbits` |

One correction worth stating explicitly, because the opposite circulates widely: with plain `ld` from binutils 2.40, a missing `.note.GNU-stack` does **not** reliably produce a warning. What it produces is a linked binary with no `GNU_STACK` program header, which the kernel treats as an executable stack. Verified: `readelf -lW` on such a binary prints nothing for `GNU_STACK`; the same binary built with `.note.GNU-stack,"",@progbits` prints `GNU_STACK ... RW`. Check the program header; do not wait for a warning.

## Performance

The cost is memory latency first, then branch mispredictions, then missed vectorisation; instruction count is rarely the thing. Measure `perf stat` for IPC, `branch-misses` and `cache-misses` before touching code — low IPC with high cache misses is a data-layout problem, and no instruction-level rewrite fixes it.

1. Fix the algorithm and the data layout. SoA instead of AoS, and a smaller working set, beat any instruction selection.
2. Help the compiler vectorise: `-O3 -march=native`, `restrict` to kill aliasing doubts, and no loop-carried dependency it cannot prove away.
3. Take branches out of the hot loop — `cmov`, `setcc`, or sort the data so the branch predicts.
4. Reduce memory traffic: pack the struct, keep hot fields on one cache line, and keep per-thread counters on separate lines to avoid false sharing.
5. Remove calls from the hot loop — inline the leaf, or link with `-fno-plt` to skip the PLT indirection.

When a hand-written routine is slower than the compiler, the cause is nearly always that it reloads values from memory instead of keeping them in registers across the loop, or that it broke a vectorisation the compiler had managed by introducing an early exit. Diff the two disassemblies with `objdump --disassemble` before rewriting anything.

Two numbers worth carrying: a mispredicted branch costs on the order of 15–20 cycles on current cores, and a load that misses L1 but hits L3 costs roughly 40–70 cycles, with DRAM an order of magnitude worse. A 100-instruction loop with one unpredictable branch and one L3 miss is dominated by those two events, not by the hundred instructions.

## Security

- **A missing `.note.GNU-stack`** leaves the binary without a `GNU_STACK` header, which turns a stack overflow from a crash into a code-execution primitive. Add the section to every file and verify with `readelf -lW`.
- **No bounds checking anywhere** means one off-by-one in a copy loop is a direct arbitrary write. Check the length inside the assembly, and test the harness under ASan so the check is exercised.
- **Writing over a return address** is the ROP setup itself. Keep CFI and CET enabled, keep `endbr64` in place, and never store a code pointer in writable memory you do not have to.
- **Raw `syscall` bypasses libc hardening** — `O_NOFOLLOW`, seccomp filters and fortify checks all live above the ABI. Use the wrapper unless the raw ABI is the point, and if it is, apply the same checks yourself.
- **Data-dependent branches and memory indices leak** through the branch predictor and the cache. For secrets, use `cmov` and arithmetic selection, no secret-indexed tables, and verify with a timing harness rather than by inspection.
- **Constant-time code cannot be written in C and trusted.** A compiler may turn a mask into a branch or vectorise a comparison. If the property matters, write the sequence in assembly, confirm with `objdump` that no conditional branch survived, and add a timing test to CI.

## Testing and CI

Assembly has no single language-wide unit-test runner. Treat each exported routine as an ABI contract and call it from a small C or C++ harness. Test the normal result, zero-length and boundary inputs, signed and unsigned edge cases, register preservation, stack alignment, flags only when the interface promises them, and error/return conventions. Keep test vectors independent of the implementation so the harness does not merely repeat the same mistake.

For a NASM ELF64 object, a minimal build path is:

```bash
nasm -f elf64 -g -F dwarf -o build/routine.o src/routine.asm
cc -g tests/harness.c build/routine.o -o build/test-routine
./build/test-routine
```

The exact object format, linker flags and calling convention depend on the target OS and ABI; do not copy ELF64 commands into a Windows COFF or macOS Mach-O project. Inspect the object and disassembly (`readelf`, `objdump -drwC`) when a test fails. Cross-architecture CI can run a Linux user-mode binary through the matching QEMU user emulator when the target runtime libraries are available; emulator success is not a substitute for testing on the actual CPU. Keep a native runner in CI for every supported target architecture where possible.

Sources: [NASM command-line documentation](https://www.nasm.us/doc/nasm02.html), [QEMU user-mode emulation](https://www.qemu.org/docs/master/user/index.html).

## Review checklist

1. `rsp` is 16-byte aligned at every `call`; every `sub rsp, N` accounts for the return address already pushed.
2. Every callee-saved register the code writes is pushed on entry and popped on exit, in reverse order.
3. The syntax mode is stated in a comment and is consistent; every operand order was read in that mode.
4. Each comparison's signedness matches the data — `jl`/`jg` for signed, `jb`/`ja` for unsigned.
5. `cqo`/`cdq` precedes every `div`/`idiv`, and the divisor is checked for zero and for quotient overflow.
6. No value is assumed to survive a `call` unless it is callee-saved or on the stack; `rcx` and `r11` are never assumed to survive a `syscall`.
7. `.globl`, `.type`, `.size` and `.note.GNU-stack` are present; the symbol shows the right size in `readelf -sW`, and the binary shows `GNU_STACK ... RW` in `readelf -lW`.
8. Every buffer access is bounds-checked, and the check is covered by a test that would fail without it.
9. `vzeroupper` appears on every exit path that touched `ymm`; `endbr64` is present if IBT is on; `al` is zeroed before any variadic call using no vector registers.
10. The hand-written version is justified by a `perf` measurement in the commit message, and a portable C path exists and is tested.

## Primary sources and version checks

- [Intel 64 and IA-32 Architectures Software Developer Manuals](https://www.intel.com/content/www/us/en/developer/articles/technical/intel-sdm.html)
- [System V AMD64 psABI (current sources)](https://gitlab.com/x86-psABIs/x86-64-ABI)
- [System V AMD64 psABI 0.95 (mirrored PDF)](https://refspecs.linuxfoundation.org/elf/x86_64-abi-0.95.pdf)
- [GNU Assembler (as) manual](https://sourceware.org/binutils/docs/as/)
- [NASM documentation](https://www.nasm.us/doc/)
- [x86 instruction reference](https://www.felixcloutier.com/x86/)
- [GDB user manual](https://sourceware.org/gdb/current/onlinedocs/gdb/)
- [Linux syscall(2) manual page](https://man7.org/linux/man-pages/man2/syscall.2.html)
- [Linux kernel x86 architecture documentation](https://docs.kernel.org/arch/x86/)
