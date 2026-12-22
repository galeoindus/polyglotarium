# Dart / Flutter

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Class-based OOP with mixins, implicit interfaces and extensions, plus a declarative immutable-widget UI. Static, sound null safety, nominal types. Dart 3 added records, patterns, sealed classes and exhaustive switch |
| Runtime or VM | Dart VM: JIT with hot reload in debug, AOT native in release. Web compiles to JavaScript or WebAssembly. Flutter paints through Impeller on iOS and current Android, Skia on web and older Android |
| Package and build tool | pub, driven by `pubspec.yaml` and `pubspec.lock`. `flutter build` shells out to Gradle for Android and Xcode for iOS. `dart compile` produces standalone binaries |
| Test runner | `flutter test` (package:test plus flutter_test) for unit, widget and golden tests; `integration_test` on device; `dart test` for pure Dart packages |
| Linter | `dart analyze` with `analysis_options.yaml`, normally `package:flutter_lints`; `dart fix` applies the machine-applicable subset |
| Formatter | `dart format`, no configuration. Since Dart 3.7 the tall-style output is tied to the language version in `pubspec.yaml` |
| Debugger | IDE debugger over the VM service; DevTools for widget inspector, timeline, memory and network; `flutter run --start-paused` attaches before `main()` |
| Profiler | DevTools Performance and Memory on a `--profile` build; `--trace-startup` for launch; `--analyze-size` for binary contents |
| Release cadence | Flutter ships stable roughly quarterly and bundles a matching Dart SDK, so a Flutter version pins its Dart version; Dart also publishes its own stables in between |
| Where it is used | Android and iOS from one codebase, web, Windows/macOS/Linux desktop, embedded and automotive. Common in Indian fintech, e-commerce and enterprise apps |
| First appeared | Dart 1.0 November 2013; Flutter 1.0 December 2018; sound null safety Dart 2.12 March 2021; records and patterns Dart 3.0 May 2023 |

## Snapshot

Dart is statically typed with sound null safety: `String` and `String?` are different types and the analyzer proves every dereference before the program runs. Memory is a tracing collector, so a "leak" is almost never a cycle — it is a listener, controller, subscription or timer nobody cancelled. Concurrency is single-threaded by design: one event loop per isolate, `async`/`await` over futures, parallelism only by spawning another isolate, which shares no memory and passes messages by copy.

Flutter is a separate thing: a framework of immutable widgets rebuilt from state, diffed by the framework into a mutable element and render tree, painted by its own engine rather than platform views. Most "Flutter bugs" are rebuild, identity or disposal bugs, not language bugs. A null crash is a Dart problem with a static fix; a list that keeps the wrong scroll offset after a reorder is a Flutter identity problem.

You build AOT for release and JIT for hot reload, which is why a debug build is several times slower and why performance claims must be measured on a `--profile` build. Two boundaries matter: the Dart SDK and the Flutter framework version independently but ship together in each stable, and `pub.dev` packages are third-party code with native implementations behind many of them.

Version facts that change what you write: null safety is sound since 2.12 and the `--no-sound-null-safety` escape hatch is gone; records, patterns and sealed classes arrived in 3.0; `Isolate.run` in 2.19; the formatter changed to tall style in 3.7; `dart:html` is deprecated in favour of `package:web` and `dart:js_interop`; the `macro` experiment was paused, so `build_runner` codegen is still the answer.

## History and versions

Half the Dart material on the internet predates null safety and will not compile against a current SDK, so the version a snippet was written for is part of the snippet. Dates below are release dates; confirm minor details against the changelog before quoting them.

| Version | Date | What it changed that still matters |
|---|---|---|
| Dart 1.0 | November 2013 | Optional typing, unsound; almost everything was assignable to almost everything |
| Dart 2.0 | August 2018 | Strong mode became the only mode, `new` became optional, the type system got teeth |
| Dart 2.12 / Flutter 2.0 | March 2021 | Sound null safety. `String?` became a distinct type and the unsound escape hatch was removed |
| Dart 2.15 | December 2021 | Isolate groups, which made `Isolate.spawn` cheap enough to use per task rather than per app |
| Dart 2.17 | May 2022 | Enhanced enums with members, super parameters, named arguments in any position |
| Dart 3.0 / Flutter 3.10 | May 2023 | Records, patterns, switch expressions, `sealed`/`final`/`base`/`interface` class modifiers, `dart:js_interop` |
| Dart 3.3 | 2024 | Extension types: zero-cost wrappers with a distinct static type |
| Dart 3.4 | May 2024 | The `macro` experiment; later paused, so `build_runner` remains the codegen answer |
| Dart 3.7 | February 2025 | The tall-style formatter, selected by the language version in `pubspec.yaml` |
| Dart 3.8 | 2025 | Null-aware elements in collection literals; a trailing comma no longer forces a split |

Two consequences worth planning for. A `pubspec.yaml` pinned at `sdk: '>=2.17.0 <3.0.0'` cannot use records, and one stale package pins the whole application to that language version — bump the constraint and run `dart fix --apply` rather than hand-rewriting call sites. And because the 3.7 formatter rewrites essentially every file, do that upgrade as its own commit with no logic changes, and add the commit to `.git-blame-ignore-revs` so `git blame` still points at the author rather than at the reformat.

The Flutter side moves faster and drags the framework along with the SDK. Flutter 3.0 (May 2022) made Material 3 the default theme and previewed Impeller; Impeller became the default renderer on iOS in 3.10 (May 2023) and on Android in 3.27 (December 2024), which retired a whole class of shader-compilation jank and a matching set of workarounds. `WillPopScope` was deprecated in favour of `PopScope` in 3.12 (August 2023); `textScaleFactor` was replaced by `TextScaler` in 3.16 (November 2023). When a tutorial tells you to add `MaterialApp(useMaterial3: true)`, it is pre-3.16 material and the flag is now the default.

