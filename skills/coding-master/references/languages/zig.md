# Zig

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative systems language; explicit integer widths, optionals, error unions, tagged unions; comptime instead of templates or macros |
| Runtime or VM | None: no GC, no exceptions, no runtime; a panic handler and nothing else |
| Package and build tool | `zig build` driven by `build.zig` and `build.zig.zon`; dependencies are content-addressed, there is no central registry |
| Test runner | `zig test file.zig` and `zig build test`, running `test` blocks declared inside any source file |
| Linter | the compiler itself; `zig ast-check` for parse-only validation |
| Formatter | `zig fmt`, built in and not configurable |
| Debugger | `gdb` or `lldb` on a `-Doptimize=Debug` build |
| Profiler | no bundled profiler: `perf record`, Instruments, or Tracy against the binary |

## Snapshot

Zig is a compiled systems language with manual memory management: nothing allocates unless you pass it a `std.mem.Allocator`, and nothing frees unless you call `deinit` or leave a `defer` behind. Its type system is explicit about cost — integers have exact bit widths, overflow is a panic in safe modes and undefined behaviour in fast modes, nullable values are `?T` and failures are error unions `!T` rather than exceptions. Metaprogramming is comptime: types are values, generics are functions returning types, and `inline`/`comptime` parameters generate specialised code without a separate macro language. Since 0.16 all I/O goes through a `std.Io` interface passed in explicitly, so `main` takes a `std.process.Init` bundling `io`, a general-purpose allocator, an arena, arguments and the environment; `Io.Threaded` is the default implementation and `Io.Evented` (M:N green threads) is still experimental. `zig build` produces a single static binary, and cross-compilation to any supported target is a flag, not a toolchain install. It is used today for C libraries and language toolchains (Bun's HTTP stack, TigerBeetle's database, Zig itself), embedded and firmware work, WASM, and as a drop-in replacement for `cc`.

## Project structure

```
build.zig                  build graph: exe, lib, test step, options, install prefix
build.zig.zon              manifest: name, version, fingerprint, dependency hashes
src/main.zig               entry point; main may take std.process.Init for io/args/env
src/root.zig               library root: the module other code imports and re-exports
src/<module>.zig           one file per concern; every file is a struct, not a namespace
src/<module>/<part>.zig    sub-files of a module, imported explicitly by the parent
src/<module>.zig test blocks  unit tests live in the file they test
tests/integration.zig      integration tests wired as their own build step
zig-out/bin/<exe>          install prefix written by zig build
.zig-cache/                build cache and fetched packages; never commit
```

Beginners treat directories as namespaces: Zig has none, every `.zig` file is a struct and every subdirectory must be reached through an explicit `@import`, so a `src/models/` folder with no root file is unreachable. The second mistake is putting the program in `main.zig` instead of a `root.zig` library, which leaves nothing importable by tests or by a second binary. The third is hand-editing `build.zig.zon` to add a dependency instead of `zig fetch --save`, which produces a hash the compiler rejects.

## Toolchain

