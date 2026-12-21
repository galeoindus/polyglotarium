# Vala

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Object-oriented, C#-like syntax over GObject; static, nominal, single inheritance plus interfaces, generics, checked errors; compiled to C |
| Runtime or VM | No VM; the generated C runs on GLib/GObject with reference counting (`--profile=posix` drops the GLib dependency) |
| Package and build tool | `valac` for one-shot builds; Meson + Ninja for real projects; C libraries arrive as `.vapi` bindings selected with `--pkg` |
| Test runner | GLib `Test` (`Test.init`, `Test.add_func`, `Test.run`) driven by `meson test` |
| Linter | `vala-lint` (binary `io.elementary.vala-lint`); `valac --fatal-warnings` to make compiler warnings fatal |
| Formatter | No official formatter; `vala-lint --fix` covers the style subset, `uncrustify` via vala-language-server |
| Debugger | gdb or lldb on a `-g` build; `valac -C` to read the generated C when the bug is not in your code |
| Profiler | `sysprof`, `perf`, or `valgrind --tool=callgrind` on the built binary |

## Snapshot

Vala is a statically typed, nominally typed object-oriented language whose compiler emits C: classes, interfaces, properties, signals, generics and checked errors are all lowered onto GObject, so a Vala class *is* a `GObject` with a `GType`, a vtable and reference counting. Memory is managed by reference counting rather than tracing GC, which makes destruction deterministic but leaves reference cycles as your problem — `weak` and `unowned` exist for exactly that. Concurrency is single-threaded and cooperative: `async`/`yield` interleaves work on the main loop rather than starting threads, and any genuinely blocking call must be pushed to a thread or to async I/O or it freezes the UI. Build is `valac` producing C, then a normal C toolchain; in practice Meson drives it, resolving `--pkg` names to `.vapi` bindings and pkg-config libraries. It is used today for GNOME and elementary applications, GTK widgets and libraries, and any code that needs to sit directly on the GNOME stack without adding a runtime dependency. The 0.56 branch is the current long-term-support line and the project still aims at a stable 1.0, so the language is stable in practice but the version number is not — pin your minimum valac and set `--target-glib` to the oldest runtime you support.

## Project structure

```
project/
  meson.build                project('app', 'vala', 'c', version: ...)
  src/
    meson.build              executable(...) with sources, dependencies, c_args
    main.vala                int main(string[] args) — creates the Gtk.Application
    Application.vala         the Gtk.Application subclass
    Window.vala              a Gtk.ApplicationWindow with a [GtkTemplate] UI
    widgets/
      row.vala               one class per file, namespace per directory
  data/
    meson.build              gnome.compile_resources, gschema, desktop, metainfo
    app.gresource.xml        lists ui/*.ui and icons for the resource bundle
    ui/window.ui             GtkBuilder template, bound by [GtkTemplate]
    app.gschema.xml          GSettings schema
  po/                        translations; POTFILES lists the sources
  tests/
    meson.build              test('name', executable(...))
    test-window.vala         Test.add_func cases
  vapi/                      hand-written bindings for C libraries without a GIR
```

The common beginner mistake is committing the generated `.c` and `.h` files that `valac -C` produces, and then editing them; they are build output, they belong in the build directory, and any fix you make there is erased at the next build. The second is hand-listing sources in `meson.build` and forgetting a new file — use `files()` so a missing symbol shows up as a link error, not as a file nobody builds. The third is dropping a `.vapi` next to the sources and expecting `--pkg` to find it: bindings live in a `vapi/` directory passed with `--vapidir`, and `.ui`, gschema and icons must sit under `data/` or `gnome.compile_resources` will never see them.

## Toolchain

```bash
# toolchain and libraries (Debian/Ubuntu names)
sudo apt install valac meson ninja-build libgtk-4-dev libgee-0.8-dev
valac --version
valac --api-version

# one-shot builds
valac --pkg gtk4 src/main.vala -o build/app
valac --pkg gtk4 --pkg gee-0.8 --target-glib=2.76 src/*.vala -o build/app
valac -C --pkg gtk4 src/main.vala            # emit main.c next to the source
valac -C -H build/app.h --pkg gtk4 src/main.vala
valac -X -w --pkg gtk4 src/main.vala -o build/app   # silence warnings from generated C
valac --fatal-warnings --pkg gtk4 src/main.vala -o build/app
valac --enable-checking --pkg gtk4 src/main.vala -o build/app
valac --disable-assert --pkg gtk4 src/main.vala -o build/app   # release builds

# dependencies are declared in meson.build and resolved by pkg-config:
#   dependency('gtk4'), dependency('gee-0.8')
meson setup build --buildtype=debug
meson setup build --buildtype=release
meson compile -C build
ninja -C build
meson test -C build
meson install -C build

# lint and format
io.elementary.vala-lint src/
io.elementary.vala-lint --fix src/
io.elementary.vala-lint --generate-config >> vala-lint.conf

# debug and profile
G_DEBUG=fatal-warnings ./build/src/app
G_DEBUG=fatal-criticals ./build/src/app
G_MESSAGES_DEBUG=all ./build/src/app
gdb ./build/src/app
G_DEBUG=gc-friendly G_SLICE=always-malloc valgrind --leak-check=full ./build/src/app
valgrind --tool=callgrind ./build/src/app
perf record -g ./build/src/app && perf report
```

