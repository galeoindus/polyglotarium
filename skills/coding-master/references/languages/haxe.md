# Haxe

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Hybrid OOP plus functional; static, nominal classes, structural anonymous structures, zero-cost `abstract` types, algebraic `enum` with pattern matching, compile-time macros |
| Runtime or VM | No VM of its own — it targets JavaScript, C++ (hxcpp), HashLink, JVM, Python, PHP, Lua and Neko, plus the `--interp` evaluator; the C# and Java-source targets are removed in Haxe 5 |
| Package and build tool | `haxelib` for packages (no lockfile in the compiler) and `.hxml` argument files driven by the `haxe` compiler; `lix` if you want pinned resolution |
| Test runner | `utest`; also `tink_unittest` and `buddy` |
| Linter | No official one; `haxe-checkstyle` (`haxelib run checkstyle -s src`) |
| Formatter | `haxe-formatter` (`haxelib run formatter -s src`), configured by `hxformat.json` |
| Debugger | vshaxe debugger on `--interp` and HashLink; gdb/lldb for C++; browser devtools for JS; JDWP for the JVM target |
| Profiler | hxScout (HashLink), Chrome DevTools (JS), `perf`/Valgrind (C++), JFR (JVM) |
| Release cadence | Minor releases roughly yearly with long patch tails; 4.3.0 shipped 2023-04-06, 4.3.7 (2025-05-09) is the last 4.x release, and Haxe 5 was in preview (5.0.0-preview.1, 2025-07-04) — check the current release |
| Where it is used | Cross-platform games and tools (OpenFL, Lime, Heaps, Armory), libraries shipped to several runtimes at once, single client-and-server codebases sharing types, Haxe-authored developer tooling |
| Concurrency model | `sys.thread` (threads, mutexes, locks) on C++/HashLink/JVM; JavaScript is single-threaded with no shared state, so threading lives behind `#if` |
| Versions worth pinning | `haxe` 4.3.7, `haxelib` 4.1.1 (bundled with 4.3.7), plus an explicit version on every `haxelib install` |

## Snapshot

Haxe is a statically typed language whose defining property is that it does not own a runtime: one source tree compiles to JavaScript, C++, HashLink bytecode, JVM bytecode, Python, PHP, Lua and Neko, and the type system is adjusted per target to match what that target can actually represent. Types are nominal for classes and interfaces, structural for anonymous structures, and `abstract` types give zero-cost wrappers with operator overloading that erase to their underlying type. `enum` is a real algebraic type with pattern matching, `Null<T>` marks nullable values, and on static targets a plain `Int` genuinely cannot be `null`.

Memory is the target's business — Boehm GC for hxcpp, its own GC for HashLink, the host GC elsewhere — and concurrency is too. The compiler is driven by `.hxml` argument files, packages come from `haxelib`, and the `--interp` evaluator runs code with no target build at all.

The two facts that shape every design decision: the compiler is a *transpiler with a type checker*, so a construct either has a faithful representation on the target or the compiler refuses it (structural typing on C++ becomes generated virtual calls; `Reflect` on C++ needs DCE to keep the class); and the *targets differ in ways the type system does not model*, most importantly `Int` width, null, string encoding and threading. Code that compiles everywhere is not code that behaves the same everywhere, which is why this file keeps returning to `Null<T>`, `#if` placement and testing on the shipping target.

## Language tour

A small, complete program that exercises the three features people use Haxe for — algebraic enums, pattern matching, and zero-cost abstracts:

```haxe
// src/app/Geometry.hx
package app;

enum Shape {
    Circle(radius:Float);
    Rect(w:Float, h:Float);
    Triangle(a:Float, b:Float, c:Float);
}

class Geometry {
    public static function area(s:Shape):Float {
        return switch s {
            case Circle(r): Math.PI * r * r;
            case Rect(w, h): w * h;
            case Triangle(a, b, c):
                var p = (a + b + c) / 2;
                Math.sqrt(p * (p - a) * (p - b) * (p - c));
            default: throw 'unhandled shape: $s';
        };
    }
}
```

```haxe
// src/app/Money.hx
package app;

abstract Money(Float) from Float to Float {
    public inline function new(v:Float) this = v;

    @:op(A + B) public static inline function add(a:Money, b:Money):Money
        return new Money((a : Float) + (b : Float));

    @:op(A * B) public static inline function scale(a:Money, k:Float):Money
        return new Money((a : Float) * k);

    public inline function rounded():Money
        return new Money(Math.round((this : Float) * 100) / 100);

    public inline function toString():String
        return '$' + (this : Float);
}
```

```haxe
// src/Main.hx
package;

import app.Geometry;
import app.Money;
import app.Shape;

class Main {
    static function main() {
        var shapes:Array<Shape> = [Circle(1), Rect(2, 3), Triangle(3, 4, 5)];
        var total:Money = 0;
        for (s in shapes) {
            total += Geometry.area(s);
        }
        trace(total.rounded().toString());
    }
}
```

`abstract Money(Float)` is a `Float` at runtime with an `add` that the compiler inlines at every `+` site, so the arithmetic costs exactly what `Float` arithmetic costs. `from Float to Float` makes it accept a bare number where a `Money` is expected, which is what lets `var total:Money = 0` and `total += area` type-check. `enum` with parameters is the algebraic type, and `switch` on it is the pattern match; `default` is there because Haxe does not check exhaustiveness.

