# C++ — A to Z (complete reference)

**एक नज़र में (हिंदी):** C++ में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 83 |
| Operators and punctuation | 14 |
| Number / literal forms | 13 |
| Data types | 14 |
| Built-ins listed | 16 |
| Official reference | https://en.cppreference.com/w/cpp/keyword |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

C++ has about **95 keywords**, including alternative tokens (`and`, `not`, `xor`) and C++20 modules and coroutines.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `alignas` | Modifier / annotation | Set alignment | #569CD6 blue / #E06C75 red |
| `alignof` | Operator | Query alignment | #D4D4D4 grey / #56B6C2 cyan |
| `and` | Operator | Alternative spelling of && | #D4D4D4 grey / #56B6C2 cyan |
| `asm` | Keyword | Inline assembly | #569CD6 blue / #C678DD purple |
| `auto` | Type / class | Deduced type | #4EC9B0 teal / #E5C07B yellow |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `bool` | Type / class | Boolean type | #4EC9B0 teal / #E5C07B yellow |
| `break` | Control keyword | Exit loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `catch` | Control keyword | Handle exception | #C586C0 mauve / #C678DD purple |
| `char` | Type / class | Character type | #4EC9B0 teal / #E5C07B yellow |
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |
| `co_await` | Control keyword | Suspend in a coroutine | #C586C0 mauve / #C678DD purple |
| `co_return` | Control keyword | Return from a coroutine | #C586C0 mauve / #C678DD purple |
| `co_yield` | Control keyword | Produce from a coroutine | #C586C0 mauve / #C678DD purple |
| `concept` | Keyword | Named template constraint | #569CD6 blue / #C678DD purple |
| `const` | Modifier / annotation | Cannot be modified | #569CD6 blue / #E06C75 red |
| `const_cast` | Operator | Add or remove constness | #D4D4D4 grey / #56B6C2 cyan |
| `consteval` | Modifier / annotation | Must run at compile time | #569CD6 blue / #E06C75 red |
| `constexpr` | Modifier / annotation | Can run at compile time | #569CD6 blue / #E06C75 red |
| `constinit` | Modifier / annotation | Compile-time initialisation | #569CD6 blue / #E06C75 red |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `decltype` | Operator | Type of an expression | #D4D4D4 grey / #56B6C2 cyan |
| `default` | Control keyword | Switch fallback or defaulted member | #C586C0 mauve / #C678DD purple |
| `delete` | Operator | Remove or forbid a function | #D4D4D4 grey / #56B6C2 cyan |
| `do` | Control keyword | Do-while loop | #C586C0 mauve / #C678DD purple |
| `double` | Type / class | Double-precision float | #4EC9B0 teal / #E5C07B yellow |
| `dynamic_cast` | Operator | Checked polymorphic cast | #D4D4D4 grey / #56B6C2 cyan |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Type / class | Enumeration | #4EC9B0 teal / #E5C07B yellow |
| `explicit` | Modifier / annotation | No implicit conversion | #569CD6 blue / #E06C75 red |
| `export` | Keyword | Module export | #569CD6 blue / #C678DD purple |
| `extern` | Modifier / annotation | Defined elsewhere | #569CD6 blue / #E06C75 red |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `float` | Type / class | Single-precision float | #4EC9B0 teal / #E5C07B yellow |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `friend` | Modifier / annotation | Grant access to private members | #569CD6 blue / #E06C75 red |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `goto` | Control keyword | Jump to label | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `inline` | Modifier / annotation | Allow definition in a header | #569CD6 blue / #E06C75 red |
| `int` | Type / class | Integer type | #4EC9B0 teal / #E5C07B yellow |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `long` | Type / class | Wider integer | #4EC9B0 teal / #E5C07B yellow |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `mutable` | Modifier / annotation | Changeable in a const method | #569CD6 blue / #E06C75 red |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `namespace` | Keyword | Named scope | #569CD6 blue / #C678DD purple |
| `new` | Operator | Allocate on the heap | #D4D4D4 grey / #56B6C2 cyan |
| `noexcept` | Modifier / annotation | Function does not throw | #569CD6 blue / #E06C75 red |
| `not` | Operator | Alternative spelling of ! | #D4D4D4 grey / #56B6C2 cyan |
| `nullptr` | Literal / constant | Null pointer literal | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `operator` | Keyword | Define or overload an operator | #569CD6 blue / #C678DD purple |
| `or` | Operator | Alternative spelling of \|\| | #D4D4D4 grey / #56B6C2 cyan |
| `override` | Modifier / annotation | Must override a base method | #569CD6 blue / #E06C75 red |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `private` | Modifier / annotation | Accessible in the class | #569CD6 blue / #E06C75 red |
| `protected` | Modifier / annotation | Accessible in subclasses | #569CD6 blue / #E06C75 red |
| `public` | Modifier / annotation | Accessible everywhere | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `register` | Keyword | Removed hint, reserved | #569CD6 blue / #C678DD purple |
| `reinterpret_cast` | Operator | Reinterpret the bits | #D4D4D4 grey / #56B6C2 cyan |
| `requires` | Keyword | Template requirement | #569CD6 blue / #C678DD purple |
| `return` | Control keyword | Leave function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `short` | Type / class | Narrower integer | #4EC9B0 teal / #E5C07B yellow |
| `signed` | Type / class | Signed integer | #4EC9B0 teal / #E5C07B yellow |
| `sizeof` | Operator | Size in bytes | #D4D4D4 grey / #56B6C2 cyan |
| `static` | Modifier / annotation | Internal linkage or class-level | #569CD6 blue / #E06C75 red |
| `static_assert` | Keyword | Compile-time assertion | #569CD6 blue / #C678DD purple |
| `static_cast` | Operator | Checked conversion | #D4D4D4 grey / #56B6C2 cyan |
| `struct` | Type / class | Public-by-default class | #4EC9B0 teal / #E5C07B yellow |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `template` | Keyword | Generic definition | #569CD6 blue / #C678DD purple |
| `this` | Keyword | Pointer to current object | #569CD6 blue / #C678DD purple |
| `thread_local` | Modifier / annotation | Per-thread storage | #569CD6 blue / #E06C75 red |
| `throw` | Control keyword | Throw exception | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |
| `typedef` | Keyword | Type alias | #569CD6 blue / #C678DD purple |
| `typeid` | Operator | Run-time type information | #D4D4D4 grey / #56B6C2 cyan |
| `typename` | Keyword | Mark a dependent type | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `union` | Type / class | Overlapping storage | #4EC9B0 teal / #E5C07B yellow |
| `unsigned` | Type / class | Unsigned integer | #4EC9B0 teal / #E5C07B yellow |
| `using` | Keyword | Alias or scope import | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `virtual` | Modifier / annotation | Overridable at run time | #569CD6 blue / #E06C75 red |
| `void` | Type / class | No type | #4EC9B0 teal / #E5C07B yellow |
| `volatile` | Modifier / annotation | May change externally | #569CD6 blue / #E06C75 red |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `wchar_t` | Type / class | Wide character | #4EC9B0 teal / #E5C07B yellow |
| `while` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### X

