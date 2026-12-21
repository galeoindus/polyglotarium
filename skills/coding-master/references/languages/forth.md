# Forth

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Concatenative and stack-based; untyped — everything is a cell, and the stack-effect comment is the only type signature |
| Runtime or VM | No managed runtime: an outer interpreter that compiles colon definitions into threaded code, run by an inner interpreter (gforth uses dynamic superinstructions) |
| Package and build tool | None. Files are loaded in order with `include`/`require`; a turnkey build is `gforthmi` over an image (`*.fi`) |
| Test runner | The Forth-2012 harness `ttester.fs`: `T{ ... -> ... }T`, loaded and read as a report |
| Linter | None. `see`, `.s` and `words` are the substitute |
| Formatter | None. The convention is one definition per block, 3-4 space indent, stack comment on every `:` |
| Debugger | gforth `~~` (source line plus stack), `~~bt`, `dbg`/`BREAK:` singlestep on `gforth-itc`, `gdb` on a native build |
| Profiler | None built in: instrument with a counter variable, or use `perf` on a native build |

## Snapshot

Forth has no types and no syntax to speak of: source is a sequence of whitespace-separated words, numbers are pushed on the data stack, and a `:` definition compiles new words into the dictionary. Everything is a cell — an integer the width of a pointer — so a float, an address, a flag and a character index are indistinguishable, and only the stack-effect comment records the intent. There are two stacks, and they are not interchangeable: the data stack the words consume, and the return stack, which holds return addresses and may be borrowed for temporaries only inside one definition. Memory is a flat, unprotected address space with `here`, `allot` and `,`; there is no garbage collector and no heap in the standard, and nothing checks a bounds or a pointer. Concurrency is absent from the standard: cooperative round-robin multitasking is a convention layered on top (`pause`), or an RTOS underneath. It is built by loading source into a running system and optionally saving the whole dictionary as an image, and it is used today for firmware and boot loaders (Open Firmware), instrument and satellite control, retro and hobby hardware, and as a small embedded extension language inside larger applications.

## Project structure

```
app.fs                  entry file: every word defined in load order, top to bottom
lib/stack.fs            reusable word sets, each self-contained and loadable alone
lib/hw.fs               target constants: cell size, memory map, register addresses
tests/ttester.fs        the Forth-2012 test harness, vendored
tests/core-test.fs      T{ ... -> ... }T cases
Makefile                gforth, gforthmi and cross-compile targets
```

Forth has no declarations, so a word must be defined before the first line that uses it — beginners put `variable` and `constant` definitions at the bottom of the file, next to their use, and get `Undefined word`.

The second mistake is a bare `include foo.fs` with a path that only resolves from one working directory (use `require`, which also refuses to load twice, and set the search path). The third is mixing host code and target code in one file in a cross-compiled build, where `cells` and addresses mean different things at different times.

## Toolchain

```bash
# create: no scaffolding. A new project is a directory and a .fs file.
gforth                                    # start the system, then: include app.fs

# the development loop is the prompt, not a build
#   require lib/stack.fs
#   include app.fs
#   .s
#   see myword

# dependencies: no package manager; `require` searches the Forth path
gforth --path=./lib:./vendor app.fs       # add directories to the search path
# in source:  require lib/stack.fs        (loads once, unlike include)

# build and run
gforth app.fs -e bye                      # load, run, exit with the program's status
gforth -e '10 10 * . cr bye'              # one-liner
gforth-fast app.fs -e bye                 # optimised engine, vaguer errors
gforth --no-rc app.fs -e bye              # ignore ~/.config/gforthrc
gforthmi app.fi app.fs                    # turnkey image: your words plus the system
gforthmi app.fi -m 1M app.fs              # same, with the dictionary sized for the app
gforth -i app.fi                          # run that image

# test
# the harness must be loaded before the cases that use T{ }T
gforth -e 'require tests/ttester.fs' -e 'include tests/core-test.fs' -e bye
gforth tests/core-test.fs                 # if the file itself requires ttester.fs
echo '#ERRORS @ . cr bye' | gforth tests/core-test.fs    # print the error count
```

