# Vala

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Object-oriented, C#-like syntax over GObject; static, nominal, single inheritance plus interfaces, generics, checked errors; compiled to C |
| Runtime or VM | No VM. The generated C runs on GLib/GObject with reference counting; `--profile=posix` drops the GLib dependency for freestanding-ish targets |
| Package and build tool | `valac` for one-shot builds; Meson + Ninja for real projects; C libraries arrive as `.vapi` bindings selected with `--pkg` |
| Test runner | GLib `Test` (`Test.init`, `Test.add_func`, `Test.run`) driven by `meson test`; `--tap` for TAP output |
| Linter | `vala-lint` (binary `io.elementary.vala-lint`); `valac --fatal-warnings` to make compiler warnings fatal |
| Formatter | No official formatter; `vala-lint --fix` covers the style subset, `uncrustify` via vala-language-server |
| Debugger | gdb or lldb on a `-g` build; `valac -C` to read the generated C when the bug is not in your code |
| Profiler | `sysprof-cli` for main-loop-aware profiles, `perf record -g`, `valgrind --tool=callgrind` |
| Release cadence | Even minor versions are stable (0.56 was the long-term-support branch, released 2022), odd minors are development, roughly two stable releases a year — check the current release before pinning |
| Where it is used | GNOME and elementary applications, GTK widgets and libraries, GStreamer plugins, indicator and shell extensions, anything that sits directly on the GLib stack without adding a runtime dependency |
| Memory management | Reference counting via GObject; deterministic destruction; cycles are your problem, solved with `weak` |
| Concurrency | Single-threaded and cooperative: `async`/`yield` interleaves on the main loop; real parallelism needs `Thread` or `Task` from GIO |

## Snapshot

Vala is a statically typed, nominally typed object-oriented language whose compiler emits C: classes, interfaces, properties, signals, generics and checked errors are all lowered onto GObject, so a Vala class *is* a `GObject` with a `GType`, a vtable and reference counting. Memory is managed by reference counting rather than tracing GC, which makes destruction deterministic but leaves reference cycles as your problem — `weak` and `unowned` exist for exactly that.

Concurrency is single-threaded and cooperative: `async`/`yield` interleaves work on the main loop rather than starting threads, and any genuinely blocking call must be pushed to a thread or to async I/O or it freezes the UI. Build is `valac` producing C, then a normal C toolchain; in practice Meson drives it, resolving `--pkg` names to `.vapi` bindings and pkg-config libraries.

Two consequences follow from compiling to C. The C is readable: when a leak or a crash makes no sense in Vala, `valac -C` shows the ref/unref pair that produced it. And everything the C toolchain does — ABI, symbol visibility, optimisation, `-Werror` — applies to your code, while `valac` only warns about things a real compiler would reject.

The language is stable in practice but the version number is not: pin your minimum `valac` and set `--target-glib` to the oldest runtime you support, because generated code calls GLib APIs from the build machine's headers.

## History and versions

- Vala grew out of the GNOME bindings problem: writing GTK applications in C means manual ref-counting, and in C# means a runtime and a marshalling layer. Vala is the compromise — C# ergonomics, C output, no runtime of its own.
- The compiler is self-hosted: `valac` is written in Vala and bootstrapped from generated C, which is why distributions ship versioned `vala-0.56`-style packages.
- Version numbers carry meaning: even minor (`0.56`, `0.58`, `0.60`) are stable releases, odd minor are development snapshots. There has been no 1.0; the project has said for years that 1.0 waits for a stable ABI, so treat the minor version as your compatibility contract.
- 0.56 (2022) was declared the long-term-support branch and is still what several distributions ship. Later releases added `async main`, better `Gtk.Template` support, and moved the standard library's collection types further onto libgee.
- Bindings track GLib and GTK: `--target-glib=2.76` and `--pkg gtk4` need those `-dev` packages at build time and the same versions at run time.

Check `valac --version` and `valac --api-version` before assuming any of the above; distributions backport patches.

## Language tour

A complete program — a GObject subclass, a property, a checked error, and a `main` that reports rather than crashes:

```vala
public errordomain CounterError {
    NEGATIVE
}

public class Counter : Object {
    public int total { get; private set; default = 0; }

    public void add (int n) throws CounterError {
        if (n < 0) {
            throw new CounterError.NEGATIVE ("negative delta: %d", n);
        }
        total += n;
    }
}

int main (string[] args) {
    var counter = new Counter ();
    for (int i = 1; i < args.length; i++) {
        try {
            string contents;
            FileUtils.get_contents (args[i], out contents);
            foreach (var line in contents.split ("\n")) {
                counter.add (line.contains ("ERROR") ? 1 : 0);
            }
        } catch (FileError e) {
            stderr.printf ("%s: %s\n", args[i], e.message);
            return 1;
        } catch (CounterError e) {
            stderr.printf ("%s\n", e.message);
            return 1;
        }
    }
    stdout.printf ("%d\n", counter.total);
    return 0;
}
```

What to notice. `{ get; private set; default = 0; }` is a GObject property with an explicit initial value — without `default` an `int` property is zero anyway, but a `string` property needs `default = ""` or it is null. `errordomain` generates a `GQuark`-based error domain and makes `throws CounterError` part of the signature, which the caller must handle. `FileUtils.get_contents` throws `FileError` and uses an `out` parameter for the result, the C idiom surfacing in the language. And `foreach` over `contents.split("\n")` works because `string[]` is a `Gee`-compatible array.

Interfaces are declared with `interface X : Object` and abstract members, and generics are real but not specialised: a `Gee.ArrayList<int>` stores boxed `GLib.Value`s or pointers, not raw ints, because Vala lowers generics through `GType` rather than monomorphising like C++ or Rust. That matters in hot loops and is the reason the performance section says to prefer plain arrays for numeric data.

Properties, construction and signal connection, which is where Vala differs most from C#:

```vala
public class Window : Gtk.ApplicationWindow {
    public string title_text { get; construct set; default = "Untitled"; }

    construct {
        // runs after construction, before the object is returned
        title = title_text;
    }
}

var w = new Window () { title_text = "Report" };   // Object(...) property syntax
```

