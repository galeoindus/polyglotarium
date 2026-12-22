# Swift

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm: OOP, protocol-oriented, functional. Static, nominal, strong; optionals are in the type system; `struct`/`enum` are value types, `class` is a reference type |
| Runtime or VM | None — AOT-compiled to native code through LLVM; ARC for memory; the Swift runtime plus Objective-C interop on Apple platforms |
| Package and build tool | SwiftPM (`Package.swift`, `swift build`) for packages, CLIs, servers; Xcode + `xcodebuild` for app bundles and anything needing signing |
| Test runner | Swift Testing (`@Test`, `#expect`) and XCTest, both discovered by `swift test`; XCUITest for UI journeys |
| Linter | SwiftLint (`swiftlint --strict`); `swift format lint` for layout rules |
| Formatter | `swift format` — swift-format ships inside the toolchain from Swift 6.0; `swiftlint --fix` covers a small subset |
| Debugger | LLDB, through Xcode or `lldb .build/debug/App` |
| Profiler | Instruments via `xcrun xctrace`: Time Profiler, Allocations, Leaks, SwiftUI, Concurrency, Hangs |
| Release cadence | Major releases roughly twice a year alongside Xcode betas (6.0 in September 2024, 6.2 in autumn 2025, 6.4 on 15 September 2026), patch releases between — check the swift.org blog for the current one |
| Concurrency model | Structured concurrency: `async`/`await`, `Task`/`TaskGroup`, `actor` isolation, `Sendable`; data races are compile errors in Swift 6 language mode |
| Memory management | ARC — the compiler inserts retain/release; reference cycles are yours to break, no collector will do it |
| Where it is used | iOS, macOS, watchOS, tvOS, visionOS apps and frameworks; servers (Vapor, Hummingbird); command-line tools; Swift Embedded on microcontrollers |
| Stability | ABI-stable on Apple platforms since Swift 5.0 (2019), module stability via `.swiftinterface`; Linux links the Swift runtime into the binary |

## Snapshot

Swift is statically and nominally typed: protocol conformance is declared, not inferred from shape, so `any P` boxes a value behind a witness table while `some P` keeps it concrete and inlinable. Memory is ARC, not tracing GC — the compiler inserts retain/release pairs, so a strong reference held by a closure, or a two-way delegate link, is a leak no collector will ever reclaim. Concurrency is checked at compile time in Swift 6 language mode: `async`/`await` over structured `Task`/`TaskGroup`, `actor` for isolation, `Sendable` for values crossing isolation domains, and a data race is an error rather than a warning. You build with `swift build`/`swift test` for packages or `xcodebuild` for apps, and ship native binaries — no VM, no bytecode, no JIT in the shipping path.

Two settings matter more than the version number: the language *mode* (`-swift-version 5` gives warnings for concurrency violations, `6` gives errors) and the toolchain that compiles it. Most projects in 2025-26 sit in between — a package enables `StrictConcurrency` as an upcoming feature on Swift 5 mode, migrates target by target, then flips to 6. Know which mode a target compiles in before you blame the compiler for noise.

The centre of gravity is Apple-platform UI, with a real secondary footprint in servers and CLIs (Vapor, swift-argument-parser, Hummingbird) and embedded targets. `FoundationEssentials` (Swift 6) is the cross-platform Foundation without ICU; on Linux some full-`Foundation` APIs are still missing.

## History and versions

Which release introduced a feature tells you the minimum deployment target, which is the real constraint on most code.

- Swift 4.0 (2017): `Codable`, multi-line strings, one-sided ranges.
- Swift 5.0 (2019): ABI stability on Apple platforms, `Result`, raw strings.
- Swift 5.5 (2021): `async`/`await`, actors, `Task`, `AsyncSequence`, `TaskLocal`. The concurrency runtime back-deploys to iOS 13 / macOS 10.15.
- Swift 5.9 (2023): macros (which is where `@Observable` comes from), `if`/`switch` as expressions, parameter packs, `consuming`/`borrowing`.
- Swift 6.0 (2024): Swift 6 language mode with strict concurrency as errors, Swift Testing in the toolchain, `swift format` in the toolchain, `sending` results.
- Swift 6.1 / 6.2 (2025): `@concurrent` for explicitly off-actor async functions, a `defaultIsolation` / `-default-isolation MainActor` setting that makes single-threaded app code the default, better `InlineArray`.

`swift --version` prints the toolchain; `#if swift(>=6.0)` is the in-source check. A package manifest starts with `// swift-tools-version: 6.0`, and that comment — not the compiler — decides which manifest API and which default language mode the package gets.

## Language tour

A complete program, the shape most CLIs converge on: a value type for state, an explicit error path, no force unwraps.

```swift
// Sources/wordcount/WordCount.swift
struct WordCount {
    private(set) var counts: [String: Int] = [:]

    mutating func add(_ text: String) {
        for word in text.split(whereSeparator: { !$0.isLetter && !$0.isNumber }) {
            counts[word.lowercased(), default: 0] += 1
        }
    }

    var top: [(word: String, count: Int)] {
        counts.sorted {
            if $0.value != $1.value { return $0.value > $1.value }
            return $0.key < $1.key
        }
        .prefix(3)
        .map { (word: $0.key, count: $0.value) }
    }
}
```

```swift
// Sources/wordcount/main.swift
import Foundation

var counter = WordCount()

do {
    for path in CommandLine.arguments.dropFirst() {
        counter.add(try String(contentsOfFile: path, encoding: .utf8))
    }
} catch {
    FileHandle.standardError.write(Data("wordcount: \(error)\n".utf8))
    exit(1)
}

for entry in counter.top {
    print("\(entry.count)\t\(entry.word)")
}
```

Four load-bearing details. `counts[word, default: 0] += 1` is the only ergonomic increment — `counts[word]! += 1` is a crash waiting for the first occurrence. `split(whereSeparator:)` takes a closure and returns `Substring`s with no allocation, unlike `components(separatedBy:)`. `private(set)` keeps storage readable outside and writable only inside. And `main.swift` is special: top-level code is legal only in a file with that exact name, and you cannot also use `@main` in the same module.

