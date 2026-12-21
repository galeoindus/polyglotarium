# Dart / Flutter

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Class-based OOP with mixins, plus declarative widget UI. Static, sound null safety, nominal types with implicit interfaces; Dart 3 adds patterns, records, sealed classes |
| Runtime or VM | Dart VM with JIT in debug; AOT native code in release; web compiles to JavaScript or Wasm. Flutter renders through the Impeller engine (Skia remains on web) |
| Package and build tool | pub (`pubspec.yaml`, `flutter pub get`); `flutter build` drives Gradle on Android and Xcode/SwiftPM on iOS |
| Test runner | `flutter test` (package:test + flutter_test) for unit and widget tests; `integration_test` on device or emulator |
| Linter | `dart analyze` driven by `analysis_options.yaml` with `package:flutter_lints` |
| Formatter | `dart format` (no configuration; the style is fixed) |
| Debugger | Dart DevTools plus the IDE debugger; `flutter run --start-paused` to attach before `main` |
| Profiler | DevTools Performance and Memory tabs on a `--profile` build; `flutter build --analyze-size` for app size |

## Snapshot

Dart is statically typed with sound null safety: `String` and `String?` are different types and the analyzer proves every dereference. Memory is a tracing garbage collector, so leaks come from listeners, controllers and streams that were never cancelled, not from reference cycles. Concurrency is single-threaded by design — one event loop per isolate, `async`/`await` over futures, and true parallelism only by spawning isolates, which do not share memory and pass messages by copy. Flutter is a tree of immutable widgets rebuilt from state; the framework diffs that tree, and most "Flutter bugs" are rebuild, identity or disposal bugs rather than language bugs. You build AOT for release and JIT for hot reload, and today the stack is used for Android and iOS apps, web, desktop, and embedded/automotive surfaces — with a strong presence in Indian fintech, e-commerce and enterprise apps that need one codebase across platforms.

## Project structure

```
my_app/
  pubspec.yaml                deps, SDK constraint, assets, fonts, build hooks
  pubspec.lock                committed for apps, not for published packages
  analysis_options.yaml       lints + analyzer strictness: the real quality gate
  lib/
    main.dart                 runApp() and error handlers only
    app.dart                  MaterialApp/theme/router wiring
    features/<feature>/
      data/                   API client, DTOs, repository implementations
      domain/                 entities, repository interfaces, use cases
      presentation/           widgets, pages, state notifiers
    core/                     http client, failures/result type, extensions, constants
    l10n/                     .arb files and generated localisations
  test/                       unit + widget tests, mirrors lib/ layout
  integration_test/           end-to-end tests that need a device
  android/ ios/ web/          platform shells: generated, edit surgically
  assets/                     images, fonts — must be declared in pubspec.yaml
```

Beginners put networking, JSON parsing and business rules directly in `build()` or in a `StatefulWidget`, which makes them re-run on every frame and impossible to unit test. They also flatten the app into `lib/screens/` and `lib/models/` so a feature's UI and its data code drift apart, and they put tests beside the source instead of under `test/`, which means `flutter test` never finds them. Assets that are not declared in `pubspec.yaml`, and hand-edited `build.gradle`/`Info.plist` changes that a regeneration later wipes, are the other two classics.

## Toolchain

```bash
# Create projects
flutter create --org com.example --platforms=android,ios my_app
flutter create --template=package my_pkg        # pure Dart package
flutter create --template=plugin my_plugin      # plugin with native code
flutter create --platforms=web .                # add a platform to an existing app

# Dependencies
flutter pub get
flutter pub add http
flutter pub add "dev:integration_test:{sdk: flutter}"
flutter pub outdated
flutter pub upgrade --major-versions
flutter pub deps

# Run
flutter devices
flutter run -d chrome
flutter run --profile          # measure only in profile or release
flutter run --start-paused     # wait for the debugger before main()

# Build and package
flutter build apk --release --split-per-abi
flutter build appbundle --release
flutter build ipa --release --obfuscate --split-debug-info=build/symbols
flutter build web --wasm
flutter build appbundle --analyze-size
dart compile exe bin/main.dart        # standalone Dart CLI binary

# Test
flutter test
flutter test test/features/cart/cart_test.dart
flutter test --name "applies discount"
flutter test --coverage
flutter test --update-goldens
flutter test integration_test/app_test.dart -d <device>
flutter drive --driver=test_driver/integration_test.dart --target=integration_test/app_test.dart

# Lint, format, type-check
flutter analyze
dart analyze --fatal-infos
dart fix --dry-run
dart fix --apply
dart format .
dart format --set-exit-if-changed lib test      # CI gate

# Codegen (json_serializable, freezed, riverpod_generator)
dart run build_runner build --delete-conflicting-outputs
dart run build_runner watch --delete-conflicting-outputs

# Localisation
flutter gen-l10n

# Debug
dart devtools
flutter logs
flutter run --verbose
flutter run --profile --trace-startup
flutter clean && flutter pub get
```