`construct { }` is the block that runs for every construction path, including `Object (property: value)` and GObject deserialisation, which is why signal connections and derived state belong there rather than in a hand-written constructor body.

## The compile-to-C model

`valac` is a source-to-source compiler. It parses Vala, generates one `.c` and one `.h` per input file, and hands them to `gcc`/`clang` along with the pkg-config flags from `--pkg`. Nothing about your program survives as Vala at run time: there is no interpreter, no reflection over Vala syntax, and the debugger sees C.

The mapping is regular, and knowing it is the difference between guessing and fixing:

| Vala | Generated C |
|---|---|
| `class Foo : Object` | `foo_get_type ()`, a `Foo` struct with `GObject parent_instance`, and a `FooClass` vtable |
| `public int n { get; set; }` | `foo_get_n ()` / `foo_set_n ()` plus a `g_param_spec_int` installed in `class_init` |
| `signal void changed (int total)` | `g_signal_new ("changed", ...)` in `class_init`, plus an emit helper |
| `async void load ()` | `foo_load_async ()` / `foo_load_finish ()` wrapping a `GTask`; each `yield` returns from the callback |
| `errordomain FooError { BAD }` | `foo_error_quark ()` and a `FOO_ERROR` domain, with `g_set_error` at the throw site |
| `string s` (owned) | `gchar *` you must free; assignments duplicate |
| `unowned string s` | `const gchar *` borrowed, never freed, never ref'd |
| `weak Foo f` | a `GWeakRef` or a `g_object_add_weak_pointer`, cleared on finalise |
| `@"$a-$b"` | `g_strdup_printf ("%s-%s", a, b)` |
| `foreach (var x in list)` | a `Gee.Iterator` loop with `next`/`get` |

Two practical uses. When valgrind points at a `g_object_unref` in generated code, `valac -C src/window.vala` and read `window.c` around that line: you will see whether the unref came from an `owned` local going out of scope or from a `weak` reference being dropped. And when a property setter shows up in a profile, the C shows you the `g_value_get_int` round-trip that made it expensive.

Do not edit the generated C. It is build output, the next `meson compile` overwrites it, and a fix there is invisible to the next person who reads the Vala.

Ownership annotations are the part of Vala that behaves like a C API rather than like C#, so read them as a contract on the generated function signature:

| Annotation | Generated C | Meaning |
|---|---|---|
| `string s` (default, parameter) | `const gchar *s` | borrowed on the way in; the callee must not free it |
| `owned string s` (parameter) | `gchar *s` | callee takes ownership and must free or store it |
| `string f ()` (return) | `gchar *f (void)` | caller owns the result and must `g_free` it |
| `unowned string f ()` | `const gchar *f (void)` | borrowed; valid only as long as the owner lives |
| `ref Foo f` (return) | `Foo *f (void)` with a ref | caller gets a new strong reference |
| `weak Foo f` (field) | `GWeakRef` / weak pointer | cleared when the target finalises |

The rule the compiler applies is consistent: a parameter is borrowed unless marked `owned`, and a return value is owned unless marked `unowned`. That is the opposite of what a C# programmer expects, and it is why an `unowned` return from a temporary is the classic Vala use-after-free:

```vala
// WRONG: the StringBuilder is unreferenced at return, so the borrowed
// string points at freed memory the moment the caller reads it.
public unowned string build () {
    var sb = new StringBuilder ();
    sb.append ("x");
    return sb.str;              // str is owned by sb; sb dies here
}

// RIGHT: hand back ownership, or return the builder itself.
public string build () {
    var sb = new StringBuilder ();
    sb.append ("x");
    return sb.str;              // Vala copies to an owned string
}
```

`valac -C src/builder.vala` and read `builder.c` for that function: you will see either `return g_strdup (…)` (owned, safe) or `return _tmp` (borrowed, dangling). That single line is the whole diagnostic, and it is why the compile-to-C model is worth understanding rather than tolerating.

Two more annotations that matter at a boundary. `[CCode (array_length = false)]` on a `uint8[]` parameter stops Vala passing a separate length argument, which is what a C function taking `(const char *buf)` with an implicit terminator needs. And `[CCode (cname = "g_strdup")]` on a `using`-style alias lets you call a C function under a Vala-friendly name without writing a wrapper — useful when a binding has to be patched in a local `.vapi` instead of regenerated from a `.gir`.

## GObject: objects, properties, signals

A Vala class is a `GType`. That gives you the whole GObject machinery — properties addressable by name, signals, `g_object_ref`, `g_object_notify`, `GValue` boxing, and interoperability with any other language that speaks GObject, including Python, JavaScript and Rust bindings generated from the same introspection data.

Reference counting is the memory model, and the rules are small:

- Every strong assignment is a `ref`/`unref` pair. A local `var obj = new Foo ()` holds one reference and releases it at scope exit.
- `unowned` means borrow: no ref, no unref. It is a performance decision on parameters and return types, and a correctness decision everywhere else.
- `weak` is for breaking cycles. A parent holding a child strongly plus a child pointing back must make the back-edge `weak`, or neither is ever freed. This is the single most common Vala leak.
- `dispose` and `finalize` are different: `dispose` may run more than once and must be idempotent; `finalize` runs once. Chain up with `base.dispose ()` last.

Signals are the observer mechanism, and the connection function matters:

```vala
public class Store : Object {
    public signal void changed (int total);
    public int total { get; private set; default = 0; }

    public void add (int n) {
        total += n;
        changed (total);
    }
}

var store = new Store ();
store.changed.connect ((total) => {
    stdout.printf ("now %d\n", total);
});
```

A lambda that captures `this` creates a strong reference from the emitter to the receiver, so if the emitter outlives the receiver the handler runs against freed memory. Connecting a bound method (`store.changed.connect (on_changed)`) makes Vala emit `g_signal_connect_object`, which disconnects automatically when the receiver is destroyed. That is the fix for the most common GTK crash, and it costs nothing.

The object lifecycle has four phases and each one is a different hook, which is why "put it in the constructor" is often wrong:

