# Pascal / Delphi

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative, structured, OOP (Object Pascal); static, nominal, strong; generics in `-Mobjfpc` or Delphi mode |
| Runtime or VM | Native code, no VM; RTL linked in; strings, dynamic arrays and interfaces are reference-counted, class instances are not |
| Package and build tool | `fpc` for units, `lazbuild` for `.lpi` projects, `msbuild`/`dcc32` for `.dproj`; packages are `.lpk` (Lazarus) or `.dpk` (Delphi) |
| Test runner | FPCUnit with `consoletestrunner`; DUnitX on Delphi |
| Linter | The compiler itself: `fpc -vw -vn -vh -Se1`; no official Delphi linter (FixInsight, SonarDelphi are third-party) |
| Formatter | JEDI Code Format (`jcf`), shipped with Lazarus as `jcf2`; Delphi IDE has a built-in formatter |
| Debugger | GDB on a `-gl` build; the Lazarus and Delphi IDE debuggers |
| Profiler | `-pg` plus `gprof`; `-gh` (heaptrc) for allocations and leaks; Delphi Sampling Profiler |

## Snapshot

Static, nominally typed, compiled to native code: one unit per `.pas` file, with an `interface` half every client compiles against and an `implementation` half that stays private. Memory is mixed — `string`, dynamic arrays and interface references are reference-counted and freed for you; `class` instances on the desktop compilers are not, and are released by an explicit `Free`, which is where most leaks and access violations come from. Static arrays are 1-based by default (`array[1..n]`), dynamic arrays created with `SetLength` are 0-based, and that single inconsistency is a reliable source of off-by-one bugs. Concurrency is OS threads: `TThread`, critical sections, and on Delphi the `System.Threading` task/`TParallel` library; there are no green threads and no shared-nothing default. It is built by `fpc`/`lazbuild`/`msbuild` into a single executable and run directly. It survives today in Windows line-of-business software (POS, ERP, billing, healthcare, industrial control), in Lazarus/FPC cross-platform desktop tools, and as the embedded script language of products like Inno Setup.

## Project structure

```
myapp.lpr / myapp.dpr        program file: the only unit with a main begin..end block
myapp.lpi                    Lazarus project (XML): units, search paths, build modes
myapp.dproj                  Delphi MSBuild project
src/                         units, one .pas per unit
src/mainform.pas             form unit
src/mainform.lfm / .dfm      the form's resource file, loaded by the unit at runtime
tests/                       FPCUnit or DUnitX test units plus a testrunner program
packages/*.lpk               Lazarus packages (*.dpk for Delphi runtime/design packages)
bin/                         executables (-FE)
lib/                         compiler unit output (-FU): build artefact, not source
```

Beginners put `.pas` files next to the project file and then wonder why a clean build cannot find them, or they point `-FU` at `src/` so `.ppu`/`.o` artefacts sit among the sources and get committed. The other classic: hand-editing the `.lfm`/`.dfm` while the `.pas` still declares the old components, which fails at load time with `Error reading ...`. The third: adding a unit to the folder but not to the `.lpi`/`.dproj` unit list, so the IDE builds it and the command line does not.

## Toolchain

```bash
# create: FPC has no project generator. The Lazarus IDE (Project > New Project)
# writes the .lpi and a program file; a console program is a single .pas file.
fpc -Mobjfpc hello.pas                    # build one program; units are found automatically
lazbuild myapp.lpi                        # build a Lazarus project
lazbuild --build-all myapp.lpi            # full rebuild, ignore cached state
msbuild MyApp.dproj /p:Config=Release /p:Platform=Win64   # Delphi
dcc32 -B MyApp.dpr                        # Delphi command-line compiler, full rebuild
```

```bash
# dependencies: FPC uses units on the search path or installed packages
fppkg list                                # installed FPC packages
lazbuild --add-package-link ./packages/foo.lpk   # register a Lazarus package
```

