# C

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative and procedural; statically typed with compatibility rules and explicit/implicit conversions whose constraints are defined by the C standard |
| Runtime or VM | No mandatory managed VM; hosted or freestanding startup, library and runtime support depend on the implementation and target |
| Package and build tool | No package manager in the language; vcpkg, Conan, or distro `-dev` packages; Make, CMake, Meson |
| Test runner | No language-defined runner; `ctest` orchestrates test binaries, with frameworks such as Unity, CMocka or Check |
| Linter | `clang-tidy`, `cppcheck`, and the compiler itself under `-Wall -Wextra -Wconversion` |
| Formatter | `clang-format` with a committed `.clang-format` |
| Debugger | `gdb` / `lldb`, backed by ASan, UBSan, TSan and Valgrind |
| Profiler | `perf`, Valgrind Callgrind, `gprof`, Instruments on macOS |

## Snapshot

C is an imperative, statically typed language; its type compatibility and conversion rules are specific and do not permit arbitrary conversions (for example, an integer is not implicitly interchangeable with an object pointer, and a function pointer is not generally interchangeable with `void *`). Memory is usually managed explicitly through allocation APIs such as `malloc` and `free`; the language does not provide automatic ownership tracking or array bounds checking. Undefined behavior includes signed integer overflow, out-of-bounds access, invalid pointer use and violations of effective-type/aliasing rules; optimizers may assume a strictly conforming program does not perform undefined operations. C11 and later define a memory model with atomics and a threads library (the latter is optional in some implementations); POSIX threads are a platform API, not the C language itself. C23 is the current published ISO C standard checked on 2026-12-21. A hosted implementation provides the standard program startup contract (including `main`); a freestanding implementation has implementation-defined startup requirements, so `_start` is not a language-mandated step before `main`. Object files, libraries and startup code are implementation/toolchain details.

## Project structure

```
project/
  CMakeLists.txt          build definition; the single source of truth for flags
  Makefile                only if you are not using CMake — never both
  include/app/*.h         public headers, installed and included as <app/foo.h>
  src/*.c                 implementation, one translation unit per module
  src/internal/*.h        private headers shared only inside the build
  tests/test_foo.c        one test binary or one Unity suite per module
  third_party/            vendored code you do not edit
  .clang-format           formatting is a build artefact, not a preference
  .clang-tidy             lint policy, same reason
  build/                  out-of-tree; never committed
```

Beginners put declarations in `.c` files that two modules need, then duplicate them and drift; the header is the contract and belongs in `include/`. They also compile by listing `*.c` in a shell command and then wonder why the build works locally and not in CI — every source file must be named in the build definition. The third common misplacement is tests inside `src/`, which then get compiled into the shipped binary.

## Toolchain

```bash
# create — there is no scaffolder; the build file is the project
mkdir -p include/app src tests && touch CMakeLists.txt src/main.c

# dependencies
vcpkg install zlib                  # manifest mode: vcpkg.json + vcpkg install
conan install . --build=missing     # conanfile.txt / conanfile.py
apt install libcurl4-openssl-dev    # or: dnf install libcurl-devel
pkg-config --cflags --libs libcurl  # what to pass to cc when there is no CMake
```

```bash
# build — direct, for a single binary
# C17 is a conservative compatibility baseline; use -std=c23 when supported by your target compiler.
cc -std=c17 -O2 -g -Wall -Wextra -Wpedantic -Wshadow -Wconversion \
   -Wstrict-prototypes -Wmissing-prototypes -Iinclude src/*.c -o app

# build — CMake, the default for anything over one file
cmake -S . -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo \
      -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build build -j

# run
./app --config ./config.toml

# test
ctest --test-dir build --output-on-failure
ctest --test-dir build -R test_parse -V      # one suite, verbose

# lint
clang-tidy -p build src/*.c
cppcheck --enable=all --inconclusive --std=c17 -Iinclude src/
gcc -fanalyzer -c src/foo.c                  # GCC's built-in path analyser

# format
clang-format -i src/*.c include/app/*.h

# type-check only (no code, no link) — the compiler is the type checker
cc -std=c17 -fsyntax-only -Wall -Wextra -Iinclude src/foo.c

# package — static and shared libraries
cc -c -fPIC -O2 src/foo.c -o foo.o
ar rcs libfoo.a foo.o
cc -shared -fPIC -O2 src/foo.c -o libfoo.so
cmake --install build --prefix /usr/local
cpack --config build/CPackConfig.cmake       # tarball / deb / rpm from CPack

# debug
cc -g -O0 -fsanitize=address,undefined src/*.c -o app_san && ./app_san
cc -g -O1 -fsanitize=thread src/*.c -o app_tsan && ./app_tsan
valgrind --leak-check=full --track-origins=yes ./app
gdb -q ./app
```

