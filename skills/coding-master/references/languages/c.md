# C

## Snapshot
Statically typed, compiled, manual memory, no bounds checks, undefined behaviour is real and dangerous (the optimiser assumes it never happens). Pointers are the core abstraction. `int` is 32-bit on every mainstream ABI; `long` is 64 on Linux/macOS and 32 on Windows — use `<stdint.h>` types.

## Layout and commands
```
Makefile | CMakeLists.txt | meson.build
include/*.h          public headers
src/*.c              implementation
tests/               ctest / Unity / cmocka
```
```bash
cc -std=c17 -Wall -Wextra -Wpedantic -Wshadow -Wconversion -Werror -g -O2 src/*.c -o app
cc -g -fsanitize=address,undefined src/*.c -o app_san && ./app_san
cc -g -fsanitize=thread src/*.c -o app_tsan && ./app_tsan
valgrind --leak-check=full --track-origins=yes ./app
clang-tidy src/*.c -- -std=c17
cppcheck --enable=all --inconclusive src/
cmake -S . -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo && cmake --build build
gdb ./app                          # run, bt, frame N, p var, watch var
perf record -g ./app && perf report
```

## Idioms that matter
- Check every allocation and every return value that can fail; `malloc` can return `NULL`.
- One owner per allocation, and one `free` for one `malloc`. Name the owner in a comment.
- Single exit with `goto cleanup` is the cleanest way to free on error paths.
- `sizeof *p` not `sizeof(Type)`; `calloc` when zero-init is wanted; `realloc` into a temporary pointer.
- `const` on every pointer that is read-only, including `const char *const`.
- Fixed-width types from `<stdint.h>` for anything on the wire or on disk.
- `snprintf` with a size; never `strcpy`, `strcat`, `sprintf`, `gets`.
- `memcpy` for non-overlapping, `memmove` when ranges may overlap.
- Struct initialisers zero-initialise: `struct S s = {0};` — cheap insurance.
- `static` for file-local functions; `extern` only in headers with include guards.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Buffer overflow | stack smashing, silent corruption, ASan hit | bounds check, `snprintf`, size-aware APIs |
| Use after free | random crashes, wrong data | set the pointer to `NULL` after free; ASan |
| Double free | heap corruption | one owner, one free |
| Uninitialised read | garbage values, nondeterminism | `= {0}`, MSan |
| Off-by-one in `malloc(n)` | one byte short of the terminator | `malloc(n + 1)`, `strdup` |
| Integer overflow in size maths | tiny allocation, huge copy | check `a * b` before allocating; `size_t` |
| Signed/unsigned comparison | negative treated as huge | `-Wsign-compare`, explicit casts |
| Missing `NULL` check | segfault at a deref | check at the boundary |
| Dangling pointer to a local | garbage after return | return a copy, or take an output parameter |
| `fgets`/`scanf` misuse | truncation or an infinite loop | check the return, consume the line |
| `strtok` on a `const` string | crash or UB | copy first, or use `strtok_r` |
| Missing `volatile`/atomic on shared flags | spin loop never exits | `<stdatomic.h>` or a mutex |
| Implicit function declaration | wrong ABI, garbage return | include the header; `-Werror=implicit-function-declaration` |
| `free` on a non-heap pointer | crash | track ownership |
| Signed `char` for bytes ≥ 128 | wrong comparisons | `unsigned char` for byte data |

## Debugging
`-g -O0` while debugging, `-g -O2` when the bug only appears optimised (that means UB — use the UB sanitizer). `gdb`: `bt`, `frame`, `info locals`, `watch -l var`, `break file:line`, `x/16xb ptr`. A segfault with a bad address in the backtrace: run under ASan first, it names the exact allocation and free site. `valgrind --track-origins=yes` for "conditional jump depends on uninitialised value". Core dumps: `ulimit -c unlimited`, then `gdb ./app core`.

## Error decoder
`undefined reference` → not linked (check the library order and `-l`). `multiple definition` → a definition in a header. `segmentation fault` → ASan + gdb. `stack smashing detected` → overflow. `free(): invalid pointer` → heap corruption elsewhere. Full table: `../core/error-message-decoder.md`.

## Performance
Measure with `perf`; assume nothing. Wins in order: better algorithm, better data layout (arrays of structs vs structs of arrays, cache locality), fewer allocations, `-O2/-O3` and `-march=native` only for the target machine, `restrict` on non-aliasing pointers, avoid `malloc` in hot loops (arena/pool), I/O buffering, `mmap` for large files. `-flto` at the end.

## Review checklist
1. Every `malloc` has a matching `free` on **every** path, including error returns.
2. Every array write is bounds-checked against a size that is passed, not assumed.
3. No unbounded `strcpy`/`sprintf`/`strcat`.
4. All sizes in `size_t`, all wire values in fixed-width types.
5. Every pointer parameter documented as borrowed or owned.
6. Builds clean under `-Wall -Wextra -Wconversion -Wshadow -Werror` and runs clean under ASan+UBSan.
7. No `volatile` misuse for synchronisation; atomics or a mutex.
8. Tests run under the sanitizers in CI.
