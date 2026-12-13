# Zig

**एक नज़र में (हिंदी):** C का आधुनिक विकल्प — कोई hidden control flow नहीं, explicit memory, और C को सीधे import करने की क्षमता।

| | |
|---|---|
| पहला रिलीज़ | 2016 (pre-1.0 in 2026) — Andrew Kelley |
| Paradigm | Imperative, systems, compile-time generics (comptime) |
| Typing | Static, strong; explicit allocators, no hidden allocation |
| Memory | Manual with allocator interfaces; `defer`/`errdefer` for cleanup |
| File extension | `.zig` |
| Current version | 0.14–0.15 (still pre-1.0) |
| TIOBE, Dec 2026 | not in top 50 |

## 1. What it is and where it is used

Zig is a systems language that aims to replace C: no hidden control flow, no hidden allocations, no macros (comptime instead), first-class cross-compilation, and the ability to `@import` C headers directly. It also ships a build system and a C/C++ compiler.

**Used for:** systems programming, embedded, game engines, replacing C libraries, cross-platform tooling, WASM, the Bun JavaScript runtime's internals.

## 2. Syntax foundations

```zig
const std = @import("std");

const Order = struct { id: []const u8, amount: f64, status: []const u8 };

const gst: f64 = 0.18;

fn total(allocator: std.mem.Allocator, orders: []const Order) !f64 {
    _ = allocator;
    if (orders.len == 0) return error.NoOrders;
    var sum: f64 = 0;
    for (orders) |o| {
        if (std.mem.eql(u8, o.status, "cancelled")) continue;
        sum += o.amount;
    }
    return sum * (1 + gst);
}

pub fn main() !void {
    const orders = [_]Order{
        .{ .id = "A1", .amount = 1000, .status = "paid" },
        .{ .id = "A2", .amount = 500, .status = "cancelled" },
    };
    std.debug.print("Total: {d:.2}\n", .{try total(std.heap.page_allocator, &orders)});
}
```

Errors are values returned with `!` and handled with `try`/`catch`. `defer` runs at scope exit. `comptime` executes code at compile time instead of macros. No operator overloading, no exceptions, no GC.

## 3. Syntax highlighting — this language's tokens

How Zig source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Zig | Colour |
|---|---|---|
| Keyword | `const, fn, struct, comptime` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, for, defer` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `!` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Builtin functions start with `@` (`@import`, `@sizeOf`) and usually get a decorator-like colour; `!` in a return type marks a fallible function.

## 4. Strengths

- Explicit, readable systems code with no hidden behaviour.
- Cross-compiles trivially to almost any target, including C libraries.
- Excellent C interop — you can build against existing headers directly.
- `comptime` replaces macros with ordinary, debuggable code.
- Built-in build system and test runner.

## 5. Weaknesses and traps

- Still pre-1.0: breaking changes between releases.
- Small ecosystem and few production users compared with Rust.
- Manual memory management remains your responsibility.
- Documentation and learning material are thinner.
- Async and some language areas are still in flux.

## 6. Common mistakes

- Assuming stability — pin the compiler version.
- Forgetting `defer` cleanup on error paths.
- Ignoring allocator choice and mixing allocators.
- Treating `comptime` like a macro system with side effects.
- Porting C idioms without using slices and error unions.

## 7. Best practices in 2026

- Pass an allocator explicitly; never allocate implicitly.
- Use error unions and `try` instead of panic for expected failures.
- Use `defer`/`errdefer` for every resource.
- Test with the built-in `test` blocks and `zig build test`.
- Pin the Zig version in CI — the language still moves.
- Read the standard library source; it is the documentation.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Build | zig build (build.zig) |
| Packages | zig fetch, community index |
| Testing | built-in test blocks |
| Interop | @cImport, C ABI |
| Runtime peers | Bun, TigerBeetle, Ghostty |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Zig idiom: allocators, error unions and comptime | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you want C-level control with safer defaults and painless cross-compilation.
- **Avoid when:** production systems that need language stability today, or teams needing a large library ecosystem.
- **Compared with:** simpler than Rust but without its compile-time safety guarantees; far safer than C; still younger than both.
