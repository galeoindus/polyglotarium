# Swift

## Snapshot
Statically typed, compiled, ARC memory management (no GC), value types (`struct`, `enum`) by default and reference types (`class`) when identity matters, optionals in the type system, protocol-oriented. Errors are `throws` + `do/catch`, not exceptions in the Java sense.

## Layout and commands
```
Package.swift               SwiftPM manifest (server/CLI)
*.xcodeproj | *.xcworkspace  Xcode project (apps)
Sources/ Tests/             SwiftPM layout
```
```bash
swift build && swift test
swift run
swift package resolve
xcodebuild -scheme App -destination 'platform=iOS Simulator,name=iPhone 15' test
swift-format -i -r Sources
swiftlint
swift test --sanitize=address
```

## Idioms that matter
- `let` over `var`; `struct` over `class` unless you need identity or shared mutation.
- Optionals: `if let`, `guard let ... else { return }`, `??`. Never force-unwrap (`!`) outside a test or a provably-safe initialiser.
- `guard` for early exit — it keeps the happy path unindented.
- Protocol + extension for shared behaviour; composition over inheritance.
- `enum` with associated values for state; exhaustive `switch` (the compiler enforces it).
- `async`/`await` + `actor` for concurrency safety; `Task`, `TaskGroup`, `MainActor` for UI.
- Value semantics mean copying a struct is cheap (copy-on-write for collections) and safe — use it.
- Error handling: `throws` for recoverable, `fatalError`/`precondition` for programmer error only.
- `Codable` for JSON, with explicit `CodingKeys` when names differ.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Force unwrap `!` | crash on nil | `guard let`, `??`, or a default |
| Implicitly unwrapped optional | crash later, far from the cause | make it a real optional |
| Retain cycle (closure capturing `self`) | memory never freed | `[weak self]` in escaping closures |
| Delegate not `weak` | retain cycle | `weak var delegate` + `AnyObject` protocol |
| Mutating a struct in a `let` | compile error, or a copy that changes nothing | `var`, or mutate in place |
| Array index out of range | crash | `indices`, `first`, `safe:` subscript |
| `String` index by `Int` | compile error (Swift strings are not random-access) | `index(_:offsetBy:)`, or work on `Array(s)`) |
| `MainActor` violation | UI update off the main thread | `@MainActor`, `await MainActor.run` |
| Task not cancelled | work continues after the view is gone | store the task, cancel on disappear |
| Date formatting without locale | wrong format in another locale | `Locale(identifier:)`, `ISO8601DateFormatter` |
| Floating money | rounding | `Decimal` |
| Force-cast `as!` | crash | `as?` + handle nil |

## Debugging
Xcode debugger (LLDB): `po object`, `p expression`, `bt`, breakpoints with conditions, "break on Swift error" for thrown errors. Memory graph for retain cycles (the purple exclamation). Instruments: Time Profiler, Allocations, Leaks, and the Swift Concurrency template for hangs. `swift test` output gives the failing assertion with file:line. A crash on a background thread with a UI symptom is a MainActor violation.

## Error decoder
`Unexpectedly found nil while unwrapping an Optional` → the `!`. `Fatal error: Index out of range` → a bad subscript. `EXC_BAD_ACCESS` → usually a deallocated object or a force-unwrap. `Type 'X' does not conform to protocol 'Y'` → a missing requirement; read the fix-it. Full table: `../core/error-message-decoder.md`.

## Performance
Instruments Time Profiler first. Wins: avoid repeated `Array(string)` conversions, use `reserveCapacity`, prefer `struct` and value semantics for hot data, avoid bridging to Objective-C in hot loops (`NSArray`/`NSDictionary`), reduce view body recomputation in SwiftUI (stable identity, `Equatable` views), lazy loading, image downsampling, `@inlinable` where measured.

## Review checklist
1. No force unwraps or force casts in production code.
2. Every escaping closure that captures `self` uses `[weak self]`.
3. Delegates are `weak`; protocols are `AnyObject`-constrained where needed.
4. UI work is `@MainActor`; tasks are cancellable.
5. `struct` used unless identity is required.
6. Money as `Decimal`; dates formatted with an explicit locale and timezone.
7. `swiftlint`/`swift-format` clean; tests cover the failure paths.
8. No `fatalError` on input the user can influence.
