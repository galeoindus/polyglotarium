# C++

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm: procedural, OO, generic and functional; statically typed, with templates checked as they are instantiated (subject to the standard's rules) |
| Runtime or VM | Native compilation with implementation-provided startup/runtime support and a selected standard library; no mandatory managed VM |
| Package and build tool | vcpkg or Conan for dependencies; CMake (+ presets) or Meson for the build; no package manager in the language |
| Test runner | GoogleTest, Catch2 or doctest, driven by `ctest` |
| Linter | `clang-tidy` (with `cppcoreguidelines-*`, `bugprone-*`), plus `-Wall -Wextra -Wconversion` |
| Formatter | `clang-format` with a committed `.clang-format` |
| Debugger | `gdb` / `lldb`, with ASan, UBSan, TSan and `-D_GLIBCXX_DEBUG` |
| Profiler | `perf`, Intel VTune, Tracy, Valgrind Callgrind |

## Snapshot

C++ is statically typed; class, enumeration and template specializations have distinct type identities. Templates are instantiated according to the language rules when required, and their definitions generally need to be visible at the point of implicit instantiation (with explicit-instantiation and module-based patterns as alternatives). RAII uses object lifetime and destructors to manage resources, but it does not make raw-pointer ownership automatic: express ownership clearly with standard-library types such as `unique_ptr`, `shared_ptr` and containers, and treat references/views as non-owning. The standard does not mandate one memory-management strategy; allocators, arenas, reference counting and managed-runtime interop may all be used. The C++ memory model and concurrency library include threads, mutexes and atomics; `std::jthread` and coroutines were added in C++20. As checked on 2026-12-21, C++23 (ISO/IEC 14882:2024) is the current published ISO C++ standard. C++26 remains in standardization: the first DIS ballot was disapproved and WG21’s 2026-12-15 editors’ report says a revised DIS ballot is planned for later December; do not present C++26 as a published standard. The C++ standard does not define a cross-vendor ABI, so compatibility across compilers, standard libraries, runtime versions and ABI flags must be verified for the actual toolchain; differences may break binary compatibility but do not mean every cross-compiler library will inevitably fail to link.

## Project structure

```
project/
  CMakeLists.txt            build; use CMakePresets.json for flag sets
  CMakePresets.json         named configurations (debug, release, asan, tsan)
  vcpkg.json                dependency manifest, or conanfile.py
  include/project/*.hpp     public headers, self-contained, installed
  src/*.cpp                 implementation; one class per file pair
  src/detail/*.hpp          private templates that must stay in headers
  tests/CMakeLists.txt      one test executable per module, registered with ctest
  bench/                    Google Benchmark targets, not in the default build
  cmake/                    find modules and helper functions
  build/                    out-of-tree, generated, never committed
```

Beginners put template and inline function definitions in `.cpp` files and then hit `undefined reference` at link time — anything instantiated from another TU must be visible in the header. They also add `include_directories` globally instead of `target_include_directories` with `PUBLIC`/`PRIVATE`, so every target silently sees every header and the include graph rots. The third common error is committing `build/` and the generated `compile_commands.json`, which then disagree with the real build.

## Toolchain

```bash
# create — CMake is the de facto project file; there is no scaffolder in the language
# write CMakeLists.txt and CMakePresets.json, then configure from the preset:
cmake --preset debug

# dependencies
vcpkg install fmt spdlog                    # manifest mode: vcpkg.json + vcpkg install
conan install . --build=missing -s build_type=Release
apt install libfmt-dev                      # distro package + find_package(fmt)
```

```bash
# build — direct, for one translation unit or a quick experiment
c++ -std=c++20 -O2 -g -Wall -Wextra -Wpedantic -Wshadow -Wconversion \
    -Wnon-virtual-dtor -Wold-style-cast -Iinclude src/*.cpp -o app

# build — CMake, the default
cmake -S . -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo \
      -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build build -j"$(nproc)"
cmake --build build --target mylib        # one target only

# run
./build/app --config config.toml

# test
ctest --test-dir build --output-on-failure
ctest --test-dir build -R Parser -V --repeat until-fail:20   # flake hunt

# lint
clang-tidy -p build src/*.cpp
clang-tidy -p build --checks='-*,bugprone-*,cppcoreguidelines-*,performance-*' src/foo.cpp
cppcheck --enable=warning,performance,portability --std=c++20 -Iinclude src/

# format
clang-format -i src/*.cpp include/project/*.hpp
clang-format --dry-run --Werror src/*.cpp     # CI gate

# type-check only — instantiate every template without emitting objects
c++ -std=c++20 -fsyntax-only -Iinclude src/foo.cpp

# package
cmake --install build --prefix /usr/local
cpack --config build/CPackConfig.cmake
# ship the exact ABI you tested: same compiler, same standard library, same -D_GLIBCXX_USE_CXX11_ABI

# debug
c++ -g -O0 -fsanitize=address,undefined -fno-omit-frame-pointer src/*.cpp -o app_san
c++ -g -O1 -fsanitize=thread src/*.cpp -o app_tsan      # never with ASan
c++ -g -O0 -D_GLIBCXX_DEBUG -D_GLIBCXX_ASSERTIONS src/*.cpp -o app_dbg
valgrind --leak-check=full ./app
gdb -q ./build/app        # or: lldb ./build/app
```

## Idioms that matter

- **RAII for every resource, and Rule of Zero.** If your class declares no destructor, copy or move operations, the members' own destructors and moves do the right thing. The moment you write a destructor you owe the other four, which is the Rule of Five.
- **Express ownership in the type.** `unique_ptr<T>` for sole ownership, `shared_ptr<T>` only for genuinely shared lifetime, `T&`/`T*` for borrowed, `weak_ptr` for back edges. A raw pointer in a signature should mean "I do not own this".
- **`const&` for read-only parameters, by value for cheap or sink types.** `void f(const Big&)`; `void f(std::string s)` when you will store it and the caller can move into it.
- **`std::string_view` and `std::span` are views, not owners.** They are the right parameter type for read-only access and the wrong return type from anything that builds a temporary — the classic dangling bug.
- **`reserve` before a known-size loop; `emplace_back` when constructing in place.** `push_back` into a reallocating vector invalidates every iterator and reference to its elements, which is the most common iterator bug in the language.
- **`override` on every override, `final` where derivation is wrong, `= delete` to forbid copies.** `override` turns a signature typo from a silent "your virtual is never called" into a compile error.
- **Virtual destructors on any polymorphic base.** `virtual ~Base() = default;`. Without it, `delete base_ptr` is undefined behaviour and leaks the derived part.
- **`constexpr` for compile-time constants, `[[nodiscard]]` on anything whose result matters.** `[[nodiscard]]` on `empty()`, error codes and factory functions catches the ignored-return bug at compile time.
- **Constrain templates with concepts.** `template <std::integral T>` produces one clear error instead of a wall; unconstrained templates fail inside the implementation, far from the mistake.
- **Errors: exceptions for the exceptional, `std::optional` for absence, `std::expected` for expected failure.** Do not use exceptions for control flow in hot paths, and never let one escape a destructor or a C ABI boundary.
- **Prefer algorithms and ranges over hand-written loops.** `std::ranges::find_if` states intent, is as fast, and removes the off-by-one and the `erase`-inside-loop bug.
- **Never call a virtual function from a constructor or destructor.** The dynamic type is the base during construction, so the base version runs — silently, and only on the path where a derived class exists.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Dangling `string_view`/`span`/reference to a temporary | garbage or crash at an unrelated call site | own the data, or return by value; GCC's `-Wdangling-reference` catches some cases |
| Iterator invalidation | crash after `push_back`/`insert`/`erase` in a loop | `reserve` up front; index; `std::erase_if` or erase-remove |
| Invalid assumptions about moved-from state | Code assumes a moved-from container/string is empty or retains particular contents | Treat its state as valid but unspecified; only use operations whose preconditions you can satisfy, or assign a new value before relying on contents |
| Missing virtual destructor | deleting a derived object through a base pointer with a non-virtual destructor has undefined behavior | `virtual ~Base() = default;` when deleting polymorphically through the base |
| Object slicing | derived behaviour vanishes on pass-by-value | take by reference or pointer; make the base abstract |
| Raw `new`/`delete` mismatch (`new[]` with `delete`) | heap corruption, ASan `alloc-dealloc-mismatch` | `make_unique`, `make_shared`, containers |
| `shared_ptr` cycle | memory never freed; `weak_ptr` fix | `weak_ptr` for back edges, `unique_ptr` for trees |
| Returning a reference to a local or member of a temporary | UB, often invisible until inlining changes | return by value; `-Wreturn-local-addr` |
| Signed/unsigned mix in comparisons | `size() < -1` is always false | `-Wsign-compare`; index with `std::size_t` or `std::ssize` |
| Out-of-bounds `operator[]` | silent corruption in release, abort in `_GLIBCXX_ASSERTIONS` | `.at()` at boundaries, or `_GLIBCXX_ASSERTIONS` in CI |
| Virtual call in a constructor/destructor | base implementation runs, no warning | do not; add an `init()` or use a factory |
| Exception escaping a destructor | `terminate called` — immediate abort | destructors `noexcept`; catch and log inside |
| ODR violation: a non-`inline` definition in a header | `multiple definition` at link, or two behaviours at runtime | `inline`/`constexpr`, or move the definition to a `.cpp` |
| `std::endl` in a loop | a flush syscall per line | `'\n'`; flush once at the end |
| Accidentally copying a large object | Avoidable O(n) work or memory traffic on a hot path | Pass by `const&` when ownership is not needed; move when transferring ownership, after checking semantics and measurements |
| `auto` deducing a copy from a proxy (e.g. `vector<bool>`) | dangling reference, or a copy where you expected a ref | `auto&` / `auto&&` when binding to a returned reference |
| Uncaught template error wall | 200 lines for one wrong argument | read the first `required from` line; add a concept |
| Static initialisation order fiasco | crash before `main`, or a half-built global | function-local statics (`Meyers singleton`), not globals |

## Debugging

Build with `-g -O0` for stepping and `-g -O2` when the bug only appears optimised. Optimisation-sensitive behaviour can expose undefined behaviour, uninitialised data, data races or invalid assumptions; it is a diagnostic clue, not proof of one specific cause. Use ASan/UBSan/TSan where applicable, and inspect generated code when needed. In `gdb`, use `bt full` for locals at every frame, `p *ptr`, `watch -l obj.member` for a single field, and `catch throw` to stop at the `throw` site rather than the `catch` — by the time an exception is caught, the stack that caused it is gone.

A C++ stack trace is read from the caller inward: `std::vector::operator[]` at frame 0 tells you nothing, and the frame that called it (frame 1, printed directly below) is your bug. A trace that ends in `std::terminate` means an exception escaped a `noexcept` context (a destructor, a move constructor, a thread entry point) — the real error message is in `what()` on the exception, and with `catch throw` you see it before unwinding.

```bash
gdb -q ./build/app                        # bt full, frame N, info locals, p var
gdb -batch -ex run -ex 'bt full' -ex 'info threads' --args ./build/app
catch throw                               # stop at the throw, not the catch
break Foo::bar if this->id == 42          # conditional breakpoint on a member
info vtbl obj                           # which override is actually live
set print pretty on
c++ -g -O1 -fsanitize=address,undefined -fno-omit-frame-pointer ... -o app_san
ASAN_OPTIONS=detect_leaks=1:strict_string_checks=1 ./app_san
c++ -g -O1 -fsanitize=thread ... -o app_tsan && ./app_tsan
c++ -g -O0 -D_GLIBCXX_DEBUG -D_GLIBCXX_ASSERTIONS ... -o app_dbg
perf record -g ./app && perf report
```

The three tells that identify the usual culprit: **`AddressSanitizer: heap-use-after-free` naming a `shared_ptr`/`unique_ptr` destructor** means something kept a non-owning pointer past the owner's lifetime; **a crash only inside a range-`for` or after a `push_back`** is iterator or reference invalidation from a reallocation; **TSan reporting a read/write pair on the same address from two threads** means a missing lock or atomic — and a "works on my machine, fails in CI" flake in C++ is a race far more often than anything else.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `undefined reference to 'Foo::bar()'` | Definition missing, or a template/inline defined in a `.cpp` | define it, or move it to the header as `inline`; check static-library link order |
| `multiple definition of 'Foo::bar()'; first defined here` | A non-`inline` function or variable defined in a header | `inline`/`constexpr`/`inline constexpr` for variables (C++17), or move to one TU |
| `error: no matching function for call to 'f(int)'` + `note: candidate:` | No viable overload; the notes name why each failed | read the `note:` lines — the conversion that failed is the bug |
| `error: passing 'const Foo' as 'this' argument discards qualifiers` | Calling a non-const member on a const object | mark the method `const`, or stop taking the object by const ref |
| `error: use of deleted function 'unique_ptr(const unique_ptr&)'` | Copying something move-only | `std::move` it, or take by reference |
| `error: cannot convert 'std::string' to 'const char*'` | Missing `.c_str()` (or `data()`) | `s.c_str()` — and mind the pointer's lifetime |
| `error: 'foo' is not a member of 'std'` | Missing `#include`, or the feature needs a newer `-std=` | add the header; raise `-std=c++20`/`c++23` |
| `error: static assertion failed` | A `static_assert` or a library constraint rejected the type | the message names the requirement; fix the type or the concept |
| `error: invalid use of incomplete type 'class Foo'` | Only a forward declaration is visible | include the header that defines it |
| `terminate called after throwing an instance of 'std::runtime_error'` + `what():` | An exception reached a `noexcept` boundary or was never caught | `catch throw` in gdb; add a handler at the thread entry point |
| `pure virtual method called` / `terminate called without an active exception` | A virtual call during construction/destruction, or on a destroyed object | do not call virtuals in constructors; check lifetime |
| `free(): invalid pointer` / `double free or corruption` | Double delete, or a delete through the wrong base | virtual destructor; `unique_ptr`; ASan |
| `Segmentation fault` with `stack-use-after-scope` in ASan | A reference/view outlived the object it viewed | return by value, or extend the owner's lifetime |
| `std::bad_alloc` | Genuinely out of memory, or a huge size from an overflowed computation | check the size arithmetic before allocating; use `.at()`/bounds checks |

## Performance

Cost in modern C++ is dominated by memory: cache misses from pointer-chasing (a `list`, a `map`, a `vector<unique_ptr<T>>`), allocation traffic, and copies. Virtual dispatch and templates are usually free by comparison — a virtual call is a couple of loads plus an indirect branch, which only matters in a per-element inner loop.

Measure with `perf record -g` for the hot function, then `perf stat` to classify the bottleneck (front-end, LLC misses, branch misses) — the fix for a cache-bound loop is layout, the fix for a branch-bound loop is removing the branch. Use Google Benchmark with `DoNotOptimize` for micro-benchmarks; a benchmark without it measures the optimiser deleting your code.

1. **Algorithm and data structure.** `unordered_map` instead of `map` when you do not need order; a flat sorted `vector` plus `lower_bound` beats both for small N and cache locality.
2. **Data layout.** `vector<T>` of values, not `vector<unique_ptr<T>>`; struct-of-arrays when you scan one field over millions of rows. This is the biggest single win in most C++ code.
3. **Eliminate copies.** `const&` parameters, `reserve`, move into containers, return by value relying on RVO/NRVO, and `std::move` at the last use.
4. **Cut allocations.** Arena/`std::pmr::monotonic_buffer_resource` for a request-scoped graph; a pool for fixed-size nodes; `small_vector`-style inline storage for the common small case.
5. **Avoid `shared_ptr` in hot paths.** Its refcount is atomic; copying one is a locked read-modify-write and a cache-line bounce across cores. `unique_ptr` or a raw borrowed pointer is free.
6. **`-O2` with `-flto`, then PGO.** `-O3` mainly helps vectorisable loops and can hurt I-cache. `-fprofile-use` after a representative run often beats `-O3` on branchy code.
7. **`std::string` and `std::function` costs.** SSO covers short strings (about 15 chars on libstdc++, 22 on libc++); a `std::function` may allocate depending on its target and implementation, and invocation uses type-erased dispatch. A template parameter or function pointer may be faster in a hot path; benchmark the real workload.
8. **Batch I/O and avoid `std::endl`.** A single flush at the end; `std::ios::sync_with_stdio(false)` if you must use iostreams at all.

The waste of time: rewriting a hot loop with manual `SIMD` intrinsics, or reaching for `-Ofast`/`-ffast-math`, before `perf` shows the loop is compute-bound. On typical C++ business logic the loop is memory-bound, the intrinsics change nothing, and `-ffast-math` silently breaks NaN comparisons and reproducibility. Equally wasted: `reserve()` on a vector that is built once and never grown again.

## Security

- **Use after free through raw or non-owning pointers.** The most exploited C++ memory bug: a freed object reallocated with attacker-controlled data. Fix: `unique_ptr`/`shared_ptr` ownership, no borrowed pointer stored past the owner's scope, ASan in CI.
- **Out-of-bounds writes from unchecked indices.** `operator[]` does not check. Fix: `.at()` at any boundary fed by input, `_GLIBCXX_ASSERTIONS` in test builds, and validate indices against `size()` before use.
- **Integer overflow in size and length computations.** `count * sizeof(T)` wrapping produces a small allocation and a large write. Fix: check against `SIZE_MAX`/`max_size()` before allocating; use `std::span` with a checked size.
- **Iterator invalidation turned into memory corruption.** Erasing while iterating, or holding a reference into a vector across an insert. Fix: `std::erase_if`, index loops, or a container with stable references (`std::list`, `std::map`) when that guarantee is needed.
- **Format string and injection through `printf`-style APIs.** `printf(user_input)`. Fix: `std::format`/`fmt`, or `printf("%s", user_input)`; enable `-Wformat-security`.
- **Untrusted deserialisation.** `boost::serialization`, raw `memcpy` of a struct off the wire, or a length-prefixed `read` into a fixed buffer. Fix: validate every length and tag before use, prefer a schema-checked format, never `reinterpret_cast` untrusted bytes into a struct.
- **Secrets left in memory and in core dumps.** Keys in a `std::string` are copied on growth and left in freed memory. Fix: a wipe-on-destruct buffer (`explicit_bzero`/`SecureZeroMemory`), disable core dumps, never log the buffer.
- **`reinterpret_cast` across unrelated types and strict aliasing.** Not just a security bug but an exploitable miscompile. Fix: `std::bit_cast` (C++20) or `memcpy` between representations.

## Review checklist

1. No raw `new`/`delete`; every resource's lifetime is expressed by a type (`unique_ptr`, `shared_ptr`, container, RAII wrapper).
2. No function returns a reference, `string_view` or `span` to something it does not own.
3. Every polymorphic base has a `virtual` destructor, and every override says `override`.
4. Rule of Zero or Rule of Five applied consistently — no class with a destructor and a defaulted copy.
5. Every container is `reserve`d where the size is known, and no iterator or reference survives a mutation of its container.
6. No `using namespace std;` in a header; headers are self-contained and include what they use.
7. All parameters that are only read are `const&`; all fallible returns are `[[nodiscard]]`.
8. Destructors are `noexcept` and cannot throw; no exception crosses a C ABI boundary.
9. No virtual calls from constructors or destructors.
10. Size and index arithmetic is checked before it reaches an allocation, and `.at()` guards input-derived indices.
11. Builds clean under `-Wall -Wextra -Wconversion -Wshadow -Wold-style-cast -Wnon-virtual-dtor -Werror`; CI runs ASan+UBSan, plus TSan on the threaded tests.
12. `shared_ptr` appears only where ownership is genuinely shared; back edges are `weak_ptr`.

## Primary sources and version checks

The release/standard statements and core language/runtime semantics in this reference were checked against the official sources below on 2026-12-21. Third-party tool recommendations are workflow choices, not normative language requirements; confirm their current CLI options and supported compiler/runtime matrix against the versions pinned by the project. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record it in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [ISO C++ standard status — current published standard](https://isocpp.org/std/the-Standard)
- [WG21 2026-12-15 editors’ report N5071 — C++26 DIS status](https://www9.open-std.org/JTC1/SC22/WG21/docs/papers/2026/n5071.html)
- [WG21 papers and working drafts](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/)