## Idioms that matter

- **`const` on every widget that can be const.** Constant widgets are canonicalised and their subtrees are skipped during rebuild, so a missing `const` is a per-frame cost, not a style nit.
- **`build()` must be pure and cheap.** No I/O, no `DateTime.now()`, no controller or subscription creation inside it — it runs many times per second and any side effect runs with it.
- **Keep state above the widgets that read it; `setState` only for ephemeral, widget-local state.** Hoisting state is what lets two widgets agree; `setState` at the root rebuilds everything below it.
- **Give list children stable keys when the list can reorder, insert or filter.** `ValueKey(item.id)` preserves element state across moves; `GlobalKey` is expensive and breaks `const`, so reserve it for reparenting.
- **Dispose everything you create: controllers, `StreamSubscription`s, `FocusNode`s, `Timer`s, `AnimationController`s.** The GC reclaims Dart objects but not the native resources and listener registrations behind them.
- **`!` is a claim the analyzer cannot check; prefer `?.`, `??`, or pattern matching (`if (x case final v?)`).** A null check that fails at runtime is a crash in production and a passing build.
- **Use Dart 3 sealed hierarchies for screen state and switch exhaustively.** `sealed class State` plus `switch` without `default` makes adding a case a compile error everywhere it must be handled.
- **CPU work belongs in an isolate (`Isolate.run`, `compute`), not in a microtask.** `await` yields to the event loop but does not free the UI thread; only another isolate does.
- **Every `Future` is awaited or explicitly handled.** An unawaited future swallows its error and races the code after it; `unawaited(...)` is for fire-and-forget where you have attached a handler.
- **A `BuildContext` is only valid while mounted.** After any `await`, check `context.mounted` (or capture the `Navigator`/`ScaffoldMessenger` before the await) instead of touching context.
- **Narrow `MediaQuery` reads.** `MediaQuery.sizeOf(context)` rebuilds only on size changes, whereas `MediaQuery.of(context)` rebuilds on every inset change, including the keyboard.
- **Model money as integer minor units, and inject a clock.** `double` drifts, and `DateTime.now()` inside logic makes tests flaky and timezone-dependent.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `!` on a nullable | `Null check operator used on a null value` at runtime | `?.`, `??`, explicit null branch, or a non-nullable model |
| `setState`/context use after an `await` | `setState() called after dispose`, or navigation on a dead context | `if (!mounted) return;` after every await; capture `Navigator` first |
| Missing keys in dynamic lists | Wrong row keeps state after reorder; text fields swap values | `ValueKey(item.id)` on each child |
| Undisposed controllers/subscriptions | Memory and CPU grow per navigation; duplicate stream events | `dispose()` overrides; cancel in `deactivate`/`dispose` |
| Rebuild storms | Jank, high CPU while idle | `const` children, narrow `watch` scope, `ValueListenableBuilder`/`Selector`, split widgets |
| Heavy work in `build` | Frame drops that scale with list length | Move to `initState`, a notifier, or a repository; cache results |
| CPU work on the UI isolate | Frozen UI during parse/encrypt/image processing | `Isolate.run`/`compute` with sendable data |
| Unawaited future | Silent failure, race, "works on my machine" | `await`, or `unawaited()` with a `.catchError` |
| Mutating a model in place | UI does not rebuild: same instance, equal state | Immutable model + `copyWith`, or a new list instance |
| `late` field never initialised | `LateInitializationError` on first read | Initialise in `initState`, or make it nullable |
| `Column`/`ListView` inside a scrollable | `RenderFlex overflowed`, or unbounded-height exception | `Expanded`/`Flexible`, `shrinkWrap`, or slivers with bounded constraints |
| Unbounded image decode | OOM or jank in image grids | `Image` with `cacheWidth`, `ResizeImage`, or a caching package |
| `double` money | Rounding errors in totals | Integer paise/cents, or `Decimal` package |
| `DateTime.now()` in logic | Flaky tests, wrong day for other timezones | Inject a clock; store UTC, format in local time |
| `static`/global mutable state | Hot reload shows new code with old state; bug vanishes on restart | Pass state explicitly; reset on restart when debugging |
| Inherited widget read in `initState` | `dependOnInheritedWidgetOfExactType` error | Read in `didChangeDependencies`, or use a post-frame callback |
| Platform channel from a background isolate | `MissingPluginException` or silent no-op | `BackgroundIsolateBinaryMessenger.ensureInitialized(token)` with a root isolate token |
| Layout from `MediaQuery.size` | Wrong layout in split screen, foldables, web | `LayoutBuilder` constraints instead of screen size |