```bash
# a .fs file with a shebang is also an executable script
gforth -e 'words' -e bye                  # list every word currently defined
#   #! /usr/bin/env gforth
#   : greet ( -- ) ." hello" cr ;
#   greet bye
chmod +x app.fs && ./app.fs
```

```bash
# lint / format / type-check: none exist
gforth -e 'see myword' -e bye             # decompile a definition instead of linting it
gforth -e 'see-code myword' -e bye        # decompiled, with the native code and inlining

# debug
gforth -e 'include app.fs' -e bye         # the plain engine reports errors precisely
gforth-itc -e 'include app.fs' -e '2 dbg myword' -e bye   # singlestep debugger
gdb ./app                                 # only for a native/cross-compiled build
```

## Idioms that matter

- Write the stack effect comment before the body: `( n1 n2 -- n3 )`. It is the type signature, the documentation and the review artefact in one.
- Factor until each word is one or two lines. Long definitions are exactly where stack imbalance hides, and short words are testable with `T{ ... }T`.
- Keep the stack shallow. More than three or four live items means you want locals (`{ a b }` in gforth) or a named `variable`, not another `swap`.
- Use `?dup if ... then` when a word returns a flag and a value, instead of leaving a stray item for the caller to drop.
- `>r ... r>` only inside one definition and always balanced: the return stack also holds the return address, so an unbalanced `>r` returns into garbage.
- Address arithmetic goes through `cells`/`cell+` and `chars`/`char+`, never a hardcoded 4 or 8; the same source must run on a 16-bit MCU and a 64-bit host.
- `@`/`!` are cell-wide, `c@`/`c!` are byte-wide. Mixing them on the same address silently corrupts the neighbouring cells.
- Use `?do` when the loop range may be empty; `do` with equal limits runs until the counter wraps, instead of zero times.
- Name every magic number: `100 constant max-items`, then `max-items 0 do`. A literal in a loop bound is unreviewable.
- `abort" precondition failed"` is the closest thing to an assertion: it prints the message and aborts the current interpretation.
- Prefer `value` (a named cell with a fetch that pushes it) over leaving configuration on the stack between words.
- Never redefine a standard word (`dup`, `,`, `2`). The redefinition shadows it for later code only, so half the program uses the new meaning and half the old.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Stack imbalance across a definition | a word works alone and fails in context; values shift by one | effect comment, then `T{ ... -> ... }T` around the word |
| `do` with equal limits | apparent hang: the counter wraps instead of exiting | `?do` for a possibly empty range |
| Missing `drop` after a flag-returning word | stack grows each iteration, results off by one | `?dup if`, or drop at the call site |
| Signed/unsigned comparison mixed | branch taken the wrong way for large values or negative addresses | choose `<` or `u<` deliberately and comment it |
| `@`/`!` on a byte address | misaligned read, or corrupt neighbour cells | keep addresses cell-aligned; `c@`/`c!` for bytes |
| Return-stack leak | crash on return, or a jump to a nonsense address | balance `>r`/`r>` inside the word |
| Division by zero | hardware trap or undefined result | guard the divisor, or use `abort"` |
| `allot`-ed buffer overrun | corrupt dictionary or heap, crash far away | size as a `constant`, check the length with `within` before writing |
| `evaluate`/`include` on data | arbitrary words execute, machine owned | never evaluate untrusted text; ship a turnkey image with no interpreter |
| Forward reference | `Undefined word` on a word defined later in the file | define before use, or `defer` and `is` |
| Standard word redefined | everything after the redefinition behaves differently | `words`/`see` first; use a new name |
| Uninitialised `variable` | garbage read, works until it does not | `0 x !` at startup, or use `value` with an initial value |
| `+loop` with a zero or negative increment | infinite loop | compute the increment, guard it is non-zero |
| Compile/interpret confusion | `Interpreting a compile-only word`, or `unstructured` | `if` needs `then` and a definition; `[ ]` only for immediate work |
| Cell-size assumption | wrong addresses and truncated values on another target | `cell`, `cells`, `cell+`, never `4` or `8` as a stride |
| Float stack assumed present | `f.s` empty, or a separate-stack mismatch | know whether the system has an FP stack; test with `f.s` |
| `2@`/`2!` element order assumed wrong | swapped doubles | `2!` puts the top of stack at `addr` and the cell under it at `addr cell+` |
| Loop index reused after the loop | `i` outside `do..loop` is undefined | copy `i` into a variable inside the loop |

