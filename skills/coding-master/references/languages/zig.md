# Zig

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative systems language; explicit integer widths, optionals (`?T`), error unions (`!T`), tagged unions; comptime instead of templates or macros |
| Runtime or VM | None. No GC, no exceptions, no hidden allocation; a panic handler and nothing else |
| Current stable (Dec 2026) | 0.17.1, released 2 November 2026; 0.17.0 on 2 October 2026, 0.16.0 on 14 April 2026. Pre-1.0, no 1.0 date announced |
| Package and build tool | `zig build`, driven by `build.zig` and `build.zig.zon`; dependencies are content-addressed tarballs fetched by hash, with no central registry |
| Test runner | `zig test file.zig` and `zig build test`, running `test` blocks declared in any source file |
| Linter | The compiler itself; `zig ast-check` for parse-only validation; `zig fmt --check` for style |
| Formatter | `zig fmt`, built in and deliberately not configurable |
| Debugger | `gdb` or `lldb` on a `-Doptimize=Debug` build; `@breakpoint()` to trap at a line |
| Profiler | No bundled profiler: `perf record`, Instruments, Tracy or `-femit-asm` plus counters |
| Release cadence | Roughly two to three releases a year, each with breaking changes to the standard library and build API; pin a version per project |
| Where it is used | C libraries and language toolchains (Bun's HTTP stack, TigerBeetle's database, the Zig compiler itself), embedded and firmware work, WASM, and `zig cc` as a cross-compiling C compiler |
| Source files | `.zig`; `build.zig`, `build.zig.zon`; every file is a struct, there are no namespaces |

## Snapshot

Zig is a compiled systems language with manual memory management. Nothing allocates unless you pass it a `std.mem.Allocator`, and nothing frees unless you call `deinit` or leave a `defer` behind. The type system is explicit about cost: integers have exact bit widths, overflow is a panic in safe modes and undefined behaviour in fast modes, nullable values are `?T`, and failure is an error union `!T` rather than an exception.

Metaprogramming is comptime. Types are values, generics are functions that return types, and `inline`/`comptime` parameters generate specialised code with no separate macro language and no preprocessor. That single mechanism replaces templates, `#define`, and most of what other languages do with reflection at runtime.

Since 0.16 (April 2026) all I/O goes through a `std.Io` interface passed in explicitly: anything that can block or return a different answer each time is owned by the interface — files, sockets, clocks, sleeps, randomness, task spawning. `main` can take a `std.process.Init` ("juicy main") bundling `io`, a general-purpose allocator, a process-lifetime arena, the environment map and the arguments, which also removes `std.os.environ` as global state. `Io.Threaded` is the default implementation; `Io.Evented` (M:N green threads) is still experimental, with `Io.Uring`, `Io.Kqueue` and `Io.Dispatch` as proof-of-concept backends.

`zig build` produces a single static binary by default, and cross-compilation to any supported target is a flag rather than a toolchain install — `zig build -Dtarget=aarch64-linux-musl` works on a fresh machine with no SDKs.

The honest caveat: the language is still pre-1.0, and 0.15 and 0.16 both rewrote large parts of the standard library (the writer/reader interfaces, then `std.Io`). Code written for 0.13 does not compile on 0.17 without work. Pin the version, and treat "upgrade Zig" as a scheduled task with a diff.

## History and versions

- **0.11 (2023)** through **0.13 (June 2024)** established the modern shape: `@import("std")`, `b.addExecutable`, `std.ArrayList` with an allocator, and the `@`-builtin family (`@intCast`, `@ptrCast`, `@memcpy`). 0.13 is still what many third-party projects pin, which matters when you read their build scripts.
- **0.14 (March 2025)** moved `build.zig` to the `root_module` form, made `.name` in `build.zig.zon` an enum literal and required a `fingerprint`.
- **0.15 (August 2025)** replaced the old writer/reader interfaces with `std.Io.Writer`/`std.Io.Reader`, and made `std.ArrayList` unmanaged — the allocator is passed per call, not stored.
- **0.16 (April 2026)** made I/O an interface (`std.Io`), introduced `std.process.Init` as the `main` parameter, moved arguments and environment out of globals, and added `std.testing.io`. This is the release that breaks most pre-0.16 code.
- **0.17 (October 2026)** and **0.17.1 (November 2026)** are the current stable line; `master` is `0.18.0-dev`.

