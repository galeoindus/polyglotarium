# Forth

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Concatenative, stack-based, extensible; untyped — every value is a cell, and the stack-effect comment is the only signature |
| Runtime or VM | No managed runtime: an outer interpreter that compiles colon definitions into threaded code, run by an inner interpreter (gforth forms dynamic superinstructions at run time) |
| Package and build tool | None. Files are loaded in order with `include`/`require`; a turnkey build is `gforthmi` over an image (`*.fi`) |
| Test runner | The Forth-2012 harness `ttester.fs`: `T{ ... -> ... }T`, loaded before the cases, read as a report |
| Linter | None. `see`, `.s` and `words` are the substitute |
| Formatter | None. The convention is one definition per block, 3–4 space indent, a stack comment on every `:` |
| Debugger | gforth `~~` (source line plus stack), `~~bt`, the `dbg` singlestep debugger on `gforth-itc`, `gdb` on a native build |
| Profiler | None built in: a counter variable in the loop, a GPIO toggle on target, or `perf` on a native build |
| Release cadence | No cadence. The *standard* moves rarely (ANS Forth 1994, Forth 2012); implementations release when they release — check the current release |
| Where it is used | Boot firmware (Open Firmware / IEEE 1275), instrument and satellite control, MCU firmware (Mecrisp, amforth, FlashForth), retro hardware, embedded extension languages |
| Unit of abstraction | The word. There are no types, no modules and no namespaces beyond the search-order wordlist stack |
| Memory model | One flat unprotected address space; `here`, `allot` and `,` grow the dictionary, and nothing checks a bound or a pointer |
| Concurrency | Absent from the standard. Cooperative `pause`-based round-robin is a convention, or an RTOS underneath |
| Cost of a call | One indirect jump through the inner interpreter; a hot loop of tiny words is dispatch-bound, not arithmetic-bound |

## Snapshot

Forth has no types and almost no syntax. Source is a sequence of whitespace-separated words; a number is pushed on the data stack; a `:` definition compiles new words into the dictionary. Everything is a cell — an integer the width of a pointer — so a float, an address, a flag and a character index are indistinguishable at runtime, and only the stack-effect comment records the intent.

There are two stacks and they are not interchangeable. The data stack is what words consume and produce. The return stack holds return addresses, and it may be borrowed for temporaries only inside one definition, balanced before the word exits. Mixing the two — leaving an item on the return stack across a call, or reading it after `;` — returns into a garbage address.

Memory is flat and unprotected. `here` gives the next free dictionary address, `allot` moves it, `,` stores a cell there, `variable` and `create` reserve space, `allocate`/`free` exist in the Memory-Allocation word set where the system provides them. There is no garbage collector, no heap in the core standard, and no bounds check anywhere. Concurrency is absent from the standard: cooperative round-robin multitasking is a convention layered on top (`pause` plus a task table), or an RTOS underneath.

The build product is a dictionary image. You load source into a running system and optionally save the whole dictionary — your words plus the compiler plus the kernel — as a turnkey executable that starts with your `main` and no interpreter.

## Is Forth worth using

Be honest about the trade. Forth in 2026 is a niche language with a small job market, no package manager, no type checker, and no debugger that shows you a variable by name. Choosing it for a new product is a decision about a specific constraint, not a general-purpose preference.

Where it still wins outright:

- **A boot ROM or a first-stage loader.** Open Firmware is Forth because the interpreter *is* the debugging environment on a machine with no OS, and a new device driver can be typed at the prompt. That is still the argument, and it is still true.
- **A few kilobytes of RAM.** A complete Mecrisp or amforth system fits in a handful of KB of flash on an MSP430 or a Cortex-M0, with an interactive prompt. Nothing else with a REPL comes close.
- **Bring-up on new hardware.** Poking a register from a prompt on a live target beats a build-flash-squint cycle, and Forth's prompt is the target.
- **A tiny extension language inside a bigger product.** A Forth inner interpreter is a page of C, and it gives you a scriptable configuration surface with no compiler on the device.