## Debugging

There is no attach step worth having: the system is already running, and the loop is edit, reload the file, look at the stack. `~~` (from `debugs.fs`) prints the source line and the current stack contents without consuming anything, and it is meant to be inserted and later deleted.

- `~~` inside a definition, `~~bt` for a stack dump plus backtrace, `~~1bt` to print only once through a loop.
- `.s` shows the data stack non-destructively, `f.s` the float stack, `depth` the count, `.` pops and prints.
- `see myword` decompiles a definition back to source; `see-code myword` shows the native code and where superinstructions were formed.
- `2 dbg myword` (or `BREAK:` in the source) starts the singlestep debugger, which works only on the `gforth-itc` engine; RET steps, `n` nests, `u` unnests, `d` runs to the end, `s` stops.
- Run with `gforth`, not `gforth-fast`, while there is a bug: the fast engine checks stack underflow and division later, or not at all.
- `abort" message"` at a suspicious point turns a silent wrong value into a stop with the line number.
- On a native build, `gdb ./app` works; `info registers` plus the stack pointer tells you whether the crash is a stack imbalance or a bad address.
- `dump` hex-dumps a region around an address, which is the only way to see whether a pointer is plausible or pointing at garbage.

Working at the prompt is the whole loop: load the file, push arguments, call the word, look at `.s`. A definition that crashes the system rather than the word is a definition that wrote outside its `allot`-ed region, so keep a saved image (`gforthmi`) to get back to a known state instead of restarting from source each time.

A Forth "stack trace" is only a set of addresses unless the build kept names, so the stack itself is the real evidence. The three tells: a word that is correct alone but wrong when called means its stack effect differs from what the caller assumes; a value that is always the previous result means a missing `drop` or a `dup` left on the stack; a crash or hang on the second iteration means the loop left an item on the stack each pass, or `do` was used where the range can be empty.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `:12: Stack underflow` | a word consumed more cells than were pushed | read the effect comment of the word at that line |
| `Stack overflow` | unbounded recursion, or a loop that pushes each pass | convert to a loop, check the per-iteration pushes |
| `Undefined word` | typo, or used before definition | define earlier, `require` the file, check `words` |
| `Interpreting a compile-only word` | `if`/`then`/`;`/`do` used outside a definition | wrap in `: ... ;` |
| `unstructured` | `if` without `then`, or a control structure crossing a definition boundary | balance the structure in one definition |
| `Invalid memory address` | `@`/`!` on an uninitialised, freed or misaligned address | check the variable is initialised and the address is cell-aligned |
| `Division by zero` | `/` or `mod` with a zero divisor | guard it |
| `Aborted` | an `abort"` fired, or `abort` was reached | read the message printed before it |
| `No such file or directory` from `included` | the path is relative to the wrong directory, or not on the Forth path | `--path=`, or an absolute path |
| `Attempt to use zero-length string as a name` | `create`/`:` given an empty name, usually from a parsed string | check the parser output before defining |
| `Invalid name argument` | a definition name taken from data is not a valid word name | sanitise, or use an execution token instead |
| `Unhandled exception` / non-zero exit from `-e` | a `throw` code reached the top level | look up the `throw` code at the failing word |

