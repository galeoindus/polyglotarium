# WebAssembly and WAT

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Stack machine bytecode with a typed s-expression text form (WAT); validation is static and total — a module either validates or does not load; types are `i32 i64 f32 f64 v128` plus `funcref`/`externref` |
| Runtime or VM | A validating JIT inside the host: browsers (V8, SpiderMonkey, JavaScriptCore), Node (`WebAssembly`), or standalone WASI runtimes (Wasmtime, Wasmer, WasmEdge, wazero) |
| Package and build tool | `wat2wasm`/`wasm-tools parse` for hand-written WAT; Rust `wasm32-unknown-unknown` + `wasm-bindgen`, Emscripten, TinyGo, AssemblyScript, Zig; `wasm-opt` (Binaryen) for size and speed |
| Test runner | The host's runner — `node --test`, Vitest/Jest in the browser build, or a WASI harness; `wasm-tools validate` as the first gate in CI |
| Linter | `wasm-tools validate` (spec validation) and `wasm-opt --lint` for structural problems; no style linter exists for WAT |
| Formatter | `wasm-tools print` normalises a binary to WAT; `wasm-tools fmt` reflows hand-written WAT |
| Debugger | Chrome/Firefox DevTools with source maps and DWARF (`-g`), `wasm-tools objdump`, `wasm-tools print --debug`, `wasmtime run --debug`/gdb |
| Profiler | DevTools performance panel for the JS host, `wasm-opt` + `--prof` builds, Wasmtime's `--profile`/`perf` integration |

## Snapshot

WebAssembly is a portable compilation target, not a language you write applications in. A `.wasm` file is a validated module: types, functions, tables, a linear memory, globals, imports and exports, arranged in named sections. Validation happens once, at load time, and guarantees memory safety inside the module — every load, store and call is type-checked and bounds-checked by the engine, so a malformed access traps instead of corrupting the host. That is the whole security model, and it is why the same bytes run in a browser tab, a Cloudflare Worker, a Node process and a Wasmtime CLI without recompiling. The text format, WAT, is one-to-one with the binary: every instruction you can emit, you can read. That makes WAT the right tool for understanding a compiler's output, for writing a 200-byte module by hand, and for auditing what a dependency actually does — and the wrong tool for a thousand-line program, where you should write Rust, C, Go or Zig and compile. The proposals that matter in practice: bulk memory, reference types, SIMD (`v128`), threads with shared memory, multi-value, tail calls, exception handling, GC, memory64, and the component model with WASI preview 2. Support is per-engine and per-version, so "WebAssembly supports X" always means "check the engine you ship on".

## Project structure

```
wasm-module/
  src/
    lib.rs                 the real code (or .c, .go, .zig)
    exports.rs             #[no_mangle] pub extern "C" — the ABI surface, small and stable
  wit/
    world.wit              WASI preview 2 interface, if you are building a component
  build/
    module.wasm            the artifact under test; never edited by hand
    module.wat             wasm-tools print build/module.wasm > build/module.wat, for review
  host/
    index.mjs              instantiate + glue; the only place that knows import names
    worker.mjs             off-main-thread execution for CPU work
  tests/
    abi.test.mjs           exercises exports through the JS boundary, not Rust unit tests only
    validate.sh            wasm-tools validate + wasm-opt --lint
  Makefile                 build → validate → opt → test, one command
```

Keep the ABI surface in one file and keep it primitive: numbers in, numbers out, and pointers plus lengths for buffers. Every string or struct crossing the boundary needs an agreed encoding (usually UTF-8 in linear memory with an allocator export) and that contract is where most integration bugs live. Do not commit `target/`, `build/` intermediates or `node_modules/wasm-*`; do commit the built `.wasm` if you ship it to a CDN, and record its hash.

## Toolchain

```bash
# WAT → WASM and back (wabt, or wasm-tools)
wat2wasm module.wat -o module.wasm
wasm-tools parse module.wat -o module.wasm
wasm-tools print module.wasm -o module.wat        # canonical, readable
wasm-tools validate module.wasm                    # spec validation; fails the build if invalid
wasm-tools objdump module.wasm                     # sections, imports, exports, sizes
wasm-tools strip module.wasm -o stripped.wasm      # drop names and debug info for release

# optimise: size for the web, speed for compute
wasm-opt -Oz module.wasm -o module.opt.wasm
wasm-opt -O3 --enable-simd module.wasm -o module.opt.wasm

# compile from source
rustup target add wasm32-unknown-unknown
cargo build --release --target wasm32-unknown-unknown
emcc main.c -O3 -sSTANDALONE_WASM -o main.wasm
tinygo build -o main.wasm -target=wasi ./cmd/app
zig build-lib src/lib.zig -target wasm32-freestanding -dynamic -O ReleaseSmall

# run outside the browser
wasmtime run --dir . module.wasm
node --experimental-wasi-unstable-preview1 host/index.mjs
```

