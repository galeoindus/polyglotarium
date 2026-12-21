# C++

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm: procedural, object-oriented, generic and functional; statically typed, nominally typed classes, templates checked at instantiation |
| Runtime or VM | Native compilation to machine code; no managed VM; a startup runtime and a standard library are linked in |
| Package and build tool | vcpkg or Conan for dependencies, CMake (with presets) or Meson for the build, FetchContent or CPM for header-only; the language itself ships no package manager |
| Test runner | GoogleTest, Catch2 or doctest, registered with CTest so `ctest` drives everything |
| Linter | `clang-tidy` with `bugprone-*`, `cppcoreguidelines-*`, `performance-*`, plus `-Wall -Wextra -Wconversion` |
| Formatter | `clang-format` with a committed `.clang-format`; `clang-format --dry-run --Werror` as a CI gate |
| Debugger | `gdb` or `lldb`, with ASan, UBSan, TSan and `-D_GLIBCXX_DEBUG` as the real diagnostic tools |
| Profiler | `perf`, Intel VTune, Tracy, Valgrind Callgrind, Google Benchmark for micro-benchmarks |
| Release cadence | ISO standard every three years: 2011, 2014, 2017, 2020, 2023; the next is C++26, in the final ISO stages at the time of writing |
| Where it is used | Games and engines, HFT and low-latency services, embedded and firmware, browsers, databases, ML runtimes, operating-system components, CAD and media pipelines |
| Current published standard | C++23, ISO/IEC 14882:2024 |

## Snapshot

C++ is a statically typed language with value semantics by default: a `std::vector<int>` holds its elements inline, a `std::string` owns its buffer, and copying one copies the data unless the type says otherwise. Lifetimes are deterministic — a destructor runs at the end of the enclosing scope, on every exit path, including during stack unwinding — and that single property is what makes RAII work and what makes the language usable without a garbage collector.

The type system is nominal for classes and structural for templates. Templates are checked when instantiated, not when declared, so an error in a template body surfaces at the call site with a diagnostic that names the whole instantiation chain. Concepts (C++20) let you put the requirement in the signature so the error lands there instead.

The language is not memory-safe and does not pretend to be. The standard defines a large set of behaviours as undefined, and a conforming compiler is allowed to assume undefined behaviour never happens — so a signed overflow in a loop bound can delete the loop entirely. This is not a compiler bug; it is the contract. The practical consequences are covered in the UB section below, and they are the reason sanitizers belong in CI rather than in a debugging session after an incident.

As of 2026-12-21 the current published ISO standard is C++23 (ISO/IEC 14882:2024). C++26 is in the final stages of ISO balloting — reflection, `std::execution` and contracts are among the features adopted into the working draft — but it is not a published standard, and you should check WG21 for the current ballot state rather than trust any summary, including this one. The version split is the single most important practical fact about C++ today: a project is on C++17 or C++20 far more often than on C++23, and the library features available differ substantially between them.

## History and versions

- 1998: C++98, the first ISO standard (ISO/IEC 14882:1998). Templates, exceptions, the STL, `iostream`.
- 2011: C++11. The big one: move semantics, `auto`, lambdas, `nullptr`, range-`for`, `std::thread`, `std::atomic`, variadic templates, `constexpr`, `override`/`final`, smart pointers.
- 2017: C++17. Structured bindings, `if constexpr`, `std::optional`/`variant`/`any`, `std::string_view`, `std::filesystem`, inline variables, guaranteed copy elision, `std::byte`.
- 2020: C++20. Concepts, ranges, coroutines, modules, `std::span`, `std::format`, three-way comparison (`<=>`), designated initialisers, `std::jthread`, `std::bit_cast`, `consteval`/`constinit`, `std::erase_if`.
- 2023: C++23, published as ISO/IEC 14882:2024. `std::expected`, `std::print`/`std::println`, `std::mdspan`, `std::flat_map`/`flat_set`, `std::stacktrace`, `if consteval`, deducing this, `std::to_underlying`, `std::byteswap`, multidimensional subscript.
- 2026: C++26, not yet published at the time of writing. Reflection (P2996), `std::execution` senders/receivers, contracts, `#embed`, and a batch of library additions. Treat anything you read about it as provisional until ISO publishes the document.

