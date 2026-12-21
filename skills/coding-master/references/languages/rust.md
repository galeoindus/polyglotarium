# Rust

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm, systems; statically typed with full inference, ownership and borrowing, traits and generics rather than class inheritance; `Option` models absence and `Result` models recoverable errors |
| Runtime or VM | Native compilation; no mandatory tracing GC or built-in async executor. Standard-library, panic, allocator and target support still affect execution |
| Package and build tool | `cargo` + crates.io; `Cargo.toml` for intent, `Cargo.lock` for the resolved graph; `rustup` manages toolchains and targets |
| Test runner | Built-in `cargo test` (libtest) — unit, integration and doc tests; `cargo nextest` for parallelism and better output; `criterion` for benchmarks |
| Linter | `cargo clippy -- -D warnings` (rust-clippy ships with the toolchain); `cargo udeps` for unused deps |
| Formatter | `cargo fmt` (rustfmt); `rustfmt.toml` for edition and import grouping |
| Debugger | `rust-gdb` / `rust-lldb` wrappers, or CodeLLDB in VS Code; `dbg!()` and `RUST_BACKTRACE=1` for the cheap cases |
| Profiler | `perf` + `cargo flamegraph`; `samply` for a Firefox-Profiler timeline; `cargo llvm-cov` for coverage |

## Snapshot

As checked on 2026-12-21, the latest stable Rust release is 1.100.1 (2026-11-27). The language and compiler are updated independently of the crate ecosystem; pin toolchains in `rust-toolchain.toml` when reproducibility matters.

Rust is statically typed with inference and an ownership-and-borrowing system checked by the compiler. A value normally has one owner, but shared ownership is available through types such as `Rc<T>` and `Arc<T>`; moves transfer ownership, while borrowing permits references under lifetime and aliasing rules (in safe code, multiple shared references or one mutable reference to the same data at a time). Values with destructors are dropped when their owning scope ends, but Rust does not require a tracing garbage collector or a particular async executor; `Rc`/`Arc`, standard-library facilities, panic support and target-specific runtime support still affect program behavior and size. `Option<T>` represents absence and `Result<T, E>` represents recoverable success or failure; `?` propagates compatible errors, while panics are generally for violated invariants or unrecoverable conditions. `Send` and `Sync` express whether values may be transferred between threads or shared across threads; safe Rust uses these traits to prevent data races, but `unsafe` code can still violate memory-safety contracts if it is unsound. An `async fn` creates a future that must be polled by an executor; it is not automatically run on a thread. `unsafe` marks operations whose safety obligations the programmer must uphold. `cargo build --release` builds the selected target, but the output is not necessarily a single statically linked binary: linkage and required runtime components depend on target and build configuration.

## Project structure

```
repo/
  Cargo.toml               package metadata, deps, profiles, feature flags
  Cargo.lock               committed for binaries, optional for libraries
  rust-toolchain.toml      pins channel + components (clippy, rustfmt) so CI matches local
  .cargo/config.toml       target-specific linker flags, aliases
  src/
    main.rs                binary crate root: parse args, call into lib, map errors to exit codes
    lib.rs                 library crate root: the actual logic, `pub mod` declarations
    config.rs
    error.rs               one error enum for the crate, `impl std::error::Error`
    bin/
      admin.rs             extra binary target, named `admin`
  tests/
    integration.rs         integration tests — link against the lib as an external crate
    common/mod.rs          shared helpers (note: `mod.rs`, not `common.rs`, so it is not a test target)
  benches/
    throughput.rs          criterion benchmarks
  examples/
    basic.rs               `cargo run --example basic`
  build.rs                 only if you generate code or link native libs; it runs arbitrary code at build time
```

The commonest mistake is putting real logic in `main.rs`: it cannot be reached from `tests/`, so integration tests end up re-implementing it or testing nothing. Keep `main.rs` to argument parsing and error-to-exit-code mapping, everything else in `lib.rs`. The second is creating `tests/helpers.rs` and wondering why it fails to compile as a test with zero tests — files directly under `tests/` are each a separate crate, so shared code belongs in `tests/common/mod.rs`. The third is a workspace with several crates but no `[workspace]` table in the root `Cargo.toml`, so each crate resolves its own dependency versions and `cargo tree -d` shows three copies of `serde`.

## Toolchain