```bash
# create
zig init                  # scaffolds build.zig, build.zig.zon, src/main.zig, src/root.zig
zig version
zig env                   # resolved lib dir, cache dirs, target, global paths

# dependencies
zig fetch --save git+https://github.com/ziglibs/known-folders#<tag-or-commit>
zig fetch --save https://example.com/pkg.tar.gz
zig build --summary all   # every step, every dependency, timings

# build and run
zig build                              # Debug by default
zig build -Doptimize=ReleaseSafe
zig build run -- arg1 arg2
zig build-exe src/main.zig -O ReleaseFast -femit-bin=zig-out/bin/app
zig build -fincremental --watch        # incremental rebuild loop (0.16+)

# test
zig test src/parse.zig                      # runs the test blocks in one file
zig build test --summary all                # the test step from build.zig
zig build test -Doptimize=ReleaseSafe       # optimised but still checked
zig test src/parse.zig --test-filter "overflow"

# format, lint, type-check
zig fmt .                 # format every .zig file under the current directory
zig fmt --check .
zig ast-check src/main.zig
zig build --multiline-errors   # readable comptime error chains (0.16+)
zig build                      # the build IS the type check; there is no separate pass

# package and ship
zig build -Doptimize=ReleaseSmall -Dtarget=x86_64-linux-musl
zig build -Dtarget=aarch64-macos
zig cc -O2 file.c -o out        # drop-in C compiler, same cross targets
zig ar / zig ranlib / zig objcopy   # bundled llvm tools for archive and symbol work

# debug and profile
zig build -Doptimize=Debug && gdb ./zig-out/bin/app
lldb ./zig-out/bin/app
zig build-exe src/main.zig -O Debug -freference-trace=10   # show comptime instantiation chain
perf record -g ./zig-out/bin/app && perf report
```

## Idioms that matter

- Take `allocator: std.mem.Allocator` as a parameter on anything that allocates, and never reach for a global heap. The signature then tells a reviewer who is responsible for freeing, and lets a test swap in `std.testing.allocator` to catch leaks.
- `defer` on the line after acquiring, `errdefer` for the cleanup that must only run on the failure path. `defer x.deinit()` at the bottom of a function silently leaks on every early `return error`.
- Return error unions and propagate with `try`; handle with `catch |err| switch (err)` when the caller must distinguish cases. Define a named error set per module so callers can see what can fail instead of `anyerror`, and treat errors as data: there is no unwinding, so a half-updated struct stays half-updated unless you wrote the `errdefer`.
- Use comptime instead of runtime dispatch: `fn max(comptime T: type, a: T, b: T) T` and `inline for` over a tuple generate specialised code with no vtable and no boxing. Keep comptime blocks total and cheap — types, sizes and lookups — because every comptime loop runs inside the compiler against the branch quota.
- Model state with tagged unions and `switch` with capture: `switch (msg) { .ping => |p| ..., .close => |c| ... }`. The compiler then refuses to let you read a field of the wrong variant.
- Use `?T` with `orelse`, `if (x) |v|`, or `while (it.next()) |item|`. `.?,` unwrap is a panic waiting for the one path you did not test.
- Text is `[]const u8`. C interop is `[*:0]const u8` or `[:0]const u8`, converted with `std.mem.span` on the way in and `std.mem.sliceTo` on the way out — never cast between them.
- Choose the allocator by lifetime, not by habit: an arena per request or per parse tree makes every free a no-op and turns leak hunting into one `deinit`; `std.testing.allocator` in tests; `std.heap.smp_allocator` for a general multithreaded program.
- Since 0.16, anything that can block or return a different answer each time takes `io: std.Io`: files, sockets, clocks, sleeps, randomness, task spawning. Pass it down like an allocator, and take `init.io` from `main`.
- Overflow is checked in Debug and ReleaseSafe and undefined in ReleaseFast: use `+%`, `-%`, `*%` when wrapping is intended and `std.math.add`/`mul` when it must be detected.
- Use `std.debug.assert` for invariants that must hold in Debug (it compiles away in ReleaseFast) and explicit `return error.Invalid` for input validation that must survive in release.
- Prefer `std.ArrayList` (unmanaged since 0.15) and pass the allocator per call; keep the buffer and the allocator in the same scope so ownership stays obvious.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Allocation without `defer deinit` | memory grows steadily; `std.testing.allocator` reports leaks | `defer list.deinit(allocator)` right after init |
| Allocator mismatch on free | corruption or a crash inside the allocator | free with the same allocator value you allocated with; never a global |
| Use after free | wrong data with no panic in ReleaseFast, segfault in Debug | reproduce in Debug; keep lifetimes in one scope; valgrind the binary |
| Ignoring an error union with an empty `catch {}` | silent failure, empty result, no log line | `try`, or `catch` that logs and re-returns the error |
| Forgetting to flush a buffered writer | program produces no output at all | `try writer.flush()` (or `defer writer.flush() catch {}`) after the last write |
| Using `std.debug.print` for program output | output missing when piped, interleaved with stderr | use an `Io.File.Writer` on stdout for real output; debug.print is for diagnostics |
| Unchecked runtime index | `panic: index out of bounds` in safe builds, OOB read in fast builds | validate at the boundary, use `std.math.cast` for narrowing |
| Integer overflow | `panic: integer overflow` in safe builds, wrap in fast builds | widen the type, or use `+%`/`std.math.mul` deliberately |
| `.?` on a null optional | `panic: attempt to use null value` | `orelse`, an `if` capture, or return an error instead |
| `unreachable` on a reachable path | UB in ReleaseFast, panic in Debug | prove it in a comment or return an error instead |
| Returning a pointer to a local | dangling pointer, silent corruption | return by value, or have the caller pass the buffer |
| Comptime evaluation blowup | `evaluation exceeded 1000 backwards branches`, hangs the compiler | bound the loop, add `@setEvalBranchQuota`, or move work to runtime |
| C string and slice confusion | garbage bytes or overrun past the buffer | `std.mem.span` / `std.mem.sliceTo`; keep sentinel types distinct |
| `@ptrCast` without alignment check | `incorrect alignment` panic or UB | `@alignCast` and check `@alignOf` at the boundary |
| Uninitialised `undefined` read | nondeterministic values, flaky tests | initialise, or use `std.mem.zeroes` when zero is meaningful |
| Data race on shared state | nondeterministic corruption, no diagnostic | one owner per object; `std.Thread.Mutex`; `std.atomic` for counters |
| Oversized error sets | binary bloat, slower error paths | declare the error set you actually return |
| Packed struct layout mismatch with C | fields read at wrong offsets | match `extern struct` and `@sizeOf` with a C `static_assert` |
| Formatting into a fixed buffer | `error.NoSpaceLeft`, or silently truncated output | size the buffer with `std.fmt.count`, or use `std.Io.Writer.Allocating` |
| Copying a struct that owns a slice | double free, or a free of a stale pointer | make one owner explicit: pass by pointer, or have `deinit` null the slice |