Where it loses and you should not pretend otherwise:

- Libraries. There is no crates.io, no hex.pm, no PyPI. Anything non-trivial — TLS, JSON, a filesystem — is either vendored source you read, or your afternoon.
- Team scale. Two people can hold a Forth codebase in their heads; ten cannot, because there is no module system, no type discipline, and no compiler to catch a stack effect that drifted.
- Portability beyond the core. The standard's word sets are optional; a system may implement Core and File but not Floating or Locals, so "standard Forth" is a smaller guarantee than it sounds.
- Debugging. There is no stack trace with names, no watch window. You read the stack and you bisect.

The honest summary: Forth is a superb *instrument* and a poor *platform*. Use it where the constraint is real; do not use it because it is elegant.

## History and versions

Charles Moore's Forth dates from 1968–1970, first for radio-telescope data acquisition, then as a portable language implemented on a series of machines. Key milestones:

- 1970s — Forth spreads through observatories, then through the Forth Interest Group (FIG) and the fig-Forth model, which made it copyable.
- 1979 — the first ANSI effort stalls; Forth-79 and Forth-83 become the de facto dialects, and their incompatibilities (division rounding, `>number`) still show up in old source.
- 1994 — ANS Forth (X3.215-1994). Word sets become optional; `environment?` queries let a program ask what the system supports.
- 1994–2000s — IEEE 1275 Open Firmware puts Forth in the boot path of Sun, Apple PowerPC and IBM hardware, which is why a generation of machines could be debugged from a `ok` prompt.
- 2012 — Forth 2012, the current standard: clarified Core, a proper `Recognizer`-free `Search-Order` word set, `[IF]`/`[ELSE]`/`[THEN]` in Tools, and the `ttester.fs` test suite alongside the document.
- 2014–now — gforth 0.7.3 (2014) was the long-standing stable release; the project has since shipped 0.7.9 snapshots with a faster engine and better locals. Commercial systems (SwiftForth, VFX Forth) and MCU ports (Mecrisp-Stellaris, amforth, FlashForth) track the standard at their own pace. Check the current release before quoting a version.

Version-sensitive things to record in a review: which word sets the target implements (`environment?` answers this), whether the system is 16-, 32- or 64-bit (`1 cells 8 * .`), whether it has a separate floating-point stack, and whether `locals` is available.

## The stack, precisely

Every word has a stack effect, written as a comment: `( before -- after )`. `+` is `( n1 n2 -- n3 )`; `dup` is `( x -- x x )`; `!` is `( x a-addr -- )`. The comment is the type signature, the documentation and the review artefact in one, and a word without one is a word nobody can call safely.

The mechanics that matter:

- The data stack grows *up* in the sense that pushing adds to the top; `.s` prints it bottom-to-top, so the rightmost item is what the next word consumes.
- `drop` removes one cell, `nip` removes the second, `swap` exchanges the top two, `over` copies the second to the top, `rot` moves the third to the top, `2dup` duplicates a pair. Learning `tuck`, `-rot` and `2swap` is what stops the `swap swap` noise.
- `depth` gives the count, which is the cheapest assertion available: `depth 2 <> abort" stack not 2"`.
- Arithmetic is integer by default: `/` and `mod` are floored or symmetric depending on the system (the standard allows either; `environment?` reports it via `/mod` and `division`). `*/` does a double-width intermediate, which is the word to reach for when scaling would overflow.
- Comparison returns a flag: `-1` for true, `0` for false. Test with `0=` and `0<>`, not with `1 =`.
- `@`/`!` are cell-wide; `c@`/`c!` are byte-wide; `+!` adds to a cell; `2@`/`2!` move a pair, and `2!` puts the *top* of stack at `addr` and the cell under it at `addr cell+` — the classic swapped-double bug.
- Address arithmetic goes through `cell`, `cells`, `cell+` and `char`, `chars`, `char+`. A literal `4` as a stride is a bug waiting for a 64-bit host.