## Idioms that matter

- **One `malloc`, one `free`, one owner.** Write the owner's name in a comment next to the allocation. Every double free and use-after-free in a C codebase traces back to an allocation with two plausible owners.
- **Single exit with `goto cleanup`.** Freeing on five error paths by hand means the sixth path you add next month leaks. `goto` forward to one label that frees in reverse order of acquisition is the standard kernel and GLib pattern.
- **`sizeof *p`, never `sizeof(Type)`.** `p = malloc(n * sizeof *p)` survives a type change of `p`; `sizeof(Type)` silently under-allocates after a refactor, and the compiler cannot warn.
- **`realloc` into a temporary.** `p = realloc(p, n)` leaks the original block when it fails. `tmp = realloc(p, n); if (!tmp) { /* p still valid */ } p = tmp;`.
- **`const` on every pointer that is only read, including the pointer itself.** `const char *const *argv` documents the contract and lets the optimiser assume no writes through it. It is the cheapest documentation in the language.
- **Fixed-width types at every boundary.** `int` is 32-bit on all mainstream ABIs but `long` is 64 on LP64 and 32 on Windows LLP64; `char` is signed on x86 and unsigned on ARM. `<stdint.h>` at anything serialised, on disk, or on a wire.
- **`snprintf` with the size, always.** It returns the length that *would* have been written, so `if (n < 0 || (size_t)n >= sizeof buf)` is the truncation check. avoid `strcpy`, `strcat` and `sprintf` in new code because they do not accept a destination capacity; use them only where the required capacity is proven. `gets` was removed in C11.
- **`memcpy` for disjoint, `memmove` when they may overlap.** Overlapping `memcpy` is UB, not "usually works" — the optimiser turns it into vector moves.
- **`struct S s = {0};` is free insurance.** A designated or zero initialiser costs nothing at `-O2` and eliminates the entire class of uninitialised-read bugs that MSan exists to find.
- **Use internal linkage deliberately.** Give file-private functions and objects `static` where appropriate. `extern` declarations are valid in `.c` files; duplicate external definitions can also arise from definitions in multiple translation units, not only from headers.
- **Check the return value before reading `errno`.** `errno` is meaningful when the API documents it for the reported failure; save it before calling code that might change it. POSIX `read`/`write`/`accept` can fail with `EINTR` when interrupted, and successful calls can also transfer fewer bytes than requested; retry/loop according to the API contract.
- **Atomics or a mutex, never `volatile`, for cross-thread flags.** `volatile` gives you no ordering and no atomicity; the compiler may still reorder around it. `<stdatomic.h>` with `memory_order_acquire`/`release` is the only correct answer.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Buffer overflow (stack or heap) | `*** stack smashing detected ***`, silent corruption, ASan `heap-buffer-overflow` | pass lengths with buffers, `snprintf`, size-aware APIs; run tests under ASan |
| Use after free | works in debug, garbage or crash under load; ASan names the free site | null the pointer after `free`, single owner, ASan in CI |
| Off-by-one in allocation | one byte short of the `'\0'`, then a heap overflow in `strcpy` | `malloc(n + 1)`, or `strdup`/`asprintf` |
| Uninitialised read | nondeterministic values, branch that flips with `-O2` | `= {0}`, `calloc`, MSan |
| Integer overflow in size arithmetic | `count * size` wraps to a small number, then a huge copy | check `if (n > SIZE_MAX / size) return -1;` before allocating |
| Signed/unsigned comparison | `len < 0` is always false, so a negative length becomes 4 GB | `-Wsign-compare`, keep lengths in `size_t`, validate at the boundary |
| Unchecked `malloc` | `NULL` deref under memory pressure only | check every allocation, or use a wrapper that aborts |
| Dangling pointer to a local | garbage after return, worse under inlining | return by value, or take an output parameter |
| Double free | `free(): double free detected in tcache 2`, heap corruption later | one owner, one free; `free(p); p = NULL;` |
| Format string built from input | crash, then arbitrary read/write | `printf("%s", user)`, never `printf(user)` |
| `strtok` on a string literal or shared buffer | crash, or state corruption between callers | `strtok_r` with an explicit save pointer, on a mutable copy |
| Implicit function declaration | wrong ABI, return value garbage, works on 32-bit and breaks on 64-bit | include the header; `-Werror=implicit-function-declaration` |
| Missing `volatile`/atomic on a shared flag | a spin loop that never exits at `-O2` | `<stdatomic.h>` or a mutex |
| `char` signedness for byte data | bytes ≥ 128 compare negative, UTF-8 mishandled | `unsigned char` / `uint8_t` for bytes, `char` only for text |
| Ignoring `EINTR` and short reads | truncated files, intermittent test failures | loop until `n == want`, retry on `EINTR` |
| `fgets`/`scanf` misuse | silent truncation, or an infinite loop on malformed input | check the return, consume the rest of the line |
| Aliasing violation (`-fstrict-aliasing`) | wrong value at `-O2`, correct at `-O0` | do not type-pun through casts; `memcpy` or a union |
| `free` on a non-heap or interior pointer | `free(): invalid pointer` | track ownership; never free an offset into a block |

