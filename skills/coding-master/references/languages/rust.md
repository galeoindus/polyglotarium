# Rust

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm systems language; statically typed with local inference, traits and generics instead of class inheritance. Ownership and borrowing are checked by the compiler. `Option<T>` models absence, `Result<T, E>` models recoverable failure |
| Runtime or VM | No VM: `rustc` goes through LLVM to a native binary. No tracing GC and no built-in async executor — `std` gives threads, an allocator and the `Future` trait; you bring the runtime |
| Package and build tool | `cargo` with crates.io. `Cargo.toml` declares intent, `Cargo.lock` pins the resolved graph, `rustup` manages toolchains, targets and components |
| Test runner | `cargo test` (libtest): unit tests in-module, integration tests in `tests/`, doc tests from fenced examples. `cargo nextest run` for process-per-test isolation; `criterion` for benchmarks |
| Linter | `cargo clippy --all-targets --all-features -- -D warnings`; rust-clippy ships with the toolchain. Unused dependencies are reported by Cargo itself since 1.100 |
| Formatter | `cargo fmt` (rustfmt); `rustfmt.toml` for edition, `imports_granularity`, `group_imports` |
| Debugger | `rust-gdb` / `rust-lldb` wrappers with pretty-printers, or CodeLLDB in VS Code. `dbg!()` and `RUST_BACKTRACE=1` cover the cheap cases |
| Profiler | `perf record -g` plus `cargo flamegraph`; `samply` for a Firefox Profiler timeline; `dhat` for allocations; `cargo llvm-cov` for coverage |
| Release cadence | A stable release every six weeks on a fixed train; betas branch from nightly six weeks ahead. Patch releases (`1.100.1`) only for regressions or soundness |
| Editions | 2015, 2018, 2021, 2024, roughly every three years. An edition is an opt-in bundle of breaking changes; crates on different editions link together freely |
| Where it is used | CLI tooling and developer infrastructure, network proxies, databases and control planes (ripgrep, uv, TiKV, Firecracker), embedded firmware, WebAssembly modules, and the native core inside Python and Node packages |
| Stability promise | Backwards compatible within an edition: code that compiles on 1.x compiles on 1.y. No stable ABI — every dependency recompiles from source, and cross-version dynamic linking is unsupported |

## Snapshot

As recorded here on 2026-12-21, the current stable release is Rust 1.100.1, published 2026-11-27, a regression fix on top of 1.100.0 from 2026-11-12. The six-week train makes any number stale within a quarter — check the current release before quoting one. 1.100 was a large release: the never type `!` was stabilised after five failed attempts, `Infallible` became an alias for it, and the never-type fallback changed from `()` to `!` on the pre-2024 editions. It also stabilised the core `Allocator` trait for `Vec` and `Box`, added `core::mem::DropGuard` and `conjure_zst`, taught Cargo to report unused dependencies, and added min-publish-age resolution — dependency cooldowns that hold back a newly published version for a configured window, so a compromised release is caught before your build takes it.

The model underneath has not changed in a decade. Every value has one owner; assignment and argument passing move by default, and `Copy` types copy instead. Shared ownership is explicit — `Rc<T>` or `Arc<T>`, both immutable, so shared mutation needs a cell (`Cell`/`RefCell` locally, `Mutex`/`RwLock`/atomics across threads). Borrowing gives temporary access: any number of `&T`, or exactly one `&mut T`, never both at once for the same data. Lifetimes prove a reference does not outlive its referent; write them only where inference cannot. When an owning scope ends, `Drop::drop` runs, which is why files, sockets and locks close without a `finally`.

Errors are values. `Result<T, E>` with `?` is the default path; `panic!` is for violated invariants, and it unwinds (or aborts with `panic = "abort"`). `Option<&T>` is still one word, because the compiler uses the null niche.

Async needs stating plainly, because it is where teams get hurt. An `async fn` compiles to a state machine implementing `Future`, and nothing runs until something polls it. `std` has no executor, so an `async fn` in `main` does nothing useful until you add Tokio, smol, or `futures::executor::block_on`. Futures are lazy: creating one does no work, and dropping one cancels it at the last await point. There are no green threads, so a blocking call inside a task blocks an OS thread the executor expected to be free — one `std::fs::read` in a hot task can stall a worker. `async fn` in traits has been allowed since 1.75, but the resulting futures are not `Send` by default, which is the error most people hit when moving a trait method into `tokio::spawn`.

`unsafe` does not switch off the borrow checker. It permits exactly five things — raw pointer dereference, calling `unsafe` functions, `static mut` access, `unsafe` trait impls, union field access — and in exchange you promise to uphold the aliasing, initialisation and validity rules. `cargo miri test` is the cheapest way to check whether you actually did.

## History and editions

Rust 1.0 shipped in May 2015. The interesting part of its history is the compatibility mechanism, because it is what lets a language this strict evolve at all.

An **edition** is a per-crate opt-in that changes the meaning of existing syntax without breaking crates that did not opt in. It is set in `Cargo.toml` as `edition = "2024"` and applies per crate, so a 2015 crate and a 2024 crate compile and link into one binary. `cargo fix --edition` does the mechanical migration, and the previous edition warns ahead of time.

- **2015** — original. `extern crate`, `dyn` optional, module paths from the crate root.
- **2018** — `use` paths become crate-relative with `crate::`, `dyn Trait` required for trait objects, `async`/`await` become keywords, NLL (non-lexical lifetimes) lands.
- **2021** — disjoint closure captures, `TryFrom`/`TryInto` in the prelude, consistent panic macros, array `IntoIterator`.
- **2024** — shipped with Rust 1.85 in February 2025: RPIT lifetime capture rules, `unsafe` attributes (`#[unsafe(no_mangle)]`), `gen` reserved, `unsafe_op_in_unsafe_fn` warn-by-default, `static mut` references denied.

Dates that explain why old code looks old: `async`/`await` stabilised in 1.39 (November 2019); minimum const generics in 1.51 (March 2021); GATs and `let ... else` in 1.65 (November 2022); `async fn` in traits in 1.75 (December 2023). Code from before 2018 uses `extern crate` and boxed futures with manual combinators; code from 2019–2022 uses Tokio 0.2/1.x and often `failure` instead of `thiserror`.

Practical rules: pin the toolchain in `rust-toolchain.toml`, set the edition per crate, and never assume a dependency's edition matches yours — macro hygiene and path resolution follow the crate that defines the macro, not the one that calls it.

## Language tour