## The Dart language

Everything here applies to server code, CLIs and the pure logic that should be testable without a widget tree.

**Types and inference.** `var` is mutable with an inferred type, `final` is single-assignment, `const` is a compile-time constant that gets canonicalised. `dynamic` disables checking at the point of use; `Object?` is the honest top type.

**Null safety.** Nullable and non-nullable are distinct types, enforced soundly for AOT. `late` defers initialisation to first read and throws `LateInitializationError` if that read comes first — it encodes a real ordering constraint, it is not a way to silence the analyzer.

**Records and patterns (Dart 3).** Records are anonymous structural tuples; patterns destructure records, lists, maps, objects and sealed types in `if-case`, switch statements and switch expressions.

```dart
(int, {String name}) pair = (7, name: 'seven');
final (count, :name) = pair;

final label = switch (pair) {
  (0, name: _) => 'zero',
  (final n, name: final s) when n > 0 => '$s is positive',
  _ => 'other',
};
```

**Sealed hierarchies.** `sealed` makes a class non-instantiable and non-implementable outside its library, which is what gives `switch` its exhaustiveness guarantee. Model screen state as a sealed type and adding a case becomes a compile error at every site that must handle it.

```dart
sealed class LoadState<T> {
  const LoadState();
}

final class Ready<T> extends LoadState<T> {
  const Ready(this.value);
  final T value;
}

final class Failed<T> extends LoadState<T> {
  const Failed(this.message);
  final String message;
}
```

**Mixins and extensions.** `mixin` reuses code without a superclass chain. `extension` adds methods to a type you do not own, resolved statically, so it does not work through `dynamic` — that is the idiomatic `toRupees()` on `int` without a wrapper class.

**Async.** `Future` is one value later, `Stream` is zero or more. `await` yields to the event loop but does not parallelise. `unawaited()` marks intentional fire-and-forget, and an unawaited future swallows its error unless a handler is attached.

**Isolates.** `Isolate.run` runs a closure on a new isolate and returns its result; captured state and the result are copied, so both must be sendable. Long-lived workers use `Isolate.spawn` with `SendPort`/`ReceivePort`.

## The Flutter framework

Flutter's model is three trees. **Widgets** are immutable descriptions, cheap and thrown away constantly. **Elements** hold identity and are reused across rebuilds when the widget type and key match. **Render objects** do layout and paint. `build()` returns widgets; the framework compares them to the previous ones and updates elements in place. Understanding that comparison is the difference between "the framework is magic" and predicting what will rebuild.

**Layout is a single-pass constraint protocol.** A parent passes down `BoxConstraints`, the child picks a size within them, the parent positions it. That is why a `Column` inside a `ListView` fails: the `Column` gets unbounded height. `Expanded`/`Flexible` fix one direction; `shrinkWrap: true` fixes it by measuring every child, which is why it is expensive.

**State has three tiers.** Ephemeral widget state lives in a `StatefulWidget` and changes through `setState`. State shared between distant widgets sits above both, read through a narrow selector. Persistent state belongs in storage or the server; caching it in a widget is how two screens disagree.

**Navigation** means a router (`go_router`, or the imperative `Navigator`) with declared routes, deep links and typed arguments. The old `Navigator.push(MaterialPageRoute(...))` still works but does not survive a web refresh without extra plumbing.

**Platform integration** is a plugin over a method channel, a `dart:ffi` binding, or a platform view. Platform views are the expensive option: each composites a native surface, so a list of them scrolls badly.

## State management, in practice

The framework ships `setState` and `InheritedWidget`; everything above that is a library opinion. Three properties matter regardless of which one you pick: state has exactly one owner, reads are narrow enough that a keystroke does not rebuild the page, and the state type makes illegal combinations unrepresentable.

The shape below is Riverpod because it is compile-checked and testable without a widget tree. The same structure works in Bloc with events in place of methods — the discipline, not the package, is the point.

**The state is a sealed type, not a bag of flags.**

```dart
sealed class CartState {
  const CartState();
}

final class CartLoading extends CartState {
  const CartLoading();
}

final class CartReady extends CartState {
  const CartReady(this.lines);
  final List<CartLine> lines;
  int get totalPaise => lines.fold(0, (sum, line) => sum + line.unitPaise * line.qty);
}

final class CartFailed extends CartState {
  const CartFailed(this.message);
  final String message;
}
```

**The controller owns the transitions and nothing else** — no `BuildContext`, no navigation, no formatting.

```dart
final cartRepositoryProvider = Provider<CartRepository>(
  (ref) => throw UnimplementedError('override in main()'),
);

final cartControllerProvider =
    AsyncNotifierProvider<CartController, CartState>(CartController.new);

class CartController extends AsyncNotifier<CartState> {
  @override
  Future<CartState> build() async {
    try {
      return CartReady(await ref.read(cartRepositoryProvider).lines());
    } on Object catch (error) {
      return CartFailed('$error');
    }
  }

  Future<void> remove(String sku) async {
    final previous = state.valueOrNull;
    if (previous is! CartReady) return;
    state = AsyncData(CartReady([
      for (final line in previous.lines)
        if (line.sku != sku) line,
    ]));
    try {
      await ref.read(cartRepositoryProvider).remove(sku);
    } on Object {
      state = AsyncData(previous);   // put back exactly what was on screen
      rethrow;
    }
  }
}
```

**The widget watches one derived number, so it rebuilds for that number only.**

```dart
class CartBadge extends ConsumerWidget {
  const CartBadge({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final totalPaise = ref.watch(
      cartControllerProvider.select(
        (async) => switch (async.valueOrNull) {
          CartReady(:final totalPaise) => totalPaise,
          _ => null,
        },
      ),
    );
    if (totalPaise == null) return const SizedBox.shrink();
    return Text(formatPaise(totalPaise));
  }
}
```

