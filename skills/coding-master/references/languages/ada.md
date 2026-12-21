# Ada

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative, modular, OO via tagged types, tasking and contracts in the language. Strong static typing, nominal, no implicit conversion |
| Runtime or VM | GNAT runtime (`libgnat`) — exceptions, tasks, containers, `Text_IO`. Compiled to native code |
| Package and build tool | Alire (`alr` + `alire.toml`) over GPR projects (`gprbuild`, `*.gpr`); `gnatmake` for a single-file build |
| Test runner | AUnit (`alr with aunit`), run from a test-driver executable |
| Linter | `gnatcheck` (rule checker) plus `-gnatwa` warnings; `gnatprove` for contracts |
| Formatter | `gnatpp` (GNAT Pro); otherwise editor indentation (GNAT Studio, Emacs `ada-mode`) |
| Debugger | `gdb` (Ada-aware, task-aware), GNAT Studio |
| Profiler | `gprof` (`-pg`), `perf`; GNATcoverage for coverage |

## Snapshot

Ada is nominally and strongly typed: two integer types with the same representation are still different types, and every conversion is written out. Subtypes carry ranges and the compiler inserts a check at every assignment, index, conversion and arithmetic operation, so an out-of-range value raises `Constraint_Error` at the point it appears rather than corrupting memory later. Memory is managed by scope: objects live in the enclosing block, `access` types exist for indirection, and `Unchecked_Deallocation` is the only way to free — the safe default is `Ada.Containers` with `Bounded` variants that never touch the heap. Concurrency is part of the language: `task` types for execution, `protected` types for shared state with automatic mutual exclusion, `entry` calls for rendezvous, all scheduled by the GNAT runtime. It is built with `gprbuild` from a project file (or `alr build`, which generates one) and runs as a native binary. Today it is used in avionics (DO-178C), rail signalling (EN 50128), satellites and launchers, medical devices, defence systems, and increasingly in high-integrity back-end services where a whole class of memory bugs must be absent by construction.

## Project structure

```text
hello/
├── alire.toml              # crate name, version, dependencies, executables
├── hello.gpr               # project file: source dirs, object dir, switches
├── src/
│   ├── hello.adb           # procedure Hello — the main program
│   ├── config.ads          # package Config — spec, the public contract
│   ├── config.adb          # package body — implementation
│   └── config-parser.ads   # child unit Config.Parser; dash in the file name is a dot
├── tests/
│   └── test_suite.adb      # AUnit driver; built and run separately
├── obj/                    # .o, .ali, binder files. Generated — never committed
├── bin/                    # executables. Generated
└── config/                 # Alire-generated GPR configuration. Generated
```

Beginners put declarations in the `.adb` body that callers need — a caller can only see the `.ads` spec, so anything public must be declared there, and moving it later changes every client. Second, they name the file `config.parser.adb` for child unit `Config.Parser`: GPR builds require `config-parser.adb`, and the mismatch produces "file not found" rather than a name error. Third, they create a circular `with` between two package specs — Ada forbids it outright, and the fix is a design change (a spec-only child, a generic parameter, or a callback), not a compiler flag.

## Toolchain

```bash
# create a project
alr init --bin hello             # executable crate: alire.toml, hello.gpr, src/hello.adb
alr init --lib mathlib           # library crate

# dependencies
alr with aunit                   # adds AUnit to alire.toml and the lock file
alr update                       # refresh the dependency solution
alr pin aunit=/path/to/local     # build against a local working copy

# build and run
alr build                        # debug profile, generates config/ then runs gprbuild
alr build --release
alr run hello
alr clean

# the same build without Alire
gprbuild -P hello.gpr -j0
gprbuild -P hello.gpr -j0 -cargs:Ada -gnata -gnatwa -gnatVa -g   # checks and all warnings
gnatmake -gnata -gnatwa -gnatVa -g src/hello.adb                 # single-unit build

# type-check / warnings only (no link)
gcc -c -gnatc -gnatwa -gnatVa -I src src/config.adb

# lint: rule checker
gnatcheck -P hello.gpr -rules
gnatcheck -P hello.gpr -from=rules.txt

# prove the contracts (SPARK subset)
gnatprove -P hello.gpr --level=2 --report=all
gnatprove -P hello.gpr --mode=prove --timeout=60

# format
gnatpp -P hello.gpr

# test
gprbuild -P tests/tests.gpr -j0 && ./bin/test_suite

# debug
gdb ./bin/hello
gcc -c -gnatG -gnatwa -I src src/config.adb     # dump the expanded source, checks visible

# profile
gprbuild -P hello.gpr -cargs -pg -largs -pg && ./bin/hello && gprof ./bin/hello gmon.out
perf record -g ./bin/hello && perf report
```