## Debugging

Attach with `gdb -q ./app`, or `gdb -p <pid>` to a running process; build the target with `-g` and, for a bug that only appears optimised, `-g -O2` — a bug that changes behaviour with `-O2` is undefined behaviour, and the fix is a sanitizer build, not more breakpoints.

A stack trace tells you three things: the frame where the fault happened, the call chain that got there, and — with `bt full` — the local values at each level. Read the *first frame inside your own code*, not the innermost frame in libc; the fault is usually in the caller of the libc function that reported it, one line further down the listing. For a `SIGSEGV`, the faulting address in `info registers`/`x/i $pc` is the diagnosis: `0x0` is a null deref, a small offset like `0x8` is a null deref of a struct member, a plausible-looking pointer is use-after-free, and a wild address is stack corruption.

```bash
gdb -q ./app                              # run, bt, frame N, info locals, p var
gdb -batch -ex run -ex 'bt full' --args ./app --input bad.txt
break parse_config                         # or: break config.c:142
watch -l cfg->count                        # hardware watchpoint, stops on write
x/16xb buf                                 # inspect raw bytes
catch syscall write                        # break whenever the program writes output
ulimit -c unlimited && ./app               # then: gdb ./app core
valgrind --leak-check=full --track-origins=yes ./app
cc -g -fsanitize=address,undefined -fno-omit-frame-pointer src/*.c -o app_san
ASAN_OPTIONS=detect_leaks=1:abort_on_error=1 ./app_san
perf record -g ./app && perf report        # where the time goes, not what is wrong
```