```bash
# create a project
cargo new --bin app && cd app        # --lib for a library; cargo init inside an existing dir
rustup toolchain install stable
rustup component add clippy rustfmt
rustup override set stable           # or commit rust-toolchain.toml

# dependencies
cargo add serde --features derive
cargo add tokio --features rt-multi-thread,macros
cargo add --dev criterion
cargo update                          # bump within the semver ranges in Cargo.lock
cargo update -p serde --precise 1.0.200
cargo tree -d                         # duplicate versions in the graph
cargo tree -i serde                   # who depends on serde

# build and run
cargo check                           # fastest feedback: type-check without codegen
cargo build
cargo build --release
cargo run -- --flag value
cargo run --example basic
cargo run --bin admin -- --dry-run

# test
cargo test                            # unit + integration + doc tests
cargo test --lib                      # unit tests only, fastest loop
cargo test parse::tests::handles_empty
cargo test -- --nocapture             # show println!/dbg! output
cargo test -- --test-threads=1        # serialise to hunt shared-state bugs
cargo test --no-default-features --features minimal
cargo nextest run                     # if installed: parallel, per-test isolation
cargo bench                           # criterion; needs `harness = false`

# lint, format, docs
cargo clippy --all-targets --all-features -- -D warnings
cargo fmt
cargo fmt --check
cargo doc --no-deps --open
cargo fix --edition                   # mechanical edition migration

# audit, package, publish
cargo audit                           # cargo-audit: RUSTSEC advisories
cargo deny check                      # licences, advisories, bans, duplicates
cargo package --list                  # what would go into the .crate
cargo publish --dry-run
cargo install --path .                # local binary
cargo build --target wasm32-unknown-unknown --release

# debug and profile
RUST_BACKTRACE=1 cargo run
RUST_BACKTRACE=full RUST_LOG=debug cargo run
rust-gdb --args ./target/debug/app --flag     # then: break main, run, bt, frame N, info locals
rust-lldb ./target/debug/app
cargo expand                          # macro-expanded source (cargo-expand)
cargo flamegraph --bin app            # needs perf permissions; writes flamegraph.svg
perf record -g ./target/release/app && perf report
cargo +nightly miri test              # UB detection; needs `rustup +nightly component add miri`
```

## Idioms that matter