Two rules: validate before you optimise (an invalid module never gets faster), and keep the compiler's target triple pinned in CI — the same Rust version and target flags, or the byte size and ABI of your exports drift silently.

## Idioms that matter

- **Exports are the API; imports are the environment.** Keep exports `extern "C"` with primitive signatures and treat the import list as a dependency manifest you review.
- **`(memory (export "memory") 1)` — one memory, exported, grown by pages of 64 KiB.** A module with no exported memory cannot hand buffers to the host.
- **Pointers are `i32` offsets into linear memory.** Every allocation the host sees must come from the module's allocator; `malloc`/`free` (or `__wbindgen_malloc`) must be exported for that.
- **`unreachable` is the trap instruction.** `unreachable` compiles from `panic!`, `abort()` and failed `assert`; a trap is the correct way to stop, and the host must handle it as a rejection, not a crash.
- **Bounds checks are the language, not a cost you can remove.** `wasm-opt --enable-bulk-memory` fuses copies; do not hand-roll unchecked access, because the engine's check is the safety guarantee.
- **`local.get`/`local.set` with typed locals beat stack juggling.** In hand-written WAT, declare `(local $i i32)` — readable names survive `wasm-tools print` and cost nothing.
- **`block`/`loop`/`br_if` is the whole control flow.** There is no `for`; loops are `(loop $l ... (br_if $l (i32.lt_s ...)))`, and `br` depth counting is the classic hand-written-WAT bug.
- **`i64` crossing into JS needs `BigInt`.** `module.exports.f(1)` throws `TypeError: Cannot convert 1 to a BigInt`; call `f(1n)` and return `BigInt`.
- **Strings cross as (ptr, len).** Pass UTF-8 bytes, decode with `TextDecoder` over a `Uint8Array` view of memory; never assume a NUL terminator unless the ABI says so.
- **Reuse the instance.** `WebAssembly.instantiateStreaming()` once, then call exports; instantiating per request throws away compiled code.
- **Views are cheap, memory growth invalidates them.** Cache `new Uint8Array(memory.buffer)` only until `memory.grow()` runs — then rebuild the view, or you write into a detached buffer.
- **`--import-memory` / `--export-memory` are ABI decisions.** Sharing one memory between modules lets them pass pointers; separate memories force copies.
- **WASI is the syscall layer, and it is sandboxed.** A module can only touch the filesystem paths and environment the host grants (`--dir`, `--env`).
- **`-Oz` for the browser, `-O3` for compute.** Size and speed pull in opposite directions; decide by the budget you actually have (bytes over the wire vs. time in a loop).
- **Debug info is a build flag, not an afterthought.** `-g`/DWARF plus source maps make DevTools show your Rust lines; a stripped release build shows raw offsets.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Instantiating on every call | p99 latency far above the compute time; memory climbs | Instantiate once, cache the instance (or a pool) at module scope |
| Stale typed-array view after `memory.grow()` | Silent wrong writes or `TypeError: Cannot perform Construct on a detached ArrayBuffer` | Rebuild views after growth; use `memory.buffer` freshly each call |
| Leaking allocations | Linear memory grows to the cap, then traps or is OOM-killed | Free every buffer you allocate for the host; expose and call `free`/`dealloc` |
| `i64` passed as a JS `Number` | `TypeError: Cannot convert ... to a BigInt` | Pass `BigInt`; or change the ABI to `f64`/two `i32`s |
| Stack overflow from deep recursion | `RuntimeError: stack overflow` — a trap, not a graceful error | Convert to iteration or raise the stack size at build/link time |
| Alignment assumption | Traps or slow paths on `i64.load` at unaligned addresses in some engines | Align struct fields; use `i64.load align=1` only when you must |
| No trap handling in the host | One bad input kills the worker or the page | Wrap calls in `try/catch` for `RuntimeError`, re-instantiate the module to reset state |
| Big initial memory | `RangeError: could not allocate memory` on low-end mobile | Start small and grow; measure peak, do not reserve 1 GiB |
| Unoptimised release build | A 4 MB module where 400 KB was possible | `wasm-opt -Oz`, `-C link-arg=-s`, `strip`, no debug names |
| Hand-written WAT `br` depth | Validation error `type mismatch` at a branch, or wrong loop exit | Name blocks (`block $done`) and branch by label, not depth |
| Missing `(export "memory")` | Host cannot read results; `WebAssembly.Memory` import mismatch | Export memory, or import it from the host deliberately |
| Mixed import namespaces | `LinkError: import object field 'env.foo' is not a Function` | Match the import module/field names exactly; list them with `wasm-tools objdump -x` |
| Threads without shared memory | `--enable-threads` module fails to instantiate | Build with atomics, share one `WebAssembly.Memory({shared:true})`, respect COOP/COEP headers on the web |
| `f32` where `f64` is expected | Precision loss in JS interop, subtly wrong physics | Choose the type at the ABI, document it, and test the boundary |
| Traps used for control flow | Exception-heavy profiles; `unreachable` on ordinary input | Return a status code plus out-params; reserve traps for programmer error |
| Shipping an unvalidated dependency `.wasm` | Unknown capabilities, unexpected imports, network or FS access | `wasm-tools objdump`, review imports, run under a runtime that grants nothing |

