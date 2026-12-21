# Swift

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm: OOP, protocol-oriented, functional. Static, nominal, strong; optionals are in the type system; `struct`/`enum` are value types, `class` is a reference type |
| Runtime or VM | None — AOT-compiled to native code through LLVM; ARC for memory; Swift runtime plus Objective-C interop on Apple platforms |
| Package and build tool | SwiftPM (`Package.swift`, `swift build`) for packages, CLIs, servers; Xcode + `xcodebuild` for apps |
| Test runner | Swift Testing (`@Test`, `#expect`) driven by `swift test`; XCTest for UI tests and older suites |
| Linter | SwiftLint (`swiftlint --strict`); `swift format lint` for layout rules |
| Formatter | `swift format` — swift-format ships inside the Swift 6+ toolchain |
| Debugger | LLDB, via Xcode or `lldb .build/debug/App` |
| Profiler | Instruments through `xcrun xctrace`: Time Profiler, Allocations, Leaks, SwiftUI, Concurrency |

## Snapshot

Swift is statically and nominally typed: protocol conformance is declared, not inferred from shape, and `any P` boxes a value while `some P` keeps it concrete. Memory is ARC, not tracing GC — the compiler inserts retain/release, so a strong reference held by a closure or a two-way delegate link is a leak no collector will ever reclaim. Concurrency is checked at compile time in Swift 6 language mode: `async`/`await` over structured `Task`/`TaskGroup`, `actor` for isolation, `Sendable` for values crossing isolation domains, and data races are errors rather than warnings. You build with `swift build`/`swift test` for packages or `xcodebuild` for apps, and ship native binaries — there is no VM or bytecode stage. Today it is the language of iOS, macOS, watchOS and visionOS apps, with a real secondary footprint in servers and CLIs (Vapor, swift-argument-parser) and embedded targets; its centre of gravity is still Apple-platform UI.

## Project structure

```
MyApp/                          Xcode app project root
  MyApp.xcodeproj               project file; merge conflicts here are pure pain
  MyApp/
    App/                        @main App struct, scene and app-level wiring
    Features/<Feature>/         one folder per screen: View, Model, ViewModel, service
    Core/
      Networking/               API client, request builders, error mapping
      Persistence/              SwiftData/Core Data stack, Keychain wrapper
      DesignSystem/             colours, spacing, shared components
    Resources/                  Assets.xcassets, Localizable.xcstrings, Info.plist
  MyAppTests/                   unit tests (Swift Testing or XCTest)
  MyAppUITests/                 XCUITest flows, one file per journey
Packages/MyKit/                 local SPM package for code shared across targets
  Package.swift                 manifest: platforms, products, targets, deps
  Sources/MyKit/                library sources; one type per file
  Tests/MyKitTests/             tests mirroring Sources/ layout
```

Beginners put business logic and networking inside `View.body` or `viewDidLoad`, which makes it untestable and re-runs on every redraw. They also flatten everything into one `Models/` folder, so a feature's view, model and service end up three directories apart. And they commit `.build/`, `DerivedData/` and `*.xcuserstate`, then fight `project.pbxproj` merge conflicts instead of moving reusable code into a local SwiftPM package.

## Toolchain

```bash
# Install and pin a toolchain (macOS/Linux, official installer)
swiftly install latest
swiftly use 6.4

# Create projects
swift package init --type executable --name App     # Sources/App/App.swift + Tests
swift package init --type library --name MyKit
swift package init --type tool --name cli           # with swift-argument-parser
xcodegen generate                                    # optional: project.yml -> .xcodeproj

# Dependencies
swift package resolve                 # resolve Package.resolved
swift package update                  # move within declared version ranges
swift package show-dependencies

# Build, run, test
swift build
swift build -c release
swift build -c release --arch arm64 --arch x86_64   # universal binary
swift run App --verbose
swift test
swift test --filter MyTests.ParserTests
swift test --parallel
swift test --enable-code-coverage
swift build --sanitize=thread         # data-race detector
swift test --sanitize=address         # use-after-free / overflow

# Type-check a single file without linking
swiftc -typecheck Sources/MyKit/Parser.swift

# Lint and format
swift format --in-place --recursive Sources Tests
swift format lint --strict --recursive Sources      # non-zero exit on violations
swiftlint --strict
swiftlint --fix

# Apps
xcodebuild -scheme MyApp -showdestinations
xcodebuild -scheme MyApp -destination 'platform=iOS Simulator,name=<device from above>' build
xcodebuild -scheme MyApp -destination 'platform=iOS Simulator,name=<device>' test

# Package for distribution
xcodebuild -scheme MyApp -configuration Release -archivePath build/MyApp.xcarchive archive
xcodebuild -exportArchive -archivePath build/MyApp.xcarchive -exportPath build/ipa -exportOptionsPlist Export.plist
```