## Idioms that matter

- **Put the contract in the `.ads` spec, the implementation in the `.adb` body.** A client can only `with` the spec, so the spec is the API and the body is free to change. Anything a caller needs and is not in the spec does not exist.
- **`with` a package, `use` it only where you need the names.** A `use` in a spec re-exports every name to everything downstream and makes overload resolution ambiguous; `use type T;` inside a body is the narrow tool.
- **Constrain every value that comes from outside.** `subtype Percent is Integer range 0 .. 100;` turns a range bug into an exception at the boundary instead of a wrong number three modules later. This is the cheapest validation in the language.
- **Never `pragma Suppress` a check.** Suppressing converts a caught error into silent memory corruption or a wrong answer. If a check is genuinely too slow, suppress one named check on one proven kernel and document it.
- **Prefer `Ada.Containers` to hand-rolled `access` types.** `Vectors`, `Maps`, `Bounded_Vectors` and `Indefinite_Vectors` give you growth, iteration and no manual `Unchecked_Deallocation`; `Bounded_` variants never allocate.
- **Use `not null access` for references that must exist.** It removes a whole class of null-dereference paths at compile time, and it documents the intent.
- **Write `Pre`/`Post` aspects on public subprograms.** They are documentation the compiler checks at runtime with `-gnata` and that `gnatprove` can prove statically; an aspect that cannot be proved is a design smell.
- **`case` on an enumeration instead of `if`/`elsif` on a code.** The compiler knows the values, warns when one is unhandled under `-gnatwa`, and adding a value later produces warnings instead of a silent fallthrough.
- **Share state through `protected` objects, never through task-visible variables.** A `protected procedure` gives mutual exclusion for free; a bare shared variable gives a race the language does not diagnose.
- **Read text input defensively.** `Ada.Integer_Text_IO.Get` raises `Data_Error` on anything unexpected, and it leaves the line terminator in the buffer — call `Skip_Line` after a successful `Get`, and convert from a `String` with `'Value` inside a handler when the input is untrusted.
- **Do not concatenate in a loop.** `String` is a fixed-length array, so `S := S & C` copies the whole prefix every iteration — quadratic. Use `Ada.Strings.Unbounded` at the boundary, `Ada.Strings.Fixed` for slicing, and build in a character vector.
- **Never compare `Float` for equality.** Use a tolerance scaled to the magnitudes involved, or compute in `Long_Float`; the range checks will not catch a convergence loop that never converges.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Range or index check fails on real input | `raised CONSTRAINT_ERROR : pkg.adb:57 range check failed` at a line that looks correct | the subtype is too narrow for the domain; widen the range or validate before assigning, do not suppress |
| Unhandled exception escaping a library | the whole program dies on one bad record or one missing file | handle at the boundary; convert to a status or a documented exception type |
| Elaboration order | `PROGRAM_ERROR : elaboration check failed`, or a package sees a zero/empty value it should have been given | `pragma Elaborate_All` on the dependency, or remove the body-level dependency between packages |
| Stack overflow from large locals or deep recursion | `STORAGE_ERROR : stack overflow` on a big array or a recursive parser | move large objects to `access`/containers; bound the recursion |
| `use` clause collision or hidden operator | `"X" is not visible`, or the wrong overload selected silently | qualify the name; move `use` into the body; prefer `use type` |
| `Get` leaves the line terminator | every second read returns an empty or wrong value | `Skip_Line` after a successful `Get`; or read the line and parse it |
| Integer sum overflows its type | `CONSTRAINT_ERROR` on overflow with `-gnato`, or a wrapped value without it | sum in a wider type, or use `Long_Long_Integer`/`Long_Float` and range-check the result |
| `Unchecked_Conversion` between different sizes | garbage value, no exception, corruption downstream | match `'Size` and alignment exactly, assert with a static check, and comment why |
| Double `Unchecked_Deallocation` or a dangling `access` | `STORAGE_ERROR`, or a value that changes for no reason | scope the object; use containers; set the access value to `null` after freeing |
| `Unchecked_Access` to a local | the reference survives the return and points at a reused frame | return a copy or a container element, never a reference to a stack object |
| `pragma Suppress (All_Checks)` for speed | wrong results instead of exceptions; the bug is now data corruption | remove it; if needed, suppress one check on a proven kernel with a comment and a test |
| `Bounded_String` capacity exceeded | `Length_Error` at run time under a long input | size from the protocol maximum and validate the length before appending |
| Fixed-point `delta` too coarse | accumulated error in a money or physical-unit calculation | choose `delta` from the required resolution; prefer scaled integers for currency |
| Circular `with` between specs | compile error, and no flag will fix it | break the cycle with a spec-only child, a generic formal parameter, or a callback |
| Task rendezvous that nobody accepts | deadlock, or `TASKING_ERROR` when a task dies mid-call | use `select ... or delay`/`or else` with a timeout; check task termination |
| Aliased `in out` parameters | a value that changes unexpectedly when two names refer to one object | declare the object `aliased` and pass the same name only once; use `access` deliberately |
| `'Image` output used as a formatted field | alignment changes when moving between Ada 2012 and Ada 2022 | format explicitly (`Ada.Integer_Text_IO.Put` with a width) instead of trimming `'Image` |