## Performance

The cost is dispatch and memory, not arithmetic: every word call goes through the inner interpreter, so a loop of tiny words spends most of its time fetching the next code cell, and the stack and dictionary accesses miss cache on a modern CPU. On a small MCU the same code is limited by flash wait states and by whether the working set fits in RAM. Measure the release engine — `gforth` is deliberately slower and more instrumented.

Measure first:

- `perf stat` and `perf record` on `gforth-fast`, for cycles per iteration and the hot words.
- `see-code myword` to confirm which superinstructions were formed, since a chain of words that did not combine pays full dispatch per word.
- `time` around the loop, with a `value` for the iteration count so you can scale it.
- On real hardware, a counter variable incremented in the loop, or a GPIO toggle and a scope, when there is no profiler to attach.

Wins, in order:

1. A better algorithm — dispatch is expensive but not as expensive as the wrong complexity.
2. Fewer word calls per item: one word that runs the whole loop beats a per-element word, because dispatch dominates.
3. Keep the hot values in the top few stack cells, which gforth holds in registers, instead of in variables.
4. Run `gforth-fast` and let its dynamic superinstructions form, instead of shipping `gforth-itc`.
5. Hoist a loop-invariant address into a local or `value` rather than recomputing it every pass.
6. Use `?do`/`+loop` with a computed bound instead of a per-iteration comparison.
7. On a target, match the access width (`@`, `w@`, `c@`) to the bus so the compiler does not synthesise a read-modify-write.

The waste of time: rewriting `dup swap over` sequences by hand to save a stack slot. Dispatch dominates by an order of magnitude, and the rewritten version is the one that later gets the stack effect wrong.

## Security

- A fixed buffer written with a length taken from input overruns the dictionary, and nothing checks it. Bound every write by the buffer's own `constant` size, and prefer length-checked `read-line`/`accept` over raw loops.
- `evaluate` and `include` run arbitrary Forth, so any path that feeds external text to the interpreter is remote code execution. Never `evaluate` network or file content; ship a turnkey image with the interpreter stripped.
- The dictionary is writable at run time: redefining a word that a security check depends on defeats the check. Keep validation in a word whose address is captured at startup, or in a sealed image.
- `@`/`!` on an unvalidated address is an arbitrary read or write primitive with no memory protection. Keep addresses inside one region and check with `within` before dereferencing.
- Integer division and shifts have no defined behaviour on bad operands, and a trap on a device with the watchdog disabled hangs the product. Enable the watchdog and give the abort handler a defined action.
- Timing-safe comparison is your responsibility: a byte loop that exits on the first mismatch leaks the secret. Compare the full length and accumulate the difference.
- `allocate`/`free`, where the system provides them, have no protection against double free or use after free. One owner per block, freed once on every path.

## Review checklist

1. Every definition has a stack-effect comment, and the body matches it on every exit path.
2. Every loop uses `?do` where the range can be empty, and no `+loop` increment can be zero.
3. Every memory write is bounded by a named `constant` size, and addresses stay cell-aligned.
4. `>r`/`r>` are balanced inside one definition and never straddle a call.
5. Signed and unsigned comparisons are chosen on purpose and commented.
6. Every divisor is guarded before `/`, `mod` or `*/`.
7. No standard word redefined; no `include` where `require` was meant.
8. No `evaluate` or `include` of external text.
9. All magic numbers replaced by `constant`/`value` with an initialiser.
10. Cell-size-dependent code goes through `cell`/`cells`, and no literal 4 or 8 appears as an address stride.
11. New words have at least one `T{ ... -> ... }T` case, and the harness prints zero errors.
12. The build tested was `gforth-fast` or the target, not only the instrumented `gforth`.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://forth-standard.org/standard/](https://forth-standard.org/standard/)
