# All languages — the complete reference in one file

Generated from `references/languages/*.md` by `scripts/py/cm_bundle.py`. Do not edit
this file by hand: edit the per-language file and regenerate, or the two will disagree.

60 languages. Each section has the same six parts: snapshot, layout and commands,
idioms, top defects, debugging, review checklist.

## Contents

1. [Abap](#1-abap)
2. [Actionscript](#2-actionscript)
3. [Ada](#3-ada)
4. [Assembly X86 64](#4-assembly-x86-64)
5. [Ballerina](#5-ballerina)
6. [Bash Shell](#6-bash-shell)
7. [C](#7-c)
8. [Clojure](#8-clojure)
9. [Cobol](#9-cobol)
10. [Coffeescript](#10-coffeescript)
11. [Cpp](#11-cpp)
12. [Crystal](#12-crystal)
13. [Csharp Dotnet](#13-csharp-dotnet)
14. [Cuda Opencl](#14-cuda-opencl)
15. [D Lang](#15-d-lang)
16. [Dart Flutter](#16-dart-flutter)
17. [Elixir](#17-elixir)
18. [Elm](#18-elm)
19. [Erlang](#19-erlang)
20. [Forth](#20-forth)
21. [Fortran](#21-fortran)
22. [Fsharp](#22-fsharp)
23. [Gleam](#23-gleam)
24. [Go](#24-go)
25. [Groovy Gradle](#25-groovy-gradle)
26. [Haskell](#26-haskell)
27. [Haxe](#27-haxe)
28. [Html Css](#28-html-css)
29. [Java](#29-java)
30. [Javascript Typescript](#30-javascript-typescript)
31. [Julia](#31-julia)
32. [Kotlin](#32-kotlin)
33. [Lisp Scheme Racket](#33-lisp-scheme-racket)
34. [Lua](#34-lua)
35. [Matlab Octave](#35-matlab-octave)
36. [Mojo](#36-mojo)
37. [Nim](#37-nim)
38. [Objective C](#38-objective-c)
39. [Ocaml](#39-ocaml)
40. [Odin](#40-odin)
41. [Pascal Delphi](#41-pascal-delphi)
42. [Perl](#42-perl)
43. [Php](#43-php)
44. [Powershell](#44-powershell)
45. [Prolog](#45-prolog)
46. [Python](#46-python)
47. [R](#47-r)
48. [Ruby](#48-ruby)
49. [Rust](#49-rust)
50. [Sas](#50-sas)
51. [Scala](#51-scala)
52. [Smalltalk](#52-smalltalk)
53. [Solidity](#53-solidity)
54. [Sql](#54-sql)
55. [Swift](#55-swift)
56. [Tcl Awk Sed](#56-tcl-awk-sed)
57. [Vala](#57-vala)
58. [Vbnet](#58-vbnet)
59. [Verilog Vhdl](#59-verilog-vhdl)
60. [Zig](#60-zig)

---
<a id="1-abap"></a>

## ABAP

### Snapshot
SAP's language for business logic: typed, compiled to bytecode on the application server, `DATA`/`TYPES` declarations, internal tables as the core data structure, Open SQL for the database, dynpro/UI5 for screens. Almost always legacy-adjacent, always in a system where a wrong `COMMIT` costs real money.

### Commands
```abap
" in transaction SE38 / SE80, or with abaplint + abapGit locally
DATA: lt_items TYPE STANDARD TABLE OF zitem.
SELECT * FROM zitem INTO TABLE lt_items WHERE status = @lv_status.
```
```bash
abaplint                    # static analysis on abapGit-exported sources
abapGit                     # version control bridge
```

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `SELECT *` in a loop | catastrophic performance | select once into an internal table, then loop |
| Missing `COMMIT WORK` / wrong order | data not saved, or saved half-way | explicit `COMMIT WORK AND WAIT` after all updates |
| `SELECT SINGLE` inside a loop | N+1 on the DB | `FOR ALL ENTRIES` or a join |
| Header line (`WITH HEADER LINE`) | confusing implicit work areas | use explicit work areas and field symbols |
| `MOVE-CORRESPONDING` misuse | fields silently not mapped | explicit assignments, or a mapping check |
| Unchecked `SY-SUBRC` | error ignored | check `sy-subrc` after every DB/table op |
| `LOOP ... WHERE` on a big table | full scan | sort + binary search, or a sorted/hashed table |
| Hard-coded client/mandant | wrong data in production | use `sy-mandt` deliberately, never literal |
| Division by zero in a report | dump | guard the divisor |
| `CALL FUNCTION` in a loop | RFC round trip per row | batch the call |

### Debugging
The ABAP debugger (`/h` in the command field) is the primary tool: breakpoints, watchpoints on a variable, and "single step" through the call stack. `ST05` (SQL trace) proves whether the DB work is the problem. `SAT`/`SE30` (runtime analysis) for hotspots. `ST22` for dumps — read the "Error analysis" section, it names the exact statement.

### Review checklist
1. No DB access inside a `LOOP` (select once, then loop).
2. `sy-subrc` checked after every statement that sets it.
3. `COMMIT WORK` placed after all updates, with error handling around it.
4. Internal tables typed correctly (sorted/hashed where the access pattern wants it).
5. No hard-coded client, language or date format.
6. `abaplint` clean; unit tests (ABAP Unit) for the calculation paths.

---

<a id="2-actionscript"></a>

## ActionScript (2/3)

### Snapshot
Flash/AIR's ECMAScript dialect. ActionScript 3 is class-based and statically typed; AS2 is prototype-based and loose. Both are effectively legacy — Flash Player is end-of-life — but a lot of enterprise UI and e-learning content still exists and sometimes must be maintained or ported.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Weak typing (`*`, untyped vars) | runtime `TypeError` | type every variable and parameter |
| Event listener not removed | memory leak, handler fires twice | `removeEventListener` in teardown |
| Display object leak | memory growth | remove from stage and null the reference |
| `==` vs `===` | coercion surprises | `===` |
| Async load not handled | empty UI, no error | handle `IOErrorEvent`/`SecurityErrorEvent` |
| Cross-domain policy | silent 2048 error | load a crossdomain.xml, or proxy the request |
| Timer not stopped | work continues after the view closes | clear the timer in teardown |
| Mutable shared state on the stage | order-dependent bugs | keep state in a model, not on display objects |

### Debugging
Flash Builder/FDT debugger with breakpoints; `trace()` for values (use a log panel, not the console, in AIR). The `UncaughtErrorEvent` catches what would otherwise vanish. `System.gc()` and the profiler for leaks; the display list inspector for orphaned objects.

### Review checklist
1. Every `addEventListener` has a matching removal.
2. Timers and loaders stopped and disposed.
3. Strict equality everywhere.
4. Every async load handles both success and failure.
5. Migration path noted if the codebase is being ported off Flash.

---

<a id="3-ada"></a>

## Ada

### Snapshot
Statically typed, compiled, strongly typed to the point of annoyance (which is the point), contracts (`Pre`/`Post`), tasking built into the language, no implicit conversions, `range` subtypes checked at runtime. Used in aerospace, rail, defence — anywhere a defect costs lives.

### Commands
```bash
gnatmake -gnata -gnatwa -gnatVa main.adb     # -gnata = assertions on
gnatcheck -rules -P prj.gpr                   # style/rule checker
gnatprove -P prj.gpr                          # formal proof of contracts
gdb ./main
```
Layout: `prj.gpr` (project file), `src/*.ads` (specs), `src/*.adb` (bodies).

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Constraint error at runtime | `CONSTRAINT_ERROR` | check the subtype range before assigning; use a wider type |
| Numeric overflow | `NUMERIC_ERROR` on a subtype | size the range from the domain, handle the exception |
| Unchecked conversion | wrong bits, silent corruption | `Unchecked_Conversion` only with matching sizes and a comment |
| Tasking race | nondeterministic data | protected objects (`protected type`) rather than shared variables |
| Missing `else` in a `case` | compile error (good) or runtime `PROGRAM_ERROR` | exhaustive `case`, no `when others` unless deliberate |
| Access type dangling | freed object still referenced | controlled types / `Ada.Containers` instead of raw access types |
| `use` clause collision | ambiguous name | qualify, avoid `use` on wide packages |
| Suppressed checks | `pragma Suppress` hides real errors | never suppress in new code; document any legacy suppression |

### Debugging
`-gnata` turns on all assertions and contracts — run with them on. `-gnatwa` gives every warning; `-gnatVa` validity checks. GNAT's exceptions name the unit and line. For tasking, `gnatbind -v` and the GNAT debugger show task state. gnatprove proves the contracts, which is the real answer for safety-critical logic.

### Review checklist
1. Subtypes sized from the domain, with range checks kept on.
2. No `pragma Suppress` in new code.
3. Protected objects for shared state; no unprotected tasking writes.
4. `case` statements exhaustive.
5. Contracts (`Pre`, `Post`, `Type_Invariant`) on public subprograms.
6. No `Unchecked_Conversion` without a size/alignment comment.

---

<a id="4-assembly-x86-64"></a>

## Assembly (x86-64)

### Snapshot
Human-readable machine code. Registers, memory addressing, calling conventions, flags. Reading it is a routine skill for debugging optimised builds, reverse engineering and performance work; writing it is rare and should be justified. AT&T syntax (GNU) puts the source first; Intel syntax puts the destination first — check which you are reading.

### Commands
```bash
gcc -S -O2 -masm=intel file.c -o file.s     # compiler output as Intel syntax
objdump -d -M intel ./binary                 # disassemble
objdump -d -S -M intel ./binary              # with source interleaved (needs -g)
gdb ./binary  →  disassemble /m main, x/16i $pc, info registers, si, ni
perf annotate                                # hot instructions per source line
nasm -f elf64 file.asm && ld file.o -o file
gdb -ex "layout asm" -ex run ./binary
```

### Reading it: the essentials
- **Registers (SysV AMD64):** arguments `rdi, rsi, rdx, rcx, r8, r9`; return in `rax`; callee-saved `rbx, rbp, r12–r15`; stack pointer `rsp`, frame pointer `rbp`.
- **Windows x64:** `rcx, rdx, r8, r9` + shadow space on the stack — a different convention.
- `mov`, `lea` (address arithmetic, often used for multiply-by-constant), `add/sub`, `imul`, `idiv` (uses `rdx:rax`), `cmp` + `jcc`, `test` + `jz/jnz`, `call`/`ret`, `push`/`pop`.
- **Flags:** `cmp a, b` sets flags; `je/jne/jl/jg/jb/ja` branch on them. Signed vs unsigned jump names differ (`jl` vs `jb`).
- **Function prologue:** `push rbp; mov rbp, rsp; sub rsp, N`. Epilogue: `leave; ret`.
- **Optimised code has no frame pointer** (`-fomit-frame-pointer`) — you cannot rely on a clean stack walk; use CFI/unwind info.
- **The PLT/GOT:** `call printf@plt` is an indirect call through the global offset table — a dynamically linked function.

### Top defects (when writing or reviewing assembly)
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

### Debugging
`layout asm` + `layout regs` in gdb with `si`/`ni` and `x/16i $pc`. Set a breakpoint on an address (`b *0x401136`). Watch memory (`x/8xg $rsp`), watch a register (`display/i $pc`). `perf annotate` maps hot instructions to source lines — the fastest way to see what the compiler actually did. For a crash, `info registers` plus `bt` gives the faulting address; `x/i $pc` shows the instruction.

### Performance
Look for: loads/stores that could be vectorised, a `call` in a hot loop (function call overhead, unless inlined), unaligned memory access, false sharing (two hot variables on one cache line), branch mispredictions (`perf stat -e branch-misses`), and dependency chains that could be reordered. Realistically: let the compiler do it, and verify with `perf annotate` before hand-writing anything.

### Review checklist
1. ABI respected: callee-saved registers preserved, stack aligned.
2. Correct syntax mode (AT&T vs Intel) stated and consistent.
3. Signedness of comparisons and jumps matches the data.
4. No reliance on registers or flags across a `call`.
5. Hand-written assembly justified by a measurement, and covered by tests.
6. Portable fallback path exists for other architectures.
7. Commented per block: what the code does, not what each mnemonic is.
8. Verified with the sanitizers and a debugger, not only by inspection.

---

<a id="5-ballerina"></a>

## Ballerina

### Snapshot
Statically typed, cloud-oriented language built around network services: first-class `service`/`resource` functions, built-in JSON/XML types, explicit `error` handling with `check`, sequence diagrams generated from code. Aimed at integration work where the hard part is the network, not the syntax.

### Commands
```bash
bal new myapp && cd myapp
bal run
bal test
bal build
bal format
bal graph          # architecture diagram from the code
```

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `check` on a call that can fail without context | a bare error reaches the caller | add context: `check getClient().get(path)` with a meaningful error type |
| `panic`/`trap` misuse | unrecoverable service crash | return an `error` instead |
| Unbounded record from JSON | missing fields silently defaulted | validate with a closed record type |
| Blocking call in a resource function | throughput collapse | use async clients, or a worker |
| Ignored `error` | compile warning, then runtime surprise | handle it |
| Hardcoded endpoint | environment-specific failure | configurable value via `configurable` |
| Mutable global state in a service | cross-request contamination | per-request state only |

### Debugging
`bal test` with `--code-coverage`; `bal run --observability-instrumentation` for metrics/traces. Errors are values — print the error's `detail()` for the cause. The generated sequence diagram (`bal graph`) is the fastest way to see whether the call order matches the intent.

### Review checklist
1. Every fallible call either `check`ed or handled with context.
2. Record types closed where the payload contract is fixed.
3. No hardcoded hosts or credentials (`configurable` instead).
4. No mutable global state in services.
5. Tests cover the error path of each remote call.

---

<a id="6-bash-shell"></a>

## Bash / Shell

### Snapshot
Interpreted, untyped, string-based, no real data structures (arrays only), every command is a process, exit codes are the error channel, quoting is the whole game. `bash` is not `sh` — say which you target in the shebang.

### Layout and commands
```bash
##!/usr/bin/env bash
set -Eeuo pipefail          # errexit, errtrace, nounset, pipefail — the default for any real script
IFS=$'\n\t'                 # safer word splitting
```
```bash
bash -n script.sh           # syntax check without running
bash -x script.sh           # trace each command
shellcheck script.sh        # static analysis: run it, always
shfmt -i 2 -w script.sh
set -o pipefail             # a failure mid-pipe is not hidden
trap 'echo "failed at $LINENO"' ERR
```

### Idioms that matter
- Quote every expansion: `"$var"`, `"${arr[@]}"`, `"$(cmd)"`. Unquoted expansion is the number-one source of bugs.
- `[[ ]]` over `[ ]` in bash: no word splitting, `&&`/`||`, regex `=~`.
- `$()` over backticks; `(( ))` for arithmetic.
- `local` in every function; `readonly` for constants.
- `while IFS= read -r line` to read a file — never `for line in $(cat file)`.
- Check the exit code explicitly when it matters: `if ! cmd; then ...; fi`, `cmd || { echo fail; exit 1; }`.
- `mktemp` for temp files; `trap 'rm -f "$tmp"' EXIT` for cleanup.
- Prefer a small script to a clever one-liner; prefer Python once the logic has branches, JSON, or error handling.
- `command -v tool >/dev/null || { echo "tool missing"; exit 1; }` for dependencies.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Unquoted variable with spaces | word splitting, wrong args | always quote |
| `rm -rf $DIR/` with `DIR` empty | deletes `/` | `set -u`, `${DIR:?must be set}`, quote |
| `cd` failing and continuing | operations in the wrong directory | `cd x || exit 1` |
| Ignoring exit codes | "success" after failure | `set -e` + explicit checks |
| `set -e` with `&&`/`||` subtleties | a failing command not caught | `if !`/`|| exit`, or `set -Eeuo pipefail` |
| Pipe hides failure | last command succeeds | `set -o pipefail` |
| `for f in $(ls)` | breaks on spaces/newlines | globs or `find -print0` + `read -d ''` |
| CRLF line endings | `bad interpreter: ^M` | `dos2unix`, `.gitattributes` |
| Unquoted glob when no match | the literal `*.txt` passed as an argument | `nullglob`/`failglob`, or check |
| `[ $x = y ]` with empty x | `unary operator expected` | `[[ "$x" == y ]]` |
| Wrong shebang | runs under `sh` and fails | `#!/usr/bin/env bash` |
| No `trap` cleanup | temp files and locks left behind | `trap ... EXIT INT TERM` |
| Running as root unnecessarily | permissions chaos | least privilege, never `sudo` in scripts |

### Debugging
`bash -x` (or `set -x` around the suspect block) prints every expanded command — the fastest tool in the language. `PS4='+${BASH_SOURCE}:${LINENO}: '` makes the trace show file and line. `set -v` shows the source lines. For a script that dies silently, add `trap 'echo ERR $? at $LINENO' ERR`. `shellcheck` catches most quoting and logic errors before you run anything.

### Error decoder
`command not found` → PATH or a typo: `which -a`. `Permission denied` → `chmod +x`. `bad interpreter` → CRLF or a wrong shebang. `unbound variable` → `set -u` and an unset var; use `${X:-default}`. `argument list too long` → use `xargs -0` or a loop. `No such file or directory` from `./script.sh` → the shebang target is missing. Full table: `../core/error-message-decoder.md`.

### Performance
Shell is glue, not compute. If a loop runs thousands of iterations, use `awk` or Python. Wins: avoid a subprocess per iteration (`$(...)` in a loop is a fork), use built-ins (`${var//x/y}` instead of `sed`), `xargs -P` for parallelism, `find -print0 | xargs -0` over a `for` loop, avoid `cat | cmd` (useless use of cat), and buffer output.

### Review checklist
1. `#!/usr/bin/env bash` and `set -Eeuo pipefail` at the top.
2. Every expansion quoted; every array expansion `"${a[@]}"`.
3. Every `cd` guarded; every temp file via `mktemp` with an `EXIT` trap.
4. Destructive commands (`rm -rf`, `mv`, `>`) guard against empty variables.
5. `shellcheck` clean (no unexplained disables).
6. Exit codes meaningful and documented; errors go to stderr.
7. No parsing of `ls`; no `eval` on external data.
8. Idempotent: running it twice does not break anything.

---

<a id="7-c"></a>

## C

### Snapshot
Statically typed, compiled, manual memory, no bounds checks, undefined behaviour is real and dangerous (the optimiser assumes it never happens). Pointers are the core abstraction. `int` is 32-bit on every mainstream ABI; `long` is 64 on Linux/macOS and 32 on Windows — use `<stdint.h>` types.

### Layout and commands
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

### Idioms that matter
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

### Top defects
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

### Debugging
`-g -O0` while debugging, `-g -O2` when the bug only appears optimised (that means UB — use the UB sanitizer). `gdb`: `bt`, `frame`, `info locals`, `watch -l var`, `break file:line`, `x/16xb ptr`. A segfault with a bad address in the backtrace: run under ASan first, it names the exact allocation and free site. `valgrind --track-origins=yes` for "conditional jump depends on uninitialised value". Core dumps: `ulimit -c unlimited`, then `gdb ./app core`.

### Error decoder
`undefined reference` → not linked (check the library order and `-l`). `multiple definition` → a definition in a header. `segmentation fault` → ASan + gdb. `stack smashing detected` → overflow. `free(): invalid pointer` → heap corruption elsewhere. Full table: `../core/error-message-decoder.md`.

### Performance
Measure with `perf`; assume nothing. Wins in order: better algorithm, better data layout (arrays of structs vs structs of arrays, cache locality), fewer allocations, `-O2/-O3` and `-march=native` only for the target machine, `restrict` on non-aliasing pointers, avoid `malloc` in hot loops (arena/pool), I/O buffering, `mmap` for large files. `-flto` at the end.

### Review checklist
1. Every `malloc` has a matching `free` on **every** path, including error returns.
2. Every array write is bounds-checked against a size that is passed, not assumed.
3. No unbounded `strcpy`/`sprintf`/`strcat`.
4. All sizes in `size_t`, all wire values in fixed-width types.
5. Every pointer parameter documented as borrowed or owned.
6. Builds clean under `-Wall -Wextra -Wconversion -Wshadow -Werror` and runs clean under ASan+UBSan.
7. No `volatile` misuse for synchronisation; atomics or a mutex.
8. Tests run under the sanitizers in CI.

---

<a id="8-clojure"></a>

## Clojure

### Snapshot
Functional Lisp on the JVM (also CLJS/ClojureDart), immutable persistent data structures, dynamic typing with optional specs, REPL-driven development, STM and atoms for state. Data-oriented: maps everywhere, functions over them.

### Commands
```bash
clj -M:dev                    # REPL with deps
clojure -M -m app.core
clojure -X:test               # or lein test
clj-kondo --lint src          # fast static analysis
cljfmt fix src
lein deps :tree
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| `nil` from a missing map key | NPE deep in a chain | `get` with a default, `->` with `some->`, destructuring |
| Lazy seq realised twice | repeated side effects / queries | `doall`/`vec` when you need eager |
| Holding the head of a lazy seq | memory blowup | `doall` in a loop, or use transducers |
| `assoc` on nil | creates a map, hides a bug | check the value first |
| Mutable Java object shared | race | keep it inside one thread, or wrap in an atom |
| `swap!` with a side-effecting fn | fn may retry | keep swap functions pure |
| Blocking inside a `future`/`go` | thread starvation | `go` blocks are not for blocking IO; use `thread`/a pool |
| Exception swallowed in a future | silent failure | dereference and handle, or use `ex-info` + logging |
| Overuse of `def` inside functions | global state | `let` locals |
| Deep recursion | stack overflow | `recur`, `loop` |

### Debugging
The REPL is the debugger: evaluate forms in the running system (`(require ... :reload)`, `(in-ns ...)`). `tap>`/`portal` for value inspection. `clojure.spec`/`malli` instrumentation for argument validation. Stack traces are long (JVM + lazy seqs) — read the first frame in your namespace. `clj-kondo` catches most real mistakes before you run anything.

### Error decoder
`NullPointerException` → a nil in a Java interop call or a map chain. `ClassCastException` → a wrong type reaching an interop method. `ArityException` → wrong argument count to a function. `IllegalArgumentException: Don't know how to create ISeq` → passing a non-collection where a seq is expected. Full table: `../core/error-message-decoder.md`.

### Performance
`criterium` for benchmarks (it handles JIT warm-up). Wins: transducers instead of chained lazy seqs in hot paths, `transient` for building large collections, `into` with a target collection, avoid reflection (`*warn-on-reflection*`), type hints on interop calls, primitive arrays for numeric work, and `(set! *unchecked-math* :warn-on-boxed)` during optimisation.

### Review checklist
1. No `nil` propagating silently; destructuring and defaults at the boundary.
2. Lazy sequences realised where they cross a boundary or hold the head.
3. `swap!` functions pure; state changes confined to atoms/refs.
4. No blocking inside `go` blocks.
5. `*warn-on-reflection*` on and no warnings in hot code.
6. `clj-kondo` clean; `cljfmt` applied.
7. Specs/malli for public function boundaries.
8. Tests cover nil and empty inputs.

---

<a id="9-cobol"></a>

## COBOL

### Snapshot
Compiled, English-like, fixed-format (columns matter in legacy code) or free-format, decimal arithmetic by default (which is why banks still run it), `PIC` clauses define storage exactly, `PERFORM` for loops, paragraphs as the unit of control flow. Almost always mainframe (z/OS, GnuCOBOL for local work).

### Commands
```bash
cobc -x -free prog.cob -o prog      # GnuCOBOL, free format
cobc -x prog.cob                    # fixed format (columns 8-72)
cobc -x -Wall -Wextra prog.cob
cobc -x -g prog.cob && gdb ./prog
cobc -x --debug prog.cob            # runtime checks
```

### Layout rules that break builds
- **Fixed format:** columns 1–6 sequence, column 7 indicator (`*` comment, `-` continuation), 8–11 Area A (divisions, sections, paragraph names), 12–72 Area B (statements). Code in the wrong column is a syntax error.
- **Free format:** `>>SOURCE FORMAT FREE` or `-free`; no column rules.
- 72-column truncation is a classic silent bug: a long literal is cut off, not rejected.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Numeric field overflow | truncation or `ON SIZE ERROR` | size the `PIC` from the domain; handle `ON SIZE ERROR` |
| `PIC 9(5)V99` vs `PIC 9(3)V99` mismatch on `MOVE` | silent truncation of high-order digits | match the definitions, or use `COMPUTE` with explicit rounding |
| `COMP-3` vs display numeric | data from an external file misread | confirm the copybook matches the file layout |
| Missing `INITIALIZE` / stale working storage | values persist between calls | `INITIALIZE` at the start of each run |
| `PERFORM ... THRU` falling into the next paragraph | unintended code runs | use `PERFORM ... END-PERFORM`, avoid `THRU` |
| `GO TO` into a paragraph | unpredictable flow | restructure with `PERFORM` |
| Missing `FILE STATUS` check | silent I/O failure | declare and check `FILE STATUS`, test `'00'` |
| Decimal point assumed wrong (`V` implicit) | numbers off by 100 | `V` is an implied decimal — no storage |
| `STRING` without `ON OVERFLOW` | silent truncation | handle overflow |
| Compare numeric to alphanumeric | unexpected ordering | matching usage and `PIC` |
| `ROUNDED` omitted on `COMPUTE` | truncation instead of rounding | `ROUNDED` where required |
| Subscript range (1-based) | `S0C4` abend | bounds-check the index |

### Debugging
GnuCOBOL: `cobc -x -g` then `gdb`; `DISPLAY` statements are the traditional and effective instrument (write to `SYSOUT`). On z/OS: `DISPLAY`, `EXHIBIT`, `READY TRACE`, and the `SYSUDUMP`/`CEEDUMP` for an abend — the `S0C7` (data exception, usually bad numeric data) and `S0C4` (protection exception, bad subscript) codes name the class. Always check `FILE STATUS` and `RETURN-CODE`.

### Error decoder
`S0C7` → invalid numeric data (a non-digit in a numeric field). `S0C4` → bad address/subscript. `IGZ0035S` → a file was not opened before use. `JCL ERROR` → the job card or DD statement, not the program. `LIBRARY MEMBER NOT FOUND` → wrong load library or member name. Full table: `../core/error-message-decoder.md`.

### Review checklist
1. Every numeric `PIC` sized for the domain, with `ON SIZE ERROR` handled.
2. `COMPUTE ... ROUNDED` where rounding is required by the business rule.
3. Working storage initialised per run; no reliance on persistence.
4. `FILE STATUS` declared and checked after every I/O.
5. No `GO TO` in new code; `PERFORM` with explicit scope terminators.
6. Copybooks match the actual file/record layout (verified against a real file).
7. Fixed-format code within columns 8–72; nothing truncated.
8. Test with realistic data volumes, including the maximum record length.

---

<a id="10-coffeescript"></a>

## CoffeeScript

### Snapshot
Compiles to JavaScript with significant whitespace, implicit returns, and a terser syntax. Legacy in most codebases but still present; the compiled JS is what runs, so a confusing bug is usually visible there.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Implicit return | a function returns an unexpected last expression | explicit `return` where the value matters |
| `is`/`==` confusion | coercion in the compiled JS | use `is` (compiles to `===`) |
| Variable hoisting in the compiled output | `undefined` where you expected a value | declare with `=` at the top of the scope |
| Comprehension over a mutated array | skipped elements | iterate a copy |
| Fat arrow vs thin arrow | `this` bound differently | `=>` when you need the outer `this` |
| Silent compile of a typo | a new variable, no error | lint the compiled JS too |

### Debugging
Compile with `--map` and debug the JS in the browser using source maps. `coffee -c -p file.coffee` prints the generated JS — read it when the behaviour surprises you, because that is what the runtime executes. Lint the output with ESLint, not just the source.

### Review checklist
1. Explicit `return` where the value matters.
2. `is`/`isnt` (strict) rather than `==`/`!=`.
3. `=>` used deliberately for `this`.
4. Source maps generated for production debugging.
5. Compiled JS linted.

---

<a id="11-cpp"></a>

## C++

### Snapshot
Statically typed, compiled, zero-overhead abstractions, RAII, templates, multiple inheritance, manual lifetime with library help. The language spans C-with-classes to heavily generic modern code. `std::` containers and smart pointers are the default; raw `new`/`delete` is legacy.

### Layout and commands
```
CMakeLists.txt            build (prefer CMake + a preset file)
include/ src/             headers and sources
tests/                    GoogleTest / Catch2 / doctest
build/                    out-of-tree build directory
```
```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build build -j
ctest --test-dir build --output-on-failure
clang++ -std=c++20 -Wall -Wextra -Wpedantic -Wshadow -Wconversion -Werror ...
clang-tidy -p build src/*.cpp
clang-format -i src/*.cpp
clang++ -g -fsanitize=address,undefined ...
clang++ -g -fsanitize=thread ...
valgrind --leak-check=full ./app
gdb ./app  |  lldb ./app
perf record -g ./app
```

### Idioms that matter
- RAII for every resource: `std::unique_ptr`, `std::shared_ptr` (only for genuinely shared ownership), `std::vector`, `std::string`, `std::fstream`.
- Rule of zero: if you can avoid declaring a destructor, copy and move constructor, do — let the members handle it.
- Pass by `const&` for read-only, by value for cheap types and for "I will copy anyway", `&&` for moves.
- `std::string_view` / `std::span` for non-owning views — and never outlive the owner.
- `emplace_back` over `push_back` when constructing in place; `reserve` before a known-size loop.
- `override` on every override; `final` where further derivation is wrong; `= default` / `= delete` explicitly.
- `constexpr` for compile-time values; `[[nodiscard]]` on functions whose result matters.
- Range-`for` with `const auto&`; structured bindings for pairs/tuples.
- Errors: exceptions for exceptional cases, `std::optional` for absence, `std::expected` (C++23) or an `outcome`-style type where exceptions are banned.
- Templates: constrain with concepts (C++20) so errors name the real requirement.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Dangling reference/view | garbage or crash later | own the data, or keep the owner alive |
| Iterator invalidation | crash after `push_back`/`erase` | re-acquire the iterator; use index or `erase-remove` |
| Use after move | empty string/vector | do not use a moved-from object |
| Slicing | derived part lost | take by reference, or make the base abstract |
| Virtual call in a constructor | base version runs | do not call virtuals during construction |
| Missing virtual destructor | leak / UB on delete via base | `virtual ~Base() = default;` |
| Returning a reference to a local | UB | return by value |
| Uninitialised member | garbage | in-class initialisers `int x = 0;` |
| `shared_ptr` cycle | leak | `weak_ptr` for back edges |
| Integer signed/unsigned mix | wrong comparisons, huge values | `-Wsign-conversion`, explicit casts |
| `std::endl` in a loop | flushed every line, slow | `'\n'` |
| Copying a big object by value | O(n) copies | `const&`, move |
| Exception escaping a destructor | terminate | destructors `noexcept`, catch inside |
| ODR violation (header definitions) | link errors, weird runtime | `inline`, or move to a .cpp |
| Template error wall | 200 lines for one mistake | read the first "required from" line, use concepts |

### Debugging
`-g -O0` for stepping, `-g -O2` to reproduce optimiser-only bugs (usually UB — go to ASan/UBSan). `gdb`: `bt full`, `info locals`, `p *ptr`, `watch -l obj.member`, `catch throw` to break at the throw site instead of the catch. ASan gives the allocation and free stack for use-after-free; TSan for races; `-D_GLIBCXX_DEBUG` catches container misuse (at a cost). For template errors, read the *first* line that mentions your own type.

### Error decoder
`undefined reference to 'Foo::bar()'` → missing definition or a link-order problem. `multiple definition` → a non-`inline` function in a header. `terminate called after throwing` → an exception escaped a `noexcept` context. `pure virtual method called` → a virtual call on a destroyed/incomplete object. `std::bad_alloc` → out of memory or a huge size computation. Full table: `../core/error-message-decoder.md`.

### Performance
`perf` first. Wins: better algorithm and data layout, avoid copies (`const&`, move, `reserve`), cache locality (contiguous `std::vector` beats a list of pointers), fewer allocations (arena, pool, `small_vector`), avoid `shared_ptr` atomic refcounts in hot paths, `std::pmr` for allocation-heavy code, then `-O3 -march=native -flto`. Virtual dispatch is cheap; a virtual call in a per-element loop is not.

### Review checklist
1. No raw `new`/`delete`; ownership expressed in types.
2. No dangling `string_view`/`span`/reference returned from a function.
3. Every class with virtual functions has a virtual destructor.
4. Rule of zero/five applied consistently; no accidental shallow copies.
5. Builds clean with `-Wall -Wextra -Wconversion -Wshadow -Werror`; clean under ASan/UBSan/TSan in CI.
6. No `using namespace std;` in headers.
7. `const` correctness; `[[nodiscard]]` on fallible returns.
8. Exceptions cannot escape destructors; no exceptions across a C ABI boundary.

---

<a id="12-crystal"></a>

## Crystal

### Snapshot
Ruby-like syntax, statically typed with full type inference, compiled to native, GC'd (Boehm), no nil surprises (union types, `Nil` explicit), macros for compile-time code. Fast to read, fast to run, small ecosystem.

### Commands
```bash
crystal run src/main.cr
crystal build --release src/main.cr
crystal spec
crystal tool format
crystal docs
crystal build --release --no-debug src/main.cr
ameba                      # lint
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Calling a method on a `Nil` union | compile error (`undefined method for Nil`) | `if x`, `x.try`, `x || default` |
| `not_nil!` on a possibly-nil | runtime `NilAssertionError` | handle the nil case properly |
| Type inference with an empty literal | `Array(NoReturn)` | annotate: `[] of Int32` |
| `rescue` swallowing | silent failure | log and re-raise |
| String mutation assumption | strings are mutable here, but sharing surprises | `dup` before mutating shared data |
| Block capturing a mutated variable | unexpected value | capture a local copy |
| Float money | rounding | integer minor units / `BigDecimal` |
| Unbounded `spawn` | fiber explosion | `Channel` with a bounded worker pool |
| `select` on a closed channel | `Channel::ClosedError` | check `closed?` |
| Macro overuse | unreadable errors | prefer generics/methods |

### Debugging
`crystal run` with `pp x`/`p x` (compile-time-ish pretty print) and `puts`. `crystal build --debug` then `gdb`/`lldb`. Stack traces from a `raise` include the file and line. `crystal tool hierarchy` for type structure. Because types are inferred, the error message often names a union — read the whole union before guessing.

### Error decoder
`undefined method 'x' for Nil` → a nil union. `NilAssertionError` → a `not_nil!`. `can't infer the type of instance variable` → annotate it. `Error: undefined constant` → a missing require. Full table: `../core/error-message-decoder.md`.

### Performance
`--release` before measuring. Wins: avoid allocations in hot loops, `String::Builder` for concatenation, `Slice`/`StaticArray` for numeric work, bounded channels, `@[AlwaysInline]` only when measured, and prefer value types (`struct`) for small hot data.

### Review checklist
1. Every `not_nil!` justified; unions handled.
2. Empty collections annotated with an element type.
3. `rescue` logs and re-raises or handles.
4. Fibers bounded by a pool.
5. Money as integers; time in UTC with explicit zones.
6. `crystal tool format` and `ameba` clean.
7. `crystal spec` covers the nil and empty paths.
8. Release build tested, not just the dev build.

---

<a id="13-csharp-dotnet"></a>

## C# / .NET

### Snapshot
Statically typed, JVM-like runtime (CLR), GC'd, reference types plus value types (`struct`), properties, LINQ, async/await with a real state machine, `decimal` for money. Nullable reference types (NRT) turn a whole class of defects into warnings — turn them on.

### Layout and commands
```
*.sln                        solution
src/App/App.csproj           project (TargetFramework, PackageReference)
tests/App.Tests/             xUnit / NUnit
bin/ obj/                    build output
Directory.Build.props        shared settings (enable NRT + warnings here)
```
```bash
dotnet restore
dotnet build -warnaserror
dotnet test --collect:"XPlat Code Coverage"
dotnet run --project src/App
dotnet format
dotnet list package --vulnerable --include-transitive
dotnet list package --outdated
dotnet trace collect -- dotnet run --project src/App     # dotnet-trace
dotnet counters monitor -p <pid>
dotnet-counters / dotnet-gcdump / dotnet-dump
```

### Idioms that matter
- `<Nullable>enable</Nullable>` and `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>` in `Directory.Build.props`, once, for every project.
- `async`/`await` all the way down; never `.Result` or `.Wait()` (deadlocks in sync contexts, thread-pool starvation); `ConfigureAwait(false)` in libraries.
- `record` / `record struct` for data; `init` setters for immutable construction; `required` members.
- LINQ for readable transforms, but know the cost: `IEnumerable` chains defer and can enumerate repeatedly. `.ToList()` when you need it once and reuse it.
- `using` declarations for disposable resources; `IAsyncDisposable` + `await using` for async ones.
- `decimal` for money, `double` for measurement, `long` for IDs.
- `string?` and explicit null checks; `?.`/`??`/`??=`.
- `ArgumentNullException.ThrowIfNull(x)` at public boundaries.
- Pattern matching (`switch` expressions, `is not null`) over casts and type checks.
- Dependency injection in ASP.NET; no `new`-ing services inside controllers.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Null deref on a non-nullable path | NRE | enable NRT; check at the boundary |
| `.Result` on an async call | deadlock, thread starvation | `await` |
| `async void` | unobservable exceptions | `async Task` (except event handlers) |
| Fire-and-forget task | lost exception | keep a reference, log in a continuation |
| `foreach` with mutation | `InvalidOperationException` | iterate a copy |
| `DateTime.Now` | timezone bugs, test flakiness | `DateTimeOffset.UtcNow`, inject a clock |
| Double money | rounding errors | `decimal` |
| `==` on `double` | false negatives | tolerance compare |
| Disposable not disposed | socket/DB exhaustion | `using` |
| LINQ multiple enumeration | double DB query | materialise once |
| String concat in a loop | O(n²) | `StringBuilder` |
| `catch (Exception) { }` | silent failure | log + rethrow with context |
| Culture-dependent parsing/formatting | wrong in another locale | `CultureInfo.InvariantCulture` |
| `static` mutable state | test bleed, thread-unsafe | scoped services, DI |
| Blocking call in ASP.NET request thread | throughput collapse | async all the way |

### Debugging
`dotnet watch` for the loop; attach with VS/Rider, or `dotnet-dump` for a production crash. A hang: `dotnet-stack report -p <pid>` shows every managed thread. Memory: `dotnet-gcdump` then analyse growth per type. Exceptions: enable first-chance exception breaking in the debugger to catch the throw site rather than the handler. Read the *deepest* frame in your code, and remember `async` stack traces are logical, not physical.

### Error decoder
`NullReferenceException` → NRT would have caught it. `InvalidOperationException: Collection was modified` → mutation in a loop. `Could not load file or assembly` → version/arch mismatch (`dotnet restore`). `MSB3021 file in use` → stop the running process (`dotnet build-server shutdown`). `NU1101` → feed/auth/network. Full table: `../core/error-message-decoder.md`.

### Performance
`dotnet-counters` first (CPU, GC, thread pool), then `dotnet-trace`. Wins: `async` instead of blocking, `Span<T>`/`Memory<T>` to avoid allocations, `ArrayPool`/`ObjectPool`, `StringBuilder`, avoid boxing value types in collections, compiled EF queries (`.AsNoTracking()`, projection instead of full entities), response compression, `IAsyncEnumerable` for streaming. Server GC for web workloads (`<ServerGarbageCollection>true</ServerGarbageCollection>`).

### Review checklist
1. NRT enabled, build warnings-as-errors, zero warnings in the diff.
2. No `.Result`/`.Wait()`/`async void`.
3. Every `IDisposable` in a `using`; async equivalents for async disposables.
4. `decimal` for money; `DateTimeOffset` for time; invariant culture for parsing/formatting.
5. LINQ chains materialised before reuse; no query inside a loop.
6. Every caught exception logged with context or rethrown.
7. DI used for services; no static mutable state.
8. `dotnet list package --vulnerable` clean.

---

<a id="14-cuda-opencl"></a>

## CUDA / OpenCL

### Snapshot
Data-parallel programming for GPUs. Thousands of threads in a specific hierarchy (thread → warp/wavefront → block → grid), a memory hierarchy with very different costs (registers, shared/local memory, L2, global/device memory, host memory), and SIMT execution: threads in a warp execute in lockstep, so divergence costs.

### Commands
```bash
nvcc -O3 -arch=sm_80 kernel.cu -o app
nvcc -g -G -lineinfo kernel.cu -o app_debug     # device debug info
compute-sanitizer --tool memcheck ./app         # out-of-bounds, misaligned
compute-sanitizer --tool racecheck ./app        # shared-memory races
compute-sanitizer --tool initcheck ./app        # uninitialised reads
ncu ./app                                       # Nsight Compute: per-kernel metrics
nsys profile ./app                              # Nsight Systems: timeline
clinfo ; oclgrind ./app                         # OpenCL equivalents
```

### The defects that matter
| Defect | Shows as | Fix |
|---|---|---|
| Out-of-bounds access | wrong results or a crash, often silent | bounds-check `idx < n` in every kernel |
| Missing `cudaDeviceSynchronize`/error check | silent kernel failure | check every CUDA call's return, sync before reading results |
| Race in shared memory | nondeterministic wrong sums | `__syncthreads()` after writes and before reads; `racecheck` |
| `__syncthreads` inside divergent branch | hang or undefined | keep barriers at uniform control flow |
| Uncoalesced global access | 10× slower | stride access so consecutive threads hit consecutive addresses |
| Bank conflicts in shared memory | slow | pad arrays, change the access pattern |
| Shared memory over the limit | launch failure | size it, or reduce the tile |
| Wrong block/grid size maths | partial results | `(n + block - 1) / block` |
| Register spilling | slow | reduce per-thread state, `__launch_bounds__` |
| Host↔device copy in a loop | dominated by PCIe | batch the transfer, use pinned memory |
| Atomic overuse | serialised | per-block reduction, then one atomic |
| Assuming `warpSize == 32` | breaks on other hardware | query the device property |

### Debugging
`compute-sanitizer` first — it names the exact kernel, thread and address for memory errors, which are otherwise invisible. `-lineinfo` + `cuda-gdb` for stepping in device code. `printf` in a kernel works (it is buffered and slow, but it is available). Compare against a CPU reference implementation on small inputs — the disagreement tells you which index or which thread is wrong. `ncu` for "why is it slow", not "why is it wrong".

### Error decoder
`an illegal memory access was encountered` → out of bounds or a bad pointer; run `compute-sanitizer`. `too many resources requested for launch` → registers/shared memory per block too high. `invalid configuration argument` → zero or oversized block/grid. `unspecified launch failure` → a prior asynchronous error; sync after every launch while debugging. Full table: `../core/error-message-decoder.md`.

### Performance
`ncu` and the roofline first: are you memory-bound or compute-bound? Wins: coalesced access, more work per thread (grid-stride loops), shared-memory tiling, `__restrict__` and `const` for the compiler, fewer branches in warps, `float4`/vectorised loads, `-use_fast_math` only when numerics allow, and stream overlap of copy and compute.

### Review checklist
1. Every kernel bounds-checks its index.
2. Every CUDA/OpenCL API call's return code is checked.
3. `__syncthreads` placement is uniform and correct.
4. Shared memory writes happen before the barrier that protects them.
5. Block/grid maths verified for a non-multiple size (e.g. n = 1000, block = 256).
6. `compute-sanitizer` clean for memcheck and racecheck.
7. Host/device transfers batched; pinned memory where it matters.
8. Results validated against a CPU reference on a small input.

---

<a id="15-d-lang"></a>

## D

### Snapshot
Statically typed, compiled, C-like syntax with garbage collection (or manual/`@nogc`), templates, ranges, compile-time function evaluation (CTFE), `scope` guards for RAII, `@safe`/`@trusted`/`@system` for memory-safety checking. Interoperates with C directly.

### Commands
```bash
dub init myapp && dub build && dub test
dmd -O -release -boundscheck=on app.d
ldc2 -O3 -release app.d
gdc -O2 app.d
dub run --build=release
```

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Array slice aliasing | changing a slice changes the original | `.dup` for an independent copy |
| Bounds error | `RangeError` (only in safe builds) | `-boundscheck=on` in tests, `@safe` where possible |
| `@system` code untested | memory corruption | mark `@safe` by default; isolate `@system` with a comment |
| GC pause in a realtime path | latency spike | `@nogc`, `-betterC`, or manual allocators |
| Template bloat | huge binaries | `-release`, watch with `-vtemplates` |
| Integer overflow | wraps in release | `-checkaction=context` in debug, explicit `checked` logic |
| `null` deref on a class reference | segfault | check, or use a struct + `Nullable` |
| Range invalidation | wrong data after mutation | don't mutate a container while iterating it |
| Dangling pointer from a slice of a local | garbage | `dup`, or return an owned array |

### Debugging
Build with `-g -debug` and use `gdb`/`ddd`; `-checkaction=context` turns contract failures into readable messages. `@safe` catches most memory errors at compile time. `dub test` with bounds checks on. `pragma(msg, ...)` and `static assert` for compile-time inspection; `writeln` for runtime. `-profile=gc` shows allocation hot spots.

### Review checklist
1. `@safe` by default; every `@system` block justified in a comment.
2. Bounds checks on in tests, and `@nogc` where latency matters.
3. Slices duplicated before mutation crosses a boundary.
4. `scope(exit)`/`scope(failure)` used instead of manual cleanup.
5. Contracts (`in`/`out`/`invariant`) on public functions.
6. `dub test` green; no compiler deprecations.

---

<a id="16-dart-flutter"></a>

## Dart / Flutter

### Snapshot
Statically typed, sound null safety (`String?`), single-threaded event loop with isolates for parallelism, compiled (AOT/JIT). Flutter is a widget tree with immutable widgets and a rebuild model — most bugs are state or rebuild bugs, not language bugs.

### Commands
```bash
dart pub get
dart run bin/main.dart
dart test
dart analyze            # treat as a gate
dart format .
flutter pub get && flutter run
flutter test
flutter test --coverage
flutter build apk --release
flutter doctor -v
flutter run --profile   # then DevTools for performance
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| `!` on a nullable | `Null check operator used on a null value` | `?.`, `??`, `if (x != null)` |
| `late` variable not initialised | `LateInitializationError` | initialise in `initState`, or make it nullable |
| `setState` after dispose | "setState() called after dispose()" | `if (!mounted) return;` |
| Mutable list shared between widgets | unexpected rebuilds / no rebuild | new list instances, immutable models |
| `Future` not awaited | race, unhandled error | `await`, or `unawaited()` with a handler |
| Heavy work in `build` | jank | move to `initState`, a service, or an isolate |
| Missing `key` in a list | wrong widget reuse, state attached to the wrong row | `ValueKey(item.id)` |
| Blocking the UI isolate | frozen UI | `compute()`/`Isolate.run` for CPU work |
| `BuildContext` used across an async gap | "don't use BuildContext across async gaps" | check `mounted`, capture what you need before the await |
| JSON cast without checks | `type 'Null' is not a subtype of type 'String'` | `as String?` + explicit defaults, or a codegen model |
| `double` for money | rounding | integer minor units |
| `DateTime.now()` in tests | flaky | inject a clock |

### Debugging
`flutter run` with DevTools: widget inspector for layout, performance overlay (`--profile`), memory tab for leaks, network tab for requests. `debugPrint` in Flutter (not `print` — it is throttled). Breakpoints in VS Code/Android Studio work normally. `flutter analyze` catches most null-safety mistakes before running. For layout overflow ("A RenderFlex overflowed by N pixels"), read the exact pixel amount and fix the constraint, not the text size.

### Error decoder
`RenderFlex overflowed` → an unbounded child in a Row/Column; wrap in `Expanded`/`Flexible`. `setState() called after dispose` → guard with `mounted`. `Null check operator used on a null value` → the `!`. `No Directionality widget found` → wrap in `MaterialApp`/`Directionality`. Full table: `../core/error-message-decoder.md`.

### Review checklist
1. No `!` without a proof of non-nullness.
2. `mounted` checked after every `await` that touches `BuildContext`/`setState`.
3. Keys on list items that can reorder.
4. No heavy work in `build`.
5. Isolates for CPU-bound work.
6. `dart analyze` clean; `dart format` applied.
7. Models immutable; JSON parsing validated.
8. Tests cover state transitions, not just widget rendering.

---

<a id="17-elixir"></a>

## Elixir

### Snapshot
Functional, immutable, on the BEAM VM: lightweight processes, preemptive scheduling, supervision trees, "let it crash". Pattern matching and the pipe operator are the core idioms. No mutable state — state lives in a process and is changed by messages.

### Commands
```bash
mix deps.get
mix compile --warnings-as-errors
mix test
mix test test/app_test.exs:42
mix format --check-formatted
mix credo --strict
mix dialyzer
mix deps.audit && mix hex.audit
iex -S mix                # REPL with the app loaded
iex -S mix phx.server
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Match failure on a struct/tuple | `FunctionClauseError` / `MatchError` | handle the unexpected shape explicitly; let it crash where a supervisor restarts |
| `Map.get` returning nil, then a call | `KeyError` or a nil crash | pattern match `%{key: v}`, or `Map.fetch`/`fetch!` |
| Silent `rescue` | lost error | log with context, or let it crash |
| Unbounded process spawning | memory/process explosion | `Task.async_stream` with `max_concurrency`, or a pool |
| Blocking a GenServer | whole server stalls | do the slow work outside, or `handle_continue` |
| Shared state in module attributes | stale values | `@` is compile-time; use a process or ETS |
| ETS table not owned by a long-lived process | table vanishes | create it in a supervised GenServer |
| N+1 queries with Ecto | slow | `preload`, `join`, `Repo.preload` |
| Atom creation from user input | atom table exhaustion (VM crash) | never `String.to_atom/1` on input; use `to_existing_atom` |
| String vs charlist confusion | wrong function clause | `~s`/binaries everywhere; charlists only for Erlang interop |
| Timezone-less `NaiveDateTime` | wrong times | `DateTime.utc_now()`, store UTC |
| OTP app not started in test | `:noproc` errors | `start_supervised!` |

### Debugging
`IEx.pry()` inside code with `iex -S mix` for a breakpoint; `:observer.start()` for a live process view; `:sys.get_state(pid)` to inspect a GenServer; `Process.info(pid)` for mailbox size (a growing mailbox is the classic sign of a slow consumer). `:erlang.process_info` and `:recon` for production. Errors in Elixir are usually pattern mismatches — read the value that failed to match, not the stack.

### Error decoder
`FunctionClauseError` → no clause matched the arguments; the message shows the value. `KeyError` → a missing map key. `** (exit) :noproc` → the process is not running (not started or crashed). `could not compile dependency` → a version/OTP mismatch. `(DBConnection.ConnectionError)` → the pool is exhausted. Full table: `../core/error-message-decoder.md`.

### Performance
`:fprof`/`:eprof` sparingly; `:telemetry` plus `:observer` in practice. Wins: `Task.async_stream` with bounded concurrency, `Stream` instead of `Enum` for large data, `:ets` for hot read-mostly state, `preload` in Ecto, avoid building huge lists (use streams), binary pattern matching instead of regex where possible, and check mailbox lengths before blaming the database.

### Review checklist
1. Every function head handles the shapes it can actually receive.
2. No `String.to_atom` on external input.
3. GenServers do not block; slow work is off the critical path.
4. Concurrency is bounded; no unbounded `Task` spawning.
5. Ecto preloads present on list endpoints.
6. Supervisors restart the right things; `:temporary` where a restart loop would be worse.
7. `mix format`/`credo`/`dialyzer` clean; warnings as errors.
8. Tests use `start_supervised!` and cover the failure path.

---

<a id="18-elm"></a>

## Elm

### Snapshot
Statically typed functional language for the browser, compiled to JavaScript. No runtime exceptions by design: no `null`, no `undefined`, no unhandled effects — the compiler forces every `Maybe`, `Result` and `Cmd` to be handled. Architecture is `Model` / `Msg` / `update` / `view`.

### Commands
```bash
elm make src/Main.elm --output=main.js
elm make --optimize --output=main.js
elm repl
elm-test
elm-format src --yes
elm-review
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| `Maybe`/`Result` unwrapped with `Maybe.withDefault` in a place where absence matters | wrong UI state | handle the `Nothing`/`Err` branch explicitly |
| Message not handled in `update` | a click does nothing | the compiler warns on a non-exhaustive `case`; handle it |
| `Cmd` ignored | side effect never runs | return it from `update` |
| Subscriptions not managed | listeners leak | manage in `subscriptions` with the model state |
| Decoder too strict | the whole app fails on one bad field | `Decode.andThen`, defaults, or a `Result` in the model |
| Decoder too lax | silently wrong data | required fields, explicit types |
| `Html.map`/`Cmd.map` confusion in a child component | messages go to the wrong place | map consistently; consider a flat architecture |
| Huge `Model` with no sub-modules | unmaintainable | split by feature with `Msg`/`update` composition |
| Recursive type with no base case | compile error or infinite loop | add the base case |
| `Debug.log` left in | noisy console, and it is banned in `--optimize` | remove before release |

### Debugging
The compiler is the primary tool — read the error top-down: it names the type mismatch and often suggests the fix. `Debug.log "label" value` for values (dev only; `--optimize` rejects it). `elm repl` for expressions. Time-travel debugger in `elm reactor`/`elm-live` for state changes over time. A decoder failure is almost always a shape mismatch: log the raw `Value` before decoding.

### Error decoder
`TYPE MISMATCH` → the two types are named; the fix is usually in the function above. `NAMING ERROR` → a typo or a missing import. `MISSING PATTERNS` → a non-exhaustive `case`. `-- NO ELM.JS FILE --` → run `elm make` first. Full table: `../core/error-message-decoder.md`.

### Performance
`elm make --optimize` for release (dead-code elimination + minification). Wins: keep the model small, avoid recomputing derived data in `view` (compute in `update`), use `Html.Lazy.lazy` for expensive subtrees, `Keyed` nodes for long lists, paginate instead of rendering thousands of rows.

### Review checklist
1. Every `Maybe`/`Result` handled meaningfully, not defaulted away.
2. Every `Msg` variant handled in `update`.
3. Subscriptions scoped to the model state.
4. Decoders explicit; failures surfaced to the user, not swallowed.
5. `Debug.log` removed.
6. `elm-format` and `elm-review` clean.
7. `elm-test` covers `update` transitions and decoder edge cases.
8. Release build made with `--optimize`.

---

<a id="19-erlang"></a>

## Erlang

### Snapshot
Functional, immutable, dynamically typed, on the BEAM: millions of lightweight processes, message passing, supervision, hot code reloading. Syntax ends statements with `.`, functions with `;` between clauses. Designed for fault tolerance, not for beginners.

### Commands
```bash
rebar3 compile
rebar3 eunit
rebar3 ct                 # common_test
rebar3 dialyzer
rebar3 shell
erl -sname node1 -setcookie secret
observer:start().
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Clause not matching | `function_clause` error | read the offending argument in the error |
| `badarg` on a binary/list op | wrong type | pattern match on `<<_/binary>>` vs `[_|_]` |
| Unbounded mailbox | memory grows, latency climbs | bound producers, use `gen_server:call` with timeouts |
| `catch` swallowing exits | hidden crash | let it crash, or `try ... of ... catch Class:Reason:Stack` |
| Atom from external data | atom table exhaustion | `binary_to_existing_atom`, or keep it a binary |
| No supervision | a crash takes down the node | put processes under a supervisor with the right strategy |
| Blocking a `gen_server` | serialised bottleneck | do slow work in a spawned process |
| `timer:sleep` polling | latency and waste | messages and monitors |
| Improper lists | `badarg` deep in a call | never build `[a|b]` unless you mean it |
| Process leaks | node memory grows | link/monitor and clean up on `'DOWN'` |

### Debugging
`observer:start()` for the process tree, `process_info(Pid, [message_queue_len, current_function, stacktrace])` for a live look. `dbg:tracer()`/`dbg:p/2` for tracing calls without recompiling. `sys:get_state/1` for a `gen_server`. `erl_crash.dump` is written on a VM crash — read the slogan and the stack of the crashing process first. `error_logger`/`logger` output names the process and the reason.

### Error decoder
`{badmatch, Value}` → a pattern did not match. `{badarg, ...}` → wrong argument type. `function_clause` → no clause matched. `noproc` → the process is dead or not started. `timeout` from a `gen_server:call` → the server is busy or deadlocked. Full table: `../core/error-message-decoder.md`.

### Performance
`:fprof`/`eprof` for hotspots; `recon` in production (`recon:proc_window/3` for the busiest processes). Wins: avoid copying big binaries (use refc binaries / sub-binaries carefully), `ets` for shared reads, `binary` pattern matching over list traversal, bound process counts, tune `+K`/scheduler flags only with evidence, and check mailbox length before optimising anything.

### Review checklist
1. Every `gen_server` callback handles the unexpected message (or explicitly logs and drops it).
2. Processes are supervised; no unsupervised `spawn` in production paths.
3. Timeouts on every `call`.
4. No `atom` creation from external input.
5. Binaries, not charlists, for text.
6. `dialyzer` clean; `xref` clean.
7. Tests cover the crash-and-restart path.
8. Logs include the process id and the reason.

---

<a id="20-forth"></a>

## Forth

### Snapshot
Stack-based, concatenative, minimal: words manipulate a data stack, definitions extend the dictionary. Used in firmware, boot loaders (Open Firmware), and instrument control. Reading it means tracking the stack, not the variables.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Stack imbalance | wrong results, silent corruption | comment every word with its stack effect `( n -- n n )` |
| `drop`/`dup` in the wrong place | subtle wrong values | write the stack effect first, then the code |
| Division by zero | exception or hardware fault | guard before `/` |
| Signed/unsigned mix | wrong comparison | use the right comparison word (`<` vs `u<`) |
| Return stack misuse | crash | never leave items on the return stack across a call |
| Redefinition shadowing | old word still used elsewhere | check with `words`/`see` before redefining |

### Debugging
The stack is the state: `.s` prints it without consuming, `.` prints and pops. `see word` decompiles a definition. `~~` (or the dialect's tracer) single-steps. Most bugs are a stack effect that differs from what the next word expects — write the effect comment and the bug usually appears.

### Review checklist
1. Stack-effect comment on every word.
2. Stack balanced on every exit path.
3. Division and array indexing guarded.
4. Signedness deliberate in comparisons.
5. No redefinition of an existing word without checking its users.

---

<a id="21-fortran"></a>

## Fortran

### Snapshot
Compiled, statically typed, column-major arrays, 1-based indexing, designed for numerical work. Modern Fortran (2008/2018) has modules, `allocatable`, `pure`/`elemental` procedures, coarrays and interfaces — very different from FORTRAN 77. Legacy code is everywhere in HPC and scientific computing.

### Commands
```bash
gfortran -std=f2018 -Wall -Wextra -fcheck=all -g -O2 prog.f90 -o prog
gfortran -O3 -march=native -ffast-math prog.f90     # only after verifying numerics
gfortran -fcheck=bounds,do,mem,pointer -g prog.f90  # runtime checks
gfortran -fsanitize=address,undefined prog.f90
gdb ./prog
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Column-major loop order | 10× slower than needed | innermost loop over the **first** index |
| Array bounds (1-based) | out of bounds silently or with `-fcheck` | always `-fcheck=bounds` in development |
| Implicit typing (`implicit none` missing) | a typo becomes a new variable | `implicit none` in every program unit |
| Assumed-shape vs explicit-size mismatch | wrong strides, garbage | use modules with explicit interfaces |
| `real` vs `real(8)`/`kind` confusion | precision loss | `use iso_fortran_env, only: real64` |
| Uninitialised variable | garbage, nondeterminism | initialise, `-finit-real=snan` |
| `allocatable` not deallocated | memory growth | `deallocate` on all paths, or rely on scope |
| Integer division | `1/2 == 0` | convert to real first |
| `save` semantics on a local array | unexpected persistence | explicit `save` or `parameter` |
| Old `common`/`equivalence` blocks | action at a distance | replace with modules |
| `goto` spaghetti in F77 code | unmaintainable | refactor incrementally with tests |

### Debugging
`-g -fcheck=all -ffpe-trap=invalid,zero,overflow` catches most numeric and array errors with a line number. `-fbacktrace` prints a stack on a crash. `gdb` works; `print arr(1:5)` inspects slices. `-Wall -Wextra` catches undeclared and unused entities. Compare against a reference implementation (numpy/MATLAB) for numerical disagreements — the bug is usually an index order or a precision assumption.

### Error decoder
`Fortran runtime error: Index 'N' of array 'a' outside of expected range` → a bound. `Error: Symbol 'x' at (1) has no IMPLICIT type` → `implicit none` plus a missing declaration. `Unclassifiable statement` → a syntax error, often a missing `&` continuation. `undefined reference to 'foo_'` → a name-mangling/link issue (usually a missing `bind(C)` or the wrong library order). Full table: `../core/error-message-decoder.md`.

### Performance
Compiler flags plus memory layout decide almost everything. Wins: correct loop order (column-major), contiguous `allocatable` arrays, avoid array temporaries (check with `-Warray-temporaries`), `-O3 -march=native`, OpenMP (`!$omp parallel do`) for independent iterations, BLAS/LAPACK for linear algebra instead of hand loops, and profile before adding `-ffast-math` (it changes numerics).

### Review checklist
1. `implicit none` in every program unit.
2. `use iso_fortran_env` kinds, not magic numbers.
3. Loop order matches column-major layout.
4. Development builds use `-fcheck=all -ffpe-trap=...` and pass.
5. All `allocatable` arrays deallocated or scoped.
6. Modules with explicit interfaces instead of `common`/`external`.
7. Numerical results checked against a reference for a known case.
8. OpenMP loops have no cross-iteration dependencies (verified, not assumed).

---

<a id="22-fsharp"></a>

## F#

### Snapshot
Functional-first on .NET, immutable by default, discriminated unions, pattern matching, type inference, computation expressions for async/query. Interoperates with C# and the whole .NET ecosystem.

### Commands
```bash
dotnet build
dotnet test
dotnet fsi script.fsx            # REPL / script
dotnet fantomas .                # format
dotnet fsharp-analyzers
dotnet run --project src/App
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Partial match | `MatchFailureException` | exhaustive match; the compiler warns with `--warnon:25` |
| `Option.get`/`.Value` on None | exception | `Option.defaultValue`, pattern match |
| Mutable `let mutable` shared | race, hidden state | immutable data, `ref` cells only where needed |
| Null from C# interop | `NullReferenceException` | `Option.ofObj` at the boundary |
| `seq` re-enumerated | repeated work / double DB query | `Seq.cache`/`List.ofSeq` |
| Blocking in `async`/`task` | thread starvation | `Async.AwaitTask`, `task { }` |
| Discriminated union with a large payload copied | performance | `[<Struct>]` or a reference cell |
| Float money | rounding | `decimal` |
| Exception for control flow | slow, unclear | `Result`/`Choice` |
| `use!` vs `use` in async | resource not disposed correctly | `use!` inside `async` |

### Debugging
`dotnet fsi` for a REPL against the real types; `%`-directives for timing. Rider/VS debugger with F# support. `MatchFailureException` names the value that failed — read it first. For async, `Async.RunSynchronously` with a timeout in a test reveals a stuck workflow. `#time` in the REPL for a quick measurement.

### Error decoder
`MatchFailureException` → a non-exhaustive match. `The value or constructor 'x' is not defined` → a missing `open` or a typo. `This expression was expected to have type X but here has type Y` → the type mismatch is usually one level up from the reported line. Full table: `../core/error-message-decoder.md`.

### Performance
`dotnet-trace`/BenchmarkDotNet. Wins: `List`/`Array` over `seq` in hot paths, avoid boxing (generic code), `[<Struct>]` for small unions, `StringBuilder`, `Span` in hot loops, and cached sequences where re-enumeration is expensive.

### Review checklist
1. Every `match` exhaustive or with a deliberate fallback.
2. No `Option.get`/`.Value` on unchecked options.
3. Immutability by default; mutation justified.
4. C# interop nullability handled at the boundary.
5. Sequences cached before reuse.
6. `decimal` for money.
7. `fantomas` formatted; build warnings clean.
8. Tests cover the error/None branches.

---

<a id="23-gleam"></a>

## Gleam

### Snapshot
Statically typed functional language on the BEAM (Erlang VM) or JavaScript. No null, no exceptions — `Result` and `Option` with exhaustive matching. Immutable data, pipelines, and interop with Erlang/Elixir or Node.

### Commands
```bash
gleam new app && cd app
gleam run
gleam test
gleam format
gleam build
gleam add package_name
```

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Panic on `let assert` | process crash | return a `Result` and match it |
| Unhandled `Error` | compile error (good) | propagate or convert at the boundary |
| `todo` left in | panic at runtime | implement, or return a typed error |
| Unbounded list building | memory growth | use an iterator/stream, or a tail-recursive accumulator |
| Erlang interop type mismatch | `badarg` from the BEAM side | wrap the call and convert types explicitly |
| Blocking call in a request handler | stalled process | use a Task, keep the handler short |
| Integer division surprise | truncated result | use `int.divide` deliberately, or floats |

### Debugging
The compiler is the first tool: exhaustive matching means most defects are caught before running. `gleam test` for the suite; `gleam run` for the app. On the BEAM you also get `:observer` and `:dbg` through Erlang interop. A crash reports the Erlang error tuple — read the reason, not the stack.

### Review checklist
1. No `let assert`/`todo` on data that can be malformed.
2. Every `Result` handled or propagated.
3. Tail-recursive accumulators for anything that can grow.
4. Erlang/JS interop wrapped with explicit type conversion.
5. `gleam format` applied; tests cover the `Error` branch.

---

<a id="24-go"></a>

## Go

### Snapshot
Statically typed, compiled to a single binary, GC'd, goroutines + channels, interfaces satisfied implicitly, errors are values, no exceptions. `int` is 64-bit on amd64/arm64 and 32-bit on 386/arm. Zero values are real values (`nil` map write panics; `nil` slice append works).

### Layout and commands
```
go.mod / go.sum            module + checksums
cmd/<app>/main.go          entry points
internal/                  private packages
pkg/                       public packages (only if you mean it)
*_test.go                  tests next to the code
```
```bash
go build ./...
go run ./cmd/app
go test ./... -race -cover
go test -run TestName -v ./pkg/x
go vet ./... && staticcheck ./...
gofmt -l . && gofmt -w .
govulncheck ./...
go mod tidy && go mod verify
go test -bench=. -benchmem -count=10
go tool pprof -http=:8080 cpu.out
GOTRACEBACK=all go run ./cmd/app     # full goroutine dump on panic
go test -fuzz=FuzzParse -fuzztime=60s
```

### Idioms that matter
- Errors: `if err != nil { return fmt.Errorf("doing x: %w", err) }` — wrap with `%w`, check with `errors.Is`/`errors.As`. Never discard an error silently.
- Return early, keep the happy path at one indentation level.
- Accept interfaces, return structs. Define the interface where it is consumed, not where it is implemented.
- `context.Context` as the first parameter for anything that does I/O or can be cancelled; always `defer cancel()`.
- Goroutines need an owner: `sync.WaitGroup`, `errgroup`, or a channel that is closed. An unowned goroutine is a leak.
- Channels for ownership transfer, mutexes for state. Do not build a mutex out of channels.
- `defer` for cleanup, immediately after acquiring — not at the end of the function.
- Structs by pointer when large or mutated, by value when small and immutable.
- Slices: `append` may reallocate; never keep a sub-slice of a large slice alive (copy it).
- Table-driven tests with `t.Run` subtests.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Nil map write | panic at runtime | `make(map[K]V)` |
| Nil pointer deref after ignoring err | panic | check `err` before use |
| Goroutine leak | memory grows, hangs on shutdown | context + WaitGroup, close channels |
| Loop variable capture (pre-1.22) | all closures see the last value | `v := v` inside the loop |
| Data race on a map | `fatal error: concurrent map writes` | mutex or `sync.Map` |
| Slice aliasing from `append`/sub-slice | unexpected shared mutations | copy: `append([]T(nil), s...)` |
| `defer` inside a loop | resources held until function end | wrap in a function or close explicitly |
| Unbuffered channel with no reader | deadlock | buffer, or ensure the receiver exists |
| `time.Now()` in tests | flaky | inject a clock |
| Integer division / float money | rounding errors | integer paise, `decimal` library |
| `errors.New` losing context | unhelpful logs | `fmt.Errorf("%w")` chain |
| Ignoring `ctx` cancellation | slow shutdown, work after cancel | pass and check `ctx.Err()` |
| Shadowed `err` | a check that never fires | `go vet` shadow, careful `:=` |
| Interface holding a nil pointer | `if x != nil` is true but the call panics | return a real nil, not a typed nil |

### Debugging
`dlv debug ./cmd/app` (Delve) for breakpoints and goroutine inspection. `GOTRACEBACK=all` prints every goroutine on panic — the deadlock message `all goroutines are asleep` is usually self-explanatory once you read the goroutine states. `-race` for every test run; races are otherwise invisible. `go tool pprof` for CPU/heap/block/mutex: `import _ "net/http/pprof"` and hit `/debug/pprof/`. `go vet` catches a surprising share of real bugs (printf args, lock copying, unreachable code).

### Error decoder
`declared and not used` → delete it or use `_`. `concurrent map writes` → add a mutex. `all goroutines are asleep - deadlock!` → a channel with no peer. `missing go.sum entry` → `go mod tidy`. `build constraints exclude all Go files` → wrong GOOS/tags. Full table: `../core/error-message-decoder.md`.

### Performance
`pprof` first (`-cpuprofile`, `-memprofile`, `-benchmem`). Wins: preallocate slices (`make([]T, 0, n)`), avoid interface boxing in hot loops, `strings.Builder` instead of `+`, `strconv` instead of `fmt.Sprintf`, `sync.Pool` for hot temporary buffers, buffer the writer (`bufio`), batch DB calls, set connection-pool limits (`SetMaxOpenConns`), avoid `defer` in the hottest inner loop. The GC is good — allocation count is what to attack.

### Review checklist
1. Every error checked, wrapped with `%w`, and returned or handled.
2. Every goroutine has an owner and a way to stop; `ctx` propagated.
3. No nil-map writes; no `defer` in loops.
4. Shared state guarded; `-race` clean.
5. Interfaces defined at the consumer, small (1–3 methods).
6. `gofmt`/`go vet`/`staticcheck` clean; `govulncheck` clean.
7. Table-driven tests including the error branches.
8. No global mutable state; config injected.

---

<a id="25-groovy-gradle"></a>

## Groovy / Gradle

### Snapshot
Dynamic JVM language, optionally typed (`@CompileStatic`), closures, Groovy truth (empty collections are false), builders and DSLs. Its main modern use is **Gradle build scripts** (`build.gradle`, `build.gradle.kts`), Jenkins pipelines and legacy Java-adjacent code.

### Commands
```bash
groovy script.groovy
./gradlew tasks
./gradlew build --scan
./gradlew dependencies --configuration runtimeClasspath
./gradlew clean build --refresh-dependencies
./gradlew build -i            # info logging
./gradlew build --stacktrace --debug
groovyConsole
```

### Gradle specifics worth knowing
- **`build.gradle` (Groovy) vs `build.gradle.kts` (Kotlin)** — different syntax, same model. Match the file you are in.
- `plugins { }` block first; avoid the legacy `apply plugin:` form in new code.
- Prefer `implementation` over `api` (smaller compile classpath, faster builds).
- Use the wrapper (`./gradlew`) and the version catalog (`gradle/libs.versions.toml`) if present — never a global Gradle.
- The build cache and configuration cache change behaviour; a "works locally, fails in CI" build is often a cache difference (`--no-build-cache` to test).
- `tasks.register` (lazy) over `task` (eager) for performance.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Dynamic typing surprise | `MissingPropertyException` | `@CompileStatic` on classes that matter |
| Groovy truth | `[]`/`0`/`""` treated as false | explicit `!= null`, `!isEmpty()` |
| GString vs String as a map key | key not found | `.toString()` on the key |
| Closure delegate confusion | `delegate` calls the wrong object | `@DelegatesTo`, explicit `owner`/`delegate` |
| Gradle configuration-time work | slow builds | move to execution time (`doLast`, providers) |
| Version conflict on the classpath | `NoSuchMethodError` | `dependencyInsight`, `resolutionStrategy` |
| `+=` on a collection in a loop | O(n²) | `addAll`, or a builder |
| Swallowed exception in a pipeline step | green build, broken deploy | fail the stage, log the cause |
| Unpinned plugin version | non-reproducible build | pin every plugin version |

### Debugging
`./gradlew build --stacktrace --info` (and `--debug` when that is not enough). `./gradlew dependencyInsight --dependency <lib>` to find who pulls a version. `groovy -e 'println 1+1'` for a quick expression. Jenkins: `sh 'set -x; ...'` for tracing, and read the stage log, not just the summary. For a closure that "does nothing", print `owner`, `delegate` and `thisObject`.

### Error decoder
`Could not resolve all dependencies` → repository/auth/network/version. `NoSuchMethodError` at runtime → two versions of a library. `MissingPropertyException` → a typo or an undeclared variable. `Unsupported class file major version` → Gradle's JVM is too old for the target. `Execution failed for task ':compileJava'` → the real error is above that line. Full table: `../core/error-message-decoder.md`.

### Performance
Gradle: enable the build cache and configuration cache, use `implementation`, avoid `allprojects { }` scans, keep the build script declarative, and measure with `--profile`. Groovy runtime: `@CompileStatic` gives near-Java speed; dynamic dispatch in a hot loop does not.

### Review checklist
1. `@CompileStatic` on performance-sensitive or large classes.
2. GStrings converted to `String` when used as keys or stored.
3. Build scripts declarative; no work at configuration time.
4. Dependencies pinned (catalog or explicit versions); `implementation` over `api`.
5. Exceptions in pipeline steps fail the stage and log context.
6. Groovy truth not used where `null` must be distinguished from empty.
7. `./gradlew build` reproducible from a clean checkout.
8. No credentials in build scripts; use environment variables or a credentials plugin.

---

<a id="26-haskell"></a>

## Haskell

### Snapshot
Purely functional, lazy by default, statically typed with type classes, no mutable state without an explicit monad (`IO`, `ST`, `State`). GHC's type checker is the main defect filter. Laziness is a feature and a leak source.

### Commands
```bash
cabal build / cabal test / cabal repl
stack build / stack test / stack ghci
ghc -Wall -Wcompat -Werror Main.hs
hlint .
ormolu --mode inplace $(find . -name '*.hs')
cabal check
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Space leak from lazy accumulation | memory climbs, then OOM | strict fields (`!`), `foldl'`, `BangPatterns` |
| `head`/`fromJust`/`!!` on empty | runtime exception | pattern match, `Maybe`, `safe` variants |
| `String` in a hot path | very slow (linked list of Char) | `Text` (`Data.Text`) |
| `length` on a huge list | O(n) traversal you did not expect | avoid, or use a strict structure |
| `read` on user input | exception | `readMaybe` |
| `error`/`undefined` in a library | crash | return `Either`/`Maybe` |
| `unsafePerformIO` | broken referential transparency | redesign |
| Missing `INLINE`/fusion for a hot loop | slow | check with `-ddump-simpl`; use `foldr`/list fusion |
| Partial pattern match | `Non-exhaustive patterns` at runtime | `-Wincomplete-patterns` (on with `-Wall`) |
| Deriving without `Eq`/`Ord` where needed | compile error | add deriving clauses |
| `Int` overflow | silent wrap | `Integer` for big numbers, or check bounds |

### Debugging
`ghci` with `:break`, `:step`, `:trace` for a real debugger; `Debug.Trace.trace` for quick instrumentation (and remove it after). `-Wall` catches most mistakes at compile time. For space leaks, `+RTS -s` shows allocation and residency; `hp2ps`/eventlog for a heap profile. `-fno-code` for a fast type check without building.

### Error decoder
`Non-exhaustive patterns in function f` → add the missing case. `Couldn't match type` → read the "Expected/Actual" pair; the error is usually at the boundary of a function you wrote. `No instance for (Show X)` → add `deriving Show`. `Ambiguous type variable` → annotate. `Prelude.head: empty list` → the `head` you left in. Full table: `../core/error-message-decoder.md`.

### Performance
`-O2`, then `+RTS -s` and a heap profile. Wins: `Text` over `String`, strict folds, strict record fields, `Data.Map`/`Data.HashMap` with the right strictness, avoid repeated `length`, `ByteString` for binary IO, `vector` for numeric arrays, and check for thunk accumulation before micro-tuning.

### Review checklist
1. No partial functions (`head`, `fromJust`, `!!`, `read`) on data that can be empty or malformed.
2. Strictness where accumulation happens (`foldl'`, bang patterns, strict fields).
3. `Text`/`ByteString` at the IO boundary, `String` only for small literals.
4. Exhaustive patterns, `-Wall -Werror` clean.
5. No `unsafePerformIO`/`error` in library code.
6. Total functions: every input shape returns a value.
7. `hlint` clean; `ormolu` formatted.
8. Property tests (QuickCheck/Hedgehog) for the core invariants.

---

<a id="27-haxe"></a>

## Haxe

### Snapshot
Statically typed, compiled to many targets (JS, C++, C#, Java, Python, PHP, Lua, HashLink, Flash). Null safety, pattern matching, macros, and a type system that adapts per target — which means "it compiles for JS" does not mean it behaves the same on C++.

### Commands
```bash
haxe -main Main -cp src -js out/main.js
haxe -main Main -cp src -cpp out/cpp
haxelib install <lib>
haxe --interp -main Main        # run on the eval target
```

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Target-specific null behaviour | works on JS, crashes on C++ | `Null<T>` explicitly, check before use |
| Int overflow | differs per target (JS has no int) | use `Float` deliberately, or bound the values |
| String encoding differences | mojibake on some targets | explicit UTF-8 handling at boundaries |
| Cast that only works on one target | runtime error elsewhere | `Std.isOfType` + pattern match |
| Blocking call on JS | frozen page | async on JS, threads elsewhere |
| Macro surprise | code that does not exist where you expect | `-D dump=pretty` to see the generated output |
| Missing `-D` defines per target | conditional code not compiled | declare defines in the build file |

### Debugging
`haxe --interp` runs on the eval target with a real stack trace — the fastest way to debug logic before dealing with a target. For JS, source maps plus the browser debugger; for C++, `gdb` with `-debug`. `-D dump=pretty` writes the generated source so you can see exactly what the macro produced.

### Review checklist
1. `Null<T>` used wherever a value can be absent.
2. Numeric types chosen for the weakest target (JS has no int).
3. No target-specific cast without a guard.
4. Build defines declared per target.
5. Tested on the target that ships, not only on eval/JS.

---

<a id="28-html-css"></a>

## HTML / CSS

### Snapshot
Declarative markup and a cascade. No compiler, no types, no errors — a mistake renders wrong instead of failing. Layout is boxes (normal flow, flex, grid), sizing is content/box-dependent, and the cascade plus specificity decides which rule wins.

### Commands / workflow
```bash
npx serve .                       # local static server
chromium --headless --screenshot=shot.png --window-size=360,800 file.html
npx stylelint "**/*.css"
npx html-validate "**/*.html"
## DevTools: Elements (computed styles), Layout (grid/flex overlay), Lighthouse (a11y)
```

### The layout decision tree
1. One-dimensional arrangement (a row or a column) → **flexbox**.
2. Two-dimensional (rows *and* columns) → **grid**.
3. Overlapping or layered → `position: relative` on a parent with absolutely positioned children, or grid stacking.
4. Content that flows like text → normal flow; do not force flex on prose.
5. Centering one thing → `display: grid; place-items: center` on the parent.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Missing `<meta name="viewport" content="width=device-width, initial-scale=1">` | page tiny/zoomed on mobile | add it |
| Fixed widths and heights | overflow, clipped text on small screens | `max-width`, `min-height`, `clamp()` |
| `height: 100%` without a parent height | collapses | `min-height: 100dvh` on the container |
| Overflow from a flex child | content spills out | `min-width: 0` on the flex child (the classic flexbox bug) |
| Specificity war | rules not applying, `!important` everywhere | flat specificity, BEM or a layer, `@layer` |
| Margin collapse | unexpected gaps | padding, or `display: flow-root` |
| `z-index` not working | element stays behind | a positioned ancestor with a stacking context |
| Absolute positioning on content | overlap at other widths | flex/grid, or `inset` with care |
| Text not wrapping (long URL/word) | horizontal scroll | `overflow-wrap: anywhere`, `word-break` |
| Images with no dimensions | layout shift (CLS) | width/height attributes or `aspect-ratio` |
| Missing `alt` | accessibility failure | descriptive `alt`, or `alt=""` for decorative |
| Unlabelled inputs | screen readers fail, clicks miss | `<label for>`, or `aria-label` |
| Colour-only meaning | inaccessible | add text/icon, check contrast (4.5:1 body text) |
| `outline: none` on focus | keyboard users lost | visible `:focus-visible` style |
| Missing `box-sizing: border-box` | padding changes widths | set globally |
| Fonts loading late | layout shift, flash | `font-display: swap`, preload |

### Debugging
- **Inspect the computed style**, not your stylesheet: the DevTools Elements panel shows what actually won, and the "Inherited from" chain shows the cascade.
- **Grid/flex overlay** in DevTools reveals the tracks and the gaps immediately.
- **Toggle rules off one at a time** — faster than reading 400 lines of CSS.
- **Test at 360 px width first**, then 768, then 1280. Most layout bugs are the smallest width.
- A rule that "does not apply" is 90% of the time: a typo, a specificity loss, a later duplicate, or a media query that does not match.
- Horizontal scroll: `* { outline: 1px solid red }` finds the overflowing element in seconds.

### Performance
Critical CSS inline, defer the rest; `loading="lazy"` on below-the-fold images; explicit dimensions to avoid CLS; avoid deep selectors and `!important` chains; use `content-visibility: auto` for long lists; compress and serve modern formats (WebP/AVIF); minimise layout thrash in JS (batch reads then writes).

### Review checklist
1. Viewport meta present; layout works at 360 px without horizontal scroll.
2. Semantic elements (`header`, `nav`, `main`, `button`) rather than `div` with click handlers.
3. Every image has `alt` and dimensions; every input has a label.
4. Focus visible; keyboard reachable; contrast checked.
5. `box-sizing: border-box` global; no fixed heights on text containers.
6. Specificity flat; no `!important` without a comment explaining it.
7. `prefers-reduced-motion` respected for animations.
8. Validated markup; no duplicate IDs.

---

<a id="29-java"></a>

## Java

### Snapshot
Statically typed, JVM, GC'd, reference semantics, nominal typing, checked exceptions. `int` is always 32-bit, `long` 64-bit. Values are boxed (`Integer`) when in collections — identity and null become traps. Modern Java (17+) has records, sealed types, pattern matching and text blocks; use them.

### Layout and commands
```
pom.xml | build.gradle(.kts)     build
src/main/java/...                code (package = directory)
src/test/java/...                tests
target/ | build/                 output
```
```bash
./mvnw test                      # or ./gradlew test  — always the wrapper
./mvnw -q compile
./mvnw dependency:tree           # duplicate / conflicting versions
./mvnw -U clean install -DskipTests
java -jar target/app.jar
javac -Xlint:all -Werror src/...  # all warnings, as errors
java -XX:+ShowCodeDetailsInExceptionMessages -jar app.jar   # helpful NPEs
jstack <pid>                     # thread dump (deadlock / hang)
jmap -dump:live,format=b,file=heap.hprof <pid>
jcmd <pid> GC.heap_info
java -XX:StartFlightRecording=filename=rec.jfr app.jar      # JFR profiling
```

### Idioms that matter
- `record` for data carriers; `final` fields; immutable objects.
- `Optional<T>` for a return that may be absent — never as a field, never as a parameter, never `.get()` without `isPresent`.
- Try-with-resources for anything `AutoCloseable`; it closes on the exception path too.
- Streams for collection transforms; a plain `for` loop when there is side effects, early exit, or an index.
- `List.of` / `Map.of` for immutable literals; `new ArrayList<>(existing)` for a mutable copy.
- Exceptions: unchecked for programming errors, checked for recoverable contract failures. Never `catch (Exception e) {}`.
- `StringBuilder` in loops; `String.format` or a logger's `{}` placeholders, not `+` in a hot path.
- Concurrency: `java.util.concurrent` (`ExecutorService`, `ConcurrentHashMap`, `CompletableFuture`), not raw `synchronized` blocks scattered around. Virtual threads (21+) for blocking I/O at scale.
- `equals` and `hashCode` together, or neither; `Objects.equals`/`Objects.hash`.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| NPE at a use site | the cause is a method returning null | `Optional`, or fail fast in the producer |
| `==` on boxed types / Strings | works for small ints and interned strings only | `.equals` |
| `equals` without `hashCode` | object lost in a `HashMap`/`HashSet` | override both, or use a record |
| Mutable key in a map | entry cannot be found after mutation | immutable keys |
| `ConcurrentModificationException` | mutation during iteration | iterate a copy, or `Iterator.remove` |
| Unclosed resource | connection pool exhaustion | try-with-resources |
| Swallowed exception | silent failure, green logs | log + rethrow with context |
| Integer division | `5/2 == 2` | `double` or explicit rounding |
| `int` overflow on money/IDs | negative totals | `long` or `BigDecimal` |
| `BigDecimal.equals` vs `compareTo` | `1.0` != `1.00` | `compareTo(...) == 0` for values |
| String concat in a loop | O(n²) | `StringBuilder` |
| Static mutable state | tests interfere, thread-unsafe | instance state, or a proper singleton |
| `System.out.println` in production | no levels, no context | a logger (`slf4j`) |
| Catching `Throwable` | swallows `OutOfMemoryError` | catch what you can handle |

### Debugging
`jdb` or IDE remote debug (`-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005`). For a hang: `jstack` twice, a few seconds apart, and look for threads stuck in the same frame. For memory: heap dump + Eclipse MAT dominator tree. For CPU: JFR or `async-profiler` (`-e cpu`). `-XX:+HeapDumpOnOutOfMemoryError` should be on in production. Read the *deepest* application frame in the stack, and remember the NPE line tells you what was null only if you enable detailed messages.

### Error decoder
`NoSuchMethodError`/`NoClassDefFoundError` → two versions of one library on the classpath: `dependency:tree`. `UnsupportedClassVersionError` → compiled for a newer JDK. `OutOfMemoryError: Metaspace` → classloader leak. `Could not resolve dependencies` → registry/auth/network. Full table: `../core/error-message-decoder.md`.

### Performance
Warm up before measuring; JMH for microbenchmarks (never `System.nanoTime` in a loop). Wins: fix the N+1, add the index, cache with a bounded cache, avoid boxing in hot loops, size collections, use `StringBuilder`, stream large results instead of loading a list, raise `-Xmx` only after a heap analysis. GC tuning is the last step: pick the collector for the workload (G1 default, ZGC for huge heaps and low pause) and measure with GC logs (`-Xlog:gc*`).

### Review checklist
1. Every resource in try-with-resources.
2. No `Optional.get()`, no `null` returned from a public method without a documented reason.
3. `equals`/`hashCode` consistent; records where possible.
4. No mutable statics; no shared mutable state without a concurrent structure.
5. Exceptions logged with context and either handled or propagated.
6. `-Xlint:all` clean; no raw types, no unchecked casts without a reason.
7. Money in `BigDecimal` or `long` minor units, never `double`.
8. Tests cover the failure branch of every external call (use a fake, not a mock of the class under test).

---

<a id="30-javascript-typescript"></a>

## JavaScript / TypeScript

### Snapshot
Dynamic, single-threaded event loop, prototype-based objects, `number` is a float64, GC'd, mutable by default. TypeScript adds a compile-time type layer that is erased at runtime — it protects you only where types actually reach, so validate at every boundary. `await` yields, and anything can change across it.

### Layout and commands
```
package.json               scripts + deps; lockfile next to it
tsconfig.json              strict: true, noImplicitAny, strictNullChecks
src/                       source
dist/ or build/            output (never edit by hand)
node_modules/              deps (never commit)
```
```bash
npm ci                        # deterministic install from the lockfile
npm run dev / build / test    # use the project's scripts
npx tsc --noEmit              # type check without emitting
npx eslint . --max-warnings 0
npx prettier --check .
npx vitest run --coverage     # or: npx jest
node --inspect-brk dist/index.js
node --cpu-prof app.js        # writes a .cpuprofile
node --trace-warnings app.js
npx clinic doctor -- node app.js
```

### Idioms that matter
- `const` by default, `let` when reassigned, never `var`.
- `===`/`!==` always. `==` coerces (`"" == 0` is true).
- Optional chaining `a?.b?.c` and nullish `??` (not `||`, which also swallows `0` and `""`).
- `async/await` with `try/catch`; `Promise.all` for parallel independent work; `Promise.allSettled` when partial failure is acceptable.
- Modules: ESM (`import`/`export`). Mixing with CommonJS (`require`) in one project is a top source of "x is not a function".
- Immutability at boundaries: `{ ...obj, field }` for updates, `structuredClone` for deep copies, `Object.freeze` where mutation would be a bug.
- `Array` methods over `for` with index, unless you need early exit (`for...of` + `break`).
- Types: `unknown` at boundaries then narrow; avoid `any`; `readonly` on data that must not change; discriminated unions for state.
- Never trust `JSON.parse` output — validate it (`zod`, `valibot`, a hand-written guard).

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `undefined` from a missing field | "cannot read properties of undefined" | optional chaining + a real check + boundary validation |
| `await` in a `forEach` | nothing waits, results empty | `for...of` or `Promise.all(map)` |
| Floating point money | 0.1+0.2 = 0.30000000000000004 | integer paise, or a decimal library |
| `this` binding lost | method passed as a callback fails | arrow function, or `.bind` |
| Mutating shared state in React | UI does not update, or updates wrongly | new objects/arrays, `setState(prev => ...)` |
| Stale closure | handler uses old state | functional updates, or a ref |
| `sort()` default | `[10,9,1].sort()` → `[1,10,9]` | always pass a comparator |
| Number precision on IDs | big int IDs lose precision | `BigInt`, or keep them as strings |
| Blocking the event loop | all requests stall | async IO, worker threads, streaming |
| Unhandled rejection | silent crash or unlogged failure | `await` everything; a process-level handler that logs |
| `parseInt` without radix / with garbage | `parseInt("12px")` = 12 | `Number()` + validation, or a schema |
| Date mutation | `setDate` mutates in place | create a new `Date`; prefer `Temporal`/`date-fns` |
| Prototype pollution | `Object.assign({}, userJson)` with `__proto__` | validate keys, `Object.create(null)`, schema |
| Import cycle | one side is `undefined` at load | restructure; move shared types to their own module |

### Debugging
```bash
node --inspect-brk app.js          # then chrome://inspect
node --trace-warnings app.js
DEBUG=* node app.js                # for the `debug` package
npx tsc --noEmit                   # TS errors first, before runtime guesses
```
Browser: DevTools console, Network tab (status, payload, timing), Sources breakpoints, `debugger;` statement, `console.table`/`console.trace`. A `TypeError` on a DOM element usually means the script ran before the element existed — check script placement and `defer`.

### Error decoder
`x is not a function` → wrong import shape or a stale build: check the export and rebuild. `Unexpected token '<'` → the server returned HTML (a 404 page) where JS was expected. `ERR_OSSL_EVP_UNSUPPORTED` → old webpack on Node 17+. `Hydration failed` → server and client rendered differently. `EADDRINUSE` → port taken. Full table: `../core/error-message-decoder.md`.

### Performance
Measure with the Performance panel or `--cpu-prof`; `clinic` for a diagnosis. Wins: reduce bundle size (dynamic import, drop a dependency), virtualise long lists, debounce input handlers, memoise expensive renders, avoid layout thrash (batch DOM reads then writes), stream large payloads, use `Set`/`Map` for lookups, paginate instead of `slice` on a huge array every render.

### Review checklist
1. `strict` in tsconfig, no `any` in new code, `unknown` narrowed at boundaries.
2. Every external payload validated, not cast.
3. Every promise awaited or explicitly handled.
4. No `==`; no `||` where `??` is meant.
5. Money and IDs not in `number` where precision matters.
6. No mutation of props/state/imported objects.
7. Cleanup returned from every `useEffect` that subscribes, listens or starts a timer.
8. `npm audit` clean for production deps; lockfile committed.

---

<a id="31-julia"></a>

## Julia

### Snapshot
Dynamically typed with multiple dispatch, JIT-compiled, 1-based indexing, column-major arrays, GC'd. Fast when types are stable and slow when they are not — type instability is the central performance defect. Best for numerical and scientific computing.

### Commands
```bash
julia script.jl
julia --project=. -e 'using Pkg; Pkg.instantiate()'
julia --project=. -e 'using Pkg; Pkg.test()'
julia -e 'using Profile; @profile f(); Profile.print()'
julia -e 'using BenchmarkTools; @benchmark f(x)'
julia --project=. -t auto script.jl     # threads
julia --project=. -e 'using JET; @report_opt f(1)'
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Type instability (an untyped container or a union return) | 10–100× slower | annotate fields, `@code_warntype`, concrete types |
| Global variables in a function | slow, untyped | pass as arguments, or `const` |
| Growing an array in a loop | O(n²) | `push!` with `sizehint!`, or preallocate |
| Column-major misunderstanding | very slow iteration | iterate columns first (first index innermost) |
| `Array{Any}` | boxing on every element | concrete element type |
| Float vs Int in a loop | type instability | consistent types |
| Broadcasting vs loop confusion | wrong shape or slow | `.` operators for vectorised, loops when clearer |
| `==` on floats | false | `isapprox` |
| Mutating a function argument unexpectedly | aliasing bugs | `!` convention, document mutation |
| `@time` including compilation | misleading | `@btime` from BenchmarkTools, after a warm-up |
| Missing `const` on a module-level constant | recompilation, slow access | `const X = ...` |

### Debugging
`@code_warntype f(x)` for type stability (red `Any` is the problem), `@code_llvm`/`@code_native` for what was generated. `Infiltrator.jl` `@infiltrate` for a real breakpoint inside a function. `Debugger.jl` `@enter f(x)` for stepping. `JET.jl` for static error detection. Errors name the method and the argument types — a `MethodError` almost always means a type mismatch, not a missing function.

### Error decoder
`MethodError: no method matching f(::Int64)` → the signature does not accept that type; read the "closest candidates" list. `UndefVarError` → a typo or a missing `using`. `BoundsError` → an index out of range (1-based). `DimensionMismatch` → array shapes. `StackOverflowError` → infinite recursion. `InexactError` → a float where an integer was required. Full table: `../core/error-message-decoder.md`.

### Performance
`@btime` and `Profile` first. Wins: kill type instability, avoid globals, preallocate and `sizehint!`, iterate in memory order, `@views`/`@inbounds` only with proven bounds, `StaticArrays` for tiny fixed arrays, multithread with `Threads.@threads` over independent work, and check allocation counts with `@time` before blaming the algorithm.

### Review checklist
1. No untyped globals in hot code; module-level constants are `const`.
2. Struct fields have concrete types; no `Array{Any}` in a hot path.
3. `@code_warntype` clean on the hot functions.
4. Mutation marked with `!` and documented.
5. `isapprox` for float comparisons.
6. Iteration order respects column-major layout.
7. `Pkg.test()` green; `Project.toml`/`Manifest.toml` committed.
8. Benchmarks (`@btime`) exist for the performance-critical path.

---

<a id="32-kotlin"></a>

## Kotlin

### Snapshot
Statically typed on the JVM (also Native/JS), null-safety in the type system (`String?` vs `String`), coroutines for async, data classes, sealed classes, extension functions. Interoperates with Java, which means Java's nullability is invisible unless annotated — treat every Java return value as nullable.

### Layout and commands
```
build.gradle.kts            build (or pom.xml)
src/main/kotlin/...         code
src/test/kotlin/...         tests
gradle/wrapper/             use ./gradlew, never a global gradle
```
```bash
./gradlew build
./gradlew test
./gradlew ktlintFormat detekt
./gradlew dependencies
./gradlew run --args="..."
./gradlew installDist
```

### Idioms that matter
- `val` by default, `var` when needed. Immutable collections (`listOf`, `mapOf`) unless mutation is required.
- `data class` for carriers; `sealed interface`/`sealed class` + exhaustive `when` for state.
- Nullability: `?.`, `?:`, `?.let`, `requireNotNull` at boundaries. `!!` is a defect marker — every `!!` needs a reason it cannot be null.
- Scope functions: `let` (transform/nullable), `apply` (configure), `also` (side effect), `run` (compute), `with` (grouped calls). Do not nest them.
- Coroutines: `suspend` functions, `coroutineScope`, structured concurrency. Never `GlobalScope`; never block inside a coroutine (`withContext(Dispatchers.IO)`).
- Extension functions for utility, but not to hide a bad design in another module.
- `Sequence` for lazy chains over large collections; `List` for small ones.
- `Result`/sealed error types or exceptions — pick one per layer and be consistent.
- `@JvmStatic`, `@JvmOverloads` when the Java side must call it comfortably.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `!!` on a nullable | `NullPointerException` at runtime | `?:`, `?.let`, or fail with `requireNotNull` and a message |
| Platform type from Java | silent NPE | annotate the Java side, or treat as nullable |
| `GlobalScope.launch` | work outlives its scope, lost errors | `viewModelScope`/`coroutineScope`, structured |
| Blocking in a coroutine | stalled dispatcher | `withContext(Dispatchers.IO)` |
| `runBlocking` in production | thread starvation | suspend all the way |
| Mutable shared state in a coroutine | race | `Mutex`, `StateFlow`, confinement |
| `==` on `Float`/`Double` | false negatives | tolerance compare |
| `BigDecimal` equality | scale-sensitive | `compareTo` |
| Lateinit uninitialised | `UninitializedPropertyAccessException` | `by lazy`, nullable, or constructor |
| Java interop generics | `ClassCastException` | explicit types at the boundary |
| `listOf` mutated via cast | `UnsupportedOperationException` | `toMutableList()` |
| Non-exhaustive `when` after adding a subtype | compile error or wrong branch | sealed + `when` without `else` |

### Debugging
IDE debugger with coroutine-aware stepping; `kotlinx-coroutines-debug` (`-Dkotlinx.coroutines.debug`) prints coroutine names in stack traces. `jstack` for a hang. A coroutine that never completes is usually a missing `join`/`await`, a dispatcher with one thread, or an exception swallowed by a `launch` (use `CoroutineExceptionHandler` or `async` + `await`). `./gradlew test --tests "pkg.Class.method"` for one test.

### Error decoder
`NullPointerException` with `!!` in the trace → the assertion you wrote. `UninitializedPropertyAccessException` → `lateinit`. `Unresolved reference` → missing import/dependency. Gradle `Could not resolve` → repository/auth/network. Full table: `../core/error-message-decoder.md`.

### Performance
JVM rules apply: warm up, JMH for microbenchmarks. Wins: sequences for large lazy chains, avoid boxing (`IntArray` over `List<Int>` in hot loops), `inline` for higher-order hot functions, `StringBuilder`, coroutines instead of thread-per-request, connection pooling, `Dispatchers.IO` sized for the workload.

### Review checklist
1. No `!!` without a comment proving non-nullness.
2. Coroutines scoped and structured; no `GlobalScope`, no `runBlocking` in production.
3. `sealed` + exhaustive `when` for state, no silent `else`.
4. Immutable data by default; mutable only where justified.
5. `val` over `var`; no public mutable collections.
6. Money as `BigDecimal` (or `Long` minor units) compared with `compareTo`.
7. Java interop boundaries annotated and tested.
8. ktlint + detekt clean.

---

<a id="33-lisp-scheme-racket"></a>

## Lisp / Scheme / Racket

### Snapshot
S-expressions, prefix notation, code as data (homoiconic), macros for syntactic abstraction, garbage collected, usually dynamically typed (Racket has gradual typing). `Common Lisp` is a large standardised language; `Scheme` is minimal with continuations; `Racket` is a Scheme with a strong module system and teaching languages. Emacs Lisp is a separate dialect for editor config.

### Commands
```bash
## Racket
racket file.rkt
raco test .
raco fmt -i file.rkt
## Scheme (Guile / Chez / Chicken)
guile -l file.scm
## Common Lisp (SBCL)
sbcl --script file.lisp
(load "file.lisp")   ; in the REPL
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Deep non-tail recursion | stack overflow | accumulator + tail call, or `do`/`for/fold` |
| `car`/`cdr` of an empty list | error | check `null?`/`empty?` first |
| Mutation of shared structure | action at a distance | functional updates (`cons`, `assoc` on a copy) |
| `eq?` vs `equal?` | comparison fails on equal-but-distinct values | `equal?` for structure, `eq?` for identity |
| Macro hygiene problems | variable capture | `syntax-rules`/`syntax-parse`, gensyms |
| `set!` on an unbound variable | silently global (in some dialects) | `define` first, keep state in one place |
| Improper list | error deep in a call | build with `list`/`append`, not `cons` chains |
| Shadowing a builtin | confusing behaviour | rename |
| Reading a file with the wrong encoding | mojibake | explicit UTF-8 |
| Parenthesis mismatch | confusing error at EOF | an editor with structural editing (paredit) |

### Debugging
The REPL is the debugger — evaluate subexpressions in the running image. `(trace f)` (SBCL/Racket) prints calls and results. Racket: `(debug)` / DrRacket's stepper for beginners, `raco test` for the suite. SBCL: `(sb-debug:print-backtrace)` and the restarts list (the `0]`, `1]` options) which is genuinely the fastest recovery path in any language. Errors name the form and the value; read the innermost form first.

### Error decoder
`application: not a procedure` (Racket) → calling a non-function, usually an extra pair of parentheses. `car: contract violation, expected: pair?, given: '()` → an empty list. `unbound identifier` → a typo or a missing `require`/`use-package`. `undefined variable` (CL) → a missing `defvar`/`let`. Full table: `../core/error-message-decoder.md`.

### Performance
Racket: `raco make` for compiled zo files, `racket -y` for a JIT-friendly run, typed/racket for hot modules, and avoid `list-ref` in loops (O(n) per access). CL: SBCL compiles by default; declare types (`(declare (fixnum x))`) for numeric hot loops, use `(optimize (speed 3) (safety 1))` deliberately. Scheme: tail calls are guaranteed in R7RS; use them.

### Review checklist
1. Tail recursion where depth can grow.
2. No `car`/`cdr` on possibly-empty lists without a check.
3. `equal?` for structural comparison.
4. Macros hygienic; no accidental capture.
5. State confined (`set!`/`defvar` in one module).
6. Typed modules where the project uses them.
7. Tests run via `raco test`/the project's runner.
8. Formatting consistent (paredit or the project's formatter).

---

<a id="34-lua"></a>

## Lua

### Snapshot
Small, fast, embeddable, dynamically typed, tables are the only data structure (array + map), 1-based indexing, `nil` is both "absent" and "no value" (so a `nil` in a table ends the array part), no exceptions (use `error`/`pcall`). Coroutines for cooperative concurrency. Used in games (Roblox Luau, LÖVE), Neovim, Redis, nginx.

### Commands
```bash
lua script.lua
luajit script.lua          # much faster, different number semantics
luarocks install <rock>
luacheck .                 # lint
stylua .
busted                     # tests
lua -e "print(_VERSION)"
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| `nil` hole in a sequence | `#t` gives an unexpected length, `ipairs` stops early | no nil holes; use `table.remove`, or a sentinel |
| `#` on a table with holes | unreliable length | track the count yourself |
| 1-based vs 0-based confusion | off-by-one | be consistent; comment the index base |
| Global variable typo | a silent `nil` global | `local` everywhere; a linter catches it |
| `pcall` swallowing errors | silent failure | check the returned status and log the message |
| String concatenation in a loop | O(n²) | `table.concat` |
| Modifying a table while iterating with `ipairs` | skipped items | iterate a copy, or collect then remove |
| `0` vs `0.0` vs `"0"` | comparisons fail | be explicit with types |
| Integer/float subtype confusion (5.3+) | `1/2` is `0.5`, `//` is floor | use `//` for integer division |
| Coroutine never resumed / resumed after dead | silent stall or error | track status |
| Metatable `__index` recursion | stack overflow | guard the base case |

### Debugging
`print`/`io.stderr:write` with `debug.traceback()` for context. `debug.getinfo(2, "Sl")` inside a function gives the caller's file and line. `xpcall(f, debug.traceback)` preserves the stack on error. In Roblox: the output window plus `warn()`; in Neovim: `:lua print(vim.inspect(x))`; `:messages` for errors. `luacheck` finds uninitialised globals, which is the most common real bug.

### Error decoder
`attempt to index a nil value (global 'x')` → the variable was never set. `attempt to call a nil value` → a wrong method name or a missing require. `bad argument #1 to 'x'` → wrong type or count. `stack overflow` → infinite recursion or a metatable loop. Full table: `../core/error-message-decoder.md`.

### Performance
LuaJIT is fast; PUC Lua is not. Wins: `local` for hot variables (locals are registers, globals are hash lookups), `table.concat` for strings, avoid creating tables in inner loops, reuse tables, `ipairs` for arrays, avoid `string.format` in hot paths, and keep the GC in mind (`collectgarbage("count")`).

### Review checklist
1. Every variable `local` unless a global is intended.
2. No `nil` holes in sequences; `#` is only used on dense arrays.
3. `pcall`/`xpcall` results checked and logged.
4. Index base consistent and documented.
5. No table mutation during iteration.
6. `luacheck` clean; `stylua` formatted.
7. Tests (busted) cover the error paths.
8. No reliance on `#` for a table used as a set.

---

<a id="35-matlab-octave"></a>

## MATLAB / Octave

### Snapshot
Matrix-first, dynamically typed, 1-based indexing, copy-on-write, everything is a double array by default. Vectorised operations are the idiom; loops are slow but not forbidden. Octave is the free, mostly-compatible alternative — check which one the code targets (`isOctave`, or functions Octave lacks).

### Layout and commands
```matlab
% project layout
main.m            script
+folder/          package directory
function files    one function per file, filename == function name
tests/            matlab.unittest
```
```matlab
run('main.m')
matlab -batch "run_tests"            % headless CI
matlab.unittest.TestCase / runtests
checkcode('file.m')                  % static analysis (mlint)
profile on; ...; profile viewer      % profiler
dbstop if error; dbstop in file at 42
which -all func                      % which version is on the path
whos                                 % variable sizes and classes
```

### Idioms that matter
- Preallocate: `x = zeros(1, n)` before a loop; growing an array in a loop is O(n²).
- Vectorise with logical indexing (`x(x > 0)`), `.*`, `./`, `sum(..., 2)`.
- `end` for the last index; `numel`/`size(x, 1)`, never `length` for a matrix.
- Functions in their own files; `arguments` blocks for validation (R2019b+).
- `%` comments; `...` line continuation; `;` to suppress output.
- Handle NaN with `isnan`, not `== NaN` (which is false, always).
- `validateattributes`/`mustBe*` at function boundaries.
- Avoid `eval`; use function handles `@(x) ...` and `feval`.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Growing an array in a loop | very slow | preallocate |
| `==` with NaN | never true | `isnan` |
| Float equality | false | `abs(a-b) < tol`, `ismembertol` |
| `length` on a matrix | max dimension, wrong | `size`/`numel` |
| Logical index of the wrong orientation | wrong shape or error | `(:)`, `reshape` |
| `i`/`j` used as loop variables | imaginary unit shadowed | use `ii`/`jj` or `k` |
| Shadowing a builtin (`sum`, `max`) | mysterious wrong results | rename |
| Missing `end` in a nested function | confusing parse error | check the structure |
| `eval` on user input | security and speed | function handles |
| `clear all` in a script | wipes the environment | never in library code |
| Implicit expansion surprise (R2016b+) | silently broadcast arrays | explicit `bsxfun`-style intent, or size checks |
| Single vs double precision | precision loss | `double(x)` deliberately |

### Debugging
`dbstop if error` (or `dbstop if naninf`) then run — MATLAB drops you at the failing line with the workspace intact. `dbstop in file at line`, `dbstep`, `dbcont`, `dbquit`. `disp(size(x))` and `class(x)` before operating on anything. `profile on` / `profile viewer` for hotspots. In Octave: `keyboard`, `dbstop`, `debug_on_error(1)`.

### Error decoder
`Index exceeds the number of array elements` → off-by-one or an empty array. `Undefined function or variable 'x'` → not on the path, or a typo. `Matrix dimensions must agree` → a shape mismatch; print both sizes. `Not enough input arguments` → a call with too few args. `Subscript indices must either be real positive integers or logicals` → a 0 or a float index. Full table: `../core/error-message-decoder.md`.

### Performance
`profile` first. Wins: vectorise, preallocate, avoid `eval`, use built-in functions (they are compiled), avoid copies by writing functions that modify in place where the language allows, `sparse` for large sparse matrices, `parfor` for independent iterations (with the Parallel Computing Toolbox), preallocate cell arrays with `cell(n,1)`.

### Review checklist
1. Preallocation in every loop that grows an array.
2. No `== NaN`; no float equality without a tolerance.
3. `size`/`numel` instead of `length` on matrices.
4. No shadowed builtins; no `i`/`j` as loop counters.
5. `arguments`/`mustBe*` validation at function boundaries.
6. `checkcode` clean; no `eval` on external data.
7. Unit tests with `matlab.unittest` covering empty, NaN and single-element inputs.
8. Functions in files named after them; no `clear all` in library code.

---

<a id="36-mojo"></a>

## Mojo

### Snapshot
Python-superset syntax with a systems backend: static types where you want them, `fn` for strict functions, value semantics and ownership (borrow/`inout`/`owned`), SIMD and GPU offload. Aimed at numerical and AI workloads where Python is too slow but C++ is too painful.

### Commands
```bash
mojo run main.mojo
mojo build main.mojo -o app
mojo test
mojo format
mojo package mypkg
```

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `def` where `fn` was meant | loses static checking | use `fn` for new performance code |
| Ownership confusion | borrow error at compile time | annotate `borrowed`/`inout`/`owned` deliberately |
| Python-object in a hot loop | dynamic dispatch, slow | use typed values and SIMD |
| Uninitialised variable | compile error (good) | initialise at declaration |
| Index out of bounds | runtime error or UB | bounds-check, or use iterators |
| GPU kernel launched with the wrong size | partial results | compute the grid from the problem size and check |
| Assuming Python library compatibility | import fails | check what the Mojo ecosystem actually provides |

### Debugging
Compile errors are unusually informative — read the ownership note first. `mojo run` with `print` for values; there is no mature debugger yet, so structure the code so each step is observable. For performance, compare against a Python reference on the same input; a mismatch is a logic bug, not a speed issue.

### Review checklist
1. `fn` (not `def`) for anything performance-critical.
2. Ownership annotations deliberate, not guessed.
3. No Python-object in a hot loop.
4. GPU launch sizes derived, not hardcoded.
5. Results checked against a reference implementation.

---

<a id="37-nim"></a>

## Nim

### Snapshot
Statically typed, compiled to C/C++/JS, Python-like syntax, GC by default with `--mm:arc`/`orc` alternatives, macros and templates for metaprogramming, `Result`-style error handling via exceptions by default. Small binaries, good C interop.

### Commands
```bash
nim c -r main.nim
nim c -d:release --opt:speed main.nim
nimble install / nimble test
nim check main.nim          # type check only
nimpretty main.nim
nim c --mm:arc -d:useMalloc main.nim
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Nil deref on a `ref object` | crash or `NilAccessDefect` | check for nil, or use a value `object` |
| Exception escaping a `{.raises: [].}` proc | compile error | declare the raises set honestly |
| `result` shadowing in a proc | wrong return value | `result` is implicit; assign deliberately |
| String vs cstring at the C boundary | garbage | `cstring(s)`, keep the lifetime |
| `seq` index out of range | `IndexDefect` | `len` checks, `for` iteration |
| Integer overflow | wraps silently in release | `--overflowChecks:on` in debug, or `+%` deliberately |
| Case/underscore insensitivity surprise | two names collide | Nim is style-insensitive: `fooBar` == `foo_bar` |
| Effect system surprises (`{.raises.}`) | compile errors in generic code | propagate the raises set, or use `catch` |
| Uninitialised `var` | default zero value mistaken for real data | explicit init, `Option[T]` |
| GC pause in a realtime path | latency spikes | `--mm:arc`, arenas, avoid allocations |

### Debugging
`nim c --debugger:native -r` then `gdb ./main`. `echo`/`debugEcho` for instrumentation (removed in release builds with `-d:release` — use `echo` if you need it there). `nim check` for type errors without building. Defects (`IndexDefect`, `OverflowDefect`, `NilAccessDefect`) print the file and line — enable them (`--debugger:native`, default in debug builds).

### Error decoder
`type mismatch: got <X> but expected 'Y'` → a real type error; the note usually names the proc candidates. `Error: expression 'x' has no type` → an uninitialised or misspelled symbol. `SIGSEGV` → usually a nil `ref` or a bad C interop pointer. `cannot prove that 'x' is not nil` → an explicit nil check is needed. Full table: `../core/error-message-decoder.md`.

### Performance
`-d:release --opt:speed` first (never benchmark a debug build). Wins: `seq` over linked structures, avoid `string` concatenation in loops, `--mm:arc` to cut GC pauses, `openArray` parameters to avoid copies, `static`/comptime work moved out of runtime, and check `sizeof` for hot object layouts.

### Review checklist
1. Every `ref object` deref guarded; `Option`/nil checks at boundaries.
2. `raises` sets honest; no swallowed exceptions.
3. Overflow checks on in tests; wrapping only where intended.
4. No reliance on style-insensitive names colliding.
5. `string` at the boundary converted to `cstring` with a valid lifetime.
6. `nim check` clean; `nimpretty` applied.
7. Tests via `nimble test`, including the failure branches.
8. Release build exercised, not just the debug build.

---

<a id="38-objective-c"></a>

## Objective-C

### Snapshot
C with Smalltalk-style message passing, manual or ARC reference counting, dynamic dispatch (`objc_msgSend`), header/implementation split. Sending a message to `nil` returns `nil`/zero rather than crashing — which hides bugs instead of preventing them. Mostly legacy iOS/macOS, and interop glue for Swift.

### Commands
```bash
clang -fobjc-arc -Wall -Wextra -Werror file.m -framework Foundation
xcodebuild -scheme App -destination 'platform=iOS Simulator,name=iPhone 15' test
xcrun clang-format -i file.m
instruments -t "Allocations" App
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Message to `nil` | silently no-ops, wrong defaults | check before sending when the result matters |
| Retain cycle with a block | memory never freed | `__weak typeof(self) weakSelf = self;` |
| Strong delegate | cycle | `weak`/`assign` delegate properties |
| Missing `[super dealloc]`/wrong ARC mix | over-release or leak | ARC everywhere; do not call `dealloc`/`release` under ARC |
| `nil` in an `NSArray`/`NSDictionary` | exception | `NSNull`, or check |
| Mutating a collection while enumerating | exception | enumerate a copy |
| Block capturing a mutable loop variable | wrong value | capture an immutable copy |
| Format string mismatch (`%@` vs `%d`) | garbage or crash | match the specifier to the type |
| `strong` vs `copy` for `NSString` | a mutable string changes under you | `copy` for value-like properties |
| Category method collision | one implementation silently wins | prefix category methods |
| KVO without removing the observer | crash on dealloc | remove in `dealloc` |
| `dispatch_sync` on the main queue | deadlock | `dispatch_async`, or check the queue |

### Debugging
Xcode LLDB: `po object`, `p (int)expr`, `bt`, exception breakpoints (catch the throw site). Zombies (`NSZombieEnabled`) for over-released objects, Address Sanitizer for memory errors, the memory graph for retain cycles. `NSLog(@"%@ %d", obj, n)` is the fastest instrumentation; guard the format string. Read the first frame in your own code — the frames above are usually UIKit.

### Error decoder
`unrecognized selector sent to instance` → a message to the wrong type (often a `nil` that became something else, or a wrong cast). `EXC_BAD_ACCESS` → a deallocated object or a bad pointer. `NSInvalidArgumentException: *** -[__NSArrayM insertObject:atIndex:]: object cannot be nil` → a nil element. Full table: `../core/error-message-decoder.md`.

### Performance
Instruments Time Profiler first. Wins: avoid repeated `NSDateFormatter`/`NSRegularExpression` creation (cache them), reuse cells properly, downsample images off the main thread, avoid `NSString` concatenation in loops (`NSMutableString`), reduce `objc_msgSend` traffic in hot loops where measured, and use `dispatch_async` for I/O.

### Review checklist
1. No message sent to a possibly-`nil` object where the result matters.
2. Blocks capturing `self` use a weak reference.
3. Delegates are `weak`; observers removed in `dealloc`.
4. ARC everywhere; no manual `retain`/`release`.
5. `copy` on value-like properties (`NSString`, `NSArray`, blocks).
6. No collection mutation during enumeration.
7. Format strings match their arguments.
8. Builds clean with `-Wall -Wextra -Werror`; tests cover the nil paths.

---

<a id="39-ocaml"></a>

## OCaml

### Snapshot
Statically typed with strong inference, functional-first with modules and functors, immutable by default, GC'd (two: minor/major), exceptions plus `result` for errors, no null (`option`). Fast native compilation; used for compilers, formal tools, finance.

### Commands
```bash
dune build
dune test
dune utop                # REPL with libs loaded
dune fmt                 # ocamlformat
opam install <pkg>
ocamlfind / utop
ocamlc -w +a-4-9-40-41-42-44-45-70 file.ml    # aggressive warnings
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Non-exhaustive match | `Match_failure` at runtime | the compiler warns (warning 8) — treat warnings as errors |
| `Option.get`/`List.hd` on empty | exception | pattern match, `Option.value ~default` |
| `=` (structural) vs `==` (physical) | wrong comparison on mutable data | `=` for values, `==` only for identity |
| Mutable record/ref shared | surprising state | keep values immutable; confine `ref` |
| `List.length` in a loop condition | O(n²) | compute once |
| `String` concatenation in a loop | O(n²) | `Buffer` |
| Stack overflow on long lists | recursion depth | tail recursion with an accumulator |
| Polymorphic compare on functions/cycles | exception or wrong | explicit comparison functions |
| `float` vs `int` operator mixing | type error | `float_of_int`, `+.` etc. |
| Unused-variable warning ignored | a real typo | `-w +a` and fix |
| Module signature hiding needed functions | `.mli` out of sync | update the interface |

### Debugging
`utop` for interactive evaluation against real types. `OCAMLRUNPARAM=b` gives backtraces on exceptions; compile with `-g`. `dune utop` to explore a library. `Match_failure` names the file and line — that is usually enough. `ppx_deriving`/`pp` for printing values. For performance, `perf` and `-O3`-equivalent flags (`-O3 -unbox-closures`).

### Error decoder
`This expression has type X but an expression was expected of type Y` → read both; the error is often at the enclosing call. `Unbound value` → a missing `open` or a typo. `Match_failure` → non-exhaustive match. `Stack_overflow` → non-tail recursion. Full table: `../core/error-message-decoder.md`.

### Performance
Native (`dune build --profile release`) before measuring. Wins: tail recursion, `Buffer` for strings, `Array`/`Bytes` for numeric work, avoid boxing (specialised types), `Hashtbl` with a good initial size, `-O3 -unbox-closures`, and check the GC (`OCAMLRUNPARAM=v=0x400`) for a major-heap problem.

### Review checklist
1. All matches exhaustive; warnings as errors.
2. No partial functions (`List.hd`, `Option.get`) on untrusted data.
3. Tail recursion for anything that can be long.
4. `.mli` interfaces updated with the implementation.
5. `Buffer` for string building; no O(n²) concatenation.
6. `=` for structural comparison; `==` never used on values.
7. `dune fmt` applied; `dune build @all` clean.
8. Tests (`alcotest`/`ounit`) cover the error and empty cases.

---

<a id="40-odin"></a>

## Odin

### Snapshot
Statically typed systems language: explicit memory (allocators passed as values), no hidden allocations, `defer` for cleanup, slices and maps in the core, `when` for compile-time branching, C interop by design. Deliberately small — no traits, no operator overloading, no exceptions.

### Commands
```bash
odin build . -out:app
odin run . -- args
odin test .
odin check .            # type check only
odin fmt .
odin doc .
```

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Allocator not passed | uses the default (temporary) allocator by accident | thread the allocator explicitly through every proc |
| `defer` in a loop | cleanup delayed to proc end | scope the loop body in its own proc/block |
| Slice out of bounds | panic in debug, UB in release | `-debug` builds in tests, explicit length checks |
| Integer size assumptions | wrong on another arch | use `i32`/`i64` explicitly |
| Uninitialised struct | zero value mistaken for real data | initialise deliberately, use `ok_or`-style returns |
| Memory not freed | growth | one owner per allocation, `defer free` with the same allocator |
| Map key type mismatch | wrong lookup | match the key type exactly |

### Debugging
`odin build . -debug` enables bounds and overflow checks — reproduce there first. `gdb`/`lldb` work; `-sanitize:address` catches memory errors. `fmt.println`/`eprintln` for values. Odin has no exceptions, so a failure is either a returned error or a panic with a message that names the file and line.

### Review checklist
1. Every proc that allocates takes an allocator and documents the ownership of the result.
2. `defer free` with the same allocator that allocated.
3. Bounds and overflow checks on in test builds.
4. Explicit integer widths for anything on the wire or on disk.
5. No `defer` inside loops without a scoped block.

---

<a id="41-pascal-delphi"></a>

## Pascal / Delphi / Free Pascal

### Snapshot
Statically typed, compiled, 1-based `array[1..n]`, records, objects/classes, managed strings (Delphi/FPC), `try..except` and `try..finally`. Delphi/Object Pascal still runs a lot of Windows business software; Free Pascal/Lazarus is the open-source path.

### Commands
```bash
fpc -Mobjfpc -O2 -gl -vw main.pas            # -gl = line info for gdb
fpc -Cr -Co -Ci -Ct main.pas                 # range/overflow/IO/truncation checks
lazbuild project.lpi
dcc32 -W main.dpr                            # Delphi
gdb ./main
```

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Off-by-one on 1-based arrays | `ERangeError` or wrong data | enable `-Cr`; size from the domain |
| Uninitialised local variable | garbage values | `FillChar`, or initialise at declaration |
| `try..except` swallowing | silent failure | log and re-raise; `raise;` bare re-raises |
| Missing `try..finally` | leak on the exception path | every `Create` inside `try..finally Free` |
| String vs shortstring | truncation at 255 | use `AnsiString`/`string` deliberately |
| `with` block hiding scope | wrong field updated | avoid `with`, qualify the record |
| Integer overflow | wraps | `-Co`, or use `Int64` |
| `FreeAndNil` missing | dangling object | `FreeAndNil(obj)` and check `Assigned` |
| Set-of-enum misuse | silent truncation (sets are 256 bits) | use a different structure |
| Unicode confusion (Delphi) | mojibake | explicit `UTF8Encode`/`UTF8Decode` at boundaries |

### Debugging
Build with `-gl` (FPC) or the Delphi debug option for line info, then `gdb`. Range and overflow checks (`-Cr -Co`) turn silent corruption into an exception at the exact line — the single highest-value flag. `try..except on E: Exception do` with a log of `E.ClassName` and `E.Message` beats a bare handler.

### Review checklist
1. Range/overflow checks on in development builds.
2. Every allocated object freed on every path (`try..finally`).
3. No bare `except` with an empty body.
4. Arrays sized and indexed consistently (1-based).
5. `Assigned` checked before use.
6. String encoding explicit at every boundary.

---

<a id="42-perl"></a>

## Perl

### Snapshot
Dynamic, context-sensitive (`scalar` vs `list` context changes everything), sigils per type (`$scalar`, `@array`, `%hash`), regex integrated into the language, mostly legacy code today — but still everywhere in bioinformatics, sysadmin and old web stacks. `use strict; use warnings;` is mandatory.

### Commands
```bash
perl -c script.pl               # syntax check
perl -Mstrict -Mwarnings script.pl
perl -d script.pl               # debugger: n, s, c, p $x, x $obj
perlcritic script.pl
prove -lv t/                    # run the test suite
cpanm Module::Name
perl -MData::Dumper -e 'print Dumper(\%h)'
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Scalar vs list context | a count where a list was expected | `scalar(@a)` or `@a` deliberately |
| `$` vs `@` vs `%` sigil | wrong variable | read the sigil as "one / many / hash" |
| Missing `use strict`/`warnings` | silent typo'd globals | both, always |
| `open` without checking the return | silent failure | `open(my $fh, '<', $f) or die "open $f: $!"` |
| Two-arg `open` | shell injection | three-arg `open` with a mode |
| Regex on an undefined variable | warning + no match | check `defined` |
| `=~` modifying `$1` unexpectedly | captured values overwritten | copy captures immediately |
| Hash slice vs array | wrong data | `@h{@keys}` |
| `chomp` on the wrong variable | trailing newline in output | `chomp(my $line = $input)` |
| `sort` without a comparator on numbers | string sort (`10` < `9`) | `sort { $a <=> $b }` |
| Autovivification | an unexpected nested structure | `no autovivification;` or check `exists` |
| `$!` read after another call | wrong errno | read it immediately |

### Debugging
`perl -d` (the built-in debugger) with `n`, `s`, `c`, `p EXPR`, `x EXPR`, `b line`, `L` (breakpoints). `Data::Dumper`/`Data::Printer` to see structures. `Carp::confess` for a stack trace. `Devel::NYTProf` for a real profile. The classic Perl bug is a context error — when a value looks like a count, check whether the expression was evaluated in scalar context.

### Error decoder
`Can't locate X.pm in @INC` → module not installed, or a wrong `use lib`. `Global symbol "$x" requires explicit package name` → `use strict` and an undeclared variable. `Use of uninitialized value` → a variable that was never set. `Can't call method "x" on an undefined value` → null receiver. `Wide character in print` → missing `binmode(STDOUT, ':encoding(UTF-8)')`. Full table: `../core/error-message-decoder.md`.

### Performance
`Devel::NYTProf` first. Wins: read files in chunks or with `while (<$fh>)` (streams, does not load the file), avoid list-returning functions in scalar context, compile regexes once with `qr//` and the `/o` modifier, use `index` instead of a regex for a literal search, `join` instead of repeated concatenation, and hashes for lookups rather than `grep` in a loop.

### Review checklist
1. `use strict; use warnings;` (or `use v5.36;`) at the top.
2. Three-arg `open` with the return checked and `$!` in the message.
3. Context explicit wherever it matters (`scalar`, `wantarray`).
4. Regex compiled once; captures copied before the next match.
5. UTF-8 explicit on every file handle.
6. Numeric sort comparators where numbers are sorted.
7. `perlcritic` clean at a sensible severity; `prove` green.
8. Tests cover the failure branch and malformed input.

---

<a id="43-php"></a>

## PHP

### Snapshot
Dynamic, request-scoped, GC'd, arrays are ordered hash maps (the universal data structure), mutable strings, weak typing by default with a modern type system available. PHP 8+ has strict types, named arguments, enums, readonly properties, union types and a real JIT. Frameworks: Laravel, Symfony.

### Layout and commands
```
composer.json / composer.lock
public/index.php            front controller
src/ app/                   code (PSR-4 autoload)
tests/                      PHPUnit / Pest
vendor/                     deps (never commit)
```
```bash
composer install --no-dev --optimize-autoloader
composer dump-autoload
./vendor/bin/phpunit --testdox
./vendor/bin/phpstan analyse --level=8 src
./vendor/bin/psalm
./vendor/bin/phpcs --standard=PSR12 src
./vendor/bin/php-cs-fixer fix
composer audit
php -d error_reporting=E_ALL -d display_errors=1 script.php
php -l file.php                 # syntax check
php -d xdebug.mode=debug script.php
```

### Idioms that matter
- `declare(strict_types=1);` at the top of every file. Without it, `"5"` silently becomes `5` and `null` becomes `0`.
- Type everything: parameters, returns, properties (PHP 8+ union/intersection types, `readonly`).
- `??` and `?->`; `isset` for existence, `array_key_exists` when `null` is a legal value.
- Arrays are both lists and maps — be explicit: `list<T>` vs `array<string,T>` in docblocks/phpstan.
- `match` instead of `switch` (strict comparison, exhaustive-ish, expression).
- Enums instead of class constants for a closed set.
- PDO with prepared statements, always; never `mysql_*` or string-built SQL.
- `filter_var`/a validator at the boundary; never trust `$_GET`/`$_POST`.
- Dependency injection via the container, not `new` inside a class.
- `declare(strict_types=1)` plus phpstan level 8 is the cheapest defect filter available.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Loose comparison | `"abc" == 0` is true (PHP 7) | `===`, strict types |
| `null` from a missing array key | notice, or silent wrong value | `??`, `isset`, explicit check |
| SQL injection | string-built query | PDO prepared statements |
| XSS | unescaped output | `htmlspecialchars`/Blade `{{ }}`, never `{!! !!}` on user data |
| Mass assignment | unexpected fields set | `$fillable`/`$guarded`, validated DTOs |
| Missing CSRF token | 419 in Laravel | include the token; never disable the middleware |
| `include` with a user path | LFI | allow-list, never user input in a path |
| Unserialize of user data | RCE | `json_decode` + validation |
| Float money | rounding | integer paise or a money library |
| N+1 Eloquent queries | slow pages | `with()`, `withCount()` |
| `@` error suppression | hidden failure | handle the error |
| `count()` on non-countable (8.0+) | TypeError | `is_countable`, cast |
| Timezone in `php.ini` | wrong times | `date_default_timezone_set('UTC')`, store UTC |
| Session fixation | security | `session_regenerate_id(true)` on login |

### Debugging
Xdebug + a real debugger (VS Code/Rider/PhpStorm) with `xdebug.mode=debug,develop`; `xdebug.start_with_request=yes` for CLI. `var_dump`/`dd()` for quick looks; `error_log` for production. `php -i | grep xdebug` to confirm it is loaded. In Laravel: `storage/logs/laravel.log`, `php artisan tinker`, `php artisan route:list`. Read the *first* "in /path/file.php on line N" — the trace above is framework internals.

### Error decoder
`Allowed memory size exhausted` → a loop or a huge query; raise the limit only after finding the cause. `Class "X" not found` → `composer dump-autoload` or a namespace mismatch. `Call to a member function on null` → null receiver. `419 Page Expired` → CSRF. `Maximum execution time exceeded` → a slow query or an external call with no timeout. Full table: `../core/error-message-decoder.md`.

### Performance
OPcache on in production (`opcache.enable=1`, `validate_timestamps=0` with a deploy hook). Wins: kill N+1s, add indexes, cache with a real key and TTL (Redis), queue slow work, `chunk()` large queries, avoid loading whole tables into arrays, use `select` with named columns, compress and cache HTTP responses. `php-fpm` pool sizing matters more than micro-optimisations.

### Review checklist
1. `declare(strict_types=1)` everywhere; full type declarations.
2. All SQL through prepared statements; all output escaped.
3. All input validated at the boundary, never trusted from `$_GET`/`$_POST`/headers.
4. No `@` suppression; no `eval`; no `unserialize` on untrusted data.
5. Money as integer minor units; timezone set explicitly and UTC in the DB.
6. `phpstan` level 8 (or psalm) clean; PSR-12 formatted.
7. `composer audit` clean; lockfile committed.
8. Tests cover authorisation and the failure branch, not just the happy path.

---

<a id="44-powershell"></a>

## PowerShell

### Snapshot
Object-based shell on .NET, cmdlets pass objects (not text), pipelines are lazy, `$null` propagates quietly, comparison operators are word-based (`-eq`, `-match`). Two editions matter: Windows PowerShell 5.1 (built in) and PowerShell 7+ (cross-platform). Check `$PSVersionTable`.

### Layout and commands
```powershell
##Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
```
```powershell
Get-Help Get-ChildItem -Full
Get-Command *service*                 # discover cmdlets
Get-Member                            # inspect the real object shape
Invoke-ScriptAnalyzer -Path . -Recurse
Invoke-Pester -Path ./tests
Get-ChildItem -Recurse -Filter *.log | Select-String "ERROR"
Measure-Command { ./script.ps1 }
Set-PSDebug -Trace 1                  # trace
```

### Idioms that matter
- `Set-StrictMode -Version Latest` and `$ErrorActionPreference='Stop'` at the top of any script — without them, errors are printed and execution continues.
- Use approved verbs in function names (`Get-`, `Set-`, `New-`, `Remove-`) and `[CmdletBinding()]`.
- `-Filter` over `-Include` for speed; `Where-Object` for logic.
- `$null` on the left of a comparison: `if ($null -eq $x)` — with arrays on the left, `$x -eq $null` filters instead of comparing.
- Parameter types and `[ValidateSet]`/`[ValidatePattern]` on script parameters.
- `[string]::IsNullOrWhiteSpace($x)` for text checks.
- Splatting for long parameter lists: `$p = @{Path=...; Recurse=$true}; Get-ChildItem @p`.
- `try/catch/finally` for terminating errors; `-ErrorAction Stop` to promote a non-terminating error.
- `Join-Path` instead of string concatenation for paths.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Non-terminating error ignored | script "succeeds" with no output | `$ErrorActionPreference='Stop'` |
| `$null` comparison with an array | filters instead of compares | `$null -eq $x` |
| Unquoted path with spaces | wrong argument | quote, or use `-Path` |
| `+=` on an array in a loop | O(n²) | `List[object]`, or a pipeline |
| `Write-Host` in a function | output not capturable, no pipeline | `Write-Output`/`Write-Verbose` |
| `Get-ChildItem -Recurse` on a huge tree | very slow, memory | `-Filter`, `-Depth`, or `robocopy` |
| Execution policy block | "running scripts is disabled" | `-ExecutionPolicy Bypass` for the session (not machine-wide) |
| `$args`/`$input` misuse | wrong data reaches the function | named parameters |
| String interpolation with `$obj.Property` in a path | parses unexpectedly | `$($obj.Property)` |
| Encoding on output redirect | BOM/UTF-16 surprises | `Out-File -Encoding utf8` |
| `Remove-Item -Recurse -Force $path` unguarded | deletes the wrong tree | `-WhatIf` first, and validate the path |
| Case-insensitivity assumptions | works on Windows, breaks elsewhere | be explicit where it matters |

### Debugging
`Set-PSDebug -Trace 1` for line tracing; `Wait-Debugger`/`Debug-Runspace` for breakpoints; VS Code PowerShell extension for a real debugger. `$Error[0] | Format-List * -Force` for the full error record including the inner exception. `Get-Member` on the actual object beats guessing property names. `-WhatIf`/`-Confirm` on every destructive cmdlet before running it for real.

### Error decoder
`running scripts is disabled on this system` → execution policy. `The term 'x' is not recognized` → not on PATH, or a module not imported (`Import-Module`). `Cannot bind argument to parameter` → type or null mismatch. `Access is denied` → permissions or an open handle. Full table: `../core/error-message-decoder.md`.

### Review checklist
1. `Set-StrictMode` and `$ErrorActionPreference='Stop'` present.
2. `$null` on the left of every null comparison.
3. Destructive cmdlets validated and `-WhatIf` tested.
4. No `Write-Host` in reusable functions; use the output stream.
5. Typed, validated parameters.
6. `Invoke-ScriptAnalyzer` clean; Pester tests for the risky paths.
7. Paths built with `Join-Path`; encoding specified on file writes.
8. No secrets in the script or in command history (`Get-Credential`/a vault instead).

---

<a id="45-prolog"></a>

## Prolog

### Snapshot
Declarative logic programming: facts, rules, and a resolution engine with backtracking and unification. No assignment, no loops — you describe what is true. The hard part is termination: a logically correct program can loop forever depending on clause order.

### Commands
```bash
swipl -q -g main -t halt prog.pl
swipl prog.pl            # then: ?- goal.
swipl -g "trace, goal" -t halt prog.pl
```
```prolog
% a fact and a rule
parent(tom, bob).
grandparent(X, Z) :- parent(X, Y), parent(Y, Z).
```

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Left recursion | infinite loop | reorder goals, or use a table (`:- table`) |
| Singleton variable | a typo silently becomes a new variable | `-Wall`-style warnings; use `_` deliberately |
| Missing base case | non-termination | add the base case first |
| Cut (`!`) in the wrong place | wrong answers, lost solutions | justify every cut; prefer `->` for if-then-else |
| `is` vs `=` | arithmetic not evaluated | `is` for evaluation, `=` for unification |
| Unbound arithmetic | `instantiation_error` | ensure arguments are bound before `is` |
| `assert`/`retract` in a loop | slow, non-logical state | keep state in a data structure passed along |
| Negation as failure on unbound vars | surprising success | ensure the variable is bound before `\+` |

### Debugging
`trace`/`leash`, `gtrace` (graphical) to watch the search tree. `?- goal.` at the REPL to test each sub-goal separately. `?- findall(X, goal(X), L).` to see all solutions and detect a missing base case. `:- set_prolog_flag(toplevel_print_options, ...)` to see whole terms. A program that gives the right first answer but loops on backtracking is the classic signature of a missing base case.

### Review checklist
1. Every recursive rule has a base case and a decreasing argument.
2. Goal order puts the most binding goal first.
3. Cuts are few and commented.
4. `is` for arithmetic, `=` for unification.
5. No reliance on clause order for correctness.
6. Tests use `findall` to check all solutions, not just the first.

---

<a id="46-python"></a>

## Python

### Snapshot
Dynamic, strongly typed at runtime, garbage-collected, reference semantics for objects, immutable `str`/`bytes`/`tuple`/`frozenset`. Indentation-significant. CPython has a GIL: threads help I/O, not CPU. Type hints are optional but are the cheapest defect prevention available.

### Layout and commands
```
src/<pkg>/__init__.py      package
pyproject.toml             build + deps + tool config (preferred over setup.py)
tests/test_*.py            pytest
.venv/                     virtualenv — never install globally
```
```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"          # or: uv sync / poetry install
python -m pytest -x -q           # stop at first failure
python -m pytest -q --cov=src --cov-report=term-missing
ruff check . && ruff format .    # or black + flake8
mypy --strict src/               # or pyright
python -m pdb script.py          # or: python -m debugpy --listen 5678 script.py
python -X dev script.py          # development mode: extra warnings
python -m cProfile -s cumtime script.py
py-spy top --pid <pid>           # sampling profiler, no code change
```

### Idioms that matter
- `if x is None` for absence; `if not x` also catches `0`, `""`, `[]` — decide which you mean.
- One obvious loop: `for item in items`; `enumerate` for indices; `zip` for parallel iteration.
- `with` for every resource: files, locks, connections, sessions. It is the only reliable cleanup.
- `dataclass(frozen=True)` or `NamedTuple` for value objects; plain `dict` for ad-hoc records.
- EAFP for the expected-failure case (`try/except KeyError`), LBYL for the cheap check. Do not use exceptions for control flow in a loop.
- F-strings for formatting; `logging` (never `print`) in anything that runs unattended.
- Type hints on public functions, and a `TypeVar`/`Protocol` when a duck type is intentional.
- `pathlib.Path` over `os.path` string juggling.
- Comprehensions for a single transform; a real loop when there is a side effect or three nested levels.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Mutable default argument | list accumulates across calls | `def f(x=None): x = x or []` |
| Truthiness vs None | `0` or `""` treated as missing | explicit `is None` checks |
| Late-binding closure in a loop | every lambda uses the last value | bind with `lambda i=i:` or a factory |
| Shadowing a builtin | `list = [...]`, `id = 3` | rename |
| Bare `except:` | swallows `KeyboardInterrupt`, `SystemExit` | `except Exception as e:` and handle |
| `except Exception: pass` | silent wrong results | propagate with context |
| Shared mutable default in a class | all instances share state | set in `__init__` |
| `is` for value comparison | works for small ints, fails elsewhere | `==` |
| Integer division `//` on negatives | off by one from floor rounding | `int(a / b)` if truncation intended |
| Float money | 0.01 errors | `Decimal` or integer paise |
| Circular imports | ImportError at startup | local import, or restructure modules |
| `sys.path` hacks | works locally, fails installed | proper package layout + editable install |
| N+1 queries in ORM code | slow list endpoints | `select_related`/`joinedload`, batch |
| Blocking the event loop | all requests stall | `await`, `run_in_executor`, async clients |

### Debugging
```bash
python -m pdb -c continue script.py          # then: b file.py:42, p var, n, s, c, w
breakpoint()                                  # drop into pdb (3.7+)
python -m trace --trace script.py             # call trace
python -X faulthandler script.py              # dump traceback on a hang/crash
python -c "import x; print(x.__file__)"       # which copy is imported
PYTHONASYNCIODEBUG=1 python script.py         # slow coroutine warnings
tracemalloc / memray run script.py            # memory
```
Tells: the traceback's last frame is the symptom; the frame *below* your code is usually the culprit. `KeyError` from a `.format()` or `%` string is a formatting bug, not a dict bug. A hang with no output is usually a lock, a socket without a timeout, or an un-awaited coroutine.

### Error decoder
`ModuleNotFoundError` → wrong interpreter or venv: check `sys.executable`. `UnicodeDecodeError` → `open(..., encoding="utf-8")`. `RecursionError` → convert to a loop. `AttributeError: 'NoneType'` → a function returned None. `sqlite3 "database is locked"` → concurrent writer. Full table: `../core/error-message-decoder.md`.

### Performance
Profile before optimising (`py-spy`, `cProfile`). Common wins, in order: fix the N+1, cache a pure function, batch I/O, use a `set`/`dict` for membership, build strings with `"".join`, move CPU work to `multiprocessing` or a native library (numpy). Vectorise with numpy/pandas instead of Python loops over numbers. `__slots__` only when a profiler says the object overhead matters.

### Review checklist
1. Every `open`/`connect` inside a `with`.
2. No mutable default arguments; no class-level mutable state.
3. `is None`, not truthiness, for absence.
4. Every `except` either handles or re-raises with context.
5. Type hints on public functions; `mypy` clean on the touched module.
6. UTF-8 explicit on every file read/write.
7. No float arithmetic on money.
8. Tests assert values, and each would fail if the code were reverted.

---

<a id="47-r"></a>

## R

### Snapshot
Dynamically typed, vectorised, copy-on-modify semantics, 1-based indexing, `NA` is a first-class missing value distinct from `NULL`, factors are integers with labels (a classic trap), everything is a function call. The tidyverse and base R are two dialects; match the file you are in.

### Layout and commands
```
DESCRIPTION / NAMESPACE     package metadata
R/*.R                       functions
tests/testthat/             testthat
data-raw/                   data prep scripts
renv.lock                   dependency lockfile
```
```r
install.packages("pkg"); renv::restore()
devtools::load_all(); devtools::test(); devtools::check()
testthat::test_file("tests/testthat/test-x.R")
lintr::lint_dir("R"); styler::style_dir("R")
Rscript -e 'source("script.R")'
R -d gdb / debug(func) / traceback() / options(error = recover)
```

### Idioms that matter
- Vectorise; a `for` loop over a million rows is the wrong shape. `vapply`/`purrr::map_*` when you must iterate, with an explicit return type.
- `<-` for assignment; `=` only inside a call's arguments.
- `NA` handling: `is.na()`, `na.rm = TRUE`, `tidyr::drop_na()`. `NA == NA` is `NA`, so never compare with `==` for missingness.
- Factors: convert to character unless you actually need levels; `stringsAsFactors = FALSE` is the modern default but old code assumes otherwise.
- `seq_along(x)` not `1:length(x)` (which is `c(1,0)` for an empty vector).
- Data frames via `dplyr` verbs; base `df[df$x > 1, ]` for the drop question (`drop = FALSE` to keep a data frame).
- `library()` at the top; `pkg::fun()` inside a package.
- `set.seed()` for anything reproducible; never rely on the session's RNG state.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `1:length(x)` with empty x | iterates 1 and 0 | `seq_along(x)` |
| `NA` in a logical index | `NA` rows in the result | `which()`, `!is.na()` |
| Recycling a vector of the wrong length | wrong results, a warning you ignored | check lengths, `rep_len` explicitly |
| Partial matching (`df$colname` vs `df$col`) | silently the wrong column | exact names, `[[` |
| `sapply` returning a list | a matrix where a vector was expected | `vapply(x, f, numeric(1))` |
| Factor compared to a string | `NA`/empty result | `as.character()` first |
| `T`/`F` as variables | overwritten, everything breaks | `TRUE`/`FALSE` |
| Growing a vector in a loop | O(n²) | preallocate, or `lapply` + `unlist` |
| `attach()` | name collisions | `with()`, `dplyr::`, explicit references |
| `setwd()` in a script | breaks on another machine | `here::here()` |
| Float equality | false | `all.equal`/`dplyr::near` |
| `sample()` without seed | non-reproducible | `set.seed()` |

### Debugging
`traceback()` after an error; `options(error = recover)` to enter the failing frame; `browser()`/`debug(f)`/`debugonce(f)` for breakpoints; `rlang::last_error()` / `last_trace()` in the tidyverse. `str()` on every object before operating on it — most R bugs are a wrong shape. `class()`, `typeof()`, `dim()` are your first three calls. `print()` inside a pipe needs `{ . }` or `identity()`.

### Error decoder
`object of type 'closure' is not subsettable` → you used a function name as data (often `df` vs `df()`). `replacement has n rows, data has m` → a length mismatch in assignment. `undefined columns selected` → wrong column name. `non-numeric argument to binary operator` → a factor or character where a number was expected. `cannot open file` → wrong working directory. Full table: `../core/error-message-decoder.md`.

### Performance
`profvis` first. Wins: vectorise, use `data.table`/`dplyr` instead of base subsetting in loops, avoid `rbind` in a loop (preallocate or `do.call(rbind, list)`), index keys, `vroom`/`arrow` for large files, `Rcpp` only when profiling proves R is the bottleneck, and set `options(dplyr.summarise.inform = FALSE)` only for cosmetics.

### Review checklist
1. `seq_along` everywhere; no `1:length`.
2. `NA` handled explicitly; no `== NA`.
3. `vapply` over `sapply` where the return type is known.
4. Factors converted deliberately.
5. No `setwd`/`attach`; paths via `here`.
6. `set.seed` in anything that samples.
7. `testthat` tests for each function's edge cases (empty, all-NA, single row).
8. `renv.lock` committed; `devtools::check()` clean.

---

<a id="48-ruby"></a>

## Ruby

### Snapshot
Dynamic, everything is an object, blocks and mixins, GC'd, mutable strings by default (unlike Python), duck-typed. Rails dominates the ecosystem: conventions over configuration, which means a wrong file name is a runtime error, not a compile error.

### Layout and commands
```
Gemfile / Gemfile.lock
app/{models,controllers,views,jobs,services}   Rails
lib/                                            plain code
spec/ | test/                                   RSpec | Minitest
config/                                         environment, routes, database.yml
```
```bash
bundle install
bundle exec rspec
bundle exec rspec spec/models/user_spec.rb:42
bundle exec rubocop -a
bundle exec brakeman            # security scan (Rails)
bundle exec bundle-audit check --update
bin/rails console
bin/rails db:migrate
ruby -w script.rb               # warnings on
ruby -c file.rb                 # syntax check
gem install debug && rdbg script.rb
```

### Idioms that matter
- Everything returns a value; the last expression is the return. Prefer that over explicit `return`.
- Blocks: `each`, `map`, `select`, `reject`, `reduce`. `each_with_object` for building a structure.
- `!` methods mutate (`sort!`), non-`!` return a new object — respect the convention.
- Symbols for identifiers, strings for data.
- `nil` checks with `&.` (safe navigation) and `||=` for memoisation (careful with `false`).
- Bang methods (`save!`, `update!`) raise on failure; non-bang returns false — use the bang version unless you handle the false.
- Rails: fat models are also a smell — extract service objects/query objects when a method exceeds a screen.
- `frozen_string_literal: true` magic comment in every file.
- Keyword arguments for anything with more than two parameters.
- `Struct`/`Data` (3.2+) for value objects.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `NoMethodError` on `nil` | a chain where one link returned nil | `&.`, `dig`, or a real guard |
| Mass assignment / missing strong params | security hole, or `ForbiddenAttributesError` | `params.require(...).permit(...)` |
| N+1 queries | slow index pages | `includes`/`preload`/`eager_load`, `bullet` gem |
| Callback spaghetti | save triggers unexpected side effects | service objects, explicit calls |
| `find` vs `find_by` | `RecordNotFound` vs nil | choose deliberately, rescue at the boundary |
| String mutation of a frozen literal | `FrozenError` | `+` or `dup` |
| Timezone confusion | wrong times | `Time.zone.now`, store UTC, `config.time_zone` |
| Float money | rounding | integer paise or `BigDecimal` |
| Rescue `Exception` | swallows signals and exits | rescue `StandardError` |
| Empty `rescue` | silent failure | log and re-raise, or handle |
| Global/class variable state | test bleed | instance state, DI |
| `method_missing` without `respond_to_missing?` | confusing errors | implement both |
| Unscoped `update_all`/`delete_all` | mass data change | always scope, run in a transaction |
| Missing DB index on FK | slow joins | add the index in a migration |

### Debugging
`debug` gem (`binding.break` / `debugger`) for a real breakpoint; `rdbg -A` to attach to a running process. `binding.irb` for a quick console in context. `rails console` for data exploration. `ActiveRecord::Base.logger = Logger.new($stdout)` to see the SQL actually issued. Stack traces: read the first frame in `app/` — the frames above are usually gems. `raise x.inspect` is a legitimate debugging tool in Ruby.

### Error decoder
`NoMethodError: undefined method 'x' for nil` → nil receiver. `ActiveRecord::PendingMigrationError` → run migrations. `Bundler could not find compatible versions` → loosen a constraint. `FrozenError` → mutating a frozen string. `uninitialized constant X` → require/autoload path. Full table: `../core/error-message-decoder.md`.

### Performance
`rack-mini-profiler` + `bullet` in development; `stackprof` for CPU; `memory_profiler` for allocations. Wins: kill N+1s, add indexes, cache fragments (with a correct cache key), move work to a background job, paginate, `pluck` instead of loading full records, `find_each` for batches, avoid `count` on a big relation when an approximate count is acceptable.

### Review checklist
1. No `&.` chains hiding a design problem — the nil is handled where it is produced.
2. Strong params everywhere; no `params` reaching a model directly.
3. No N+1 in list endpoints (`includes` present and `bullet` clean).
4. `rescue` is specific, logged, and does not swallow.
5. Timezone-aware times; UTC in the database.
6. Migrations reversible, with indexes on foreign keys.
7. `rubocop` clean; `brakeman` and `bundle-audit` clean.
8. Tests cover validations, authorisation and the failure branch.

---

<a id="49-rust"></a>

## Rust

### Snapshot
Statically typed, no GC (deterministic drop), ownership + borrows instead of manual memory, `Result`/`Option` instead of exceptions, traits instead of inheritance, zero-cost abstractions. `unsafe` is a scoped escape hatch, not a mode. Edition and toolchain pinned by `rust-toolchain.toml` and `Cargo.toml`.

### Layout and commands
```
Cargo.toml / Cargo.lock
src/main.rs                binary crate entry
src/lib.rs                 library crate root
src/bin/<name>.rs          extra binaries
tests/<name>.rs            integration tests
benches/                   criterion benchmarks
```
```bash
cargo new --bin app && cd app
cargo build                       # debug
cargo build --release
cargo run -- args
cargo test                        # unit + integration + doc tests
cargo test -- --nocapture         # show println! output
cargo clippy --all-targets -- -D warnings
cargo fmt
cargo doc --open
cargo tree -d                     # duplicate dependency versions
cargo audit                       # known vulnerabilities (cargo-audit)
cargo +nightly miri test          # UB detection in unsafe code
RUSTFLAGS="-C overflow-checks=on" cargo test
rust-gdb ./target/debug/app       # or rust-lldb
cargo flamegraph --bin app        # needs perf + cargo-flamegraph
```

### Idioms that matter
- `?` to propagate, `.context("...")` (anyhow) or a typed error (thiserror) at boundaries. Never `unwrap()` on anything that can legitimately fail.
- Borrow, do not clone. Clone when the borrow checker is telling you the ownership model is wrong — then reconsider the design.
- `&str`/`&[T]` in parameters, `String`/`Vec<T>` in structs. `impl Trait` or generics for flexibility, `dyn Trait` for runtime polymorphism.
- `match` with exhaustive arms; `if let` / `let else` for one-arm cases.
- Iterators over index loops: `.iter().map().filter().collect()`, `.windows(2)`, `.chunks(n)`.
- `#[derive(Debug, Clone, PartialEq)]` on data types; `Debug` is not optional.
- `Vec::with_capacity` in hot loops; `&mut` instead of returning a new allocation.
- Threads: `std::thread` + `Arc<Mutex<_>>` for shared mutable, channels (`mpsc`, `crossbeam`) for message passing. Async: `tokio` with `tokio::spawn`, never block inside it (`spawn_blocking` for CPU/IO blocking).
- `#[must_use]`, newtypes over primitives (`struct UserId(u64)`) so a wrong argument fails to compile.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `unwrap()` on `Option`/`Result` | panic in production | `?`, `unwrap_or`, `ok_or`, explicit match |
| Index panic | `index out of bounds` | `.get(i)`, `.first()`, iterate |
| Slice on a non-char boundary | `byte index is not a char boundary` | use `char_indices`, `split_whitespace`, `chars()` |
| Integer overflow in release | silent wrap | `checked_*`, `saturating_*`, or `-C overflow-checks=on` |
| Holding a `MutexGuard` across `.await` | `future is not Send` | scope the guard before the await |
| Deadlock with two `Mutex` | hang | one lock order, or restructure to channels |
| `Rc` reference cycle | leak | `Weak` for the back edge |
| Blocking in async | whole runtime stalls | `spawn_blocking`, `tokio::fs`, `reqwest` async |
| Lifetime workaround via clone | silent cost | fix the ownership boundary |
| Ignoring `#[must_use]` results | missing error handling | `let _ =` only with a comment saying why |
| Unbounded channel | memory growth | bounded channel + backpressure |
| `unsafe` without a safety comment | UB risk | `// SAFETY:` on every block, and `miri` |

### Debugging
```bash
RUST_BACKTRACE=1 cargo run            # full backtrace on panic
RUST_BACKTRACE=full RUST_LOG=debug cargo run
cargo expand                          # macro-expanded source (cargo-expand)
dbg!(x);                              # prints file:line and the value
rust-gdb -ex run -ex bt ./target/debug/app
cargo test -- --test-threads=1        # serialise to find shared-state bugs
```
Compile errors: read the *first* error and the "help:" note — rustc's suggestions are usually right. `E0502` (borrow conflict) means two live borrows: shrink a scope. `E0382` (use after move) means you gave ownership away: borrow or clone deliberately. `E0277` (trait bound) — read the note naming the missing impl. Borrow-checker fights that need three workarounds usually mean the data model is wrong.

### Error decoder
`cannot borrow as mutable more than once` → two live `&mut`. `does not live long enough` → own the data. `the trait bound ... is not satisfied` → missing `derive` or impl. `linker 'cc' not found` → install a C toolchain. `failed to select a version` → `cargo tree -d`, then pin. Full table: `../core/error-message-decoder.md`.

### Performance
`--release` before measuring anything (debug is 10–50× slower). Profile with `perf`/`cargo flamegraph`. Wins in order: better algorithm, avoid allocation in hot loops (`with_capacity`, reuse buffers, `&str`), avoid `clone`, `#[inline]` rarely, `rayon` for data parallelism, `SmallVec`/`arrayvec` for small collections. `Box<dyn Trait>` in a hot loop is a virtual call per item. LTO (`[profile.release] lto = "thin"`) at the end, not the start.

### Review checklist
1. No `unwrap`/`expect` on user-influenced data; `expect` only with a message that proves it cannot fail.
2. Every `unsafe` block has a `// SAFETY:` justification and is covered by tests (ideally miri).
3. No lock held across `.await`; no blocking call inside an async task.
4. Errors are typed at the library boundary, contextual at the binary boundary.
5. No `clone()` used to silence the borrow checker without a comment.
6. `clippy -D warnings` clean; `cargo fmt` applied.
7. Integer arithmetic in the hot or financial path is checked or saturating.
8. Tests cover the `Err` arms, not only the happy path.

---

<a id="50-sas"></a>

## SAS

### Snapshot
Data step + PROC steps. Everything is a table (`DATA` step builds one, `PROC` steps analyse it), missing values are `.` for numerics and blank for characters, and the macro language generates code as text. Dominant in clinical trials, banking and government reporting.

### Commands
```sas
/* in a .sas program, run with SAS Studio, EG, or: */
sas program.sas -log program.log -print program.lst
```
```sas
data work.clean;
  set raw.sales;
  where amount > 0;
  if missing(region) then region = 'UNKNOWN';
run;
proc sql; select region, sum(amount) as total from work.clean group by region; quit;
```

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Missing values in arithmetic | a `.` propagates, the mean is wrong | `if missing(x) then ...`, `PROC MEANS` with `NMISS` |
| Character vs numeric comparison | `'10' < '9'` is true | convert explicitly (`input(x, best12.)`) |
| `MERGE` without `BY` sorted | wrong join, silent | sort both, or use `PROC SQL` join |
| Implicit retain in the data step | a value carries to the next row | explicit `RETAIN` and initialise |
| `PROC SQL` cartesian join | row explosion | check the join keys, use `EXPLAIN`-style review |
| Macro variable quoting | `%eval` vs `%sysevalf`, unresolved `&` | `%superq`, `%str` around special characters |
| Truncation on assign | `NOTE: Invalid numeric data` ignored | size `length` from the domain, read the log |
| Formats vs informats mixed | misread numbers/dates | `input()` with the informat, `put()` with the format |

### Debugging
The **log** is the debugger — read the `NOTE:` and `WARNING:` lines, especially "Invalid numeric data" and "character values have been converted to numeric". `options mprint mlogic symbolgen;` for macro debugging. `PROC PRINT`/`PROC CONTENTS` on the intermediate dataset after each step; a step whose row count is unexpected is the bug. `ods trace on;` to find the output object names.

### Review checklist
1. Log free of conversion and invalid-data notes.
2. Every `MERGE` has sorted inputs and matching `BY`.
3. Missing values handled explicitly, and the count reported.
4. Formats/informats correct for dates and numbers.
5. Macro code uses `%superq` for values that could contain special characters.
6. Row counts asserted between steps.

---

<a id="51-scala"></a>

## Scala

### Snapshot
Statically typed on the JVM, functional-first with OO support, immutability by default, pattern matching, implicits/givens for type classes, lazy evaluation. Scala 2 vs Scala 3 differ meaningfully (implicits vs `given`/`using`, `enum`, indentation syntax) — check the `scalaVersion` before writing code.

### Layout and commands
```
build.sbt                   build (sbt)
project/plugins.sbt
src/main/scala/...          code
src/test/scala/...          tests (ScalaTest / MUnit / Specs2)
```
```bash
sbt compile
sbt test
sbt "testOnly com.acme.MySpec"
sbt run
sbt scalafmtAll
sbt "scalafix All"
sbt dependencyTree
sbt dependencyCheck          # OWASP
```

### Idioms that matter
- `val` over `var`; immutable collections (`List`, `Vector`, `Map`) over mutable ones.
- `case class` for data; `sealed trait`/`enum` + exhaustive `match` for state.
- `Option` instead of null; `Either[Error, A]` for expected failures; `Try` at Java interop boundaries. Never `.get` on an `Option`.
- For-comprehensions for chained `flatMap`/`map` — readable, but each step is a closure; a hot loop may want a `while`.
- Pattern matching over `isInstanceOf`+cast.
- `Future` needs an implicit `ExecutionContext`; blocking inside it starves the pool. Prefer a dedicated blocking pool or a modern effect system if the project has one.
- Implicits/givens: keep them near the type, never global magic. In Scala 3, `given`/`using`.
- `lazy val` for expensive initialisation — but beware initialisation order and thread-safety expectations.
- Type classes for ad-hoc polymorphism; avoid inheritance hierarchies for behaviour.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `Option.get` / `head` on empty | `NoSuchElementException` | `getOrElse`, `fold`, `headOption`, pattern match |
| `null` from Java interop | NPE | wrap in `Option(javaCall())` |
| Non-exhaustive match | `MatchError` at runtime | sealed + compiler warning as error |
| Blocking in the default EC | thread starvation | `blocking { }` or a separate pool |
| `Future` failure swallowed | silent wrong result | `.recover`, log the failure |
| `var` shared across threads | race | immutable + `Atomic`/`Ref`/`synchronized` |
| Implicit resolution surprise | wrong instance chosen | explicit `using`, narrow the scope |
| `==` on `Array` | reference equality | `sameElements`, or use a `Vector`/`List` |
| Float money | rounding | `BigDecimal` |
| Lazy val deadlock | hang on first access | avoid cycles in lazy init |
| `map` over a huge collection | memory blowup | `iterator`/`view` for lazy chains |
| `toList` on a large result | OOM | stream or paginate |

### Debugging
`sbt -debug`, IDE debugger (IntelliJ/Metals) with breakpoints in lambdas. Stack traces are long because of the JVM + closures: read the first frame in your package. `MatchError: <value> (of class ...)` names the unmatched value — the fix is usually a missing case. For a hang, `jstack` and look for `Future`/`Await` frames. `Await.result(f, 5.seconds)` in a test is a legitimate way to find which future never completes.

### Error decoder
`NoSuchElementException: None.get` → an `Option` that was empty. `MatchError` → non-exhaustive match. `java.lang.NullPointerException` → usually Java interop. `Implicit not found` → a missing `given`/import. `sbt: not a valid command` → wrong sbt version for the build. Full table: `../core/error-message-decoder.md`.

### Performance
JVM warm-up applies; use JMH. Wins: avoid boxing (`@specialized` or primitive arrays), `Vector` for random access, `Array`/`ArrayBuffer` for hot numeric loops, `iterator` to avoid intermediate collections, `view` for chained lazy transforms, avoid `groupBy` on huge data (stream it), tune the JVM and the EC pool for the workload. Effect systems (Cats Effect, ZIO) add structure, not free speed.

### Review checklist
1. No `.get`, `head`, `reduce` on possibly-empty collections.
2. Sealed hierarchies matched exhaustively; compiler warnings as errors.
3. Futures have an `ExecutionContext` that is appropriate, and failures are handled.
4. Immutability by default; no shared `var` without synchronisation.
5. Money in `BigDecimal`; time in `java.time` with an explicit zone.
6. Implicits/givens are scoped and discoverable.
7. `scalafmt`/`scalafix` clean; `dependencyCheck` clean.
8. Tests cover the `Left`/`Failure` branches.

---

<a id="52-smalltalk"></a>

## Smalltalk

### Snapshot
Pure object-oriented: everything is an object, everything happens by sending messages. Live image-based development — the program and its state are the same thing, which makes debugging exceptional and version control awkward. Squeak, Pharo, VisualWorks.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `doesNotUnderstand:` | runtime error naming the message | check the selector spelling and the receiver's class |
| `nil` receiver | silently returns nil in some dialects, or an error | guard with `ifNil:`/`ifNotNil:` |
| Modifying a collection while iterating | skipped elements | `copy` before mutating |
| Class variable shared state | unexpected coupling | instance variables, or an explicit registry |
| Image-only changes | code lost when the image dies | commit to a Monticello/Iceberg repository |
| Block capturing `self` in a long-lived object | memory retention | weak references, or restructure |
| `=` vs `==` | identity instead of equality | `=` for value equality, `hash` consistent with it |

### Debugging
The debugger *is* the workflow: an error opens a debugger on the live stack, where you can inspect and even fix and resume. `Transcript showln:`, `Object>>halt`, `self haltIf:`, and the Finder for senders/implementors. "Browse senders" answers most "why is this called" questions in one click.

### Review checklist
1. Every override of `=` also overrides `hash`.
2. `nil` handled with `ifNil:`/`ifNotNil:` rather than relying on tolerance.
3. No mutation during iteration.
4. Code committed to a repository, not only living in the image.
5. Class variables justified; instance state preferred.

---

<a id="53-solidity"></a>

## Solidity

### Snapshot
Statically typed, contract-oriented, compiled to EVM bytecode. Everything is public and adversarial: any function is callable by anyone unless guarded, gas is money, and a bug is usually irreversible. Reentrancy, integer handling and access control are the whole game.

### Commands
```bash
forge build
forge test -vvv
forge test --match-test test_Withdraw --fork-url $RPC
forge coverage
forge fmt
slither .                       # static analysis
echidna-test . --contract X     # property-based fuzzing
cast call / cast send           # chain interaction
anvil                           # local chain
```

### The defects that lose money
| Defect | Mechanism | Fix |
|---|---|---|
| **Reentrancy** | external call before state update; the callee re-enters | checks-effects-interactions, `nonReentrant`, update state first |
| Missing access control | any address calls an admin function | `onlyOwner`/role modifiers on every privileged function |
| Integer issues | pre-0.8 wrap; 0.8+ reverts on overflow | solidity ≥0.8, or SafeMath; watch `unchecked` blocks |
| Precision loss in division | integer maths | multiply before dividing; scale with fixed-point |
| `tx.origin` for auth | phishing via a proxy contract | `msg.sender` |
| Unchecked external call | call fails silently | check the return / use a safe transfer helper |
| Delegatecall to untrusted code | full storage takeover | allow-list targets, never user-supplied |
| Front-running | transaction ordering | commit-reveal, slippage limits, private mempool |
| Oracle manipulation | spot price from a manipulable pool | TWAP, multiple sources, sanity bounds |
| Unbounded loop | gas limit DoS | paginate, cap the array length |
| `selfdestruct`/`delegatecall` assumptions | behaviour changed across forks | avoid, or verify against the target EVM version |
| Upgrade storage collision | corrupted state | storage gaps, append-only layouts, OpenZeppelin upgrades |
| Randomness from block data | predictable | commit-reveal or an oracle (Chainlink VRF) |
| Missing slippage/deadline | value extracted by MEV | `minOut`, `deadline` parameters |

### Idioms that matter
- Checks-effects-interactions, in that order, always.
- `immutable`/`constant` for values fixed at deploy/compile time (cheaper gas, clearer intent).
- Custom errors (`error NotOwner();`) over string reverts (cheaper, typed).
- `external` over `public` when the function is not called internally; `calldata` over `memory` for read-only args.
- Events for every state change that off-chain code needs.
- OpenZeppelin for standard pieces (ERC20/721, `Ownable`, `ReentrancyGuard`, `SafeERC20`) instead of hand-rolling.
- Interfaces for external contracts; never call an address with a raw low-level call unless you must.
- Test with Foundry: unit tests, fuzz tests (`function testFuzz_...`), fork tests against mainnet state, and invariant tests for the economic properties.

### Debugging
`forge test -vvvv` prints the full call trace with gas — the fastest tool available. `console2.log` from `forge-std` for values inside a test. `cast run <txhash>` replays a real transaction with a trace. Slither for the classes a human misses; Echidna for invariants. A revert with no reason is usually a require in a library — trace it.

### Review checklist
1. State updated before every external call; `nonReentrant` where it applies.
2. Every privileged function has an explicit access check.
3. Arithmetic: multiply before divide, no `unchecked` without a proof.
4. External calls checked; `SafeERC20` for tokens.
5. No `tx.origin`, no user-supplied `delegatecall` target.
6. Loops bounded; storage writes minimised.
7. Fuzz and invariant tests for the economic properties; a fork test for integration.
8. Slither clean, or every finding explained in a comment.

---

<a id="54-sql"></a>

## SQL

### Snapshot
Declarative, set-based, dialect-dependent. The big three dialects (PostgreSQL, MySQL/MariaDB, SQL Server, plus SQLite and BigQuery/Snowflake) differ in dates, string functions, `NULL` handling, window functions and `RETURNING`/`OUTPUT`. Always know which engine you are writing for — a query that works in Postgres may not run in MySQL.

### Reading a query, in order
1. `FROM` / `JOIN` — what rows exist before anything else?
2. `WHERE` — filtered per row, before grouping.
3. `GROUP BY` / aggregates — one row per group.
4. `HAVING` — filtered after grouping.
5. Window functions — computed over the grouped result.
6. `SELECT` — projections and aliases.
7. `ORDER BY` / `LIMIT` — final ordering and cut.
8. `DISTINCT` — applied to the whole select list, last.

Logical order is not the written order, and that is the source of most "why is my alias not visible in WHERE" confusion.

### The defects that make reports wrong

| Defect | Mechanism | Symptom | Fix |
|---|---|---|---|
| **Join fan-out** | one-to-many join multiplies rows before `SUM` | totals too high, counts inflated | aggregate in a subquery first, or `COUNT(DISTINCT)` |
| `NULL` in `NOT IN` | `x NOT IN (1, NULL)` is never true | missing rows | `NOT EXISTS`, or filter nulls |
| `NULL` comparison | `col = NULL` is unknown | empty result | `IS NULL` / `IS NOT NULL` |
| `COUNT(*)` vs `COUNT(col)` | the latter skips nulls | two different numbers | pick deliberately |
| `AVG` of averages | averaging pre-averaged groups | wrong mean | sum/sum over raw rows |
| Integer division | `5/2 = 2` (Postgres int/int) | truncated rates | `::numeric`, `* 1.0` |
| Implicit string→date cast | dialect-specific, index-unfriendly | wrong rows, slow | explicit `CAST`/`TO_DATE` |
| Timezone-less timestamps | stored naive, compared to `now()` | off by hours | `timestamptz` + explicit zone |
| `BETWEEN` on timestamps | excludes the last day's events | under-count | `>= start AND < end` |
| `LIMIT` without `ORDER BY` | arbitrary rows | different result each run | always order |
| Duplicate from `LEFT JOIN` + filter in `WHERE` | turns the outer join into an inner one | rows disappear | filter in the `ON` clause |
| `GROUP BY` missing a selected column | dialect-dependent (MySQL allows it) | arbitrary value chosen | group by everything non-aggregated |
| Float money | rounding | cents off | `numeric`/`decimal` |
| `SELECT *` in production | breaks on schema change, drags columns | slow, brittle | name the columns |
| `DELETE`/`UPDATE` without `WHERE` | catastrophic | data loss | `BEGIN` + `SELECT` first, always |
| Locking reads in a loop | deadlock | transaction aborts | consistent order, short transactions |

### Query patterns worth knowing
- **Filter before aggregate**: `WITH filtered AS (SELECT ... WHERE ...) SELECT ...` — and remember CTEs are not always materialised.
- **Window instead of self-join**: `ROW_NUMBER() OVER (PARTITION BY k ORDER BY ts DESC)` for "latest per group"; `SUM() OVER (ORDER BY ts)` for running totals.
- **`EXISTS` over `IN`** for a correlated check on a large subquery.
- **`LEFT JOIN ... ON`** with the filter in `ON`, never in `WHERE`, when you want to keep unmatched rows.
- **Upsert**: `INSERT ... ON CONFLICT (k) DO UPDATE SET ...` (Postgres/SQLite), `ON DUPLICATE KEY UPDATE` (MySQL), `MERGE` (SQL Server).
- **Pagination**: keyset (`WHERE (ts, id) < (:last_ts, :last_id) ORDER BY ts DESC, id DESC LIMIT n`) beats `OFFSET` at scale.

### Debugging a slow or wrong query
```sql
EXPLAIN (ANALYZE, BUFFERS) SELECT ...;      -- Postgres: actual rows vs estimated
EXPLAIN SELECT ...;                          -- MySQL; EXPLAIN ANALYZE on 8.0.18+
SHOW PLAN;                                   -- SQL Server equivalent via SSMS
```
- Estimated rows wildly different from actual → stale statistics (`ANALYZE`) or a bad predicate.
- `Seq Scan` on a large table with a selective filter → missing index.
- Nested loop with a huge row count → join order or a missing index on the join key.
- Sort spilling to disk → index the `ORDER BY`, or reduce the row count first.
- A query that is right in isolation but wrong in the app → parameter types, or an implicit cast that changes comparison semantics.

Check the data, not just the query: run the intermediate steps (`SELECT count(*)` per join) and compare against the expected cardinality. The first step whose count is wrong is the bug.

### Schema and migration discipline
- Every table has a primary key. Every foreign key has an index.
- `NOT NULL` with a deliberate default, or a nullable column that means something specific.
- Constraints in the database (unique, check, FK), not only in application code — they are the last line of defence against races.
- Migrations are forward-only, reviewed, and reversible (or explicitly marked irreversible with a backup plan).
- Adding a column with a default on a huge table can rewrite the table (older MySQL) or take a lock — check the dialect.
- Money as `numeric(12,2)` or integer minor units; never `float`/`double`.
- Timestamps as `timestamptz` (or UTC `timestamp` with a documented convention).
- Text as `varchar(n)` with a real limit, or `text` with an application limit — decide and be consistent.

### Review checklist
1. Does every join have a defined cardinality? Would a one-to-many multiply the aggregate?
2. Are `NULL`s handled explicitly (`IS NULL`, `COALESCE`, `NOT EXISTS`)?
3. Are date ranges half-open (`>=` / `<`) and timezone-explicit?
4. Is money `numeric`/integer, never float?
5. Is there an `ORDER BY` wherever `LIMIT` appears?
6. Does the `WHERE` clause match an index? Check with `EXPLAIN`.
7. Are writes inside a transaction, with the `WHERE` verified by a preceding `SELECT`?
8. Are identifiers parameterised in the application (no string-built SQL)?

---

<a id="55-swift"></a>

## Swift

### Snapshot
Statically typed, compiled, ARC memory management (no GC), value types (`struct`, `enum`) by default and reference types (`class`) when identity matters, optionals in the type system, protocol-oriented. Errors are `throws` + `do/catch`, not exceptions in the Java sense.

### Layout and commands
```
Package.swift               SwiftPM manifest (server/CLI)
*.xcodeproj | *.xcworkspace  Xcode project (apps)
Sources/ Tests/             SwiftPM layout
```
```bash
swift build && swift test
swift run
swift package resolve
xcodebuild -scheme App -destination 'platform=iOS Simulator,name=iPhone 15' test
swift-format -i -r Sources
swiftlint
swift test --sanitize=address
```

### Idioms that matter
- `let` over `var`; `struct` over `class` unless you need identity or shared mutation.
- Optionals: `if let`, `guard let ... else { return }`, `??`. Never force-unwrap (`!`) outside a test or a provably-safe initialiser.
- `guard` for early exit — it keeps the happy path unindented.
- Protocol + extension for shared behaviour; composition over inheritance.
- `enum` with associated values for state; exhaustive `switch` (the compiler enforces it).
- `async`/`await` + `actor` for concurrency safety; `Task`, `TaskGroup`, `MainActor` for UI.
- Value semantics mean copying a struct is cheap (copy-on-write for collections) and safe — use it.
- Error handling: `throws` for recoverable, `fatalError`/`precondition` for programmer error only.
- `Codable` for JSON, with explicit `CodingKeys` when names differ.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Force unwrap `!` | crash on nil | `guard let`, `??`, or a default |
| Implicitly unwrapped optional | crash later, far from the cause | make it a real optional |
| Retain cycle (closure capturing `self`) | memory never freed | `[weak self]` in escaping closures |
| Delegate not `weak` | retain cycle | `weak var delegate` + `AnyObject` protocol |
| Mutating a struct in a `let` | compile error, or a copy that changes nothing | `var`, or mutate in place |
| Array index out of range | crash | `indices`, `first`, `safe:` subscript |
| `String` index by `Int` | compile error (Swift strings are not random-access) | `index(_:offsetBy:)`, or work on `Array(s)`) |
| `MainActor` violation | UI update off the main thread | `@MainActor`, `await MainActor.run` |
| Task not cancelled | work continues after the view is gone | store the task, cancel on disappear |
| Date formatting without locale | wrong format in another locale | `Locale(identifier:)`, `ISO8601DateFormatter` |
| Floating money | rounding | `Decimal` |
| Force-cast `as!` | crash | `as?` + handle nil |

### Debugging
Xcode debugger (LLDB): `po object`, `p expression`, `bt`, breakpoints with conditions, "break on Swift error" for thrown errors. Memory graph for retain cycles (the purple exclamation). Instruments: Time Profiler, Allocations, Leaks, and the Swift Concurrency template for hangs. `swift test` output gives the failing assertion with file:line. A crash on a background thread with a UI symptom is a MainActor violation.

### Error decoder
`Unexpectedly found nil while unwrapping an Optional` → the `!`. `Fatal error: Index out of range` → a bad subscript. `EXC_BAD_ACCESS` → usually a deallocated object or a force-unwrap. `Type 'X' does not conform to protocol 'Y'` → a missing requirement; read the fix-it. Full table: `../core/error-message-decoder.md`.

### Performance
Instruments Time Profiler first. Wins: avoid repeated `Array(string)` conversions, use `reserveCapacity`, prefer `struct` and value semantics for hot data, avoid bridging to Objective-C in hot loops (`NSArray`/`NSDictionary`), reduce view body recomputation in SwiftUI (stable identity, `Equatable` views), lazy loading, image downsampling, `@inlinable` where measured.

### Review checklist
1. No force unwraps or force casts in production code.
2. Every escaping closure that captures `self` uses `[weak self]`.
3. Delegates are `weak`; protocols are `AnyObject`-constrained where needed.
4. UI work is `@MainActor`; tasks are cancellable.
5. `struct` used unless identity is required.
6. Money as `Decimal`; dates formatted with an explicit locale and timezone.
7. `swiftlint`/`swift-format` clean; tests cover the failure paths.
8. No `fatalError` on input the user can influence.

---

<a id="56-tcl-awk-sed"></a>

## Tcl / AWK / sed

Three small text-processing languages that still run a lot of the world's plumbing. Grouped because their defects are the same shape: unquoted text, silently wrong field splitting, and a missing error check.

### Tcl
```tcl
puts "hello $name"          ;# variables interpolate in double quotes
set x [expr {$a + $b}]      ;# braces prevent a second substitution — always use them
if {[string equal $a $b]} { ... }
proc f {a b} { return [expr {$a*$b}] }
```
| Defect | Shows as | Fix |
|---|---|---|
| Missing braces in `expr`/`if` | a value is substituted twice; injection | `expr {$a + $b}` always |
| Unquoted `$var` with spaces | wrong argument count | quote it |
| `list` built by string concatenation | broken on spaces/braces | `lappend`, `list`, `lindex` |
| `exec` with user input | command injection | pass a list, never a string |
| Missing `catch` | script aborts | `if {[catch {cmd} err]} { ... }` |
| `puts` to the wrong channel | output lost | `puts stderr` explicitly |

Debug: `puts stderr` with a tag, `-verbose` on `catch`, `tclsh` interactively, `info level`/`info frame` for the call context.

### AWK
```awk
awk -F, 'NR>1 { sum[$1] += $3 } END { for (k in sum) print k, sum[k] }' data.csv
```
| Defect | Shows as | Fix |
|---|---|---|
| Wrong `FS` | every field is `$0` | set `-F` or `BEGIN{FS=...}` |
| CSV with quoted commas | fields split wrongly | use a real CSV parser (`python -c`), not awk |
| `$0` vs `$1` | whole line printed | be explicit |
| Uninitialised variable | treated as 0/"" silently | `BEGIN { }` initialise |
| String vs number comparison | `"10" < "9"` is true | force numeric with `+0` |
| Locale decimal separator | `1,5` parses as 1 | `LC_ALL=C` |
| `for (k in arr)` order | nondeterministic | pipe through `sort` |
| Missing `END` for a summary | no output | add it |
| Huge file into memory | OOM | stream; do not build giant arrays |

Debug: `awk '{ print NF, $0 }'` to see field counts, `--dump-variables` (gawk), and test on three lines before running on a million.

### sed
| Defect | Shows as | Fix |
|---|---|---|
| In-place edit without a backup | data loss | `sed -i.bak` first, then remove |
| Greedy regex surprises | wrong span replaced | anchor with `^`/`$`, be specific |
| Basic vs extended regex | `+`/`?` not special | `sed -E` |
| Special characters in the pattern | broken command | choose a different delimiter (`s|a|b|`) |
| Escaping the replacement `&` | the match is re-inserted | `\&` |
| Line endings (CRLF) | pattern does not match | `tr -d '\r'` or `sed 's/\r$//'` |
| Binary file edited as text | corruption | never; use the right tool |
| Non-idempotent script | running twice changes the file again | check with `grep -c` before/after |

Debug: `sed -n '1,10p'` to preview, always run without `-i` first and diff (`sed ... file | diff - file`), and prefer `python -c` once the logic has branches.

### Shared review checklist
1. Every value quoted; every regex anchored and tested on real data.
2. No `exec`/`system` with concatenated user input.
3. Encoding and locale explicit (`LC_ALL=C` for parsing, UTF-8 for output).
4. Preview before an in-place edit; keep a backup.
5. Idempotent: running it twice produces the same file.
6. The right tool: awk for fields, sed for substitutions, Python the moment there is CSV quoting, JSON or logic.
7. Exit codes checked in a pipeline; `set -o pipefail` in the surrounding shell.
8. Tested on a 3-line sample and on the real file's edge cases (empty lines, last line without a newline).

---

<a id="57-vala"></a>

## Vala

### Snapshot
C#-like syntax compiled to C, with GObject/GLib as the runtime: signals, properties, reference counting, `async` with a main loop. Used for GNOME applications. The generated C is what actually runs, which is where the surprises live.

### Commands
```bash
valac --pkg gtk4 main.vala -o app
meson setup build && ninja -C build && meson test -C build
valac -C main.vala            # inspect the generated C — the fastest way to understand a bug
gdb ./app
```

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Reference cycle on a signal handler | object never freed | disconnect in `dispose`, or use a weak reference |
| `async` without a main loop | the callback never runs | run `MainLoop` (or `Gtk.Application`) |
| Blocking call in an `async` method | UI freeze | do the work in a thread, then return |
| Ownership mismatch (`owned`/`unowned`) | double free or leak | declare ownership explicitly; `unowned` for borrowed refs |
| Missing `try/catch` around a throwing call | process abort | handle the `Error` |
| Signal connected twice | handler runs twice | connect once, in `construct` |
| C-side pointer misuse | segfault in generated code | read the generated C and check the ref count |
| GTK object used after destroy | crash | null-check and use `GLib.Object` lifetime hooks |

### Debugging
`valac -C` then read the C: most Vala bugs are visible as a missing `g_object_unref` or a wrong ownership annotation. `G_DEBUG=fatal-warnings` turns GLib warnings into aborts at the first sign of trouble. `gdb` works on the binary; `G_DEBUG=gc-friendly G_SLICE=always-malloc valgrind ./app` finds the leaks. `GLib.Log` with a domain for structured output.

### Review checklist
1. Signal handlers disconnected; no cycles through closures.
2. Every `async` method reachable from a running main loop.
3. `owned`/`unowned` annotations deliberate.
4. Every throwing call handled.
5. No blocking work on the main loop.
6. Build with `G_DEBUG=fatal-warnings` clean.

---

<a id="58-vbnet"></a>

## VB.NET

### Snapshot
Statically typed .NET language with verbose syntax, `Option Strict`/`Option Explicit` controlling how much safety you get, `On Error` legacy versus `Try/Catch` modern, arrays are 0-based but `LBound`/`UBound` habits linger. Almost always legacy business code on .NET Framework or a ported .NET app.

### Commands
```bash
dotnet build -warnaserror
dotnet test
dotnet format
vbc /optionstrict+ /optionexplicit+ /warnaserror+ File.vb
```

### The three project settings that prevent most bugs
```vb
Option Strict On        ' no implicit narrowing conversions
Option Explicit On      ' no undeclared variables
Option Compare Binary   ' not Text (case-insensitive string compare)
```
Put them in the `.vbproj` (`<OptionStrict>On</OptionStrict>`) so they apply to every file.

### Top defects
| Defect | Shows as | Fix |
|---|---|---|
| `Option Strict Off` implicit conversion | silent data loss (`Double` → `Integer`) | turn it on |
| `Option Compare Text` | `"a" = "A"` is True | `Option Compare Binary`, explicit `StringComparer` |
| `On Error Resume Next` | errors silently skipped | `Try/Catch` with logging |
| `Nothing` vs `DBNull` | `NullReferenceException` / wrong comparisons | `IsNothing`, `IsDBNull` |
| `=` vs `Is` for objects | reference comparison surprise | `Is` for objects, `Equals` for values |
| `And`/`Or` vs `AndAlso`/`OrElse` | both sides always evaluated (null deref) | `AndAlso`/`OrElse` |
| 1-based `Mid`/`InStr` vs 0-based `Substring` | off-by-one | use the .NET string methods consistently |
| Late binding (`Object` variables) | runtime `MissingMemberException` | type the variables |
| `Exit Sub` inside a `Try` with a `Finally` | surprising control flow | restructure |
| Unclosed `SqlConnection` | pool exhaustion | `Using` blocks |
| `Date.Now` | timezone bugs | `DateTimeOffset.UtcNow` |
| `Double` for money | rounding | `Decimal` |

### Debugging
Visual Studio debugger with Edit-and-Continue; `Debug.WriteLine` for output. `Try/Catch` with `ex.ToString()` for the full stack including inner exceptions. `Option Strict On` first — most "impossible" VB bugs are implicit conversions or late binding. Watch window on the actual runtime types, not the declared ones.

### Error decoder
`NullReferenceException` → a `Nothing` deref. `InvalidCastException` with `Option Strict Off` → an implicit conversion that was not valid. `MissingMemberException` → late binding to a wrong member. `System.DBNull cannot be cast` → reading a null column without `IsDBNull`. Full table: `../core/error-message-decoder.md`.

### Performance
`dotnet-trace`/`dotnet-counters`. Wins: `StringBuilder` over `&` concatenation in loops, `List(Of T)` over `ArrayList`, `Using` for connections, avoid late binding in hot paths, `AsNoTracking` in EF queries, and `Option Strict On` (it also enables better codegen).

### Review checklist
1. `Option Strict On`, `Option Explicit On`, `Option Compare Binary` in the project file.
2. `Try/Catch` with logging; no `On Error Resume Next`.
3. `AndAlso`/`OrElse` everywhere; `And`/`Or` only for bitwise.
4. `Using` for every `IDisposable`.
5. `Decimal` for money; `DateTimeOffset` for time.
6. Typed variables, no late binding in new code.
7. String indexing consistent (no mixing `Mid` and `Substring`).
8. Build with `-warnaserror` clean.

---

<a id="59-verilog-vhdl"></a>

## Verilog / VHDL

### Snapshot
Hardware description languages: you are describing circuits, not writing a program. Everything happens in parallel unless you explicitly sequence it; a `for` loop unrolls at elaboration time. Two dialects per language: Verilog/SystemVerilog and VHDL-93/2008. Simulation is your only realistic debugging tool.

### Commands
```bash
## Verilog / SystemVerilog (Icarus, Verilator, commercial sims)
iverilog -g2012 -o sim tb.v design.v && vvp sim
verilator --lint-only -Wall design.v
verilator --binary --timing tb.sv -o simobj
## VHDL (GHDL)
ghdl -a --std=08 design.vhd tb.vhd && ghdl -e tb && ghdl -r tb --vcd=wave.vcd
## synthesis
yosys -p "read_verilog design.v; synth; stat"
```

### The defects that matter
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

### Debugging
Waveforms are the debugger: dump VCD/FSDB (`$dumpfile`/`$dumpvars`, or `--vcd`) and look at the signal at the failing cycle. `$display`/`report` with `$time` for event ordering. `$assert`/SVA assertions catch protocol violations as they happen. Verilator's `--lint-only -Wall` and GHDL's `-Wbinding`-style checks catch most width and latch issues statically. Bisect by disabling blocks until the symptom disappears.

### Error decoder
`Latch inferred for signal` → an incomplete combinational assignment. `X` in simulation → uninitialised register or multiple drivers. `Port width mismatch` → an explicit width bug. `Signal 'x' has multiple drivers` → two assignments. `Simulation timeout` → a clock not toggling or a deadlock in a handshake. Full table: `../core/error-message-decoder.md`.

### Review checklist
1. No inferred latches: every combinational path assigns every output.
2. `<=` in clocked blocks, `=` in combinational blocks; never mixed.
3. One driver per signal.
4. All widths explicit; lint (`verilator --lint-only -Wall`) clean.
5. Reset strategy documented and consistent; CDC crossings synchronised.
6. Testbench has a clock, a reset, timeouts, and self-checking assertions.
7. Simulation and synthesis both run, and the resource report is reviewed.
8. `initial` blocks only in testbenches.

---

<a id="60-zig"></a>

## Zig

### Snapshot
Systems language: manual memory with explicit allocators, no hidden control flow, no exceptions (error unions), comptime instead of macros/templates, C ABI interop as a first-class feature. `zig build` replaces make/CMake. Deliberately small: what you read is what runs.

### Commands
```bash
zig build
zig build test
zig build run -- args
zig build-exe main.zig -O ReleaseSafe
zig fmt .
zig test src/main.zig
zig build -Doptimize=Debug
zig cc file.c -o out          # a drop-in C compiler
```

### Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Forgetting `defer` for a resource | leak | `defer allocator.free(x);` immediately after acquiring |
| Ignoring an error union | compile error (`error is ignored`) | `try`, `catch`, or `if (x) |v| ... else |e| ...` |
| Use after free | UB, often silent in ReleaseFast | Debug/ReleaseSafe builds in tests |
| Slicing past the end | panic in safe modes, UB in fast | `std.math` bounds helpers, tests in safe mode |
| Allocator mismatch (free with another allocator) | corruption | pass the same allocator through |
| Integer overflow | panic in safe modes, wrap in fast | `+%` for explicit wrapping, or widen the type |
| Unreachable hit | panic | `unreachable` is a promise; only use when proven |
| Comptime recursion blowup | compile error/hang | bound the comptime work |
| C string vs Zig slice confusion | garbage or overrun | `std.mem.span`, `[:0]const u8` explicitly |
| `@ptrCast` without alignment | UB | `@alignCast` and check the type |

### Debugging
`zig build test` in `Debug`/`ReleaseSafe` — safe modes catch most memory and overflow errors with a stack trace and a panic message naming the file and line. `gdb`/`lldb` work on the binary; build with `-Doptimize=Debug` for symbols. `std.debug.print` for instrumentation (goes to stderr). A crash with a clear panic message is the normal debugging experience; a silent wrong value means you are in `ReleaseFast` and should reproduce in `ReleaseSafe`.

### Error decoder
`error: expected type 'X', found 'Y'` → a type mismatch; the note names the coercion that failed. `error is ignored` → an error union was discarded. `panic: integer overflow` → overflow in a safe build. `panic: attempt to use null value` → an optional unwrapped unsafely. `unable to resolve comptime value` → a comptime expression depends on runtime data. Full table: `../core/error-message-decoder.md`.

### Performance
ReleaseFast/ReleaseSmall for the benchmark, ReleaseSafe for correctness. Wins: arena allocators for batch work, avoid per-item allocation, `std.MultiArrayList`/`ArrayListUnmanaged` for tight control, `@Vector` for SIMD, `inline` deliberately, and check `@sizeOf` on hot structs for cache layout.

### Review checklist
1. Every allocation has a matching `defer free` with the same allocator.
2. Every error union handled (`try`/`catch`), never discarded.
3. Tests run in `ReleaseSafe` as well as `Debug`.
4. No `unreachable` without a proof in a comment.
5. Slices bounds-checked at the boundary; no unchecked indexing of external data.
6. Explicit wrapping operators where overflow is intended.
7. `zig fmt` clean; build.zig has a `test` step.
8. C interop strings converted explicitly (`std.mem.span`).
