# C

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative and procedural, with optional concurrency since C11. Statically typed but loosely checked: arithmetic conversions are value-preserving promotions, pointer conversions are mostly explicit, and almost nothing is verified at run time |
| Standard / current edition | ISO/IEC 9899:2024, edition 5, published 2024-10-31, informally "C23". ISO/IEC 9899:2018 ("C17") is withdrawn. The next revision is in progress at WG14 as C2y |
| Runtime or VM | None in the managed sense. A *hosted* implementation supplies CRT startup, the standard library and the process entry contract; a *freestanding* one supplies only the language and expects `_start` or the target's equivalent |
| Package and build tool | No package manager and no build tool in the language. vcpkg or Conan for dependencies, CMake for builds (Meson and plain Make for small trees), `pkg-config` for system libraries |
| Test runner | None defined. `ctest` orchestrates test binaries registered with `add_test`; frameworks are Unity, CMocka, Check, greatest, or a `main` full of `assert` |
| Linter | `clang-tidy`, `cppcheck`, GCC `-fanalyzer`, Clang Static Analyzer, plus the compiler under `-Wall -Wextra -Wconversion -Wshadow -Wpedantic` |
| Formatter | `clang-format` driven by a committed `.clang-format`; `indent` for legacy trees |
| Debugger | `gdb` or `lldb`, backed by ASan, UBSan, TSan, MSan and Valgrind |
| Profiler | `perf` on Linux, Valgrind Callgrind and Massif, `gprof`, `heaptrack`, Instruments on macOS, VTune on x86 |
| Release cadence | A new ISO standard roughly every 11 years (C90, C99, C11, C18, C23), with Defect Reports between. Compilers ship features years before ratification and lag years after — GCC 15 defaults to `-std=gnu23`, older toolchains still default to gnu17 |
| Where it is used | OS kernels, embedded and firmware, language runtimes, databases and storage engines, cryptographic libraries, network stacks, video codecs, and the bottom layer of essentially every FFI |

## Snapshot

C is an imperative, statically typed language whose type compatibility and conversion rules are specific and do not permit arbitrary conversions: an integer is not implicitly interchangeable with an object pointer, a function pointer is not generally interchangeable with `void *`, and converting between pointer types requires a cast the compiler will not check for you. Memory is managed explicitly through `malloc` and friends; the language provides no ownership tracking, no bounds checking and no lifetime verification.

What matters most is the behaviour the standard leaves undefined. Signed integer overflow, out-of-bounds access, invalid pointer use and violations of the effective-type/aliasing rules are all undefined, and the optimiser may assume a strictly conforming program never performs them. This is the single most important fact about reading C: a program that works at `-O0` and breaks at `-O2` is not a compiler bug, it is a program with undefined behaviour that the optimiser finally exploited.

C11 and later define a memory model with atomics and an optional threads library; `__STDC_NO_THREADS__` is defined by implementations that omit `<threads.h>`. POSIX threads are a platform API layered on top, not part of the language.

A hosted implementation provides the standard startup contract, including `main`; a freestanding one has implementation-defined startup requirements, so `_start` is not a language-mandated step before `main` — it is a convention of the platform's CRT.

## History and versions

Which standard a construct arrived in is how you decide whether you may use it.

| Edition | ISO number | What it added |
|---|---|---|
| C89/C90 | X3.159-1989, ISO/IEC 9899:1990 | Prototypes, `void`, `const`, `volatile`, `enum`, the standard library |
| C95 | Amd 1 to 9899:1990 | Wide characters, digraphs, `<iso646.h>`, `<wchar.h>` |
| C99 | ISO/IEC 9899:1999 | `//` comments, `long long`, `_Bool`, VLAs, designated initialisers, compound literals, `restrict`, `inline`, `<stdint.h>`, `<tgmath.h>`, hex floats, variadic macros |
| C11 | ISO/IEC 9899:2011 | `_Generic`, `_Static_assert`, `_Atomic` and `<stdatomic.h>`, optional `<threads.h>`, `_Alignas`, `_Noreturn`, `aligned_alloc`, `quick_exit`, `gets` removed, `__STDC_NO_*__` |
| C17/C18 | ISO/IEC 9899:2018 | Defect fixes only. No new features, no new library functions. Safe as a portability floor |
| C23 | ISO/IEC 9899:2024 | `nullptr`, `typeof`, `auto` inference, `constexpr`, `[[attributes]]`, `_BitInt(N)`, binary literals and `'` separators, `#embed`, `__VA_OPT__`, `unreachable()`, `memalignment()`, `bool`/`static_assert`/`alignas` as keywords, mandatory two's complement, `strdup`, `memset_explicit`, `free_sized`; trigraphs and K&R definitions removed |
| C2y | in progress | WG14's next revision. Not ratified; do not write to it. Check the WG14 document register for status |

