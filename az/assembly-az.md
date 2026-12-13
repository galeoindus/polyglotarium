# Assembly — A to Z (complete reference)

**एक नज़र में (हिंदी):** Assembly में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 42 |
| Operators and punctuation | 14 |
| Number / literal forms | 9 |
| Data types | 10 |
| Built-ins listed | 11 |
| Official reference | https://www.felixcloutier.com/x86/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Preprocessor / macro | #C586C0 mauve / #C678DD purple |
| Variable / register | #9CDCFE light blue / #E06C75 red |

Assembly has no keywords in the programming-language sense: each line is one CPU instruction plus assembler directives. This list is x86-64 (AT&T/GAS and Intel syntax overlap).

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `add` | Keyword | Add | #569CD6 blue / #C678DD purple |
| `and` | Keyword | Bitwise AND | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `call` | Control keyword | Call a subroutine | #C586C0 mauve / #C678DD purple |
| `cmp` | Keyword | Compare and set flags | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `db` | Preprocessor / macro | Emit bytes | #C586C0 mauve / #C678DD purple |
| `dd` | Preprocessor / macro | Emit double words | #C586C0 mauve / #C678DD purple |
| `dec` | Keyword | Decrement by one | #569CD6 blue / #C678DD purple |
| `div` | Keyword | Unsigned divide | #569CD6 blue / #C678DD purple |
| `dw` | Preprocessor / macro | Emit words | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `equ` | Preprocessor / macro | Define a constant | #C586C0 mauve / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `global` | Preprocessor / macro | Export a symbol | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `idiv` | Keyword | Signed divide | #569CD6 blue / #C678DD purple |
| `imul` | Keyword | Signed multiply | #569CD6 blue / #C678DD purple |
| `inc` | Keyword | Increment by one | #569CD6 blue / #C678DD purple |
| `int` | Keyword | Software interrupt | #569CD6 blue / #C678DD purple |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `je` | Control keyword | Jump if equal | #C586C0 mauve / #C678DD purple |
| `jg` | Control keyword | Jump if greater | #C586C0 mauve / #C678DD purple |
| `jl` | Control keyword | Jump if less | #C586C0 mauve / #C678DD purple |
| `jmp` | Control keyword | Unconditional jump | #C586C0 mauve / #C678DD purple |
| `jne` | Control keyword | Jump if not equal | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lea` | Keyword | Load effective address | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `mov` | Keyword | Copy a value between registers or memory | #569CD6 blue / #C678DD purple |
| `mul` | Keyword | Unsigned multiply | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nop` | Keyword | Do nothing | #569CD6 blue / #C678DD purple |
| `not` | Keyword | Bitwise complement | #569CD6 blue / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `or` | Keyword | Bitwise OR | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `pop` | Keyword | Pop from the stack | #569CD6 blue / #C678DD purple |
| `push` | Keyword | Push onto the stack | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `rax` | Variable / register | Accumulator register | #9CDCFE light blue / #E06C75 red |
| `rbp` | Variable / register | Frame pointer | #9CDCFE light blue / #E06C75 red |
| `rbx` | Variable / register | Base register | #9CDCFE light blue / #E06C75 red |
| `rcx` | Variable / register | Counter register | #9CDCFE light blue / #E06C75 red |
| `rdx` | Variable / register | Data register | #9CDCFE light blue / #E06C75 red |
| `ret` | Control keyword | Return from a subroutine | #C586C0 mauve / #C678DD purple |
| `rsp` | Variable / register | Stack pointer | #9CDCFE light blue / #E06C75 red |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `section` | Preprocessor / macro | Start a section of the object file | #C586C0 mauve / #C678DD purple |
| `shl` | Keyword | Shift left | #569CD6 blue / #C678DD purple |
| `shr` | Keyword | Shift right | #569CD6 blue / #C678DD purple |
| `sub` | Keyword | Subtract | #569CD6 blue / #C678DD purple |
| `syscall` | Keyword | Enter the operating system | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `test` | Keyword | Bitwise AND that sets flags | #569CD6 blue / #C678DD purple |

### X