1. **`class_init`** runs once per type: it installs properties, signals and the vtable. In Vala this is generated for you, so the only thing you write that lands here is a `class construct { }` block and `[CCode]`-annotated statics.
2. **`instance_init`** runs per object before any property is set. Vala's `construct { }` block runs here, which is why it sees the default property values but not the values passed to `Object (prop: value)`.
3. **`constructed`** runs after all construction properties are set. Override it when initialisation depends on a `construct` property: `public override void constructed () { base.constructed (); title = title_text; }`. This is the phase that also runs on `GObject` deserialisation and on `Gtk.Builder` construction, which is exactly why derived state belongs here rather than in a `construct` block.
4. **`dispose` then `finalize`.** `dispose` may run more than once (a reference cycle broken late can re-enter it) and must be idempotent; `finalize` runs once and is where memory is released. In Vala you override `dispose` and chain up last.

Properties are `GObject` properties, not fields, and that buys three things: they are settable from a `.ui` file and from `Gtk.Builder`, they emit `notify` when they change (which is how bindings and `Settings.bind` work), and they are visible to other languages through introspection. It costs a `GValue` round-trip on every access, so a property read in a loop is measurably slower than a field read — the fix is a plain method or a private field, not a compiler flag.

```vala
public class Config : Object {
    public string endpoint { get; set; default = "https://example.org"; }

    // notify is emitted automatically for a `get; set;` property
    public void watch () {
        notify["endpoint"].connect (() => {
            stdout.printf ("endpoint is now %s\n", endpoint);
        });
    }
}

var c = new Config ();
c.watch ();
c.endpoint = "https://staging.example.org";    // prints the new value
```

`notify["endpoint"]` (the detailed form) is what you want in a hot object; `notify` alone fires for every property and forces a string comparison in the handler. And `Object (endpoint: "x")` in a `new` expression is the property-setting form — it goes through `g_object_new`, so it works for `construct` properties in a way a positional constructor cannot.

Signals versus properties is the choice people get wrong: a property with `notify` is state that can be read at any time; a signal is an event with no readable state. If a listener might need the current value at connection time, it is a property.

## Async, threads and the main loop

There is one thread of control in a normal Vala application, and it is the `MainContext`. Everything else — GTK, `Gio` I/O, timers, idle callbacks, and every `async` method — is a callback on that context, dispatched by a `MainLoop` that runs it. Two consequences follow, and they explain almost every "my app hangs" report: if nothing is running the loop, no callback ever fires; and if anything blocks inside a callback, nothing else runs at all.

An `async` method is a coroutine implemented with a state machine and a `GTask`. `valac` generates a `*_async` entry point and a `*_finish` result function; each `yield` returns from the entry point, stores the resume point, and the continuation runs when the awaited operation's callback fires on the same context.

```vala
async string fetch (string url, Cancellable? cancellable = null) throws Error {
    var session = new Soup.Session ();
    var message = new Soup.Message ("GET", url);
    var bytes = yield session.send_and_read_async (message, Priority.DEFAULT, cancellable);
    if (bytes == null) {
        throw new IOError.FAILED ("empty response from %s", url);
    }
    return (string) bytes.get_data ();
}
```

Three things that snippet encodes. `Cancellable` is threaded through every hop, so one `cancel ()` on it aborts the whole chain. The `bytes == null` check exists because a cancelled operation returns null rather than throwing in some paths. And the return type is a plain `string` — the async machinery is entirely in the generated signature, so a caller in another language sees `fetch_async`/`fetch_finish`, which is exactly the GIO convention and why introspection works.

Driving it. In an application you already have a loop, so `fetch.begin (…)` is enough; in a script or test you have to make one:

```vala
int main (string[] args) {
    var loop = new MainLoop ();
    fetch.begin ("https://example.org", null, (obj, res) => {
        try {
            stdout.printf ("%s\n", fetch.end (res));
        } catch (Error e) {
            stderr.printf ("%s\n", e.message);
        }
        loop.quit ();
    });
    loop.run ();
    return 0;
}
```

The classic mistake is calling `fetch.begin` and then `return 0` — the callback is queued on a context nobody is iterating, so the program exits silently with no output and no error. `async main` (recent `valac`; check your toolchain accepts it) removes the boilerplate by wrapping `main` in a `MainLoop` for you.

For genuinely blocking work, `async` does not help: it yields only at `yield`, and there is no thread under it. Use a thread and hand the result back through the loop:

```vala
public void load_in_background (string path, owned Callback on_done) {
    new Thread<void*> ("loader", () => {
        string contents;
        try {
            FileUtils.get_contents (path, out contents);
        } catch (FileError e) {
            Idle.add (() => { on_done (null, e.message); return SourceFunc.REMOVE; });
            return null;
        }
        Idle.add (() => { on_done (contents, null); return SourceFunc.REMOVE; });
        return null;
    });
}
```

`Idle.add` is the only safe way back: touching a widget or a GObject property from the worker thread is a race, even when it "works" in testing. `return SourceFunc.REMOVE` removes the idle source after one run; returning `SourceFunc.CONTINUE` keeps it.

Timers and periodic work follow the same shape:

```vala
uint id = Timeout.add_seconds (5, () => {
    refresh ();
    return SourceFunc.CONTINUE;
});
// and later, before the object dies:
Source.remove (id);
```

A `Source` id that is never removed is a callback that fires after its receiver is freed — the same use-after-free as an un-disconnected signal, with the same fix: keep the id in a field and `Source.remove` it in `dispose`.

Where this design bites at scale: every `yield` is a suspension point, so state read before a `yield` can change before the next line, exactly like an actor's reentrancy in Swift or a `Task` in C#. If you check a condition, `yield`, then act on it, re-check it after the `yield`. And `MainContext` is not a scheduler with priorities you control — a single slow callback (a 200 ms parse) delays every other callback behind it, so keep callback bodies small and push long work to a thread.

## Project structure