The type system, in one page — exhaustive `switch` over associated values is the payoff:

```swift
enum Outcome: Equatable {
    case ok(bytes: Int)
    case failed(reason: String, retryable: Bool)
}

let summary = outcomes.map { outcome -> String in
    switch outcome {
    case .ok(let bytes):                  return "ok \(bytes)B"
    case .failed(let reason, let retry):  return retry ? "retry: \(reason)" : "give up: \(reason)"
    }
}
// Adding a case breaks this build. That is the point.
```

Protocols with associated types are the workhorse abstraction, and `some` versus `any` decides whether you pay for a witness table: `func makeDecoder() -> some Decoder` returns one concrete type with static dispatch, `[any Decoder]` boxes values behind a witness table. An associated type plus a `typealias` in the conforming type is all it takes.

Generics are constrained by `where` clauses and protocol composition rather than inheritance — `extension Sequence where Element: Comparable { func isSorted() -> Bool { zip(self, dropFirst()).allSatisfy { $0 <= $1 } } }` is the whole idea.

Property wrappers and result builders are how SwiftUI and `@Observable` work, so you meet them whether or not you write them: a wrapper is a struct with a `wrappedValue`, and `@Clamped(0...100) var level: Int` is sugar for storage plus an `init(wrappedValue:)`.

## Memory, ownership and ARC

There is no collector and no mark-and-sweep pause: the compiler emits `swift_retain`/`swift_release` around every strong assignment, and an object dies the instant its count reaches zero. That gives deterministic `deinit` — which people rely on for closing files, cancelling tasks and releasing caches — and it gives you cycles that nothing will ever collect.

Four reference kinds, and the compiler enforces the difference:

- **Strong (default).** `var x = Foo()` retains; the local releases at scope exit. Storing a strong reference in a property of an object that the reference itself owns is the cycle.
- **`weak`.** Zeroing. `weak var delegate: (any Delegate)?` becomes `nil` automatically when the target dies, so reading it is always safe and always optional. Requires a class type or an `AnyObject`-bound protocol — a `weak` to a `struct` does not compile.
- **`unowned`.** Non-zeroing and non-optional. No refcount traffic, no `nil` check, and a dangling read is undefined behaviour that usually shows up as `EXC_BAD_ACCESS` at an address near zero. Only for a lifetime you can prove: a child pointing at a parent that owns it.
- **`unowned(unsafe)`.** Same, minus the runtime assertions. It exists for Objective-C interop; do not reach for it in Swift.

Copy-on-write is the other half of the model, and it is why value semantics are cheap:

```swift
var a = Array(0..<1_000_000)   // one buffer, one owner
var b = a                      // still one buffer; refcount on the storage is 2
b[0] = 99                      // isUniquelyReferenced fails, so the buffer is copied
print(a[0], b[0])              // 0 99
```

`Array`, `Dictionary`, `Set` and `String` all work this way, so passing a large array into a function is a retain, not a memcpy. The cost appears when a function takes `inout` of a value that is also referenced elsewhere — the copy happens at the mutation, which is why a hot loop that appends to an `inout` array parameter can be slower than one that owns its buffer.

A cycle, and the one-line fix:

```swift
final class Feed {
    var onRefresh: (() -> Void)?
    deinit { print("Feed deinit") }        // never prints while the cycle exists
}

final class Controller {
    let feed = Feed()
    func wire() {
        // Before: feed -> closure -> controller -> feed. Neither is ever freed.
        // feed.onRefresh = { self.reload() }
        feed.onRefresh = { [weak self] in self?.reload() }
    }
    func reload() {}
}
```

`deinit` is your cycle detector. If a view controller's `deinit` does not fire after dismissal, something holds it: a closure capturing `self` strongly, a `Timer` with a target, a `NotificationCenter` observer with a selector, a strong delegate, or a `DispatchSourceTimer` whose handler captures `self`.

Swift 5.9 added noncopyable types for the cases where even one retain is too much:

```swift
struct FileDescriptor: ~Copyable {
    private let fd: Int32

    init(path: String) throws {
        let handle = open(path, O_RDONLY)
        guard handle >= 0 else { throw POSIXError(.ENOENT) }
        self.fd = handle
    }

    deinit { close(fd) }                   // legal on a noncopyable struct

    borrowing func size() -> Int64 {
        var st = stat()
        fstat(fd, &st)
        return Int64(st.st_size)
    }
}

// `let f = try FileDescriptor(path: ...)` cannot be duplicated, copied into an
// array, or captured by an escaping closure. Passing it to a non-`borrowing`
// parameter consumes it, and the deinit runs at that point.
```

`InlineArray<4, Int>` (Swift 6.2, SE-0453) and `Span` (Swift 6.2, SE-0447) finish the story for numeric work: a fixed-size array stored inline with no heap allocation, and a non-escaping view over contiguous memory that the compiler can prove does not outlive its owner. Both are new enough that you should check the current release before depending on them in shared code.

## Macros and metaprogramming

Swift has no preprocessor and no runtime reflection over your types, so macros are the compile-time extension point: a separate compiler-plugin target parses the call site with SwiftSyntax and returns source text that is type-checked in place. They are syntax-directed and hygienic-ish (the expansion is real code in your module), which is why `@Observable`, `@Model`, `#Predicate` and `#Preview` all ship as macros rather than compiler magic.

Two roles, declared on the macro's own signature:

- **Freestanding** — used where an expression or declaration would go: `@freestanding(expression)` for `#stringify(x)`, `@freestanding(declaration)` for something like `#warning`-style generated declarations.
- **Attached** — decorates an existing declaration: `@attached(member)` adds members, `@attached(peer)` adds siblings, `@attached(accessor)` writes getters/setters, `@attached(extension)` adds conformances, `@attached(memberAttribute)` decorates members.

A working freestanding expression macro, in full:

```swift
// Sources/StringifyMacros/StringifyMacros.swift — the compiler plugin
import SwiftCompilerPlugin
import SwiftSyntax
import SwiftSyntaxBuilder
import SwiftSyntaxMacros

@main
struct StringifyPlugin: CompilerPlugin {
    let providingMacros: [Macro.Type] = [StringifyMacro.self]
}

public struct StringifyMacro: ExpressionMacro {
    public static func expansion(
        of node: some FreestandingMacroExpansionSyntax,
        in context: some MacroExpansionContext
    ) -> ExprSyntax {
        guard let argument = node.arguments.first?.expression else {
            return "0"
        }
        // \(literal:) quotes the description as a Swift string literal.
        return "(\(argument), \(literal: argument.description))"
    }
}
```

The library that declares it, and the manifest that wires the two targets together:

```swift
// Sources/Stringify/Stringify.swift
@freestanding(expression)
public macro stringify<T>(_ value: T) -> (T, String) =
    #externalMacro(module: "StringifyMacros", type: "StringifyMacro")

let (value, source) = #stringify(1 + 2)   // (3, "1 + 2")
```

```swift
// Package.swift
.macro(
    name: "StringifyMacros",
    dependencies: [
        .product(name: "SwiftSyntaxMacros", package: "swift-syntax"),
        .product(name: "SwiftCompilerPlugin", package: "swift-syntax"),
    ]
),
.target(name: "Stringify", dependencies: ["StringifyMacros"]),
```

Three practical rules. Pin `swift-syntax` to the tag matching your toolchain (`swift-syntax` 601.0.x for Swift 6.1, 602.0.x for 6.2) — a mismatch fails at load time with a plugin error, not a compile error in your code. Macro targets do not ship in the product, so a macro-using library is source-only for consumers on a different toolchain; if that matters, ship the generated code instead. And every macro expansion is compiled, so `@Observable` on a large class and `#Predicate` chains are real build time — worth knowing when a 40-line file takes eight seconds to type-check.

`swiftc -dump-macro-expansions` prints what each macro produced, which is the only sane way to debug one:

```bash
swift build -Xswiftc -dump-macro-expansions 2>&1 | less
```

## Project structure

```text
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
  Tests/MyKitTests/             tests mirroring the Sources/ layout
```

The common mistake is business logic and networking inside `View.body` or `viewDidLoad`, which makes it untestable and re-runs it on every redraw. The next is flattening everything into one `Models/` folder, so a feature's view, model and service end up three directories apart. Then committing `.build/`, `DerivedData/` and `*.xcuserstate`, and fighting `project.pbxproj` merge conflicts instead of moving reusable code into a local package. Minimum `.gitignore`: `.build/`, `DerivedData/`, `*.xcuserstate`, `xcuserdata/`, `.swiftpm/`.

`Package.resolved` is a judgement call: commit it for apps (reproducible builds of what you ship), leave it out for libraries so consumers resolve their own graph. In Xcode it lives under `MyApp.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved`.

## Toolchain

```bash
# Install and pin a toolchain (macOS/Linux, official installer)
swiftly install latest
swiftly use latest                    # or the exact version CI pins
swift --version

# Create projects
swift package init --type executable --name wordcount   # Sources/wordcount + Tests
swift package init --type library --name MyKit
swift package init --type tool --name cli               # with swift-argument-parser
xcodegen generate                                        # optional: project.yml -> .xcodeproj

# Dependencies
swift package update                  # move within declared version ranges

# Build, run, test
swift build
swift build -c release
swift build --show-bin-path                         # where the product actually landed
swift run wordcount --verbose
swift test
swift test --filter WordCountTests
swift test --parallel
swift test --enable-code-coverage
swift test --sanitize=thread                        # data-race detector
swift test --sanitize=address                       # use-after-free, buffer overrun

# Type-check one file without linking
swiftc -typecheck Sources/MyKit/Parser.swift

# Lint and format
swift format --in-place --recursive Sources Tests
swift format lint --strict --recursive Sources      # non-zero exit on violations
swiftlint --strict

# Apps
xcodebuild -scheme MyApp -showdestinations
xcrun simctl list devices available
xcodebuild -scheme MyApp -destination 'platform=iOS Simulator,name=iPhone 16' test

# Package for distribution
xcodebuild -scheme MyApp -configuration Release -archivePath build/MyApp.xcarchive archive
xcodebuild -exportArchive -archivePath build/MyApp.xcarchive -exportPath build/ipa -exportOptionsPlist Export.plist
```

The build path (`.build/debug`, `.build/release`) is an implementation detail — read it from `--show-bin-path` instead of hard-coding it in scripts. `swift build -Xswiftc -warnings-as-errors` makes CI fail on warnings with no extra config file, and `-Xswiftc` forwards anything else to the frontend.

Beyond build and test, four commands earn their place in a Makefile. `swift package show-dependencies --format json` gives you the resolved graph (useful when two dependencies disagree on a third). `swift package resolve` fails loudly on an unsatisfiable range before the build starts. `swift package diagnose-api-breaking-changes main` diffs your public API against a git ref using the checked-in `.swiftinterface` baseline, which is the only automated answer to "did I break consumers". And `swift package plugin --list` shows which build tools the graph provides — `swift-format` and DocC both ship as plugins now, so `swift package plugin --allow-writing-to-package-directory generate-documentation` builds docs without a separate tool install.

Formatting configuration is a file, not a flag, and it is read from the package root upward:

```json
{
  "version": 1,
  "lineLength": 110,
  "indentation": { "spaces": 4 },
  "respectsExistingLineBreaks": true,
  "rules": {
    "AllPublicDeclarationsHaveDocumentation": false,
    "NeverForceUnwrap": true,
    "OrderedImports": true
  }
}
```

`swift format` writes `.swift-format` with `--configuration` pointing anywhere; without a file it uses defaults, which are Apple's style and will reformat a house style into theirs. Decide once, commit the file, and make CI run `lint` so nobody has to argue about it in review. The same JSON is accepted by Xcode 16's Format File command, so the editor and CI agree.