The practical version split: **C++17** is the safe floor, supported everywhere and enough for most of what people call modern C++. **C++20** is the right default for new code, though concept-and-ranges diagnostics are much better in GCC 12+ and Clang 16+. **C++23** library support is uneven — libstdc++ shipped `<format>` in GCC 13 and `<print>` in GCC 14, other standard libraries run on their own schedules — so check the support table for the specific feature. **C++26** is not a target yet.

## Language tour

```cpp
#include <iostream>
#include <string>
#include <string_view>
#include <vector>

// A value type: members own their data, Rule of Zero applies.
struct Point {
    double x = 0.0;
    double y = 0.0;
};

// Free function taking a view: no copy, no ownership, no allocation.
double distance_from_origin(Point p) { return std::hypot(p.x, p.y); }

class Shape {
public:
    virtual ~Shape() = default;                  // required for polymorphic delete
    virtual double area() const = 0;             // const: callable on a const Shape
    virtual std::string_view name() const = 0;
};

class Circle final : public Shape {
public:
    explicit Circle(double r) : r_(r) {}
    double area() const override { return 3.141592653589793 * r_ * r_; }
    std::string_view name() const override { return "circle"; }
private:
    double r_;
};

int main() {
    // aggregate initialisation, C++20 designated initialisers
    Point p{.x = 3.0, .y = 4.0};
    std::cout << distance_from_origin(p) << '\n';

    // range-for over a container; by reference to avoid a copy
    std::vector<Circle> shapes;
    shapes.reserve(8);                            // no reallocation while filling
    shapes.emplace_back(1.0);
    shapes.emplace_back(2.0);
    for (const Circle& c : shapes) std::cout << c.name() << ' ' << c.area() << '\n';

}
```

Templates and concepts are where the type system earns its keep. Constrain at the signature, not inside the body:

```cpp
#include <algorithm>
#include <concepts>
#include <ranges>
#include <string_view>

template <std::ranges::input_range R>
    requires std::convertible_to<std::ranges::range_reference_t<R>, std::string_view>
std::size_t count_nonempty(R&& range) {
    return std::ranges::count_if(range, [](std::string_view s) { return !s.empty(); });
}
```

Call it with a `std::vector<std::string>` and it compiles; call it with a `std::vector<int>` and the error names the failed constraint at the call site instead of exploding inside `count_if`. That difference is worth the concept even when the template is only used in one place.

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

The most expensive structural mistake is putting template or `inline` function definitions in `.cpp` files and then hitting `undefined reference` at link time — anything instantiated from another translation unit must be visible in the header. The second is adding `include_directories` globally instead of `target_include_directories` with `PUBLIC`/`PRIVATE`, so every target silently sees every header and the include graph rots into a full rebuild on any change. The third is committing `build/` and the generated `compile_commands.json`, which then disagree with the real build.

A header is self-contained when it includes everything it uses and compiles alone. Check that mechanically rather than by review:

```bash
for h in include/project/*.hpp; do
  echo "#include \"${h#include/}\"" > /tmp/probe.cpp
  c++ -std=c++20 -Iinclude -fsyntax-only /tmp/probe.cpp || echo "NOT self-contained: $h"
done
```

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

# run
./build/app --config config.toml

# test
ctest --test-dir build --output-on-failure