The three tells that identify the usual culprit: **a value that is correct at `-O0` and wrong at `-O2`** is UB, almost always signed overflow or an aliasing violation; **a crash whose address is a heap pointer you already freed** is use-after-free, and ASan will name both the allocation and the free stack; **`conditional jump depends on uninitialised value` under Valgrind with `--track-origins=yes`** points at the exact stack or heap allocation that was never written.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `undefined reference to 'foo'` | The symbol was declared but never compiled in, or the library is missing/after its use | add the `.c` file or `-lfoo`; put libraries after objects on the link line |
| `multiple definition of 'x'; first defined here` | A definition (not a declaration) in a header, or a missing `static` | move it to one `.c`, or `static inline` in the header |
| `error: implicit declaration of function 'foo'` | No prototype in scope; the compiler assumes `int foo()` | include the header; `-Werror=implicit-function-declaration` |
| `warning: format '%d' expects 'int' but argument has type 'long'` | Mismatched varargs | `%ld`/`%" PRIu64` from `<inttypes.h>`, or cast deliberately |
| `*** stack smashing detected ***: terminated` | A stack buffer was overflowed past its canary | find the write with ASan; check every `strcpy`/`sprintf`/array index |
| `free(): invalid pointer` | Freed a pointer that was not returned by `malloc`, or a corrupted heap | look for an earlier overflow, not at the `free` |
| `malloc(): corrupted top size` | Heap metadata overwritten by a write past the end of a block | ASan will name the write; check `malloc(n)` vs `n + 1` |
| `Segmentation fault (core dumped)` | Dereferenced an invalid address | ASan first; `gdb ./app core` for the frame |
| `AddressSanitizer: heap-buffer-overflow ... WRITE of size 4` | Out-of-bounds write; the report names the allocation site | size the buffer from the length actually written |
| `runtime error: signed integer overflow: 2147483647 + 1` | UBSan caught signed overflow | compute in `unsigned`/`int64_t` and check before multiplying |
| `error: dereferencing pointer to incomplete type` | Only a forward declaration is visible | include the header that defines the struct |
| `fatal error: foo.h: No such file or directory` | Include path or a missing `-dev` package | `-Iinclude`, or install the `-dev`/`-devel` package |
| `relocation R_X86_64_32 ... can not be used when making a PIE object` | Object built without `-fPIC` linked into a PIE/shared object | rebuild everything with `-fPIC` |
| `error: expected ';' before '}' token` | Almost always a missing semicolon on the line *above* the reported one | look one line up, and at the end of the last struct member |

## Performance

The cost is almost never in the arithmetic. It is in memory: cache misses from pointer-chasing data structures, allocation and free traffic, and copies through intermediate buffers. Second is I/O — unbuffered `read`/`write` calls, `fsync` per record, `printf` in a loop. Third is the algorithm itself, which no compiler flag will fix.

Measure first with `perf record -g ./app && perf report` to find the function, then `perf stat` to see whether you are front-end bound, cache-miss bound, or branch-mispredict bound — the fix differs entirely. For allocation-heavy code, `valgrind --tool=massif` or `heaptrack` shows the peak and the callers.

1. **Fix the algorithm and the data structure.** A hash map instead of a linear scan is 1000x; no flag is 1000x.
2. **Fix the layout.** Struct-of-arrays instead of array-of-structs when you scan one field; keep hot fields in the first cache line; avoid a linked list where a contiguous array would do. This is usually worth more than `-O3`.
3. **Stop allocating in hot loops.** Arena or pool allocation, or a reusable buffer passed in by the caller. `malloc`/`free` is ~50–200 ns and breaks locality.
4. **Batch and buffer I/O.** `setvbuf` with a large buffer, or your own writer; one `write` of 64 KB instead of 1000 of 64 bytes is the whole win.
5. **`-O2` (not `-O3`), `-flto`, `-fno-plt`.** `-O2` is the sweet spot; `-O3` mainly helps vectorisable numeric loops and can hurt by bloating I-cache. `-march=native` only if you control the deployment machine.
6. **`restrict` on non-aliasing pointer parameters** in the few functions `perf` says matter. It unlocks vectorisation that the compiler otherwise cannot assume.
7. **`mmap` for large read-only files** instead of `read` into a buffer, when the access pattern is sequential or random-read.
8. **Prefetch** (`__builtin_prefetch`) only after `perf stat` shows LLC misses dominating, and only with a measured stride.

The waste of time: adding `-O3 -march=native` and hand-inlining small functions before profiling. On a memory-bound program this changes nothing measurable, and `-march=native` produces a binary that faults with `Illegal instruction` on the older CPU in production. Likewise `-ffast-math`: it silently breaks NaN and infinity handling and makes results non-reproducible — a correctness bug traded for noise-level speed.