Cross-compiling is a flag on the toolchain, not a separate SDK install: `swift build --triple x86_64-unknown-linux-gnu` on a macOS host needs a matching SDK, and `swift build --static-swift-stdlib` produces a binary that does not depend on the Swift runtime being installed. Both are worth knowing before you discover that a Linux container image built from `swift:6.1` and one built from `ubuntu:24.04` behave differently.

## SwiftPM, Xcode, and the command line

The one thing to internalise: SwiftPM builds executables and libraries, Xcode builds app bundles. SwiftPM will not produce a signed `.app` or `.ipa`, will not process `Info.plist` with build-setting substitution, will not compile `.xcassets` into `Assets.car` for an iOS app, and will not run code signing. So:

- Library, CLI, server, plugin, anything cross-platform: SwiftPM only, no `.xcodeproj`, CI runs `swift build && swift test`.
- App: an Xcode project that *depends on* local SwiftPM packages for the reusable parts. The package holds the testable code; the app target stays thin.

```swift
// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "WordKit",
    platforms: [.macOS(.v14), .iOS(.v17), .watchOS(.v10)],
    products: [
        .library(name: "WordKit", targets: ["WordKit"]),
        .executable(name: "wordcount", targets: ["wordcount"]),
    ],
    dependencies: [
        .package(url: "https://github.com/apple/swift-argument-parser.git", from: "1.5.0"),
    ],
    targets: [
        .target(name: "WordKit", swiftSettings: [.enableUpcomingFeature("ExistentialAny")]),
        .executableTarget(
            name: "wordcount",
            dependencies: ["WordKit", .product(name: "ArgumentParser", package: "swift-argument-parser")]
        ),
        .testTarget(name: "WordKitTests", dependencies: ["WordKit"]),
    ]
)
```

`platforms:` is a floor, not a ceiling — omit a platform you do not test, because listing it claims support. `.enableUpcomingFeature` adopts a Swift 6 rule one at a time. `.unsafeFlags` is banned for anything consumed as a dependency, which is why settings that matter belong in `swiftSettings` or in the Xcode target. Resources go through `resources: [.process("Resources")]` (flattened, transformed) or `.copy("Fixtures")` (byte-for-byte); in code they are reachable only via `Bundle.module`, which exists only in a target that declares them.

The two-way bridge, where teams get stuck:

```bash
# Xcode project -> local package: drag Packages/MyKit in, or File > Add Package Dependencies
xcodebuild -resolvePackageDependencies -scheme MyApp

# Build a package inside an Xcode workspace from CI
# Inspect what Xcode actually did
xcodebuild -showBuildSettings -scheme MyApp | grep -E 'SWIFT_VERSION|IPHONEOS_DEPLOYMENT_TARGET'
xcodebuild -scheme MyApp -derivedDataPath build/DerivedData build
```

`-derivedDataPath` inside the workspace is the difference between a CI cache that works and one that silently rebuilds everything. And `SWIFT_VERSION` in the Xcode target is the language *mode* (5 or 6), while the toolchain comes from `xcode-select -p` or `TOOLCHAINS`. Two different knobs — mismatching them is why "it compiles in Xcode but not in `swift build`".

## Concurrency

Structured concurrency means every child task has a parent that waits for it, so cancellation and error propagation are automatic. Unstructured (`Task { }`, `Task.detached`) is the escape hatch, and every unstructured task you forget to store is a task you cannot cancel.

```swift
struct FeedLoader {
    let client: APIClient

    // async let: concurrent children, joined at scope exit, cancelled together
    func loadHome() async throws -> Home {
        async let profile = client.profile()
        async let items = client.items(page: 1)
        return try await Home(profile: profile, items: items)
    }
}
```

An actor protects its state only between suspension points. That is the whole reentrancy story, and it is where the bugs live:

```swift
actor TokenStore {
    private var cached: String?
    private var inFlight: Task<String, Error>?

    func token(load: @Sendable @escaping () async throws -> String) async throws -> String {
        if let cached { return cached }
        if let inFlight { return try await inFlight.value }   // dedupe, do not start twice
        let task = Task { try await load() }
        inFlight = task                                       // set BEFORE the await
        defer { inFlight = nil }
        let value = try await task.value
        cached = value
        return value
    }
}
```

The naive version — check `cached`, `await load()`, assign `cached` — passes the check, suspends, and lets a second caller pass the same check. Nothing is corrupted (the actor serialises writes) but you have doubled traffic and defeated the cache. Re-establish state after every `await`.

Cancellation is cooperative: nothing stops a task for you, so a loop that never checks keeps running. Call `try Task.checkCancellation()` at the top of each iteration and `await Task.yield()` periodically so other work can run.

`Task {}` inherits the caller's actor context and priority; `Task.detached` inherits neither and drops `TaskLocal` values. In an app, the `.task { }` modifier cancels automatically when the view disappears — which is why it beats `onAppear { Task { ... } }`, where the task outlives the view.

Swift 6.2 adds `@concurrent` to mark an `async` function as running off the caller's actor, plus a `defaultIsolation` setting so a single-threaded app can make `MainActor` the default and stop annotating every type. Both are migration tools; check the toolchain supports them before writing them into shared code.

## Platform availability

Every Apple API has an availability window, and the compiler enforces it against your deployment target.

```swift
@available(iOS 17, macOS 14, *)
@Observable
final class Model { var items: [Item] = [] }

func makeView() -> some View {
    if #available(iOS 18, *) {
        return NewView()
    } else {
        return LegacyView()
    }
}
```

Two rules people trip over. `#available` in an `if` narrows only inside that branch — you cannot hoist it into a `let` and expect the compiler to track it. And `@available` on a type does not make its members available: every call site still needs its own guard.

`@backDeployed(before:)` lets a library inline a copy of a function into the caller so a new stdlib or framework API works below its introduction; it applies to functions only, and only when the library ships the implementation.

Conditional compilation is the other axis: `#if canImport(UIKit)` / `#elseif canImport(AppKit)` picks the platform image type, `#if os(Linux)` picks a path separator, and `#if DEBUG` depends on `-D DEBUG` — which Xcode sets for the Debug configuration and SwiftPM does *not* set for `swift build`. That asymmetry has shipped debug logging into release builds more than once: use `#if DEBUG` in an app, and an explicit `swiftSettings: [.define("DEBUG")]` or a package trait in a package. `@_spi(Internal)` exposes API to one consumer without documenting it — underscored, unstable, and the right answer only for a framework split you control.

