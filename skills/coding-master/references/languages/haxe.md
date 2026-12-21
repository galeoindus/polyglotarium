# Haxe

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Hybrid OOP + functional; static, nominal classes, structural anonymous structures, abstracts, algebraic `enum`, compile-time macros |
| Runtime or VM | No VM of its own — targets JS, C++ (hxcpp), HashLink, JVM, C#, Python, PHP, Lua, Neko, and the `--interp` evaluator |
| Package and build tool | `haxelib` for packages (no lockfile); `.hxml` argument files driven by the `haxe` compiler |
| Test runner | `utest`; also `tink_unittest` and `buddy` |
| Linter | No official one; `haxe-checkstyle` (`haxelib run checkstyle -s src`) |
| Formatter | `haxe-formatter` (`haxelib run formatter -s src`), configured by `hxformat.json` |
| Debugger | vshaxe debugger on `--interp`/HashLink; gdb/lldb for C++; browser devtools for JS |
| Profiler | hxScout (HashLink), Chrome DevTools (JS), `perf`/Valgrind (C++), JFR (JVM) |

## Snapshot

Haxe is a statically typed language whose defining property is that it does not own a runtime: one source tree compiles to JavaScript, C++, HashLink bytecode, JVM bytecode, C#, Python, PHP, Lua and Neko, and the type system is adjusted per target to match what that target can actually represent. Types are nominal for classes and interfaces, structural for anonymous structures, and `abstract` types give zero-cost wrappers with operator overloading that erase to their underlying type. `enum` is a real algebraic type with pattern matching, `Null<T>` marks nullable values, and on static targets a plain `Int` genuinely cannot be `null`. Memory is the target's business — Boehm GC for hxcpp, its own GC for HashLink, the host GC elsewhere — and concurrency is too: `sys.thread` gives threads and mutexes on C++/HashLink/JVM/C#, while JavaScript is single-threaded with no shared state. The compiler is driven by `.hxml` argument files, packages come from `haxelib`, and the `--interp` evaluator runs code with no target build at all. It is used today for cross-platform games and tools (OpenFL, Lime, Heaps), for libraries shipped to several runtimes at once, and for writing a single client and server from shared types.

## Project structure

```
project/
├── build-js.hxml             # one hxml per target: -cp, -main, target output, -D defines
├── build-hl.hxml             # a second target is a second file, never one file with both
├── src/
│   ├── Main.hx               # class Main { static function main() }
│   ├── app/
│   │   ├── Model.hx          # package app; file path must mirror the package
│   │   └── View.hx           # `import app.Model;` from anywhere on the classpath
│   └── platform/
│       ├── JsOnly.hx         # guarded with #if js at the call site, not here
│       └── NativeOnly.hx
├── test/
│   └── TestMain.hx           # utest runner; compiled with -p test, never shipped
├── bin/                      # compiler output for every target (gitignored)
├── hxformat.json             # formatter configuration
├── checkstyle.json           # linter rules, if haxe-checkstyle is used
└── .vscode/settings.json     # haxeLanguageServer + formatter on save
```

Beginners most often break the package/file relationship: `package app;` must live at `src/app/*.hx`, and a mismatch produces `Type not found` rather than a path error. The second mistake is putting every target in one `.hxml` — the last target flag wins and the others are silently ignored, so the build "succeeds" while producing nothing for the target you meant. The third is adding `bin/` to the classpath, which makes the compiler pick up generated sources and stale output.

## Toolchain

```bash
# libraries (no lockfile: pin versions explicitly for reproducibility)
haxelib install utest
haxelib install formatter
haxelib install checkstyle
haxelib install hxcpp              # required for the C++ target
haxelib install utest 1.13.2       # pin an exact version

# build the JavaScript target
haxe -cp src -main Main -js bin/main.js

# build with debug info and stack traces
haxe -cp src -main Main -js bin/main.js -debug

# HashLink bytecode, then run it
haxe -cp src -main Main -hl bin/main.hl
hl bin/main.hl

# C++: generates and compiles through hxcpp
haxe -cp src -main Main -cpp bin/cpp
./bin/cpp/Main

# run on the built-in evaluator — no target, real stack traces
haxe -cp src -main Main --interp
haxe -cp src --run Main arg1 arg2

# everything from an hxml (this is how real builds are invoked)
haxe build-js.hxml
haxe build-js.hxml --times              # per-module compile timings

# type-check only, no output
haxe -cp src -main Main -js bin/main.js --no-output

# smaller output: dead code elimination
haxe -cp src -main Main -js bin/main.js -D analyzer-optimize --dce full

# see what a macro actually generated
haxe -cp src -main Main -js bin/main.js -D dump=pretty     # writes dump/

# tests: compile and run the utest runner on the evaluator
haxe -cp src -cp test -lib utest -main TestMain --interp

# format and lint
haxelib run formatter -s src
haxelib run formatter -s src --check
haxelib run checkstyle -s src
```

