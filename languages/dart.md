# Dart

**एक नज़र में (हिंदी):** Flutter की भाषा — एक ही कोड से Android, iOS, वेब और डेस्कटॉप ऐप। 2026 में TIOBE टॉप 20 में स्थिर।

| | |
|---|---|
| पहला रिलीज़ | 2011 (Dart 2 in 2018, null safety in 2021) — Lars Bak and Kasper Lund, Google |
| Paradigm | Object-oriented, class-based, with async/await and sound null safety |
| Typing | Static, strong, sound null safety; JIT in development, AOT for release |
| Memory | Garbage collected |
| File extension | `.dart` |
| Current version | Dart 3.x (2025–26) |
| TIOBE, Dec 2026 | 18 (0.94%) |

## 1. What it is and where it is used

Dart is a client-optimised language with two compilation modes — JIT for instant hot reload during development, AOT for fast native release builds. It is the language of Flutter, and can also compile to JavaScript and WebAssembly.

**Used for:** cross-platform mobile apps (Flutter), desktop apps, web apps, server backends (shelf, dart_frog), CLI tools.

## 2. Syntax foundations

```dart
class Order {
  final String id;
  final double amount;
  final String status;
  const Order(this.id, this.amount, this.status);
}

const gst = 0.18;

double total(List<Order> orders) {
  if (orders.isEmpty) throw ArgumentError('no orders');
  final sum = orders
      .where((o) => o.status != 'cancelled')
      .fold<double>(0, (acc, o) => acc + o.amount);
  return double.parse((sum * (1 + gst)).toStringAsFixed(2));
}

void main() {
  final orders = [const Order('A1', 1000, 'paid'), const Order('A2', 500, 'cancelled')];
  print('Total: ${total(orders)}');
}
```

`final` and `const` for immutability. Nullable types (`String?`) require explicit handling. `async`/`await` with `Future` and `Stream` is core to the language. Widget trees are just nested constructor calls.

## 3. Syntax highlighting — this language's tokens

How Dart source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Dart | Colour |
|---|---|---|
| Keyword | `class, final, const, void` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, await, throw` | #C586C0 mauve / #C678DD purple |
| String | `'cancelled'` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `=>` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Widget class names dominate Flutter code and colour as types, which makes a deeply nested build method visually structured. `?` and `!` on nullable types colour as operators.

## 4. Strengths

- One codebase for Android, iOS, web, desktop and embedded.
- Hot reload makes UI iteration extremely fast.
- Sound null safety eliminates a whole class of crashes.
- Flutter's rendering is consistent across platforms.
- Compiles to native, JavaScript and WASM.

## 5. Weaknesses and traps

- Almost entirely tied to Flutter for its popularity.
- Smaller ecosystem outside Flutter.
- App binaries are large compared with native.
- Server-side Dart is niche.
- Platform-specific behaviour still needs native plugins.

## 6. Common mistakes

- Rebuilding entire widgets instead of extracting small ones.
- Doing I/O in `build()`.
- Ignoring `const` constructors and paying rebuild costs.
- Blocking the UI isolate with heavy computation.
- Not disposing controllers and streams.

## 7. Best practices in 2026

- Keep widgets small and `const` where possible; separate UI from logic.
- Use a state management approach deliberately (Riverpod, Bloc, Provider).
- Run `dart format` and `dart analyze` in CI.
- Test with `flutter test` for widgets and `integration_test` for flows.
- Use isolates for CPU-heavy work.
- Handle nullability at the boundary, not with `!` everywhere.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Framework | Flutter |
| Packages | pub.dev |
| Testing | flutter_test, integration_test, mocktail |
| State | Riverpod, Bloc, Provider |
| Backend | shelf, dart_frog, Serverpod |
| Tooling | dart analyze, dart format, DevTools |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Dart idiom: null safety, futures, streams and widget composition | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you need one app on Android and iOS quickly, or a UI-heavy cross-platform product.
- **Avoid when:** native-performance-critical apps, or backends where Go, Node or Python have better support.
- **Compared with:** more consistent cross-platform than React Native; less native-feeling than Swift or Kotlin; the only serious single-codebase option outside Kotlin Multiplatform.
