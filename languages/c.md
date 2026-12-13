# C

**एक नज़र में (हिंदी):** आधुनिक कंप्यूटिंग की नींव — Unix, Linux, Windows, Python और Java का रनटाइम सब C में लिखा है। छोटी, तेज़, खतरनाक।

| | |
|---|---|
| पहला रिलीज़ | 1972 — Dennis Ritchie, Bell Labs |
| Paradigm | Procedural, imperative |
| Typing | Static, weak (implicit conversions everywhere) |
| Memory | Manual: malloc / free, pointers, undefined behaviour on mistakes |
| File extension | `.c, .h` |
| Current version | C23 (ISO/IEC 9899:2024) |
| TIOBE, Dec 2026 | 2 (12.13%) |

## 1. What it is and where it is used

C is a small language that maps closely onto the machine: pointers, manual memory, and almost no runtime. It is the substrate of operating systems, language runtimes, embedded firmware and every library other languages call into.

**Used for:** operating system kernels, embedded firmware and microcontrollers, device drivers, language runtimes (CPython, JVM, V8), databases (SQLite, PostgreSQL internals), high-performance libraries.

## 2. Syntax foundations

```c
#include <stdio.h>
#include <stdlib.h>

typedef struct { double amount; const char *status; } Order;

static double total(const Order *rows, size_t n) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        if (rows[i].status[0] == 'c') continue;   /* cancelled */
        sum += rows[i].amount;
    }
    return sum * 1.18;                            /* GST */
}

int main(void) {
    Order rows[] = {{1000.0, "paid"}, {500.0, "cancelled"}};
    printf("Total: %.2f\n", total(rows, sizeof rows / sizeof rows[0]));
    return 0;
}
```

Every statement ends with a semicolon; blocks use braces. There are no classes, strings or collections in the language — only structs, pointers and arrays, with libraries providing the rest. `#include` is textual inclusion, not a module system.

## 3. Syntax highlighting — this language's tokens

How C source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in C | Colour |
|---|---|---|
| Keyword | `int, struct, typedef, static` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, for, continue` | #C586C0 mauve / #C678DD purple |
| String | `"paid"` | #CE9178 orange / #98C379 green |
| Comment | `/* note */` | #6A9955 green / #5C6370 grey |
| Number | `1.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `->` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Preprocessor lines (`#include`, `#define`) usually get their own colour. `sizeof`, `NULL` and `size_t` are not keywords but colour as constants or types in modern grammars.

## 4. Strengths

- Predictable performance and tiny footprint — nothing between you and the hardware.
- Every platform has a C compiler; it is the universal ABI.
- The language is small enough to learn completely in weeks.
- Deterministic memory layout makes it right for drivers and firmware.
- Enormous body of existing code and libraries.

## 5. Weaknesses and traps

- No memory safety: buffer overflows and use-after-free are the default failure mode.
- No bounds checking, no exceptions, no generics, no namespaces.
- Undefined behaviour means a bug can look fine in testing and corrupt memory in production.
- Manual memory management is error-prone at scale.
- String handling is a footgun (`strcpy`, `sprintf`).

## 6. Common mistakes

- Off-by-one errors when allocating `n` bytes for `n+1` characters.
- Using a pointer after `free`, or freeing twice.
- Ignoring the return value of `malloc`, `read` or `write`.
- Mixing signed and unsigned arithmetic in comparisons.
- Assuming `char` is signed (or unsigned) across platforms.

## 7. Best practices in 2026

- Compile with `-Wall -Wextra -Werror` and run ASan/UBSan in CI.
- Use static analysis (clang-tidy, cppcheck) and fuzzing (libFuzzer, AFL).
- Prefer `snprintf` over `sprintf`; use bounded copies.
- Keep functions small, pass explicit lengths with every buffer.
- For new systems code, seriously consider Rust or Zig before choosing C.
- Write unit tests with Unity or CMocka; keep a memory-leak check in the pipeline.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Compiler | GCC, Clang, MSVC, TCC |
| Build | Make, CMake, Meson, Ninja |
| Debug / analyse | gdb, lldb, Valgrind, ASan, UBSan |
| Static analysis | clang-tidy, cppcheck, Coverity |
| Testing | Unity, CMocka, GoogleTest (C++) |
| Packages | vcpkg, Conan, system packages |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the C idiom: pointers, manual memory ownership and the preprocessor | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you write kernels, drivers, firmware, or a library that must be callable from everywhere, or you need exact memory control.
- **Avoid when:** business applications, web services, or anything where a memory bug becomes a security incident you cannot afford.
- **Compared with:** far smaller than C++; faster to compile; less safe than Rust or Zig; the common ancestor of C++, Java, C#, Go and Rust syntax.