Enough syntax to read any crate. This is a complete program: word frequency over stdin, a hand-written error type, an iterator pipeline, and tests.

```rust
use std::collections::HashMap;
use std::fmt;
use std::io::{self, Read};

#[derive(Debug)]
enum AppError { Io(io::Error), NoInput }

impl fmt::Display for AppError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            AppError::Io(e) => write!(f, "read failed: {e}"),
            AppError::NoInput => write!(f, "no words found in input"),
        }
    }
}

impl std::error::Error for AppError {}

// This one impl is what makes `?` on an io::Result work inside run().
impl From<io::Error> for AppError {
    fn from(e: io::Error) -> Self { AppError::Io(e) }
}

/// Counts lowercase words, most frequent first; ties break alphabetically.
fn count_words(text: &str) -> Vec<(String, usize)> {
    let mut counts: HashMap<String, usize> = HashMap::new();
    for word in text.split(|c: char| !c.is_alphanumeric()).filter(|w| !w.is_empty()) {
        *counts.entry(word.to_lowercase()).or_insert(0) += 1;
    }
    let mut rows: Vec<(String, usize)> = counts.into_iter().collect();
    rows.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
    rows
}

fn run() -> Result<(), AppError> {
    let mut text = String::new();
    io::stdin().read_to_string(&mut text)?;
    let rows = count_words(&text);
    if rows.is_empty() { return Err(AppError::NoInput); }
    for (word, n) in rows.iter().take(10) {
        println!("{n:>6}  {word}");
    }
    Ok(())
}

fn main() {
    if let Err(e) = run() {
        eprintln!("error: {e}");
        std::process::exit(1);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn counts_and_orders() {
        let rows = count_words("the cat and the hat, the end.");
        assert_eq!(rows[0], ("the".to_string(), 3));
        assert_eq!(rows.len(), 5);
    }

    #[test]
    fn blank_input_yields_no_rows() {
        assert!(count_words("  \n\t ").is_empty());
    }
}
```

Two details worth knowing: `entry(..).or_insert(0)` returns `&mut usize` and the `*` dereferences it, and `split` takes a closure because `Pattern` is implemented for `char`, `&str` and closures, which is why string APIs look polymorphic.

Ownership, borrowing and lifetimes in one screen:

```rust
fn takes_ref(s: &str) -> usize { s.len() }        // borrows; caller keeps ownership
fn takes_owned(s: String) -> usize { s.len() }    // moves; caller loses the value

fn demo() {
    let owned = String::from("hi");
    let n = takes_ref(&owned);                    // &String deref-coerces to &str
    let k = takes_owned(owned.clone());           // deliberate copy, not a borrow-checker fix
    assert_eq!(n, k);
    // let _ = takes_owned(owned); println!("{owned}");   // E0382: borrow of moved value
}

// One input means the output borrows from it; elision handles this.
fn first_word(s: &str) -> &str { s.split_whitespace().next().unwrap_or("") }

// Two inputs means you must say which one the output borrows from.
fn longest<'a>(a: &'a str, b: &'a str) -> &'a str { if a.len() >= b.len() { a } else { b } }
```

Enums carry data and `match` must be exhaustive. That combination is why adding a variant breaks compilation everywhere it matters, and it is the core of the language's reliability reputation.

```rust
#[derive(Debug, Clone, PartialEq)]
enum Job {
    Queued { id: u64, attempts: u8 },
    Running { id: u64, started: std::time::Instant },
    Done { id: u64, ok: bool },
}

fn retryable(job: &Job) -> bool {
    match job {
        Job::Queued { attempts, .. } => *attempts < 3,
        Job::Running { .. } => false,
        Job::Done { ok, .. } => !ok,
    }
}
```

Traits are the abstraction mechanism, and generics versus `dyn` is a performance decision as much as a design one: generics monomorphise (one copy per concrete type, static dispatch, inlinable), `dyn Trait` is a vtable (one copy, indirect call).

```rust
trait Repo { fn get(&self, id: usize) -> Option<&str>; }

fn live_count<R: Repo>(r: &R, ids: &[usize]) -> usize {   // static dispatch
    ids.iter().filter(|&&id| r.get(id).is_some()).count()
}
```

Modules are file-based and private by default: `pub` on the item, `pub(crate)` for internal API, `pub(super)` for the parent. `mod foo;` in `lib.rs` looks for `foo.rs` or `foo/mod.rs`. `use` brings names into scope; it does not load or link anything.

## Project structure

```text
repo/
  Cargo.toml               metadata, deps, profiles, features, [[bin]] targets
  Cargo.lock               commit for binaries and services; optional for libraries
  rust-toolchain.toml      pins channel + components so CI matches local exactly
  .cargo/config.toml       target linker flags, aliases, registries
  src/
    main.rs                binary root: parse args, call the lib, map errors to exit codes
    lib.rs                 library root: the logic, `pub mod` declarations
    error.rs               one error enum for the crate + `impl std::error::Error`
    bin/admin.rs           extra binary target, named `admin`
  tests/
    integration.rs         integration tests — link the lib as an external crate
    common/mod.rs          shared helpers; `mod.rs` so it is not its own test target
  benches/throughput.rs    criterion benchmarks; needs `harness = false`
  examples/basic.rs        `cargo run --example basic`
  build.rs                 only for codegen or native linking; runs arbitrary code
```

The layout mistakes that cost the most hours. **Logic in `main.rs`** — integration tests cannot reach a binary crate, so the logic gets copied or left untested; keep `main.rs` to argument parsing and error-to-exit-code mapping. **`tests/helpers.rs`** — every `.rs` directly under `tests/` compiles as its own crate with its own harness, so a helpers file becomes a test binary with zero tests; use `tests/common/mod.rs`. **No `[workspace]`** — several crates without a workspace root each resolve their own versions, and `cargo tree -d` shows three copies of `serde`. **Non-additive features** — Cargo unifies features across the graph, so `--features full` and `--features minimal` must both build; test with `cargo hack --feature-powerset check`. **An unreviewed `build.rs`** — it runs at build time with your user's permissions on every machine, including CI.

```toml
# workspace root Cargo.toml
[workspace]
members = ["crates/core", "crates/api", "crates/cli"]
resolver = "3"

[workspace.package]
edition = "2024"
rust-version = "1.85"

[workspace.dependencies]
serde = { version = "1", features = ["derive"] }
tokio = { version = "1", features = ["rt-multi-thread", "macros"] }
thiserror = "2"

[profile.release]
lto = "thin"
codegen-units = 1
debug = "line-tables-only"    # keeps production backtraces readable
```