```bash
# build, run
fpc -Mobjfpc -O2 -gl -Cr -Co -Ci -Ct -vw -Se1 -Fu./src -FE./bin -FU./lib hello.pas
./bin/hello

# test
fpc -Mobjfpc -gl -Sa -Fu./src -Fu./tests tests/testrunner.pas
./tests/testrunner --all --format=plain

# lint: the compiler's own diagnostics, promoted to build failures
fpc -Mobjfpc -vw -vn -vh -Se1 -Fu./src hello.pas

# format
jcf -config=jcfsettings.cfg -R src -inplace -y

# type-check only (no link)
fpc -Mobjfpc -Cn -Fu./src hello.pas

# package
dcc32 MyPackage.dpk                       # Delphi package
lazbuild mypackage.lpk                    # Lazarus package

# debug and profile
gdb ./bin/hello
fpc -pg -O2 hello.pas && ./hello && gprof ./hello gmon.out
fpc -gh -gl hello.pas && ./hello          # heaptrc report printed at exit
```

```bash
# release build: optimised, no checks, symbols stripped afterwards
fpc -Mobjfpc -O3 -Fu./src -FE./bin hello.pas
strip ./bin/hello
lazbuild --bm=Release myapp.lpi           # named build mode from the .lpi
```

```bash
# checks worth running in CI on Linux builds
fpc @release.cfg -Fu./src hello.pas       # @file reads extra options, like a response file
valgrind --leak-check=full --error-exitcode=1 ./tests/testrunner --all
fpc -Mobjfpc -gl -Cr -Co -Ci -Ct -Sa -Se1 -Fu./src hello.pas   # the strict build
```

## Idioms that matter

- Treat `interface` as public API: it is the compile-time dependency edge, so keep helpers in `implementation` or a private unit.
- Every `Create` goes inside `try ... finally obj.Free end`; class instances on desktop compilers have no other owner.
- Prefer `FreeAndNil(x)` to `x.Free` when the reference outlives the block — it also nils it, so a second free is harmless.
- Turn on `-Cr -Co` (or `{$R+}{$Q+}`) for every debug build; range and overflow checks are off by default and silent corruption is the alternative.
- Never index an array by a literal bound: use `Low(a)..High(a)` and `Length(a)`, because static arrays are 1-based and dynamic arrays are 0-based.
- `const` for read-only parameters — without it a `string` or record argument is copied; `var` for out-parameters, `out` when the callee must assign.
- Use `and then` / `or else` when the second operand must not run (nil checks, bounds checks); plain `and`/`or` are not guaranteed to short-circuit.
- Money in `Currency` or integer minor units, never `Single`/`Double`; compare floats with an epsilon, never `=`.
- Build strings in a loop with `TStringBuilder`; `s := s + x` reallocates and copies the whole string every iteration.
- `string` is not one type across compilers or modes: in FPC its meaning follows `{$H}`/`-Sh` and is `ShortString` when that is off (objfpc and Delphi modes usually have it on), and in Delphi 2009+ `string` is `UnicodeString` (UTF-16). Convert explicitly (`UTF8Encode`, `UTF8Decode`, `TEncoding`) at every file, socket and database boundary.
- Sets are a 256-bit bitmap over an ordinal type — ideal for enum flags, wrong for anything larger.
- Avoid `with`: it hides which record is being written, and a new field with the same name silently captures the assignment.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Off-by-one on a 1-based static array | `ERangeError` with checks on, wrong neighbour data with checks off | size from the domain, index with `Low`/`High` |
| Dynamic array treated as 1-based | first element never written, last index raises | `SetLength(a, n)` gives `a[0]..a[n-1]` |
| Class instance never freed | memory grows per operation, heaptrc lists the allocation line | `try..finally Free` at every `Create` |
| Use after free / double free | access violation or corrupted heap at a later, unrelated point | `FreeAndNil`, and never keep a borrowed reference past the owner's scope |
| Method called on a nil reference | access violation at address 0, no useful frame | `Assigned(obj)` before the call; initialise fields in the constructor |
| `except` with an empty body | failure vanishes, caller sees a plausible wrong result | log `E.ClassName`/`E.Message` and `raise;` (bare re-raise) |
| `Create` outside `try..finally` | leak only on the exception path, so tests pass | allocate first, then enter `try` |
| `FillChar`/`Move` over a managed type | refcount destroyed; crash or leak at an unrelated `Free` | only on plain records and buffers; use `Finalize`/`SetLength` for managed fields |
| `Integer` is 32-bit on 64-bit targets | pointer or size truncated, wrong address | `NativeInt`/`PtrInt`/`SizeInt` for anything address-sized |
| `ShortString` truncation | values silently cut at 255 characters | `string`/`AnsiString`, and check `Length` before assigning to a fixed buffer |
| UTF-8 and UTF-16 mixed | mojibake, or text that grows on each round trip | explicit conversion at every boundary; never cast bytes to `string` |
| Integer overflow wraps | negative totals, absurd offsets | `-Co`, and `Int64` for accumulators |
| `/` used where integer division was meant | result is a float, comparisons and indexes break | `div` and `mod` for integers |
| `with` shadowing | wrong record's field updated | qualify the record, drop `with` |
| Interface implemented without refcounting | object freed while still referenced, or never freed | descend from `TInterfacedObject`, or implement `_AddRef`/`_Release` deliberately |
| `.dfm`/`.lfm` edited by hand | `Error reading ...` at form creation | edit in the IDE, or keep the resource and the unit in sync in one commit |
| `SetLength` inside a loop | quadratic build time on large data | grow geometrically, or preallocate `Length` |
| Float compared with `=` | branch never taken | compare with an epsilon |

