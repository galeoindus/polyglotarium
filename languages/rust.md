# Rust

**एक नज़र में (हिंदी):** मेमोरी-सेफ सिस्टम्स की भाषा — कचरा इकट्ठा करने वाला (GC) नहीं, फिर भी कोई memory bug नहीं। सीखना कठिन, फल शानदार।

| | |
|---|---|
| पहला रिलीज़ | 2010 (1.0 in 2015) — Graydon Hoare, Mozilla |
| Paradigm | Multi-paradigm: systems, functional, traits-based OOP |
| Typing | Static, strong, with ownership, lifetimes and trait bounds |
| Memory | No GC: ownership and borrowing checked at compile time; explicit allocators available |
| File extension | `.rs` |
| Current version | 1.9x stable (six-week release train) |
| TIOBE, Dec 2026 | 9 (1.69%) — its highest position ever |

## 1. What it is and where it is used

Rust gives C-level control with compile-time guarantees: ownership and borrowing eliminate use-after-free and data races, and `Result` makes errors explicit. The compiler is strict, and that strictness is the product.

**Used for:** systems and OS components (Linux kernel modules), embedded, WebAssembly, CLI tools, network services, blockchain, game engines, Python extensions (PyO3).

## 2. Syntax foundations

```rust
#[derive(Debug)]
struct Order {
    id: String,
    amount: f64,
    status: String,
}

const GST: f64 = 0.18;

fn total(orders: &[Order]) -> Result<f64, String> {
    if orders.is_empty() {
        return Err("no orders".into());
    }
    let sum: f64 = orders
        .iter()
        .filter(|o| o.status != "cancelled")
        .map(|o| o.amount)
        .sum();
    Ok(sum * (1.0 + GST))
}

fn main() {
    let orders = vec![
        Order { id: "A1".into(), amount: 1000.0, status: "paid".into() },
        Order { id: "A2".into(), amount: 500.0, status: "cancelled".into() },
    ];
    match total(&orders) {
        Ok(t) => println!("Total: {t:.2}"),
        Err(e) => eprintln!("error: {e}"),
    }
}
```

`let` binds immutably by default; `mut` opts into mutation. `&` borrows, and the borrow checker enforces one mutable or many immutable references. `Result<T, E>` and `?` replace exceptions. `match` must be exhaustive.

## 3. Syntax highlighting — this language's tokens

How Rust source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Rust | Colour |
|---|---|---|
| Keyword | `fn, let, struct, impl` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, match, loop` | #C586C0 mauve / #C678DD purple |
| String | `"paid"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `1.0` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `->` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Macros (`println!`, `vec!`) colour like functions with a `!` marker. Lifetimes (`'a`) and attributes (`#[derive]`) get their own token in modern grammars.

## 4. Strengths

- Memory safety and thread safety enforced at compile time — no GC pauses.
- C-level performance with modern ergonomics: iterators, enums with data, pattern matching.
- Excellent tooling: cargo, rustfmt, clippy, rust-analyzer, built-in test and docs.
- Strong type system makes illegal states unrepresentable.
- Now used in the Linux kernel, Android, Windows and AWS infrastructure.

## 5. Weaknesses and traps

- Steep learning curve — ownership, lifetimes and the borrow checker take weeks.
- Compile times are slow on large projects.
- Async ecosystem is powerful but complex (tokio, pinning, lifetimes in traits).
- Smaller talent pool and fewer ready-made libraries than Java or Python.
- Prototyping can feel slower than in Python or Go.

## 6. Common mistakes

- Fighting the borrow checker with `clone()` everywhere instead of restructuring ownership.
- Reaching for `unwrap()` in code that must not panic.
- Holding a `MutexGuard` across an `await`.
- Using `Rc<RefCell<T>>` where a plain struct would do.
- Ignoring clippy warnings.

## 7. Best practices in 2026

- Model states with enums and `match`; make invalid states impossible to construct.
- Return `Result` and use `?`; reserve `panic!` for bugs, not expected failures.
- Run `cargo fmt`, `cargo clippy -- -D warnings` and `cargo test` in CI.
- Use `Arc<Mutex<>>` sparingly; prefer message passing and immutable data.
- Pin dependencies in `Cargo.lock`; audit with `cargo audit`.
- Document public items; `cargo doc` is your API surface.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Build / package | cargo, rustup |
| Format / lint | rustfmt, clippy |
| Async | tokio, async-std |
| Web | axum, actix-web, rocket |
| FFI | PyO3, napi-rs, cbindgen |
| WASM | wasm-bindgen, wasm-pack |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Rust idiom: ownership, borrowing, Result and exhaustive match | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** correctness and performance both matter: systems code, network services, WASM, embedded, or replacing unsafe C.
- **Avoid when:** a two-day prototype, a data-science notebook, or a team with no time to learn the borrow checker.
- **Compared with:** as fast as C++ with far fewer memory bugs; harder than Go to learn; more verbose than Python; the only mainstream language that makes data races a compile error.