A worked trace, `2 3 + 4 *`:

| Step | Data stack | Effect |
|---|---|---|
| `2` | `2` | push literal |
| `3` | `2 3` | push literal |
| `+` | `5` | consumes two, pushes one |
| `4` | `5 4` | push literal |
| `*` | `20` | consumes two, pushes one |

That table is what a reviewer reconstructs from the effect comments; if the comments disagree with the table, the comment is wrong and the bug is real.

## Words, the dictionary and the interpreter

The dictionary is a linked list of headers, each holding a name, a link to the previous header, and a code field. `words` walks it; `'` (tick) returns a word's execution token (xt), and `execute` runs an xt — which is how you pass a word as a value, since Forth has no first-class functions in the core standard.

The interpreter has three modes:

- **Interpret state** — each parsed word is executed immediately.
- **Compile state** — entered by `:` and left by `;`; words with the *compile-only* flag append their code to the current definition instead of running. `if`, `then`, `do`, `loop` and `;` are compile-only, which is why typing `if` at the prompt says "Interpreting a compile-only word".
- **Postpone** — `postpone` compiles the compilation semantics of a word, which is how you write immediate words that build other words.

A word that must run *during* compilation is marked `immediate`. That is the whole macro system: `immediate` plus `,` (comma) to append code cells is how control structures like `if` are themselves defined in the standard's own source.

Defining words, in increasing order of power:

```forth
42 constant answer            \ answer pushes 42, cannot be changed
variable counter              \ reserves a cell, counter pushes its address
0 counter !                   \ initialise it - an uninitialised variable is garbage

create buf  1024 allot        \ buf pushes the address of 1024 bytes
buf 1024 erase                \ zero it

: square ( n -- n*n ) dup * ;
: avg    ( a b -- mean ) + 2/ ;      \ truncating; see / for a real division

defer emit-hook              \ a forward reference, bound later
' emit is emit-hook              \ now emit-hook runs emit
```

`defer` plus `is` is the standard's answer to the forward-reference problem: define the call site, bind the target once it exists. It is also how you make a word swappable at run time — a mock in a test, a real implementation in production.

The search order is a stack of wordlists. `get-order` and `set-order` manipulate it; `also` and `previous` are the usual shorthands. `vocabulary` (a Forth-2012 extension) makes a new wordlist a word. If `words` shows a name you did not expect, the cause is usually a wordlist still on the search order from an earlier `include`.

## Project structure

```text
app.fs                  entry file: every word defined in load order, top to bottom
lib/stack.fs            reusable word sets, each self-contained and loadable alone
lib/hw.fs               target constants: cell size, memory map, register addresses
tests/ttester.fs        the Forth-2012 test harness, vendored
tests/core-test.fs      T{ ... -> ... }T cases
Makefile                gforth, gforthmi and cross-compile targets
```

Forth has no declarations, so a word must be defined before the first line that uses it. The three mistakes that follow from that:

1. `variable` and `constant` definitions at the bottom of the file, next to their use, produce `Undefined word` at the top. Put definitions first, in dependency order, and treat the file as a single pass.
2. A bare `include foo.fs` with a path that only resolves from one working directory. Use `require` (which also refuses to load twice) and set the search path with `--path=` or `include-path`.
3. Mixing host code and target code in one file in a cross-compiled build, where `cells` and addresses mean different things at different times. Keep host-side tooling in one file and target-side words in another, and never `include` both into the same dictionary.