**The test drives the controller with no widget pumped at all.**

```dart
class _FailingRepo implements CartRepository {
  @override
  Future<List<CartLine>> lines() async =>
      [const CartLine(sku: 'A1', qty: 1, unitPaise: 49900)];

  @override
  Future<void> remove(String sku) async => throw StateError('offline');
}

test('a failed remove rolls the optimistic update back', () async {
  final container = ProviderContainer(
    overrides: [cartRepositoryProvider.overrideWithValue(_FailingRepo())],
  );
  addTearDown(container.dispose);

  await container.read(cartControllerProvider.future);
  final before = container.read(cartControllerProvider).valueOrNull! as CartReady;
  expect(before.totalPaise, 49900);

  await expectLater(
    container.read(cartControllerProvider.notifier).remove('A1'),
    throwsA(isA<StateError>()),
  );

  final after = container.read(cartControllerProvider).valueOrNull! as CartReady;
  expect(after.totalPaise, 49900, reason: 'optimistic removal was rolled back');
});
```

Choosing between the four that teams actually use:

| Option | State shape | Read granularity | Test story | Where it stops fitting |
|---|---|---|---|---|
| `setState` | fields on a `State` | whole widget subtree | needs `pumpWidget` | two screens need the same value |
| `provider` + `ChangeNotifier` | mutable class, `notifyListeners` | `context.watch` rebuilds the reader | instantiate the notifier | notifiers grow into a god object |
| `flutter_bloc` | events in, immutable states out | `BlocBuilder` with `buildWhen` | `blocTest` without a tree | boilerplate per trivial action |
| `flutter_riverpod` | providers, sealed state | `select` and `ref.watch` at the leaf | `ProviderContainer` overrides | team does not learn the provider graph |

Four rules that hold in all four: side effects belong in `ref.listen`/`BlocListener`, not in `build`; a notifier never touches `Navigator` or `ScaffoldMessenger` directly, it exposes a state the widget reacts to; override the repository provider in `main()` so tests and flavors differ by injection rather than by `if`; and dispose anything a notifier creates — a `StreamSubscription` in a `StateNotifier` outlives the screen unless `ref.onDispose` cancels it.

## Project structure

```text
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

Four misplacements account for most of the mess. Networking, JSON parsing and business rules inside `build()` or a `StatefulWidget`, where they re-run every frame and cannot be tested without pumping a widget. A flat `lib/screens/` and `lib/models/` layout, so a feature's UI and its data code drift apart. Tests beside the source, so `lib/foo_test.dart` never runs and the team believes it has coverage it does not have. Assets not declared in `pubspec.yaml`, which throws `Unable to load asset` at runtime, plus hand-edited `build.gradle`/`Info.plist` changes that a regeneration reverts.

## Toolchain

```bash
# Create projects
flutter create --org com.example --platforms=android,ios my_app
flutter create --empty my_app                   # no counter demo, no comments
flutter create --template=package my_pkg        # pure Dart package
flutter create --template=plugin my_plugin      # plugin with native code
flutter create --platforms=web .                # add a platform to an existing app

# Dependencies
flutter pub get
flutter pub add http
flutter pub add --dev mocktail
flutter pub add --dev integration_test --sdk=flutter
flutter pub outdated
flutter pub upgrade --major-versions

# Run
flutter devices
flutter run -d chrome
flutter run --profile          # measure only in profile or release
flutter run --start-paused     # wait for the debugger before main()
flutter run --dart-define=API_BASE=https://api.example.com

# Build and package
flutter build apk --release --split-per-abi
flutter build appbundle --release
flutter build ipa --release --obfuscate --split-debug-info=build/symbols
flutter build web --release --wasm
flutter build appbundle --analyze-size
dart compile exe bin/main.dart -o build/main      # standalone Dart CLI binary

# Test
flutter test
flutter test test/features/cart/cart_test.dart
flutter test --name "applies discount"
flutter test --coverage && genhtml coverage/lcov.info -o coverage/html
flutter test --update-goldens
flutter test integration_test/app_test.dart -d <device>

# Lint, format, type-check
flutter analyze
dart analyze --fatal-infos --fatal-warnings
dart fix --dry-run
dart fix --apply
dart format .
dart format --set-exit-if-changed lib test      # CI gate

# Codegen (json_serializable, freezed, riverpod_generator, drift)
dart run build_runner build --delete-conflicting-outputs
dart run build_runner watch --delete-conflicting-outputs

# Localisation and debug
flutter gen-l10n
dart devtools
flutter logs
flutter run --verbose
flutter run --profile --trace-startup
flutter clean && flutter pub get
```

Two facts that save hours. `flutter doctor -v` prints the exact SDK, Android toolchain and Xcode versions in use, and is the first thing to paste into a bug report. `flutter clean` deletes `build/` and `.dart_tool/`, which fixes a large class of "works in CI, fails locally" problems that are stale artefacts rather than code.

## Common tasks, with code

**A complete Dart program** that fetches JSON, decodes into a sealed state, and handles failure without leaking exceptions. The switch has no `default`.

```dart
import 'dart:convert';
import 'dart:io';

sealed class Fetch {
  const Fetch();
}

final class Loading extends Fetch {
  const Loading();
}

final class Ready extends Fetch {
  const Ready(this.items);
  final List<String> items;
}

final class Failed extends Fetch {
  const Failed(this.message);
  final String message;
}

Future<Fetch> load(Uri uri, HttpClient client) async {
  try {
    final request = await client.getUrl(uri);
    final response = await request.close();
    if (response.statusCode != 200) {
      return Failed('HTTP ${response.statusCode}');
    }
    final body = await response.transform(utf8.decoder).join();
    final rows = jsonDecode(body) as List<dynamic>;
    return Ready([for (final row in rows) row as String]);
  } on Object catch (error) {
    return Failed('$error');
  }
}