Read the release notes for the version you compile with before copying an example from a blog post — half the Zig material online predates 0.15. Pin the compiler in CI, and run upgrades as a branch: `zig build` fails loudly and `-freference-trace` names the instantiation that broke.

## Language tour

```zig
const std = @import("std");

const Summary = struct { rows: u64 = 0, total: i64 = 0 };

const AmountError = error{ Empty, InvalidDigit, Overflow };

fn parseCents(text: []const u8) AmountError!i64 {
    if (text.len == 0) return error.Empty;
    return std.fmt.parseInt(i64, text, 10) catch |err| switch (err) {
        error.Overflow => error.Overflow,
        else => error.InvalidDigit,
    };
}

pub fn main(init: std.process.Init) !void {
    const arena = init.arena.allocator();
    const io = init.io;
    const args = try init.minimal.args.toSlice(arena);

    var summary: Summary = .{};
    for (args[1..]) |arg| {
        const cents = parseCents(arg) catch |err| {
            std.log.err("bad amount {s}: {s}", .{ arg, @errorName(err) });
            continue;
        };
        summary.rows += 1;
        summary.total += cents;
    }

    var buf: [64]u8 = undefined;
    const line = try std.fmt.bufPrint(&buf, "rows={d} total={d}.{d:0>2}\n", .{
        summary.rows,
        @divTrunc(summary.total, 100),
        @mod(@abs(summary.total), 100),
    });
    try std.Io.File.stdout().writeStreamingAll(io, line);
}
```

What to notice: `main` may take `std.process.Init` or `Init.Minimal` or nothing; `!void` means the error set is inferred and `try` propagates it; `catch |err| switch (err)` handles a named error set exhaustively; `var summary: Summary = .{}` uses the field defaults; `bufPrint` into a fixed buffer returns `error.NoSpaceLeft` rather than allocating; and the writer takes `io` because in 0.16+ nothing can block without one.

Types, in the order they shape a design:

- **Integers carry their width and signedness**: `u8`, `i32`, `usize`, `u7`. `@intCast`, `@truncate` and `@intFromFloat` are explicit; there is no implicit narrowing or widening, which is why `@as(u16, x)` appears everywhere.
- **`?T`** is an optional. `if (x) |v| ...`, `orelse`, and `while (it.next()) |item|` are the ways to get the value out. `.?.` is an assertion that panics.
- **`!T`** is an error union. `try`, `catch`, `errdefer` and `if (f()) |v| else |err|` are the whole vocabulary. There is no unwinding: a half-updated struct stays half-updated unless you wrote the `errdefer`.
- **Tagged unions** model state: `switch (msg) { .ping => |p| ..., .close => |c| ... }`, and the compiler refuses to let you read a field of the wrong variant.
- **Slices are pointer plus length** (`[]T`, `[]const u8`); arrays are values (`[4]u8`); a sentinel-terminated pointer is `[*:0]const u8` and a sentinel-terminated slice is `[:0]const u8`. These four are not interchangeable, and `std.mem.span`/`std.mem.sliceTo` are how you convert.
- **`extern struct`** has C layout, **`packed struct`** has bit-level layout, and a plain `struct` has whatever layout Zig likes — never hand one to C.
- **No namespaces**: every `.zig` file is an implicit struct, `pub` decides visibility, and a subdirectory is only reachable through an explicit `@import`.

## Comptime

Comptime is the language's answer to generics, macros, `#ifdef` and code generation. A type is a value of type `type`, so a generic is a function returning a type:

```zig
const std = @import("std");

fn Vector(comptime T: type, comptime n: usize) type {
    return struct {
        data: [n]T,

        const Self = @This();

        pub fn zero() Self {
            return .{ .data = [_]T{0}**n };
        }

        pub fn dot(a: Self, b: Self) T {
            var acc: T = 0;
            inline for (0..n) |i| acc += a.data[i] * b.data[i];
            return acc;
        }
    };
}

test "3-D dot product" {
    const V3 = Vector(f32, 3);
    const a = V3{ .data = .{ 1, 2, 3 } };
    const b = V3{ .data = .{ 4, 5, 6 } };
    try std.testing.expectEqual(@as(f32, 32), V3.dot(a, b));
}
```