`-std=c17` is the conservative default for libraries that must build on older toolchains, and it is what the build line below uses. `-std=c23` is fine for application code on GCC 15+, recent Clang and MSVC with `/std:c23`; check the current release of your compiler before assuming a C23 feature is present.

## Language tour

```c
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct point { double x, y; };                 /* a struct is a value */
typedef struct table table;                   /* opaque handle: callers see the name */
static const struct point origin = { .x = 0.0, .y = 0.0 };   /* rest is zero */

static double norm2(struct point p)           /* by value: callee cannot affect caller */
{
    return p.x * p.x + p.y * p.y;
}

static void move_by(struct point *p, double dx, double dy)   /* by pointer: mutation */
{
    if (p == NULL)
        return;
    p->x += dx;
    p->y += dy;
}

int main(void)
{
    struct point p     = { 3.0, 4.0 };
    const char  *s     = "hello";
    int          arr[] = { 5, 3, 9, 1 };
    size_t       n     = sizeof arr / sizeof arr[0];

    move_by(&p, 1.0, -1.0);
    printf("%.2f %.2f %.2f\n", p.x, p.y, norm2(p));
    printf("elems=%zu strlen=%zu\n", n, strlen(s));

    qsort(arr, n, sizeof arr[0], cmp_int);
    for (size_t i = 0; i < n; i++)
        printf("%d%c", arr[i], i + 1 == n ? '\n' : ' ');

    uint32_t magic = 0xDEADBEEFu;             /* fixed width at every boundary */
    printf("magic=%08" PRIx32 "\n", magic);
    return EXIT_SUCCESS;
}
```

Three things there are the whole language in miniature. Arrays decay to pointers everywhere except under `sizeof`, `_Alignof` and when bound to a reference — which is why `sizeof arr / sizeof arr[0]` is idiomatic and why passing an array to a function loses its length. Structs are values, so `struct point` copies on assignment and on argument passing, which is either the cheapest thing in the program or the most expensive, depending on size. And `const` applies to whatever is to its left, so `const char *` is a mutable pointer to immutable characters and `char *const` is the reverse.

## Project structure

```text
project/
  CMakeLists.txt          build definition; the single source of truth for flags
  Makefile                only if you are not using CMake — never both
  include/app/*.h         public headers, installed and included as <app/foo.h>
  src/*.c                 implementation, one translation unit per module
  src/internal/*.h        private headers shared only inside the build
  tests/test_foo.c        one test binary or one Unity suite per module
  tests/data/*            fixtures at the exact byte layout the code expects
  third_party/            vendored code you do not edit
  .clang-format           formatting is a build artefact, not a preference
  .clang-tidy             lint policy, same reason
  build/                  out-of-tree; never committed
```

Beginners put declarations in `.c` files that two modules need, then duplicate them and drift; the header is the contract and belongs in `include/`. They also compile by listing `*.c` in a shell command and then wonder why the build works locally and not in CI — every source file must be named in the build definition, because `cc src/*.c` sorts by shell glob and a file added in a subdirectory simply vanishes. The third misplacement is tests inside `src/`, which get compiled into the shipped binary; the fourth is a header that relies on another header having been included first, which makes include order in every `.c` file load-bearing.

A public header must be self-contained: it includes everything it uses, declares no definitions, and compiles when included first in an otherwise empty translation unit.

## Toolchain

```bash
# create — there is no scaffolder; the build file is the project
mkdir -p include/app src tests && touch CMakeLists.txt src/main.c

# dependencies
vcpkg install zlib                  # manifest mode: vcpkg.json + vcpkg install
```