## Toolchain

```bash
# create and pin
cargo new --bin app && cd app        # --lib for a library; cargo init in an existing dir
rustup toolchain install stable
rustup component add clippy rustfmt rust-src
rustup override set stable           # per-directory; or commit rust-toolchain.toml

# dependencies
cargo add serde --features derive
cargo add tokio --features rt-multi-thread,macros
cargo add --dev criterion
cargo update                         # bump within semver ranges, rewrite Cargo.lock
cargo update -p serde --precise 1.0.219
cargo tree -d                        # duplicate versions in the graph
cargo tree -i serde                  # who depends on serde
cargo tree -e features -i tokio      # which features pulled tokio in

# build and run
cargo check                          # fastest feedback: type-check, no codegen
cargo check --all-targets            # include tests, benches, examples
cargo build --release
cargo run -- --flag value
cargo run --bin admin -- --dry-run

# test
cargo test                           # unit + integration + doc tests
cargo test --lib                     # unit only: the fast loop
cargo test -- --nocapture            # show println!/dbg! output
cargo test -- --test-threads=1       # serialise to hunt shared-state bugs
cargo test --no-default-features --features minimal
cargo nextest run                    # process-per-test, better output

# lint, format, docs
cargo clippy --all-targets --all-features -- -D warnings
cargo fmt --check
cargo fix --edition                  # mechanical edition migration

# audit, package, publish
cargo audit                          # RUSTSEC advisories
cargo deny check                     # licences, advisories, bans, duplicates
cargo package --list                 # exactly what goes into the .crate
cargo publish --dry-run
cargo build --target wasm32-unknown-unknown --release

# debug and profile
RUST_BACKTRACE=1 cargo run
rust-gdb --args ./target/debug/app --flag     # break main, run, bt, frame N, info locals
cargo expand                         # macro-expanded source (cargo-expand)
cargo flamegraph --bin app           # needs perf permissions; writes flamegraph.svg
cargo +nightly miri test             # UB detection; rustup +nightly component add miri
```

```toml
# rust-toolchain.toml — the cheapest reproducibility win available
[toolchain]
channel = "1.100.1"
components = ["clippy", "rustfmt", "rust-src"]
targets = ["x86_64-unknown-linux-musl"]
profile = "minimal"
```

Two underused commands: `cargo check --all-targets` catches test-only and bench-only compile errors in seconds instead of after a full `cargo test`, and `cargo tree -e features -i somecrate` answers "why is this in my binary at all" — usually a default feature you never asked for.
## Idioms that matter

- **`?` for propagation, context at the boundaries.** `thiserror` derives typed errors for a library so callers can match on them; `anyhow` gives one boxed error with context for a binary. Never `unwrap()` on anything a user, file, socket or env var can influence.
- **`&str` and `&[T]` in parameters, `String` and `Vec<T>` in structs.** `&String` does not coerce down to `&str`, so a `&String` parameter forces every caller to own a `String`.
- **Clone only when ownership genuinely needs a copy.** A clone added to silence the borrow checker usually means a struct owns data it should borrow, or a function borrows longer than it uses.
- **`match` must be exhaustive, and that is the feature.** `if let` / `let ... else` for the single arm; `#[non_exhaustive]` on public enums you intend to extend.
- **Iterators over index loops:** `.map().filter().collect()`, `.windows(2)`, `.chunks(n)`, `.zip`. They usually optimise well, but equal performance and bounds-check elimination are not guaranteed — measure the hot path.
- **Derive the boring traits:** `#[derive(Debug, Clone, PartialEq, Eq, Hash)]`. `Debug` is not optional; it is what makes `unwrap`, `assert_eq!` and test failures readable.
- **Newtype your identifiers and units.** `struct UserId(u64)` and `struct OrderId(u64)` turn a swapped argument into a compile error.
- **Make invalid states unrepresentable:** `enum State { Pending { since: Instant }, Done { at: Instant } }` beats a struct with `Option` fields kept consistent by convention.
- **Concurrency:** `Arc<Mutex<T>>` for shared mutable state, `std::sync::mpsc` or `crossbeam-channel` for messages, `rayon` for data-parallel iterators. In async code, `tokio::spawn` for tasks and `spawn_blocking` for anything blocking.
- **Annotate lifetimes only when the compiler asks.** Three named lifetimes on one function means it does too much.

The same function twice:

```rust
// Before: allocates, panics, and hides the failure mode in the signature.
fn domain_of(email: &str) -> String {
    let parts: Vec<&str> = email.split('@').collect();
    parts[1].to_lowercase()      // index panic on a bare "@"
}

// After: no allocation, absence is in the type, the borrow survives.
fn domain_of(email: &str) -> Option<&str> {
    let (_, domain) = email.split_once('@')?;
    if domain.is_empty() { None } else { Some(domain) }
}

// The caller decides how absence is handled.
match domain_of(input) {
    Some(d) if d.ends_with("acme.com") => Allow,
    Some(_) => Deny,
    None => return Err(BadEmail),
}
```

The same loop, which is where most accidental allocation lives: `rows.iter().map(|r| r.id).filter(|&id| is_live(id)).sum()` allocates nothing, while `collect()` into two intermediate `Vec`s does three passes and two allocations.

## Common tasks, with code

**Read a file line by line without loading it:** `BufReader::new(File::open(path)?).lines()` yields `io::Result<String>` per line, so `?` inside the loop keeps the first I/O error and nothing is buffered beyond one line.

**JSON with serde**, the derive path you will use most:

```rust
use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
#[serde(rename_all = "snake_case", deny_unknown_fields)]
struct Order {
    id: u64,
    #[serde(default)] note: String,
    total_cents: i64,
    #[serde(skip_serializing_if = "Option::is_none")] coupon: Option<String>,
}

fn roundtrip(s: &str) -> Result<Order, serde_json::Error> {
    let o: Order = serde_json::from_str(s)?;   // deny_unknown_fields rejects surprises
    serde_json::to_string_pretty(&o)?;
    Ok(o)
}
```

**A CLI with clap** instead of hand-parsing `args()`: derive `Parser` on a struct, put `#[arg(short, long, default_value_t = 0)]` on each field, and `Cli::parse()` gives you typed values, `--help` and `--version` for free.

**Async fan-out with a timeout and a concurrency cap** — the shape that survives production. Note the two timeouts: the client timeout bounds the whole request, the `timeout()` wrapper bounds a hung connection. Either alone leaves a class of stall.