## Debugging

Compile with the debug profile (`gprbuild -P hello.gpr -g`, or `-g -O0` through `gnatmake`) and run `gdb ./bin/hello`. GNAT emits Ada-aware debug info: `break config.adb:42`, `print X`, `ptype Percentage`, `info tasks`, and `task 3` to switch to a task's context. GNAT Studio wraps the same debugger if you prefer a UI.

An unhandled exception gives you the exception name, the unit, the line, and — because GNAT stores traceback information — the call chain. `Constraint_Error` means a check fired: the name of the check (`range check`, `index check`, `discriminant check`, `divide by zero`, `length check`) tells you which, and the line tells you where. `Program_Error` is usually elaboration or a `raise` you wrote; `Storage_Error` is the stack or a pool; `Tasking_Error` means a task terminated while somebody was waiting on it. `Ada.Exceptions.Exception_Information (E)` returns that traceback as a string, which is what you log.

- `-gnata` turns on assertions and `Pre`/`Post`; run every test with it. `-gnatwa` gives all warnings, `-gnatVa` adds validity checking on uninitialised scalars, `-gnato` adds numeric overflow checks.
- `-gnatG` dumps the expanded source, where each implicit check becomes a visible `[constraint_error]` call — the fastest way to see which check is actually firing on a line with three of them.
- `-gnatE` adds dynamic elaboration checks, which turn an order-dependent initialisation into an exception at the point of use; `-gnatel` prints the elaboration order information.
- For a tasking problem, `info tasks` in gdb shows each task's state and the entry it is blocked on; a deadlock is visible as two tasks waiting on each other's entries.
- `gnatprove -P hello.gpr --mode=prove` on the suspect package either proves the contracts or names the exact unproved condition — often faster than reproducing the failing input.
- For a hang without tasks, `gdb -p` with the process id then `bt`: an infinite loop shows the same frame every time you interrupt.
- Log with `Ada.Text_IO` to `Standard_Error` and flush by closing the line; buffered output that is lost on an exception is a common reason a crash looks like it happened earlier than it did.