## Idioms that matter

- **One `.hxml` per target.** The compiler takes the last target flag it sees and ignores the others; a shared hxml with two targets produces one artefact and no warning.
- **`Null<T>` is a statement of intent, not a formality.** On C++, HashLink, JVM and C#, `Int` cannot be null and assigning one is a compile error, so the annotation is what makes the code portable.
- **`abstract` for units and invariants.** `abstract UserId(String) from String to String` costs nothing at run time and stops an id being passed where a name belongs.
- **`enum` plus `switch` for state machines.** Haxe's `enum` is algebraic with parameters, and pattern matching is the cheapest way to make impossible states unrepresentable — but exhaustiveness is not enforced, so keep a `default` that throws.
- **`#if` belongs at the call site.** Guard the platform-specific call, not the shared module, so the shared code stays one readable file and the target split is visible where it matters.
- **Declare every define in every hxml.** `-D use_ssl` in one build file and not another means the `#else` branch compiles silently; that is the classic "works locally, dead in CI" Haxe bug.
- **`Dynamic` and `untyped` are escape hatches with a bill.** They disable checking for the whole expression they touch, and the failure moves to a target you did not test.
- **`@:keep` anything reached by reflection.** With `--dce full`, classes only reachable through `Type.createInstance`, serialisation or a string name are removed, and the failure is a run-time "Class not found".
- **`inline` for small, hot, pure functions.** It crosses module boundaries and enables constant folding; used on large functions it bloats output and slows compilation on every target.
- **`Std.int` truncates toward zero, `/` returns `Float`.** Integer division needs `Std.int(a / b)` and negative operands need `Math.floor` — the two are not the same function.
- **Macros run at compile time and must be deterministic.** Reading the clock, the filesystem or the network inside a macro makes builds unreproducible and breaks cached CI.
- **Test on the target that ships.** `--interp` is a convenience, not a platform: it has no GC pauses, no JS event loop and no C++ integer width.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Null reaching a non-`Null` type | Works on JS/PHP/Python; `Null Object Reference` on C++/HashLink/JVM/C# | Annotate `Null<T>` wherever absence is possible and check before use |
| `Int` width assumed to be 64-bit | Values above 2^31 wrap on C++/JVM/C#/HashLink but not on JS | Use `Float` for large magnitudes, or `haxe.Int64` for exact 64-bit arithmetic |
| Negative integer division and modulo | `Std.int(-7 / 2)` is `-3`, `-7 % 2` is `-1`; both surprise anyone expecting floor semantics | `Math.floor(a / b)` and `((a % b) + b) % b` when the mathematical result is wanted |
| String indexing on non-ASCII text | Mojibake or wrong `length` on targets whose strings are bytes rather than UTF-16 | Do encoding work in `Bytes`/`haxe.io.Bytes` and convert once at the boundary |
| Missing `-D` in one hxml | Platform code compiles out; the feature is simply absent in that build | Declare defines in every hxml, and fail the build if a required define is missing |
| `--dce full` removing reflectively-used classes | `Class not found` or a `null` from `Type.createInstance` at run time | `@:keep` on the class, or `@:keepSub` on the hierarchy, or `--dce std` |
| `cast` where a checked conversion was needed | Compiles everywhere, throws on the target where the shape differs | `Std.isOfType` plus a match, or a typed `abstract` with a validating constructor |
| `untyped` or `__js__` around user data | No type checking at all, and a security hole on the JS target | Confine to a small wrapper with a typed signature; validate before crossing |
| Non-exhaustive `switch` on an `enum` | No compile error; the branch falls through and the value is `null` | Always add a `default` that throws, and add a test per variant |
| Macro reading the environment | Builds differ between machines; CI cache misses and unreproducible output | Pass values in through `-D`, or generate once and commit the result |
| Platform API used outside `#if` | Compiles on the target you tested, `Type not found` on the others | Guard with `#if`, or keep a per-target implementation behind one interface |
| `@:native` / extern signature mismatch | `Class not found` or a wrong-arity call at run time | Verify against the real host API; externs are unchecked by definition |
| Huge `inline` functions | Slow compiles, duplicated code per target, unreadable stack traces | Inline only small pure helpers; use `--no-inline` when debugging |
| `sys.thread` used in shared code | Compiles on C++/HL/JVM, unavailable or useless on JS | Isolate threading behind a `#if` module and provide a single-threaded path |
| Unpinned haxelib versions | Two machines resolve different library versions from the same source | Pin with `haxelib install name version`, or use a lockfile-based tool such as lix |
| `Std.random`/time-dependent logic in tests | Flaky suites that pass alone and fail together | Inject the seed or the clock; test pure functions |