```rust
use std::time::Duration;
use tokio::time::timeout;

async fn fetch_all(urls: Vec<String>) -> Vec<Result<String, String>> {
    let client = reqwest::Client::builder()
        .timeout(Duration::from_secs(5))
        .build()
        .expect("static client config");
    let sem = std::sync::Arc::new(tokio::sync::Semaphore::new(16));
    let mut out = Vec::with_capacity(urls.len());
    for url in urls {
        let (client, sem) = (client.clone(), sem.clone());
        out.push(tokio::spawn(async move {
            let _permit = sem.acquire_owned().await.map_err(|e| e.to_string())?;
            match timeout(Duration::from_secs(10), client.get(&url).send()).await {
                Ok(Ok(resp)) => resp.text().await.map_err(|e| e.to_string()),
                Ok(Err(e)) => Err(e.to_string()),
                Err(_) => Err("timed out".into()),
            }
        }));
    }
    let mut results = Vec::with_capacity(out.len());
    for h in out {
        results.push(h.await.map_err(|e| e.to_string()).and_then(|r| r));
    }
    results
}
```

**A blocking call inside an async service**, done correctly:

```rust
async fn hash_file(path: std::path::PathBuf) -> std::io::Result<[u8; 32]> {
    tokio::task::spawn_blocking(move || std::fs::read(&path).map(|b| sha256(&b)))
        .await
        .map_err(|e| std::io::Error::other(e.to_string()))?
}
```

**A property test**, which finds the input classes you would never write by hand: `proptest!` with `a in ".*"` generates the strings, and `prop_assert!(grown >= base)` states the invariant instead of one example of it.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `unwrap()` / `expect()` on runtime input | Panic in production on a missing field or a closed socket | `?` with a typed error, `unwrap_or_else`, `ok_or_else`, or a `match` |
| `MutexGuard` held across `.await` | `future cannot be sent between threads safely` — the guard is not `Send` | Scope the guard in a block ending before the await, or use `tokio::sync::Mutex` |
| Blocking inside an async task | The runtime stalls; latency spikes under load with no error | `spawn_blocking`, `tokio::fs`, async clients |
| Index panic | `index out of bounds: the len is 3 but the index is 5` | `.get(i)`, `.first()`/`.last()`, iterate instead of index |
| Slicing off a char boundary | `byte index 3 is not a char boundary` on any non-ASCII input | `char_indices()`, `chars()`, or `get(..)` returning `Option` |
| Integer overflow in release | Silent wraparound (debug panics, release does not) | `checked_*`/`saturating_*`/`wrapping_*`, or `overflow-checks = true` |
| Two locks in different orders | Deadlock: hangs with no error and no CPU use | One documented global lock order, or replace the second lock with a channel |
| `Rc`/`Arc` cycle | Memory grows without bound; `Drop` never runs | `Weak` for the back edge, or restructure to a tree |
| Unbounded channel | Memory grows until OOM under load | Bounded channel with `try_send` and backpressure, or a semaphore |
| `clone()` to appease the borrow checker | Correct but 10× slower in a hot loop | Restructure ownership; borrow, or `Cow<'_, T>` |
| `unsafe` without a safety argument | Undefined behaviour that miri would flag | A `// SAFETY:` comment naming the invariant, plus `cargo miri test` in CI |
| `dyn Trait` in a hot loop | A virtual call per element, blocking inlining | Generics or `impl Trait` for static dispatch; `dyn` at boundaries only |
| Float `==` | `f64` is `PartialEq` but not `Eq`; NaN never equals itself | Compare within an epsilon, or use an ordered wrapper |
| Async recursion | `recursion in an async fn requires boxing` | `Box::pin` the future, or convert to a loop |
| `current_dir()` in a library | Works in tests, wrong when run as a service | Take a path parameter; let the binary decide |

## Debugging

`rust-gdb ./target/debug/app` (or `rust-lldb`, or CodeLLDB) gives pretty-printers for `Vec`, `String`, `HashMap` and enums, so `info locals` shows real values rather than pointers. Build in debug mode — release optimises variables away and inlines frames until the backtrace is unreadable. For a live service, `gdb -p <pid>` plus `thread apply all bt` finds a deadlock in seconds.

The top frame is the panic site; the frames below are the call chain. The panic message plus the *first* frame that is your code is where the invariant broke. `RUST_BACKTRACE=full` adds the `at src/...` lines. A panic inside `.unwrap()` on a dependency's `Result` usually means you passed bad configuration, not that the dependency is broken. In async code the backtrace is often truncated at the executor's poll loop; use `tracing` spans or `tokio-console` for the logical call chain instead.

```bash
RUST_BACKTRACE=1 cargo run                  # backtrace on panic
dbg!(&value);                               # prints file:line and the value; returns it
cargo expand | less                         # what the macro actually generated
cargo +nightly miri test                    # UB in unsafe code
rust-gdb -ex run -ex bt ./target/debug/app  # batch mode
RUSTFLAGS="-C overflow-checks=on" cargo run --release   # catch wraparound
```

The three tells: (1) `does not live long enough` reported at a temporary is almost always a missing `let` binding — name the temporary and the error moves; (2) `cannot borrow as mutable more than once` means two overlapping borrows, so shrink one scope rather than cloning; (3) a panic with a plausible index or slice means the data is not what you think — print the length and the byte offset, and remember byte indices are not character indices.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `E0382: borrow of moved value` | The value was moved into a call and used afterwards | Borrow (`&x`) instead of passing by value, or clone deliberately |
| `E0502: cannot borrow as mutable because it is also borrowed as immutable` | Two overlapping borrows of one value | End the first borrow earlier — bind it to a shorter scope |
| `E0499: cannot borrow as mutable more than once at a time` | Two `&mut` alive at once | Sequence them, or use `split_at_mut`/`iter_mut` for disjoint access |
| `E0597: borrowed value does not live long enough` | A reference outlives its owner, often a temporary | Bind the owner to a `let`, or take ownership |
| `E0515: cannot return value referencing local variable` | Returning a reference into a local | Return the owned value, or `Cow`/an index |
| `E0106: missing lifetime specifier` | The compiler cannot infer which input the output borrows from | Add `<'a>` tying the output to the right input |
| `E0308: mismatched types` | `expected &str, found String` or the reverse | Add `&`, or call `.to_string()`/`.as_str()` |
| `E0277: the trait bound ... is not satisfied` | A missing `impl`, often a forgotten `#[derive]` | Read the note: it names the exact trait and type |
| `E0433: failed to resolve: use of undeclared crate or module` | Missing `use`, or the dependency is not in `Cargo.toml` | `cargo add <crate>`, then `use crate::...` |
| `E0004: non-exhaustive patterns` | A `match` misses a variant, often one just added | Add the arm; `_ =>` only for genuinely irrelevant cases |
| `E0599: no method named ... found` | Missing trait import, or the type is not what you think | `use TraitName;`, and pin the type with `let _: () = x;` |
| `E0716: temporary value dropped while borrowed` | A temporary created in an expression is destroyed at the end of the statement while a reference to it survives | Bind it with `let tmp = ...;` before the borrow, or return the owned value |
| `failed to select a version for ...` | Two deps want incompatible versions of a third | `cargo tree -d`, then `cargo update -p x --precise`, or a `[patch]` |