The parts that matter:

- **`inline for` unrolls at compile time**, so `dot` compiles to three multiply-adds with no loop and no bounds check. That is the whole performance argument for comptime specialisation.
- **`comptime` parameters are the API contract.** Anything read from a `comptime` parameter must be known at compile time; passing a runtime value there is `error: unable to resolve comptime value`.
- **`@typeInfo` reflects over types** (`@typeInfo(T).@"struct".fields`), which is how serialisers and formatters are written without a runtime reflection layer. The tag names changed in 0.14 to lower-case (`@"struct"`, `@"union"`, `@"enum"`).
- **`@Type`, `@FieldType`, `@typeName`, `@sizeOf`, `@alignOf`, `@offsetOf`** are the rest of the toolkit for building types in code.
- **The branch quota is real.** Comptime loops and recursion are limited to roughly 1000 backwards branches per evaluation; `error: evaluation exceeded 1000 backwards branches` means a loop did not terminate or is genuinely too big, and `@setEvalBranchQuota` raises it for the legitimate cases (large tables, parser generators).
- **`comptime var` inside a block** builds a value at compile time — tables, lookup arrays, dispatch switch arms — with no runtime initialisation at all.

The discipline: keep comptime total and cheap. Types, sizes, dispatch tables and static checks belong there; I/O, allocation and unbounded input do not. A comptime function that loops over user input is a compiler hang, and compiler hangs have no stack trace to read.

## Allocators and ownership

There is no global heap. Every allocation goes through a `std.mem.Allocator` value you were given, and the allocator you free with must be the one you allocated with.

```zig
const std = @import("std");

const Row = struct { name: []const u8, cents: i64 };

fn render(allocator: std.mem.Allocator, rows: []const Row) ![]u8 {
    const parts = try allocator.alloc([]const u8, rows.len);
    defer allocator.free(parts);
    for (rows, 0..) |row, i| {
        parts[i] = try std.fmt.allocPrint(allocator, "{s}: {d}", .{ row.name, row.cents });
    }
    return std.mem.join(allocator, "\n", parts);
}

test "render joins rows" {
    var arena_state = std.heap.ArenaAllocator.init(std.testing.allocator);
    defer arena_state.deinit();
    const arena = arena_state.allocator();

    const rows = [_]Row{
        .{ .name = "a", .cents = 125 },
        .{ .name = "b", .cents = -50 },
    };
    try std.testing.expectEqualStrings("a: 125\nb: -50", try render(arena, &rows));
}
```

Choose by lifetime, not by habit:

- **`std.heap.ArenaAllocator`** for a request, a parse tree, a frame — every free becomes a no-op and leak hunting becomes one `deinit`. This is the default answer for a program that does a burst of work and exits.
- **`std.heap.DebugAllocator`** (formerly `GeneralPurposeAllocator`) in debug builds: it detects double free, use-after-free and leaks, and prints a stack trace per leak.
- **`std.testing.allocator`** in tests: it fails the test on any leak, with the allocation's stack trace.
- **`std.heap.smp_allocator`** for a general multithreaded program; **`std.heap.FixedBufferAllocator`** for no-heap targets; **`std.heap.page_allocator`** only as a last resort, because every allocation becomes a syscall.
- **`std.ArrayList(T)` is unmanaged since 0.15**: `var list: std.ArrayList(u8) = .empty; defer list.deinit(gpa); try list.append(gpa, byte);` — the allocator is an argument, so the list has no hidden state and can be copied freely as long as one owner calls `deinit`.

Ownership rules that prevent most Zig bugs: one owner per allocation, `defer` on the line after acquisition, `errdefer` for cleanup that must run only on the failure path, and never return a pointer to a local. A function that allocates takes an allocator and documents who frees; a function that does not allocate takes no allocator, and the signature then tells a reviewer everything.

## Project structure

```text
build.zig                 build graph: exe, lib, test step, options, install prefix
build.zig.zon             manifest: name, version, fingerprint, minimum_zig_version, dependency hashes
src/main.zig              entry point; main may take std.process.Init for io/gpa/arena/args/env
src/root.zig              library root: what tests and other modules import
src/<module>.zig          one file per concern; every file is a struct, not a namespace
src/<module>/<part>.zig   sub-files of a module, imported explicitly by the parent
tests/integration.zig     integration tests wired as their own build step
zig-out/bin/<exe>         install prefix written by zig build
.zig-cache/               build cache and fetched packages; never commit
```