A fourth, subtler one: no file is a module. Everything you `require` shares one global namespace, so a word named `min` in your library shadows the system's `min` for every later line. Prefix library words (`str-len`, `hw-gpio-set`) or use a wordlist.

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
gforth app.fs -e bye                      # load, run, exit
gforth -e '10 10 * . cr bye'              # one-liner
gforth-fast app.fs -e bye                 # optimised engine, vaguer errors
gforth --no-rc app.fs -e bye              # ignore ~/.config/gforthrc
gforthmi app.fi app.fs                    # turnkey image: your words plus the system
gforthmi app.fi -m 1M app.fs              # same, with the dictionary sized for the app
gforth -i app.fi                          # run that image

# test
gforth -e 'require tests/ttester.fs' -e 'include tests/core-test.fs' -e bye
gforth tests/core-test.fs                 # if the file itself requires ttester.fs

# inspect
gforth -e 'see myword' -e bye             # decompile a definition instead of linting it
gforth -e 'see-code myword' -e bye        # decompiled, with native code and inlining
gforth -e 'words' -e bye                  # every word currently defined

# debug
gforth-itc -e 'include app.fs' -e '2 dbg myword' -e bye   # singlestep debugger
gdb ./app                                 # only for a native/cross-compiled build
```

A `.fs` file with a shebang is an executable script, which is the closest thing to a build system Forth has:

```forth
#! /usr/bin/env gforth
: greet ( -- ) ." hello" cr ;
greet
bye
```

`chmod +x app.fs && ./app.fs` then works. The `bye` matters: without it the file runs and then drops you into the interpreter, which is fine interactively and wrong in a script.

Cross-compiling to a target is the one place a real build exists. The shape is: a host gforth loads a target description, compiles target words into a memory image, and writes a binary. Mecrisp and amforth each ship their own tooling for this; there is no standard.

## Idioms that matter

- Write the stack-effect comment before the body: `( n1 n2 -- n3 )`. It is the type signature, the documentation and the review artefact in one.
- Factor until each word is one or two lines. Long definitions are exactly where stack imbalance hides, and short words are testable with `T{ ... }T`.
- Keep the stack shallow. More than three or four live items means you want locals (`{: a b :}` in gforth) or a named `variable`, not another `swap`.
- Use `?dup if ... then` when a word returns a flag and a value, instead of leaving a stray item for the caller to drop.
- `>r ... r>` only inside one definition and always balanced: the return stack also holds the return address, so an unbalanced `>r` returns into garbage.
- Address arithmetic goes through `cells`/`cell+` and `chars`/`char+`, never a hardcoded 4 or 8; the same source must run on a 16-bit MCU and a 64-bit host.
- `@`/`!` are cell-wide, `c@`/`c!` are byte-wide. Mixing them on the same address silently corrupts the neighbouring cells.
- Use `?do` when the loop range may be empty; `do` with equal limits runs until the counter wraps, instead of zero times.
- Name every magic number: `100 constant max-items`, then `max-items 0 do`. A literal in a loop bound is unreviewable.
- `abort" precondition failed"` is the closest thing to an assertion: it prints the message and aborts the current interpretation. It only compiles inside a definition.
- Prefer `value` (a named cell with a fetch that pushes it) over leaving configuration on the stack between words.
- Never redefine a standard word (`dup`, `,`, `2`). The redefinition shadows it for later code only, so half the program uses the new meaning and half the old.
- Comment the stack effect of a word that *consumes a counted string or an xt* more carefully than an arithmetic one: `( c-addr u -- )` and `( xt -- )` are where callers guess wrong.

## Common tasks, with code

A complete program: FizzBuzz, which exercises loops, `mod`, the return stack's absence, and `exit`.

```forth
\ fizzbuzz.fs   run: gforth fizzbuzz.fs -e bye
: fizz ( n -- )
  dup 15 mod 0= if drop ." FizzBuzz" cr exit then
  dup  3 mod 0= if drop ." Fizz"     cr exit then
  dup  5 mod 0= if drop ." Buzz"     cr exit then
  . cr ;

: main ( -- )
  101 1 do i fizz loop ;