```bash
# build — direct, for a single binary
# C17 is a conservative baseline; use -std=c23 when your compiler supports it.
cc -std=c17 -O2 -g -Wall -Wextra -Wpedantic -Wshadow -Wconversion \
   -Wstrict-prototypes -Wmissing-prototypes -Iinclude src/*.c -o app

# build — CMake, the default for anything over one file
cmake -S . -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo \
      -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build build -j

# test
ctest --test-dir build --output-on-failure

# lint
clang-tidy -p build src/*.c
cppcheck --enable=all --inconclusive --std=c17 -Iinclude src/
gcc -fanalyzer -c src/foo.c                  # GCC's built-in path analyser

# format
clang-format -i src/*.c include/app/*.h
clang-format --dry-run --Werror src/*.c      # what CI runs

# type-check only (no code, no link) — the compiler is the type checker
cc -std=c17 -fsyntax-only -Wall -Wextra -Iinclude src/foo.c

# package — static and shared libraries
cc -c -fPIC -O2 src/foo.c -o foo.o && ar rcs libfoo.a foo.o
cc -shared -fPIC -O2 src/foo.c -o libfoo.so

# debug
cc -g -O0 -fsanitize=address,undefined src/*.c -o app_san && ./app_san
cc -g -O1 -fsanitize=thread src/*.c -o app_tsan && ./app_tsan
valgrind --leak-check=full --track-origins=yes ./app
gdb -q ./app
```

The warning set above is the floor, not the ceiling. `-Wconversion` is noisy on legacy code because it flags every implicit narrowing — that is the point. `-Werror` belongs in CI only, never in a `Makefile` you ship. `CMAKE_EXPORT_COMPILE_COMMANDS=ON` is what makes `clang-tidy -p build` and every editor integration work.

## Idioms that matter

- **One `malloc`, one `free`, one owner.** Write the owner's name in a comment next to the allocation. Every double free and use-after-free traces back to an allocation with two plausible owners.
- **Single exit with `goto cleanup`.** Freeing on five error paths by hand means the sixth path you add next month leaks. `goto` forward to one label that frees in reverse order of acquisition is the standard kernel and GLib pattern, and the only place `goto` is uncontroversial.
- **`sizeof *p`, never `sizeof(Type)`.** `p = malloc(n * sizeof *p)` survives a type change of `p`; `sizeof(Type)` silently under-allocates after a refactor and the compiler cannot warn.
- **`realloc` into a temporary.** `p = realloc(p, n)` leaks the original block when it fails. `tmp = realloc(p, n); if (!tmp) { /* p still valid */ return -1; } p = tmp;`
- **`const` on every pointer that is only read, including the pointer itself.** `const char *const *argv` documents the contract and lets the optimiser assume no writes through it.
- **Fixed-width types at every boundary.** `int` is 32-bit on all mainstream ABIs but `long` is 64 on LP64 and 32 on Windows LLP64; `char` is signed on x86 and unsigned on ARM. `<stdint.h>` at anything serialised, on disk or on a wire, plus an explicit byte order.
- **`snprintf` with the size, always.** It returns the length that *would* have been written, so `if (n < 0 || (size_t)n >= sizeof buf)` is the truncation check. Avoid `strcpy`, `strcat`, `sprintf` in new code; they take no destination capacity. `gets` was removed in C11.
- **`struct S s = {0};` is free insurance.** A designated or zero initialiser costs nothing at `-O2` and eliminates the class of uninitialised-read bugs MSan exists to find. In C23 `{}` is the spelling.
- **Check the return value before reading `errno`.** `errno` is meaningful only when the API documents it for the reported failure, and any intervening call may overwrite it — save it immediately. POSIX `read`/`write`/`accept` can fail with `EINTR`, and successful calls can transfer fewer bytes than requested.
- **Atomics or a mutex, never `volatile`, for cross-thread flags.** `volatile` gives no ordering and no atomicity; the compiler may still reorder around it. `volatile` is for memory-mapped registers and `sig_atomic_t`, and nothing else.

The shape of the discipline, before and after:

```c
/* before — two calls, no bound, leaks on every early return */
char *render(const char *header, const char *body)
{
    char *buf = malloc(64);
    strcpy(buf, header);
    strcat(buf, body);      /* heap overflow as soon as header+body > 63 */
    return buf;
}

/* after — one owner, one allocation, sized from the parts, overflow-checked */
char *render(const char *header, const char *body)
{
    size_t lh = strlen(header);
    size_t lb = strlen(body);
    char  *out;

    if (lb > SIZE_MAX - lh - 1)     /* the addition itself could wrap */
        return NULL;
    out = malloc(lh + lb + 1);
    if (out == NULL)
        return NULL;
    memcpy(out, header, lh);
    memcpy(out + lh, body, lb + 1); /* copies the terminator */
    return out;
}
```