Beginners treat directories as namespaces. Zig has none: a `src/models/` folder with no root file is unreachable, and every subdirectory needs an explicit `@import`. The second mistake is putting the program in `main.zig` only, which leaves nothing importable by tests or by a second binary — put the logic in `root.zig` and let `main.zig` be twenty lines. The third is hand-editing `build.zig.zon` to add a dependency instead of `zig fetch --save`, which produces a hash the compiler rejects.

## Toolchain

```bash
# create
zig init                       # scaffolds build.zig, build.zig.zon, src/main.zig, src/root.zig
zig version
zig env                        # resolved lib dir, cache dirs, target, global paths

# dependencies
zig fetch --save git+https://github.com/ziglibs/known-folders#<commit>
zig fetch --save https://example.com/pkg.tar.gz
zig build --summary all        # every step, every dependency, timings

# build and run
zig build                                  # Debug by default
zig build -Doptimize=ReleaseSafe
zig build run -- arg1 arg2
zig build-exe src/main.zig -O ReleaseFast -femit-bin=zig-out/bin/app
zig build -Dtarget=aarch64-linux-musl      # cross-compile with no SDK installed

# test
zig test src/parse.zig                     # the test blocks in one file
zig build test --summary all
zig build test -Doptimize=ReleaseSafe      # optimised but still checked
zig test src/parse.zig --test-filter "overflow"

# format, lint, type-check
zig fmt .
zig fmt --check .
zig ast-check src/main.zig
zig build --multiline-errors               # readable comptime error chains
zig build                                 # the build IS the type check; there is no separate pass

# ship, and the C toolchain
zig build -Doptimize=ReleaseSmall -Dtarget=x86_64-linux-musl
zig cc -O2 file.c -o out                   # drop-in C compiler, same cross targets
zig translate-c header.h > header.zig
zig ar / zig ranlib / zig objcopy          # bundled LLVM tools

# debug and profile
zig build -Doptimize=Debug && gdb ./zig-out/bin/app
lldb ./zig-out/bin/app
zig build-exe src/main.zig -O Debug -freference-trace=10
perf record -g ./zig-out/bin/app && perf report
```

## The build system

`build.zig` is Zig code compiled and run by the build runner. It builds a DAG of steps, and the default step is *install*, which does nothing until the script adds something to it.

```zig
const std = @import("std");

pub fn build(b: *std.Build) void {
    const target = b.standardTargetOptions(.{});
    const optimize = b.standardOptimizeOption(.{});

    const exe = b.addExecutable(.{
        .name = "totals",
        .root_module = b.createModule(.{
            .root_source_file = b.path("src/main.zig"),
            .target = target,
            .optimize = optimize,
        }),
    });
    b.installArtifact(exe);

    const run_cmd = b.addRunArtifact(exe);
    run_cmd.step.dependOn(b.getInstallStep());
    run_cmd.addPassthruArgs();   // everything after `--`
    b.step("run", "Run the tool").dependOn(&run_cmd.step);

    const tests = b.addTest(.{
        .root_module = b.createModule(.{
            .root_source_file = b.path("src/root.zig"),
            .target = target,
            .optimize = optimize,
        }),
    });
    b.step("test", "Run unit tests").dependOn(&b.addRunArtifact(tests).step);
}
```

```zig
.{
    .name = .totals,
    .version = "0.1.0",
    .fingerprint = 0x0,             // zig build prints the value to paste here
    .minimum_zig_version = "0.17.0",
    .dependencies = .{
        .known_folders = .{
            .url = "git+https://github.com/ziglibs/known-folders#<commit>",
            .hash = "<the hash zig fetch --save prints>",
        },
    },
    .paths = .{ "build.zig", "build.zig.zon", "src" },
}
```

Points that cost people days:

- **`standardTargetOptions` and `standardOptimizeOption`** give you `-Dtarget=` and `-Doptimize=` for free. Do not invent your own `-Dos=` flag.
- **The `root_module` form is 0.14+**; older tutorials pass `root_source_file` directly to `addExecutable`, which no longer compiles. `zig init` on your version is the authoritative example.
- **`.name` in `build.zig.zon` is an enum literal** (`.totals`, not `"totals"`) and `fingerprint` is mandatory since 0.14. The fingerprint is a hash Zig derives from the package, so you cannot invent one: `0x0` fails with `error: invalid fingerprint: 0x0; if this is a new or forked package, use this value: 0x...` and you paste the value it prints.
- **`b.installArtifact(exe)` is what makes `zig build` produce anything.** A script without it builds nothing and reports success.
- **`b.step("name", "description")`** creates a named step; `zig build name` runs it. Wire tests with `addRunArtifact`, not `addTest` alone, or the tests compile and never run.
- **`b.args` no longer exists.** `run_cmd.addPassthruArgs()` forwards everything after `zig build run --` and marks the step as having side effects, so it is never cached.
- **`b.option(bool, "verbose", "...")`** exposes configuration to the command line; read it once at the top of `build`.
- **`.zig-cache` is disposable**, `zig-out` is the install prefix and is chosen by the *user* with `--prefix`, so the script must never hardcode output paths.

## Common tasks, with code

### A test that catches the bug it is named after

```zig
const std = @import("std");

pub const AmountError = error{ Empty, InvalidDigit, Overflow };

pub fn parsePort(text: []const u8) AmountError!u16 {
    if (text.len == 0) return error.Empty;
    return std.fmt.parseInt(u16, text, 10) catch |err| switch (err) {
        error.Overflow => error.Overflow,
        else => error.InvalidDigit,
    };
}

```

```zig
const std = @import("std");
const parse = @import("parse.zig");

test "parsePort rejects out of range" {
    try std.testing.expectError(error.Overflow, parse.parsePort("70000"));
    try std.testing.expectError(error.Empty, parse.parsePort(""));
    try std.testing.expectEqual(@as(u16, 8080), try parse.parsePort("8080"));
}

test "parsePort does not leak" {
    const port = try parse.parsePort("8080");
    try std.testing.expect(port > 0);
}
```

`std.testing.expectError` and `expectEqual` print both values on failure; a hand-rolled `if (a != b) return error.TestFailed` tells you nothing. Any test that allocates should use `std.testing.allocator`, which fails the test on a leak and prints the allocation site.

### C interop

```zig
const std = @import("std");

const Point = extern struct { x: f32, y: f32 };

export fn point_len2(p: *const Point) f32 {
    return p.x * p.x + p.y * p.y;
}

extern "c" fn puts(s: [*:0]const u8) c_int;

pub fn main() void {
    const p: Point = .{ .x = 3, .y = 4 };
    _ = point_len2(&p);
    _ = puts("from zig");
}
```

`export` publishes a C-ABI symbol, `extern` imports one, and `extern struct` guarantees C layout. For headers, `@cImport({ @cInclude("math.h"); })` translates at build time; `zig translate-c` shows the result when you need to know what a macro became.

### The idiom, before and after

```zig
// excerpt: gpa, value and writeIt come from the surrounding function
// before: failure is discarded, and the allocation may be leaked
const text = std.fmt.allocPrint(gpa, "{d}", .{value}) catch return;
writeIt(text);

// after: the error reaches the caller, and nothing is allocated
var buf: [24]u8 = undefined;                      // enough for any i64
const text = try std.fmt.bufPrint(&buf, "{d}", .{value});
try writeIt(text);
```

`bufPrint` returns `error.NoSpaceLeft` rather than overrunning, the `try` lets the caller decide what a failure means, and 24 bytes is a bound you can justify (`std.fmt.count` gives the exact size, but only when the arguments are comptime-known).

## Idioms that matter