The rest of the surface you meet daily:

- **`Null<T>`** is the nullable wrapper. On C++, HashLink, JVM and C#, `Int` cannot be null and assigning `null` is a compile error; on JS, PHP, Python and Lua everything can be null at runtime. Declaring `Null<T>` is what makes the two agree.
- **Anonymous structures** are structural: `{ var name:String; var age:Int; }` matches any object with those fields, and `typedef` gives it a name. A function accepting `{ name:String }` accepts anything with a `name`, which is either excellent or unmaintainable depending on whether you also name the type.
- **`final`** fields are assignable once, in the constructor, and are how you get immutability the compiler enforces. `static final` is the constant form.
- **`inline`** crosses module boundaries and enables constant folding; on a large function it bloats every target's output and slows compilation.
- **`Dynamic`** is the top type with no checking at all; `untyped` turns the checker off for the expression it touches. Both are escape hatches with a bill paid on the target you did not test.
- **`switch` as an expression** returns a value, which is why `area` has no `return` inside its branches.
- **`#if`/`#else`/`#elseif`** are compile-time conditionals on defines (`-D`), target names (`js`, `cpp`, `hl`, `jvm`, `python`, `php`, `lua`, `neko`, `eval`) or compiler version (`#if (haxe_ver >= 4.3)`).

## Targets, and what each one actually is

Choosing a target is a build-and-runtime decision, not a syntax decision, and the differences are concrete:

- **JavaScript (`-js out.js`)** — one output file, no module system unless you add one (`@:jsRequire`, `-D js-es=6` for ES2015 output, `-D js-classic` for old-style). Strings are UTF-16, `Int` is a double, arrays are real arrays, and there is no threading. This is the fastest target to iterate on after `--interp`.
- **C++ (`-cpp bin/cpp`)** — generates C++ and compiles it through hxcpp (`haxelib install hxcpp`). Needs a native toolchain, takes minutes on a real project, and produces the fastest binaries: Boehm GC, real threads, 32-bit `Int`. `cppia` compiles Haxe to a scriptable form the C++ runtime loads, which is how several games ship mod support.
- **HashLink (`-hl out.hl`)** — bytecode for the `hl` VM: fast startup, JIT on x86-64, its own GC, real threads, and hxScout for profiling. This is the target the Haxe Foundation treats as the reference runtime and the one to pick for desktop tooling and games that want C++-like behaviour without the compile time.
- **JVM (`-jvm out`)** — real JVM bytecode, so you get the JVM's GC, threads and JFR profiling, and can call Java libraries through externs. Useful when the surrounding system is Java.
- **Python (`-python out.py`), PHP (`-php bin/php`), Lua (`-lua out.lua`), Neko (`-neko out.n`)** — source-transpiled targets: convenient for server-side glue, readable output, slow in hot loops.
- **`--interp` / `--run`** — the compiler's own evaluator. No target build, real Haxe stack traces, real positions, and a bounded call stack. It is the first stop for logic bugs and never the proof that a target works.
- **C# (`-cs`) and Java source (`-java`)** — supported in Haxe 4.x and **removed in Haxe 5**; 4.3.7 is the last release that can emit them. If a project depends on them, that is a reason to stay on 4.3 and say so in the README.

`--dce` and `-D analyzer-optimize` change what exists: `--dce full` removes everything unreachable from the entry point, which is why reflection-driven code needs `@:keep`.

## Null safety, in depth

`Null<T>` is the only nullable type in Haxe, and it means different things on different targets — which is why null bugs sit at the top of this file's defect table.

On a static target (`cpp`, `hl`, `jvm`, `neko`), `Int` is a machine integer and cannot be `null`; `Null<Int>` is a *different type*, represented as a boxed value. Three consequences follow:

- Assigning `null` to a plain `Int` is a compile error rather than a runtime surprise. That is the check you want, and it is the reason to annotate.
- `Null<Int>` costs an allocation and an indirection. In a hot loop, a `Null<Int>` field is a boxed object per value; a sentinel (`-1`) or a sibling `hasValue:Bool` is cheaper.
- `x == null` on a `Null<Int>` is a real comparison. On JS it is `x === null`, and `undefined` is a different thing again.

On a dynamic target (`js`, `php`, `python`, `lua`) every type is nullable at runtime and `Null<T>` is documentation. `null` and `undefined` are distinct on JS; Haxe's `==` maps to loose `==` in the output, so `x == null` is true for `undefined` too — but a value that came out of `JSON.parse` may be `undefined` where your Haxe code expects `null`, and a `switch` over it will not match any case.

The compiler can check this for you, per module:

```haxe
@:nullSafety(Strict)
class Cart {
    var items:Array<Item> = [];
    var coupon:Null<Coupon> = null;

    public function discount():Float {
        // compile error: Null safety: Cannot access field of a nullable value
        // return coupon.percent;

        var c = coupon;                 // a local, so the check narrows once
        if (c == null) return 0.0;
        return c.percent;
    }
}
```

