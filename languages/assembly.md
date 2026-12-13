# Assembly

**एक नज़र में (हिंदी):** मशीन का सीधा रूप — mnemonics में लिखा कोड। सीखने से समझ आता है कि कंप्यूटर असल में क्या करता है।

| | |
|---|---|
| पहला रिलीज़ | 1947–49 (first assemblers; EDSAC, Manchester) — Kathleen Booth and others, independently on several machines |
| Paradigm | Imperative, one statement per machine instruction |
| Typing | None — registers and memory are just bits |
| Memory | Fully manual: registers, stack, heap by hand |
| File extension | `.asm, .s, .S` |
| Current version | Architecture-dependent: x86-64, ARM64, RISC-V, 6502, MIPS |
| TIOBE, Dec 2026 | 19 (0.89%) |

## 1. What it is and where it is used

Assembly is the human-readable form of a CPU's instruction set: one line per machine instruction, with registers and memory addressed explicitly. Every other language eventually becomes this. Learning one architecture teaches what a compiler, a cache and a stack frame actually are.

**Used for:** bootloaders and firmware, device drivers, cryptographic routines, performance kernels, reverse engineering, embedded systems with tiny memory, exploit research and teaching.

## 2. Syntax foundations

```assembly
; x86-64, System V ABI (Linux) — sum of two integers
        .globl  add
add:
        movl    %edi, %eax      ; first argument into eax
        addl    %esi, %eax      ; add second argument
        ret                     ; result returned in eax
```

Registers (`rax`, `rbx`), an instruction per line, and labels for jumps. The calling convention decides where arguments live (registers or stack). Comments start with `;` on x86 assemblers, `#` on ARM.

## 3. Syntax highlighting — this language's tokens

How Assembly source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Assembly | Colour |
|---|---|---|
| Keyword | `mov, add, ret, .globl` | #569CD6 blue / #C678DD purple |
| Control keyword | `jmp, je, call, ret` | #C586C0 mauve / #C678DD purple |
| String | `"string"` | #CE9178 orange / #98C379 green |
| Comment | `; note` | #6A9955 green / #5C6370 grey |
| Number | `0x1F` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `add` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `%rax` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `%eax` | #9CDCFE light blue / #E06C75 red |
| Operator | `,` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Instructions and registers often get separate colours; numeric literals in hex are common. Reading assembly quickly is mostly about spotting jumps and memory operands (`(%rdi)`).

## 4. Strengths

- Total control over the machine: cycles, registers, cache lines.
- Smallest and fastest possible code where it matters.
- Essential for understanding how languages and CPUs really work.
- Required for bootloaders, drivers and some security work.
- No runtime, no dependencies.

## 5. Weaknesses and traps

- Architecture-specific — nothing ports.
- Extremely slow to write and error-prone.
- No types, no safety, no libraries.
- Reading it requires knowing the ABI and the CPU manual.
- Almost always the wrong choice for application logic.

## 6. Common mistakes

- Clobbering callee-saved registers without restoring them.
- Mismatching stack alignment before a call.
- Forgetting that flags change after most instructions.
- Assuming memory ordering that the CPU does not guarantee.
- Hand-writing what a compiler already optimises better.

## 7. Best practices in 2026

- Write it only inside a profiled hotspot, with the compiler's output as the starting point.
- Document the ABI and register usage at the top of the file.
- Use the assembler's macros and constants instead of magic numbers.
- Test against a C reference implementation for identical results.
- Check with a disassembler and a debugger, not by reading.
- Prefer intrinsics or inline assembly in C/C++ over a whole assembly module.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Assemblers | GAS, NASM, MASM, llvm-mc |
| Debuggers | gdb, lldb, radare2 |
| Disassembly | objdump, Ghidra, IDA |
| Emulators | QEMU, simulators per architecture |
| Docs | Intel/AMD manuals, ARM ARM, RISC-V spec |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the assembly idiom: the calling convention, the stack frame and flag-based branching | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you write firmware, a bootloader, a driver, or squeeze the last cycles out of a measured hotspot, or you are learning how machines work.
- **Avoid when:** any application, service or script — the maintenance cost is never worth it.
- **Compared with:** the lowest level you can reasonably write; C is the sane floor for systems work; Rust and Zig give control with safety.