## Interop and FFI

Three directions, three different mechanisms, and only one of them is pleasant.

**To Objective-C.** A Swift class inheriting `NSObject` can be exposed with `@objc` on individual members or `@objcMembers` on the type; only members representable in the ObjC runtime survive, so generics, `struct`s, `enum`s with associated values and default arguments are not visible. `#selector(handleTap(_:))` requires the method to be `@objc`. KVO needs `@objc dynamic`. The trap is that `@objc` forces dynamic dispatch through the ObjC message-send table, so annotating a hot method is a measurable slowdown, and `@objcMembers` on a model class quietly does it to everything.

```swift
@objc final class TapTarget: NSObject {
    @objc dynamic private(set) var taps = 0
    @objc func handleTap(_ sender: Any?) { taps += 1 }
}

let t = TapTarget()
t.perform(#selector(TapTarget.handleTap(_:)), with: nil)
```

**From C.** `import Darwin` on Apple platforms, `import Glibc` on Linux, or the module of a system library declared in `Package.swift` with `.systemLibrary(name: "czlib", pkgConfig: "zlib")`. Pointer types map directly (`UnsafePointer<CChar>` for `const char *`), and the pattern that keeps you safe is to never store a pointer past the call that produced it:

```swift
func crc32(of data: Data) -> UInt32 {
    data.withUnsafeBytes { raw in
        // `raw.baseAddress` is valid only inside this closure.
        UInt32(zlib_crc32(0, raw.bindMemory(to: Bytef.self).baseAddress, uInt(raw.count)))
    }
}
```

**Out to C.** `@_cdecl` gives a Swift function a C symbol and C calling convention so a C library can call back into you. It is underscored, it works, and it is the only supported route short of a wrapper:

```swift
@_cdecl("progress_cb")
public func progressCB(done: Int32, total: Int32) -> Int32 {
    guard total > 0 else { return 1 }        // non-zero asks the C side to abort
    print("\(done)/\(total)")
    return 0
}
```

**Function pointers as parameters.** `@convention(c)` is how you hand a Swift closure to an API that wants a bare function pointer. The closure must not capture anything, and the context argument is the only way to get state across:

```swift
final class Collector {
    var seen = 0
}

let collector = Collector()
let callback: @convention(c) (UnsafeMutableRawPointer?, Int32) -> Void = { ctx, n in
    guard let ctx else { return }
    Unmanaged<Collector>.fromOpaque(ctx).takeUnretainedValue().seen += Int(n)
}
// Pass Unmanaged.passUnretained(collector).toOpaque() as the context argument,
// and make sure the collector outlives the C call.
```

**To C++.** Swift 5.9 and later can import C++ headers directly with `-cxx-interoperability-mode=default` (`swiftSettings: [.interoperabilityMode(.Cxx)]` in a package). Value types, methods and namespaces come across; templates generally do not, and `std::string`/`std::vector` map to Swift types with a bridging cost. Treat it as a way to consume a C++ library, not to design a C++-flavoured Swift module.

**To Python, JS, Rust.** There is no supported in-process bridge. Expose a C ABI or an HTTP/Unix-socket boundary; `PythonKit` and `swift-bridge` exist and are third-party, so evaluate them as dependencies rather than as features of the language.

The interop cost that shows up in profiles is bridging, not calling: every `String` to `NSString` and `Int` to `NSNumber` conversion allocates. In a loop over a large collection coming from an ObjC API, convert once to a Swift `Array` at the boundary and stay in Swift collections inside.

## Idioms that matter

- **`let` by default, `var` only where mutation is the point.** Mutation sites become greppable and the compiler blocks accidental writes through a shared reference.
- **Reach for `struct`/`enum`; use `class` only for identity, shared mutable state, or Objective-C interop.** Value semantics remove aliasing bugs, and copying is cheap because `Array`, `String`, `Dictionary` and `Set` are copy-on-write.
- **`guard let` at the top of a function, not nested `if let`.** Preconditions read as a contract, the happy path stays at one indent, and the early return is enforced by the compiler.
- **Never `!` in shipping code.** The crash lands far from the nil, so the stack trace points at the victim rather than the cause; use `guard let`, `??`, or change the type so nil is unrepresentable.
- **Model state as an `enum` with associated values, not a bag of booleans.** Illegal states become unrepresentable and exhaustive `switch` turns a missed case into a compile error.
- **`some P` on returns, `any P` only for heterogeneous storage.** `some` keeps static dispatch and inlining; `any` boxes the value and dispatches through a witness table per call.
- **Escaping closures that capture `self` need `[weak self]`; `unowned` only when the closure provably cannot outlive the object.** A wrong `unowned` is a crash under load, not a leak you can measure later.
- **`String` is a collection of grapheme clusters, not bytes or UTF-16.** Index with `String.Index` and `index(_:offsetBy:)`; convert to `[Character]` once if you truly need integer offsets, and use `unicodeScalars`/`utf8` for protocol work.
- **Money in `Decimal`; dates through an explicit `Calendar`, `TimeZone` and `Locale`.** `Double` money drifts at the third decimal, and the default locale is whatever the device is set to, so tests pass in one country and fail in another.
- **`try?` erases the reason a call failed.** Use `try` with `do`/`catch`, or `Result` when the caller must branch; `fatalError`/`precondition` are for broken invariants, never for input the user controls (`assert` is compiled out in release).

## Common tasks, with code

Decoding JSON with dates is the most-repeated bug in the language, so here it is correctly:

```swift
struct Order: Decodable {
    let id: String
    let total: Decimal
    let placedAt: Date
}

func makeDecoder() -> JSONDecoder {
    let decoder = JSONDecoder()
    decoder.keyDecodingStrategy = .convertFromSnakeCase
    // `.iso8601` rejects fractional seconds; most servers send them.
    let withFraction = ISO8601DateFormatter()
    withFraction.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
    let plain = ISO8601DateFormatter()
    plain.formatOptions = [.withInternetDateTime]
    decoder.dateDecodingStrategy = .custom { decoder in
        let text = try decoder.singleValueContainer().decode(String.self)
        if let date = withFraction.date(from: text) ?? plain.date(from: text) { return date }
        throw DecodingError.dataCorrupted(
            .init(codingPath: decoder.codingPath, debugDescription: "bad timestamp: \(text)"))
    }
    return decoder
}
```

A network call that fails well returns the status and a prefix of the body rather than a bare `URLError`, and never trusts `(data, response)` without casting first:

```swift
func get(_ url: URL, token: String?) async throws -> Data {
    var request = URLRequest(url: url)
    request.timeoutInterval = 15
    if let token { request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization") }
    let (data, response) = try await URLSession.shared.data(for: request)
    guard let http = response as? HTTPURLResponse else { throw URLError(.badServerResponse) }
    guard (200..<300).contains(http.statusCode) else {
        throw APIError.status(http.statusCode, body: String(decoding: data, as: UTF8.self))
    }
    return data
}
```

Reading a large file without loading it: `for try await line in URL(fileURLWithPath: path).lines { ... }` is an `AsyncSequence` over the bytes (iOS 15+/macOS 12+). Credentials belong in the Keychain: `SecItemAdd` with a `ThisDeviceOnly` accessibility class (never synced off the device, readable only while it is open), delete-then-add so it is idempotent, and check the `OSStatus` return instead of ignoring it.

A list that does not rebuild every row on each keystroke: keep the model in `@State` as an `@Observable` class, hand `List` the filtered array, and let `Row(item:)` read only its own item, so Observation invalidates only changed rows. `.task { await model.load() }` cancels on disappear; `onAppear { Task { … } }` does not.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Force unwrap `!` or force cast `as!` | `Unexpectedly found nil`, far from the nil's origin | `guard let` / `as?` with a handled nil branch |
| Closure retains `self` | Memory grows per screen visit; `deinit` never runs | `[weak self]` in escaping closures; break the cycle in `deinit` |
| Delegate stored strongly | Feature screen leaks after dismissal | `weak var delegate: (any Delegate)?` with an `AnyObject` protocol |
| Actor reentrancy | Two requests interleave and both pass a "not cached" check | Re-check state after every `await`; keep check-and-set in one step |
| Heavy work on the main actor | Beachball, dropped frames, watchdog kill on launch | Move to `@concurrent`/a `Task` off the main actor; `MainActor.run` only for UI |
| Task not cancelled | Stale results overwrite newer state after navigation | Hold the `Task`, cancel in `onDisappear`/`deinit`, check `Task.isCancelled` |
| `String` indexed by `Int` | Compile error, or `String.Index` arithmetic that crashes on emoji | `index(_:offsetBy:)`, `firstIndex(of:)`, or `Array(s)` |
| `JSONDecoder` key/date mismatch | Whole response decodes to `nil` while the server is healthy | Explicit `CodingKeys`, `keyDecodingStrategy`, `dateDecodingStrategy` |
| Floating-point money | One-cent drift, totals that do not reconcile | `Decimal`, or integer minor units |
| SwiftUI state in the wrong place | State resets, or two views disagree | `@State` for view-local, `@Observable` model for shared, stable `.id` for identity |

## Debugging

Attach LLDB to a SwiftPM binary (`swift build && lldb .build/debug/wordcount`) or use Xcode's debugger for an app target; both are the same LLDB underneath.

```bash
swift build
lldb .build/debug/wordcount
# then, inside lldb:
#   run                       start the process
#   b WordCount.add           break by name
#   br set -E swift_error     break whenever a Swift error is thrown
#   po counter                print an object with its description
#   bt                        full backtrace
#   thread list               every thread, with the crashing one marked
```

```bash
swift test --sanitize=thread                 # actor/Sendable violations
swift test --sanitize=address                # use-after-free, buffer overrun
xcrun xctrace list templates                 # what Instruments can record
xcrun xctrace record --template 'Time Profiler' --launch -- .build/release/wordcount
```

The Thread Sanitizer is the fastest way to find a race that only appears under load: it needs a test that exercises the concurrent path, and it slows execution by roughly 5-15x, so run it on a small input. Address Sanitizer catches the use-after-free a wrong `unowned` produces.

A Swift stack trace reads bottom-up: frames above the crash are your callers, frames below are the runtime. `EXC_BREAKPOINT`/`__pthread_kill` in frame 0 with your code just below is a trap — a force unwrap, a failed `precondition`, an out-of-range subscript, an `unowned` that died. `EXC_BAD_ACCESS` at a low or `0xdeadbeef`-ish address is a message to a deallocated object, and the frame above it is where the dangling reference was used, not where it was created.

Four tells that identify the usual culprit: a leak that grows once per screen visit is a closure capturing `self` or a strong delegate; a crash whose stack passes through a `!` or `as!` in a model-mapping file is bad server data meeting optimistic decoding; a UI hang whose trace shows synchronous work inside a `@MainActor` function is a concurrency annotation on top of blocking I/O; and `Swift runtime failure: data race detected` under `-sanitize=thread` is a `Sendable` claim you have not earned.

A leak hunt, start to finish. The symptom is a settings screen whose memory never comes back. Instruments' Leaks template first, because it tells you *what* leaked; the Allocations template's generation analysis tells you whether it grows per visit:

```bash
xcrun xctrace record --template 'Leaks' --time-limit 60s \
  --attach $(pgrep -f MyApp) --output leaks.trace
xcrun xctrace export --input leaks.trace --xpath '/trace-toc/run[@number="1"]/data/table[@schema="leaks"]'
```

Leaks lists the object and its retain path. If the object is `SettingsViewController` and the path runs through a closure, the answer is a capture list. Confirm in LLDB before you change anything — `po` the object, then ask the runtime who holds it:

```bash
lldb .build/debug/wordcount
# (lldb) b SettingsViewController.deinit
# (lldb) run
# breakpoint never hit -> the object is still alive at the point you expected it gone
# (lldb) expr -l swift -- import MyApp
# (lldb) po $arg1            # self, on a deinit breakpoint
```

A cycle through a `Timer` or a `DispatchSourceTimer` behaves the same way and is easier to miss: the run loop holds the timer, the timer holds the handler, the handler holds `self`. Invalidate the timer in `deinit` — and notice that `deinit` never runs, so you need `viewDidDisappear` or a weak timer wrapper instead. That is the shape of most "deinit is never called" reports: the cleanup that would break the cycle lives in the thing that cannot be cleaned up.

A race hunt. The Thread Sanitizer report is unambiguous once you can read it:

```text
WARNING: ThreadSanitizer: data race (pid=4812)
  Write of size 8 at 0x7b0c00001040 by thread T3:
    #0 TokenStore.cache.setter TokenStore.swift:14 (App:x86_64+0x2f19)
    #1 closure #1 in TokenStore.load TokenStore.swift:22 (App:x86_64+0x3122)
  Previous read of size 8 at 0x7b0c00001040 by main thread:
    #0 TokenStore.cache.getter TokenStore.swift:14 (App:x86_64+0x2e88)
  Location is heap block of size 32 at 0x7b0c00001040 allocated by main thread
```

Read it as: two threads, same field, one write and one read, no synchronisation between them. The fix is never "add a lock around the read" — it is to put the state behind the `actor` that was supposed to own it, or to make it a `let` value that gets replaced atomically. TSan does not report `Sendable` violations; the compiler does that. TSan reports the ones the compiler could not see, usually through a class shared before Swift 6 mode was on.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Unexpectedly found nil while unwrapping an Optional value` | A `!` (or IUO) hit nil | Replace with `guard let`/`??`; log the payload that produced nil |
| `Fatal error: Index out of range` | Subscript past `count` | Use `indices`, `first`, or check `isEmpty` first |
| `Type 'X' does not conform to protocol 'Y'` | A required member is missing or mis-typed | Apply the compiler fix-it; check the exact requirement signature |
| `Main actor-isolated property 'x' can not be referenced from a nonisolated context` | Reaching UI state off the main actor | `await MainActor.run { … }`, or mark the caller `@MainActor` |
| `Capture of 'self' with non-Sendable type … in a @Sendable closure` | Shared mutable state crossing an isolation boundary | Make the type `Sendable`, isolate it in an actor, or pass a snapshot value |
| `Initializer 'init()' is inaccessible due to 'internal' protection level` | Cross-module access without `public` | Mark the type and its `init` `public`; `@inlinable` also needs `public` |
| `EXC_BAD_ACCESS (code=1, address=0x…)` | Message to freed memory | Enable Zombie Objects, then find who over-released or who held `unowned` |
| `libc++abi: terminating with uncaught exception of type NSException` | An Objective-C exception Swift cannot catch | Break on `objc_exception_throw`; validate the collection/index that raised it |

## Testing and CI

`swift test` discovers Swift Testing suites and XCTest cases in the same run, so a migration can be incremental — new tests in Swift Testing, old ones untouched.

```swift
import Testing
@testable import WordKit

@Suite("Word counting")
struct WordCountTests {
    @Test func splitsOnPunctuation() {
        var counter = WordCount()
        counter.add("one, two; two!")
        #expect(counter.counts["two"] == 2)
        #expect(counter.counts["one"] == 1)
    }

    @Test(arguments: ["", "   ", "\n\n"])
    func emptyInputYieldsNothing(_ text: String) {
        var counter = WordCount()
        counter.add(text)
        #expect(counter.counts.isEmpty)
    }

    @Test func missingFileThrows() {
        #expect(throws: (any Error).self) {
            _ = try String(contentsOfFile: "/definitely/not/here", encoding: .utf8)
        }
    }
}
```

`#expect` records a failure and continues; `#require` throws and stops the test, which is what you want before unwrapping a fixture. `@Test(arguments:)` replaces the loop-inside-a-test pattern and gives one report line per case. `withKnownIssue { }` marks a known bug without disabling the test. For XCTest-only projects the equivalent is an `XCTestCase` subclass with `setUpWithError`; both are fine, but do not mix them in one file.

```yaml
# .github/workflows/ci.yml
name: ci
on: [push, pull_request]
jobs:
  test:
    runs-on: macos-14
    steps:
      - uses: actions/checkout@v4
      - uses: swift-actions/setup-swift@v2
        with:
          swift-version: "6.1"        # pin to the toolchain you ship with
      - run: swift build -Xswiftc -warnings-as-errors
      - run: swift test --parallel
      - run: swift format lint --strict --recursive Sources Tests
      - run: swiftlint --strict
```

For an app, replace the last three steps with `xcodebuild -scheme MyApp -destination 'platform=iOS Simulator,name=iPhone 16' test` and publish the `.xcresult` with `xcresulttool`. Pin Xcode on the runner (`sudo xcode-select -s /Applications/Xcode_16.4.app` or the current one) — a floating Xcode is a floating SDK and a floating set of warnings.

If the project is still on XCTest, the mapping is mechanical and worth doing file by file rather than all at once:

| XCTest | Swift Testing |
|---|---|
| `class FooTests: XCTestCase` | `struct FooTests` (or `@Suite`) |
| `func testThing()` | `@Test func thing()` — the `test` prefix is not needed |
| `XCTAssertEqual(a, b)` | `#expect(a == b)` |
| `XCTAssertEqual(a, b, accuracy: 0.01)` | `#expect(abs(a - b) < 0.01)` |
| `XCTUnwrap(x)` | `try #require(x)` |
| `XCTFail("msg")` | `Issue.record("msg")` |
| `XCTExpectFailure` | `withKnownIssue { }` |
| `setUpWithError` / `tearDown` | `init() throws` / `deinit` on the suite struct |
| `measure { }` | No equivalent — keep XCTest for performance tests |

