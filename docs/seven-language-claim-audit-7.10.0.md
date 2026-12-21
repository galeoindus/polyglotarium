# Seven-language claim audit — 7.10.0

**Review date:** 2026-12-21  
**Scope:** the first seven principal references in the language index: Python, Rust, JavaScript/TypeScript, Java, C, C++ and C#/.NET.  
**Evidence rule:** prefer the current official specification, standards body, language project, or runtime vendor documentation. A draft/preview is explicitly labelled as such.

This record covers the version-sensitive claims and core language/runtime assertions in the seven reference posters and snapshots. It also records the boundary of the work: package/tool recommendations and command examples in the longer toolchain, debugging, profiling and testing sections are practice guidance, not language guarantees. Their options can vary by installed tool version, operating system and target. They have not each been executed against every OS/tool version; use the pinned project's versioned manual before copying a command into production.

## Python — `references/languages/python.md`

| ID | Technical claim checked | Official evidence | Result |
|---|---|---|---|
| PY-01 | Python is dynamically and strongly typed; names bind to objects; mutability is a property of objects, not variable declarations. | [Python data model](https://docs.python.org/3.15/reference/datamodel.html), [built-in types](https://docs.python.org/3.15/library/stdtypes.html) | Verified; wording describes Python object semantics, not a static type system. |
| PY-02 | Type annotations do not automatically validate values at runtime; tools/libraries may interpret them. | [Typing HOWTO](https://docs.python.org/3.15/howto/annotations.html), [typing module](https://docs.python.org/3.15/library/typing.html) | Verified. |
| PY-03 | Annotation scopes and deferred annotation evaluation changed in Python 3.14; introspection may trigger evaluation. | [Execution model](https://docs.python.org/3.15/reference/executionmodel.html), [What's New 3.14](https://docs.python.org/3.14/whatsnew/3.14.html) | Verified; explicitly version-scoped. |
| PY-04 | CPython uses reference counting with cyclic GC as an implementation detail; this is not a language-wide object-destruction guarantee. | [CPython object lifecycle](https://docs.python.org/3.15/c-api/refcounting.html), [GC interface](https://docs.python.org/3.15/library/gc.html) | Verified; correctly qualified as CPython implementation behaviour. |
| PY-05 | Optional free-threaded builds exist since 3.13; incompatible extension modules can re-enable the GIL. | [Free-threaded Python HOWTO](https://docs.python.org/3.15/howto/free-threading-python.html) | Verified; dependency compatibility caveat retained. |
| PY-06 | Python 3.15.3 is the latest stable 3.15 maintenance release as of the review date. | [Python 3.15.3 release](https://www.python.org/downloads/release/python-3153/), [release index](https://www.python.org/doc/versions/) | Verified: released 2026-12-08. |

## Rust — `references/languages/rust.md`

| ID | Technical claim checked | Official evidence | Result |
|---|---|---|---|
| RS-01 | Rust is statically typed with inference; ownership/moves and borrowing are checked by the compiler. | [The Rust Book — ownership](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html), [Rust Reference](https://doc.rust-lang.org/stable/reference/) | Verified. |
| RS-02 | `Rc<T>`/`Arc<T>` provide shared ownership; safe borrowing follows aliasing/lifetime rules rather than a simplistic universal XOR slogan. | [The Rust Book — references and borrowing](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html), [Rust Book — shared-state concurrency](https://doc.rust-lang.org/book/ch16-03-shared-state.html) | Verified; reference avoids overgeneralising the ownership model. |
| RS-03 | `Option<T>` models absence; `Result<T,E>` represents recoverable success/failure; `?` propagates compatible errors; panic is a distinct mechanism. | [Option](https://doc.rust-lang.org/std/option/enum.Option.html), [Result](https://doc.rust-lang.org/std/result/enum.Result.html), [panic](https://doc.rust-lang.org/std/macro.panic.html) | Verified; poster no longer claims “no exceptions” as if Rust had no panic mechanism. |
| RS-04 | `Send` and `Sync` express transfer/share safety across threads; unsafe code still has to uphold memory-safety obligations. | [Rust Reference — Send and Sync](https://doc.rust-lang.org/stable/reference/special-types-and-traits.html), [undefined behaviour](https://doc.rust-lang.org/stable/reference/behavior-considered-undefined.html) | Verified. |
| RS-05 | An `async fn` produces a future; it must be polled, normally by an executor, and does not start a thread by itself. | [Asynchronous programming in Rust](https://rust-lang.github.io/async-book/), [Future trait](https://doc.rust-lang.org/std/future/trait.Future.html) | Verified. |
| RS-06 | Rust 1.100.1 is the latest stable point release observed for this review. | [Rust 1.100.1 release announcement](https://blog.rust-lang.org/releases/latest/) | Verified: released 2026-11-27. |

## JavaScript / TypeScript — `references/languages/javascript-typescript.md`

| ID | Technical claim checked | Official evidence | Result |
|---|---|---|---|
| JT-01 | JavaScript is dynamically typed and permits implicit coercions; this is more precise than calling it simply “weakly typed”. | [ECMAScript language specification](https://tc39.es/ecma262/) | Verified; poster wording corrected. |
| JT-02 | TypeScript's type annotations and assertions are erased where they are type-only constructs; assertions do not perform runtime checks. Some TypeScript constructs can generate JavaScript runtime code. | [TypeScript Everyday Types](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html), [TypeScript from Scratch](https://www.typescriptlang.org/docs/handbook/typescript-from-scratch.html) | Verified; blanket erasure wording narrowed. |
| JT-03 | JavaScript's `Number` safe integer boundary is ±(2^53−1); `BigInt` is a distinct primitive for larger integer values. | [ECMAScript Number](https://tc39.es/ecma262/#sec-number), [ECMAScript BigInt](https://tc39.es/ecma262/#sec-bigint-objects) | Verified. |
| JT-04 | Promise jobs/microtasks are part of ECMAScript job scheduling; browser and Node event-loop phases and APIs are host-specific. | [ECMAScript Jobs and Host Operations](https://tc39.es/ecma262/#sec-jobs), [HTML event loops](https://html.spec.whatwg.org/multipage/webappapis.html#event-loops), [Node.js event loop](https://nodejs.org/en/learn/asynchronous-work/event-loop-timers-and-nexttick) | Verified; wording distinguishes the language spec from host scheduling. |
| JT-05 | The current TC39 page is an ECMAScript 2027 draft snapshot dated 2026-12-17, not a final published standard. | [TC39 current specification](https://tc39.es/ecma262/) | Verified; labelled “draft”. |
| JT-06 | TypeScript 7.1.2 is the latest listed TypeScript compiler release as of 2026-12-21. | [Official TypeScript releases](https://github.com/microsoft/TypeScript/releases) | Verified: published 2026-12-17. |

## Java — `references/languages/java.md`

| ID | Technical claim checked | Official evidence | Result |
|---|---|---|---|
| JA-01 | Java is nominally and statically typed; generic types use erasure with the erasure of the leftmost bound, not a universal substitution to `Object`. | [Java Language Specification — Type Erasure](https://docs.oracle.com/javase/specs/jls/se27/html/jls-4.html#jls-4.6) | Verified; earlier oversimplification avoided. |
| JA-02 | Primitive types and boxed reference types have distinct semantics. | [JLS — Types, Values and Variables](https://docs.oracle.com/javase/specs/jls/se27/html/jls-4.html) | Verified. |
| JA-03 | Virtual threads are standard in JDK 21+ and target high-throughput concurrency for blocking-style tasks, not faster CPU execution. | [Oracle virtual threads guide](https://docs.oracle.com/en/java/javase/27/core/virtual-threads.html), [JEP 444](https://openjdk.org/jeps/444) | Verified; performance claim appropriately bounded. |
| JA-04 | Structured Concurrency remains a seventh-preview API in JDK 27. | [JDK 27 significant changes](https://docs.oracle.com/en/java/javase/27/migrate/significant-changes-jdk-27-release.html), [JEP 533](https://openjdk.org/jeps/533) | Verified; explicitly marked preview. |
| JA-05 | JDK 27 is the latest feature release and JDK 25 the latest LTS release on the review date. | [Oracle Java downloads](https://www.oracle.com/java/technologies/downloads/) | Verified; release page lists JDK 27 and JDK 25. |
| JA-06 | Class-file target version determines minimum compatible JVM; native-image is an alternative toolchain with additional constraints. | [JDK 27 `javac` documentation](https://docs.oracle.com/en/java/javase/27/docs/specs/man/javac.html), [GraalVM Native Image](https://www.graalvm.org/latest/reference-manual/native-image/) | Verified as toolchain-dependent rather than a Java language guarantee. |

## C — `references/languages/c.md`

| ID | Technical claim checked | Official evidence | Result |
|---|---|---|---|
| C-01 | C uses specified type compatibility and conversion rules; arbitrary integer/object-pointer and function-pointer/`void *` interchange is not generally permitted. | [WG14 C23 DIS draft N3096](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3096.pdf), clauses 6.3.2.3 and 6.5 | Verified; wording avoids claiming arbitrary conversions. |
| C-02 | C has no automatic ownership tracking or general array bounds checking; allocation is typically through library/platform facilities chosen by the program. | [WG14 C23 DIS draft N3096](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3096.pdf), clauses 6.5 and 7.22 | Verified. |
| C-03 | Signed overflow, invalid pointer operations and out-of-bounds access can be undefined behaviour; optimizers may exploit the absence of UB in conforming programs. | [WG14 C23 DIS draft N3096](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3096.pdf), clauses 6.5 and 6.5.6 | Verified. |
| C-04 | C11 and later define the memory model and atomics; the optional thread library is not guaranteed to be available in every implementation. | [WG14 C11 public draft N1570](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf), clauses 5.1.2.4, 7.17, 7.26 | Verified; platform APIs (such as pthreads) are kept distinct from the language. |
| C-05 | C23 is the current published C standard (ISO/IEC 9899:2024); C2y is still work in progress, with WG14 listing draft N3998. WG14’s N3220 is an early C2y draft, not the C23 text; N3096 is used here as the C23 DIS draft for clause-level examples. | [WG14 project status](https://www.open-std.org/jtc1/sc22/wg14/www/projects), [WG14 home](https://www.open-std.org/JTC1/SC22/WG14/) | Verified; current published standard distinguished from working draft. |
| C-06 | Hosted and freestanding implementation startup requirements differ; `_start` is not a C-language-mandated step. | [WG14 C23 DIS draft N3096](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3096.pdf), clauses 5.1.2.1–5.1.2.2 | Verified; poster/runtime wording corrected to avoid implying libc or an OS is always present. |

## C++ — `references/languages/cpp.md`

| ID | Technical claim checked | Official evidence | Result |
|---|---|---|---|
| CP-01 | C++ is statically typed; templates and specializations have distinct type identities and instantiate under standard rules. | [C++23 standard status](https://isocpp.org/std/the-Standard), [WG21 working papers](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/) | Verified. |
| CP-02 | RAII relies on object lifetime/destruction but does not automatically establish ownership for raw pointers; smart pointers/containers express ownership. | [C++ Core Guidelines — resource management](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines#S-resource), [C++ standard status](https://isocpp.org/std/the-Standard) | Verified as guideline-based engineering advice, not a normative mandate. |
| CP-03 | `std::jthread` and coroutines were introduced in C++20; concurrency uses the C++ memory model and standard library APIs. | [WG21 C++20 working draft N4861](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2020/n4861.pdf) | Verified. |
| CP-04 | C++23 (ISO/IEC 14882:2024) is the current published ISO C++ standard; C++26 has not yet been published as a final standard. | [ISO C++ standard status](https://isocpp.org/std/the-Standard), [WG21 editors’ report N5071 (2026-12-15)](https://www9.open-std.org/JTC1/SC22/WG21/docs/papers/2026/n5071.html) | Verified; C++26 DIS ballot history is labelled as ongoing standardization. |
| CP-05 | The C++ standard does not mandate a vendor-neutral ABI; binary compatibility depends on compiler, standard library, runtime and ABI settings. | [Itanium C++ ABI specification](https://itanium-cxx-abi.github.io/cxx-abi/abi.html), [Microsoft ABI compatibility](https://learn.microsoft.com/en-us/cpp/build/overview-of-arm-abi-conventions) | Verified; claim does not overstate inevitable incompatibility. |

## C# / .NET — `references/languages/csharp-dotnet.md`

| ID | Technical claim checked | Official evidence | Result |
|---|---|---|---|
| DN-01 | C# is statically and nominally typed; CLR generic instantiations preserve runtime type information, with distinct value/reference generic behaviour. | [C# type system](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/types/), [Generics in .NET](https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/types/generics) | Verified. |
| DN-02 | Value-type storage is contextual; a value can be inline in an object/array, held in a local/register/stack slot, or boxed. | [C# value types](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/value-types), [Boxing and unboxing](https://learn.microsoft.com/en-us/dotnet/csharp/programming-guide/types/boxing-and-unboxing) | Verified; no universal “structs live on stack” claim. |
| DN-03 | The .NET GC is generational; storage and lifetime should not be inferred solely from source-level value/reference type. | [.NET GC fundamentals](https://learn.microsoft.com/en-us/dotnet/standard/garbage-collection/fundamentals) | Verified. |
| DN-04 | .NET 11 introduces Runtime Async; the feature is documented as preview, .NET 11 runtime/base libraries are built with it enabled, and project settings can opt out or control behaviour. | [Runtime Async](https://learn.microsoft.com/en-us/dotnet/csharp/asynchronous-programming/runtime-async), [What's new in .NET 11](https://learn.microsoft.com/en-us/dotnet/core/whats-new) | Verified; snapshot now states the preview/default-library/target nuance, not that all projects universally use it. |
| DN-05 | Async I/O does not require a thread-pool thread to remain occupied for the full wait; blocking work can still starve the pool. | [Asynchronous programming scenarios](https://learn.microsoft.com/en-us/dotnet/csharp/asynchronous-programming/), [.NET threading performance](https://learn.microsoft.com/en-us/dotnet/core/diagnostics/debug-threadpool-starvation) | Verified with implementation/workload caveat. |
| DN-06 | .NET 11 is GA; C# 15 is default for `net11.0`; .NET 10 is LTS and .NET 11 is STS under current support policy. | [What's new in .NET 11](https://learn.microsoft.com/en-us/dotnet/core/whats-new), [C# language versioning](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/language-versioning), [.NET releases/support](https://learn.microsoft.com/en-us/dotnet/core/releases-and-support) | Verified on 2026-12-21. |

## Scope limits and follow-up

- The poster and snapshot statements listed above were individually mapped to primary evidence. The full guide's toolchain tables and command recipes are recommendations spanning third-party ecosystems; their flags have not all been executed against every current OS/tool release. The guides now explicitly tell readers to use their pinned tool's official manual.
- This review does not claim to compile every code example or run every command in seven languages. Such execution requires a recorded toolchain matrix (versions, OS, architecture and dependencies); it is a different status from a claim being supported by official documentation.
- The page structure check for all 60 languages remains separate from this factual review. Only these seven have this release-specific claim audit.


## Additional editorial claim corrections in long-form sections

These are separate, individually identified corrections made after reviewing the idiom, performance, and security guidance. They are not new normative language guarantees.

| ID | Reference | Claim corrected | Disposition / evidence |
|---|---|---|---|
| PY-07 | Python | `conftest.py` is not necessarily the one pytest file “always loaded first”; fixture discovery is scoped by test package/tree. | Wording corrected to describe fixture/hook discovery for the relevant test tree. [pytest conftest documentation](https://docs.pytest.org/en/stable/reference/fixtures.html#conftest-py-sharing-fixtures-across-multiple-files) |
| PY-08 | Python | `cursor.execute(..., params)` safety is not accurately explained as generic “driver escaping”. | Wording now requires the driver's documented placeholder style and separate parameter binding. [Python DB-API 2.0](https://peps.python.org/pep-0249/) |
| PY-09 | Python | Exception/control-flow overhead is not a portable fixed 10–50× multiplier; interpreter/string performance ratios vary by workload. | Fixed multiplier and universal latency percentages removed; profiling/benchmarking is required. |
| RS-07 | Rust | Iterator chains do not categorically compile to the same/better code or remove all bounds checks. | Performance guarantee removed; benchmark/inspect optimized code on the actual target. [Rust Reference](https://doc.rust-lang.org/stable/reference/), [Rust performance guide](https://nnethercote.github.io/perf-book/) |
| C-07 | C | `extern` declarations are not forbidden in `.c`; duplicate definitions are not always caused by missing `static` or header definitions. | Guidance corrected to explain internal linkage and multiple-definition cases. [WG14 C23 DIS draft N3096](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3096.pdf) |
| C-08 | C | `errno` is not something every library call can be assumed to set; POSIX short reads and `EINTR` require API-specific handling. | Wording corrected to check return status first, read `errno` only when documented, and loop for short transfers. [POSIX `read`](https://pubs.opengroup.org/onlinepubs/9799919799/functions/read.html), [POSIX `write`](https://pubs.opengroup.org/onlinepubs/9799919799/functions/write.html) |
| CPP-06 | C++ | Moved-from standard-library objects are valid but unspecified, not universally guaranteed empty. | Guidance corrected to avoid depending on unspecified contents. [C++ draft — library object states](https://eel.is/c++draft/lib.types.movedfrom) |
| CPP-07 | C++ | Deleting through a base pointer with a non-virtual destructor is the undefined-behaviour case; it is not true that a derived destructor “never runs” in all circumstances. | Defect row narrowed to polymorphic deletion. [C++ draft — virtual functions](https://eel.is/c++draft/class.virtual) |
| CS-07 | C#/.NET | `ConfigureAwait(false)` is not a mechanical rule for every await in all library/application code. | Wording now limits it to continuations that do not require the caller's context. [Microsoft Learn — TAP consumption](https://learn.microsoft.com/en-us/dotnet/standard/asynchronous-programming-patterns/consuming-the-task-based-asynchronous-pattern) |
| CS-08 | C#/.NET | Before C# 13 `ref struct` locals were restricted in async methods; in C# 13 they may be used when not accessed across `await`. | Wording corrected and language-version gated. [C# 13 changes](https://learn.microsoft.com/dotnet/csharp/whats-new/csharp-13) |
| CS-09 | C#/.NET | `MapControllers()` itself is not an authorization middleware call; policy/endpoint metadata and middleware order determine enforcement. | Wording corrected to distinguish endpoint mapping, endpoint execution and authentication/authorization order. [ASP.NET Core middleware](https://learn.microsoft.com/aspnet/core/fundamentals/middleware/?view=aspnetcore-11.0) |
| CS-10 | C#/.NET | Current XML reader defaults prohibit DTD processing; ordinary default settings should not be described as automatically XXE-vulnerable. | Wording corrected; explicitly unsafe DTD/resolver settings still require review. [XmlReaderSettings security](https://learn.microsoft.com/en-us/dotnet/fundamentals/runtime-libraries/system-xml-xmlreadersettings), [DtdProcessing](https://learn.microsoft.com/en-us/dotnet/api/system.xml.dtdprocessing?view=net-11.0) |