`@:nullSafety(Strict)` also flags a `Null<T>` passed where `T` is expected, a nullable array indexed without a guard, and a field read after a `catch` that could have left it null. `@:nullSafety(Loose)` checks assignments and calls only. The global switch is `-D nullSafety`; the per-module metadata is the version that survives review, because it documents which modules are actually checked.

What null safety does not cover: externs, `Dynamic`, `untyped`, reflection (`Reflect.field` returns `Dynamic`), and anything crossing an FFI boundary. That is not a gap in the checker, it is the boundary — validate there and hand a typed value inward.

The four patterns that keep null out of the core of a program:

| Situation | Wrong | Right |
|---|---|---|
| Optional field in a typedef | `var port:Int;` | `var ?port:Int;` — absent, not null |
| Lookup that may miss | `map.get(k)` used directly | `if (map.exists(k)) use(map.get(k))` |
| Parse that may fail | `try Json.parse(s) catch (e:Dynamic) null` | a two-case enum, or a validated typedef |
| Array element that may not exist | `arr[i]` with an unchecked index | a length check, then a non-null local |

`haxe.ds.Option<T>` exists in the standard library (`Some(v)` / `None`) and is rarely used; most codebases either guard `Null<T>` at the boundary or define their own two-case enum. Both are fine. What is not fine is a `Null<T>` that reaches a hundred call sites with no single place deciding what absence means.

## Project structure

```text
project/
├── build-js.hxml             # one hxml per target: -cp, -main, target output, -D defines
├── build-hl.hxml             # a second target is a second file, never one file with both
├── src/
│   ├── Main.hx               # class Main { static function main() }
│   ├── app/
│   │   ├── Geometry.hx       # package app; file path must mirror the package
│   │   └── Money.hx          # `import app.Money;` from anywhere on the classpath
│   └── platform/
│       ├── JsOnly.hx         # guarded with #if js at the call site, not here
│       └── NativeOnly.hx
├── test/
│   └── TestMain.hx           # utest runner; compiled with -cp test, never shipped
├── bin/                      # compiler output for every target (gitignored)
├── hxformat.json             # formatter configuration
├── checkstyle.json           # linter rules, if haxe-checkstyle is used
└── .vscode/settings.json     # haxeLanguageServer + formatter on save
```

Beginners most often break the package/file relationship: `package app;` must live at `src/app/*.hx`, and a mismatch produces `Type not found` rather than a path error. The second mistake is putting every target in one `.hxml` — the last target flag wins and the others are silently ignored, so the build "succeeds" while producing nothing for the target you meant. The third is adding `bin/` to the classpath, so the compiler picks up generated sources and stale output.

## Toolchain

```bash
# libraries (no lockfile: pin versions explicitly for reproducibility)
haxelib install utest
haxelib install formatter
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

An `.hxml` is one argument per line with `#` comments, which is why it survives code review better than a shell script:

```hxml
# build-hl.hxml
-cp src
-main Main
-hl bin/main.hl
-D analyzer-optimize
--dce full
-debug
```

The compiler server (`haxe --wait 6000`) keeps typed modules in memory between builds; vshaxe starts it for you, and it is the difference between a two-second and a twenty-second edit loop on a medium project. `--times` tells you which module is costing the seconds, and it is usually a macro.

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
- **Prefer `final` and typed `Array<T>` over `Dynamic` collections.** `Array<Dynamic>` is a different, slower code path on every backend, and it defeats the one check the language gives you for free.

## Common tasks, with code

**Reading a JSON config, with the parse failure handled rather than thrown:**

```haxe
import haxe.Json;

typedef Config = {
    var name:String;
    var ?port:Int;         // optional field: may be absent, not just null
}

class Loader {
    public static function load(path:String):Config {
        var raw = sys.io.File.getContent(path);
        var parsed:Null<Config> = try Json.parse(raw) catch (e:Dynamic) null;
        if (parsed == null) throw 'invalid config: $path';
        if (parsed.name == null || parsed.name == "") throw 'config.name is required';
        return parsed;
    }
}
```

`try ... catch` is an expression, so the whole parse-and-validate fits in one binding; `?port` is how a structure says "this key may be missing" instead of leaving the reader to guess.

**A platform-split implementation** — one interface, one `#if` per target, and the shared code never learns which one it got:

```haxe
// src/platform/Clock.hx
package platform;

class Clock {
    public static function nowMillis():Float {
        #if js
        return js.lib.Date.now();
        #elseif (cpp || hl || jvm || neko)
        return Sys.time() * 1000.0;
        #elseif python
        return python.lib.Time.time() * 1000.0;
        #else
        #error "Clock has no implementation for this target"
        #end
    }
}
```

`#error` is the important line: a missing target becomes a compile failure with your message instead of a runtime `Not implemented for this platform`.

**A build macro that fails the build on a missing define** is the cheapest way to enforce a deployment invariant:

```haxe
// src/macros/BuildInfo.hx
package macros;

import haxe.macro.Context;
import haxe.macro.Expr;

class BuildInfo {
    public static macro function version():Expr {
        var v = Context.definedValue("build_version");
        if (v == null) {
            Context.error("-D build_version=<semver> is required", Context.currentPos());
        }
        return macro $v{v};
    }
}
```

```haxe
// src/Main.hx
class Main {
    static function main() {
        trace('build ' + macros.BuildInfo.version());
    }
}
```