Future<void> main() async {
  final client = HttpClient();
  try {
    final result = await load(Uri.parse('https://example.com/items.json'), client);
    switch (result) {
      case Loading():
        stdout.writeln('loading');
      case Ready(:final items):
        stdout.writeln('${items.length} items');
      case Failed(:final message):
        stdout.writeln('failed: $message');
    }
  } finally {
    client.close();
  }
}
```

**A complete Flutter app.** `main` installs a handler and calls `runApp`; state is a `StatefulWidget` because it is genuinely ephemeral.

```dart
import 'package:flutter/material.dart';

void main() {
  FlutterError.onError = (details) => FlutterError.presentError(details);
  runApp(const CounterApp());
}

class CounterApp extends StatelessWidget {
  const CounterApp({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(
        title: 'Counter',
        theme: ThemeData(colorSchemeSeed: Colors.indigo, useMaterial3: true),
        home: const CounterPage(),
      );
}

class CounterPage extends StatefulWidget {
  const CounterPage({super.key});

  @override
  State<CounterPage> createState() => _CounterPageState();
}

class _CounterPageState extends State<CounterPage> {
  int _count = 0;

  void _increment() => setState(() => _count++);

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('Counter')),
        body: Center(
          child: Text('$_count', style: Theme.of(context).textTheme.displayMedium),
        ),
        floatingActionButton: FloatingActionButton(
          onPressed: _increment,
          child: const Icon(Icons.add),
        ),
      );
}
```

**A widget test** that asserts a state transition, not a screenshot.

```dart
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('tapping the button increments the counter', (tester) async {
    await tester.pumpWidget(const CounterApp());
    expect(find.text('0'), findsOneWidget);

    await tester.tap(find.byType(FloatingActionButton));
    await tester.pump();

    expect(find.text('1'), findsOneWidget);
    expect(find.text('0'), findsNothing);
  });
}
```

**CPU work off the UI isolate.** `await` alone does not help: a pure function taking 400 ms blocks the frame however it is awaited.

```dart
import 'dart:isolate';

// countPrimes must be top-level (or a static method) and take/return sendable data.
Future<int> countPrimesOffThread(int limit) => Isolate.run(() => countPrimes(limit));
```

**An immutable model with integer money.** `CartLine` holds `qtyPaise` as an `int`, exposes `copyWith`, and parses in a `fromJson` factory so no cast escapes to a widget — `CartLine(sku: json['sku']! as String, qtyPaise: json['qty_paise']! as int)`. `double` money drifts, and `DateTime.now()` inside logic makes tests flaky and timezone-dependent.

**Idiom, before and after: nullability.** The left version passes analysis and crashes in production.

```dart
// before: two `!`s, and the analyzer can help with neither
final name = user.profile!.name!;

// after: the nullability is in the type and the branch is visible
final name = switch (user.profile) {
  final profile? => profile.name,
  null => 'anonymous',
};
```

## Idioms that matter

- **`const` on every widget that can be const.** Constant widgets are canonicalised and their subtrees skipped during rebuild, so a missing `const` is a per-frame cost, not a style nit.
- **`build()` must be pure and cheap.** No I/O, no `DateTime.now()`, no controller or subscription creation inside it.
- **Keep state above the widgets that read it; `setState` only for ephemeral, widget-local state.** `setState` at the root rebuilds everything below.
- **Give list children stable keys when the list can reorder, insert or filter.** `ValueKey(item.id)` preserves element state across moves. `GlobalKey` is expensive, breaks `const` and can leak.
- **Dispose everything you create: controllers, subscriptions, `FocusNode`s, `Timer`s, `AnimationController`s.** The GC reclaims Dart objects, not the native resources behind them.
- **`!` is a claim the analyzer cannot check.** Prefer `?.`, `??` or patterns (`if (x case final v?)`).
- **CPU work belongs in an isolate (`Isolate.run`, `compute`), not in a microtask.** `await` yields to the event loop; only another isolate frees the UI thread.
- **Every `Future` is awaited or explicitly handled.** An unawaited future swallows its error and races the code after it.
- **A `BuildContext` is only valid while mounted.** After an `await`, check `context.mounted` or capture the `Navigator` first.
- **Narrow `MediaQuery` reads.** `sizeOf` rebuilds on size changes; `of` rebuilds on every inset change, including the keyboard.
- **Money is integer minor units; clocks are injected.** `double` drifts and `DateTime.now()` makes tests timezone-dependent.

## Style and conventions

`dart format` settles layout, so the conventions worth arguing about are the ones it does not touch.

- **Naming:** `UpperCamelCase` for types and extensions, `lowerCamelCase` for members, `lowercase_with_underscores` for files, `SCREAMING_CAPS` only for constants that behave like configuration.
- **Booleans read as assertions:** `isVisible`, `hasItems`, `canSubmit`, not `visible` or `flag`.
- **A `_` prefix is library-private, not class-private** — for a normal file that means one file.
- **`part`/`part of` for generated code only.** Hand-written parts hide dependencies.
- **Named parameters with `required`** once there are more than two arguments.
- **Document the why in `///`; let the name carry the what.** "Retries twice because the gateway returns 503 during settlement" beats restating the signature.
- **Every `ignore:` carries a reason and a ticket**, or the lint baseline rots.
- **Keep `analysis_options.yaml` stricter than the default** with `strict-casts`, `strict-inference`, `strict-raw-types`.
- **Prefer a sealed state plus a `switch` over a set of `bool` flags.** `isLoading`, `hasError` and `isEmpty` admit combinations that cannot happen and force defensive branches into every widget that reads them.
- **Name a test for the behaviour, not the widget.** `'applies the 10% discount above 500 rupees'` survives a refactor; `'test CartPage'` is a placeholder.
- **Public API means `///` and a documented parameter.** `dart doc` output is what another team reads before deciding to depend on your package, and an undocumented `bool` parameter is a support ticket.