```text
project/
  meson.build                project('app', 'vala', 'c', version: ...)
  src/
    meson.build              executable(...) with sources, dependencies, vala_args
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

Three beginner mistakes, in order of how much time they cost. Committing the generated `.c` and `.h` files that `valac -C` produces and then editing them — they are build output, any fix there is erased at the next build. Hand-listing sources in `meson.build` and forgetting a new file — use `files()` so a missing symbol is a link error rather than a file nobody builds. And dropping a `.vapi` next to the sources and expecting `--pkg` to find it: bindings live in a directory passed with `--vapidir`, and `.ui`, gschema and icons must sit under `data/` or `gnome.compile_resources` never sees them.

## Toolchain

```bash
# toolchain and libraries (Debian/Ubuntu names)
sudo apt install valac meson ninja-build libgtk-4-dev libgee-0.8-dev
valac --version
valac --api-version

# one-shot builds
valac --pkg gtk4 src/main.vala -o build/app
valac --pkg gtk4 --pkg gee-0.8 --target-glib=2.76 src/*.vala -o build/app
valac -C --pkg gtk4 src/main.vala                  # emit main.c next to the source
valac --fatal-warnings --pkg gtk4 src/main.vala -o build/app
valac --disable-assert --pkg gtk4 src/main.vala -o build/app   # release builds

# Meson drives the real thing; dependencies resolve through pkg-config
meson setup build --buildtype=debug
meson setup build --buildtype=release
meson compile -C build
meson test -C build
meson install -C build

# lint
io.elementary.vala-lint src/
io.elementary.vala-lint --fix src/
io.elementary.vala-lint --generate-config >> vala-lint.conf
```

A `meson.build` for the same program, which is what you actually ship:

```meson
project('counter', 'vala', 'c', version: '0.1.0', meson_version: '>= 0.59')
gnome = import('gnome')

glib_dep = dependency('glib-2.0', version: '>= 2.76')
gtk_dep  = dependency('gtk4', version: '>= 4.10')
gee_dep  = dependency('gee-0.8')

sources = files('src/main.vala', 'src/Window.vala')

executable('counter', sources,
  dependencies: [glib_dep, gtk_dep, gee_dep],
  vala_args: ['--target-glib=2.76'],
  install: true)

test('counter', executable('test-counter', 'tests/test-counter.vala', 'src/Counter.vala',
  dependencies: [glib_dep]))
```

`--target-glib` in `vala_args` is the compatibility contract: without it, generated code calls APIs from your build machine's GLib and crashes or fails to link on an older runtime. Set it to the oldest version you support, and make the `dependency()` version constraint agree with it, or the two will drift apart.

Four commands cover day-to-day Meson work. `meson setup build --reconfigure` picks up a changed `meson.build` without losing the build directory; `meson setup --wipe build` throws the directory away and starts clean, which is what you want when a `dependency()` resolution has gone stale. `meson configure build` prints every option and its value, including the ones the project defined, and `meson configure build -Dwerror=true` sets one. `ninja -C build` is the fast path once the directory is configured — `meson compile -C build` is the same thing with nicer errors.

For a library that is not packaged, `--vapidir` plus a `dependency()` on the C side is the whole recipe: put `mylib.vapi` in `vapi/`, add `vala_args: ['--vapidir=' + meson.current_source_dir() + '/vapi']` and `dependencies: [declare_dependency(link_args: ['-lmylib'])]`. The `.vapi` describes the API to `valac`; the `dependency()` supplies the header path and the link line. Get one and not the other and you get either `Package 'mylib' not found` or an `undefined symbol` at link.

## GTK ecosystem and bindings

Vala has no standard library of its own beyond a thin layer over GLib. Everything else arrives as a binding: `.vapi` files describe a C library's API in Vala syntax, and `--pkg name` finds `name.vapi` on the search path and adds the matching pkg-config flags for the C side. Most `.vapi` files are generated from GObject Introspection `.gir` files, which is why `--pkg gtk4` works without anyone hand-writing GTK bindings.

- `--pkg gtk4` pulls GTK 4, `--pkg libadwaita-1` the GNOME adaptive widgets, `--pkg gee-0.8` the collection library, `--pkg gio-2.0` (implied by glib) the async and D-Bus layer, `--pkg libsoup-3.0` HTTP, `--pkg gstreamer-1.0` media.
- Bindings live in `/usr/share/vala*/vapi` and `/usr/share/gir-1.0`; `--vapidir dir` adds your own.
- The UI is a `.ui` file compiled into a GResource, and the widget binds it by template, not by hand:

```vala
[GtkTemplate (ui = "/org/example/Counter/ui/window.ui")]
public class Window : Gtk.ApplicationWindow {
    [GtkChild] private unowned Gtk.Label total_label;
    [GtkChild] private unowned Gtk.Button reset_button;

    construct {
        reset_button.clicked.connect (() => {
            total_label.label = "0";
        });
    }
}
```

`[GtkChild]` fields must be `unowned` — the template owns them, and a strong reference creates a cycle that keeps the window alive. The id in the `.ui` file is what binds, so a typo gives a runtime `Gtk-CRITICAL` at first use rather than a compile error, which is why the debugging section leads with `G_DEBUG=fatal-criticals`.

Modern GTK lists use a model and a factory rather than building rows: `Gtk.ListView` with a `Gio.ListStore` of your objects and a `Gtk.SignalListItemFactory` that binds an existing row on `setup` and updates it on `bind`. That recycling is the single biggest UI performance lever in a GTK 4 application.

## Interop and FFI

Calling C is the normal case, not an escape hatch. A hand-written binding for a library without a GIR is a small `.vapi` file:

```vala
[CCode (cheader_filename = "mylib.h", lower_case_cprefix = "mylib_")]
namespace MyLib {
    [CCode (cname = "mylib_open", simple_generics = false)]
    public int open_file (string path);

    public size_t read_chunk (int handle, uint8[] buffer);
}
```

With `lower_case_cprefix = "mylib_"`, `MyLib.open_file` maps to `mylib_open_file` unless `cname` overrides it. `cheader_filename` is what `valac` puts in the generated `#include`, so the header must be on the include path and its library in the link line. `uint8[]` without a length is a `(buffer, length)` pair in C — Vala passes both, which is why array parameters in bindings need `[CCode (array_length = false)]` when the C function does not take a length.

Going the other way, Vala can produce a C library plus bindings for other Vala code:

```bash
valac --library=mylib --header=mylib.h --vapi=mylib.vapi \
      --pkg glib-2.0 mylib/*.vala
```

That emits `mylib.c`, `mylib.h` and `mylib.vapi`: a normal GObject header usable from C, and a `.vapi` that gives downstream Vala projects type checking. Add `-X -fPIC --shared` (or Meson `shared_library()`) for a `.so`.

For other languages, run `g-ir-scanner` over the header to produce a `.gir`, and Python, JavaScript, Rust and C# get bindings from it. That is the whole reason Vala's async methods are compiled to `*_async`/`*_finish` pairs: it is the GIO idiom, so the introspection layer exposes it correctly everywhere.

## Collections and data handling

Two collection libraries ship with every Vala project and they are not interchangeable: `Gee` (libgee, generic, reference-counted, `--pkg gee-0.8`) and the GLib containers (`GLib.HashTable`, `GLib.List`, `GLib.Array`, `GLib.PtrArray`). Gee is what you want for application code; the GLib ones are what C libraries hand you across a binding, and converting at the boundary is cheaper than fighting them.

```vala
var counts = new Gee.HashMap<string, int> ();
foreach (var word in text.split (" ")) {
    counts.set (word, counts.has (word) ? counts.get (word) + 1 : 1);
}

foreach (var entry in counts.entries) {
    stdout.printf ("%-12s %d\n", entry.key, entry.value);
}

// Sort by value descending, then key: Gee.List.sort takes a comparator.
var ranked = new Gee.ArrayList<string>.wrap (counts.keys.to_array ());
ranked.sort ((a, b) => {
    int d = counts.get (b) - counts.get (a);
    return d != 0 ? d : a.collate (b);
});
```

`Gee.Map` also accepts index syntax (`counts[word]`), which Vala maps onto `get`/`set`. On an absent key, `set` inserts and `get` returns the type's zero value (`0`, `null`, `false`) rather than throwing, which is why the `has` test is there. `Gee.HashMap` needs `hash ()` and `equal_to ()` for a custom key type — without them you get a compile error, not a silent miss, which is one of the few places Vala is kinder than its reputation:

```vala
public class Key : Object {
    public string tenant { get; construct; }
    public string id { get; construct; }

    public override uint hash () { return "%s/%s".printf (tenant, id).hash (); }
    public override bool equal_to (Object other) {
        var o = other as Key;
        return o != null && o.tenant == tenant && o.id == id;
    }
}
```

Boxing is the cost to know about. A `Gee.ArrayList<int>` stores boxed values — each element is a heap allocation plus a `GValue` round-trip in the worst case — so an array of a million ints is roughly an order of magnitude heavier than `GenericArray<int>` or a plain `int[]`. Use `Gee` for objects and `GenericArray` or `int[]` for numeric bulk:

```vala
var samples = new GenericArray<double> ();
samples.add (0.5);                     // no boxing: contiguous storage
double sum = 0;
for (int i = 0; i < samples.length; i++) sum += samples[i];
```

`GenericArray` grows geometrically and has `length`, index access and `sort`; it has no `remove` in the middle, which is the trade for contiguity.

JSON arrives through json-glib (`--pkg json-glib-1.0`), and the API is node-based, so every read can fail and every read returns a borrowed node:

```vala
var parser = new Json.Parser ();
try {
    parser.load_from_data (text, -1);
} catch (Error e) {
    stderr.printf ("bad json: %s\n", e.message);
    return;
}

var root = parser.get_root ().get_object ();
string id = root.get_string_member ("id");
var items = root.get_array_member ("items");
for (int i = 0; i < items.get_length (); i++) {
    var obj = items.get_object_element (i);
    if (obj.has_member ("total")) {
        double total = obj.get_double_member ("total");
    }
}
```

`get_string_member` on a missing or wrong-typed member raises a `Json-CRITICAL` and returns null, which under `G_DEBUG=fatal-criticals` is a crash and in release is a null string three frames later — check `has_member` and `get_node_type` when the input is not yours.

For `GVariant` — D-Bus payloads, GSettings values, `.desktop`-style serialised state — the constructors are explicit and the type string is the contract:

```vala
var v = new Variant ("(si)", "alpha", 3);
string name; int n;
v.get ("(si)", out name, out n);

var dict = new VariantDict (null);
dict.insert_value ("retries", new Variant.int32 (5));
Variant packed = dict.end ();
```

Getting the type string wrong is a `GLib-CRITICAL` at unpack time, not a compile error, so keep the format string next to the code that builds the variant and test the round-trip.

## Settings, resources and translations

The three things that make a Vala application look like a GNOME application rather than a demo, and each one has a build step that is easy to forget.

**GSettings** is the configuration store: a compiled schema in `glib-2.0/schemas`, typed keys, and change notification for free.

```xml
<!-- data/app.gschema.xml -->
<schemalist>
  <schema id="org.example.Counter" path="/org/example/Counter/">
    <key name="window-width" type="i">
      <default>800</default>
      <summary>Initial window width</summary>
    </key>
    <key name="last-file" type="s">
      <default>''</default>
    </key>
  </schema>
</schemalist>
```

```vala
var settings = new Settings ("org.example.Counter");
int width = settings.get_int ("window-width");

// Two-way binding: the property and the key stay in sync, no handler needed.
settings.bind ("window-width", this, "default-width", SettingsBindFlags.DEFAULT);

// One-way: react to a change without writing back.
settings.changed["last-file"].connect (() => {
    open (settings.get_string ("last-file"));
});
```

`settings.bind` writes to disk on every property change, which for a window width resized by dragging is a lot of dconf traffic; `SettingsBindFlags.GET` makes it read-only, and `SettingsBindFlags.NO_SENSITIVITY` avoids touching the widget's sensitivity. For anything driven by a slider, bind `GET` and write once on release.

The build side, in `data/meson.build`:

```meson
gnome = import('gnome')
gnome.compile_schemas()
install_data('app.gschema.xml',
  install_dir: get_option('datadir') / 'glib-2.0' / 'schemas')
```