## Debugging

Start from the binary, not the source: `wasm-tools objdump module.wasm` prints every section, import, export and the size of each function, which immediately answers "what does this module actually ask for". Then `wasm-tools print` gives canonical WAT you can read and diff against a previous build. When a call fails at run time, the trap message plus the function index is the whole stack trace unless DWARF is present — so build a debug variant with `-g` and load it in DevTools, where source maps restore your Rust or C lines.

```bash
wasm-tools validate build/module.wasm && echo valid
wasm-tools objdump build/module.wasm | head -40
wasm-tools print build/module.wasm | sed -n '1,80p'
wasm-tools strip build/module.wasm -o build/release.wasm
wasm-opt -Oz build/release.wasm -o build/release.min.wasm && ls -l build/*.wasm

# in the host: the trap is a rejected promise, print its stack
node -e 'WebAssembly.instantiate(require("fs").readFileSync("build/module.wasm"))
  .then(({instance}) => console.log(Object.keys(instance.exports)))
  .catch(e => { console.error(e.name, e.message); process.exit(1); })'
```

Three tells:

1. **`RuntimeError: memory access out of bounds`** — an offset plus length exceeded the current memory. Check the pointer the host passed and whether the module grew memory after computing the view.
2. **`LinkError`** — the import object does not match the module's declared imports. Print the import list; do not guess field names.
3. **`CompileError` with a byte offset** — the file is not a wasm module at all (usually an HTML 404 page saved as `.wasm`). Check the fetch's content type and status before instantiating.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `CompileError: WebAssembly.instantiate(): BufferSource argument is empty` | The fetch returned nothing — wrong path, 404, or a cached empty file | Check the URL, status and `Content-Type: application/wasm` |
| `CompileError: expected magic word 00 61 73 6d` | The bytes are not a wasm module (often HTML) | Fetch the binary as `arrayBuffer`, not text |
| `LinkError: import object field 'env.abort' is not a Function` | An import is missing or the wrong kind | Provide every import; list them with `wasm-tools objdump -x` |
| `LinkError: Import #0 module="wasi_snapshot_preview1" ... has not been defined` | A WASI module is running in a host without WASI imports | Run it on Wasmtime/Node with WASI enabled, or build without WASI |
| `RuntimeError: memory access out of bounds` | A load/store went outside linear memory | Check pointer arithmetic and lengths; rebuild views after `grow()` |
| `RuntimeError: unreachable` | A trap: `panic!`, `abort()`, `assert` failure, or an explicit `unreachable` | Catch it in the host; fix the panicking input; build with panic messages enabled |
| `RuntimeError: integer divide by zero` | `i32.div_s`/`i64.div_u` with a zero divisor — traps by design | Guard the divisor; wasm has no exception, so the trap is the only signal |
| `RuntimeError: float unrepresentable in integer range` | `i32.trunc_f64_s` on NaN or out-of-range value | Clamp before converting; use saturating conversions (`i32.trunc_sat_f64_s`) |
| `TypeError: Cannot convert 1 to a BigInt` | An `i64` parameter or return reached JS as a `Number` | Use `1n`/`BigInt`; or change the ABI to `f64` |
| `RuntimeError: stack overflow` | Deep or unbounded recursion in the module | Rewrite iteratively or raise the stack size at link time |
| `RangeError: WebAssembly.Memory(): could not allocate memory` | Initial or maximum memory exceeds the host limit (32-bit: 4 GiB) | Lower initial pages; grow on demand; check the mobile budget |
| `Validation error: type mismatch` / `unexpected end of section` | Hand-written WAT is malformed or a branch target is wrong | `wasm-tools validate`, then read the reported offset in `wasm-tools print` output |
| `TypeError: WebAssembly.instantiate(): SharedArrayBuffer is not defined` | Threads build without cross-origin isolation | Send COOP `same-origin` and COEP `require-corp` headers |
| `Uncaught (in promise) TypeError: WebAssembly.instantiateStreaming failed` | Wrong MIME type or a server that rewrites the body | Serve `application/wasm`; fall back to `instantiate(arrayBuffer)` |
| `TypeError: Cannot perform Construct on a detached ArrayBuffer` | The memory grew and the cached view died | Recreate the typed-array view after every `grow()` |