## Common tasks, with code

Word frequency from stdin, with a growable table, `qsort` and one cleanup path — the smallest program that exercises allocation, parsing, sorting, error handling and formatting together.

```c
/* wfreq.c — cc -std=c17 -O2 -g -Wall -Wextra -Wpedantic -Wshadow -Wconversion \
 *   -Wstrict-prototypes -Wmissing-prototypes wfreq.c -o wfreq
 */
#define _POSIX_C_SOURCE 200809L

#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>

struct entry { char *word; size_t count; };
struct table { struct entry *items; size_t len; size_t cap; };

int by_count_desc(const void *a, const void *b);   /* non-static: the test binary calls it */

static int table_push(struct table *t, char *word)
{
    if (t->len == t->cap) {
        size_t        ncap = t->cap ? t->cap * 2 : 64;
        struct entry *tmp;

        if (ncap > SIZE_MAX / sizeof *tmp)
            return -1;
        tmp = realloc(t->items, ncap * sizeof *tmp);
        if (tmp == NULL)
            return -1;
        t->items = tmp;
        t->cap   = ncap;
    }
    t->items[t->len].word  = word;
    t->items[t->len].count = 1;
    t->len++;
    return 0;
}

static struct entry *table_find(const struct table *t, const char *word)
{
    for (size_t i = 0; i < t->len; i++)
        if (strcmp(t->items[i].word, word) == 0)
            return &t->items[i];
    return NULL;
}

int by_count_desc(const void *a, const void *b)
{
    const struct entry *x = a;
    const struct entry *y = b;

    if (x->count != y->count)
        return (x->count < y->count) - (x->count > y->count);
    return strcmp(x->word, y->word);       /* deterministic tie-break */
}

int main(int argc, char **argv)
{
    struct table t      = {0};
    char        *line   = NULL;
    size_t       lcap   = 0;
    int          status = EXIT_SUCCESS;
    int          top    = (argc > 1) ? atoi(argv[1]) : 10;

    while (getline(&line, &lcap, stdin) != -1) {
        char *save = NULL;

        for (char *tok = strtok_r(line, " \t\r\n", &save);
             tok != NULL;
             tok = strtok_r(NULL, " \t\r\n", &save)) {
            struct entry *e = table_find(&t, tok);
            char         *copy;

            if (e != NULL) {
                e->count++;
                continue;
            }
            copy = strdup(tok);
            if (copy == NULL || table_push(&t, copy) != 0) {
                free(copy);
                status = EXIT_FAILURE;
                goto cleanup;
            }
        }
    }
    if (ferror(stdin)) {
        fprintf(stderr, "wfreq: read error: %s\n", strerror(errno));
        status = EXIT_FAILURE;
        goto cleanup;
    }

    if (t.len > 0)                       /* qsort with a NULL base is UB */
        qsort(t.items, t.len, sizeof *t.items, by_count_desc);
    if (top < 0)
        top = 0;
    for (size_t i = 0; i < t.len && i < (size_t)top; i++)
        printf("%7zu  %s\n", t.items[i].count, t.items[i].word);

cleanup:
    for (size_t i = 0; i < t.len; i++)
        free(t.items[i].word);
    free(t.items);
    free(line);
    return status;
}
```

It never trusts a length it did not compute, it checks the `realloc` result into a temporary inside `table_push`, it has exactly one place that frees, and it distinguishes a read error from end of input with `ferror`. The listing keeps everything in one file so the program reads as one piece; in the tree above, everything except `main` lives in `src/wfreq.c` and `main` lives in `src/main.c`, which is why the test binary can link the core library without a second `main`. Do not write a hash table for production code — `uthash`, POSIX `tsearch`/`tdestroy` and gnulib's `htab` exist and are tested.

## Testing and CI

There is no test runner, so a test is a program that returns non-zero on failure. `assert` disappears under `-DNDEBUG`, which release builds define, so either never define `NDEBUG` for test targets or use a macro that survives it:

```c
/* tests/test_wfreq.c — plain assertions, no framework, registered with CTest */
#include <assert.h>
#include <stddef.h>
#include <string.h>

struct entry { char *word; size_t count; };
int by_count_desc(const void *a, const void *b);   /* from src/wfreq.c */

static void test_desc_order(void)
{
    struct entry a = { "x", 1 };
    struct entry b = { "y", 5 };

    assert(by_count_desc(&a, &b) > 0);
    assert(by_count_desc(&b, &a) < 0);
    assert(by_count_desc(&a, &a) == 0);
}

static void test_tie_broken_by_word(void)
{
    struct entry a = { "alpha", 3 };
    struct entry b = { "beta", 3 };

    assert(by_count_desc(&a, &b) < 0);
}

int main(void)
{
    test_desc_order();
    test_tie_broken_by_word();
    return 0;
}
```

The CMake that wires it up, with the two flags that matter:

```cmake
cmake_minimum_required(VERSION 3.20)
project(wfreq C)
set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

add_library(wfreq_core STATIC src/wfreq.c)
target_include_directories(wfreq_core PUBLIC include)
target_compile_options(wfreq_core PRIVATE
    -Wall -Wextra -Wpedantic -Wshadow -Wconversion
    -Wstrict-prototypes -Wmissing-prototypes)

add_executable(wfreq src/main.c)
target_link_libraries(wfreq PRIVATE wfreq_core)

enable_testing()
add_executable(test_wfreq tests/test_wfreq.c)
target_link_libraries(test_wfreq PRIVATE wfreq_core)
add_test(NAME wfreq.unit COMMAND test_wfreq)
add_test(NAME wfreq.smoke
         COMMAND bash -c "$<TARGET_FILE:wfreq> 3 < ${CMAKE_CURRENT_SOURCE_DIR}/tests/data/input.txt")
set_tests_properties(wfreq.smoke PROPERTIES PASS_REGULAR_EXPRESSION "the")
```

CI has one non-negotiable requirement: the tests run under sanitizers, in a second build tree, with a separate TSan job for anything threaded. A green build with no sanitizer run proves only that the code did not crash on this input.

```yaml
name: ci
on: [push, pull_request]
jobs:
  build:
    runs-on: ubuntu-24.04
    strategy:
      fail-fast: false
      matrix:
        cc: [gcc, clang]
    steps:
      - uses: actions/checkout@v4
      - run: sudo apt-get update
      - run: sudo apt-get install -y ninja-build clang-tidy clang-format cppcheck
      - run: cmake -S . -B build -G Ninja -DCMAKE_C_COMPILER=${{ matrix.cc }}
             -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
      - run: cmake --build build
      - run: |
          cmake -S . -B build-san -G Ninja -DCMAKE_C_COMPILER=${{ matrix.cc }} \
                -DCMAKE_BUILD_TYPE=Debug \
                -DCMAKE_C_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer -g"
          cmake --build build-san
          ASAN_OPTIONS=detect_leaks=1:abort_on_error=1 \
            ctest --test-dir build-san --output-on-failure
      - run: clang-tidy -p build src/*.c
      - run: clang-format --dry-run --Werror src/*.c include/app/*.h
```

Two details that bite. `detect_leaks=1` is not the default on every platform, so set it explicitly. And sanitizers cannot be combined freely: ASan and TSan are mutually exclusive, and MSan needs Clang plus an instrumented libc, so it gets its own job or it does not run at all.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Buffer overflow (stack or heap) | `*** stack smashing detected ***`, silent corruption, ASan `heap-buffer-overflow` | pass lengths with buffers, `snprintf`, size-aware APIs; run tests under ASan |
| Use after free | works in debug, garbage or crash under load; ASan names the free site | null the pointer after `free`, single owner, ASan in CI |
| Uninitialised read | nondeterministic values, a branch that flips with `-O2` | `= {0}`, `calloc`, MSan |
| Signed/unsigned comparison | `len < 0` is always false, so a negative length becomes 4 GB | `-Wsign-compare`, lengths in `size_t`, validate at the boundary |
| Format string built from input | crash, then arbitrary read/write | `printf("%s", user)`, never `printf(user)` |
| Missing atomic on a shared flag | a spin loop that never exits at `-O2` | `<stdatomic.h>` or a mutex |
| `char` signedness for byte data | bytes at or above 128 compare negative, UTF-8 mishandled | `unsigned char`/`uint8_t` for bytes, `char` only for text |
| Ignoring `EINTR` and short reads | truncated files, intermittent test failures | loop until `n == want`, retry on `EINTR` |