## Accessibility and internationalisation

Both are cheap if designed in and expensive to retrofit, because both change layout, not just strings.

**Semantics is the accessibility tree the platform reads.** Flutter builds one automatically from text and standard widgets, which is why a plain `TextButton(child: Text('Pay'))` needs nothing. It goes wrong when the control is an `IconButton` with no label, an image carrying meaning, or a tappable `Container`.

```dart
IconButton(
  onPressed: _addToCart,
  icon: const Icon(Icons.add_shopping_cart),
  tooltip: 'Add to cart',            // tooltip also feeds the semantics label
)

// A composite row that should be announced as one item, not four fragments:
MergeSemantics(
  child: ListTile(
    title: Text(line.sku),
    subtitle: Text(formatPaise(line.totalPaise)),
    trailing: IconButton(
      onPressed: () => _remove(line.sku),
      icon: const Icon(Icons.delete_outline),
      tooltip: 'Remove ${line.sku}',
    ),
  ),
)
```

Assert it in a test rather than trusting a screenshot:

```dart
testWidgets('the add button is reachable by name', (tester) async {
  final handle = tester.ensureSemantics();
  await tester.pumpWidget(const CartApp());

  expect(find.bySemanticsLabel('Add to cart'), findsOneWidget);

  await tester.tap(find.bySemanticsLabel('Add to cart'));
  await tester.pump();
  expect(find.text('1 item'), findsOneWidget);
  handle.dispose();
});
```

The non-negotiables: a tap target of at least 48 by 48 logical pixels (44 points on iOS) via `MaterialTapTargetSize` or padding; text contrast of 4.5:1 for body copy and 3:1 for large text; meaning never carried by colour alone, so an overdue invoice says "overdue" and does not just turn red; and layout that survives `MediaQuery.textScalerOf(context).scale(1.0)` at 2.0. Since Flutter 3.16 that is `TextScaler`, and `MediaQuery.textScaleFactorOf` is deprecated — a hardcoded `height:` on a `TextStyle` combined with 2.0 scaling clips descenders in Devanagari and Tamil, so prefer `height: null` plus `StrutStyle` where alignment matters.

**Localisation runs through `gen-l10n`.** One `l10n.yaml` at the project root, one `.arb` file per locale under `lib/l10n/`, and generated `AppLocalizations` in the build:

```yaml
arb-dir: lib/l10n
template-arb-file: app_en.arb
output-localization-file: app_localizations.dart
output-class: AppLocalizations
nullable-getter: false
```

```json
{
  "@@locale": "en",
  "cartItemCount": "{count, plural, =0{No items} =1{1 item} other{{count} items}}",
  "@cartItemCount": {
    "description": "Badge on the cart tab",
    "placeholders": { "count": { "type": "int" } }
  }
}
```

```dart
MaterialApp(
  localizationsDelegates: AppLocalizations.localizationsDelegates,
  supportedLocales: AppLocalizations.supportedLocales,   // en, hi, ta, ...
  home: const CartPage(),
);

// in a widget
Text(AppLocalizations.of(context).cartItemCount(lines.length))
```

Plurals go in the message, never in Dart, because Hindi has one/other, Tamil has one/other, and English is not the general case. Dates, numbers and money go through `intl` with an explicit locale rather than the device default, so a screenshot from a QA phone in `en_US` does not render `₹1,23,456.00` as `INR 123,456.00`:

```dart
final inr = NumberFormat.currency(locale: 'en_IN', symbol: '₹', decimalDigits: 2);
final day = DateFormat.yMMMd('en_IN').format(instant.toLocal());
```

For right-to-left locales, use the directional widgets and never hardcode a side: `EdgeInsetsDirectional.only(start: 16)`, `AlignmentDirectional.centerStart`, `TextAlign.start`, and `Icons.arrow_back` mirrored automatically by `Directionality`. A codebase that used `left`/`right` everywhere needs a grep, not a bug report. Fonts are the other half: a Devanagari or Tamil fallback must be declared, because the platform font may not cover it and the fallback glyph is a box.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `!` on a nullable | `Null check operator used on a null value` at runtime | `?.`, `??`, explicit null branch, or a non-nullable model |
| `setState`/context use after an `await` | `setState() called after dispose`, or navigation on a dead context | `if (!mounted) return;` after every await; capture `Navigator` first |
| Missing keys in dynamic lists | Wrong row keeps state after reorder; text fields swap values | `ValueKey(item.id)` on each child |
| Undisposed controllers/subscriptions | Memory and CPU grow per navigation; duplicate stream events | `dispose()` overrides; cancel in `deactivate`/`dispose` |
| Rebuild storms | Jank, high CPU while idle | `const` children, narrow watch scope, `ValueListenableBuilder`/`Selector`, split widgets |
| Heavy work in `build` | Frame drops that scale with list length | Move to `initState`, a notifier or a repository; cache results |
| CPU work on the UI isolate | Frozen UI during parse, encrypt or image processing | `Isolate.run`/`compute` with sendable data |
| Unawaited future | Silent failure, race, "works on my machine" | `await`, or `unawaited()` with a `.catchError` |
| `late` field never initialised | `LateInitializationError` on first read | Initialise in `initState`, or make it nullable |
| `Column`/`ListView` inside a scrollable | `RenderFlex overflowed`, or unbounded-height exception | `Expanded`/`Flexible`, `shrinkWrap`, or slivers with bounded constraints |
| `double` money | Rounding errors in totals | Integer paise/cents, or the `decimal` package |
| `DateTime.now()` in logic | Flaky tests, wrong day in other timezones | Inject a clock; store UTC, format in local time |
| Inherited widget read in `initState` | `dependOnInheritedWidgetOfExactType` error | Read in `didChangeDependencies`, or a post-frame callback |
| Layout from `MediaQuery.size` | Wrong layout in split screen, foldables, web | `LayoutBuilder` constraints instead of screen size |