```bash
haxe -cp src -main Main --interp                       # compile error: define is required
haxe -cp src -main Main --interp -D build_version=1.4.0 # prints build 1.4.0
```

## Macros and compile-time code

A macro is a function marked `macro` that runs inside the compiler and returns an `Expr` — a typed syntax tree that is spliced into the call site. Everything else follows from that: macros can read defines, list the filesystem, generate classes, and add fields to types that already exist.

The three forms you will actually meet:

- **Expression macros** (`public static macro function f():Expr`) replace a call with generated code. `$v{x}` reifies a value, `macro someExpr` reifies a syntax tree, and `Context.error`/`Context.warning` report against a position.
- **Build macros** (`@:build(macros.Registry.build())` on a class) receive the class's fields and return the field list to keep, which is how serialisers, dependency injection containers and route tables are generated without runtime reflection.
- **Global macros** (`--macro addGlobalMetadata('app', '@:keep')`, `--macro include('app')`) run once per compilation and are the standard way to protect a package from `--dce full`.

Rules that keep macro-heavy code maintainable: keep macros in their own module so the compiler resolves them before typing the code that calls them; never read the clock, environment or network inside a macro unless the value is also a declared define; use `-D dump=pretty` and read `dump/` when the generated code does not type-check, since the error points at code you never wrote; and put `#if macro` around code only the macro side needs. The cost is compile time: a build macro that walks every type in the project is the usual reason `--times` shows a thirty-second build.

## Testing and CI

`utest` is the default: extend `utest.Test`, write `function testX()`, assert with `utest.Assert`.

```haxe
// test/GeometryTest.hx
package;

import utest.Assert;
import utest.Test;
import app.Geometry;
import app.Shape;

class GeometryTest extends Test {
    function testCircle() {
        Assert.floatEquals(Math.PI, Geometry.area(Circle(1)), 1e-9);
    }

    function testRect() {
        Assert.floatEquals(6.0, Geometry.area(Rect(2, 3)), 1e-9);
    }

    function testTriangleIsHeronian() {
        Assert.floatEquals(6.0, Geometry.area(Triangle(3, 4, 5)), 1e-9);
    }

    function testUnknownShapeThrows() {
        Assert.raises(() -> Geometry.area(null));
    }
}
```

```haxe
// test/TestMain.hx
import utest.Runner;
import utest.ui.Report;

class TestMain {
    static function main() {
        var runner = new Runner();
        runner.addCase(new GeometryTest());
        Report.create(runner);
        runner.run();
    }
}
```

```bash
# logic only, fast, real traces
haxe -cp src -cp test -lib utest -main TestMain --interp

# the same suite on the targets that ship
haxe -cp src -cp test -lib utest -main TestMain -js bin/test.js && node bin/test.js
haxe -cp src -cp test -lib utest -main TestMain -hl bin/test.hl && hl bin/test.hl
```

CI should run at least one static target and one dynamic target, because that pair is what catches the null, integer-width and string-encoding differences the type checker cannot see. Pin the compiler version in CI explicitly (`haxe 4.3.7`, not "latest"), pin every `haxelib install` with a version, and cache `~/.haxelib` keyed on the pinned list — an unpinned haxelib set is the most common cause of a build that passes locally and fails on a fresh machine.

## Shipping: builds, assets and release artefacts

A release build is a different compilation from a development one, and not only in flags: `--dce full` and `-D analyzer-optimize` change which code exists at all, so a bug that appears only in release is almost always a bug about reachability.

```hxml
# release-js.hxml
-cp src
-main Main
-js bin/release/main.js
-D analyzer-optimize
--dce full
-D js-es=6
-D no-traces
--macro keep('app.model')          # the save system loads these by name
```

The flags, and what each one costs:

| Flag | Effect | Risk |
|---|---|---|
| `-D analyzer-optimize` | constant folding, inlining, dead-branch removal across modules | none worth worrying about |
| `--dce full` | drops everything unreachable from `-main` | reflection, serialisation, string-named classes |
| `-D no-traces` | compiles `trace` calls to nothing | losing your only log in a field build |
| `-D source-map` | emits `.map` beside the JS | ships your sources; staging only |
| `-debug` | keeps positions and null checks | slower, larger |
| `-D js-es=6` | ES2015 output (classes, `let`) | old browsers; check your target matrix |
| `--no-output` | type-check without emitting | — |

Per target, packaging is a different problem:

- **HashLink.** The `.hl` file needs the `hl` runtime on the machine, or shipped beside it. Native libraries bound with `@:hlNative` need their `.hdll` in the same directory as the bytecode, and a missing one fails at startup with a load error, not a compile error. `hl bin/main.hl` is the smoke test.
- **C++.** `bin/cpp` is a directory, not a binary: the executable plus `lib/` shared objects, plus any asset directory your code reads relative to the cwd. `haxe ... -cpp bin/cpp --no-compilation` generates C++ without invoking hxcpp, which is how you separate "did the Haxe compile" from "did the native toolchain break".
- **JavaScript.** Haxe emits one file with no module system of its own. Bundle and minify afterwards (`esbuild bin/release/main.js --bundle --minify --outfile=dist/app.js`), and if the file is loaded by a page rather than a bundler, mark the entry with `@:expose('App')` so the globals are predictable.
- **JVM.** `-jvm bin/jvm` emits a directory of `.class` files; `jar cf app.jar -C bin/jvm .` plus a `Main-Class` manifest is the whole packaging story. Watch the class-file version: building against a newer JDK than the server runs shows up as `UnsupportedClassVersionError` at startup, before any of your code executes.
- **OpenFL / Lime.** `lime build project.xml -release` drives the per-platform packaging (Android APK, iOS app, Windows exe, HTML5 bundle) and `lime setup <platform>` installs the SDKs. The Haxe-level flags above still apply through `project.xml`'s `<haxeflags>`.