- **Take `allocator: std.mem.Allocator` on anything that allocates, and never reach for a global heap.** The signature then tells a reviewer who frees, and a test can swap in `std.testing.allocator` to catch leaks.
- **`defer` on the line after acquiring, `errdefer` for cleanup that must only run on the failure path.** A `defer x.deinit()` at the bottom of a function silently leaks on every early `return error`.
- **Return narrow, named error sets** (`const ParseError = error{Empty, InvalidDigit, Overflow};`) rather than `anyerror`, so callers can `switch` exhaustively and the binary does not carry every error name.
- **Treat errors as data.** There is no unwinding, so a partially updated struct stays partially updated; `errdefer` is the only rollback you get.
- **Use comptime instead of runtime dispatch.** `fn max(comptime T: type, a: T, b: T) T` and `inline for` over a tuple generate specialised code with no vtable and no boxing — and the compiler can then inline through the whole call chain.
- **Model state with tagged unions and `switch` with capture.** The compiler then refuses to let you read a field of the wrong variant, which removes an entire class of "impossible" runtime states.
- **`?T` with `orelse`, `if (x) |v|`, or `while (it.next()) |item|`.** `.?.` is a panic waiting for the one path you did not test.
- **Text is `[]const u8`.** C interop is `[*:0]const u8` or `[:0]const u8`, converted with `std.mem.span` on the way in and `std.mem.sliceTo` on the way out — never a cast between them.
- **Overflow is checked in Debug and ReleaseSafe, undefined in ReleaseFast.** Use `+%`, `-%`, `*%` when wrapping is intended, and `std.math.add`/`std.math.mul` when it must be detected.
- **`std.debug.assert` for invariants that must hold in Debug** (it compiles away in ReleaseFast) and an explicit `return error.Invalid` for validation that must survive in release.
- **Pass `io: std.Io` down like an allocator** for anything that touches files, sockets, clocks or sleeps, and take `init.io` from `main`. A library that reaches for a global I/O implementation cannot be tested against a failing one.
- **Prefer `std.log` over `std.debug.print`** in library code: it is level-filtered, goes to stderr by default, and a program can install a different log function at startup.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Allocation without `defer deinit` | Memory grows steadily; `std.testing.allocator` reports leaks | `defer list.deinit(allocator)` immediately after init |
| Allocator mismatch on free | Corruption, or a crash inside the allocator | Free with the same allocator value you allocated with |
| Use after free | Wrong data with no panic in ReleaseFast, segfault in Debug | Reproduce in Debug; keep lifetimes in one scope; valgrind the binary |
| Forgetting to flush a buffered writer | The program produces no output at all | `try writer.flush()`, or `defer writer.flush() catch {}` after the last write |
| Using `std.debug.print` for program output | Output missing when piped, interleaved with stderr | Write to `std.Io.File.stdout()` through `io`; keep `debug.print` for diagnostics |
| Unchecked runtime index | `panic: index out of bounds` in safe builds, out-of-bounds read in fast builds | Validate at the boundary, `std.math.cast` for narrowing |
| Integer overflow | `panic: integer overflow` in safe builds, wrap in fast builds | Widen the type, or use `+%`/`std.math.mul` deliberately |
| `.?` on a null optional | `panic: attempt to use null value` | `orelse`, an `if` capture, or return an error |
| `unreachable` on a reachable path | UB in ReleaseFast, panic in Debug | Prove it in a comment, or return an error |
| Returning a pointer to a local | Dangling pointer, silent corruption | Return by value, or have the caller pass the buffer |
| Comptime evaluation blowup | `evaluation exceeded 1000 backwards branches`, compiler hangs | Bound the loop, `@setEvalBranchQuota`, or move the work to runtime |
| C string and slice confusion | Garbage bytes or a read past the buffer | `std.mem.span`/`std.mem.sliceTo`; keep sentinel types distinct |
| `@ptrCast` without an alignment check | `incorrect alignment` panic, or UB | `@alignCast` and check `@alignOf` at the boundary |
| Reading `undefined` | Nondeterministic values, flaky tests | Initialise, or `std.mem.zeroes` when zero is meaningful |
| Formatting into a fixed buffer | `error.NoSpaceLeft`, or truncated output | Size with `std.fmt.count`, or use an allocating writer |

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `error: expected type 'T', found 'U'` | No implicit coercion exists | Convert explicitly; Zig never narrows or converts silently |
| `error: unused local variable` / `unused function parameter` | An unused binding is a compile error | Use it, or discard with `_ = x;` |
| `error: error union is ignored` | A `!T` result was thrown away | `try`, `catch`, or `_ = f() catch ...` |
| `error: unable to resolve comptime value` | A runtime value is used where a comptime value is required | Make it `comptime`, or move the expression to runtime |
| `error: evaluation exceeded 1000 backwards branches` | A comptime loop or recursion did not terminate within budget | Bound the loop, or raise `@setEvalBranchQuota` |
| `error: binary operator '*' has whitespace on one side, but not the other` | Zig's whitespace-sensitive parsing rejects `a ** b` and `a *b` | Write `[_]T{0}**n` — the repetition operator binds without spaces |
| `error: expected tuple or struct argument, found T` | Format arguments passed bare instead of as a tuple | `std.debug.print("{d}\n", .{x})` — note the `.{ }` |
| `error: access of union field 'a' while field 'b' is active` | Reading a tagged union without switching on the tag | Switch on the tag and capture the payload in the arm |
| `panic: index out of bounds: index 5, len 4` | A runtime index past the slice length | Check the length, or `std.math.cast` for the index type |
| `panic: integer overflow` | Arithmetic exceeded the type's range in a checked build | Widen the type, or use `+%`/`std.math.mul` |
| `panic: attempt to use null value` | `.?.` on an optional that was null | `orelse`, an `if` capture, or an explicit error return |
| `error: root source file struct has no member named 'main'` | The file you compiled is not a program root | Pass the file with `pub fn main`, or build the library root |