| Word | Category | What it does | Colour |
|---|---|---|---|
| `xor` | Keyword | Bitwise exclusive OR | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `mov` | Operator | Copy a value, the most common instruction | #D4D4D4 grey / #56B6C2 cyan |
| `lea` | Operator | Load an address, often used for arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `add / sub` | Operator | Add and subtract | #D4D4D4 grey / #56B6C2 cyan |
| `imul / idiv` | Operator | Signed multiply and divide | #D4D4D4 grey / #56B6C2 cyan |
| `cmp / test` | Operator | Set flags without storing a result | #D4D4D4 grey / #56B6C2 cyan |
| `jmp` | Operator | Unconditional jump | #D4D4D4 grey / #56B6C2 cyan |
| `je / jne / jz / jnz` | Operator | Jump on equality or zero | #D4D4D4 grey / #56B6C2 cyan |
| `jg / jl` | Operator | Signed greater and less | #D4D4D4 grey / #56B6C2 cyan |
| `call / ret` | Operator | Call and return from a subroutine | #D4D4D4 grey / #56B6C2 cyan |
| `push / pop` | Operator | Stack operations | #D4D4D4 grey / #56B6C2 cyan |
| `and / or / xor / not` | Operator | Bitwise operations | #D4D4D4 grey / #56B6C2 cyan |
| `shl / shr / sar` | Operator | Shifts, `sar` preserves the sign | #D4D4D4 grey / #56B6C2 cyan |
| `syscall / int 0x80` | Operator | Enter the kernel | #D4D4D4 grey / #56B6C2 cyan |
| `nop` | Operator | No operation, used for alignment | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Decimal immediate | #569CD6 blue / #D19A66 orange |
| `0x2A` | Hexadecimal immediate | #569CD6 blue / #D19A66 orange |
| `0b101010` | Binary immediate, assembler dependent | #569CD6 blue / #D19A66 orange |
| `$-1 / 0xFF` | Negative in two's complement | #569CD6 blue / #D19A66 orange |
| `$1.5 (no)` | No floats in general registers — use xmm | #569CD6 blue / #D19A66 orange |
| `'A'` | Character code, 65 | #569CD6 blue / #D19A66 orange |
| `(%rdi)` | Memory operand, dereference a register | #569CD6 blue / #D19A66 orange |
| `8(%rax)` | Base plus displacement | #569CD6 blue / #D19A66 orange |
| `$1,000 (no)` | Commas separate operands, not digits | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `byte` | 8 bits | #4EC9B0 teal / #E5C07B yellow |
| `word` | 16 bits | #4EC9B0 teal / #E5C07B yellow |
| `dword` | 32 bits | #4EC9B0 teal / #E5C07B yellow |
| `qword` | 64 bits | #4EC9B0 teal / #E5C07B yellow |
| `xmm / ymm / zmm` | 128, 256, 512-bit vector registers | #4EC9B0 teal / #E5C07B yellow |
| `rax..r15` | 64-bit general registers | #4EC9B0 teal / #E5C07B yellow |
| `eax..r15d` | 32-bit views | #4EC9B0 teal / #E5C07B yellow |
| `al / ah` | 8-bit views | #4EC9B0 teal / #E5C07B yellow |
| `rip` | Instruction pointer | #4EC9B0 teal / #E5C07B yellow |
| `rsp / rbp` | Stack and frame pointers | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `cmovz / cmovnz` | Built-in function | Conditional move | #DCDCAA yellow / #61AFEF blue |
| `cpuid` | Built-in function | Query CPU features | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lock cmpxchg` | Built-in function | Atomic compare and exchange | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `mfence` | Built-in function | Memory barrier | #DCDCAA yellow / #61AFEF blue |
| `movzx / movsx` | Built-in function | Move with zero or sign extension | #DCDCAA yellow / #61AFEF blue |
| `mul / div` | Built-in function | Unsigned multiply and divide | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `prefetcht0` | Built-in function | Prefetch a cache line | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `rdtsc` | Built-in function | Read the timestamp counter | #DCDCAA yellow / #61AFEF blue |
| `rep movsb` | Built-in function | Copy a block of memory | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sete / setne` | Built-in function | Set a byte from a flag | #DCDCAA yellow / #61AFEF blue |

### X

| Word | Category | What it does | Colour |
|---|---|---|---|
| `xchg` | Built-in function | Exchange two values | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.asm`, `.s`, `.S` (preprocessed) |
| Syntax | Intel and AT&T differ in operand order |
| Comment | `;` on most assemblers, `#` on GAS for ARM |
| Assembler | nasm, gas, masm, llvm-mc |
| Output | An object file, then linked into an executable |

## Part 7 — What the machine actually runs

This *is* the binary: the assembler turns each mnemonic into one machine instruction, and the linker resolves addresses. A 64-bit register holds a two's complement integer, so `0xFFFFFFFFFFFFFFFF` is −1. Floating point lives in `xmm` registers as IEEE-754. Memory is byte-addressed, and every load or store is a chance to corrupt something — which is why the calling convention and stack alignment must be followed exactly.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `libc (linked)` | printf, malloc, strlen through the C ABI |
| `syscalls (Linux)` | read, write, open, close, mmap, exit |
| `Win32 API` | VirtualAlloc, WriteFile, ExitProcess |
| `Interrupts (DOS)` | int 21h file and console services |
| `Registers` | General, segment, floating-point and vector registers |
| `Directives` | section, global, db, dw, dd, equ |
| `SIMD instructions` | SSE and AVX vector operations |

## Reading tip

Memory operands (`(%rdi)`, `[rax+8]`) and immediates (`$1`, `0x10`) are the tokens to read carefully — most assembly bugs are addressing mistakes, not instruction mistakes.