## Debugging

`flutter run` attaches the VM service; open DevTools (`dart devtools`, or the link printed on run) for the widget inspector, timeline, memory and network views. Breakpoints work normally in VS Code and Android Studio; `flutter run --start-paused` stops before `main()` so you can set them before anything executes.

```bash
flutter run --profile                       # then DevTools > Performance
flutter run --start-paused                  # attach debugger before main()
flutter logs                                # device logs, including native crashes
flutter run --verbose                       # build/toolchain failures
flutter analyze                             # most null-safety and async-gap bugs, statically
flutter run --profile --trace-startup       # where launch time goes
flutter build appbundle --analyze-size      # what is actually in the binary
flutter doctor -v                           # which SDKs and toolchains are in use
```

Inside the app, `debugDumpApp()` prints the widget tree and `debugDumpRenderTree()` the layout tree with constraints and sizes. `debugPrint` is throttled and safe where `print` floods a slow device's logcat. Install `FlutterError.onError` and `PlatformDispatcher.instance.onError` inside `runZonedGuarded` so release builds report instead of showing a grey box, and override `ErrorWidget.builder` in debug to see the exception inline.

A Dart stack trace reads top-down from the throw site; the useful frame is the first one in your own `lib/`, not the framework frames above it. An async trace ends at the `await` that resumed, so the cause is usually one frame earlier.

Four tells. A yellow-and-black overflow banner states the exact pixel overflow, so the bug is a constraint, not a font size. A bug that disappears on hot reload but returns after a cold start is `static` or `late` state. CPU that stays high while the screen is idle is a rebuild loop, visible with "Track widget builds" enabled. A `MissingPluginException` that only appears in release is usually tree-shaken plugin registration or a background isolate without a messenger.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Null check operator used on a null value` | A `!` hit null | Replace with `?.`/`??`; find the upstream source that can be null |
| `type 'Null' is not a subtype of type 'String' in type cast` | JSON field missing or renamed | Parse with `as String?` and explicit defaults, or a generated model |
| `setState() called after dispose()` | Async callback landed after the widget died | `if (!mounted) return;` before `setState` |
| `setState() or markNeedsBuild() called during build` | State mutated while the tree is building | `addPostFrameCallback`, or notify after the frame |
| `A RenderFlex overflowed by N pixels on the right` | Child does not fit the available width | `Expanded`/`Flexible`, `Wrap`, or a scrollable |
| `Vertical viewport was given unbounded height` | A `ListView` inside an unbounded parent | `Expanded`, `shrinkWrap: true`, or `CustomScrollView` |
| `No Directionality widget found` | Widget rendered outside a `MaterialApp` | Wrap in `MaterialApp`, or pump the full app in the test |
| `LateInitializationError: Field 'x' has not been initialized` | `late` read before assignment | Initialise in `initState`, or drop `late` |
| `MissingPluginException(No implementation found for method ...)` | Plugin missing for this platform, or wrong isolate | `flutter clean`, reinstall, check platform support, init the isolate messenger |
| `Bad state: Cannot add new events after calling close` | Emitting on a closed `StreamController` | Guard with `isClosed`, or cancel the source before closing |
| `Cannot use BuildContext across async gaps` (lint) | Context touched after an await | Check `context.mounted`; capture the dependency before awaiting |

## Testing and CI

Three layers. **Unit tests** cover pure functions, decoders and business rules — no widget tree, milliseconds each; if a class needs `BuildContext` to be tested, the logic is in the wrong place. **Widget tests** cover rendering and interaction: does a tap produce the right state change, does an error state render an error, does the list use the right key. **Integration tests** cover the seams a widget test cannot — real HTTP, storage, platform channels, cross-screen navigation — and run nightly rather than per push.

```dart
import 'package:flutter_test/flutter_test.dart';
import 'package:my_app/features/cart/cart_line.dart';

void main() {
  group('CartLine.fromJson', () {
    test('reads integer paise', () {
      final line = CartLine.fromJson({'sku': 'A1', 'qty_paise': 49900});
      expect(line.qtyPaise, 49900);
    });

    test('throws on a missing field rather than defaulting', () {
      expect(() => CartLine.fromJson({'sku': 'A1'}), throwsA(isA<TypeError>()));
    });
  });
}
```

- **Fake at the repository boundary**, not with a global mock: `mocktail` for the interface, an in-memory implementation for the fake.
- **Golden tests need a fixed surface.** Set `tester.view.physicalSize` and `devicePixelRatio`, and generate goldens on the same OS as CI.
- **`pumpAndSettle` hangs on an infinite animation.** A timeout there means a looping animation or an unresolved future; use explicit `pump(Duration(...))`.

CI ordering: format check, analyze, tests, then a release build — formatting first means a style failure reports in seconds. Cache `.dart_tool` and `~/.pub-cache`, and pin the Flutter version: `channel: stable` alone means a green build can go red because a release shipped overnight.

## Release engineering

A debug build and a release build differ in more than speed: AOT versus JIT, tree-shaken icons, obfuscated symbols, R8 on Android, and a signing identity. Everything below is the release path, and every one of it needs to be reproducible on a clean machine.

**Version numbers.** `version: 2.4.1+241` in `pubspec.yaml` is name plus build number. The build number must increase monotonically for every upload — Play rejects a duplicate `versionCode`, App Store Connect rejects a duplicate build. Prefer deriving it from CI: `flutter build appbundle --build-name=2.4.1 --build-number="$GITHUB_RUN_NUMBER"`.

**Signing, kept out of the repository.**

```bash
keytool -genkey -v -keystore ~/keys/upload.jks -keyalg RSA \
  -keysize 2048 -validity 10000 -alias upload