Assets are a build decision too. `--resource assets/config.json@config` embeds a file so `haxe.Resource.getString("config")` returns it; `@:bitmap("assets/icon.png")` and `@:file` inline data at compile time, which means changing an asset requires a recompile and large assets belong on disk with a runtime loader. Embedding a 4 MB font into a JS bundle to save one request is a trade you should make deliberately.

Version stamping belongs in one macro, not in five files:

```haxe
// src/macros/Build.hx
package macros;

import haxe.macro.Context;
import haxe.macro.Expr;

class Build {
    public static macro function stamp():Expr {
        var v = Context.definedValue("build_version");
        if (v == null) Context.error("-D build_version is required for release builds", Context.currentPos());
        return macro $v{v};
    }
}
```

A release checklist that catches the failures people actually ship:

1. `haxe release-<target>.hxml` from a clean `bin/`, not from a tree with stale output.
2. The artefact runs with no `-D source-map` and with `--dce full` — the exact combination you ship.
3. Every class reached by name has `@:keep`, verified by grepping the release output for one of them.
4. `-D build_version` (and a git sha, if you stamp one) is present in the artefact and visible in a startup log line.
5. Secrets are absent: `rg -i 'api[_-]?key|secret|token' bin/release/` returning nothing is the check, not a policy document.
6. The build is reproducible: same hxml, same compiler version, same haxelib versions, same bytes out.

## Ecosystem and libraries

- **`utest`** — the standard test framework; `Assert.floatEquals`, `Assert.raises`, `Assert.same`, and a browser-friendly report UI.
- **`hxcpp`** — the C++ backend; a haxelib, not part of the compiler, and required before `-cpp` will do anything.
- **`OpenFL` and `Lime`** — Flash-API-compatible cross-platform application and game framework on top of hxcpp and HashLink; the largest Haxe user base is here.
- **`Heaps`** — a GPU-oriented game engine and toolkit targeting HashLink, JS and C++.
- **`haxe-formatter` and `haxe-checkstyle`** — the formatter and the closest thing to a linter; both are haxelibs run through `haxelib run`.
- **`tink_*`** — a family of libraries (futures, JSON, core types, URL routing) by Juraj Kirchheim that a lot of production Haxe depends on.
- **`haxe.Json`, `haxe.io.Bytes`, `haxe.ds`** — the standard library's data layer; `haxe.ds.Vector` is the typed array to prefer over `Array<Dynamic>` in hot code.
- **`lix`** — a package manager adding per-project pinning and a lockfile on top of haxelib.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Null reaching a non-`Null` type | Works on JS/PHP/Python; `Null Object Reference` on C++/HashLink/JVM | Annotate `Null<T>` wherever absence is possible and check before use |
| `Int` width assumed to be 64-bit | Values above 2^31 wrap on C++/JVM/HashLink but not on JS | Use `Float` for large magnitudes, or `haxe.Int64` for exact 64-bit arithmetic |
| Negative integer division and modulo | `Std.int(-7 / 2)` is `-3`, `-7 % 2` is `-1`; both surprise anyone expecting floor semantics | `Math.floor(a / b)` and `((a % b) + b) % b` when the mathematical result is wanted |
| String indexing on non-ASCII text | Mojibake or wrong `length` on targets whose strings are bytes rather than UTF-16 | Do encoding work in `Bytes`/`haxe.io.Bytes` and convert once at the boundary |
| Missing `-D` in one hxml | Platform code compiles out; the feature is simply absent in that build | Declare defines in every hxml, and fail the build with `#error` if a required define is missing |
| `cast` where a checked conversion was needed | Compiles everywhere, throws on the target where the shape differs | `Std.isOfType` plus a match, or a typed `abstract` with a validating constructor |
| `untyped` or `js.Syntax.code` around user data | No type checking at all, and a security hole on the JS target | Confine to a small wrapper with a typed signature; validate before crossing |
| Non-exhaustive `switch` on an `enum` | No compile error; the branch falls through and the value is `null` | Always add a `default` that throws, and add a test per variant |
| Macro reading the environment | Builds differ between machines; CI cache misses and unreproducible output | Pass values in through `-D`, or generate once and commit the result |
| Platform API used outside `#if` | Compiles on the target you tested, `Type not found` on the others | Guard with `#if`, or keep a per-target implementation behind one interface |
| `sys.thread` used in shared code | Compiles on C++/HL/JVM, unavailable or useless on JS | Isolate threading behind a `#if` module and provide a single-threaded path |
| Unpinned haxelib versions | Two machines resolve different library versions from the same source | Pin with `haxelib install name version`, or use `lix` |