Three tells that identify the usual culprit: a `CONSTRAINT_ERROR` on a line whose logic is obviously right (the subtype is too narrow, or a default `Integer` sum overflowed — check the types, not the statement); a program that works under the IDE and fails in the release build (checks suppressed, a different elaboration order, or uninitialised scalars that `-gnatVa` would have caught); a failure that appears only under load or with more tasks (a race on unprotected state, or a rendezvous with no matching `accept`).

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `raised CONSTRAINT_ERROR : pkg.adb:57 range check failed` | a value outside a subtype's range was assigned or converted | widen the subtype, or validate the input before the assignment |
| `raised CONSTRAINT_ERROR : pkg.adb:63 index check failed` | an array index outside `'Range` | bound the index; check the array's declared bounds, not the loop |
| `raised CONSTRAINT_ERROR : ... divide by zero` | a division whose divisor was zero | test the divisor; make zero unrepresentable in the type where possible |
| `raised PROGRAM_ERROR : elaboration check failed` | a unit was used before its elaboration completed | `pragma Elaborate_All` on the dependency, or restructure so the body does not need it |
| `raised STORAGE_ERROR : stack overflow or erroneous memory access` | stack exhausted by recursion or a large local object, or a bad access value | move the object off the stack; bound the recursion; check the `access` value |
| `raised ADA.IO_EXCEPTIONS.DATA_ERROR` | `Get`/`'Value` met input that is not the expected literal | read as a `String` and validate; handle the exception and skip the line |
| `raised ADA.IO_EXCEPTIONS.END_ERROR` | a read past end of file | test `End_Of_File` before reading, and handle it as a normal loop exit |
| `raised ADA.IO_EXCEPTIONS.NAME_ERROR` | a file name that does not exist or cannot be opened | check existence, or catch and report the name — do not let it escape as a crash |
| `raised TASKING_ERROR` / `PROGRAM_ERROR : task terminated` | a task died while another was in a rendezvous with it | handle exceptions inside the task body; never let one escape |
| `error: "Config" is not visible` | the unit was not `with`ed, or the name is not declared in the spec | add the `with` clause; check the name is in the `.ads`, not the `.adb` |
| `error: expected type "Integer"` / `types in operand are incompatible` | no implicit conversion exists between the two types | convert explicitly: `T (X)`, `Integer (Y)` |
| `error: no visible subprogram matches the specification for "Put"` | overload resolution failed — wrong parameter type or a missing `use` for the `_IO` package | fix the argument type, or `with`/`use` the right instantiation |
| `error: cannot use with clause for a unit that is part of a circular dependency` | two specs `with` each other | break the cycle: spec-only child, generic parameter, or callback |
| `gnatprove: medium: precondition might fail` | the prover could not establish a `Pre` on some path | add the missing range fact or a loop invariant, or weaken the contract |

## Performance

The cost in Ada is usually in heap traffic and copying, then in the checks — and the checks are cheaper than people assume. Measure with `perf record -g` or `gprof` on the release profile, and quantify the check cost with an A/B build (`-O2` versus `-O2 -gnatp`) on the same input; it is typically a few percent, and occasionally 2x in a tight arithmetic kernel.

Wins, in order:

1. **Build with `-O2` and cross-unit inlining (`-gnatn`).** Ada's heavy use of small subprograms and generics makes inlining the single biggest lever; `-O0` measurements rank the wrong functions.
2. **Stop copying strings.** Replace `Unbounded_String` concatenation in loops with `Ada.Strings.Fixed`, a `Bounded_String`, or a `Vector of Character`. Quadratic copying hides inside a one-line `&`.
3. **Avoid element copies in containers.** Use `Constant_Indexing`/`Variable_Indexing` and `Update_Element`/`Query_Element` rather than `V := C (I)` and `C (I) := V` on large elements.
4. **Take allocations out of the loop.** `Bounded_Vectors` and `Bounded_Maps` never touch the heap; for many small objects of one type, a storage pool beats `new` per object.
5. **Pass large arrays without copying.** Use a constrained subtype for the parameter, or `aliased` plus an access value; an unconstrained `in` array of a definite type can be copied at the call.
6. **Reduce rendezvous.** A protected procedure is far cheaper than an `accept`; batch work per entry call rather than one call per item.
7. **Only then suppress a specific check on a proven kernel.** `pragma Suppress (Index_Check)` on one verified inner loop, with a comment and a test, after the profile shows the check dominates.