- Use `?` for propagation and put context only at boundaries. `thiserror` derives typed errors for a library; `anyhow` gives a boxed, contextual error for a binary. Never `unwrap()` on anything a user, a file or a socket can influence.
- Take `&str` and `&[T]` in parameters, own `String` and `Vec<T>` in structs. `&str` accepts `&String` via deref coercion, so the reverse signature forces every caller to allocate.
- Reach for `.clone()` only when the ownership model genuinely needs a copy. A clone that exists to silence the borrow checker usually means a struct owns data it should borrow, or a function borrows for longer than it uses.
- `match` must be exhaustive, and that is the point: adding an enum variant should break compilation everywhere it matters. Use `if let` / `let ... else` for the single-arm case, and `#[non_exhaustive]` on public enums you intend to extend.
- Prefer iterators to index loops: `.iter().map().filter().collect()`, `.windows(2)`, `.chunks(n)`, `.zip`, `.enumerate`. They are often optimised effectively, but neither equal performance nor bounds-check elimination is guaranteed. Prefer the clearest expression, then benchmark and inspect generated code for proven hot paths.
- Derive the boring traits: `#[derive(Debug, Clone, PartialEq, Eq, Hash)]`. `Debug` is not optional — it is what makes `unwrap`, `assert_eq!` and test failures readable.
- Newtype your IDs: `struct UserId(u64)` and `struct OrderId(u64)` make a swapped argument a compile error, which is the cheapest bug class to eliminate. Same for units: `struct Millis(u64)`.
- `Vec::with_capacity(n)` when the size is known; reuse a buffer across iterations (`buf.clear()`) instead of allocating per iteration.
- Make invalid states unrepresentable: an enum with data (`enum State { Pending { since: Instant }, Done { at: Instant } }`) beats a struct with `Option` fields that must be kept consistent by convention.
- Concurrency: `Arc<Mutex<T>>` for shared mutable state, `std::sync::mpsc` or `crossbeam-channel` for message passing, `rayon` for data-parallel iterators. For async, `tokio::spawn` for tasks and `spawn_blocking` for anything that blocks — a blocking call inside a task starves the worker thread.
- Mark fallible return values `#[must_use]` (it is the default for `Result`); use `let _ = ...` only with a comment saying why the error is deliberately ignored.
- Lifetimes: annotate only when the compiler asks. If you find yourself writing three named lifetimes on one function, the function is doing too much or the data should be owned.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `unwrap()` / `expect()` on runtime input | Panic in production on a missing field or a closed socket | `?` with a typed error, `unwrap_or_else`, `ok_or_else`, or an explicit `match` |
| Holding a `MutexGuard` across `.await` | `future cannot be sent between threads safely` (the guard is not `Send`) | Scope the guard in a block that ends before the await, or use `tokio::sync::Mutex` |
| Blocking inside an async task | The whole runtime stalls; latency spikes under load | `tokio::task::spawn_blocking`, `tokio::fs`, async HTTP clients |
| Index panic | `index out of bounds: the len is 3 but the index is 5` | `.get(i)`, `.first()`/`.last()`, iterate instead of index |
| Slicing on a non-char boundary | `byte index 3 is not a char boundary` — panics on non-ASCII input | `char_indices()`, `chars()`, `split_whitespace`, or `get(..)` returning `Option` |
| Integer overflow in release | Silent wraparound (debug panics, release does not) | `checked_*`/`saturating_*`/`wrapping_*` explicitly, or `overflow-checks = true` in the release profile |
| Two locks acquired in different orders | Deadlock — the process hangs with no error | One global lock order, or replace the second lock with a channel |
| `Rc`/`Arc` reference cycle | Memory grows without bound; `Drop` never runs | `Weak` for the back edge; or restructure to a tree |
| Unbounded channel | Memory grows until OOM under load | Bounded channel with `try_send`/backpressure, or a semaphore |
| `clone()` to appease the borrow checker | Correct but 10× slower in a hot loop; copies megabytes | Restructure ownership; borrow, or use `Cow<'_, T>` |
| `unsafe` without a safety argument | Undefined behaviour that miri would flag | A `// SAFETY:` comment stating the invariant, and `cargo miri test` in CI |
| Ignoring a `#[must_use]` result | An error path silently dropped | Handle it; `let _ =` only with a justifying comment |
| `dyn Trait` in a hot loop | A virtual call per element, blocking inlining | Generics or `impl Trait` for static dispatch; `Box<dyn Trait>` at boundaries only |
| Float `==` comparison | `PartialEq` on `f64` is not `Eq`; NaN never equals itself | Compare within an epsilon, or use an ordered wrapper type |
| Async recursion | `recursion in an async fn requires boxing` | `Box::pin` the future, or convert to a loop |
| `std::env::current_dir` in a library | Works in tests, wrong when run as a service | Take a path parameter; let the binary decide |
| Feature flags that do not compose | `cargo build --all-features` fails, or two features conflict | Test the feature matrix in CI; avoid mutually exclusive features |

## Debugging