## Security

- **Buffer overflow from an untrusted length.** The single largest class in C. Every copy takes a destination size, and the size is validated against the *actual* remaining space, not the nominal buffer size. Fix: `snprintf`, explicit bounds checks, and a build with `-D_FORTIFY_SOURCE=2` (requires optimisation) plus `-fstack-protector-strong`.
- **Format string vulnerability.** `printf(user_input)` lets an attacker read the stack with `%x` and write with `%n`. Fix: always `printf("%s", user_input)`; enable `-Wformat-security -Werror=format-security`.
- **Integer overflow converting to a heap overflow.** `malloc(hdr.len * sizeof(item))` where `len` comes off the wire wraps to a small allocation followed by a large copy. Fix: reject `len > SIZE_MAX / sizeof(item)` and cap lengths before allocating.
- **Use after free, escalated to code execution.** A freed object reallocated with attacker-controlled contents turns a crash into control-flow hijack. Fix: sanitizers in CI, single ownership, and `-fPIE -pie -Wl,-z,relro,-z,now` to make the exploit harder.
- **Command injection through `system()` and `popen()`.** Shell metacharacters in a filename or argument become commands. Fix: `fork`/`execv` with an argument vector, or `posix_spawn`; never interpolate into a shell string.
- **TOCTOU on files and predictable temp names.** `access()` then `open()`, or `tmpnam`, races an attacker with symlinks. Fix: `open` with `O_CREAT|O_EXCL` and mode `0600`, then operate on the descriptor; `mkstemp` for temp files.
- **Unvalidated `Content-Length`/length prefix and `recv` short reads.** Reading into a fixed buffer trusting the header. Fix: read into a growing buffer with a hard cap, and treat every length as hostile until checked.
- **Secrets in memory and in core dumps.** Keys left in a freed or stack buffer get written to disk. Fix: `explicit_bzero`/`memset_s`, disable core dumps for the process, and do not log request bodies.

## Review checklist

1. Every `malloc`/`calloc`/`realloc` has exactly one owning pointer, and a matching `free` on **every** path including error returns and early exits.
2. Every allocation return value is checked before use, and `realloc` goes into a temporary.
3. Every write into a buffer is bounded by a length that was passed in or validated — no `strcpy`, `strcat`, `sprintf`, `gets`.
4. Size arithmetic (`n * size`, `n + 1`) is overflow-checked before it reaches an allocation.
5. Lengths and indices are `size_t`; anything on disk or on a wire uses `<stdint.h>` fixed-width types and an explicit byte order.
6. Every pointer parameter is documented as borrowed or owned; every `const` that could be there, is.
7. No `volatile` used for synchronisation; shared state uses `<stdatomic.h>` or a mutex with a stated ordering.
8. All `errno`-setting calls are checked immediately, and `read`/`write` loops handle short counts and `EINTR`.
9. The build is clean under `-Wall -Wextra -Wconversion -Wshadow -Wpedantic -Werror`, and CI runs the test suite under ASan+UBSan, with a TSan run for anything threaded.
10. Every header has an include guard or `#pragma once`, includes what it uses, and declares no definitions.
11. Every `switch` on an enum has a `default` or covers all cases with `-Wswitch-enum` enabled; every fallthrough is marked `/* fall through */`.
12. No user-controlled string reaches a format string, a shell, or a `printf`-family call as the format argument.

## Primary sources and version checks

The release/standard statements and core language/runtime semantics in this reference were checked against the official sources below on 2026-12-21. Third-party tool recommendations are workflow choices, not normative language requirements; confirm their current CLI options and supported compiler/runtime matrix against the versions pinned by the project. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record it in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [ISO C working group (WG14)](https://www.open-std.org/JTC1/SC22/WG14/)
- [WG14 C23 DIS draft N3096](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3096.pdf)
- [C standard project information](https://www.iso.org/standard/82075.html)