## Debugging

Start on the evaluator: `--interp` runs the real code with a real stack trace and no target toolchain, which isolates logic bugs from target bugs in one step. Only once the logic is right does the target's own debugger become useful.

```bash
# logic debugging with real stack traces, no target build
haxe -cp src -main Main --interp
haxe -cp src -main Main --interp -debug          # keep debug info and positions
haxe -cp src --run Main                          # compile and run in one step

# record stack information in eval mode, and time each method
haxe -cp src -main Main --interp -D eval-stack
haxe -cp src -main Main --interp -D eval-stack -D eval-times

# see exactly what the macros produced
haxe -cp src -main Main -js bin/main.js -D dump=pretty     # output in dump/

# find out where compile time goes (macros usually)
haxe build-js.hxml --times

# JS: build with source maps and debug info, then use the browser debugger
haxe -cp src -main Main -js bin/main.js -debug -D source-map

# C++: debug symbols and a native debugger
haxe -cp src -main Main -cpp bin/cpp -debug
gdb ./bin/cpp/Main

# tests on the evaluator
haxe -cp src -cp test -lib utest -main TestMain --interp
```

What a stack trace tells you depends on the target, and that is the point. On `--interp` you get Haxe positions and method names, which is why it is the first stop. On C++ you get mangled hxcpp symbols unless the build had `-debug`, and the useful part is the Haxe position printed above the native frames. On JS the trace is the generated code unless source maps are on; with them, the frame points at your `.hx` line. A trace that stops in `Reflect`, `Type` or `haxe.Unserializer` means the failure is a name-based lookup, not a logic error.

Three tells:

1. **Works on JS, crashes on C++/HashLink with a null reference** — a `Null<T>` that was never declared, because only the dynamic targets let null flow silently.
2. **A feature is missing at run time but the code is present in the repo** — a `-D` define is absent from that hxml, so the `#if` branch was never compiled.
3. **`Class not found` or a null from a reflection call, only in release builds** — `--dce full` removed a class that is only reachable by name; add `@:keep`.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Type not found : Foo` | The module is not on any `-cp`, or the package declaration does not match the directory | Check `-cp` and that `package a.b;` lives at `a/b/Foo.hx` |
| `Unknown identifier : x` | The name is not in scope, or the import is missing | Import the type, or qualify it with its package |
| `A main class is required for compilation` | No `-main`, or the class has no `static function main` | Pass `-main Main` and confirm the entry point exists |
| `Invalid number of type parameters for X` | A generic type is used with the wrong arity | Match the declaration (`Array<T>`, not `Array`) |
| `{ y : Int } should be { x : Int }` | A structural type mismatch: the anonymous structure lacks a required field | Add the field, or make it optional with `?field` |
| `Error: Could not find haxelib "utest", does it need to be installed?` | The library is not installed locally, or the version pinned in `-L` is absent | `haxelib install utest`, then add `-lib utest` to the hxml |
| `Null Object Reference` (run time) | A nullable value was dereferenced on a static target | Trace the field access; declare `Null<T>` and guard it |
| `Class not found : X` (run time) | DCE removed a reflectively-reached class, or an extern does not exist on this target | `@:keep` the class, or fix the extern |
| `Not implemented for this platform` | A `sys.*` API has no implementation on the current target | Guard with `#if`, or use a target-appropriate API |
| `Invalid array access` (run time) | Index arithmetic that differs per target, or a negative index | Bounds-check at the edge; index semantics are not portable |
| `Uncaught exception - ...` on `--interp` | An exception escaped `main`; eval prints the thrown value, not a typed error | Catch at the boundary and print `haxe.CallStack.exceptionStack()` |
| `Stack overflow` on `--interp` | Genuine deep recursion; eval has a bounded call stack | Convert to a loop or an accumulator; `-D eval-call-stack-depth` only hides it |
| `error: use of undeclared identifier` from g++/clang | hxcpp generated code that does not match the native headers (usually an extern) | Fix the extern signature; clear `bin/` and rebuild through `haxelib run hxcpp` |