## Performance

Where the cost is: allocation in hot loops (`Vec` growth, `String` building, a `Box` per element), clones that copy buffers, the default SipHash in a map lookup on a hot path, `dyn` dispatch blocking inlining, and I/O syscalls one element at a time. Rust makes the constant factor small, so algorithmic and allocation costs dominate almost everything else.

Measure in release mode: `cargo build --release`, then `perf record -g` with `perf report`, or `cargo flamegraph` for an SVG. Debug builds are 10–50× slower with different allocation behaviour, so a debug profile is misleading. Use `dhat` for allocation counts and `criterion` for micro-benchmarks; never trust a hand-rolled `Instant::now()` loop the optimiser can delete.

Wins in order: (1) fix the algorithm — an O(n²) `Vec::contains` loop is the entire problem; (2) remove per-iteration allocation — hoist the buffer, `with_capacity`, reuse with `clear()`; (3) eliminate clones — `&str`/`&[T]` in, `Cow` out where it varies; (4) a faster hasher (`rustc-hash`, `ahash`) for non-adversarial maps; (5) batch I/O — `BufReader`/`BufWriter`, one `write_all` of a built buffer; (6) `rayon` for data parallelism on a genuinely large collection; (7) `SmallVec`/`arrayvec` for collections almost always under eight elements.

Wasted effort: turning on LTO, `codegen-units = 1` and `panic = "abort"` before you have a profile — build times go from seconds to minutes for single-digit percentages, while one removed allocation in a hot loop buys multiples. Hand-adding `#[inline]` is equally wasted; the compiler already inlines across crates through generics.

## Testing and CI

Three test kinds, three purposes: unit tests in `#[cfg(test)] mod tests` beside the code (fast, can reach private items); integration tests in `tests/` against the public API only (catches API ergonomics); doc tests in `///` comments, which run as tests and therefore cannot drift from the documentation. `cargo test --doc` is the cheapest documentation-correctness check there is.

```yaml
name: ci
on: [push, pull_request]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: dtolnay/rust-toolchain@stable
        with: { components: "clippy, rustfmt" }
      - uses: Swatinem/rust-cache@v2
      - run: cargo fmt --all --check
      - run: cargo clippy --all-targets --all-features -- -D warnings
      - run: cargo test --all-features
      - run: cargo test --no-default-features
      - run: cargo audit
      - run: cargo deny check
```

Add in proportion to how much `unsafe` you own: `cargo +nightly miri test`, `cargo llvm-cov` with a coverage floor, `cargo hack --feature-powerset check` for the feature matrix, and `cargo vet` or a pinned reviewed `Cargo.lock`. `cargo nextest` replaces the libtest runner for per-test process isolation and machine-readable output, but it does not run doc tests — keep `cargo test --doc` in the job.

## Security

- **`unsafe` with an unstated invariant.** A wrong slice length or a `transmute` between incompatible layouts is undefined behaviour, and in a networked service that is exploitable memory corruption. Fix: a `// SAFETY:` comment naming the invariant, `cargo miri test` in CI, and a safe abstraction such as `split_at_mut`.
- **Panics as denial of service.** `unwrap()`, array indexing and debug-mode overflow abort the request or the process when an attacker controls input. Fix: `?` on every external path, `get()` instead of `[]`, `checked_*` arithmetic; `catch_unwind` as a last-resort net, never as control flow.
- **Unbounded parsing of untrusted input.** A 2 GB JSON body, a deeply nested document or a decompression bomb exhausts memory or stack. Fix: a body-size limit at the server, `deny_unknown_fields`, a depth limit, and `regex` (linear time) rather than a backtracking engine.
- **Supply chain and `build.rs`.** `build.rs` and proc macros execute arbitrary code during `cargo build`, so a malicious crate compromises the developer machine and CI, not just the binary. Fix: `cargo audit` and `cargo deny check` in CI, `cargo vet` or a reviewed pinned `Cargo.lock`, and dependency cooldowns (min-publish-age) so a freshly published malicious version is not picked up in its first hours.
- **Command injection.** `Command::new("sh").arg("-c").arg(user_input)` is shell injection. Fix: `Command::new("binary").arg(value)`, no shell, and an allow-list where a value must reach one.
- **Path traversal.** `root.join(user_supplied)` with an absolute or `..` component escapes the root, and `canonicalize` alone still follows symlinks out. Fix: reject components that are not `Component::Normal`, then canonicalize and check the result starts with the canonical root.
- **Config trusted blindly.** A missing secret becomes `unwrap_or_default()` — an empty key that silently disables auth. Fix: fail fast at startup with a typed config error; never default a credential.
- **Timing-unsafe secret comparison.** `==` on tokens short-circuits at the first differing byte. Fix: `subtle::ConstantTimeEq` for tokens, MACs and hashes.

## Concurrency in practice

`std::thread` gives one OS thread per `spawn`, each with its own stack and a join handle. They are cheap by process standards (tens of microseconds to start, a few MB of virtual address space) and expensive by async standards, so the split is: threads for CPU-bound work and for the handful of blocking jobs a service genuinely has; tasks for I/O fan-out. Mixing the two without knowing which one you are in is where most incidents start.

**A worker pool with `std::thread`, done correctly.** Note the three things that are usually wrong in hand-rolled versions: the sender clones are dropped before collecting, so the receiver loop terminates; `join` is called so a panicking worker is not silently lost; and the work is split by `chunks` so no lock is needed on the job list.