| Word | Category | What it does | Colour |
|---|---|---|---|
| `xor` | Operator | Alternative spelling of ^ | #D4D4D4 grey / #56B6C2 cyan |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic, overloadable | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts, also stream insertion and extraction | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `== != < >` | Operator | Comparison, often overloaded | #D4D4D4 grey / #56B6C2 cyan |
| `& *` | Operator | Reference and dereference | #D4D4D4 grey / #56B6C2 cyan |
| `-> ::` | Operator | Member access and scope resolution | #D4D4D4 grey / #56B6C2 cyan |
| `?:` | Operator | Ternary | #D4D4D4 grey / #56B6C2 cyan |
| `new / delete` | Operator | Heap allocation and release | #D4D4D4 grey / #56B6C2 cyan |
| `typeid` | Operator | Run-time type information | #D4D4D4 grey / #56B6C2 cyan |
| `noexcept` | Operator | Does not throw | #D4D4D4 grey / #56B6C2 cyan |
| `<=>` | Operator | Three-way comparison, C++20 | #D4D4D4 grey / #56B6C2 cyan |
| `[[ ]]` | Operator | Attribute | #D4D4D4 grey / #56B6C2 cyan |
| `R"( )"` | Operator | Raw string literal | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int | #569CD6 blue / #D19A66 orange |
| `42u` | unsigned | #569CD6 blue / #D19A66 orange |
| `42L / 42LL` | long and long long | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary, C++14 | #569CD6 blue / #D19A66 orange |
| `0xFF` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `1'000'000` | Digit separator | #569CD6 blue / #D19A66 orange |
| `3.14` | double | #569CD6 blue / #D19A66 orange |
| `3.14f` | float | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `'A'` | char literal | #569CD6 blue / #D19A66 orange |
| `u8"x" L"x"` | UTF-8 and wide strings | #569CD6 blue / #D19A66 orange |
| `nullptr` | Typed null pointer | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `char` | One byte | #4EC9B0 teal / #E5C07B yellow |
| `int` | Usually 32-bit | #4EC9B0 teal / #E5C07B yellow |
| `long / long long` | Wider integers | #4EC9B0 teal / #E5C07B yellow |
| `float / double` | IEEE-754 | #4EC9B0 teal / #E5C07B yellow |
| `std::string` | Owning text | #4EC9B0 teal / #E5C07B yellow |
| `std::string_view` | Non-owning text view | #4EC9B0 teal / #E5C07B yellow |
| `std::vector` | Growable array | #4EC9B0 teal / #E5C07B yellow |
| `std::array` | Fixed-size array | #4EC9B0 teal / #E5C07B yellow |
| `std::map` | Ordered key-value | #4EC9B0 teal / #E5C07B yellow |
| `std::unordered_map` | Hash map | #4EC9B0 teal / #E5C07B yellow |
| `std::optional` | Value or nothing | #4EC9B0 teal / #E5C07B yellow |
| `std::variant` | Type-safe union | #4EC9B0 teal / #E5C07B yellow |
| `std::unique_ptr` | Sole owner pointer | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `std::accumulate` | Built-in function | Fold a range | #DCDCAA yellow / #61AFEF blue |
| `std::chrono::steady_clock` | Built-in function | Monotonic time | #DCDCAA yellow / #61AFEF blue |
| `std::cin` | Built-in function | Standard input stream | #DCDCAA yellow / #61AFEF blue |
| `std::cout` | Built-in function | Standard output stream | #DCDCAA yellow / #61AFEF blue |
| `std::find` | Built-in function | Find an element | #DCDCAA yellow / #61AFEF blue |
| `std::forward` | Built-in function | Perfect forwarding | #DCDCAA yellow / #61AFEF blue |
| `std::getline` | Built-in function | Read a line | #DCDCAA yellow / #61AFEF blue |
| `std::make_unique` | Built-in function | Create an owning pointer | #DCDCAA yellow / #61AFEF blue |
| `std::move` | Built-in function | Cast to rvalue | #DCDCAA yellow / #61AFEF blue |
| `std::mutex` | Built-in function | Mutual exclusion | #DCDCAA yellow / #61AFEF blue |
| `std::size` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |
| `std::sort` | Built-in function | Sort a range | #DCDCAA yellow / #61AFEF blue |
| `std::stoi` | Built-in function | Text to int | #DCDCAA yellow / #61AFEF blue |
| `std::thread` | Built-in function | Run concurrently | #DCDCAA yellow / #61AFEF blue |
| `std::to_string` | Built-in function | Convert to text | #DCDCAA yellow / #61AFEF blue |
| `std::transform` | Built-in function | Map a range | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.cpp`, `.cc`, `.hpp`, `.h` |
| Source encoding | UTF-8 in practice |
| Comment | `//`, `/* */` |
| Compile | `g++ -std=c++23 -Wall -Wextra` |
| Headers | Include, or modules in C++20 |
| Entry point | `int main()` |