## Debugging

Attach with `gdb -q ./app`, or `gdb -p <pid>` to a running process. Build with `-g`, and for a bug that only appears optimised, build with `-g -O2` — a bug that changes behaviour with `-O2` is undefined behaviour, and the fix is a sanitizer build, not more breakpoints.

A stack trace tells you the frame where the fault happened, the call chain that got there and, with `bt full`, the local values at each level. Read the *first frame inside your own code*, not the innermost frame in libc; the fault is usually in the caller of the libc function that reported it. For a `SIGSEGV`, the faulting address is the diagnosis: `0x0` is a null deref, a small offset like `0x8` is a null deref of a struct member, a plausible-looking pointer not in any live mapping is use-after-free, and a wild address is stack corruption.

```bash
gdb -q ./app                              # run, bt, frame N, info locals, p var
gdb -batch -ex run -ex 'bt full' --args ./app --input bad.txt
break parse_config                         # or: break config.c:142
watch -l cfg->count                        # hardware watchpoint, stops on write
x/16xb buf                                 # inspect raw bytes
p *t.items@t.len                           # a dynamic array as an array
ulimit -c unlimited && ./app               # then: gdb ./app core
valgrind --leak-check=full --track-origins=yes ./app
cc -g -fsanitize=address,undefined -fno-omit-frame-pointer src/*.c -o app_san
ASAN_OPTIONS=detect_leaks=1:abort_on_error=1 ./app_san
perf record -g ./app && perf report        # where the time goes, not what is wrong
```

Three tells identify the usual culprit. **A value correct at `-O0` and wrong at `-O2`** is undefined behaviour, almost always signed overflow, an out-of-bounds read the optimiser folded away, or an aliasing violation. **A crash whose address is a heap pointer you already freed** is use-after-free, and ASan names both the allocation and the free stack. **`Conditional jump or move depends on uninitialised value(s)` under Valgrind with `--track-origins=yes`** points at the exact allocation that was never written.

For a multithreaded bug, `-fsanitize=thread` reports the two conflicting accesses with both stacks; `helgrind` does the same under Valgrind at 20x the cost. Neither finds a race the test input never triggers, so a TSan job needs a workload, not just a startup.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `undefined reference to 'foo'` | Declared but never compiled in, or the library is missing or after its use on the link line | add the `.c` file or `-lfoo`; put libraries after objects |
| `multiple definition of 'x'; first defined here` | A definition (not a declaration) in a header, or a missing `static` | move it to one `.c`, or use `static inline` in the header |
| `error: implicit declaration of function 'foo'` | No prototype in scope; the compiler assumes `int foo()` | include the header; `-Werror=implicit-function-declaration` |
| `warning: format '%d' expects 'int' but argument has type 'long'` | Mismatched varargs | `%ld`, or `%" PRIu64` from `<inttypes.h>`, or cast deliberately |
| `*** stack smashing detected ***: terminated` | A stack buffer was overflowed past its canary | find the write with ASan; check every `strcpy`, `sprintf`, index |
| `free(): invalid pointer` | Freed a pointer not returned by `malloc`, or the heap is already corrupt | look for an earlier overflow, not at the `free` |
| `AddressSanitizer: heap-buffer-overflow ... WRITE of size 4` | Out-of-bounds write; the report names the allocation site | size the buffer from the length actually written |
| `runtime error: signed integer overflow: 2147483647 + 1` | UBSan caught signed overflow | compute in `unsigned` or `int64_t`; check before multiplying |
| `error: dereferencing pointer to incomplete type` | Only a forward declaration is visible | include the header that defines the struct |
| `fatal error: foo.h: No such file or directory` | Include path, or a missing `-dev` package | `-Iinclude`, or install the `-dev`/`-devel` package |
| `error: expected ';' before '}' token` | Almost always a missing semicolon on the line *above* the reported one | look one line up, and at the end of the last struct member |

## Performance