```

```text
# android/key.properties — gitignored, present only in CI secrets
storeFile=/home/runner/keys/upload.jks
storePassword=...
keyAlias=upload
keyPassword=...
```

`android/app/build.gradle` reads that file into a `signingConfigs.release` block and falls back to debug signing only when the file is absent, so a local build still works and a CI build without secrets fails loudly instead of shipping debug-signed.

**Build sequence for an Android release**, in the order that surfaces problems earliest:

```bash
flutter clean
flutter pub get
dart run build_runner build --delete-conflicting-outputs
dart format --set-exit-if-changed lib test
dart analyze --fatal-infos --fatal-warnings
flutter test --coverage
flutter build appbundle --release \
  --flavor prod -t lib/main_prod.dart \
  --dart-define-from-file=config/prod.json \
  --obfuscate --split-debug-info=build/symbols
flutter build appbundle --analyze-size --target-platform android-arm64
```

`--dart-define-from-file` reads a JSON map at build time, which is the supported way to vary an API base URL per flavor without editing Dart. It is compiled into the binary, so it carries configuration and never a secret.

`--obfuscate` renames symbols, so stack traces from production are unreadable until the `build/symbols` directory is uploaded to the crash reporter — Sentry, Crashlytics, whatever you use. Keep the symbols for every shipped build number; a release without its symbols turns a five-minute fix into a guessing game. On iOS the equivalent build is `flutter build ipa --release --obfuscate --split-debug-info=build/symbols --export-method app-store`, which needs an `ExportOptions.plist` describing the distribution method and team.

**Flavors** are the mechanism for staging versus production. Each flavor needs an entry in the Android product flavors and an Xcode scheme of the same name, plus one entry point per flavor, such as `lib/main_staging.dart`:

```bash
flutter run --flavor staging -t lib/main_staging.dart
flutter build apk --flavor staging -t lib/main_staging.dart
```

Two flavors with one entry point is a mistake that shows up as a staging build pointing at production, because the URL was chosen by `if` inside `main` and the `--dart-define` was forgotten.

**Rollout.** Play requires an AAB for new apps, and the target API level requirement moves roughly once a year — check the current requirement rather than assuming last year's number still passes. Ship to an internal track first, then a staged rollout at 5 percent, then 20, then 100, watching the crash-free rate and ANR rate between steps. A staged rollout is the only rollback mechanism Play gives you for a bad build, since the version code cannot be reused.

**Web and desktop.** `flutter build web --release --wasm` produces the WebAssembly build where the packages support it; without `--wasm` you get the JavaScript build, which is the safe default. Serve with `Cache-Control: max-age=31536000, immutable` on the hashed assets and no caching on `index.html`, or users will run a stale app against a new API. For desktop, macOS needs the app notarised and hardened-runtime signed before it will launch on a machine that downloaded it.

**What to keep reproducible:** pin the Flutter version in CI by tag rather than `channel: stable`, commit `pubspec.lock`, cache `~/.pub-cache` and `.dart_tool`, and record `flutter doctor -v` output in the build log. A green build that goes red overnight without a commit is a toolchain that moved.

## Performance

Cost sits in widget rebuilds, layout of unbounded lists, image decode, platform-view composition, and JSON or crypto on the main isolate. Never measure in debug mode: debug builds are JIT and unoptimised, so a "performance problem" seen there usually is not one.

Wins in order:

1. Stop rebuilding more than necessary: `const` subtrees, split large widgets, scope notifiers to the smallest subtree, avoid `MediaQuery.of` deep in the tree.
2. Fix the list: `ListView.builder` or slivers instead of a `Column` of all children, correct `itemExtent` where rows are uniform.
3. Decode images at display size (`cacheWidth`/`ResizeImage`) and cache them; full-resolution decode is the most common source of memory spikes and scroll jank.
4. Move CPU work off the UI isolate: large JSON payloads, encryption, image processing.
5. Reduce tree depth and layout passes; `LayoutBuilder` and `CustomMultiChildLayout` beat nested `Row`s of `Expanded`s for complex grids.
6. `RepaintBoundary` around subtrees that animate independently, only where repaint is genuinely expensive.
7. Trim startup: defer initialisation off `main`, avoid synchronous work before `runApp`, check `--trace-startup`.
8. Ship smaller: `--split-debug-info` with `--obfuscate`, `--split-per-abi`, tree-shaken icons, `--analyze-size` before adding another package.

The budget is 16 ms per frame at 60 Hz and 8 ms at 120 Hz, shared between build and raster. A janky list is almost always image decode or a `build()` doing work per row; a slow first frame is usually `main()` doing too much.

Two wastes of time: adding `const` and `RepaintBoundary` everywhere as a reflex, and hunting shader-compilation jank that Impeller precompiled away.

## Where it hurts at scale

**Build times.** A large app with codegen takes minutes for a clean build. `build_runner` is the usual culprit because it re-runs generators across the package: split generated code by feature and run codegen in a cached CI job.

**Platform shell divergence.** Six platforms means six sets of permissions, signing configs, deep-link declarations and lifecycle behaviours. Anything hand-edited in `android/` or `ios/` will not be reproduced by a regeneration, so it needs a test or a documented script.

**Plugin quality is the real dependency risk.** An app routinely pulls dozens of transitive packages, several with native code exercised on only one platform. An abandoned plugin shows up as a crash on an OS upgrade, not as a build failure.

**Web and desktop are second-class.** `dart:io` does not exist on web, so any package touching files or sockets needs a conditional import, and some plugins throw at runtime on the web target. Desktop support is better than it was and still uneven for platform hardware.

## Ecosystem and libraries

Picking the boring option is usually right; the churn is real and a package that was standard two years ago may now be unmaintained.

- **State:** `flutter_riverpod` (compile-safe, testable, good with sealed state), `flutter_bloc` (explicit events and states, good for audit-heavy flows), `provider` (small apps). Pick one per app; mixing them makes a codebase unteachable.
- **Routing:** `go_router`, with typed routes via `go_router_builder`. Deep links and web URLs need it.
- **Networking:** `dio` for interceptors, retries and cancellation; `http` for simple cases. Always set a timeout — the default is none.
- **Serialisation:** `json_serializable` for plain models, `freezed` for unions and immutable models. Both need `build_runner`.
- **Storage:** `drift` (typed SQL with migrations), `sqflite` (raw SQLite), `shared_preferences` (settings only), `flutter_secure_storage` (tokens, Keychain/Keystore).
- **Platform:** `path_provider`, `permission_handler`, `url_launcher`, `connectivity_plus`, `flutter_local_notifications`, the `firebase_*` family. `sentry_flutter` or `firebase_crashlytics` before launch, not after the first crash nobody can reproduce.

Two facts: pub.dev scores are advisory and the "likes" number is not a maintenance signal — check the last publish date and open issues. And a package with a native component is a commitment to that platform's release cycle.

## Interop and FFI

Four escape hatches, in increasing order of cost.

**Method channels** for platform APIs. Hand-written channels are stringly typed, so most teams generate them with `pigeon` from one definition.

```dart
import 'package:flutter/services.dart';