main
bye
```

Note the shape: each test `dup`s before consuming so the `exit` path still has a clean stack, and the last line leaves the number itself. `101 1 do` runs the index 1..100, because `do` is exclusive of the limit.

A word with locals, which is how you stop shuffling:

```forth
\ clamp: n to [lo, hi].  gforth locals syntax.
: clamp ( n lo hi -- n' )
  {: n lo hi -- n' :}
  n lo < if lo exit then
  n hi > if hi exit then
  n ;
```

Locals cost a little speed and buy readability; use them for any word whose stack effect is more than three items deep.

A counted loop over a buffer, with the bounds made explicit:

```forth
create input 256 allot
variable input-len

: fill-input ( -- )
  input 256 accept input-len ! ;   \ accept returns the number of chars read

: upper ( c-addr u -- )            \ ASCII upper-case in place
  0 ?do
    dup i + dup c@                  ( c-addr addr char )
    dup [char] a [char] z within if
      32 - swap c!                  ( c-addr )
    else
      2drop                         ( c-addr )
    then
  loop drop ;
```

That is the honest shape of string handling in Forth: an address and a length on the stack, a `?do`, and manual byte arithmetic. `[char]` is needed because `char` is a compile-time parse, not a runtime conversion.

A command dispatcher, which is the shape of every Forth REPL extension:

```forth
: cmd-help  ( -- ) ." commands: help, ver, quit" cr ;
: cmd-ver   ( -- ) ." 1.0" cr ;
: cmd-quit  ( -- ) bye ;

: run-command ( c-addr u -- )
  2dup s" help" compare 0= if 2drop cmd-help exit then
  2dup s" ver"  compare 0= if 2drop cmd-ver  exit then
  2dup s" quit" compare 0= if 2drop cmd-quit exit then
  2drop ." unknown command" cr ;
```

`compare ( c-addr1 u1 c-addr2 u2 -- n )` returns 0 for equality; `2dup` keeps the input for the next test, and every branch drops the pair it consumed. A hand-built table of `xt`s is faster and unreadable; keep the chain until you have twenty commands.

Reading and writing files, with the File word set:

```forth
create line-buf 4096 allot

: cat ( c-addr u -- )              \ print a file, one line at a time
  r/o open-file throw >r
  begin
    line-buf 4096 r@ read-line throw
  while
    line-buf swap type cr
  repeat
  2drop r> close-file throw ;
```

`throw` re-raises the `ior` on the stack, and `while` consumes the flag from `read-line`, which is why the flag is the loop condition; the `2drop` after `repeat` clears the count and the flag left on end-of-file. `pad` is a system scratch buffer of at least 84 characters — never use it for a 4096-byte read, which is why the buffer above is a `create`.

## Testing with ttester

There is no test framework in the language, so the standard ships one: `ttester.fs`, used by the Forth 2012 test suite and vendored into most projects. The form is `T{ ... -> ... }T`: the harness compares the stack after the left-hand words with the stack after the arrow.

```forth
require ttester.fs

: sq ( n -- n*n ) dup * ;

T{ 3 sq -> 9 }T
T{ -4 sq -> 16 }T
T{ 0 sq -> 0 }T

T{ 1 2 3 depth -> 3 }T
T{ s" abc" nip -> 3 }T          \ nip drops the address, leaving the length
T{ 10 3 / -> 3 }T               \ floored on this system; check /mod semantics
```

Two things make the harness work and both are worth internalising:

1. The `->` is not a word you can use outside `T{ }T`; the harness redefines the interpretation of `->` between the two halves of a case. That is why the whole case must be on one line or a well-formed continuation.
2. `T{ : foo ... ; -> }T` tests a *definition* — the expected side is empty, and the case fails if the definition errors.

Run the cases and read the report: the harness prints one block per mismatch naming the source line, and keeps a running error count (`#ERRORS` in the ttester shipped with the Forth 2012 suite). A suite that prints nothing is a suite that passed, which is the one thing Forth testing has over most frameworks.

```bash
gforth -e 'require ttester.fs' -e 'include tests/core-test.fs' -e bye
```

Keep the harness vendored and pinned: it is small, it changes rarely, and a test suite whose harness you cannot read is not evidence.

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
| `pad` used as a general buffer | the next word that uses `pad` overwrites your data | `create buf 4096 allot`, or `allocate` |
| `throw` swallowed by a bare `catch` | an error becomes a value nobody checks | `throw` it on, or branch on the `ior` immediately |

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
| `Invalid memory address` right after `allot` | the buffer was written past its end | check the length against the `constant` size |
| `Allot: dictionary overflow` | the dictionary is full | `gforthmi` with a bigger `-m`, or grow `here` at startup |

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

## Performance

The cost is dispatch and memory, not arithmetic. Every word call goes through the inner interpreter, so a loop of tiny words spends most of its time fetching the next code cell, and stack and dictionary accesses miss cache on a modern CPU. On a small MCU the same code is limited by flash wait states and by whether the working set fits in RAM. Measure the release engine — `gforth` is deliberately slower and more instrumented.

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

## Interop and FFI

Forth's interface to the outside world is either text over a serial line or a C ABI call, and the second is what most embedded systems use.

- **`open-firmware`-style device trees and `ok` prompts** are the historical model: the target is scriptable and the host talks to it as text.
- **C calls from gforth** go through `libcc`/`c-library` words: `c-library libc` … `end-c-library` declares functions, `c-function` binds a signature, and floats and structs need `c-float`/`c-double` and explicit sizes. It is a thin, per-system wrapper, not a portable FFI.
- **C calling Forth** means compiling a kernel as a C object and calling `execute` on an xt, which is how a Forth is embedded as a configuration language.
- **Target-side interop** is register writes: `$40021000 constant RCC_APB2ENR` then `RCC_APB2ENR @ ...`. There is no HAL unless you write one.

The rule that keeps this sane: put every C-facing address in one `hw.fs`/`bindings.fs` file with the width and the endianness in the name, and keep the rest of the code addressing symbolic constants.

## Security

- A fixed buffer written with a length taken from input overruns the dictionary, and nothing checks it. Bound every write by the buffer's own `constant` size, and prefer length-checked `read-line`/`accept` over raw loops.
- `evaluate` and `include` run arbitrary Forth, so any path that feeds external text to the interpreter is remote code execution. Never `evaluate` network or file content; ship a turnkey image with the interpreter stripped.
- The dictionary is writable at run time: redefining a word that a security check depends on defeats the check. Keep validation in a word whose address is captured at startup, or in a sealed image.
- `@`/`!` on an unvalidated address is an arbitrary read or write primitive with no memory protection. Keep addresses inside one region and check with `within` before dereferencing.
- Integer division and shifts have no defined behaviour on bad operands, and a trap on a device with the watchdog disabled hangs the product. Enable the watchdog and give the abort handler a defined action.
- Timing-safe comparison is your responsibility: a byte loop that exits on the first mismatch leaks the secret. Compare the full length and accumulate the difference.
- `allocate`/`free`, where the system provides them, have no protection against double free or use after free. One owner per block, freed once on every path.
- A serial prompt left enabled on a shipped device is an unauthenticated shell. Disable it in the release image, or gate it behind a physical jumper.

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
13. `pad` is not used as a persistent buffer, and no word keeps an address past the `allot` that owns it.
14. The release image has the interpreter and the serial prompt disabled if it ships.

## Primary sources and version checks

- [Forth 2012 standard](https://forth-standard.org/standard/)
- [Forth 2012 Core word set](https://forth-standard.org/standard/core)
- [Forth 2012 Tools word set](https://forth-standard.org/standard/tools)
- [gforth project page](https://gforth.org/)
- [gforth manual](https://gforth.org/manual/)
- [File access word set](https://forth-standard.org/standard/file)