## Idioms that matter

- Reference counting is the memory model. Every strong assignment is a `ref`/`unref` pair, so `unowned` on a return type or parameter is a real performance decision, not decoration — and `weak` is only for breaking cycles.
- Break cycles deliberately: a parent holding a child strongly and a child pointing back must use `weak` for the back-reference, or neither is ever freed. This is the single most common Vala leak.
- `async` is cooperative, not parallel. It interleaves work on the main loop, so it is right for waiting on I/O and wrong for CPU work; anything blocking inside an `async` method freezes the whole application.
- Uncaught errors are only a *warning* from `valac`, and the process aborts if the error reaches `main`. Build CI with `--fatal-warnings` so an unhandled `GLib.Error` fails the build instead of shipping.
- Connect signals to a bound method where possible: Vala then emits `g_signal_connect_object`, which disconnects the handler when the receiver is destroyed. A plain lambda capturing `this` is how use-after-free bugs get into GTK applications.
- Vala properties are not fields. A `get; set;` property goes through `g_object_get`/`g_object_set` and a `GValue` round-trip, so in a hot loop read a field or add a plain method.
- Declare ownership on the boundary: `owned` when you hand ownership out, `unowned` when you borrow, and `(owned) x` to transfer explicitly. The generated C is the truth, and `valac -C` shows it.
- `--target-glib` is a compatibility contract, not a tuning knob. Without it, generated code calls APIs from your build machine's GLib and crashes on an older runtime; set it to the oldest version you support.
- Use `construct { }` for property initialisation and do signal connections there rather than in the constructor body, so subclasses and `Object(...)` construction behave the same way.
- `GtkTemplate` plus a `.ui` file is the supported way to build widgets: bind children with `[GtkChild]`, load once via `set_template_from_resource`, and stop constructing widget trees in code.
- Strings are `char*` underneath; `+` in a loop allocates each time. Use `StringBuilder` or `string.joinv`, and `@"..."` templates for interpolation.
- Chain up in `dispose`: every override calls `base.dispose()` last, and every `dispose` is safe to run twice (null the handle, check before disconnecting).

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Signal handler outliving its receiver | crash or corruption when the emitter fires after the receiver died | connect a bound method (`g_signal_connect_object` semantics), or disconnect in `dispose` |
| Reference cycle through a signal or closure | object never freed; memory grows with every window opened | make the back-reference `weak`, or drop the handler in `dispose` |
| `async` method with no running main loop | the callback never runs; the program appears to hang or exit silently | `async main` (0.56+) or `new MainLoop().run()` |
| Blocking call inside an `async` method | UI freezes although the method "yields" | move the work to a thread or use the async variant of the API |
| Unhandled error | `warning: unhandled error 'GLib.IOError'` at build, abort at runtime | wrap in `try`/`catch`; add `--fatal-warnings` to CI |
| Connecting the same signal twice | handler runs twice; duplicated rows, double writes | connect once, in `construct`, and guard with a stored handler id |
| Missing `base.dispose()` in an override | leak that valgrind attributes to the base class | chain up, and null handles so the second run is safe |
| `unowned` reference stored past its owner | dangling pointer, crash inside GLib | hold a strong reference or use `weak` |
| No `--target-glib` | works on the build machine, `undefined symbol` on older distros | `--target-glib=2.76` or the `glib_dep` version in meson |
| Missing `--pkg` | `Package 'gtk4' not found in specified vala API directories or GIR directories` | add the `--pkg`, or the `dependency()` in `meson.build` |
| Editing the generated C | fix disappears at the next build; the diff is noise | fix the `.vala`; use `-C` only to *read* the C |
| Property access inside a tight loop | much slower than the equivalent field read | use a field or a plain getter method |
| Async operation never cancelled | callback fires after the window closed, then crashes | keep a `Cancellable` and cancel it in `dispose` |
| String `+` in a loop | quadratic time and allocator churn | `StringBuilder` |
| `assert` relied on in a release build | check vanishes under `--disable-assert` | validate with an `if` that throws a `GLib.Error` |
| Mutating a collection while `foreach`-ing it | skipped elements, crash, or infinite loop | collect changes first, or iterate a copy |