const _channel = MethodChannel('app/battery');

Future<int?> batteryLevel() async {
  try {
    return await _channel.invokeMethod<int>('level');
  } on PlatformException {
    return null;
  } on MissingPluginException {
    return null; // platform not implemented, e.g. web
  }
}
```

**`dart:ffi`** for C libraries: `DynamicLibrary.open`, then `lookupFunction` with a hand-written or `ffigen`-generated signature. `@Native` external declarations with `NativeCallable` for callbacks are the current shape. You own the memory — every `calloc` needs a `free` inside a `try/finally`, and a segfault in native code kills the process with no Dart stack trace.

**JavaScript interop on web** uses `dart:js_interop` with `@JS` external declarations; `package:web` replaced `dart:html` and `package:js`. `dart:js_util` still exists and is legacy.

**Platform views** embed a native widget in the Flutter tree, costing a compositing surface each, so they are for maps, webviews and camera previews — not lists.

One rule covers all four: interop is where the soundness guarantees stop. A `dynamic` from a channel, a pointer outliving its allocation, or a JS object used after navigation are runtime crashes the analyzer cannot see. Keep each boundary in one file per feature and convert to a Dart type immediately.

## Security

- **Secrets compiled into the app.** Anything in `--dart-define`, a Dart string or a `pubspec` asset is recoverable from the APK/IPA. Keep API keys server-side; treat the client as public.
- **Plaintext local storage.** `shared_preferences`, a plain SQLite file or a JSON file in the app directory is readable on a rooted or jailbroken device and in backups. Use `flutter_secure_storage` for tokens, and set `android:allowBackup="false"` or exclude the files.
- **Disabled TLS validation.** A `badCertificateCallback` returning `true`, or cleartext traffic enabled (`usesCleartextTraffic="true"`, `NSAllowsArbitraryLoads`), removes transport security entirely. Pin the certificate or public key and fail closed.
- **Unvalidated WebView content and JS bridges.** A `JavaScriptChannel` plus `loadRequest` of a URL from a push notification or deep link gives any page native capabilities. Allowlist hosts, disable JS where it is not needed, and never pass user data into `runJavaScript` unescaped.
- **Exported Android components and unvalidated deep links.** An activity with `android:exported="true"` and no permission check lets other apps invoke it; unvalidated `myapp://` parameters enable token or amount injection. Export only what is required, verify App Links with `autoVerify`, and validate parameters server-side.
- **Leaks through logs, clipboard and screenshots.** `print` of a token lands in logcat; the app-switcher thumbnail captures a sensitive screen. Strip logs in release, add `FLAG_SECURE` on Android for sensitive screens, keep secrets off the clipboard.

## Review checklist

1. No `!` in production paths; every nullable has a handled branch.
2. `mounted`/`context.mounted` checked after every `await` that touches state, context or navigation.
3. Every controller, subscription, timer and focus node has a matching `dispose`.
4. List children that can reorder have stable `ValueKey`s.
5. `build()` contains no I/O, no construction that belongs in `initState`, and no `DateTime.now()`.
6. CPU-heavy work goes through `Isolate.run`/`compute`, not the UI isolate.
7. State is hoisted to the smallest shared owner; no root `setState` for leaf changes.
8. Models are immutable with `copyWith`; money is integer minor units.
9. No secrets, tokens or debug endpoints in the diff; no `print` of sensitive data.
10. `flutter analyze` and `dart format --set-exit-if-changed` pass with no new ignores.
11. New behaviour has a widget or unit test, and state transitions are tested, not just rendering.
12. Release build verified when platform config, plugins or assets changed.
13. Every network call has a timeout, a retry policy and a user-visible failure state.

## Primary sources and version checks

- [Dart language documentation](https://dart.dev/language)
- [Effective Dart](https://dart.dev/effective-dart)
- [Dart null safety](https://dart.dev/null-safety)
- [Dart concurrency and isolates](https://dart.dev/language/concurrency)
- [Dart SDK changelog](https://github.com/dart-lang/sdk/blob/main/CHANGELOG.md)
- [Flutter documentation](https://docs.flutter.dev/)
- [Flutter release notes](https://docs.flutter.dev/release/release-notes)
- [Flutter breaking changes](https://docs.flutter.dev/release/breaking-changes)
- [Flutter performance best practices](https://docs.flutter.dev/perf/best-practices)
- [Dart DevTools](https://docs.flutter.dev/tools/devtools)