## Debugging

Attach with `zig build -Doptimize=Debug` (or `-O Debug` for `zig build-exe`) so symbols and safety checks exist, then `gdb ./zig-out/bin/app` or `lldb ./zig-out/bin/app`; `break src/main.zig:42`, `run`, `bt`, `frame 1`, `p x` are the same commands you would use on C. `@breakpoint()` in source is an unconditional trap that drops you into the debugger at exactly that line, which is faster than guessing a breakpoint location in generated code. `zig build-exe ... -freference-trace=10` prints the comptime instantiation chain, which is the only way to understand a type error inside a generic.

A Zig panic reads: `thread 1234 panic: integer overflow`, then a stack trace of `file.zig:line:col: 0xADDR in functionName (module)`, then `???:?:?: 0xADDR in ??? (???)` for frames without symbols. The first line is the classification, the second is the exact expression that trapped, and the `???` frames below it are usually libc or a function pointer with no debug info — read upward from the first named frame, not downward. In a ReleaseFast build there is no trace at all: a crash is a raw SIGSEGV and wrong values are silent, which is the signal to rebuild in ReleaseSafe before investigating.

- `zig build test -Doptimize=ReleaseSafe`: converts silent UB and overflow into panics while keeping optimisation on, so timing-dependent bugs still reproduce.
- `std.debug.print("x={d} y={s}\n", .{x, y})` writes to stderr, needs no `io`, and is not buffered — the fastest instrumentation that survives release builds.
- `std.testing.expectEqualDeep` and `std.testing.expectEqualSlices` print both values on failure; hand-rolled `if (a != b) return error.TestFailed` tells you nothing.
- `std.testing.allocator` fails the test on any leak or double free, with the allocation's stack trace. Use it in every test that allocates.
- `std.debug.dumpStackTrace` and `@errorReturnTrace()` show where an error came from when the error value itself carries no context.
- `valgrind ./zig-out/bin/app` works on Zig binaries built for Linux and catches use-after-free that the safety checks cannot see.
- `perf record -g ./zig-out/bin/app` then `perf report`: without a profiler in the toolchain, `perf` is the default answer on Linux, Instruments on macOS.