```rust
use std::sync::mpsc;
use std::thread;

fn main() {
    let jobs: Vec<u64> = (1..=100).collect();
    let (tx, rx) = mpsc::channel::<u64>();

    let mut handles = Vec::new();
    for part in jobs.chunks(25) {
        let part = part.to_vec();
        let tx = tx.clone();
        handles.push(thread::spawn(move || {
            for j in part {
                tx.send(j * j).expect("collector gone");
            }
        }));
    }
    drop(tx);                       // without this, `rx.iter()` never ends

    let total: u64 = rx.iter().sum();   // collect while workers run
    for h in handles {
        h.join().expect("worker panicked");   // propagate, do not swallow
    }
    assert_eq!(total, (1..=100u64).map(|n| n * n).sum());
    println!("{total}");
}
```

`mpsc::sync_channel(64)` instead of `channel()` gives backpressure: `send` blocks when the buffer is full, which is what you want when the producer can outrun the consumer. An unbounded `channel()` on a producer that is faster than its consumer is a memory leak with extra steps.

**Scoped threads remove most `Arc` from this kind of code.** `std::thread::scope` (1.63) lets a spawned thread borrow the parent's stack, so a `&Vec<T>` can be shared without reference counting, and the scope will not return until every thread inside it has finished.

```rust
fn main() {
    let data = vec![3, 1, 4, 1, 5, 9, 2, 6];
    let (lo, hi) = data.split_at(4);          // disjoint &[i32] slices
    let (a, b) = std::thread::scope(|s| {
        let h1 = s.spawn(|| lo.iter().sum::<i32>());
        let h2 = s.spawn(|| hi.iter().sum::<i32>());
        (h1.join().unwrap(), h2.join().unwrap())
    });
    assert_eq!(a + b, data.iter().sum::<i32>());
}
```

**Shared mutable state.** `Mutex<T>` on its own is fine; the mistakes are holding the guard too long and taking two locks in an order that differs between code paths. `parking_lot::Mutex` is faster, does not poison, and has no `Result` to unwrap, which is why it shows up in services. `RwLock` helps only when reads vastly outnumber writes and the read section is long enough to pay for the bookkeeping.

`std::sync::Mutex::lock` returns `Result<MutexGuard, PoisonError>`: a panic while the guard was held poisons the mutex and every later `lock()` returns `Err`. That is a feature — the data may be half-updated — but in practice most services call `.unwrap()` and die at the first poisoned lock, which is worse than recovering. Decide explicitly: either `unwrap_or_else(PoisonError::into_inner)` and accept the data, or treat poisoning as fatal.

For a value initialised once, `OnceLock<T>` (1.70) or `LazyLock<T>` (1.80) replaces the `lazy_static!` crate:

```rust
use std::sync::LazyLock;

static CONFIG: LazyLock<Config> = LazyLock::new(|| Config::from_env().expect("config"));
```

**Atomics.** `AtomicUsize::fetch_add(1, Ordering::Relaxed)` is correct for a counter you only read for metrics; use `Acquire`/`Release` when the atomic is the flag that publishes other data, and `SeqCst` when you cannot state why the weaker ordering is enough. A relaxed counter that gates a `shutdown` flag is the classic wrong answer.

**Async tasks.** A `tokio::spawn` task is a `Future` polled by the runtime on a fixed pool of worker threads; it can migrate between threads at every `.await`, which is why the future must be `Send`. Consequences worth memorising:

- A task that blocks (file I/O, `std::sync::Mutex` contention, CPU work over a millisecond) blocks a worker thread, and the runtime does not compensate. `spawn_blocking` or `tokio::fs` is the fix.
- Dropping a `JoinHandle` detaches the task; the task keeps running and its panic is lost. Abort it explicitly if you want cancellation.
- Futures are cancel-safe only where the operation can be dropped mid-flight without losing data. `sleep`, `Notify::notified`, `mpsc::Receiver::recv` and `Semaphore::acquire` are cancel-safe. A partial `AsyncReadExt::read` inside `select!` is not — the bytes read before the other branch won are discarded.

```rust
use std::time::Duration;
use tokio::time::{sleep, timeout};

/// Returns whichever finishes first; the loser is dropped, i.e. cancelled.
async fn race(a: Duration, b: Duration) -> &'static str {
    tokio::select! {
        _ = sleep(a) => "a",
        _ = sleep(b) => "b",
    }
}

async fn with_deadline(url: &str) -> Result<String, String> {
    match timeout(Duration::from_secs(3), reqwest::get(url)).await {
        Ok(Ok(resp)) => resp.text().await.map_err(|e| e.to_string()),
        Ok(Err(e)) => Err(e.to_string()),
        Err(_) => Err("deadline exceeded".into()),
    }
}

#[tokio::main]
async fn main() {
    assert_eq!(race(Duration::from_millis(10), Duration::from_millis(50)).await, "a");
    println!("{:?}", with_deadline("https://example.com").await);
}
```

For a set of tasks you spawn dynamically, `tokio::task::JoinSet` collects results as they finish and aborts the rest when dropped — that is structured concurrency, and it is the correct default over a `Vec<JoinHandle>` you forget to join. Graceful shutdown is `tokio_util::sync::CancellationToken`: clone it into every task, `select!` on `token.cancelled()` in each loop, and cancel the root on SIGTERM.

Two operational notes. `RUST_LOG=tokio=trace` plus `tokio-console` shows per-task poll time, waker counts and busy time, which finds a starving task in minutes where a profiler shows only a hot poll loop. And `#[tokio::main]` defaults to a multi-thread runtime: `#[tokio::main(flavor = "current_thread")]` in tests makes them deterministic and catches accidental blocking by hanging instead of quietly working.

## Interop and FFI

Rust talks to C directly and to everything else through a C-shaped or generated boundary. The rules below are the ones that produce memory corruption when broken.

**Exposing Rust to C.** `#[repr(C)]` on every struct that crosses the boundary, `extern "C"` on every function, and — in the 2024 edition — `#[unsafe(no_mangle)]` instead of `#[no_mangle]`, because attributes that change linkage are now themselves `unsafe`.

```rust
#[repr(C)]
#[derive(Debug, Clone, Copy)]
pub struct Point { pub x: f64, pub y: f64 }

/// # Safety
/// Both pointers must be valid for reads of one `Point` for the duration of the call.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn distance(a: *const Point, b: *const Point) -> f64 {
    let (a, b) = unsafe { (&*a, &*b) };        // the unsafe op needs its own block
    ((a.x - b.x).powi(2) + (a.y - b.y).powi(2)).sqrt()
}
```

Generate the header with `cbindgen --lang c --output include/lib.h` rather than writing it by hand; a hand-written header that drifts from the `#[repr(C)]` struct is a silent ABI break.

