# Rust

## Snapshot
Statically typed, no GC (deterministic drop), ownership + borrows instead of manual memory, `Result`/`Option` instead of exceptions, traits instead of inheritance, zero-cost abstractions. `unsafe` is a scoped escape hatch, not a mode. Edition and toolchain pinned by `rust-toolchain.toml` and `Cargo.toml`.

## Layout and commands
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

## Idioms that matter
- `?` to propagate, `.context("...")` (anyhow) or a typed error (thiserror) at boundaries. Never `unwrap()` on anything that can legitimately fail.
- Borrow, do not clone. Clone when the borrow checker is telling you the ownership model is wrong — then reconsider the design.
- `&str`/`&[T]` in parameters, `String`/`Vec<T>` in structs. `impl Trait` or generics for flexibility, `dyn Trait` for runtime polymorphism.
- `match` with exhaustive arms; `if let` / `let else` for one-arm cases.
- Iterators over index loops: `.iter().map().filter().collect()`, `.windows(2)`, `.chunks(n)`.
- `#[derive(Debug, Clone, PartialEq)]` on data types; `Debug` is not optional.
- `Vec::with_capacity` in hot loops; `&mut` instead of returning a new allocation.
- Threads: `std::thread` + `Arc<Mutex<_>>` for shared mutable, channels (`mpsc`, `crossbeam`) for message passing. Async: `tokio` with `tokio::spawn`, never block inside it (`spawn_blocking` for CPU/IO blocking).
- `#[must_use]`, newtypes over primitives (`struct UserId(u64)`) so a wrong argument fails to compile.

## Top defects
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

## Debugging
```bash
RUST_BACKTRACE=1 cargo run            # full backtrace on panic
RUST_BACKTRACE=full RUST_LOG=debug cargo run
cargo expand                          # macro-expanded source (cargo-expand)
dbg!(x);                              # prints file:line and the value
rust-gdb -ex run -ex bt ./target/debug/app
cargo test -- --test-threads=1        # serialise to find shared-state bugs
```
Compile errors: read the *first* error and the "help:" note — rustc's suggestions are usually right. `E0502` (borrow conflict) means two live borrows: shrink a scope. `E0382` (use after move) means you gave ownership away: borrow or clone deliberately. `E0277` (trait bound) — read the note naming the missing impl. Borrow-checker fights that need three workarounds usually mean the data model is wrong.

## Error decoder
`cannot borrow as mutable more than once` → two live `&mut`. `does not live long enough` → own the data. `the trait bound ... is not satisfied` → missing `derive` or impl. `linker 'cc' not found` → install a C toolchain. `failed to select a version` → `cargo tree -d`, then pin. Full table: `../core/error-message-decoder.md`.

## Performance
`--release` before measuring anything (debug is 10–50× slower). Profile with `perf`/`cargo flamegraph`. Wins in order: better algorithm, avoid allocation in hot loops (`with_capacity`, reuse buffers, `&str`), avoid `clone`, `#[inline]` rarely, `rayon` for data parallelism, `SmallVec`/`arrayvec` for small collections. `Box<dyn Trait>` in a hot loop is a virtual call per item. LTO (`[profile.release] lto = "thin"`) at the end, not the start.

## Review checklist
1. No `unwrap`/`expect` on user-influenced data; `expect` only with a message that proves it cannot fail.
2. Every `unsafe` block has a `// SAFETY:` justification and is covered by tests (ideally miri).
3. No lock held across `.await`; no blocking call inside an async task.
4. Errors are typed at the library boundary, contextual at the binary boundary.
5. No `clone()` used to silence the borrow checker without a comment.
6. `clippy -D warnings` clean; `cargo fmt` applied.
7. Integer arithmetic in the hot or financial path is checked or saturating.
8. Tests cover the `Err` arms, not only the happy path.
