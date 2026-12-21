# Vala

## Snapshot
C#-like syntax compiled to C, with GObject/GLib as the runtime: signals, properties, reference counting, `async` with a main loop. Used for GNOME applications. The generated C is what actually runs, which is where the surprises live.

## Commands
```bash
valac --pkg gtk4 main.vala -o app
meson setup build && ninja -C build && meson test -C build
valac -C main.vala            # inspect the generated C — the fastest way to understand a bug
gdb ./app
```

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Reference cycle on a signal handler | object never freed | disconnect in `dispose`, or use a weak reference |
| `async` without a main loop | the callback never runs | run `MainLoop` (or `Gtk.Application`) |
| Blocking call in an `async` method | UI freeze | do the work in a thread, then return |
| Ownership mismatch (`owned`/`unowned`) | double free or leak | declare ownership explicitly; `unowned` for borrowed refs |
| Missing `try/catch` around a throwing call | process abort | handle the `Error` |
| Signal connected twice | handler runs twice | connect once, in `construct` |
| C-side pointer misuse | segfault in generated code | read the generated C and check the ref count |
| GTK object used after destroy | crash | null-check and use `GLib.Object` lifetime hooks |

## Debugging
`valac -C` then read the C: most Vala bugs are visible as a missing `g_object_unref` or a wrong ownership annotation. `G_DEBUG=fatal-warnings` turns GLib warnings into aborts at the first sign of trouble. `gdb` works on the binary; `G_DEBUG=gc-friendly G_SLICE=always-malloc valgrind ./app` finds the leaks. `GLib.Log` with a domain for structured output.

## Review checklist
1. Signal handlers disconnected; no cycles through closures.
2. Every `async` method reachable from a running main loop.
3. `owned`/`unowned` annotations deliberate.
4. Every throwing call handled.
5. No blocking work on the main loop.
6. Build with `G_DEBUG=fatal-warnings` clean.
