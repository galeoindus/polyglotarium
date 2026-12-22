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
| Release cadence | ISO standard every three years: 2011, 2014, 2017, 2020, 2023; the next is C++26, whose DIS ballot did not pass in October 2026 and which went back for a further ballot, so C++23 remains the current standard |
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

```text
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

### Presets, so the flags live in one place

`CMakePresets.json` is the answer to "which flags did I use last time". It is versioned with the code, it is read by `cmake --preset`, and it keeps the sanitizer configuration out of your shell history.

```json
{
  "version": 6,
  "configurePresets": [
    {
      "name": "base",
      "hidden": true,
      "generator": "Ninja",
      "binaryDir": "${sourceDir}/build/${presetName}",
      "cacheVariables": {
        "CMAKE_CXX_STANDARD": "20",
        "CMAKE_CXX_EXTENSIONS": "OFF",
        "CMAKE_EXPORT_COMPILE_COMMANDS": "ON"
      }
    },
    { "name": "debug",   "inherits": "base",
      "cacheVariables": { "CMAKE_BUILD_TYPE": "Debug" } },
    { "name": "release", "inherits": "base",
      "cacheVariables": { "CMAKE_BUILD_TYPE": "RelWithDebInfo" } },
    { "name": "asan",    "inherits": "debug",
      "cacheVariables": {
        "CMAKE_CXX_FLAGS": "-fsanitize=address,undefined -fno-omit-frame-pointer -fno-sanitize-recover=all"
      } },
    { "name": "tsan",    "inherits": "debug",
      "cacheVariables": { "CMAKE_CXX_FLAGS": "-fsanitize=thread" } }
  ],
  "buildPresets": [
    { "name": "asan",   "configurePreset": "asan" },
    { "name": "tsan",   "configurePreset": "tsan" },
    { "name": "release","configurePreset": "release" }
  ]
}
```

```bash
cmake --preset asan && cmake --build --preset asan -j"$(nproc)"
ctest --preset debug
```

`-fno-sanitize-recover=all` is the flag that matters in CI: by default UBSan prints a diagnostic and carries on, so the job goes green with undefined behaviour in the log.

### Flags that change the binary's meaning

| Flag | Effect | Trap |
|---|---|---|
| `-std=c++20` vs `gnu++20` | strict ISO vs GNU extensions | extensions compile here and fail on MSVC |
| `-fno-exceptions` | removes exception support | `std::vector::at`, `std::stoi` and every allocation path change behaviour |
| `-fno-rtti` | removes `dynamic_cast`/`typeid` | `dynamic_cast` becomes a compile error; `typeid` still compiles in some places |
| `-D_GLIBCXX_ASSERTIONS` | bounds checks in libstdc++ containers | safe to ship; small cost, no ABI change |
| `-D_GLIBCXX_DEBUG` | full debug containers | changes container layout — never link with a normal TU |
| `-static-libstdc++ -static-libgcc` | no libstdc++ dependency | no shared security updates for the standard library |
| `-march=native` | target the build machine's ISA | the binary crashes with `Illegal instruction` on any older CPU; never ship it |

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
| Data race on a plain `int` shared between threads | wrong results only under load, or a TSan report in CI and nothing locally | `std::atomic`, a mutex, or move ownership into one thread |
| `std::async` used as a thread pool | work serialises, latency climbs with the number of "concurrent" tasks | a real pool, or `std::jthread` per long-lived worker |
| Cancellation that never arrives | shutdown hangs on a blocking `pop`/`recv` | close the queue or use a stop-aware wait, not just `stop_requested()` |
| Header that is not self-contained | `error: 'vector' was not declared` in a file that did not change | include what you use; run the self-contained-header probe in CI |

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

### A worked session

The symptom: a release build segfaults once an hour under load, and the debug build has never crashed.

1. **Reproduce under a sanitizer before reading any code.** A crash that only appears optimised is UB, a race, or an uninitialised read; the sanitizer names which.

```bash
$ c++ -std=c++20 -g -O1 -fsanitize=address,undefined -fno-omit-frame-pointer \
      -Iinclude src/*.cpp -o build/app_san
$ ./build/app_san --replay traffic.log
```

```text
==41217==ERROR: AddressSanitizer: heap-use-after-free on address 0x604000000010
READ of size 8 at 0x604000000010 thread T0
    #0 0x4f2b1b in Report::total() const src/report.cpp:42
    #1 0x4f2a90 in main src/main.cpp:17
0x604000000010 is located 0 bytes inside of 48-byte region [0x604000000010,0x604000000040)
freed by thread T0 here:
    #0 0x7f2c1a in operator delete(void*) (/lib/libasan.so+0x...)
    #1 0x4f29e0 in std::default_delete<Report>::operator()(...) 
    #2 0x4f2880 in main src/main.cpp:14
previously allocated by thread T0 here:
    #0 0x7f2b40 in operator new(unsigned long)
    #1 0x4f27d0 in main src/main.cpp:12
SUMMARY: AddressSanitizer: heap-use-after-free src/report.cpp:42 in Report::total() const
```

2. **Read the report in the right order.** The first frame is where the bad access happened — `report.cpp:42`, `Report::total()`. The interesting frames are the two allocation stacks at the bottom: `freed by` at `main.cpp:14` and `allocated by` at `main.cpp:12`. The bug is the gap between them.

```cpp
// main.cpp
12    auto report = std::make_unique<Report>(cfg);   // owner
13    Renderer renderer;
14    renderer.set_report(std::move(report));        // ownership transferred
15    ...
17    std::cout << report->total() << '\n';         // reads the moved-from pointer
```

3. **Recognise the shape.** `report` is a `unique_ptr` that was moved into `renderer`, so `report` is now null and `renderer` owns it — but line 17 still dereferences the local. The debug build "works" because `-O0` leaves the stale pointer readable; the optimised build either elides the object or reuses the storage.

4. **Fix the ownership, not the symptom.** Either keep the `unique_ptr` and pass a reference:

```cpp
auto report = std::make_unique<Report>(cfg);
Renderer renderer;
renderer.set_report(*report);                       // borrows, does not own
std::cout << report->total() << '\n';
```

or move it and read through the new owner. What you must not do is add a `.get()` before the move to keep a raw pointer — that is the same bug with an extra step, and ASan will find it again next quarter.

5. **Gate it.** Add the ASan preset to CI, and run the test suite through it. A suite that passes only under `-O0` is not a passing suite.

When ASan is clean and the crash remains, the next tool depends on the shape: TSan if there are threads, `valgrind --tool=memcheck` if the build is a debug one and ASan is unavailable, and `gdb -batch -ex run -ex 'bt full' -ex 'info threads'` to see which thread died and what it was holding. `catch throw` is the one to remember for exception bugs, because by the time a `catch` runs, the stack that threw is gone.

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
| `error: use of deleted function 'std::unique_ptr<...>::unique_ptr(const ...&)'` | copying something that is move-only | `std::move` at the transfer point, or take by reference |
| `error: static assertion failed: ...` | a `static_assert`, a concept, or a library constraint rejected the type | read the assertion message first — it is written for this case |
| `error: constexpr evaluation operation count exceeds limit` | GCC's constexpr budget (33554432 by default) was hit | move the work out of the header; raise `-fconstexpr-ops-limit=` only if you must |

## Performance

Cost in modern C++ is dominated by memory: cache misses from pointer-chasing (a `list`, a `map`, a `vector<unique_ptr<T>>`), allocation traffic, and copies. Virtual dispatch and templates are usually free by comparison — a virtual call is a couple of loads plus an indirect branch, which only matters in a per-element inner loop.

Measure with `perf record -g` for the hot function, then `perf stat` to classify the bottleneck (front-end, LLC misses, branch misses) — the fix for a cache-bound loop is layout, the fix for a branch-bound loop is removing the branch. Use Google Benchmark with `DoNotOptimize` for micro-benchmarks; a benchmark without it measures the optimiser deleting your code.

1. **Algorithm and data structure.** `unordered_map` instead of `map` when you do not need order; a flat sorted `vector` plus `lower_bound` beats both for small N and cache locality.
2. **Data layout.** `vector<T>` of values, not `vector<unique_ptr<T>>`; struct-of-arrays when you scan one field over millions of rows. This is the biggest single win in most C++ code.
3. **Cut allocations.** Arena/`std::pmr::monotonic_buffer_resource` for a request-scoped graph; a pool for fixed-size nodes; `small_vector`-style inline storage for the common small case.

Compile time is the other performance axis, and on a large codebase it is the one people actually feel. `-ftime-trace` (Clang) writes a JSON profile you can open in `chrome://tracing` and shows which headers cost the most; precompiled headers, `extern template`, forward declarations in headers, and a unity build for CI all cut wall time. The waste is turning on `-O3` everywhere to feel faster: it costs compile time and often slows the binary by increasing code size.

The waste of time: rewriting a hot loop with manual SIMD intrinsics, or reaching for `-Ofast`/`-ffast-math`, before `perf` shows the loop is compute-bound. On typical C++ business logic the loop is memory-bound, the intrinsics change nothing, and `-ffast-math` silently breaks NaN comparisons and reproducibility.

### Measuring the layout question

Data layout is the biggest lever in C++, so it is the one worth measuring rather than arguing about. Write two Google Benchmark cases over the same data, one as array-of-structs and one as struct-of-arrays, both wrapping the accumulator in `benchmark::DoNotOptimize` so the optimiser cannot delete the loop. Then confirm the mechanism with the hardware counters rather than assuming it:

```bash
perf stat -e cycles,instructions,cache-misses,cache-references ./build/bench --benchmark_filter=sum
```

If `cache-misses` per element drops by roughly the ratio of the struct size to the field size, the win is bandwidth and the SoA version is the answer. If it does not, the loop is compute-bound and layout is not your problem — go back to the algorithm. That check takes one command and prevents the most common wasted week in C++ optimisation: restructuring data for a bottleneck that was never memory.

Compile time deserves the same treatment. `-ftime-trace` writes a Chrome trace per translation unit; open it in `chrome://tracing` or `perfetto` and the widest bars are the headers you should remove. In practice the top three are usually `<iostream>`, a heavy framework header, and a `std::string`-heavy utility every file includes for one function.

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

## Concurrency and the memory model

C++ gives you threads, atomics and a formal memory model, and it gives you no safety net: a data race is undefined behaviour, not a stale read. Two threads touching the same non-atomic object, at least one writing, is UB — the optimiser is allowed to assume it never happens, and it will.

`std::thread` needs `-pthread` on GCC and Clang, at both compile and link time. Missing it on the link line produces `undefined reference to pthread_create` on older glibc, and silent success on newer ones, which is worse.

```cpp
#include <condition_variable>
#include <mutex>
#include <optional>
#include <queue>

template <class T>
class BlockingQueue {
public:
    explicit BlockingQueue(std::size_t capacity) : cap_(capacity) {}

    void push(T value) {
        std::unique_lock lock(m_);
        not_full_.wait(lock, [this] { return q_.size() < cap_ || closed_; });
        if (closed_) return;
        q_.push(std::move(value));
        not_empty_.notify_one();
    }

    std::optional<T> pop() {
        std::unique_lock lock(m_);
        not_empty_.wait(lock, [this] { return !q_.empty() || closed_; });
        if (q_.empty()) return std::nullopt;      // closed and drained
        T value = std::move(q_.front());
        q_.pop();
        not_full_.notify_one();
        return value;
    }

    void close() {
        { std::lock_guard lock(m_); closed_ = true; }
        not_empty_.notify_all();
        not_full_.notify_all();
    }

private:
    std::mutex m_;
    std::condition_variable not_empty_, not_full_;
    std::queue<T> q_;
    std::size_t cap_;
    bool closed_ = false;
};
```

Four things in that class are load-bearing. `wait` takes a predicate, which is the only way to survive spurious wakeups. `notify_one` after `pop` rather than before, so the woken producer does not immediately block again. `close()` sets the flag under the lock and then notifies **both** condition variables, because a worker blocked on `pop` and a producer blocked on `push` are waiting for different predicates. And `pop` returning `std::optional` makes shutdown a value, not an exception.

`std::jthread` (C++20) joins on destruction and carries a `std::stop_token`, which removes the "forgot to join" class of bug:

```cpp
#include <stop_token>
#include <thread>

std::jthread worker([&queue](std::stop_token st) {
    while (!st.stop_requested()) {
        if (auto item = queue.pop()) process(*item);
    }
});
// scope exit: request_stop(), then join()
```

The token alone is not enough, because `pop()` blocks. Cancellation needs both a stop request and `queue.close()`, and that is the general shape of cancellation in C++: there is no preemption, so every blocking point has to be told to give up.

### Ordering, in one table

Atomics default to `std::memory_order_seq_cst`, which is correct and the slowest. The other orders are only usable when you can state what you are publishing.

| Order | On a store | On a load | Use |
|---|---|---|---|
| `relaxed` | no ordering, atomicity only | same | counters, statistics, flags read only by `exchange`/CAS loops |
| `release` | no earlier access moves after it | illegal | publish data written before the store |
| `acquire` | illegal | no later access moves before it | read data published by a release store |
| `acq_rel` | both | both | read-modify-write operations |
| `seq_cst` | total order across all threads | total order | default; use when you cannot argue the others |

```cpp
std::atomic<bool> ready{false};
int payload = 0;

// producer thread
payload = 42;                                   // plain store
ready.store(true, std::memory_order_release);   // publishes everything above it

// consumer thread
if (ready.load(std::memory_order_acquire)) {
    assert(payload == 42);                      // guaranteed visible
}
```

Change both to `relaxed` and the assert can fire, on x86, in production. This is the one place where "it worked in testing" is worthless evidence.

Two more facts worth having. `std::async` is not a thread pool: the standard lets the implementation defer the call to `future::get`, and the returned future blocks in its destructor, so `std::async` in a loop serialises. And false sharing is real — two `std::atomic<int>` members in one struct share a cache line and ping-pong between cores; `std::hardware_destructive_interference_size` gives the padding, but its value is not stable across translation units, so pad with a literal 64 and a comment.

## Modules, headers and translation units

The preprocessor is why C++ builds are slow, and everything in this section is a way of managing it.

- **`#pragma once` or an include guard, never neither.** `#pragma once` is supported by every compiler in use and is shorter; the guard is portable and works over network filesystems where inode comparison fails. Either is fine; a header with neither is a bug that only shows up when it is included twice through different paths.
- **A header must be self-contained**: it includes everything it uses and compiles alone. The probe loop in the project-structure section checks that mechanically, and it is worth putting in CI because the failure is otherwise a missing-include error in a file the author never touched.
- **Forward-declare to cut the graph.** A header that needs only `class Widget;` and a reference should not include `widget.hpp`. Every include you remove from a widely-used header is a rebuild removed from every file that includes it.
- **`extern template` stops re-instantiation.** `extern template class std::vector<Big>;` in the header plus an explicit instantiation in one `.cpp` keeps N translation units from each generating the same code.
- **PIMPL trades a pointer for rebuilds.** Moving private members into an opaque `struct Impl` means changing them does not recompile clients. Worth it on a public library boundary, waste on an internal class.
- **`<iostream>` has a static initialiser.** Including it pulls in `std::ios_base::Init`, which runs before `main` in every translation unit that includes it. `#include <iosfwd>` in headers and `<iostream>` only in `main.cpp` is the standard fix.

### C++20 modules, honestly

Modules replace textual inclusion with semantic import, which removes the preprocessor from the equation and makes builds parallel and order-independent. The language support is done; the tooling is not, and that gap is the practical fact.

```cpp
// src/words.cppm
module;                       // global module fragment: includes live here
#include <string_view>
#include <vector>

export module words;

export namespace project {
std::vector<std::string_view> split_words(std::string_view text);
}
```

```cpp
// src/main.cpp
import words;
#include <iostream>           // legal, but prefer a header unit or std module

int main() {
    for (auto w : project::split_words("the quick brown fox"))
        std::cout << w << '
';
}
```

```cmake
add_library(project_words)
target_sources(project_words PUBLIC FILE_SET CXX_MODULES FILES src/words.cppm)
```

Where the support stands, and check the current release before planning around it: MSVC is the most complete (VS 2019 16.8 and later), Clang has modules from 16/17 with CMake 3.28 or newer driving it, and GCC arrived later and is still catching up on the standard library module. `import std;` needs a pre-built standard library module that many distributions do not ship, so `#include` in the global module fragment stays the portable choice.

Two rules that avoid most pain: a module interface unit's name must match its position in the build graph, and the BMI (the compiled module artefact) is tied to the exact compiler version — so a cached build directory from a different compiler is not reusable, and CI must not share one.

## Compile-time programming

`constexpr` is the feature that replaced most template metaprogramming, and it is the one to reach for first: a `constexpr` function is readable, debuggable, and evaluated at compile time only when the context demands it.

```cpp
#include <array>
#include <cstddef>

// The loop is executed by the compiler.
constexpr auto make_squares() {
    std::array<int, 16> table{};
    for (std::size_t i = 0; i < table.size(); ++i)
        table[i] = static_cast<int>(i * i);
    return table;
}

constexpr auto squares = make_squares();
static_assert(squares[7] == 49, "table generation is wrong");
```

`static_assert` needs a message before C++17 and does not after; keep the message anyway.

Concepts put the requirement in the signature, which is the difference between one error at the call site and a wall inside the implementation:

```cpp
#include <concepts>

template <class T>
concept FixedWidthInteger =
    std::integral<T> && !std::same_as<T, bool> && (sizeof(T) <= 8);

template <FixedWidthInteger T>
constexpr T clamp_to_byte(T v) { return v < 0 ? 0 : (v > 255 ? 255 : v); }
```

C++20 added `consteval` for functions that must be evaluated at compile time, and `constinit` for variables that must be constant-initialised without being `const` — the fix for the static initialisation order fiasco. C++23 added `if consteval`, which is how a function branches on whether it is being constant-evaluated:

```cpp
constexpr int scaled(int n) {
    if consteval { return n * 2; }        // C++23; use std::is_constant_evaluated() on C++20
    return runtime_scaled(n);
}
```

The cost is paid at build time. A deeply recursive `constexpr` evaluation hits a compiler limit, not a language one — GCC's default operation budget is 33554432 (`-fconstexpr-ops-limit=`), and the error names it. Template instantiation depth has its own cap (`-ftemplate-depth=`). When a build slows after a constexpr change, move the computation out of the header rather than raising the limit.

Reflection (P2996) would make most of this section obsolete by letting a program inspect its own types at compile time. It is targeted at C++26 and is not available in any shipping standard library at the time of writing — check the WG21 papers rather than any summary, including this one.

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
11. Every shared mutable object is behind a mutex, an atomic, or owned by exactly one thread — and the claim is written down.
12. Every blocking wait has a documented wake-up and a documented way to stop.
13. Atomics that are not `seq_cst` carry a comment stating what they publish or consume.
14. No `-march=native` and no `-ffast-math` in a shipped configuration.
15. New headers are self-contained, and any new `constexpr` work is bounded enough not to slow the build measurably.
16. The change passes the ASan preset, not only the debug build.

## Primary sources and version checks

The release and standard statements in this reference were checked against the official sources below on 2026-12-21. Third-party tool recommendations are workflow choices, not normative language requirements; confirm their current CLI options and supported compiler matrix against the versions pinned by the project. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record it in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [ISO C++ — the Standard, and which revision is current](https://isocpp.org/std/the-Standard)
- [Working draft of the C++ standard (current sources)](https://eel.is/c++draft/)
- [WG21 papers and meeting index](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/)
- [CMake documentation — presets, targets and `target_*` commands](https://cmake.org/documentation/)
- [Clang documentation — sanitizers, `clang-tidy`, `clang-format`](https://clang.llvm.org/docs/)
- [GCC online documentation — `-std=` options, constexpr limits, sanitizer flags](https://gcc.gnu.org/onlinedocs/)
- [cppreference — language and library reference with per-standard revision markers](https://en.cppreference.com/w/)
- [C++ Core Guidelines — the rules the review checklist is derived from](https://isocpp.github.io/CppCoreGuidelines/)