## Debugging

`flutter run` attaches the VM service; open DevTools (`dart devtools`, or the link printed on run) for the widget inspector, performance timeline, memory and network views. Breakpoints in VS Code or Android Studio work normally; `flutter run --start-paused` stops before `main()` so you can set them before anything executes.

```bash
flutter run --profile                       # then DevTools > Performance
flutter run --start-paused                  # attach debugger before main()
flutter logs                                # device logs, including native crashes
flutter run --verbose                       # build/toolchain failures
flutter analyze                             # most null-safety and async-gap bugs, statically
flutter run --profile --trace-startup       # where launch time goes
flutter build appbundle --analyze-size      # what is actually in the binary
```

Inside the app, `debugDumpApp()` prints the widget tree and `debugDumpRenderTree()` the layout tree with constraints and sizes; `debugPrint` is throttled and safe for logs where `print` can flood. Install `FlutterError.onError` and `PlatformDispatcher.instance.onError` (inside `runZonedGuarded`) so release builds report instead of silently showing a grey box, and override `ErrorWidget.builder` in debug to see the exception inline.

A Dart stack trace reads top-down from the throw site; the useful part is the first frame in your own `lib/` code, not the framework frames above it. `setState() called during build` names the offending widget in the trace, and an async error trace ends at the `await` that resumed, so the cause is usually one frame earlier.