## Debugging

Build with debug info (`meson setup build --buildtype=debug`, or `valac -g`) and run under `gdb ./build/src/app`. Because the code you wrote is not the code that runs, the most effective Vala-specific technique is to compile with `-C`, read the generated C for the function in question, and look for the missing `g_object_unref`, the extra `g_object_ref`, or the `g_signal_connect` that should have been `g_signal_connect_object`. Most Vala bugs are visible there in a way they are not in the Vala source.

GLib also tells you a great deal at runtime if you make it fatal. `G_DEBUG=fatal-warnings` turns the first `g_warning` into a `SIGTRAP`, so you get a backtrace at the moment the invariant broke instead of a hundred lines later; `G_DEBUG=fatal-criticals` does the same for `CRITICAL`. `G_MESSAGES_DEBUG=all` enables the debug-level log domains, and `G_DEBUG=gc-friendly G_SLICE=always-malloc` makes valgrind's leak report meaningful rather than full of GLib's slice allocator noise.

```bash
valac -C --pkg gtk4 src/window.vala          # read the generated window.c
G_DEBUG=fatal-warnings gdb ./build/src/app   # stop at the first warning
#   run / bt / frame N / p obj->ref_count
#   break g_object_unref
G_DEBUG=fatal-criticals ./build/src/app      # catch a NULL widget at the source
G_DEBUG=gc-friendly G_SLICE=always-malloc \
  valgrind --leak-check=full --num-callers=30 ./build/src/app
G_MESSAGES_DEBUG=all ./build/src/app         # see g_debug output from every domain
GTK_DEBUG=interactive ./build/src/app        # GTK inspector: widget tree, CSS, GType
sysprof ./build/src/app                      # where the main loop actually spends time
```

The three tells that identify the usual culprit:

1. A `CRITICAL **: ...: assertion 'G_IS_OBJECT (object)' failed` followed by a crash — the object was already finalized, so you are holding a borrowed pointer whose owner died. Look for an `unowned` field or a signal connected without `connect_object`.
2. Memory that grows every time you open and close a window, with valgrind showing the objects still reachable rather than lost — a reference cycle. The fix is `weak` on the back-edge, not a manual `unref`.
3. A callback that never fires, or fires after the fact — there is no main loop running, or the operation was never cancelled. Check that `main` runs a loop and that every async start has a matching `Cancellable`.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `error: The name 'foo' does not exist in the context of 'Bar'` | the member is not on that type, or the class you think you are in is not the one in scope | check the type; a `using` or a wrong `namespace` is the usual cause |
| `error: Assignment: Cannot convert from 'double' to 'int'` | an implicit narrowing the compiler will not do | convert explicitly with `(int) x` |
| `error: Package 'gtk4' not found in specified vala API directories or GIR directories` | the `--pkg` name has no `.vapi` on the search path | install the `-dev` package, add `--pkg`, or point `--vapidir` at your bindings |
| `warning: unhandled error 'GLib.IOError'` | a throwing call was not wrapped; this is only a warning, and it aborts at runtime | `try`/`catch` it, and add `--fatal-warnings` to CI |
| `error: 'x' is an ambiguous reference between 'A' and 'B'` | two imported namespaces define the same name | qualify it (`A.x`) |
| `error: Cannot capture reference or output parameter 'x'` | a lambda captured a `ref`/`out` parameter | copy it into a local first |
| `GLib-GObject-CRITICAL **: ...: assertion 'G_IS_OBJECT (object)' failed` | you used an object after it was finalized | hold a strong reference, or check the ownership annotation |
| `Gtk-CRITICAL **: ...: assertion 'GTK_IS_WIDGET (widget)' failed` | a widget pointer is stale or was never set by `[GtkChild]` | verify the template id matches the `.ui` file, and that the object was not destroyed |
| `GLib-GObject-WARNING **: invalid cast from 'GtkButton' to 'GtkLabel'` | the `.ui` file declares a different type than the Vala field | fix the class in the `.ui`, or the field type |
| `Segmentation fault` with a generated `.c` line in the backtrace | a double `unref` or a use-after-free in the generated code | read the generated C around that line and fix the ownership annotation |
| `** (process:1234): WARNING **: <message>` | your own `warning()` from a caught error | expected; make it `critical()` if it should abort, or log it properly |
| `undefined symbol: gtk_...` at runtime on another machine | generated code targeted a newer GLib/GTK than the runtime | rebuild with `--target-glib` set to the oldest supported version |

## Performance

