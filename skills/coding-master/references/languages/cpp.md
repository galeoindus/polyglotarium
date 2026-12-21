# C++

## Snapshot
Statically typed, compiled, zero-overhead abstractions, RAII, templates, multiple inheritance, manual lifetime with library help. The language spans C-with-classes to heavily generic modern code. `std::` containers and smart pointers are the default; raw `new`/`delete` is legacy.

## Layout and commands
```
CMakeLists.txt            build (prefer CMake + a preset file)
include/ src/             headers and sources
tests/                    GoogleTest / Catch2 / doctest
build/                    out-of-tree build directory
```
```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build build -j
ctest --test-dir build --output-on-failure
clang++ -std=c++20 -Wall -Wextra -Wpedantic -Wshadow -Wconversion -Werror ...
clang-tidy -p build src/*.cpp
clang-format -i src/*.cpp
clang++ -g -fsanitize=address,undefined ...
clang++ -g -fsanitize=thread ...
valgrind --leak-check=full ./app
gdb ./app  |  lldb ./app
perf record -g ./app
```

## Idioms that matter
- RAII for every resource: `std::unique_ptr`, `std::shared_ptr` (only for genuinely shared ownership), `std::vector`, `std::string`, `std::fstream`.
- Rule of zero: if you can avoid declaring a destructor, copy and move constructor, do — let the members handle it.
- Pass by `const&` for read-only, by value for cheap types and for "I will copy anyway", `&&` for moves.
- `std::string_view` / `std::span` for non-owning views — and never outlive the owner.
- `emplace_back` over `push_back` when constructing in place; `reserve` before a known-size loop.
- `override` on every override; `final` where further derivation is wrong; `= default` / `= delete` explicitly.
- `constexpr` for compile-time values; `[[nodiscard]]` on functions whose result matters.
- Range-`for` with `const auto&`; structured bindings for pairs/tuples.
- Errors: exceptions for exceptional cases, `std::optional` for absence, `std::expected` (C++23) or an `outcome`-style type where exceptions are banned.
- Templates: constrain with concepts (C++20) so errors name the real requirement.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Dangling reference/view | garbage or crash later | own the data, or keep the owner alive |
| Iterator invalidation | crash after `push_back`/`erase` | re-acquire the iterator; use index or `erase-remove` |
| Use after move | empty string/vector | do not use a moved-from object |
| Slicing | derived part lost | take by reference, or make the base abstract |
| Virtual call in a constructor | base version runs | do not call virtuals during construction |
| Missing virtual destructor | leak / UB on delete via base | `virtual ~Base() = default;` |
| Returning a reference to a local | UB | return by value |
| Uninitialised member | garbage | in-class initialisers `int x = 0;` |
| `shared_ptr` cycle | leak | `weak_ptr` for back edges |
| Integer signed/unsigned mix | wrong comparisons, huge values | `-Wsign-conversion`, explicit casts |
| `std::endl` in a loop | flushed every line, slow | `'\n'` |
| Copying a big object by value | O(n) copies | `const&`, move |
| Exception escaping a destructor | terminate | destructors `noexcept`, catch inside |
| ODR violation (header definitions) | link errors, weird runtime | `inline`, or move to a .cpp |
| Template error wall | 200 lines for one mistake | read the first "required from" line, use concepts |

## Debugging
`-g -O0` for stepping, `-g -O2` to reproduce optimiser-only bugs (usually UB — go to ASan/UBSan). `gdb`: `bt full`, `info locals`, `p *ptr`, `watch -l obj.member`, `catch throw` to break at the throw site instead of the catch. ASan gives the allocation and free stack for use-after-free; TSan for races; `-D_GLIBCXX_DEBUG` catches container misuse (at a cost). For template errors, read the *first* line that mentions your own type.

## Error decoder
`undefined reference to 'Foo::bar()'` → missing definition or a link-order problem. `multiple definition` → a non-`inline` function in a header. `terminate called after throwing` → an exception escaped a `noexcept` context. `pure virtual method called` → a virtual call on a destroyed/incomplete object. `std::bad_alloc` → out of memory or a huge size computation. Full table: `../core/error-message-decoder.md`.

## Performance
`perf` first. Wins: better algorithm and data layout, avoid copies (`const&`, move, `reserve`), cache locality (contiguous `std::vector` beats a list of pointers), fewer allocations (arena, pool, `small_vector`), avoid `shared_ptr` atomic refcounts in hot paths, `std::pmr` for allocation-heavy code, then `-O3 -march=native -flto`. Virtual dispatch is cheap; a virtual call in a per-element loop is not.

## Review checklist
1. No raw `new`/`delete`; ownership expressed in types.
2. No dangling `string_view`/`span`/reference returned from a function.
3. Every class with virtual functions has a virtual destructor.
4. Rule of zero/five applied consistently; no accidental shallow copies.
5. Builds clean with `-Wall -Wextra -Wconversion -Wshadow -Werror`; clean under ASan/UBSan/TSan in CI.
6. No `using namespace std;` in headers.
7. `const` correctness; `[[nodiscard]]` on fallible returns.
8. Exceptions cannot escape destructors; no exceptions across a C ABI boundary.