## Idioms that matter

- **`let` by default, `var` only where mutation is the point.** Mutation sites become greppable and the compiler blocks accidental writes through a shared reference.
- **Reach for `struct`/`enum`; use `class` only for identity, shared mutable state, or Objective-C interop.** Value semantics remove aliasing bugs, and copying is cheap because `Array`, `String`, `Dictionary` and `Set` are copy-on-write.
- **`guard let` at the top of a function, not nested `if let`.** Preconditions read as a contract, the happy path stays at one indent level, and the early return is enforced by the compiler.
- **Never `!` in shipping code.** The crash lands far from the nil, so the stack trace points at the victim rather than the cause; use `guard let`, `??`, or change the type so nil is unrepresentable.
- **Model state as an `enum` with associated values, not a bag of booleans.** Illegal states become unrepresentable and `switch` exhaustiveness turns a missed case into a compile error.
- **`some P` on returns, `any P` only for heterogeneous storage.** `some` keeps static dispatch and inlining; `any` boxes the value and dispatches through a witness table on every call.
- **An `actor` protects state only between suspension points.** Any `await` inside an actor method lets another call interleave, so re-read the state after the await or finish check-and-mutate in one non-suspending step.
- **`Task {}` inherits the caller's actor and priority; `Task.detached` inherits neither.** Prefer `async let` and `withTaskGroup` so cancellation and errors propagate to the parent instead of leaking.
- **Escaping closures that capture `self` need `[weak self]`; `unowned` only when the closure provably cannot outlive the object.** A wrong `unowned` is a crash under load, not a leak you can measure later.
- **`String` is a collection of grapheme clusters, not bytes or UTF-16.** Index with `String.Index` and `index(_:offsetBy:)`; convert to `[Character]` once if you truly need integer offsets, and use `unicodeScalars`/`utf8` for protocol work.
- **Money in `Decimal`; dates through an explicit `Calendar`, `TimeZone` and `Locale`.** `Double` money drifts at the third decimal, and the default locale is whatever the device is set to, so tests pass in one country and fail in another.
- **`try?` erases the reason a call failed.** Use `try` with `do/catch`, or `Result` when the caller must branch; `fatalError`/`precondition` are for broken invariants, never for input the user controls (`assert` is compiled out in release).

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Force unwrap `!` or force cast `as!` | `Unexpectedly found nil`, far from the nil's origin | `guard let` / `as?` with a handled nil branch |
| Closure retains `self` | Memory grows per screen visit; `deinit` never runs | `[weak self]` in escaping closures; break the cycle in `deinit` |
| Delegate stored strongly | Feature screen leaks after dismissal | `weak var delegate: (any Delegate)?` with an `AnyObject` protocol |
| Actor reentrancy | Two requests interleave and both pass a "not cached" check | Re-check state after every `await`; keep check-and-set in one step |
| Heavy work on the main actor | Beachball, dropped frames, watchdog kill on launch | Move to `@concurrent`/a `Task` off the main actor; `await MainActor.run` only for UI |
| Task not cancelled | Stale results overwrite newer state after navigation | Hold the `Task`, cancel in `onDisappear`/`deinit`, check `Task.isCancelled` |
| `String` indexed by `Int` | Compile error, or `String.Index` arithmetic that crashes on emoji | `index(_:offsetBy:)`, `firstIndex(of:)`, or `Array(s)` |
| Struct mutated through a copy | The original never changes; a "bug" that is actually value semantics | Mutate the `inout`/returned value; classes only where identity matters |
| `Array` subscript out of range | `Fatal error: Index out of range` on empty or short data | `indices`, `first`, `dropFirst`, or bounds check before subscripting |
| `try?` swallowing a decode error | Silent empty list in the UI, no log | `do/catch` and surface or log the `DecodingError` case |
| `JSONDecoder` key/date mismatch | Whole response decodes to `nil` while the server is healthy | Explicit `CodingKeys`, `keyDecodingStrategy`, `dateDecodingStrategy` |
| Floating-point money | One-cent drift, totals that do not reconcile | `Decimal`, or integer minor units |
| Date formatting without locale/timezone | Correct on the developer's machine, wrong for users | `Date.FormatStyle` with explicit `locale`/`timeZone`, or ISO 8601 for the wire |
| `Sendable` violation across a `Task` | Crash or corrupted state only under load | Make the type immutable and `Sendable`, or isolate it to one actor |
| `Hashable` inconsistent with `==` | Element "disappears" from a `Set` or `Dictionary` | Hash only immutable fields; never mutate a key after insertion |
| SwiftUI state in the wrong place | State resets, or two views disagree | `@State` for view-local, `@Observable` model for shared, stable `.id` for identity |
| Retained images / no cache eviction | Memory warning, then jetsam kill on older devices | `NSCache` with a cost limit and downsampled images |
| Blocking synchronous I/O in an async function | UI freezes despite `async` code | Bridge with `withCheckedContinuation` over a background queue, or use an async API |