Three tells that identify the usual culprit:

- Wrong values with no panic, in a build made with `-O ReleaseFast`, means undefined behaviour — the code is fine in Debug because safety checks were catching the bug. Rebuild ReleaseSafe and the panic will name the line.
- A panic whose trace starts inside `std.mem.copyForwards` or an allocator frame, with `???:?:?` above it, means you passed a stale or wrongly-sized slice: the memory was freed, or the length does not match the allocation.
- `error: unable to resolve comptime value` or a branch-quota error means a runtime value reached a comptime context — look for a missing `comptime` parameter, a field read in a type expression, or a loop that never terminates at compile time.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `error: expected type 'T', found 'U'` | no implicit coercion exists between the two types | convert explicitly; Zig never narrows or converts silently |
| `error: unused local variable` / `unused function parameter` | an unused binding is a compile error | use it, or discard with `_ = x;` |
| `error: error union is ignored` | a `!T` result was thrown away | `try`, `catch`, or `_ = f() catch ...` |
| `error: value of type 'T' ignored` | a non-void expression was evaluated for nothing | assign it, `_ = expr`, or delete the statement |
| `error: unable to resolve comptime value` | a runtime value is used where a comptime value is required | make it `comptime`, or move the expression to runtime |
| `error: evaluation exceeded 1000 backwards branches` | comptime loop or recursion did not terminate in budget | bound the loop, or raise `@setEvalBranchQuota` |
| `error: struct 'X' has no member named 'y'` | typo, wrong import, or a field added in a different version | check the struct definition and the imported version |
| `error: expected tuple or struct argument, found T` | format arguments were passed bare instead of as a tuple | `std.debug.print("{d}\n", .{x})` — note the `.{ }` |
| `error: dependency loop detected` | two files or types depend on each other at comptime | break the cycle by moving the shared type into a third file |
| `error: access of union field 'a' while field 'b' is active` | reading a tagged union without switching on the tag | switch on the tag and capture the payload in the arm |
| `panic: index out of bounds: index 5, len 4` | runtime index past the slice length | check the length, or use `std.math.cast` for the index type |
| `panic: integer overflow` | arithmetic exceeded the type's range in a checked build | widen the type, or use `+%`/`std.math.mul` |
| `panic: attempt to use null value` | `.?,` on an optional that was null | `orelse`, an `if` capture, or an explicit error return |
| `panic: reached unreachable code` | a path you asserted impossible was taken | find the violated invariant; return an error instead |
| `error: root source file struct has no member named 'main'` | the file you compiled is not a program root | pass the file with `pub fn main`, or build the library root |

## Performance

Cost lives in three places: allocation and deallocation, memory layout and cache misses, and safety checks that you left on in a hot loop. Measure with `perf record -g` (Linux) or Instruments (macOS) on a `-O ReleaseFast` binary, compare against `-O ReleaseSafe` to see what the checks cost, and check `@sizeOf`/`@alignOf` on the structs in the hot loop before touching the algorithm. Use `zig build test -Doptimize=ReleaseFast` only for benchmarks, never for correctness.