Cost lives in reference-count traffic, `GValue` round-trips, allocation, and anything on the main loop. Reading a `get; set;` property in a loop goes through `g_object_get` and boxes the value; string `+` allocates a new buffer per concatenation; a `Gee.ArrayList` of boxed structs allocates per element; and building GTK widgets per row instead of recycling them dominates everything else in a list view. Because `async` runs on the main loop, a single blocking call also shows up as "the whole app is slow".

Measure with `sysprof` first — it understands GLib and the main loop, so it separates "the app is busy" from "the app is waiting" — then `perf record -g` for a flat CPU profile, and `valgrind --tool=callgrind` when you need instruction counts for a pure function. For a UI stall, `GTK_DEBUG=interactive` shows the widget tree, which is how you discover you built 10,000 rows.

Wins, in order:

1. Get work off the main loop: async I/O for waiting, a thread for CPU, results handed back through `Idle.add`. This is usually the entire fix for a frozen UI.
2. Stop building widgets per item — use `Gtk.ListView`/`ColumnView` with a `ListModel` and a factory that recycles rows.
3. Replace property reads in hot loops with field reads or plain methods, removing the `GValue` round-trip.
4. Return `unowned` from accessors that do not transfer ownership, and avoid needless strong references in local variables.
5. Build strings with `StringBuilder`; format once, not per element.
6. Preallocate collections, or use `GenericArray`/plain arrays for hot numeric data instead of boxed `Gee` containers.
7. Batch signal emission and property notifications: emit once after a bulk change instead of once per element.
8. Build release properly: `meson setup build --buildtype=release` and pass optimisation to the C compiler (`-X -O2`), which is where the real code generation happens.

The optimisation that is a waste of time: hand-tuning the generated C, or chasing `--enable-checking` overhead, when the profile shows the time going into `g_object_get`/`g_object_set` round-trips or into re-creating widgets. The generated C is build output — any improvement you make there is thrown away, and the equivalent Vala change (read the field, recycle the row) is both faster and durable.

## Security

- Signal handlers connected without an owning reference. If the emitter outlives the receiver, the handler runs against freed memory — a use-after-free that is reachable from any UI event. Connect bound methods so the connection dies with the receiver, and disconnect in `dispose`.
- Format-string injection. `stdout.printf (user_string)` treats the input as a format string and reads arguments off the stack. Always `printf ("%s", user_string)`, and prefer `print` for plain output.
- Unhandled errors treated as impossible. Because `valac` only warns, a failure path can reach `main` and abort the process; in a service that is a denial of service, and in a parser it can skip validation entirely. Make warnings fatal in CI and handle errors at every boundary.
- Shell and path injection. `Process.spawn_command_line_sync` and unvalidated paths from `GLib.File`/URI input are the two standard routes: build argument vectors instead of command lines, and canonicalise and confine paths before opening them.
- Over-exported D-Bus interfaces. A class registered on the bus exports every public property and method it declares, including ones you meant to keep internal; mark properties `private`/`internal` or use `construct-only` deliberately, because the interface definition follows the accessors.
- Deserialising untrusted `GLib.Variant` or JSON without checking the type and size first. A wrong variant type raises a critical, and an unchecked length becomes an allocation. Validate the signature and bound every size.
- `assert` as validation. `--disable-assert` compiles every assert out of release builds, so a check that guarded a buffer is simply gone. Throw a `GLib.Error` instead.
- Loading modules or resources by path (`GLib.Module.open`, `Gio.DBusProxy` for an arbitrary name) from a directory an attacker can write. Resolve absolute, read-only paths and verify the loaded object before use.

## Review checklist

1. Every `async` method is reachable from a running main loop, and every async start has a `Cancellable` that is cancelled in `dispose`.
2. No blocking call on the main loop; CPU work is in a thread and results return through `Idle.add`.
3. Signal connections use bound methods (or are explicitly disconnected), and `dispose` nulls the handler id before disconnecting.
4. Back-references in a parent/child pair are `weak`; no new strong cycle is introduced.
5. `owned`/`unowned`/`weak` annotations are deliberate, and every `dispose` override chains up with `base.dispose()`.
6. Every throwing call is inside a `try`/`catch` or the method declares `throws`; CI builds with `--fatal-warnings`.
7. `--target-glib` (or the meson `glib_dep` version) matches the oldest runtime the project supports.
8. No generated `.c`/`.h` in the diff, and `meson.build` uses `files()` rather than a hand-written source list.
9. New `.ui` files and gschema are registered in `data/` and reachable through the compiled resource bundle.
10. Property reads inside loops are replaced by field access, and string building in loops uses `StringBuilder`.
11. `io.elementary.vala-lint src/` is clean (or the project's own config is), and no `// vala-lint=skip-file` was added to silence it.
12. No `assert` is guarding input validation, and no `printf` receives an untrusted format string.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://docs.vala.dev/](https://docs.vala.dev/)