Without the `install_data`, the schema is not installed and `new Settings (...)` aborts at startup with `Settings schema 'org.example.Counter' is not installed`. For a build tree you also need `glib-compile-schemas build/data` in the environment, which is what `meson devenv` sets up for you.

**GResource** packs the `.ui` files, icons, CSS and any data file into the binary, so nothing is loaded from a path at run time:

```xml
<!-- data/app.gresource.xml -->
<gresources>
  <gresource prefix="/org/example/Counter">
    <file preprocess="xml-stripblanks">ui/window.ui</file>
    <file>style.css</file>
  </gresource>
</gresources>
```

```meson
resources = gnome.compile_resources('counter', 'app.gresource.xml',
  source_dir: '.',
  c_name: 'counter')
executable('counter', sources + resources, dependencies: [...])
```

The prefix plus the relative path is the resource path, so `ui/window.ui` under prefix `/org/example/Counter` is `/org/example/Counter/ui/window.ui` — exactly the string `[GtkTemplate (ui = "...")]` needs. A mismatch there is a runtime `Gtk-CRITICAL` at first window construction, which is why `G_DEBUG=fatal-criticals` in the test suite turns it into a build failure.

Reading a packed file at run time:

```vala
var stream = resources_open_stream ("/org/example/Counter/style.css", ResourceLookupFlags.NONE);
var text = new DataInputStream (stream).read_upto ("", 65536, null);
```

**Translations** go through gettext, and the `i18n` Meson module does the plumbing:

```meson
i18n = import('i18n')
i18n.gettext('counter')          # reads po/POTFILES, builds .mo files
subdir('po')
```

```vala
int main (string[] args) {
    Intl.setlocale (LocaleCategory.ALL, "");
    Intl.bindtextdomain (Config.GETTEXT_PACKAGE, Config.LOCALEDIR);
    Intl.bind_textdomain_codeset (Config.GETTEXT_PACKAGE, "UTF-8");
    Intl.textdomain (Config.GETTEXT_PACKAGE);
    ...
}
```

`Intl.setlocale` before any string is translated, and the empty string means "whatever the environment says" — without it, the locale is `C` and every message comes back in English. In code, `_("Open file")` is the shorthand for `dgettext` against the current textdomain; use `ngettext ("%d file", "%d files", n)` for plurals, because the plural form differs by language and a `? :` on `n == 1` only works in English. `Config.GETTEXT_PACKAGE` is a generated header — `meson.add_project_arguments` with a `-D` or a `config.vapi`, whichever your template already uses.

`po/POTFILES` must list every source file with translatable strings, and it is the file everyone forgets: add a `.vala` and the strings in it silently stay untranslated until the next `ninja counter-pot` regenerates and someone notices the diff.

## Idioms that matter

- **Reference counting is the memory model.** Every strong assignment is a `ref`/`unref` pair, so `unowned` on a return type or parameter is a real performance decision, not decoration — and `weak` is only for breaking cycles.
- **Break cycles deliberately.** A parent holding a child strongly and a child pointing back must use `weak` for the back-reference, or neither is ever freed.
- **`async` is cooperative, not parallel.** It interleaves on the main loop, so it is right for waiting on I/O and wrong for CPU work; anything blocking inside an `async` method freezes the whole application.
- **Uncaught errors are only a warning from `valac`**, and the process aborts if the error reaches `main`. Build CI with `--fatal-warnings` so an unhandled `GLib.Error` fails the build instead of shipping.
- **Connect signals to a bound method where possible.** Vala then emits `g_signal_connect_object`, which disconnects the handler when the receiver is destroyed; a plain lambda capturing `this` is how use-after-free gets into GTK applications.
- **Vala properties are not fields.** A `get; set;` property goes through `g_object_get`/`g_object_set` and a `GValue` round-trip, so in a hot loop read a field or add a plain method.
- **Declare ownership on the boundary:** `owned` when you hand ownership out, `unowned` when you borrow, `(owned) x` to transfer explicitly. The generated C is the truth, and `valac -C` shows it.
- **`--target-glib` is a compatibility contract, not a tuning knob.** Without it, generated code calls APIs from the build machine's GLib and fails on an older runtime.
- **Use `construct { }` for property initialisation and signal connections**, so subclasses and `Object (...)` construction behave the same way.
- **`GtkTemplate` plus a `.ui` file is the supported way to build widgets.** Bind children with `[GtkChild]`, load once through the compiled resource, and stop constructing widget trees in code.
- **Strings are `char*` underneath.** `+` in a loop allocates each time; use `StringBuilder` or `string.joinv`, and `@"..."` templates for interpolation.
- **Chain up in `dispose`.** Every override calls `base.dispose ()` last, and every `dispose` is safe to run twice (null the handle, check before disconnecting).
- **Generics are not monomorphised.** `Gee.ArrayList<int>` boxes; for hot numeric data use `GenericArray<int>` or a plain array.

## Common tasks, with code

Reading a file line by line without slurping it, and handling the error path:

```vala
public int count_errors (string path) throws Error {
    var file = File.new_for_path (path);
    var stream = new DataInputStream (file.read ());
    int n = 0;
    string? line;
    while ((line = stream.read_line ()) != null) {
        if (line.contains ("ERROR")) {
            n++;
        }
    }
    return n;
}
```

An async HTTP fetch with a `Cancellable`, which is what a GTK app should do instead of blocking:

```vala
async string fetch (string url, Cancellable? cancellable = null) throws Error {
    var session = new Soup.Session ();
    var message = new Soup.Message ("GET", url);
    var bytes = yield session.send_and_read_async (message, Priority.DEFAULT, cancellable);
    return (string) bytes.get_data ();
}
```

Driving an async call from a plain `main`, which is where most first attempts hang:

```vala
int main (string[] args) {
    var loop = new MainLoop ();
    fetch.begin ("https://example.org", null, (obj, res) => {
        try {
            stdout.printf ("%s\n", fetch.end (res));
        } catch (Error e) {
            stderr.printf ("%s\n", e.message);
        }
        loop.quit ();
    });
    loop.run ();
    return 0;
}
```

There is no main loop unless you make one — `fetch.begin` alone does nothing observable, because `yield` needs a `MainContext` to resume on. `async main` (Vala 0.56 and later) removes the boilerplate; check the toolchain first.