## Debugging

Build with `-Doptimize=Debug` (or `-O Debug` for `zig build-exe`) so symbols and safety checks exist, then `gdb ./zig-out/bin/app` or `lldb ./zig-out/bin/app`; `break src/main.zig:42`, `run`, `bt`, `frame 1`, `p x` are the same commands as on C. `@breakpoint()` in source is an unconditional trap at exactly that line, which is faster than guessing a breakpoint in generated code. `-freference-trace=10` prints the comptime instantiation chain — the only practical way to read a type error inside a generic.

A panic reads `thread 1234 panic: integer overflow`, then `file.zig:line:col: 0xADDR in functionName (module)`, then `???:?:?: 0xADDR in ???` for frames without symbols. The second line is the expression that trapped; the `???` frames are usually libc — read upward from the first named frame. In a ReleaseFast build there is no trace at all: a crash is a raw SIGSEGV and wrong values are silent, which is the signal to rebuild with ReleaseSafe before investigating.

- `zig build test -Doptimize=ReleaseSafe` converts silent UB and overflow into panics while keeping optimisation on, so timing-dependent bugs still reproduce.
- `std.debug.print("x={d} y={s}\n", .{ x, y })` writes to stderr, needs no `io`, and is unbuffered — the fastest instrumentation that survives release builds.
- `std.testing.expectEqualDeep` and `expectEqualSlices` print both values on failure, which a hand-rolled comparison does not.
- `std.testing.allocator` fails a test on any leak or double free, with the allocation's stack trace.
- `@errorReturnTrace()` shows where an error came from when the value carries no context.
- `valgrind ./zig-out/bin/app` catches use-after-free that safety checks cannot see; `perf record -g` then `perf report` is the default profiler on Linux.

Three tells: wrong values with no panic in a `ReleaseFast` build means undefined behaviour that Debug was catching — rebuild ReleaseSafe and the panic names the line. A panic whose trace starts in `std.mem.copyForwards` or an allocator frame means a stale or wrongly sized slice. `error: unable to resolve comptime value` means a runtime value reached a comptime context — look for a missing `comptime` parameter, a field read in a type expression, or a loop that never terminates at compile time.

## Performance

Cost lives in three places: allocation and deallocation, memory layout and cache misses, and safety checks left on in a hot loop. Measure with `perf record -g` (Linux) or Instruments (macOS) on a `-O ReleaseFast` binary, compare against `-O ReleaseSafe` to price the checks, and check `@sizeOf`/`@alignOf` on the structs in the hot loop before touching the algorithm. Use `zig build test -Doptimize=ReleaseFast` for benchmarks only, never for correctness.

1. **Replace per-item allocation with an arena per request, batch or parse**: one `deinit` for the whole tree, and `free` stops appearing in the profile.
2. **Move hot loops to allocation-free paths**: fixed buffers, `ArrayList` with `ensureTotalCapacity` once, `std.fmt.bufPrint` into a stack buffer.
3. **Fix the layout**: `std.MultiArrayList` for struct-of-arrays, reorder fields largest to smallest, prefer `[]T` of values over `[]*T` — the cache is the bottleneck long before the ALU is.
4. **Remove dispatch**: a `switch` on a tag compiles to a jump table and inlines; an interface-style vtable does not. `comptime` specialisation of the inner loop removes the branch entirely.
5. **Vectorise the obvious loops with `@Vector`** and let the backend pick instructions; `-mcpu=native` when the binary only runs on your target.
6. **Build small**: `-fsingle-threaded` drops atomics and TLS overhead, `-fstrip` cuts size and load time, `ReleaseSmall` for WASM or firmware.