## Debugging

Start on the evaluator: `--interp` runs the real code with a real stack trace and no target toolchain, which isolates logic bugs from target bugs in one step. Only once the logic is right does the target's own debugger become useful.

```bash
# logic debugging with real stack traces, no target build
haxe -cp src -main Main --interp

# record stack information in eval mode, and time each method
haxe -cp src -main Main --interp -D eval-stack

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

A worked session on the hardest target, because the workflow is the one people get wrong. Symptom: the HashLink build works, the C++ build crashes with `Null Object Reference` after roughly a minute of play.

```text
$ haxe -cp src -main Main -cpp bin/cpp -debug
$ gdb ./bin/cpp/Main
(gdb) run
Program received signal SIGSEGV, Segmentation fault.
0x00000000004a1f3c in hx::NullReference(char const*, int) ()
```

A C++ trace without `-debug` is mangled hxcpp symbols and nothing else, so the first step is the `-debug` rebuild above. With it, hxcpp prints the Haxe position *above* the native frames:

```text
Main.hx:118: characters 8-34 : Null Object Reference
```

That line is the whole value of `-debug`, and it is worth building the debug variant in CI once per branch so a crash report from QA contains it. Now the Haxe-level cause: line 118 dereferences a field of an object that came out of a cache lookup.

```haxe
var cfg = cache.get(key);        // Null<Config> on cpp, silently Config on js
if (cfg.retries > 0) { ... }     // line 118: cfg was never in the cache
```

The JS build never crashed because `undefined.retries` is `undefined` and `undefined > 0` is `false` — the branch simply never ran, so a missing cache entry looked like "no retries configured". The fix is the null-safety annotation plus the guard:

```haxe
@:nullSafety(Strict)
function retries(key:String):Int {
    var cfg = cache.get(key);
    if (cfg == null) return defaultRetries;
    return cfg.retries;
}
```

with `cache` typed as returning `Null<Config>`, which is what makes the compiler demand the guard in the first place.

Three more techniques that pay for themselves:

- **Bisect with `--interp`.** If the crash reproduces on the evaluator, it is a logic bug and no native debugger is needed; if it does not, it is target-specific and you can go straight to the `#if` branches.
- **Dump the generated code** with `-D dump=pretty` and read `dump/cpp/src/Main.cpp` around the failing function when the Haxe source looks correct. hxcpp's output makes the boxing explicit, and a `Null<Int>` that should have been an `Int` is visible there as a `Dynamic`.
- **Check the DCE list first for anything that fails only in release.** `Class not found`, a `null` from `Type.createInstance`, or a serialiser that silently drops a field all point at `--dce full` removing a class reached by name; `--macro keep('pkg')` is the fix and the hxml is where it belongs.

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
| `Uncaught exception - ...` on `--interp` | An exception escaped `main`; eval prints the thrown value, not a typed error | Catch at the boundary and print `haxe.CallStack.exceptionStack()` |
| `Stack overflow` on `--interp` | Genuine deep recursion; eval has a bounded call stack | Convert to a loop or an accumulator; raising the depth only hides it |
| `error: use of undeclared identifier` from g++/clang | hxcpp generated code that does not match the native headers (usually an extern) | Fix the extern signature; clear `bin/` and rebuild through `haxelib run hxcpp` |

## Where it hurts at scale

**The compiler is single-process and mostly single-threaded**, so build time scales with the number of types the front end has to type, not with cores. A 600-file project is a 20–40 second clean build, and the two things that dominate it are macros that walk the whole type tree and a large extern surface. The compilation server (`haxe --wait 6000`) is the only real lever for the edit loop; for CI the lever is splitting the build so the JS and HashLink targets compile in parallel jobs rather than in sequence.

**Macros are the build's hidden cost centre.** A `@:build` macro on a base class runs for every subclass, and one that calls `Context.getType` across a package can add seconds per compilation. `--times` names the module; `-D dump=pretty` shows what it produced. The rule that keeps a macro-heavy codebase fast: macros that inspect one type stay local, and anything project-wide becomes a `--macro` invoked once.

**Target divergence is the scaling problem nobody budgets for.** Every additional target multiplies the test matrix and the extern maintenance. A project shipping JS, C++ and HashLink needs three CI jobs, three sets of null and integer-width behaviours, and three debuggers in the on-call runbook. Choose targets deliberately: two well-tested targets beat five that "compile".

**Externs rot silently.** An extern is a promise about a runtime shape that nothing checks. When the JavaScript library bumps a major version or the C++ header changes a signature, the Haxe build stays green and the failure arrives at runtime, usually in a `Dynamic` call. Pin the underlying library version in the same file as the extern, and write one smoke test per extern surface that runs in CI.

**DCE interacts badly with frameworks.** `--dce full` plus reflection-driven code (serialisers, DI containers, route tables, ORMs) is the classic release-only outage: everything works in `--interp`, then a class disappears. The durable fix is `--macro keep('package')` per reflectively-loaded package, checked into the hxml, rather than `@:keep` sprinkled across forty classes — one list you can audit.