The cost is almost never in the arithmetic. It is in memory: cache misses from pointer-chasing structures, allocation and free traffic, and copies through intermediate buffers. Second is I/O — unbuffered `read`/`write`, `fsync` per record, `printf` in a loop. Third is the algorithm, which no compiler flag will fix.

Measure first with `perf record -g ./app && perf report` to find the function, then `perf stat` to see whether you are front-end bound, cache-miss bound or branch-mispredict bound — the fix differs entirely. `perf c2c` finds false sharing between cores, which is otherwise invisible.

1. **Fix the algorithm and the data structure.** A hash map instead of a linear scan is 1000x; no flag is 1000x.
2. **Fix the layout.** Struct-of-arrays instead of array-of-structs when you scan one field; hot fields in the first cache line; a contiguous array instead of a linked list. Usually worth more than `-O3`.
3. **Stop allocating in hot loops.** Arena or pool allocation, or a buffer passed in by the caller. `malloc`/`free` is roughly 50–200 ns and breaks locality.
4. **Batch and buffer I/O.** `setvbuf` with a large buffer, or your own writer; one `write` of 64 KB instead of 1000 of 64 bytes is the whole win.
5. **`-O2`, not `-O3`, plus `-flto` and `-fno-plt`.** `-O3` mainly helps vectorisable numeric loops and can hurt by bloating the I-cache. `-march=native` only if you control the deployment machine.
6. **`restrict` on non-aliasing pointer parameters** in the few functions `perf` says matter. It lets the compiler vectorise a loop it otherwise could not.

The waste of time: adding `-O3 -march=native` and hand-inlining before profiling. On a memory-bound program this changes nothing measurable, and `-march=native` produces a binary that faults with `Illegal instruction` on the older CPU in production. Likewise `-ffast-math`: it silently breaks NaN and infinity handling and makes results non-reproducible — a correctness bug traded for noise-level speed.

## Security

- **Buffer overflow from an untrusted length.** The largest class in C. Every copy takes a destination size, and the size is validated against the *actual* remaining space, not the nominal buffer size. Fix: `snprintf`, explicit bounds checks, `-D_FORTIFY_SOURCE=3` (needs optimisation), `-fstack-protector-strong`, `-fstack-clash-protection`.
- **Format string vulnerability.** `printf(user_input)` lets an attacker read the stack with `%x` and write with `%n`. Fix: `printf("%s", user_input)`; `-Wformat-security -Werror=format-security`.
- **Integer overflow converting to a heap overflow.** `malloc(hdr.len * sizeof(item))` where `len` comes off the wire wraps to a small allocation followed by a large copy. Fix: reject `len > SIZE_MAX / sizeof(item)`, and cap lengths before allocating.
- **Use after free escalated to code execution.** A freed object reallocated with attacker-controlled contents turns a crash into control-flow hijack. Fix: sanitizers in CI, single ownership, `-fPIE -pie -Wl,-z,relro,-z,now`.
- **Command injection through `system()` and `popen()`.** Shell metacharacters in a filename or argument become commands. Fix: `fork`/`execv` with an argument vector, or `posix_spawn`; never interpolate into a shell string.

## Interop and FFI

C is the lingua franca, so interop means one thing: match the ABI exactly and state the ownership contract in the header.

```c
/* From C to C++: wrap the header, not the source. */
#ifdef __cplusplus
extern "C" {
#endif

struct parser;                                  /* opaque: C++ never sees the layout */

struct parser *parser_new(void);
void          parser_free(struct parser *p);
int           parser_feed(struct parser *p, const void *buf, size_t n);

#ifdef __cplusplus
}
#endif
```

Opaque handles are the whole trick: a C++ caller cannot accidentally depend on a field, and you can change the layout without recompiling them.

From Python, `ctypes` needs `argtypes` and `restype` declared, or pointers are truncated to `int` on 64-bit; from Rust, use `#[no_mangle] pub extern "C"` with `#[repr(C)]` structs and wrap the body in `std::panic::catch_unwind`, because a Rust panic unwinding into C is undefined behaviour.

From C to anything, two rules. Build with `-fvisibility=hidden` and mark exports `__attribute__((visibility("default")))`, so internal symbols do not collide with the host's. And assert the ABI you depend on:

```c
_Static_assert(sizeof(void *) == 8, "this build assumes LP64");
_Static_assert(sizeof(struct header) == 16, "wire layout changed");
```