Two file operations worth having memorised, because the naive versions lose data. Writing a config atomically: `file.replace_contents (bytes, null, false, REPLACE_DESTINATION, null, null)` writes to a temporary file in the same directory and renames it over the target, so a crash mid-write leaves the old file intact — `FileUtils.set_contents` truncates first and can leave a zero-byte config. And finding the right directory: `GLib.Environment.get_user_config_dir ()` (`~/.config`), `get_user_data_dir ()` (`~/.local/share`), `get_user_cache_dir ()` (`~/.cache`) all honour `XDG_*` and should be used instead of building `$HOME` paths by hand, which is how an application ends up writing into a read-only home on a sandboxed system.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Signal handler outliving its receiver | Crash or corruption when the emitter fires after the receiver died | Connect a bound method, or disconnect in `dispose` |
| Reference cycle through a signal or closure | Object never freed; memory grows with every window opened | Make the back-reference `weak`, or drop the handler in `dispose` |
| `async` method with no running main loop | The callback never runs; the program appears to hang or exit silently | `async main` or `new MainLoop ().run ()` |
| Blocking call inside an `async` method | UI freezes although the method "yields" | Move the work to a thread or use the async variant of the API |
| Unhandled error | `warning: unhandled error` at build, abort at run time | Wrap in `try`/`catch`; add `--fatal-warnings` to CI |
| Connecting the same signal twice | Handler runs twice; duplicated rows, double writes | Connect once, in `construct`, and guard with a stored handler id |
| No `--target-glib` | Works on the build machine, `undefined symbol` on older distros | `--target-glib=2.76` matching the `glib_dep` constraint |
| Missing `--pkg` | `Package 'gtk4' not found in specified vala API directories or GIR directories` | Add the `--pkg`, or the `dependency()` in `meson.build` |
| Editing the generated C | Fix disappears at the next build; the diff is noise | Fix the `.vala`; use `-C` only to read the C |
| Property access inside a tight loop | Much slower than the equivalent field read | Use a field or a plain getter method |
| Async operation never cancelled | Callback fires after the window closed, then crashes | Keep a `Cancellable` and cancel it in `dispose` |
| String `+` in a loop | Quadratic time and allocator churn | `StringBuilder` |
| `[GtkChild]` field declared without `unowned` | Window never freed after close | `private unowned Gtk.Label label;` |

## Debugging

Build with debug info (`meson setup build --buildtype=debug`, or `valac -g`) and run under `gdb ./build/src/app`. Because the code you wrote is not the code that runs, the most effective Vala-specific technique is to compile with `-C`, read the generated C for the function in question, and look for the missing `g_object_unref`, the extra `g_object_ref`, or the `g_signal_connect` that should have been `g_signal_connect_object`. Most Vala bugs are visible there in a way they are not in the Vala source.

GLib tells you more at run time if you make it fatal. `G_DEBUG=fatal-warnings` turns the first `g_warning` into a `SIGTRAP`, so you get a backtrace where the invariant broke instead of a hundred lines later; `G_DEBUG=fatal-criticals` does the same for `CRITICAL`. `G_MESSAGES_DEBUG=all` enables debug-level log domains, and `G_DEBUG=gc-friendly G_SLICE=always-malloc` makes valgrind's leak report meaningful instead of slice-allocator noise.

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
```

Three tells identify the usual culprit:

1. A `CRITICAL **: ...: assertion 'G_IS_OBJECT (object)' failed` followed by a crash — the object was already finalised, so you are holding a borrowed pointer whose owner died. Look for an `unowned` field or a signal connected without `connect_object`.
2. Memory that grows every time you open and close a window, with valgrind showing the objects still reachable rather than lost — a reference cycle. The fix is `weak` on the back-edge, not a manual `unref`.
3. A callback that never fires, or fires after the fact — there is no main loop running, or the operation was never cancelled. Check that `main` runs a loop and that every async start has a matching `Cancellable`.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `error: The name 'foo' does not exist in the context of 'Bar'` | The member is not on that type, or the class in scope is not the one you think | Check the type; a `using` or a wrong namespace is the usual cause |
| `error: Assignment: Cannot convert from 'double' to 'int'` | An implicit narrowing the compiler will not do | Convert explicitly with `(int) x` |
| `error: Package 'gtk4' not found in specified vala API directories or GIR directories` | The `--pkg` name has no `.vapi` on the search path | Install the `-dev` package, add `--pkg`, or point `--vapidir` at your bindings |
| `warning: unhandled error` | A throwing call was not wrapped; only a warning, but it aborts at run time | `try`/`catch` it, and add `--fatal-warnings` to CI |
| `error: 'x' is an ambiguous reference between 'A' and 'B'` | Two imported namespaces define the same name | Qualify it (`A.x`) |
| `GLib-GObject-CRITICAL **: assertion 'G_IS_OBJECT (object)' failed` | You used an object after it was finalised | Hold a strong reference, or check the ownership annotation |
| `Gtk-CRITICAL **: assertion 'GTK_IS_WIDGET (widget)' failed` | A widget pointer is stale or was never set by `[GtkChild]` | Verify the template id matches the `.ui` file, and that the object was not destroyed |
| `Segmentation fault` with a generated `.c` line in the backtrace | A double `unref` or a use-after-free in generated code | Read the generated C around that line and fix the ownership annotation |
| `undefined symbol: gtk_...` at run time on another machine | Generated code targeted a newer GLib/GTK than the runtime | Rebuild with `--target-glib` set to the oldest supported version |

## Testing and CI

GLib's test framework is built in, so a Vala project needs no test dependency beyond `glib-2.0`:

```vala
void test_add_accumulates () {
    var counter = new Counter ();
    counter.add (1);
    counter.add (2);
    assert (counter.total == 3);
}

void test_negative_throws () {
    var counter = new Counter ();
    try {
        counter.add (-1);
        assert_not_reached ();
    } catch (CounterError e) {
        assert (e is CounterError.NEGATIVE);
    }
}