Two details that bite during migration. `@Test` functions run in parallel by default within a suite, so any test touching a shared file path, a `UserDefaults` key or a global now races — mark the suite `@Suite(.serialized)` or inject the dependency. And `#expect` evaluates its expression once and reports the sub-expressions, so `#expect(model.items.count == 3)` gives you `model.items.count` in the failure output where `XCTAssertEqual` gave you nothing.

Snapshot and UI testing have no first-party story beyond XCUITest. For view snapshots, render with `ImageRenderer` in a test and compare against a stored PNG with a tolerance, keeping the reference images in the test target's resources; for XCUITest, the cost is the simulator boot, so put the journeys in one target and run them on a single destination in CI rather than across the matrix.

Coverage is `swift test --enable-code-coverage`, then `llvm-cov` over the `.profdata` that `swift test --show-codecov-path` points at:

```bash
swift test --enable-code-coverage
xcrun llvm-cov report \
  .build/debug/WordKitPackageTests.xctest/Contents/MacOS/WordKitPackageTests \
  -instr-profile .build/debug/codecov/default.profdata \
  --ignore-filename-regex 'Tests|\.build'
```

Chase coverage on the error paths, not the total: a package at 71% with every `catch` branch exercised is in better shape than one at 88% where the failure paths are untouched. And treat a flaky test as a bug in the test — a `Task.sleep` used to wait for an async result is the usual cause; replace it with an expectation on the value, or with `confirmation { }` for a callback that must fire exactly once.

## Performance

The cost is rarely arithmetic. It is work on the main thread, SwiftUI re-evaluating bodies, image decode and downsampling, `Codable` on large payloads, and Objective-C bridging (`NSNumber`, `NSArray`, `NSString`) inside loops. Measure with Instruments' Time Profiler on a **release** build first, then the SwiftUI instrument for view-body counts and Allocations for steady-state growth.

Wins in order:

1. Get blocking I/O, decoding and image work off the main actor; this is usually the whole problem.
2. Reduce SwiftUI invalidation: narrow `@Observable` reads, keep view identity stable, split large bodies, never create formatters or dates inside `body`.
3. Downsample images at decode time to the display size, cache in an `NSCache` with a cost limit, never decode full-resolution photos into a list.
4. Decode JSON off the main thread into small DTOs; `Codable` synthesis is fast, allocating huge intermediates is not.
5. Kill ObjC bridging in hot loops: stay in Swift collections, avoid `NSNumber` boxing and `NSString` round-trips.
6. `reserveCapacity` on collections you know the size of; `for x in array` rather than index loops; `ContiguousArray` when the buffer must be contiguous.

The optimisation that wastes time: `@inline(__always)`, `unowned` instead of `weak`, or replacing `map` with a manual loop before profiling. ARC traffic and closure syntax almost never show up in a real profile; the main-thread block and the re-render do. Similarly, guessing about generic specialisation instead of checking `swiftc -O -emit-assembly` is how people end up hand-writing `_specialize` attributes for no gain.

Two measurement habits that save days. Record a release build, always — a debug build has `-Onone`, bounds checks and no inlining, so every profile of it is a profile of code you do not ship. And record a named trace you can re-open, not a live session you have to reproduce:

```bash
swift build -c release
xcrun xctrace record --template 'Time Profiler' --time-limit 30s \
  --launch -- .build/release/wordcount fixtures/big.txt --output tp.trace
open tp.trace                       # or `xctrace export` for the raw table
```

Optimisation flags worth knowing: `-O` (default for release, whole-module) is the one you want; `-Osize` trades speed for binary size and matters on watchOS and for app-store size limits; `-Ounchecked` removes precondition and array bounds checks and is a crash waiting for a bug, so it stays out of shipping builds. `-Xllvm -inline-threshold=200` is the knob people reach for before they have a profile, and it is almost never the answer.

## Security

- **Secrets in the app bundle.** API keys in `Info.plist`, a `.swift` constant, or `UserDefaults` are extractable with `strings` on the IPA. Ship no long-lived secrets in the client; proxy through your backend, and store tokens in the Keychain.
- **Weak Keychain accessibility.** The default item class can stay readable after the first passcode entry. Use the `ThisDeviceOnly` accessibility class for tokens and `SecAccessControl` with `.biometryCurrentSet` when biometrics gate the item.
- **Broken TLS trust.** A `URLSessionDelegate` that calls `useCredential` with a server trust derived from `SecTrustGetCertificateAtIndex` without evaluating the chain, or that returns `URLCredential(trust:)` blindly, accepts any certificate. Evaluate with `SecTrustEvaluateWithError`; if you pin, pin an SPKI hash with a rotation plan and a kill switch.
- **Unvalidated deep links and URL schemes.** Custom schemes can be claimed by any installed app, so treating a `myapp://reset?token=` payload as trusted enables token injection. Use Universal Links and validate host and path.
- **WebView bridges.** `WKScriptMessageHandler` plus `evaluateJavaScript` with interpolated strings gives any page script native powers. Whitelist message names, never interpolate untrusted strings into JS, and block navigation to non-allowlisted hosts in `decidePolicyFor`.
- **Sensitive data in logs and snapshots.** `print`/`os_log` of tokens lands in the device log and in crash reports; the app-switcher snapshot shows the last screen. Use `Logger` with `privacy: .private`, and cover sensitive views on `sceneWillResignActive`.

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
11. Tests cover the failure paths (nil payload, malformed JSON, empty list), and no secrets or verbose logging are left in the diff.

## Primary sources and version checks

- [The Swift Programming Language](https://docs.swift.org/swift-book/documentation/the-swift-programming-language/)
- [Swift documentation portal](https://www.swift.org/documentation/)
- [Swift package manager documentation](https://www.swift.org/documentation/package-manager/)
- [Swift releases on GitHub](https://github.com/swiftlang/swift/releases)
- [Swift evolution proposals](https://github.com/swiftlang/swift-evolution)
- [Swift.org blog and release announcements](https://www.swift.org/blog/)
- [Apple Developer documentation for Xcode](https://developer.apple.com/documentation/xcode)
- [Apple Developer documentation for Swift](https://developer.apple.com/documentation/swift)