## Debugging

Attach LLDB to a SwiftPM binary (`swift build && lldb .build/debug/App`) or use Xcode's debugger for an app target; both are the same LLDB underneath.

```bash
swift build
lldb .build/debug/App
# then, inside lldb:
#   run                     start the process
#   b Parser.parse           break by name
#   br set -E swift_error    break whenever a Swift error is thrown
#   po viewModel.state       print an object with its description
#   frame variable           print locals in the current frame
#   bt                       full backtrace
#   thread list              every thread, with the crashing one marked
```

```bash
swift test --sanitize=thread                 # actor/Sendable violations
swift test --sanitize=address                # use-after-free, buffer overrun
xcrun xctrace list templates                 # what Instruments can record
xcrun xctrace record --template 'Time Profiler' --launch -- .build/release/App
xcrun xctrace record --template 'Leaks' --launch -- .build/release/App
```

A Swift stack trace is symbolicated already in Xcode and reads bottom-up: frames above the crash are your callers, frames below are the runtime. `EXC_BREAKPOINT`/`__pthread_kill` in frame 0 with your code just below is a trap — a force unwrap, a failed `precondition`, an out-of-range subscript, or an `unowned` that died. `EXC_BAD_ACCESS` at a low or `0xdeadbeef`-ish address is a message to a deallocated object, and the frame above it is where the dangling reference was used, not where it was created.