int main (string[] args) {
    Test.init (ref args);
    Test.add_func ("/counter/add", test_add_accumulates);
    Test.add_func ("/counter/negative", test_negative_throws);
    return Test.run ();
}
```

The path convention (`/suite/case`) is what `-p /counter/*` filters on, and `Test.run ()` returns the exit status, so the test binary is CI-ready as-is. `meson test -C build` runs every registered `test()` and prints a summary; `meson test -C build --print-errorlogs` is what you want in CI. For TAP-consuming runners, `Test.run` can be initialised with `Test.init (ref args)` plus `G_TEST_OPTION_ISOLATE_DIRS` and the `--tap` argument.

```yaml
# .github/workflows/ci.yml
name: ci
on: [push, pull_request]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: apt-get update && apt-get install -y valac meson ninja-build libgtk-4-dev libgee-0.8-dev
      - run: meson setup build --buildtype=debug
      - run: meson compile -C build
      - run: meson test -C build --print-errorlogs
```

Add `-Dwerror=true` in `meson.build` (`add_project_arguments ('--fatal-warnings', language: 'vala')`) so a warning is a failed build, and run the suite under `G_DEBUG=fatal-criticals` so a GLib assertion in a test is a failure rather than a log line nobody reads.

## Performance

Cost lives in reference-count traffic, `GValue` round-trips, allocation, and anything on the main loop. Reading a `get; set;` property in a loop goes through `g_object_get` and boxes the value; string `+` allocates a new buffer per concatenation; a `Gee.ArrayList` of boxed structs allocates per element; and building GTK widgets per row instead of recycling them dominates everything else in a list view. Because `async` runs on the main loop, a single blocking call also shows up as "the whole app is slow".

Measure with `sysprof-cli` first — it understands GLib and the main loop, so it separates "the app is busy" from "the app is waiting" — then `perf record -g` for a flat CPU profile, and `valgrind --tool=callgrind` when you need instruction counts for a pure function. For a UI stall, `GTK_DEBUG=interactive` shows the widget tree — how you discover you built ten thousand rows.

```bash
sysprof-cli capture.syscap -- ./build/src/app
perf record -g ./build/src/app && perf report
valgrind --tool=callgrind ./build/src/app
```

Wins, in order:

1. Get work off the main loop: async I/O for waiting, a thread for CPU, results handed back through `Idle.add`.
2. Stop building widgets per item — use `Gtk.ListView`/`ColumnView` with a `ListModel` and a factory that recycles rows.
3. Replace property reads in hot loops with field reads or plain methods, removing the `GValue` round-trip.
4. Return `unowned` from accessors that do not transfer ownership, and avoid needless strong references in locals.
5. Build strings with `StringBuilder`; format once, not per element.
6. Build release properly: `meson setup build --buildtype=release`, and pass optimisation through to the C compiler (`-X -O2`), which is where the real code generation happens.

The optimisation that is a waste of time: hand-tuning the generated C, or chasing `--enable-checking` overhead, when the profile shows the time going into `g_object_get`/`g_object_set` round-trips or into re-creating widgets. The generated C is build output — any improvement there is thrown away, and the equivalent Vala change (read the field, recycle the row) is both faster and durable.

## Security

- **Signal handlers connected without an owning reference.** If the emitter outlives the receiver, the handler runs against freed memory — a use-after-free reachable from any UI event. Connect bound methods so the connection dies with the receiver, and disconnect in `dispose`.
- **Format-string injection.** `stdout.printf (user_string)` treats the input as a format string and reads arguments off the stack. Always `printf ("%s", user_string)`, and prefer `print` for plain output.
- **Unhandled errors treated as impossible.** Because `valac` only warns, a failure path can reach `main` and abort the process; in a service that is a denial of service, and in a parser it can skip validation entirely.
- **Shell and path injection.** `Process.spawn_command_line_sync` and unvalidated paths from `GLib.File` or URI input are the two standard routes: build argument vectors instead of command lines, and canonicalise and confine paths before opening them.
- **Over-exported D-Bus interfaces.** A class registered on the bus exports every public property and method it declares, including ones you meant to keep internal; mark properties `private`/`internal` or use `construct-only` deliberately.
- **Deserialising untrusted `GLib.Variant` or JSON without checking type and size first.** A wrong variant type raises a critical, and an unchecked length becomes an allocation. Validate the signature and bound every size.
- **`assert` as validation.** `--disable-assert` compiles every assert out of release builds, so a check guarding a buffer is simply gone. Throw a `GLib.Error` instead.

## Review checklist

1. Every `async` method is reachable from a running main loop, and every async start has a `Cancellable` cancelled in `dispose`.
2. No blocking call on the main loop; CPU work is in a thread and results return through `Idle.add`.
3. Signal connections use bound methods (or are explicitly disconnected), and `dispose` nulls the handler id before disconnecting.
4. Back-references in a parent/child pair are `weak`; no new strong cycle is introduced.
5. `owned`/`unowned`/`weak` annotations are deliberate, and every `dispose` override chains up with `base.dispose ()`.
6. Every throwing call is inside a `try`/`catch` or the method declares `throws`; CI builds with `--fatal-warnings`.
7. `--target-glib` (or the meson `glib_dep` constraint) matches the oldest runtime the project supports.
8. No generated `.c`/`.h` in the diff, and `meson.build` uses `files()` rather than a hand-written source list.
9. New `.ui` files and gschema are registered in `data/` and reachable through the compiled resource bundle.
10. Property reads inside loops are replaced by field access, and string building in loops uses `StringBuilder`.
11. `io.elementary.vala-lint src/` is clean, and no `// vala-lint=skip-file` was added to silence it.
12. No `assert` is guarding input validation, and no `printf` receives an untrusted format string.

## Primary sources and version checks

- [Vala documentation](https://docs.vala.dev/)
- [Vala API reference (valadoc)](https://valadoc.org/)
- [Vala compiler source and release notes](https://gitlab.gnome.org/GNOME/vala)
- [GTK documentation](https://docs.gtk.org/)
- [GLib documentation](https://docs.gtk.org/glib/)
- [GObject documentation](https://docs.gtk.org/gobject/)
- [Meson build system reference](https://mesonbuild.com/Reference-manual.html)