## Debugging

Build with line info (`fpc -gl`, or Delphi's debug-information option) and with optimisations off while investigating; `-gl` alone is what makes gdb resolve unit and line. Attach with `gdb ./bin/hello` (or `gdb -p <pid>` for a running process), then `run`, `bt`, `frame N`, `info locals`, `p obj.Field`, `break unit1.pas:42`, `watch -l obj.FCount`.

- `-Cr -Co -Ci -Ct` convert silent corruption into an exception at the exact line. This is the highest-value flag set in the language; a range error with a line number beats an access violation with none.
- `-gh` (heaptrc) prints every unfreed block with its allocation line at exit; `HEAPTRC="log=heap.log nohalt"` redirects it and lets the program continue past a heap error.
- `break fpc_raiseexception` in gdb stops at every raise, which is how you get a stack for an exception the program later swallows.
- `-Sa` enables `Assert(cond, 'msg')`; assertions are compiled out without it, so a green build proves nothing about them.
- `-gl` plus the `lineinfo` unit turns a bare runtime error number into a unit/line backtrace; without it a crash reports only `Runtime error 216`.
- In the IDE, turn on language-exception notification in the debugger options, otherwise the debugger only stops on access violations and you never see the `raise` that started it.
- `gdb -batch -ex run -ex bt ./bin/hello` gives a stack in CI logs, where nobody can open an interactive session.
- `watch -l obj.FCount` (a data breakpoint) is how you find the statement that overwrites a field, when the crash happens long after the write.

A stack trace here tells you the unit and line of the fault, not the owner of the object — so the frame above the fault is usually where the wrong lifetime was decided. The three tells: an access violation at address 0 or at a small constant means a nil or freed object reference; a runtime error 201/215 at a line that looks correct means a bounds or overflow problem one statement earlier; a crash inside `Free` or `_LStrClr` means memory was corrupted earlier, usually by `FillChar`, `Move` or an off-by-one write, and gdb's `bt` will not name the real culprit.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Fatal: Can't find unit X used by Y` | unit not on the search path, or not compiled | add `-Fu<dir>`, or add the package to the project |
| `Error: Identifier not found "X"` | not in scope: missing `uses`, wrong unit, or declared later in the same unit | add the unit to `uses`, check `interface` vs `implementation` |
| `Error: Incompatible types: got "LongInt" expected "PChar"` | string/pointer mismatch at an API boundary | convert explicitly (`PChar(s)`, `StrPas`, `AnsiString`) |
| `Error: Forward declaration not solved "X"` | `implementation` signature differs from the `interface` one | make the parameter list identical |
| `Runtime error 201` | range check failed: an index or subrange out of bounds | the index expression, one statement up |
| `Runtime error 202` | stack overflow: unbounded recursion, or a huge local record | convert to a loop; check for a record passed by value |
| `Runtime error 203` | heap overflow: allocation failed or heap corrupted | check `SetLength` sizes, then heaptrc |
| `Runtime error 204` | invalid pointer operation: freeing something not on the heap, or a double free | `FreeAndNil`, one owner per object |
| `Runtime error 207` | invalid floating-point operation (0/0, `Sqrt(-1)`) | guard the operands |
| `Runtime error 211` | abstract error: calling an abstract method | the descendant forgot to override it |
| `Runtime error 216` | general protection fault, usually a nil dereference | `Assigned`, then gdb `bt` |
| `Runtime error 217` | unhandled exception reached the top | add a handler that logs `E.ClassName` and re-raises |
| `EAccessViolation` / `EInvalidPointer` | nil or dangling object reference | rebuild with `-gl -Cr`, run under gdb, check lifetimes |
| `EConvertError: ... is not a valid integer value` | `StrToInt` on unvalidated input | `TryStrToInt`, or validate first |

## Performance

Cost lives in string work, heap churn and property access, not in arithmetic. A property read is a function call, `Format` walks a format string with a `TVarRec` array, `TStringList.IndexOf` is a linear scan, and every `SetLength` growth copies. A database round trip or a VCL repaint will dominate all of it.

Measure first:

- `fpc -pg` plus `gprof` for a flat profile of a console program.
- The Delphi Sampling Profiler for a real application, because it does not need a special build.
- `-gh` (heaptrc) for allocation counts: the count per operation tells you whether the cost is allocation or computation.
- `TStopwatch`/`GetTickCount64` around the suspect loop, as a sanity check on the profiler.
- `-O2` off while measuring and on while confirming: optimisations can move the hot line.

Wins, in order:

1. A better algorithm or a better query — the fastest loop is the one not run.
2. `TStringBuilder` instead of `+` in a loop; `s := s + x` reallocates and copies the prefix.
3. Stop creating and freeing objects per iteration: reuse one instance, pool them, or make the type a record.
4. `const` on record and string parameters, to remove the copy at every call.
5. Cache a property read in a local: `for i := 0 to List.Count - 1` re-reads `Count` through a getter each pass.
6. Preallocate dynamic arrays with one `SetLength` instead of growing inside the loop.
7. Replace `Format` and `FloatToStr` in hot paths with the narrowest conversion that works.
8. `-O2`/`-O3` and whole-program optimisation at release, after the first seven.

The waste of time: hand-unrolling loops and rewriting `if` chains as `case` for speed. The compiler already emits a jump table for an ordinal `case`, and the profile almost never points at the branch — it points at the allocation or the string copy.

## Security

- SQL built by concatenation into `Query.SQL.Text` gives injection. Use parameters (`ParamByName(...).AsString`) and never interpolate identifiers.
- Length taken from input into `StrPCopy`, `StrLCopy`, `Move` or `CopyMemory` gives a buffer overflow. Bound every copy by the real destination size and prefer `SetLength` plus a checked `Move`.
- `TReader.ReadComponent` or `ReadComponentRes` on untrusted data instantiates the class names in the stream. Never stream objects from an untrusted source; parse a plain format instead.
- Certificate verification switched off — an empty `VerifyMode` on the SSL IO handler (`TIdSSLIOHandlerSocketOpenSSL`), or an `OnVerifyPeer` handler that always returns true — turns TLS into plaintext. Keep verification on and fix the certificate, not the check.
- File paths built from user input in `TFile.ReadAllText`, `AssignFile` or `TFileStream` give arbitrary read and write. Canonicalise the path and confirm it stays under the intended root.
- `Random`/`RandomRange` are not cryptographic. Use the OS CSPRNG (`BCryptGenRandom` on Windows, `/dev/urandom` elsewhere) for tokens, session ids and password resets.
- `LoadLibrary('foo.dll')` with a bare name is a DLL-hijack path on Windows. Load by full path from a directory only the installer can write.
- Returning `E.Message` or a stack trace to the client leaks SQL, paths and table names. Log it, return a generic message and a correlation id.

## Review checklist

1. Every `Create` is inside `try..finally Free`, including on the early-return paths.
2. Every array index is derived from `Low`/`High`/`Length`, and no code assumes 1-based or 0-based without a comment.
3. Every `except` either logs and re-raises, or handles a specific exception class by name.
4. Debug builds carry range and overflow checks; the release build is the only one that does not.
5. Anything address-sized is `NativeInt`/`PtrInt`, not `Integer`.
6. Every string crossing a file, socket, database or API boundary is converted explicitly, not cast.
7. Money and quantities are `Currency` or integer minor units.
8. `Assigned` is checked before a method call through a reference that can be nil.
9. No `with` block, no `FillChar`/`Move` on a record with managed fields.
10. Interface implementations descend from `TInterfacedObject` or implement refcounting on purpose.
11. `.dfm`/`.lfm` changes are in the same commit as the unit change that matches them.
12. String building inside a loop uses `TStringBuilder`.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://docwiki.embarcadero.com/RADStudio/en/Delphi_Language_Guide](https://docwiki.embarcadero.com/RADStudio/en/Delphi_Language_Guide)