The common waste of time is sprinkling `inline` on every function and hand-unrolling loops before the allocator pattern is fixed. The profile usually shows allocation and memory traffic, not call overhead; forcing inlining then costs I-cache and compile time while the real cost stays.

## Security

- **Length arithmetic on untrusted input overflows and allocates a buffer smaller than the copy that follows.** Use `std.math.mul` and `std.math.add` for every size computed from a header field, and validate the result against a hard cap.
- **Indexing with an attacker-controlled value** panics in safe builds and writes out of bounds in ReleaseFast. Use `std.math.cast` for narrowing and check bounds at the parse boundary, not at every use.
- **`std.mem.span` on a C string assumes a terminating NUL**; a truncated or hostile buffer walks off the end. Use `std.mem.sliceTo(buf, 0)` with a known length, or a bounded copy.
- **`@ptrCast` and `@alignCast` on network or file bytes is type confusion.** Deserialise field by field with `std.mem.readInt` and an explicit endianness, and keep `extern` layouts for C interop only.
- **Seeding randomness from the clock is predictable.** `std.crypto.random` is the CSPRNG; `std.Random.DefaultPrng` is fast and not cryptographic — never for tokens, keys or nonces.
- **A trusted length field lets one packet allocate gigabytes.** Bound every allocation derived from input, prefer streaming with a fixed buffer, and reject oversized frames before allocating.
- **`@setRuntimeSafety(false)` applied broadly** disables bounds and overflow checks in code that may still see hostile input. Scope it to a proven-internal loop.

## Interop and FFI

Zig's C interop is why many teams adopt it: no bindings generator, no runtime, no wrapper layer. `@cImport` runs `translate-c` at build time, `export fn` publishes a C symbol, and `extern struct` with `callconv(.c)` makes the ABI explicit. The result is a static library that a C or C++ build can link without Zig being installed.

Rules that keep the boundary honest: never pass a plain `struct` or a Zig `union` across the boundary; convert slices to pointers and lengths explicitly rather than casting; keep `[*:0]const u8` for C strings and `[]const u8` internally; and `zig build-lib -dynamic` when you need a `.so` rather than a `.a`. On the other side, `zig cc` is a drop-in `clang` with Zig's cross-compilation and caching.

For anything bigger than a header, generate bindings once with `zig translate-c` and check them in.

## Review checklist

1. Every allocation has a matching `defer deinit` with the same allocator, and every test uses `std.testing.allocator`.
2. Every error union is handled with `try`, `catch`, or an explicit return; no `catch {}` without a log line.
3. Tests live in the file they test, and `zig build test -Doptimize=ReleaseSafe` passes as well as Debug.
4. No `unreachable`, `.?.` or `@ptrCast` without a comment proving why it cannot fail.
5. Integer arithmetic from external input uses the checked `std.math` helpers; wrapping operators only where wrapping is intended.
6. Slices crossing a boundary are length-validated; C strings converted with `std.mem.span`/`sliceTo`, never cast.
7. `io` and `allocator` are parameters, not globals; nothing in the library layer writes to stdout directly.
8. `zig fmt --check .` is clean and `build.zig` still has a working `test` step.
9. Structs shared with C are `extern` with a matching `@sizeOf`; packed structs have an asserted layout.
10. Shared mutable state has a mutex or atomics, and the ownership rule is written in a comment.
11. Error sets are narrow and named, not `anyerror`, so callers can switch exhaustively.
12. Release builds of the binary are exercised in CI, not only Debug builds, and the pinned Zig version is the one CI uses.

## Primary sources and version checks

- [Zig language reference](https://ziglang.org/documentation/master/)
- [Zig download and release notes](https://ziglang.org/download/)
- [Zig build system documentation](https://ziglang.org/learn/build-system/)
- [Zig 0.16.0 release notes](https://ziglang.org/download/0.16.0/release-notes.html)
- [Zig standard library documentation](https://ziglang.org/documentation/master/std/)