# lint
clang-tidy -p build src/*.cpp

# format
clang-format -i src/*.cpp include/project/*.hpp
clang-format --dry-run --Werror src/*.cpp     # CI gate

# type-check only — instantiate every template without emitting objects
c++ -std=c++20 -fsyntax-only -Iinclude src/foo.cpp

# package
cmake --install build --prefix /usr/local

# debug
c++ -g -O0 -fsanitize=address,undefined -fno-omit-frame-pointer src/*.cpp -o app_san
c++ -g -O1 -fsanitize=thread src/*.cpp -o app_tsan      # never with ASan
c++ -g -O0 -D_GLIBCXX_DEBUG -D_GLIBCXX_ASSERTIONS src/*.cpp -o app_dbg
valgrind --leak-check=full ./app
gdb -q ./build/app        # or: lldb ./build/app
```

`compile_commands.json` is the hinge of the whole workflow: `clang-tidy -p build`, `clangd` for editor completion, and most IDE indexing all read it. Generate it once per configuration and keep it out of git.

The CMake skeleton that produces the right flags for all of the above:

```cmake
cmake_minimum_required(VERSION 3.25)
project(wordcount LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)          # -std=c++20, not gnu++20

add_library(project_words src/words.cpp)
target_include_directories(project_words PUBLIC include)
target_compile_features(project_words PUBLIC cxx_std_20)

if(MSVC)
  target_compile_options(project_words PRIVATE /W4 /permissive- /EHsc)
else()
  target_compile_options(project_words PRIVATE
    -Wall -Wextra -Wconversion -Wshadow -Wold-style-cast
    -Wnon-virtual-dtor -Wpedantic -Werror)
endif()

add_executable(wordcount src/main.cpp)
target_link_libraries(wordcount PRIVATE project_words)

enable_testing()
add_subdirectory(tests)
```

`CMAKE_CXX_EXTENSIONS OFF` matters more than it looks: with extensions on, GCC and Clang accept `gnu++20` features such as variable-length arrays and statement expressions, and the code then fails on MSVC or under `-pedantic`.

## Build, ABI and linking

Nothing in C++ causes more lost days than the binary interface, so keep these facts to hand:

- **There is no standard ABI.** Name mangling, vtable layout, RTTI structures, exception unwinding tables and the layout of standard-library classes are all implementation-defined. GCC and Clang on Linux share the Itanium ABI and are usually link-compatible with each other, provided they also share a standard library.
- **libstdc++ and libc++ are not interchangeable.** A `std::string` built by one has a different layout from the other. Mixing them in one process is undefined behaviour that usually presents as a crash inside a destructor.
- **The libstdc++ dual ABI.** GCC 5 changed `std::string` and `std::list` to a conforming implementation, and `_GLIBCXX_USE_CXX11_ABI=1` selects it. A library built with `=0` and a program with `=1` will not link on string-taking symbols. If you see `undefined reference to std::__cxx11::basic_string...`, that is the cause.
- **`-D_GLIBCXX_DEBUG` changes container layout.** It is not a "just add asserts" flag: containers gain bookkeeping members, so a translation unit compiled with it cannot be linked with one compiled without. Use `-D_GLIBCXX_ASSERTIONS` when you want checks without the ABI change.
- **Debug and release objects do not mix.** `-DNDEBUG` removes `assert`, inlining differs, and an inline function defined in a header can end up with two different bodies in one binary — an ODR violation, which is undefined behaviour and not a link error.

The packaging rule that follows: state the compiler version, standard library, `-std=` level, and any ABI-affecting defines in the release notes, and build the shipped artefact with the same image you tested. A statically linked binary with `-static-libstdc++ -static-libgcc` removes one class of problem at the cost of a larger binary and no shared security updates for the standard library.

## Idioms that matter

- **RAII for every resource, and Rule of Zero.** If your class declares no destructor, copy or move operations, the members' own destructors and moves do the right thing. The moment you write a destructor you owe the other four, which is the Rule of Five.
- **Express ownership in the type.** `unique_ptr<T>` for sole ownership, `shared_ptr<T>` only for genuinely shared lifetime, `T&`/`T*` for borrowed, `weak_ptr` for back edges. A raw pointer in a signature should mean "I do not own this".
- **`const&` for read-only parameters, by value for cheap or sink types.** `void f(const Big&)`; `void f(std::string s)` when you will store it and the caller can move into it.
- **`std::string_view` and `std::span` are views, not owners.** They are the right parameter type for read-only access and the wrong return type from anything that builds a temporary — the classic dangling bug.
- **`reserve` before a known-size loop; `emplace_back` when constructing in place.** `push_back` into a reallocating vector invalidates every iterator and reference to its elements, which is the most common iterator bug in the language.
- **`override` on every override, `final` where derivation is wrong, `= delete` to forbid copies.** `override` turns a signature typo from a silent "your virtual is never called" into a compile error.
- **Virtual destructors on any polymorphic base.** `virtual ~Base() = default;`. Without it, `delete base_ptr` is undefined behaviour and leaks the derived part.
- **Constrain templates with concepts.** `template <std::integral T>` produces one clear error instead of a wall; unconstrained templates fail inside the implementation, far from the mistake.
- **Errors: exceptions for the exceptional, `std::optional` for absence, `std::expected` for expected failure.** Do not use exceptions for control flow in hot paths, and never let one escape a destructor or a C ABI boundary.
- **Never call a virtual function from a constructor or destructor.** The dynamic type is the base during construction, so the base version runs — silently, and only on the path where a derived class exists.

The before/after that captures most of the language's advice:

```cpp
// before: manual lifetime, manual cleanup on every exit path, exception-unsafe
Connection* c = new Connection(host);
if (!c->open()) {
    delete c;                       // and this is the path someone will forget
    return -1;
}
auto* rows = new Row[count];
process(*c, rows, count);
delete[] rows;
delete c;

// after: lifetime is a type, every exit path is correct by construction
auto conn = std::make_unique<Connection>(host);
if (!conn->open()) return -1;
std::vector<Row> rows(static_cast<std::size_t>(count));
process(*conn, rows);
// destructors run here, including on the early-return paths
```

## Common tasks, with code

### A complete small program

A word-frequency filter, C++20, split across a header, a source file and a `main`. This is the shape a real target takes: one public header, one implementation file, one executable that links the library.

```cpp
// include/project/words.hpp
#pragma once

#include <string_view>
#include <vector>

namespace project {

// Splits on any non-alphanumeric character. The returned views point into
// `text`, which must outlive the result.
std::vector<std::string_view> split_words(std::string_view text);

}  // namespace project
```

```cpp
// src/words.cpp
#include "project/words.hpp"

#include <cctype>

namespace project {

std::vector<std::string_view> split_words(std::string_view text) {
    std::vector<std::string_view> words;
    std::size_t i = 0;
    while (i < text.size()) {
        while (i < text.size() && !std::isalnum(static_cast<unsigned char>(text[i]))) ++i;
        const std::size_t start = i;
        while (i < text.size() && std::isalnum(static_cast<unsigned char>(text[i]))) ++i;
        if (i > start) words.push_back(text.substr(start, i - start));
    }
    return words;
}

}  // namespace project
```

```cpp
// src/main.cpp
#include "project/words.hpp"

#include <algorithm>
#include <format>
#include <iostream>
#include <iterator>
#include <map>
#include <ranges>
#include <string>
#include <utility>
#include <vector>

int main() {
    const std::string text{std::istreambuf_iterator<char>(std::cin),
                           std::istreambuf_iterator<char>()};

    std::map<std::string, std::size_t> counts;
    for (std::string_view w : project::split_words(text)) ++counts[std::string{w}];

    std::vector<std::pair<std::string, std::size_t>> ranked(counts.begin(), counts.end());
    std::ranges::sort(ranked, [](const auto& a, const auto& b) {
        return a.second != b.second ? a.second > b.second : a.first < b.first;
    });

    for (const auto& [word, n] : ranked | std::views::take(20))
        std::cout << std::format("{:>8}  {}\n", n, word);
}
```

Two things to notice. `std::string_view` points into `text`, so the function documents that contract in the header rather than copying every word; and `std::isalnum` takes an `int` representable as `unsigned char`, so passing a plain `char` with a byte above 127 is undefined behaviour — hence the cast.

`std::format` needs libstdc++ 13 or newer. On an older toolchain, use `fmt::format` from the `fmt` library, or `std::printf` with `%zu`; on C++23, `std::println("{}", word)` avoids the temporary string entirely.

### A test

```cpp
// tests/words_test.cpp
#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include <doctest/doctest.h>

#include "project/words.hpp"

TEST_CASE("split_words keeps only alphanumeric runs") {
    const auto words = project::split_words("the quick, brown fox!");
    REQUIRE(words.size() == 4);
    CHECK(words.front() == "the");
    CHECK(words.back() == "fox");
}

TEST_CASE("split_words on punctuation only returns nothing") {
    CHECK(project::split_words("---").empty());
}

TEST_CASE("split_words on empty input returns nothing") {
    CHECK(project::split_words("").empty());
}
```

```cmake
# tests/CMakeLists.txt
add_executable(words_test words_test.cpp)
target_link_libraries(words_test PRIVATE project_words doctest::doctest)
add_test(NAME words_test COMMAND words_test)
```

Registering with `add_test` rather than running the binary by hand is what lets `ctest -R`, `--repeat` and the CI report work. A test binary nobody registered is a test nobody runs.

## Undefined behaviour

UB is not "it crashes"; it is "the standard imposes no requirements", and optimisers use that licence. The list below is the set that shows up in real code review:

- **Signed integer overflow.** `for (int i = 0; i <= n; ++i)` is UB when `i` overflows, and GCC will happily compile it into an infinite loop. Use `std::size_t` or `std::ssize`, or a range-`for`.
- **Out-of-bounds access.** `v[i]` does not check. `v.at(i)` throws. `v[v.size()]` on a `std::vector` is UB even though `capacity()` may cover the index.
- **Use after free, double free, and delete through a non-virtual base.** ASan catches all three; nothing else does reliably.
- **Data races.** Two threads touching the same non-atomic object, at least one writing, is UB — not "the value is stale". `std::atomic` or a mutex, and TSan in CI.
- **Dereferencing an invalidated iterator.** Any `push_back`/`insert`/`erase` may invalidate everything; `reserve` before the loop or index instead.
- **Reading an uninitialised variable.** `-Wuninitialized` and MSan catch the easy cases; `int x; use(x);` is the hard one.
- **Strict aliasing violations.** Reinterpreting a `float*` as `int*` is UB; `std::bit_cast` (C++20) or `memcpy` is the defined way.
- **Object lifetime violations.** `std::launder`, placement new over a `const` member, and accessing a member of a destroyed object are all in this bucket.

The operational rule: if a bug disappears when you rebuild with `-O0`, you found UB, not a compiler bug. Add UBSan, and check the specific claim rather than arguing about it.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Dangling `string_view`/`span`/reference to a temporary | garbage or crash at an unrelated call site | own the data, or return by value; GCC's `-Wdangling-reference` catches some cases |
| Iterator invalidation | crash after `push_back`/`insert`/`erase` in a loop | `reserve` up front; index; `std::erase_if` or erase-remove |
| Invalid assumptions about moved-from state | code assumes a moved-from container or string is empty or keeps its contents | treat its state as valid but unspecified; assign a new value before relying on contents |
| Missing virtual destructor | deleting a derived object through a base pointer is undefined behaviour | `virtual ~Base() = default;` when deleting polymorphically through the base |
| Raw `new`/`delete` mismatch (`new[]` with `delete`) | heap corruption, ASan `alloc-dealloc-mismatch` | `make_unique`, `make_shared`, containers |
| Returning a reference to a local or to a member of a temporary | UB, often invisible until inlining changes | return by value; `-Wreturn-local-addr` |
| Out-of-bounds `operator[]` | silent corruption in release, abort in `_GLIBCXX_ASSERTIONS` | `.at()` at boundaries, or `_GLIBCXX_ASSERTIONS` in CI |
| Virtual call in a constructor/destructor | base implementation runs, no warning | do not; add an `init()` or use a factory |
| Exception escaping a destructor | `terminate called` — immediate abort | destructors `noexcept`; catch and log inside |
| ODR violation: a non-`inline` definition in a header | `multiple definition` at link, or two behaviours at runtime | `inline`/`constexpr`, or move the definition to a `.cpp` |
| Static initialisation order fiasco | crash before `main`, or a half-built global | function-local statics (Meyers singleton), not globals |

## Debugging

Build with `-g -O0` for stepping and `-g -O2` when the bug only appears optimised. Optimisation-sensitive behaviour can expose undefined behaviour, uninitialised data, data races or invalid assumptions; it is a diagnostic clue, not proof of one specific cause. Use ASan/UBSan/TSan where applicable, and inspect generated code when needed. In `gdb`, use `bt full` for locals at every frame, `p *ptr`, `watch -l obj.member` for a single field, and `catch throw` to stop at the `throw` site rather than the `catch` — by the time an exception is caught, the stack that caused it is gone.

A C++ stack trace is read from the caller inward: `std::vector::operator[]` at frame 0 tells you nothing, and the frame that called it (frame 1, printed directly below) is your bug. A trace that ends in `std::terminate` means an exception escaped a `noexcept` context (a destructor, a move constructor, a thread entry point) — the real error message is in `what()` on the exception, and with `catch throw` you see it before unwinding.

```bash
gdb -q ./build/app                        # bt full, frame N, info locals, p var
gdb -batch -ex run -ex 'bt full' -ex 'info threads' --args ./build/app
catch throw                               # stop at the throw, not the catch
break Foo::bar if this->id == 42          # conditional breakpoint on a member
info vtbl obj                             # which override is actually live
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
| `undefined reference to 'Foo::bar()'` | definition missing, or a template/inline defined in a `.cpp` | define it, or move it to the header as `inline`; check static-library link order |
| `multiple definition of 'Foo::bar()'; first defined here` | a non-`inline` function or variable defined in a header | `inline`/`constexpr`/`inline constexpr` for variables (C++17), or move to one TU |
| `error: no matching function for call to 'f(int)'` + `note: candidate:` | no viable overload; the notes name why each failed | read the `note:` lines — the conversion that failed is the bug |
| `error: passing 'const Foo' as 'this' argument discards qualifiers` | calling a non-const member on a const object | mark the method `const`, or stop taking the object by const ref |
| `error: cannot convert 'std::string' to 'const char*'` | missing `.c_str()` (or `data()`) | `s.c_str()` — and mind the pointer's lifetime |
| `error: 'foo' is not a member of 'std'` | missing `#include`, or the feature needs a newer `-std=` | add the header; raise `-std=c++20`/`c++23` |
| `terminate called after throwing an instance of 'std::runtime_error'` + `what():` | an exception reached a `noexcept` boundary or was never caught | `catch throw` in gdb; add a handler at the thread entry point |
| `std::bad_alloc` | genuinely out of memory, or a huge size from an overflowed computation | check the size arithmetic before allocating; use `.at()`/bounds checks |
| `undefined reference to std::__cxx11::basic_string...` | libstdc++ dual-ABI mismatch between objects | build every dependency with the same `_GLIBCXX_USE_CXX11_ABI` |

## Performance

Cost in modern C++ is dominated by memory: cache misses from pointer-chasing (a `list`, a `map`, a `vector<unique_ptr<T>>`), allocation traffic, and copies. Virtual dispatch and templates are usually free by comparison — a virtual call is a couple of loads plus an indirect branch, which only matters in a per-element inner loop.

Measure with `perf record -g` for the hot function, then `perf stat` to classify the bottleneck (front-end, LLC misses, branch misses) — the fix for a cache-bound loop is layout, the fix for a branch-bound loop is removing the branch. Use Google Benchmark with `DoNotOptimize` for micro-benchmarks; a benchmark without it measures the optimiser deleting your code.

1. **Algorithm and data structure.** `unordered_map` instead of `map` when you do not need order; a flat sorted `vector` plus `lower_bound` beats both for small N and cache locality.
2. **Data layout.** `vector<T>` of values, not `vector<unique_ptr<T>>`; struct-of-arrays when you scan one field over millions of rows. This is the biggest single win in most C++ code.
4. **Cut allocations.** Arena/`std::pmr::monotonic_buffer_resource` for a request-scoped graph; a pool for fixed-size nodes; `small_vector`-style inline storage for the common small case.

Compile time is the other performance axis, and on a large codebase it is the one people actually feel. `-ftime-trace` (Clang) writes a JSON profile you can open in `chrome://tracing` and shows which headers cost the most; precompiled headers, `extern template`, forward declarations in headers, and a unity build for CI all cut wall time. The waste is turning on `-O3` everywhere to feel faster: it costs compile time and often slows the binary by increasing code size.

The waste of time: rewriting a hot loop with manual SIMD intrinsics, or reaching for `-Ofast`/`-ffast-math`, before `perf` shows the loop is compute-bound. On typical C++ business logic the loop is memory-bound, the intrinsics change nothing, and `-ffast-math` silently breaks NaN comparisons and reproducibility.

## Security

- **Use after free through raw or non-owning pointers.** The most exploited C++ memory bug: a freed object reallocated with attacker-controlled data. Fix: `unique_ptr`/`shared_ptr` ownership, no borrowed pointer stored past the owner's scope, ASan in CI.
- **Out-of-bounds writes from unchecked indices.** `operator[]` does not check. Fix: `.at()` at any boundary fed by input, `_GLIBCXX_ASSERTIONS` in test builds, and validate indices against `size()` before use.
- **Format string and injection through `printf`-style APIs.** `printf(user_input)`. Fix: `std::format`/`fmt`, or `printf("%s", user_input)`; enable `-Wformat-security`.
- **Untrusted deserialisation.** `boost::serialization`, raw `memcpy` of a struct off the wire, or a length-prefixed `read` into a fixed buffer. Fix: validate every length and tag before use, prefer a schema-checked format, never `reinterpret_cast` untrusted bytes into a struct.
- **`reinterpret_cast` across unrelated types and strict aliasing.** Not just a security bug but an exploitable miscompile. Fix: `std::bit_cast` (C++20) or `memcpy` between representations.

## Testing and CI

A test framework is a dependency, not a language feature, so choose on build cost: doctest and Catch2 are header-only and add seconds to a clean build; GoogleTest gives you mocking and death tests and is what most large codebases standardise on. Whichever you pick, register with CTest so one command runs everything and CI does not need to know the binary names.

```cmake
# tests/CMakeLists.txt — GoogleTest through FetchContent, no submodule
include(FetchContent)
FetchContent_Declare(googletest
  GIT_REPOSITORY https://github.com/google/googletest.git
  GIT_TAG        v1.15.2)          # pin a tag; check the current release
set(gtest_force_shared_crt ON CACHE BOOL "" FORCE)
FetchContent_MakeAvailable(googletest)

add_executable(words_gtest words_gtest.cpp)
target_link_libraries(words_gtest PRIVATE project_words GTest::gtest_main)
include(GoogleTest)
gtest_discover_tests(words_gtest)     # registers each TEST() with ctest individually
```

`gtest_discover_tests` is worth the extra call over `add_test`: it enumerates the individual test cases at build time, so `ctest -R WordCount.SplitsPunctuation` works and a failing case is reported by name rather than as "one test binary failed".

The CI matrix that catches the bugs unit tests cannot: two compilers, two standards, and a sanitizer job.

```yaml
name: ci
on: [push, pull_request]
jobs:
  build:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        cxx: [g++, clang++]
        std: [17, 20]
    steps:
      - uses: actions/checkout@v4
      - run: sudo apt-get update && sudo apt-get install -y ninja-build
      - run: >
          cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug
          -DCMAKE_CXX_COMPILER=${{ matrix.cxx }}
          -DCMAKE_CXX_STANDARD=${{ matrix.std }}
          -DCMAKE_CXX_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer"
      - run: cmake --build build
      - run: ctest --test-dir build --output-on-failure
```

## Ecosystem and libraries

- **`fmt`** — the reference implementation `std::format` was based on. Use it on any toolchain without `<format>`, and as a faster replacement for iostreams.
- **`spdlog`** — logging built on `fmt`. Header-only or compiled.
- **Boost** — the largest collection, and the source of much of the standard library: `Asio` (networking, and the model for `std::execution`), `Beast` (HTTP/WebSocket), `Filesystem`, `ProgramOptions`, `MultiPrecision`, `Intrusive`. Pull individual libraries rather than all of it.
- **Abseil** — Google's base library: `absl::flat_hash_map`, `StatusOr`, string utilities, and the container types `std::flat_map` was modelled on.
- **`protobuf` / `flatbuffers` / `Cap'n Proto`** — schema-checked serialisation, which is the answer to most "untrusted deserialisation" defects.
- **`Catch2` / `doctest` / `GoogleTest` / `Google Benchmark`** — the testing and measurement layer.

The one dependency decision that ages badly is adopting a framework whose build system is its own world (older Boost.Build setups, some game engines). Every extra build system in a tree is one more thing CI has to reproduce exactly.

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

## Primary sources and version checks

The release and standard statements in this reference were checked against the official sources below on 2026-12-21. Third-party tool recommendations are workflow choices, not normative language requirements; confirm their current CLI options and supported compiler matrix against the versions pinned by the project. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record it in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [ISO C++ — the Standard, and which revision is current](https://isocpp.org/std/the-Standard)
- [Working draft of the C++ standard (current sources)](https://eel.is/c++draft/)
- [WG21 papers and meeting index](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/)
- [CMake documentation — presets, targets and `target_*` commands](https://cmake.org/documentation/)
- [Clang documentation — sanitizers, `clang-tidy`, `clang-format`](https://clang.llvm.org/docs/)