**haxelib resolution is the weak link in reproducibility.** There is no lockfile in the compiler, and `haxelib install utest` picks whatever is current. Two machines with the same source can build different binaries. Pin every install (`haxelib install utest 1.13.2`), commit the pinned list, cache `~/.haxelib` keyed on it, and consider `lix` if you want a real lockfile.

**Code sharing across client and server has a ceiling.** Sharing a `typedef` for the request shape is a large win; sharing business logic across JS and a C++ service is a smaller one, because the parts that differ (IO, time, threading, error surfaces) are exactly the parts a shared module cannot abstract without an interface per target. Budget for that split rather than discovering it at the third `#if`.

**Team scaling.** Haxe's type system is expressive enough to encode a whole architecture in types, and a codebase that does will be unreadable to anyone who has not internalised the trick. Structural typing in particular degrades: a function taking `{ name:String }` accepts every object with a `name`, which is convenient for a week and unmaintainable for a year. Name the types.

## Performance

Cost is entirely target-dependent, so the first question is which target you are optimising. On C++/HashLink it is allocation and GC pressure plus virtual dispatch; on JS it is megamorphic call sites, closure allocation and payload size; on the JVM it is boxing of `Null<Int>` and megamorphic interfaces. Measure on the shipping target with that target's profiler — hxScout for HashLink, DevTools for JS, `perf` for C++ — and measure the release build, because `--dce` and `analyzer-optimize` change what exists at all.

Wins, in order:

1. Turn on `-D analyzer-optimize` and `--dce full` for release. This is free and changes both code size and dispatch.
2. Remove `Dynamic` and `Reflect` from hot paths. Every call through them is a hash lookup and a lost inlining opportunity.
3. Replace string concatenation in loops with `StringBuf`, and build byte payloads in `haxe.io.Bytes` instead of strings.
4. Avoid allocating anonymous structures inside loops; reuse a mutable object or hoist the allocation.
5. Use `inline` on small hot helpers, and typed arrays (`haxe.ds.Vector`, `Array<T>` with a monomorphic element type) rather than `Array<Dynamic>`.
6. On C++, reduce GC pressure after profiling rather than by guesswork, and prefer value-like `abstract` types over class allocation. On JS, keep call sites monomorphic so the engine can keep object shapes stable.

The common waste of time: hand-tuning output size with extra `-D` flags when the artefact is gzipped and the payload is dominated by assets. The second is micro-optimising before `--dce` and `analyzer-optimize`, because the code you are tuning may not survive to the release build.

## Interop and FFI

Every target has a native boundary, and every one of them is unchecked by the compiler:

- **JavaScript** — `js.Syntax.code("...")` for inline JS (it replaced `untyped __js__`, which Haxe 5 removes), `@:jsRequire("pkg", "name")` to bind a module, `@:expose("GlobalName")` to publish a class to the global scope, and `js.lib.*` externs for the standard objects. `-D source-map` makes the boundary debuggable.
- **C++** — `extern` classes with `@:native`, `@:headerCode`/`@:include` to inject headers, `untyped __cpp__("...")` for inline C++, and `@:structAccess` for value types. Native libraries are declared in `build.hxml`-adjacent hxcpp config or passed through `@:buildXml`.
- **HashLink** — `@:hlNative("lib", "fn")` binds a C function from a native library; the ABI is small and documented, which makes it the easiest native target to write bindings for.
- **Python/PHP/Lua** — `extern` classes with `@:pythonImport`, `@:phpClass` and `@:luaRequire` respectively; the foreign object is `Dynamic` and every call through it is unchecked.

Two habits keep the boundary honest. Wrap every foreign call in a small typed Haxe function so the rest of the code sees a real signature rather than `Dynamic`, and validate anything crossing from the host into your code — an extern is a promise about a runtime shape, not a check of it.

## Security

- **`js.Syntax.code` (or `untyped __js__`) around user data.** Haxe's type system stops at the escape hatch, so any string that reaches `eval`, `Function` or `innerHTML` is code or script execution. Confine such code to a wrapper that validates input and never interpolates data into source.
- **`haxe.Unserializer` on untrusted input.** It reconstructs arbitrary classes by name and is a deserialisation gadget: use `haxe.Json.parse` with explicit field validation instead, and never unserialise request bodies.
- **`Type.createInstance` with a client-supplied class name.** Any class on the classpath becomes reachable. Map request values to a fixed allowlist of constructors.
- **Hardcoded secrets in client-side builds.** A JS or HashLink artefact is readable; an API key compiled in is published. Keep secrets server-side and inject only public configuration.
- **HTML built by string concatenation on the JS target.** Haxe has no auto-escaping: `element.innerHTML = "<b>" + name + "</b>"` is XSS. Use DOM APIs with `textContent`, or an escaping template layer.
- **Threading without synchronisation on C++/HashLink.** `sys.thread` gives real threads; shared mutable state needs a `Mutex` or `Lock`. A data race is silent until it is a corruption bug.

## Review checklist

