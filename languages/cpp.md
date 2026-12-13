# C++

**एक नज़र में (हिंदी):** C की गति और ऑब्जेक्ट-ओरिएंटेशन का मेल। गेम इंजन, ब्राउज़र, ट्रेडिंग सिस्टम — जहाँ हर माइक्रोसेकंड मायने रखता है।

| | |
|---|---|
| पहला रिलीज़ | 1983 (as C with Classes, 1979) — Bjarne Stroustrup, Bell Labs |
| Paradigm | Multi-paradigm: procedural, object-oriented, generic, functional |
| Typing | Static, nominally typed, templates give compile-time generics |
| Memory | Manual with RAII; smart pointers; no garbage collector |
| File extension | `.cpp, .hpp, .cc, .h` |
| Current version | C++23 (C++26 in progress) |
| TIOBE, Dec 2026 | 4 (8.04%) |

## 1. What it is and where it is used

C++ is a systems language that adds classes, templates, exceptions and the STL to C, with a promise of zero-cost abstraction: you should not pay at run time for what you do not use. It is the language of performance-critical software that is still large and structured.

**Used for:** game engines (Unreal), browsers (Chrome, Firefox), databases, trading systems, computer vision, robotics, CAD, HPC, embedded with rich features.

## 2. Syntax foundations

```c++
#include <iostream>
#include <string>
#include <vector>
#include <numeric>

struct Order { std::string id; double amount; std::string status; };

double total(const std::vector<Order>& orders) {
    double sum = 0.0;
    for (const auto& o : orders) {
        if (o.status == "cancelled") continue;
        sum += o.amount;
    }
    return sum * 1.18;                       // GST
}

int main() {
    std::vector<Order> orders{{"A1", 1000, "paid"}, {"A2", 500, "cancelled"}};
    std::cout << "Total: " << total(orders) << '\n';
}
```

Templates are the generics mechanism and are compiled per type. RAII — a destructor releases a resource — is the central idiom. Prefer `std::vector`, `std::string`, `std::unique_ptr` and algorithms over raw arrays and `new`.

## 3. Syntax highlighting — this language's tokens

How C++ source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in C++ | Colour |
|---|---|---|
| Keyword | `class, template, namespace, const` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, for, throw` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `1.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `std::vector` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `::` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Preprocessor lines and template parameters often get their own colours. `std::` prefixes are namespace qualifiers — some themes dim them, which is a useful signal.

## 4. Strengths

- Peak performance with high-level structure — zero-cost abstractions are real.
- Deterministic resource management through RAII and destructors.
- Huge ecosystem: Boost, Qt, OpenCV, Eigen, game engines, GPU libraries.
- Full control over memory layout, cache behaviour and threading.
- Standards committee ships a substantial new version every three years.

## 5. Weaknesses and traps

- Very large language with many ways to do the same thing.
- Memory safety is still your responsibility; use-after-free and dangling references are easy.
- Compile times are slow, template errors are unreadable.
- Package management is fragmented compared with npm or pip.
- Easy to write C++ that is really C with classes — and pay for both.

## 6. Common mistakes

- Using `new`/`delete` instead of smart pointers and containers.
- Returning references to local variables.
- Ignoring the rule of five when a class owns a resource.
- Copying large objects by value in hot loops instead of `const&`.
- Data races from unsynchronised shared state.

## 7. Best practices in 2026

- Target the C++ Core Guidelines; enable `-Wall -Wextra` and sanitizers.
- Use `std::unique_ptr`/`shared_ptr`, `std::span`, `std::optional`, `std::variant`.
- Mark functions `const`, `noexcept` and `constexpr` where true.
- Prefer ranges and algorithms to hand-written loops.
- Use CMake with presets, clang-format and clang-tidy in CI.
- For new code, weigh Rust seriously where memory safety dominates.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Build | CMake, Bazel, Meson, vcpkg/Conan |
| Compiler | GCC, Clang, MSVC |
| Testing | GoogleTest, Catch2, doctest |
| Analysis | clang-tidy, cppcheck, sanitizers, Valgrind |
| Libraries | Boost, Qt, Eigen, OpenCV, fmt |
| Formatting | clang-format |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the C++ idiom: RAII, smart pointers, templates and the STL algorithms | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** performance is the product — games, browsers, databases, robotics, simulation, embedded with rich features.
- **Avoid when:** web backends, scripts, CRUD apps, or teams without the experience to keep memory and templates under control.
- **Compared with:** faster and more controllable than Java or C#; far more complex than Go; less memory-safe than Rust but with a much larger existing ecosystem.