The waste of time: **`-gnatp` (suppress all checks) as a first performance step.** It buys a few percent on ordinary code and removes the property you chose Ada for: the failing value becomes a wrong answer or a memory corruption instead of an exception with a line number. Fix the copying and the allocations first, and never ship a whole program built with checks off.

## Security

- **Suppressing checks on a path that handles untrusted input.** A range or index violation becomes an out-of-bounds write rather than an exception. Fix: no `pragma Suppress` on input-handling units; prove or test the kernel that needs it.
- **`Unchecked_Conversion`, `Unchecked_Deallocation`, `Unchecked_Access`.** These are the three deliberate holes in the type system and the only realistic route to memory corruption in Ada. Fix: match `'Size`/alignment with a static assertion, null the access value after freeing, never return a reference to a local, and confine all three to a reviewed package.
- **Unhandled `Data_Error`/`Length_Error` from parsed input.** One malformed request terminates the process — a denial of service with a one-byte payload. Fix: parse into a `String`, validate length and characters, convert inside a handler, and answer with a protocol error.
- **Unbounded containers fed from the network.** `Unbounded_Vectors` growing per request exhausts memory. Fix: `Bounded_` containers with a capacity derived from the protocol limit, and reject over-limit input before allocating.
- **Task-shared state without a protected object.** Lost updates and torn reads that the language does not diagnose. Fix: every shared variable behind a `protected` type; `entry` with a barrier for blocking conditions.
- **File paths taken from input.** A path built from user data escapes the intended directory. Fix: reject absolute paths and `..`, resolve against a fixed base, and open with an explicit name you constructed.
- **Money in `Float` or coarse fixed point.** Rounding error that accumulates into a wrong balance. Fix: scaled integers with range checks kept on, or a decimal fixed-point type whose `delta` matches the currency's minor unit.
- **Trusting `pragma Assert` or `Pre` as validation in a build without `-gnata`.** Assertions are compiled out in the default release profile, so the guard disappears. Fix: real validation in code, assertions as a second line of defence, and `-gnata` in the release build for high-integrity paths.

## Review checklist

1. Every value from outside is constrained by a subtype range or validated before use, and no check is suppressed on that path.
2. Public declarations live in the `.ads` spec; nothing a client needs is only in the body.
3. `use` clauses are confined to bodies (or `use type`), and no spec re-exports a broad package.
4. `Pre`/`Post`/`Type_Invariant` aspects on public subprograms, and `gnatprove` runs clean or the unproved conditions are documented.
5. No new `Unchecked_Conversion`, `Unchecked_Deallocation` or `Unchecked_Access`; any existing one has a size/alignment assertion and a comment.
6. Shared state is behind a `protected` type; every `entry` call has a timeout or a documented reason not to.
7. No `String` concatenation inside a loop; no per-iteration heap allocation in a hot path.
8. Text input uses `Skip_Line` after `Get`, or parses from a `String`, and handles `Data_Error`/`End_Error` explicitly.
9. Every `case` over an enumeration is exhaustive, with no `when others` unless deliberately justified.
10. No circular `with`; elaboration dependencies are explicit (`Elaborate_All`) where a body is needed at initialisation.
11. The build uses `-gnatwa` clean and `-gnata` in test; no `-gnatp` anywhere in the release configuration.
12. A test exists for each range boundary the change introduces — the value just outside the subtype, not only the typical one.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://www.adacore.com/documentation](https://www.adacore.com/documentation)