Attaching a debugger: `rust-gdb ./target/debug/app` (or `rust-lldb`, or CodeLLDB's launch config) gives you pretty-printers for `Vec`, `String`, `HashMap` and enums, so `info locals` shows real values instead of raw pointers. Build in debug mode — release optimises variables away and inlines frames until the backtrace is unreadable. For a live service, `gdb -p <pid>` plus `thread apply all bt` finds a deadlock in seconds.

What a backtrace tells you: the top frame is the panic site, and the frames below it are the call chain — the panic message plus the *first* frame that is your code is where the invariant broke. With `RUST_BACKTRACE=full` you also see the `at src/...` lines. A panic inside `.unwrap()` on a `Result` from a dependency usually means you passed bad configuration, not that the dependency is broken. In async code the backtrace is often truncated at the executor's poll loop; use `tracing` spans or `tokio-console` to see the logical call chain instead.

```bash
RUST_BACKTRACE=1 cargo run                  # backtrace on panic
RUST_BACKTRACE=full RUST_LOG=trace cargo run
dbg!(&value);                               # prints file:line and the value; returns it
cargo expand | less                         # what the macro actually generated
cargo test -- --test-threads=1              # find a shared-state bug
cargo +nightly miri test                    # UB in unsafe code
rust-gdb -ex run -ex bt ./target/debug/app  # batch mode
RUSTFLAGS="-C overflow-checks=on" cargo run --release   # catch wraparound
cargo clippy --all-targets -- -W clippy::pedantic       # the lints that find real bugs
```

The three tells: (1) a compile error mentioning `does not live long enough` at a temporary is almost always a missing `let` binding — bind the temporary to a name and the error moves; (2) `cannot borrow as mutable more than once` means two overlapping borrows, so shrink one scope (an `if let` block, or a `let x = ...;` that ends the borrow) rather than cloning; (3) a panic with a correct-looking index or slice means the data is not what you think — print the length and the byte offset, and remember byte indices are not character indices.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `E0382: borrow of moved value` | The value was moved into a call and used afterwards | Borrow (`&x`) instead of passing by value, or clone deliberately |
| `E0502: cannot borrow as mutable because it is also borrowed as immutable` | Two overlapping borrows of one value | End the first borrow earlier — bind it to a shorter scope |
| `E0499: cannot borrow as mutable more than once at a time` | Two `&mut` alive at once | Sequence them, or use `split_at_mut`/`iter_mut` for disjoint access |
| `E0597: borrowed value does not live long enough` | A reference outlives its owner, often a temporary | Bind the owner to a `let`, or take ownership |
| `E0515: cannot return value referencing local variable` | Returning a reference into a local | Return the owned value, or `Cow`/an index |
| `E0106: missing lifetime specifier` | The compiler cannot infer which input the output borrows from | Add `<'a>` tying the output to the right input |
| `E0308: mismatched types` | `expected &str, found String` (or vice versa) | Add `&`, or call `.to_string()`/`.as_str()` |
| `E0277: the trait bound ... is not satisfied` | A missing `impl`, often a forgotten `#[derive]` | Read the note: it names the exact trait and type; derive or implement it |
| `E0433: failed to resolve: use of undeclared crate or module` | A missing `use`, or the dependency is not in `Cargo.toml` | `cargo add <crate>`, then `use crate::...` |
| `E0004: non-exhaustive patterns` | A `match` misses a variant (often one you just added) | Add the arm; use `_ =>` only for genuinely irrelevant cases |
| `E0716: temporary value dropped while borrowed` | A `&` to a value created in the same expression | `let tmp = ...;` first, then borrow |
| `E0599: no method named ... found` | Missing trait import, or the type is not what you think | `use TraitName;`, and check the inferred type with `let _: () = x;` |
| `linker 'cc' not found` | No C toolchain for linking | Install `build-essential` (Debian) or the platform equivalent |
| `failed to select a version for ...` | Two deps want incompatible versions of a third | `cargo tree -d`, then `cargo update -p x --precise`, or a `[patch]` |

## Performance

Where the cost usually is: allocation in hot loops (`Vec` growth, `String` building, `Box` per element), unnecessary clones that copy buffers, hashing with the default SipHash in a map lookup on a hot path, `dyn Trait` dispatch blocking inlining, and I/O syscalls done one element at a time. Rust makes the constant factor small, so algorithmic and allocation costs dominate almost everything else.

Measure first, in release mode: `cargo build --release` then `perf record -g` + `perf report`, or `cargo flamegraph` for a readable SVG. Debug builds are 10–50× slower and have wildly different allocation behaviour, so a profile taken in debug is actively misleading. For allocation counts, a custom global allocator that counts, or `dhat`. For micro-benchmarks use `criterion` — it handles warm-up and statistics — and never trust a hand-rolled `Instant::now()` loop that the optimiser can delete.

Wins, in order: (1) fix the algorithm — an O(n²) `Vec::contains` loop is the whole problem; (2) remove per-iteration allocation: hoist the buffer, `with_capacity`, reuse with `clear()`; (3) eliminate clones — pass `&str`/`&[T]`, return `Cow` where it varies; (4) use a faster hasher (`rustc-hash`/`ahash`) for non-adversarial maps; (5) batch I/O — `BufReader`/`BufWriter`, `write_all` of a built buffer instead of a `write` per line; (6) `rayon` for data parallelism on a genuinely large collection; (7) `SmallVec`/`arrayvec` for collections that are almost always under 8 elements.

The waste of time: turning on LTO, `codegen-units = 1` and `panic = "abort"` before you have a profile. They change build times from seconds to minutes and typically buy single-digit percentages, while a single removed allocation in a hot loop buys multiples. Equally wasteful is adding `#[inline]` by hand — the compiler already inlines across a crate with generics, and `#[inline]` on a large function makes things worse.

## Security

- **`unsafe` blocks with an unstated invariant.** Every `unsafe` block is a promise the compiler cannot check; a wrong slice length or a `transmute` between incompatible layouts is undefined behaviour, which in a networked service is exploitable memory corruption. Fix: a `// SAFETY:` comment that names the invariant, `cargo miri test` in CI, and prefer a safe abstraction (`split_at_mut`, `get_unchecked` only behind a proven bound).
- **Panics as denial of service.** `unwrap()`, `expect()`, array indexing and integer overflow (in debug) all abort the request or the process when an attacker controls the input. Fix: `?` and `Option` handling on every external path, `get()` instead of `[]`, `checked_*` arithmetic, and `catch_unwind` only as a last-resort net — never as control flow.
- **Unbounded parsing of untrusted input.** `serde_json` on a 2 GB body, a recursive `Deserialize` on deeply nested JSON, or a regex with catastrophic backtracking exhausts memory or stack. Fix: a body-size limit at the server, `#[serde(deny_unknown_fields)]`, a depth limit, and `regex` (which is linear-time) rather than a backtracking engine.
- **Supply chain and `build.rs`.** `build.rs` and proc macros execute arbitrary code on `cargo build`, so a malicious crate compromises the developer machine and CI, not just the binary. Fix: `cargo audit` and `cargo deny check` in CI, `cargo vet` or a pinned, reviewed `Cargo.lock`, and treat any new dependency with a `build.rs` as a code review item.
- **Command injection.** `Command::new("sh").arg("-c").arg(user_input)` is shell injection, exactly as in any other language. Fix: `Command::new("binary").arg(value)` with no shell; validate the argument against an allow-list when it must reach a shell.
- **Path traversal and symlink escapes.** `Path::new(root).join(user_supplied)` with an absolute or `..` component escapes the root; `canonicalize` alone still follows symlinks out. Fix: reject components that are not `Component::Normal`, then canonicalize and verify the result still starts with the canonical root.
- **`std::env::var` and config trusted blindly.** A missing secret becomes `unwrap_or_default()` — an empty key that silently disables auth. Fix: fail fast at startup with a typed config error, and never default a credential.
- **Timing-unsafe secret comparison.** `==` on tokens short-circuits on the first differing byte. Fix: `subtle::ConstantTimeEq` or a constant-time comparison for tokens, MACs and password hashes.

## Review checklist

1. No `unwrap`/`expect` on anything a user, file, socket or env var can influence; `expect` messages state why it cannot fail.
2. Every `unsafe` block has a `// SAFETY:` justification, and the code is covered by tests (ideally `cargo miri test`).
3. No `MutexGuard` held across `.await`; no blocking call (`std::fs`, `std::thread::sleep`, sync HTTP) inside an async task.
4. Every lock acquisition follows one documented order; no lock is taken while another is held unless that order is enforced.
5. No `clone()` added purely to satisfy the borrow checker without a comment explaining the ownership boundary.
6. Errors are typed at the library boundary (`thiserror`) and contextual at the binary boundary (`anyhow`), and every `Err` arm has a test.
7. Integer arithmetic on sizes, offsets, money or counters is `checked_*` or `saturating_*`, or `overflow-checks` is on in release.
8. Indexing and slicing are guarded (`.get()`, `char_indices`) on any string or collection that can contain user data.
9. Channels are bounded; no `unbounded_channel` on a path with unbounded input.
10. `cargo clippy --all-targets --all-features -- -D warnings` and `cargo fmt --check` pass; `cargo audit` reports nothing new.
11. Public API types derive `Debug`; public enums that may grow are `#[non_exhaustive]`.
12. New dependencies are justified in the PR description, and any with a `build.rs` or proc macro are called out explicitly.

## Primary sources and version checks

The release/standard statements and core language/runtime semantics in this reference were checked against the official sources below on 2026-12-21. Third-party tool recommendations are workflow choices, not normative language requirements; confirm their current CLI options and supported compiler/runtime matrix against the versions pinned by the project. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record it in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [The Rust Programming Language — ownership](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html)
- [The Rust Reference — stable](https://doc.rust-lang.org/stable/reference/)
- [Rust Reference — special types and traits (`Send` / `Sync`)](https://doc.rust-lang.org/stable/reference/special-types-and-traits.html)
- [Rust Reference — undefined behavior and `unsafe`](https://doc.rust-lang.org/stable/reference/behavior-considered-undefined.html)