**Strings across the boundary.** C wants NUL-terminated `char*`, Rust's `String` is not NUL-terminated and may contain interior NULs. `CString::new(s)?` fails on an interior NUL — that failure is real data, not a formality. On the way in, `CStr::from_ptr(p).to_string_lossy()`; never `from_utf8_unchecked` on foreign bytes.

**Ownership across the boundary.** Two patterns, and only two:

- Rust allocates and frees: return an opaque `Box::into_raw(Box::new(v)) as *mut c_void`, and require the caller to hand it back to a `drop` function that does `unsafe { drop(Box::from_raw(p)) }`. The caller must never free it with `free()`; the allocators differ.
- C allocates and frees: the function borrows for the call only, and nothing is retained.

**Panics must not unwind into C.** An unwind that crosses an `extern "C"` frame is not something the other language can handle. Current toolchains abort the process instead of unwinding past that boundary, but do not rely on it: wrap the body in `std::panic::catch_unwind` and return an error code, and compile the cdylib with `panic = "abort"` if the host cannot tolerate a process exit.

**Consuming C.** `bindgen` generates the bindings from a header (`bindgen wrapper.h -o src/bindings.rs`); put the output in `OUT_DIR` via a `build.rs` so it is regenerated, and keep a checked-in copy only if the build must work without libclang. Link with `#[link(name = "foo")]` or `build.rs` emitting `cargo:rustc-link-lib=foo` and `cargo:rustc-link-search=native=/opt/foo/lib`.

**Higher-level bridges**, each with its own cost model:

| Target | Crate | Notes |
|---|---|---|
| Python extension | `pyo3` + `maturin` | `#[pyfunction]`, `#[pymodule]`; GIL handling is explicit in recent versions, and `Python::allow_threads` is what makes CPU work parallel |
| Node addon | `napi-rs` | Prebuilt binaries per platform; async functions return `Promise` |
| WebAssembly | `wasm-bindgen` | `wasm-pack build --target web`; strings copy across the boundary, so batch calls |
| C++ | `cxx` | Generates both sides of a safe bridge; preferable to hand-written `extern "C"` for anything with `std::string` or `std::unique_ptr` |
| Bare metal | `no_std` + `embedded-hal` | No allocator unless you bring one; `panic_handler` and `#[alloc_error_handler]` are yours to write |

The cost that surprises people: every crossing copies or pins, and a Python call per element is 100× slower than a Python call per batch. Design the boundary as "one call, one buffer", not "one call, one item".

## Ecosystem and libraries

The crate set that covers most work, with the decision each one encodes. Check crates.io for the current version and last release date before pinning — this ecosystem moves faster than any table.

| Need | Crate | Note |
|---|---|---|
| Serialisation | `serde`, `serde_json`, `toml`, `bincode` | Derive `Serialize`/`Deserialize`; `deny_unknown_fields` on anything from outside |
| Async runtime | `tokio` | `rt-multi-thread` + `macros`; `smol`/`async-std` if you want something smaller |
| HTTP client | `reqwest` | Set `.timeout()` and `.connect_timeout()` explicitly; the defaults are "forever" |
| HTTP server | `axum`, `actix-web` | `axum` composes with `tower` middleware; both are production-grade |
| Postgres/MySQL/SQLite | `sqlx` (async, compile-time checked queries) or `diesel` (sync, DSL) | `sqlx` needs a live database or a cached schema at compile time |
| CLI parsing | `clap` with the `derive` feature | Gives `--help`, `--version`, validation and shell completions |
| Logging and tracing | `tracing`, `tracing-subscriber` | Spans carry request context through async tasks; `log` alone cannot |
| Errors | `thiserror` (libraries), `anyhow` (binaries) | Both, in the same workspace, is the normal split |
| Data parallelism | `rayon` | Change `iter()` to `par_iter()`; measure before and after |
| Channels | `crossbeam-channel` | MPMC, `select!`, bounded or not; `std::mpsc` is single-consumer |
| Regex | `regex` | Linear time by construction; no backreferences or lookaround, deliberately |
| Dates and times | `chrono`, `time`, `jiff` | All three are in use; `jiff` is the newest and timezone-aware by design |
| IDs | `uuid` | `v4` needs the `getrandom` feature on no_std targets |
| Ordered maps | `indexmap` | Insertion order preserved; `HashMap` iteration order is randomised per process |
| Testing extras | `proptest`, `insta`, `assert_cmd`, `tempfile` | Property tests, snapshot tests, CLI assertions, temp dirs |
| Benchmarks | `criterion` | Statistical, and it warms up properly |

Selection rules that hold regardless of the table:

- **Check the maintenance signal, not the download count.** A crate with 40 million downloads and no release in three years is a liability. Look at the last release date, the open-issue count, and whether the MSRV is stated.
- **Read the dependency tree before adding.** `cargo tree -p <crate> --depth 2` on a "small utility" that pulls `tokio` and `openssl` into a WASM target is a common surprise. `cargo tree -d` afterwards shows whether it duplicated a version you already had.
- **`0.x` versions may break in a patch release.** Semver allows it. Pin with `=` or accept that `cargo update` can break the build.
- **The MSRV you advertise is a promise.** `rust-version` in `Cargo.toml` is enforced at resolve time since Cargo 1.84 — a dependency that requires a newer compiler is a hard resolution error, not a mysterious failure later.
- **Typosquats exist.** `cargo add` resolves the exact name from crates.io; check the repository link on the crate page before the first build in a new project.

## Where it hurts at scale

None of this is a reason not to use Rust. It is the set of costs you accept knowingly.