Three tells that identify the usual culprit: a yellow-and-black overflow banner states the exact pixel overflow, so the bug is a constraint (unbounded child in a `Row`/`Column`), not a font size; a bug that disappears on hot reload but returns after a cold start is `static` or `late` state; and CPU that stays high while the screen is idle is a rebuild loop, visible immediately in DevTools' "Track widget builds".

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Null check operator used on a null value` | A `!` hit null | Replace with `?.`/`??`; find the upstream source that can be null |
| `type 'Null' is not a subtype of type 'String' in type cast` | JSON field missing or renamed | Parse with `as String?` and explicit defaults, or a generated model |
| `setState() called after dispose()` | Async callback landed after the widget died | `if (!mounted) return;` before `setState` |
| `setState() or markNeedsBuild() called during build` | State mutated synchronously while the tree is building | Schedule with `addPostFrameCallback`, or notify after the frame |
| `A RenderFlex overflowed by N pixels on the right` | Child does not fit the available width | `Expanded`/`Flexible`, `Wrap`, or a scrollable |
| `Vertical viewport was given unbounded height` | A `ListView` inside an unbounded parent | `Expanded`, `shrinkWrap: true`, or `CustomScrollView` |
| `No Directionality widget found` | Widget rendered outside a `MaterialApp`/`Directionality` | Wrap in `MaterialApp`, or pump the full app in the test |
| `LateInitializationError: Field 'x' has not been initialized` | `late` read before assignment | Initialise in `initState`, or drop `late` |
| `MissingPluginException(No implementation found for method …)` | Plugin missing for this platform, or wrong isolate | `flutter clean`, reinstall the app, check platform support, init the isolate messenger |
| `Bad state: Cannot add new events after calling close` | Emitting on a closed `StreamController` | Guard with `isClosed`, or cancel the source before closing |
| `Concurrent modification during iteration` | List/map mutated while iterating | Iterate a copy: `for (final x in items.toList())` |
| `Unhandled Exception: …` with no app frames | Awaited future nobody caught | `await` it, or attach a handler; add a global error handler |
| `SocketException: Failed host lookup` | No network, or missing `INTERNET` permission | Check connectivity; declare the permission in the manifest |
| `Cannot use BuildContext across async gaps` (lint) | Context touched after an await | Check `context.mounted`; capture the dependency before awaiting |

## Performance

Cost sits in widget rebuilds, layout of unbounded lists, image decode, platform-view composition, and JSON or crypto on the main isolate. Never measure in debug mode — debug builds are JIT, unoptimised and several times slower, so a "performance problem" seen there usually is not one. Profile with DevTools on a `--profile` build of a release-mode binary.

Wins in order:

1. Stop rebuilding more than necessary: `const` subtrees, split large widgets, scope notifiers to the smallest subtree, avoid `MediaQuery.of` deep in the tree.
2. Fix the list: `ListView.builder`/slivers instead of a `Column` of all children, correct `itemExtent` where rows are uniform, and lazy image loading.
3. Decode images at display size (`cacheWidth`/`ResizeImage`) and cache them; full-resolution decode is the single most common source of memory spikes and scroll jank.
4. Move CPU work off the UI isolate: JSON parsing of large payloads, encryption, image processing via `Isolate.run`.
5. Reduce tree depth and layout passes; `LayoutBuilder`/`CustomMultiChildLayout` beat nested `Row`s of `Expanded`s for complex grids.
6. Use `RepaintBoundary` around subtrees that animate independently — but only where a repaint is genuinely expensive.
7. Trim startup: defer initialisation off `main`, avoid synchronous work before `runApp`, and check `--trace-startup`.
8. Ship smaller: `--split-debug-info` with `--obfuscate`, `--split-per-abi`, tree-shake icons, and read `--analyze-size` before adding another package.

The optimisation that wastes time: adding `const` and `RepaintBoundary` everywhere as a reflex, or hunting shader-compilation jank. Impeller precompiles shaders at build time, so the shader warm-up workarounds of the Skia era are obsolete on iOS and on Android 10+.

## Security

- **Secrets compiled into the app.** Anything in `--dart-define`, a Dart string, or `pubspec` assets is recoverable from the APK/IPA. Keep API keys server-side; treat the client as public.
- **Plaintext local storage.** `shared_preferences`, a plain SQLite file, or a JSON file in the app directory is readable on a rooted/jailbroken device and in backups. Use `flutter_secure_storage` (Keychain/Keystore) for tokens, and set `android:allowBackup="false"` or exclude the files.
- **Disabled or broken TLS validation.** A `badCertificateCallback` that returns `true`, an `HttpClient` with `badCertificateCallback` set in production, or cleartext traffic enabled (`usesCleartextTraffic="true"`, `NSAllowsArbitraryLoads`) removes transport security entirely. Pin the certificate or public key, and fail closed on mismatch.
- **Unvalidated WebView content and JS bridges.** `JavaScriptChannel`/`addJavaScriptChannel` plus `loadRequest` of a URL from a push notification or deep link gives any page native capabilities. Allowlist hosts, disable JS where not needed, and never pass user data into `runJavaScript` unescaped.
- **Unexported-safe Android components and deep links.** Activities, receivers or services with `android:exported="true"` and no permission check let other apps invoke them; unvalidated `myapp://` deep-link parameters enable token or amount injection. Set `exported="false"` unless required, verify App Links with `autoVerify`, and validate every parameter server-side.
- **Sensitive data leaking through logs, clipboard and screenshots.** `print` of tokens ends up in logcat/Console; the app-switcher thumbnail and screenshots capture sensitive screens. Strip logs in release, add `FLAG_SECURE` on Android for sensitive screens, and avoid copying secrets to the clipboard.
- **No tamper signal on high-value flows.** A debugger attached, a rooted device or a repackaged APK can bypass client-side checks. Enforce limits server-side, and treat root/jailbreak detection as a signal that raises friction, never as the control itself.
- **Dependency risk.** Flutter apps routinely pull dozens of transitive packages with native code. Pin versions, review new plugins, and run `flutter pub outdated` in CI so an abandoned package is a decision rather than a surprise.

## Review checklist

1. No `!` in production paths; every nullable has a handled branch.
2. `mounted`/`context.mounted` checked after every `await` that touches state, context or navigation.
3. Every controller, subscription, timer and focus node has a matching `dispose`.
4. List children that can reorder have stable `ValueKey`s.
5. `build()` contains no I/O, no object construction that belongs in `initState`, and no `DateTime.now()`.
6. CPU-heavy work goes through `Isolate.run`/`compute`, not the UI isolate.
7. State is hoisted to the smallest shared owner; `setState` is not called at the root for leaf changes.
8. Models are immutable with `copyWith`; money is integer minor units.
9. No secrets, tokens or debug endpoints in the diff; no `print` of sensitive data.
10. `flutter analyze` and `dart format --set-exit-if-changed` pass with no new ignores.
11. New behaviour has a widget or unit test, and state transitions are tested, not just rendering.
12. Release build verified (`flutter build appbundle --release`) when platform config, plugins or assets changed.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://dart.dev/guides](https://dart.dev/guides)
- [https://docs.flutter.dev/](https://docs.flutter.dev/)