1. Replace per-item allocation with an arena per request, batch or parse: one `deinit` for the whole tree, and `free` stops appearing in the profile.
2. Switch hot loops to allocation-free paths: fixed buffers, `std.ArrayList` with `ensureTotalCapacity` once, `std.Io.Writer.fixed` for formatting into a stack buffer.
3. Fix the layout: `std.MultiArrayList` for struct-of-arrays, reorder fields largest to smallest, and prefer `[]T` of values over `[]*T` — the cache is the bottleneck long before the ALU is.
4. Remove dispatch: a `switch` on a tag compiles to a jump table, an interface-style vtable does not inline; `comptime` specialisation of the inner loop removes the branch entirely.
5. Vectorise the obvious loops with `@Vector` and let the backend pick instructions, and pass `-mcpu=native` for a binary that only runs on your target.
6. Build small and single-threaded where it applies: `-fsingle-threaded` drops atomic operations and TLS overhead; `-fstrip` cuts binary size and load time.
7. Turn down what you do not need: `@setRuntimeSafety(false)` in a proven-internal loop, and `ReleaseSmall` for size-bound targets such as WASM or firmware.

The common waste of time is sprinkling `inline` on every function and hand-unrolling loops before the allocator pattern is fixed. The profile usually shows allocation and memory traffic, not call overhead; forcing inlining then costs I-cache and compile time while the real cost stays. Fix ownership and layout first, and re-measure before adding a single `inline`.

## Security

- Length arithmetic on untrusted input overflows and allocates a buffer far smaller than the copy that follows. Use `std.math.mul` and `std.math.add` for every size computation from a header field, and validate the result against a hard cap.
- Indexing with an attacker-controlled value panics in safe builds and writes out of bounds in ReleaseFast. Use `std.math.cast` for narrowing and check bounds at the parse boundary, not at every use.
- `std.mem.span` on a C string assumes a terminating NUL; a truncated or hostile buffer walks off the end. Use `std.mem.sliceTo(buf, 0)` with a known length, or a bounded copy.
- `@ptrCast` and `@alignCast` on network or file bytes is type confusion waiting to happen. Deserialise field by field with `std.mem.readInt` and an explicit endianness, and keep `extern` layouts for C interop only.
- Seeding randomness from the clock is predictable. `std.crypto.random` is the CSPRNG; `std.Random.DefaultPrng` is fast and not cryptographic — never for tokens, keys, or nonces.
- A protocol length field trusted without a cap lets one packet allocate gigabytes. Bound every allocation derived from input, prefer streaming with a fixed buffer, and reject oversized frames before allocating.
- Short writes and interrupted syscalls corrupt streams. Use `writeAll`/`writeStreamingAll` semantics rather than a single `write`, and retry on `error.Interrupted`.
- `@setRuntimeSafety(false)` applied broadly disables bounds and overflow checks in code that may still see hostile input. Scope it to a proven-internal loop and comment why.

## Review checklist

1. Every allocation has a matching `defer deinit` with the same allocator, and every test uses `std.testing.allocator`.
2. Every error union is handled with `try`, `catch`, or an explicit return; no `catch {}` without a log line.
3. Tests exist in the file they test, and `zig build test -Doptimize=ReleaseSafe` passes as well as Debug.
4. No `unreachable`, `.?.`, or `@ptrCast` without a comment proving why it cannot fail.
5. Integer arithmetic from external input uses checked `std.math` helpers; wrapping operators only where wrapping is intended.
6. Slices crossing a boundary are length-validated; C strings converted with `std.mem.span`/`sliceTo`, never cast.
7. `io` and `allocator` are parameters, not globals; nothing in the library layer touches stdout directly.
8. `zig fmt --check .` is clean and `build.zig` still has a working `test` step.
9. Structs shared with C are `extern` with matching `@sizeOf`; packed structs have an asserted layout.
10. Shared mutable state has a mutex or atomics, and the ownership rule is written in a comment.
11. Error sets are narrow and named, not `anyerror`, so callers can switch exhaustively.
12. Release builds of the binary are exercised in CI, not only Debug builds.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://ziglang.org/documentation/](https://ziglang.org/documentation/)