- **Compile times are the tax.** A medium service takes 2–10 minutes cold and 2–20 seconds incremental. The wins, in order: split the workspace so leaf crates change rarely; `cargo check` in the edit loop rather than `cargo build`; `sccache` for CI; a faster linker (`lld` or `mold` via `-C link-arg=-fuse-ld=mold`); and avoid a dependency that monomorphises heavily into your hot crate. `lto = "thin"` and `codegen-units = 1` in the release profile add minutes to every release build for single-digit percentages — turn them on when you have measured, not by default.
- **Monomorphisation bloats binaries.** A generic function called with 200 types is 200 copies of the machine code. On embedded and WASM targets this shows up as size; the fix is to move the non-generic part into a concrete inner function and keep the generic outer one thin.
- **The async ecosystem is not standardised.** Every library brings its own runtime assumptions; `async-std` and `tokio` do not mix, and an HTTP client built for one will not run on the other. Choosing Tokio is choosing a de facto platform.
- **Unsafe is in your dependency tree, not only in your code.** `cargo geiger` counts it; `cargo audit` and `cargo deny` are the minimum controls, and `cargo vet` or a reviewed lockfile is what regulated environments end up at.
- **Hiring and review cost is real.** Ownership is learnable in weeks and fluent in months; a team of two Rust engineers with no review process will produce `unwrap`-riddled code as fast as any other team produces null-pointer bugs. The review checklist in this file is the compensating control, and it has to be enforced by CI, not by goodwill.
- **No stable ABI means no plugin ecosystem in the C sense.** Dynamically loading a Rust `dylib` built by a different compiler version is unsupported. Plugins go through C ABI, WASM, or a subprocess.
## Style and conventions

The compiler enforces correctness; conventions exist so a reader can predict where things are. These are the ones that pay for themselves.

- **Naming is fixed by the language, not the team.** `snake_case` functions and modules, `UpperCamelCase` types and enum variants, `SCREAMING_SNAKE_CASE` consts and statics, `snake_case` crate names. Acronyms are one word: `HttpClient`, not `HTTPClient`.
- **One type per file, impls beside it.** `src/order.rs` holds `Order` and its inherent `impl`; trait impls live next to the type unless the trait is the organising idea, in which case `src/repo.rs` with all `impl Repo for X` is more readable. Consistency beats either rule.
- **`rustfmt` defaults, no argument.** Every deviation in `rustfmt.toml` is a discussion in every PR; `imports_granularity` and `group_imports` are the two worth setting, and both are unstable options needing a nightly rustfmt or `unstable_features = true`.
- **Visibility is the API design.** `pub(crate)` is the right default for anything not meant to leave the crate; a `pub` field on a public struct is a permanent commitment. Prefer a private field plus an accessor over `pub`, and `#[non_exhaustive]` on public structs and enums you expect to grow.
- **Doc comments are tests.** A `///` example in a fenced `rust` block runs under `cargo test --doc`, so a documentation example that no longer compiles fails the build. Use `# ` to hide setup lines from the rendered docs.
- **State the invariant, not the mechanics.** `// SAFETY: len <= cap, and ptr was allocated by the global allocator` is useful; `// increment i` is noise. Clippy's `missing_safety_doc` lint enforces the first on public `unsafe fn`.
- **`#[must_use]` on anything with no side effect** — builders, guards, `Result`-returning pure functions. Ignoring it becomes a warning instead of a silent bug.
- **Errors are per-module, not per-crate.** One enum per module that can fail, converted upward with `From`, keeps the match arms local. A single 40-variant crate error is a sign the modules should have been crates.
- **Comment the why, delete the what.** A comment that restates the code rots into a lie; a comment that records the constraint ("must run before the TLS handshake, see #412") is the only thing that survives a refactor.
- **`#![warn(missing_docs)]` on library crates, plus `#![deny(unsafe_op_in_unsafe_fn)]`.** The second one is warn-by-default in the 2024 edition and forces every `unsafe` operation inside an `unsafe fn` into its own block with its own justification.

### A debugging session, end to end

The failure: a nightly batch job hangs at 03:40 and the supervisor kills it. Reproduce, then look at the process rather than the code.

```bash
cargo build                     # debug build: symbols and unoptimised locals
./target/debug/batch --date 2026-12-20 &   # in practice: under the scheduler
gdb -p $(pgrep -f 'batch --date') -batch -ex 'thread apply all bt'
```

Three threads are parked in `std::sync::mutex::Mutex::lock` and one is in `parking_lot`-style spin inside `OrderBook::apply`. Two lock orders, one deadlock. Confirm the identity of the locks from the backtrace frames (`book.rs:112` and `ledger.rs:88`), then fix it structurally: the ledger takes the book's lock while holding its own, and `book.rs` does the reverse. One documented global order — "always ledger before book" — plus a test that spawns two threads doing the opposing operations is the fix; `cargo nextest run --test-threads=1` will never reproduce it, so the test has to be concurrent.

## Review checklist

1. No `unwrap`/`expect` on anything a user, file, socket or env var can influence; every `expect` message states why it cannot fail.
2. Every `unsafe` block has a `// SAFETY:` justification and is covered by tests, ideally `cargo miri test`.
3. No `MutexGuard` held across `.await`; no blocking call inside an async task.
4. Every lock acquisition follows one documented order.
5. No `clone()` added purely to satisfy the borrow checker without a comment naming the ownership boundary.
6. Errors are typed at the library boundary (`thiserror`) and contextual at the binary boundary (`anyhow`); every `Err` arm has a test.
7. Integer arithmetic on sizes, offsets, money or counters is `checked_*`/`saturating_*`, or `overflow-checks` is on in release.
8. Indexing and slicing are guarded (`.get()`, `char_indices`) on any string or collection that can contain user data.
9. Channels are bounded; no `unbounded_channel` on a path with unbounded input.
10. `cargo clippy --all-targets --all-features -- -D warnings` and `cargo fmt --check` pass; `cargo audit` reports nothing new.
11. Public API types derive `Debug`; public enums that may grow are `#[non_exhaustive]`.
12. New dependencies are justified in the PR, and any with a `build.rs` or proc macro are called out explicitly.
13. The feature matrix builds (`--all-features` and `--no-default-features`).
14. `Cargo.lock` changes are reviewed as code, and `rust-version` matches what CI tests.

## Primary sources and version checks

Release statements, language semantics and tool behaviour here were checked against the official sources below on 2026-12-21. Third-party tool recommendations are workflow choices, not normative language requirements; confirm their current CLI options and supported compiler matrix against the versions the project pins. Before relying on a version-sensitive command, API, flag or security behaviour, check the exact version the target project uses and record it. If an official source moves, find its canonical replacement rather than substituting a third-party summary.

- [The Rust Programming Language — ownership](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html)
- [The Rust Reference — stable](https://doc.rust-lang.org/stable/reference/)
- [Rust Reference — behaviour considered undefined](https://doc.rust-lang.org/stable/reference/behavior-considered-undefined.html)
- [The Edition Guide](https://doc.rust-lang.org/edition-guide/)
- [The Cargo Book — reference](https://doc.rust-lang.org/cargo/reference/)
- [Rust release notes, per version](https://doc.rust-lang.org/stable/releases.html)
- [Rust release announcements](https://blog.rust-lang.org/releases/)