## Performance

The cost model is three numbers: bytes over the wire, compile/instantiate time, and work per call. All three are measurable — `ls -l` for size, `performance.now()` around `instantiate`, and DevTools or `perf` for the loop.

1. **Size**: `wasm-opt -Oz`, strip names and DWARF in release, avoid `std` formatting machinery in Rust (a single `format!` can add 100 KB), and compress at the CDN (Brotli beats gzip on wasm).
2. **Instantiation**: cache the compiled `WebAssembly.Module`; compile in a Worker so the main thread stays responsive; use `instantiateStreaming` to compile while downloading.
3. **Crossings**: each JS↔wasm call has overhead. Pass a batch of work, not one item per call; keep hot loops entirely inside the module.
4. **Memory**: avoid `grow()` in hot paths (it can invalidate views and re-map); reserve a working buffer and reuse it. Copy-once at the boundary, not per element.
5. **SIMD**: `v128` gives 4×f32 or 2×f64 lanes for numeric kernels — a real win in image, audio and ML preprocessing, and only after `wasm-opt --enable-simd`.
6. **Threads**: shared memory plus `pthread`-style workers help for large parallel kernels; they cost cross-origin isolation on the web and are not worth it for small payloads.
7. **Do less**: the biggest win is usually algorithmic. A module that avoids a copy and a round trip beats a micro-optimised one that does both.

## Security

The sandbox is the product. A wasm module cannot read memory outside its linear memory, cannot call a function it did not import, and cannot escape the host's syscall layer — as long as you keep it that way.

- **Review imports as capabilities.** An import of `wasi_snapshot_preview1.path_open` plus a granted directory is filesystem access. Run third-party modules with no imports at all until proven otherwise.
- **Do not expose a memory to untrusted code and a secret in the same instance.** Shared memory is shared: any code with the `Memory` object can read the secret. Isolate by instance.
- **Validate every module you load**, including ones you built: `wasm-tools validate` in CI, and check the hash of a downloaded `.wasm` against the expected value.
- **Trap handling is a security boundary.** A panic must not fall through to a JS path that continues with half-written state; discard the instance and re-instantiate.
- **Untrusted input still needs validation.** Bounds checks protect memory, not logic — a length field of 4 GB is a valid `i32` and a denial of service if you allocate it.
- **Keep the toolchain patched.** Compilers and runtimes have had miscompilation and sandbox-escape bugs; pin versions and update on advisories.
- **Serve with the right headers.** `application/wasm`, COOP/COEP for threads, CSP that does not need `unsafe-eval` (wasm needs `wasm-unsafe-eval` in some CSP versions), and SRI hashes for third-party binaries.

## Review checklist

- The ABI is small, documented and primitive: numbers in, (ptr, len) out, one allocator.
- Every allocation crossing to the host is freed; a stress test shows stable memory.
- Imports reviewed and minimal; nothing granted that the module does not use.
- `wasm-tools validate` and `wasm-opt --lint` pass in CI; the release artifact is the optimised one.
- The instance is created once and reused; compile happens off the main thread where it matters.
- Typed-array views are rebuilt after growth; no cached view survives a `grow()`.
- `i64` boundary uses `BigInt` or is avoided by design.
- Traps are caught and the instance reset; no half-applied state continues.
- Debug build with DWARF and source maps exists for triage; release build is stripped.
- Size budget checked in CI (bytes), with a failure when it grows past the budget.
- Served as `application/wasm`; threads builds also send COOP/COEP.
- Third-party `.wasm` files hash-pinned and licence-checked.

## Primary sources and version checks

- [WebAssembly specification](https://webassembly.github.io/spec/core/)
- [WebAssembly text format](https://webassembly.github.io/spec/core/text/index.html)
- [MDN: WebAssembly JavaScript API](https://developer.mozilla.org/en-US/docs/WebAssembly/JavaScript_interface)
- [wasm-tools](https://github.com/bytecodealliance/wasm-tools)
- [Binaryen and wasm-opt](https://github.com/WebAssembly/binaryen)
- [WASI preview 2 and the component model](https://github.com/WebAssembly/component-model)
- [Wasmtime](https://docs.wasmtime.dev/)

Version-sensitive: proposal support differs per engine and per release — SIMD, threads, exception handling, GC, memory64 and tail calls all ship on their own schedule. Check the target engine's support table and your compiler's target flags rather than assuming "WebAssembly" means a single feature set, and pin the toolchain in CI.