Check what you actually exported with `nm -D --defined-only libparse.so` before publishing; a missing `extern "C"` shows up there as a mangled name, and an accidental export shows up as a symbol you did not mean to promise.

## Where it hurts at scale

C scales down better than it scales up. The problems past roughly 200k lines are structural, not syntactic.

- **No namespacing.** Everything shares one flat symbol table, so every project invents a prefix (`png_`, `av_`, `curl_`) and one careless header without it poisons the link. `-fvisibility=hidden` plus `-Wl,--version-script=exports.map` is the mechanical answer.
- **No generics.** You get `void *` plus a size, or macros, or `_Generic`, or code generation. `void *` loses type safety, macros lose debuggability, `_Generic` loses composability, code generation loses incremental builds.
- **Header-driven rebuilds.** One line changed in a widely included header rebuilds the world. Mitigations: forward declarations instead of includes, an opaque struct at module boundaries, `ccache` or `sccache`, unity builds — the last trading incremental granularity for total compile time and breaking any file-scope `static` whose name collides.
- **Return-code error handling.** Every call can fail and nothing forces you to notice. What works: one error type per module, an out-parameter for the value, and `goto cleanup` for release. Exceptions, `errno` and `longjmp` coexist badly.
- **No standard container or string type.** Every project ships its own `str_t` and `vec_t`, so every dependency has a different one and the boundary between them is a copy.
- **Threading is optional in the language.** `<threads.h>` is missing on some embedded targets, and every portability layer is an `#ifdef` around `pthread` versus `_beginthreadex`.

## Review checklist

1. Every `malloc`/`calloc`/`realloc` has exactly one owning pointer, and a matching `free` on **every** path including error returns and early exits.
2. Every allocation return value is checked before use, and `realloc` goes into a temporary.
3. Every write into a buffer is bounded by a length that was passed in or validated — no `strcpy`, `strcat`, `sprintf`, `gets`.
4. Size arithmetic (`n * size`, `n + 1`) is overflow-checked before it reaches an allocation.
5. Lengths and indices are `size_t`; anything on disk or on a wire uses `<stdint.h>` fixed-width types and an explicit byte order.
6. Every pointer parameter is documented as borrowed or owned; every `const` that could be there, is.
7. No `volatile` used for synchronisation; shared state uses `<stdatomic.h>` or a mutex with a stated ordering.
8. All `errno`-setting calls are checked immediately, and `read`/`write` loops handle short counts and `EINTR`.
9. The build is clean under `-Wall -Wextra -Wconversion -Wshadow -Wpedantic -Werror`, and CI runs the tests under ASan+UBSan with a TSan job for anything threaded.
10. Every header has an include guard or `#pragma once`, includes what it uses, declares no definitions, and compiles when included first.
11. Every `switch` on an enum has a `default` or covers all cases with `-Wswitch-enum`; every fallthrough is marked `/* fall through */`.
12. No user-controlled string reaches a format string, a shell, or a `printf`-family call as the format argument.
13. Every public function returning a pointer says who frees it, in the header, in one sentence; any struct crossing a module or wire boundary has a `_Static_assert` on its size.

## Primary sources and version checks

The release and standard statements in this reference were checked against the official sources below on 2026-12-21. Third-party tool recommendations are workflow choices, not normative language requirements; confirm their current CLI options and supported compiler matrix against the versions pinned by the project. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee or security behaviour, check the exact version used by the target project and record it in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [ISO C working group (WG14)](https://www.open-std.org/JTC1/SC22/WG14/)
- [WG14 C23 committee draft N3096](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3096.pdf)
- [ISO/IEC 9899:2024 — Programming languages — C](https://www.iso.org/standard/82075.html)
- [Clang documentation (language extensions and sanitizers)](https://clang.llvm.org/docs/)
- [AddressSanitizer](https://clang.llvm.org/docs/AddressSanitizer.html)
- [clang-tidy](https://clang.llvm.org/extra/clang-tidy/)
- [ClangFormat](https://clang.llvm.org/docs/ClangFormat.html)
- [GDB documentation](https://sourceware.org/gdb/documentation/)
- [POSIX.1-2024 Base Specifications, Issue 8](https://pubs.opengroup.org/onlinepubs/9799919799/)
- [CMake documentation](https://cmake.org/documentation/)