1. Every value that can be absent is `Null<T>`, and every dereference is guarded.
2. Integer arithmetic is safe for the narrowest target: no assumption of 64-bit `Int`, no negative division without `Math.floor`.
3. Every `switch` on an `enum` has a throwing `default`.
4. No new `Dynamic`, `untyped`, `cast` or `Reflect` without a comment explaining why the type system cannot express it.
5. Every platform-specific call sits inside `#if`, and the module still compiles for the other targets.
6. Any class reached by reflection, serialisation or a string name has `@:keep`.
7. New `-D` defines are added to every `.hxml`, and the code has a `#error` or a default when the define is missing.
8. The change builds for the target that ships, not only on `--interp`.
9. haxelib additions are version-pinned in the hxml or the build script.
10. No secret, token or endpoint that should be server-side is compiled into a client artefact.
11. String handling at I/O boundaries goes through `Bytes` with an explicit encoding.
12. Tests run in CI on at least one static target and one dynamic target.

## Style and conventions

The Haxe style guide is short and most of it is enforced by `haxe-formatter`. The conventions a reviewer should enforce are the ones a formatter cannot see:

- **Types are `UpperCamelCase`, fields and locals `lowerCamelCase`, packages lowercase and singular** (`app.model`, not `app.Models`). File name equals the type name, always.
- **One public type per file**, file path mirroring the package. `package app.model;` lives at `src/app/model/`. Anything else produces `Type not found` at an unrelated import.
- **`final` on fields that are assigned once**, `private` unless something outside the class genuinely needs it. Haxe's default visibility is `private` for fields, which is right; the mistake is making everything `public` to silence an error.
- **Order inside a class**: static fields, instance fields, constructor, public methods, private methods. A reader looking for the constructor should not have to scroll past forty helpers.
- **No `Dynamic` in a signature.** If a value really is polymorphic, use a type parameter (`<T>`); if it really is heterogeneous, a two-case enum says so and the compiler can check the match.
- **`#if` at the call site, one guard per call**, and every `#if` has an `#else` or an `#error`. An `#if` with no else branch is a silent behaviour difference between targets.
- **`using` for extension methods on your own types**, never on `String` or `Array` from a shared module — a `using` in a widely imported file changes what every call site resolves to.
- **Macros live under `src/macros/`** in their own package, so the compiler resolves them before typing the code that calls them and `#if macro` blocks have an obvious home.

`hxformat.json` is worth committing with a handful of choices made explicitly, because the defaults are fine but not the same as any other project's:

```json
{
    "lineEnds": { "leftCurly": "both", "rightCurly": "both" },
    "indentation": { "character": "    " },
    "emptyLines": { "finalNewline": true, "maxConsecutive": 1 },
    "sameLine": { "else": "next" },
    "wrapping": { "maxLineLength": 120 }
}
```

```bash
haxelib run formatter -s src --check      # CI
haxelib run formatter -s src              # apply
haxelib run checkstyle -s src             # the closest thing to a linter
```

Documentation comments are `/** */` and Haxe's own doc generator reads them; a `@param` line per argument on public API and one sentence saying what the function guarantees. An inline `//` explaining a `cast` or an `untyped` block is not optional — that comment is the only thing distinguishing a deliberate escape hatch from an accident.

Naming that carries meaning rather than type: `count`, `total`, `raw`, `parsed`, `deadline` (a `Float` of epoch millis, and say so in the comment). Haxe has no `newtype`, so a `typedef UserId = String` is a comment and an `abstract UserId(String)` is a check — use the abstract where mixing ids would be a real bug.

One convention worth importing from the C++ world: prefix nothing, suffix nothing, and never encode the target in a name (`JsClock`, `CppClock`). Put the split in `#if` inside one type, or behind one interface, so the shared code names the capability rather than the platform.

## History and versions

Haxe started in 2005 as Nicolas Cannasse's successor to the MTASC ActionScript compiler, and its first identity was "write once, compile to Flash and Neko". Haxe 2 (2008) widened the target list; Haxe 3 (2013) rewrote the type system around a unified module and type model, introduced `abstract` and made the compiler a platform-neutral front end with per-target back ends; Haxe 4.0 (2019) reworked null safety around `Null<T>`, added the JVM target, and made the compiler's own code modern Haxe.

The 4.3 line ran from 2023-04-06 to 4.3.7 on 2025-05-09, which the release announcement calls the last 4.x release and the last one supporting 32-bit Windows and the C# and Java-source targets. Haxe 5 was in preview by 2025-07-04: it removes `untyped __js__` in favour of `js.Syntax.code`, moves `sys.db`, `php.Web`, `neko.Web` and `haxe.remoting` into an `hx4compat` haxelib, drops `haxe.Ucs2`, reworks module resolution, and adds coroutines. Haxe 4.3 already ships `-D haxe-next`, which turns on warnings for the things Haxe 5 will reject — turning it on in CI is the cheapest migration you can do, and 4.3.7 also moved warning configuration from defines to `-w` rules.

Because the compiler is the product, "upgrade Haxe" is a bigger decision than in most ecosystems: it changes code generation on every target at once. Pin the compiler version per project, run the suite on the two targets you ship, and read the release notes for the target you care about rather than the headline features.

## Primary sources and version checks

- [Haxe documentation](https://haxe.org/documentation/)
- [Haxe manual](https://haxe.org/manual/)
- [Haxe download list and release dates](https://haxe.org/download/list/)
- [Haxe 4.3.7 release notes](https://haxe.org/download/version/4.3.7/)
- [Haxe API reference](https://api.haxe.org/)
- [haxelib library index](https://lib.haxe.org/)
