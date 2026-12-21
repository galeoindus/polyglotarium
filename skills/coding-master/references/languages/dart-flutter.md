# Dart / Flutter

## Snapshot
Statically typed, sound null safety (`String?`), single-threaded event loop with isolates for parallelism, compiled (AOT/JIT). Flutter is a widget tree with immutable widgets and a rebuild model — most bugs are state or rebuild bugs, not language bugs.

## Commands
```bash
dart pub get
dart run bin/main.dart
dart test
dart analyze            # treat as a gate
dart format .
flutter pub get && flutter run
flutter test
flutter test --coverage
flutter build apk --release
flutter doctor -v
flutter run --profile   # then DevTools for performance
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| `!` on a nullable | `Null check operator used on a null value` | `?.`, `??`, `if (x != null)` |
| `late` variable not initialised | `LateInitializationError` | initialise in `initState`, or make it nullable |
| `setState` after dispose | "setState() called after dispose()" | `if (!mounted) return;` |
| Mutable list shared between widgets | unexpected rebuilds / no rebuild | new list instances, immutable models |
| `Future` not awaited | race, unhandled error | `await`, or `unawaited()` with a handler |
| Heavy work in `build` | jank | move to `initState`, a service, or an isolate |
| Missing `key` in a list | wrong widget reuse, state attached to the wrong row | `ValueKey(item.id)` |
| Blocking the UI isolate | frozen UI | `compute()`/`Isolate.run` for CPU work |
| `BuildContext` used across an async gap | "don't use BuildContext across async gaps" | check `mounted`, capture what you need before the await |
| JSON cast without checks | `type 'Null' is not a subtype of type 'String'` | `as String?` + explicit defaults, or a codegen model |
| `double` for money | rounding | integer minor units |
| `DateTime.now()` in tests | flaky | inject a clock |

## Debugging
`flutter run` with DevTools: widget inspector for layout, performance overlay (`--profile`), memory tab for leaks, network tab for requests. `debugPrint` in Flutter (not `print` — it is throttled). Breakpoints in VS Code/Android Studio work normally. `flutter analyze` catches most null-safety mistakes before running. For layout overflow ("A RenderFlex overflowed by N pixels"), read the exact pixel amount and fix the constraint, not the text size.

## Error decoder
`RenderFlex overflowed` → an unbounded child in a Row/Column; wrap in `Expanded`/`Flexible`. `setState() called after dispose` → guard with `mounted`. `Null check operator used on a null value` → the `!`. `No Directionality widget found` → wrap in `MaterialApp`/`Directionality`. Full table: `../core/error-message-decoder.md`.

## Review checklist
1. No `!` without a proof of non-nullness.
2. `mounted` checked after every `await` that touches `BuildContext`/`setState`.
3. Keys on list items that can reorder.
4. No heavy work in `build`.
5. Isolates for CPU-bound work.
6. `dart analyze` clean; `dart format` applied.
7. Models immutable; JSON parsing validated.
8. Tests cover state transitions, not just widget rendering.