## Part 7 — What the machine actually runs

C++ compiles to machine code through the same pipeline as C. Templates are expanded at compile time, so `std::vector<int>` and `std::vector<double>` become two separate types in the binary — that is the cost of zero-overhead generics. Undefined behaviour is not checked: an out-of-bounds `operator[]` is simply a memory write somewhere, which is why sanitizers matter in testing.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `<iostream>` | cin, cout, cerr, endl |
| `<string>` | std::string and std::to_string |
| `<string_view>` | Non-owning text view |
| `<vector>` | Growable array |
| `<array>` | Fixed-size array |
| `<deque> / <list>` | Double-ended queue and linked list |
| `<map> / <unordered_map>` | Ordered and hashed maps |
| `<set> / <unordered_set>` | Ordered and hashed sets |
| `<algorithm>` | sort, find, transform, remove_if, lower_bound |
| `<numeric>` | accumulate, iota, reduce |
| `<functional>` | function, bind, reference_wrapper |
| `<memory>` | unique_ptr, shared_ptr, make_unique, allocator |
| `<utility>` | pair, move, forward, swap |
| `<optional> / <variant> / <any>` | Sum and optional types |
| `<tuple>` | Fixed heterogeneous group |
| `<ranges>` | Views and range algorithms, C++20 |
| `<span>` | Non-owning contiguous view, C++20 |
| `<fstream>` | File input and output streams |
| `<sstream>` | String streams for parsing |
| `<chrono>` | Clocks, durations, time points |
| `<thread> / <mutex> / <atomic>` | Concurrency primitives |
| `<filesystem>` | Paths, directories, file operations |
| `<random>` | Engines and distributions |
| `<regex>` | Regular expressions |
| `<type_traits>` | Compile-time type queries |
| `<iterator>` | Iterator categories and helpers |
| `<limits>` | numeric_limits for every type |
| `<cmath>` | Maths functions |
| `<stdexcept>` | Standard exception types |
| `<iomanip>` | Stream formatting manipulators |

## Reading tip

Templates and `::` scope resolution dominate C++ visual texture. `->` return types, `[[attributes]]` and raw string literals each get their own token in good grammars.