## Performance

Cost is entirely target-dependent, so the first question is which target you are optimising. On C++/HashLink it is allocation and GC pressure plus virtual dispatch; on JS it is megamorphic call sites, closure allocation and payload size; on the JVM it is boxing of `Null<Int>` and megamorphic interfaces. Measure on the shipping target with that target's profiler — hxScout for HashLink, DevTools for JS, `perf` for C++ — and measure the release build, because `--dce` and `analyzer-optimize` change what exists at all.

Wins, in order:

1. Turn on `-D analyzer-optimize` and `--dce full` for release. This is free and changes both code size and dispatch.
2. Remove `Dynamic` and `Reflect` from hot paths. Every call through them is a hash lookup and a lost inlining opportunity.
3. Replace string concatenation in loops with `StringBuf`, and build byte payloads in `haxe.io.Bytes` instead of strings.
4. Avoid allocating anonymous structures inside loops; reuse a mutable object or hoist the allocation.
5. Use `inline` on small hot helpers, and typed arrays (`haxe.ds.Vector`, `Array<T>` with a monomorphic element type) rather than `Array<Dynamic>`.
6. On C++, reduce GC pressure with `-D HXCPP_GC_MOVING`-style tuning only after profiling, and prefer value-like `abstract` types over class allocation.
7. On JS, keep the call sites monomorphic and split large classes so the engine can keep shapes stable.

The common waste of time: hand-tuning output size with extra `-D` flags when the artefact is gzipped and the payload is dominated by assets. The second is micro-optimising before `--dce` and `analyzer-optimize`, because the code you are tuning may not survive to the release build.

## Security

- **`untyped __js__("eval(...)")` on user data.** Haxe's type system stops at the escape hatch, so any string that reaches `eval`, `Function` or `innerHTML` is code or script execution. Confine such code to a wrapper that validates input and never interpolates data into source.
- **`haxe.Unserializer` on untrusted input.** It reconstructs arbitrary classes by name and is a deserialisation gadget: use `haxe.Json.parse` with explicit field validation instead, and never unserialise request bodies.
- **`Type.createInstance` with a client-supplied class name.** Any class on the classpath becomes reachable. Map request values to a fixed allowlist of constructors.
- **Hardcoded secrets in client-side builds.** A JS or HashLink artefact is readable; an API key compiled in is published. Keep secrets server-side and inject only public configuration.
- **HTML built by string concatenation on the JS target.** Haxe has no auto-escaping: `element.innerHTML = "<b>" + name + "</b>"` is XSS. Use DOM APIs with `textContent`, or an escaping template layer.
- **Path traversal in CLI tools.** `sys.io.File.getContent(Sys.args()[0])` with a relative path lets `../../` escape the intended directory. Resolve with `haxe.io.Path` and check the prefix.
- **Reflective field access bypassing `private`.** `Reflect.field`/`setField` ignore access modifiers, so an object's invariants can be rewritten from outside. Keep security-relevant state in an `abstract` that exposes no reflective path.
- **Threading without synchronisation on C++/HashLink.** `sys.thread` gives real threads; shared mutable state needs a `Mutex` or `Lock`. A data race is silent until it is a corruption bug.

## Review checklist

1. Every value that can be absent is `Null<T>`, and every dereference is guarded.
2. Integer arithmetic is safe for the narrowest target: no assumption of 64-bit `Int`, no negative division without `Math.floor`.
3. Every `switch` on an `enum` has a throwing `default`.
4. No new `Dynamic`, `untyped`, `cast` or `Reflect` without a comment explaining why the type system cannot express it.
5. Every platform-specific call sits inside `#if`, and the module still compiles for the other targets.
6. Any class reached by reflection, serialisation or a string name has `@:keep`.
7. New `-D` defines are added to every `.hxml`, and the code has a `#error` or default when the define is missing.
8. The change builds for the target that ships, not only on `--interp`.
9. haxelib additions are version-pinned in the hxml or the build script.
10. No secret, token or endpoint that should be server-side is compiled into a client artefact.
11. String handling at I/O boundaries goes through `Bytes` with an explicit encoding.
12. Tests run in CI on at least one static target and one dynamic target.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://haxe.org/documentation/](https://haxe.org/documentation/)