Three tells that identify the usual culprit: a leak that grows once per screen visit is a closure capturing `self` or a strong delegate; a crash whose stack passes through a `!` or `as!` in a model-mapping file is bad server data meeting optimistic decoding; and a UI hang whose trace shows synchronous work inside a `@MainActor` function is a concurrency annotation on top of blocking I/O.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Unexpectedly found nil while unwrapping an Optional value` | A `!` (or IUO) hit nil | Replace with `guard let`/`??`; log the payload that produced nil |
| `Fatal error: Index out of range` | Subscript past `count` | Use `indices`, `first`, or check `isEmpty` first |
| `Type 'X' does not conform to protocol 'Y'` | A required member is missing or mis-typed | Apply the compiler fix-it; check for a typo in the requirement's exact signature |
| `Value of optional type 'X?' must be unwrapped` | Using an optional as if it were non-optional | `if let`, `guard let`, `??`, or `map` |
| `Main actor-isolated property 'x' can not be referenced from a nonisolated context` | Reaching UI state off the main actor | `await MainActor.run { … }`, or mark the caller `@MainActor` |
| `Capture of 'self' with non-Sendable type … in a @Sendable closure` | Shared mutable state crossing an isolation boundary | Make the type `Sendable`, isolate it in an actor, or pass a snapshot value |
| `Simultaneous accesses to 0x…, but modification requires exclusive access` | Two references to the same value, one mutating | Copy first, or restructure so the mutation is not re-entrant |
| `Escaping closure captures mutating 'self'` | A struct method escaping its own mutation | Capture the needed values, or make it a class/actor |
| `Switch must be exhaustive` | A new `enum` case is unhandled | Add the case; do not reach for `default` on your own enums |
| `Initializer 'init()' is inaccessible due to 'internal' protection level` | Cross-module access without `public` | Mark the type and its `init` `public`; `@inlinable` also needs `public` |
| `Cannot assign to property: 'self' is immutable` | Mutating through a `let` or a non-`mutating` method | `var`, or mark the method `mutating` |
| `Value of type 'X' has no member 'y'` | Wrong type at the call site, or a missing import | Read the inferred type; import the module that declares the member |
| `EXC_BAD_ACCESS (code=1, address=0x…)` | Message to freed memory | Enable Zombie Objects, then find who over-released or who held `unowned` |
| `libc++abi: terminating with uncaught exception of type NSException` | An Objective-C exception Swift cannot catch | Add a breakpoint on `objc_exception_throw`; validate the collection/index that raised it |

## Performance

The cost is rarely arithmetic. It is work on the main thread, SwiftUI re-evaluating bodies, image decode and downsampling, `Codable` on large payloads, and Objective-C bridging (`NSNumber`, `NSArray`, `NSString`) inside loops. Measure with Instruments' Time Profiler on a **release** build first, then the SwiftUI instrument for view-body counts and the Allocations instrument for steady-state growth.

Wins in order:

1. Get blocking I/O, decoding and image work off the main actor; this is usually the whole problem.
2. Reduce SwiftUI invalidation: narrow `@Observable` reads to the properties a view uses, keep view identity stable, split large bodies, avoid re-creating formatters or dates in `body`.
3. Downsample images at decode time to the display size, cache them in an `NSCache` with a cost limit, and never decode full-resolution photos into a list.
4. Decode JSON off the main thread and into small DTOs; `Codable` synthesis is fast, but allocating huge intermediate structures is not.
5. Kill ObjC bridging in hot loops: stay in Swift collections, avoid `NSNumber` boxing, avoid `NSString` round-trips for string work.
6. Pre-size collections with `reserveCapacity`, iterate with `for x in array` rather than index loops, and prefer `ContiguousArray` when the buffer must be contiguous.
7. Prefer generics/`some` over `any` in hot paths to keep static dispatch and specialisation, and enable whole-module optimisation in release.
8. Batch and lazy-load: paginate, use `LazyVStack`, and cancel in-flight work when the user scrolls past.

The optimisation that wastes time: hand-tuning with `@inline(__always)`, `unowned` instead of `weak`, or replacing `map` with a manual loop before profiling. ARC traffic and closure syntax almost never show up in a real profile; the main-thread block and the re-render do.

## Security

- **Secrets in the app bundle.** API keys in `Info.plist`, a `.swift` constant, or `UserDefaults` are extractable with `strings` on the IPA. Ship no long-lived secrets in the client; proxy through your backend, and store tokens in the Keychain.
- **Weak Keychain accessibility.** The default item class can end up readable after first unlock. Use `kSecAttrAccessibleWhenUnlockedThisDeviceOnly` for tokens and `SecAccessControl` with `.biometryCurrentSet` when biometrics gate the item.
- **Broken TLS trust.** A `URLSessionDelegate` that calls `useCredential` with a server-trust derived from `SecTrustGetCertificateAtIndex` without evaluating the chain, or that returns `URLCredential(trust:)` blindly, accepts any certificate. Evaluate with `SecTrustEvaluateWithError`, and if you pin, pin a SPKI hash with a rotation plan and a kill switch.
- **ATS disabled globally.** `NSAllowsArbitraryLoads` in `Info.plist` turns off transport security app-wide for one legacy endpoint. Use per-domain `NSExceptionDomains` with the narrowest scope, and prefer fixing the endpoint.
- **Unvalidated deep links and URL schemes.** Custom schemes can be claimed by any installed app, so treating a `myapp://reset?token=` payload as trusted enables token injection. Use Universal Links, validate the host and path, and never act on a token that did not come from your own server flow.
- **WebView bridges.** `WKScriptMessageHandler` plus `evaluateJavaScript` with interpolated strings gives any page script native powers. Whitelist message names, never interpolate untrusted strings into JS, and disable navigation to non-allowlisted hosts in `decidePolicyFor`.
- **Sensitive data in logs and snapshots.** `print`/`os_log` of tokens lands in the device log and in crash reports; the app-switcher snapshot shows the last screen. Use `Logger` with `privacy: .private`, and cover or blur sensitive views on `sceneWillResignActive`.
- **Unprotected local files and backups.** Files written without `FileProtectionType.complete` and databases inside a backed-up container end up in iCloud/iTunes backups in plaintext. Set protection classes explicitly and mark secrets as excluded from backup.

## Review checklist

1. No `!`, `try!` or `as!` outside tests and provably-safe initialisers.
2. Every escaping closure capturing `self` uses `[weak self]`; delegates are `weak` and their protocols are `AnyObject`-bound.
3. Every `await` inside an actor is followed by a re-check of the state it depends on.
4. UI mutations are `@MainActor`; long work is `@concurrent` or on a `Task` that is stored and cancelled.
5. `struct`/`enum` used unless identity or shared mutation is genuinely required.
6. Money is `Decimal` or integer minor units; dates formatted with an explicit locale and timezone.
7. Errors are handled, not discarded: no bare `try?` on network or decode calls without a log or fallback.
8. Types crossing isolation boundaries are `Sendable` and immutable; no shared mutable class in a `Task`.
9. `swift format lint --strict` and `swiftlint --strict` pass; new public API is documented and tested.
10. No `fatalError`/`precondition` on data that comes from a server, a file, or the user.
11. Tests cover the failure paths (nil payload, malformed JSON, empty list), not just the happy path.
12. No secrets, debug endpoints or verbose logging left in the diff.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://docs.swift.org/swift-book/documentation/the-swift-programming-language/](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/)
