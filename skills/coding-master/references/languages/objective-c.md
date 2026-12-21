# Objective-C

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | OO on top of C: Smalltalk-style message passing, single inheritance, protocols for interfaces; static C types plus `id` for dynamic dispatch |
| Runtime or VM | libobjc: a real runtime (`objc_msgSend`, method caches, class metadata) but no VM and no JIT; ARC inserts `retain`/`release` at compile time |
| Package and build tool | CocoaPods or Swift Package Manager (C-family targets) for dependencies; Xcode + `xcodebuild`, or plain `clang` |
| Test runner | XCTest via `xcodebuild test`; OCMock or OCHamcrest for doubles and matchers |
| Linter | `clang-tidy` with `clang-analyzer-*`; Xcode's `xcodebuild analyze` (Clang static analyser) |
| Formatter | `clang-format` with a committed `.clang-format` (the LLVM or Google style is common) |
| Debugger | LLDB, driven from Xcode or `lldb` on the command line |
| Profiler | Instruments / `xctrace` (Time Profiler, Allocations, Leaks, Zombies, Animation Hitches) |

## Snapshot

Objective-C is C with a dynamic object layer: types are nominally declared, but a message send is resolved at runtime by looking the selector up in the receiver's class, so the compiler checks the *declared* type and the runtime decides what actually runs. Memory is reference-counted, and with ARC the compiler inserts the retain/release calls for `strong`, `weak` (zeroing), `__unsafe_unretained` and `__autoreleasing` locals and properties; there is no cycle collector, so a strong reference cycle is a permanent leak. `nil` is a valid receiver — a message to `nil` returns `nil` or `0` (for pointer and integer returns) instead of crashing, which removes a whole class of null checks and creates a different class of silent-failure bugs. Concurrency is GCD (`dispatch_queue_t`, `dispatch_async`) and `NSOperationQueue` on top of it, with a main thread that owns all UI and is the only place UI may be touched; `@synchronized`, `os_unfair_lock` and `NSLock` cover the rest. It is built by `clang` from `.m`/`.mm` files against the Foundation/UIKit/AppKit frameworks and linked into an app bundle. Today it is maintenance work: legacy iOS and macOS apps, frameworks that must expose a stable ABI to Swift, and the Objective-C++ layer where C++ engines meet Apple's UI.

## Project structure

```
App/
  App.xcodeproj/            or App.xcworkspace when using CocoaPods
  Podfile                   dependency declarations; Podfile.lock is committed
  App/
    AppDelegate.h/.m        process lifecycle only; no business logic
    Info.plist              bundle identity, ATS and privacy usage strings
    App-Prefix.pch          prefix header: framework imports shared by all files
    Models/                 NSObject subclasses, immutable where possible
    Views/                  UIView subclasses and .xib files
    Controllers/            UIViewControllers, one per screen
    Services/               networking, persistence, one protocol per dependency
    Categories/             +Helpers files, every method prefixed
    Resources/              images, localisation .lproj, asset catalogs
  AppTests/                 XCTest unit tests, hosted by the app target
  AppUITests/               XCUITest, slow: keep them few
```

Beginners put business logic in `UIViewController` subclasses, which then cannot be unit-tested without a host app; the fix is a plain `NSObject` model or service the controller owns. They also put framework imports and `#define`s in a `.pch` that every file inherits, so a change to one macro rebuilds everything and a name collides across the project. The third common error is checking in `Pods/` and `Podfile.lock` inconsistently — the lock file is the reproducible build, `Pods/` is generated.

## Toolchain

```bash
# create — Xcode's New Project template, or by hand for a command-line tool
clang -fobjc-arc -fmodules -Wall -Wextra -Werror -framework Foundation main.m -o app

# dependencies
pod init && pod install && open App.xcworkspace   # CocoaPods; commit Podfile.lock
pod update SDWebImage                              # update one pod only
# Swift Package Manager: File > Add Package Dependencies in Xcode, or Package.swift
#   (C-family targets are supported; the package must declare its headers)

# build
xcodebuild -workspace App.xcworkspace -scheme App -configuration Debug build
xcodebuild -project App.xcodeproj -scheme App \
           -destination 'platform=iOS Simulator,name=iPhone 15' build
xcodebuild -list -workspace App.xcworkspace    # the schemes and targets that exist

# run — install the built .app on a booted simulator and launch it
xcrun simctl boot 'iPhone 15'
xcrun simctl install booted build/Build/Products/Debug-iphonesimulator/App.app
xcrun simctl launch --console booted com.example.app

# test
xcodebuild test -workspace App.xcworkspace -scheme App \
           -destination 'platform=iOS Simulator,name=iPhone 15'
xcodebuild test -only-testing:AppTests/LoginServiceTests -scheme App \
           -destination 'platform=iOS Simulator,name=iPhone 15'

# lint
clang-tidy src/*.m -- -fobjc-arc -isysroot "$(xcrun --sdk iphonesimulator --show-sdk-path)"
xcodebuild analyze -workspace App.xcworkspace -scheme App     # Clang static analyser

# format
clang-format -i App/**/*.m App/**/*.h
clang-format --dry-run --Werror App/Models/*.m                # CI gate

# type-check only
clang -fsyntax-only -fobjc-arc -fmodules -Wall -Wextra \
      -isysroot "$(xcrun --sdk iphonesimulator --show-sdk-path)" App/Models/*.m

# package
xcodebuild archive -workspace App.xcworkspace -scheme App \
           -archivePath build/App.xcarchive -configuration Release
xcodebuild -exportArchive -archivePath build/App.xcarchive \
           -exportOptionsPlist ExportOptions.plist -exportPath build/ipa

# debug
lldb ./build/Debug/app
xctrace record --template 'Time Profiler' --launch -- ./build/Debug/app
xctrace record --template 'Allocations' --attach App --time-limit 30s
```

## Idioms that matter

- **A message to `nil` is a no-op returning `nil`/`0`.** That is a feature at the edges (delegate not set yet) and a bug in the middle: a silently missing result looks like an empty array. Check explicitly when the difference between "nothing" and "failed" matters.
- **`copy` for value-like properties, `strong` for owned objects, `weak` for delegates and back references.** `NSString`, `NSArray`, `NSDictionary`, `NSAttributedString` and blocks are mutable subclasses away from being mutated under you; `copy` is what makes the property actually immutable.
- **`__weak typeof(self) weakSelf = self;` in every block that outlives the call.** A block captures its references strongly, so `self` retaining a block that captures `self` is a cycle, and the object never deallocates. Re-`strong`ify inside the block (`__strong typeof(weakSelf) self = weakSelf;`) when you need it to survive the body.
- **Declare the designated initialiser.** `NS_DESIGNATED_INITIALIZER` plus `NS_UNAVAILABLE` on the inherited ones makes the compiler enforce the one path that sets up invariants.
- **Use `instancetype`, not `id`, for factory and init return types.** `instancetype` gives subclass-correct typing and lets the compiler check the assignment; `id` throws that away.
- **Nullability annotations and lightweight generics on every public header.** `NS_ASSUME_NONNULL_BEGIN`/`END` plus `nullable` where it applies, and `NSArray<NSString *> *` instead of a bare `NSArray`: both are erased at runtime, both are checked by the compiler, and nullability is what makes the API safe to call from Swift.
- **`dispatch_once` for singletons, not `@synchronized`.** `static dispatch_once_t once; dispatch_once(&once, ^{ ... });` is lock-free after the first call and correct; a hand-rolled `if (!shared)` is a race.
- **Main thread for UI, always.** Mutating a view off the main queue corrupts layout state and crashes in a place unrelated to the write; `dispatch_async(dispatch_get_main_queue(), ^{ ... })` at the boundary.
- **`NSAssert`/`NSParameterAssert` for programmer errors, `NSError **` for expected failures.** An assertion is a crash in debug and nothing in release; an `NSError` is the contract for a failure the caller must handle.
- **Prefix every category method.** Categories add methods to a class globally, and two categories defining the same selector resolve to whichever the linker loaded last — no warning, no error.
- **Class extension (`@interface Foo ()`) for private state, category only for grouping.** A class extension in the `.m` keeps ivars and private methods invisible; a category cannot add ivars.
- **`@autoreleasepool` around loops that create many temporary objects.** Without it the pool drains only at the end of the run loop iteration, so a 100k-iteration loop holds 100k autoreleased objects.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Retain cycle via block capturing `self` | memory grows monotonically, `dealloc` never called | `__weak` capture; verify with the memory graph debugger |
| Strong delegate property | the delegate is never released; cycle | `weak` (or `assign` on pre-ARC) for delegates |
| Message to a nil that mattered | empty array, zero, no-op — no crash, wrong result | check for nil where absence is not equivalent to empty |
| `nil` inserted into a collection | `NSInvalidArgumentException: object cannot be nil` | `NSNull`, or guard before adding |
| Mutating a collection while enumerating | `Collection was mutated while being enumerated` | enumerate `[array copy]`, or collect changes and apply after |
| Missing `[super dealloc]` / ARC mix | over-release or leak, `EXC_BAD_ACCESS` | ARC everywhere; never call `release`/`dealloc` under ARC |
| `assign` instead of `weak` for an object property | dangling pointer after dealloc | `weak`; `assign` only for scalars |
| Format string mismatch | garbage values, or a crash reading a pointer as an int | match `%@`/`%d`/`%ld`/`%f` to the argument; `-Wformat` |
| `strong` on `NSString`/`NSArray` | the value mutates under you | `copy` |
| Category method collision | one implementation silently wins, behaviour differs by link order | prefix methods; prefer a class extension or a subclass |
| KVO observer not removed | crash in `dealloc` or on a later notification | remove in `dealloc`; prefer block-based KVO with a token |
| `dispatch_sync` onto the current queue | deadlock, no stack trace that explains it | `dispatch_async`, or `dispatch_assert_queue` to catch it |
| `@synchronized(self)` in two places with different locks | partial protection, race | one lock object, `os_unfair_lock` for hot paths |
| Autoreleased objects in a big loop | peak memory spikes, then a jetsam kill | `@autoreleasepool` per batch |
| Using `NSDateFormatter` per cell/row | table scrolling drops frames | create once, cache per format |
| `UIWebView`/deprecated API | App Store rejection | `WKWebView` and the current API |
| Reading `NSUserDefaults` for secrets | data readable from a backup | Keychain |
| Unbalanced KVO/notification in a category | observers multiply on every call | pair add/remove in the same scope; use tokens |

## Debugging

Attach LLDB from Xcode (Run, then pause) or with `lldb ./build/Debug/app` and `process launch`. Build Debug with `-Onone -g` for stepping; optimised builds inline and reorder, and `po` on an optimised-out variable shows garbage.

A stack trace here is read differently from C: the top frames are usually UIKit/Foundation internals and the interesting frame is the first one in your own code, because the raise happened several frames below your call into the framework. For an `NSException`, the exception breakpoint (`breakpoint set -E objc`) stops at the `@throw` site, before unwinding, which is the only place the responsible stack still exists. For a crash, `EXC_BAD_ACCESS` with a plausible-looking address means an over-released or deallocated object — turn on Zombies to get the class name and the address history.

```bash
lldb ./build/Debug/app
(lldb) po self.view.subviews            # print an object description
(lldb) p (NSInteger)[array count]       # cast and evaluate an expression
(lldb) bt                               # backtrace of the current thread
(lldb) thread backtrace all
(lldb) breakpoint set -E objc           # break on any Objective-C exception
(lldb) breakpoint set -n objc_exception_throw
(lldb) image lookup -a 0x0000000104a2c000   # which symbol owns a crash address
```

```bash
# Address Sanitizer from the command line (catches over-release as a use-after-free)
xcodebuild test -scheme App -destination 'platform=iOS Simulator,name=iPhone 15' \
  -enableAddressSanitizer YES
# Zombies is scheme-only: Edit Scheme > Diagnostics > Zombie Objects, then Malloc Scribble
xctrace record --template 'Leaks' --attach App --time-limit 30s
```

The three tells that identify the usual culprit: **`EXC_BAD_ACCESS` on an object you can name** is a lifetime bug — either an over-release from ARC mixing or a strong/weak mistake, and Zombies names the deallocated instance; **memory that only grows, with `dealloc` never firing on a screen you dismissed** is a retain cycle, almost always a block capturing `self` or a strong delegate; **a crash inside UIKit during layout or a table reload** is a UI mutation off the main thread, so check every `dispatch_async` block that touches a view.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `-[Foo bar]: unrecognized selector sent to instance 0x...` | The object's class does not implement that selector | wrong type or wrong cast; check `respondsToSelector:`, and the class of the receiver |
| `EXC_BAD_ACCESS (code=1, address=0x...)` | Dereferenced a deallocated object or a bad pointer | Zombies + ASan; audit strong/weak/assign and ARC mixing |
| `-[Foo bar]: message sent to deallocated instance 0x...` | Use after free, named by the Zombie detector | find the over-release or the missing strong reference |
| `*** -[__NSArrayM insertObject:atIndex:]: object cannot be nil` | Inserting `nil` into a collection | guard, or use `NSNull` for a placeholder |
| `*** -[__NSArrayM objectAtIndex:]: index 5 beyond bounds [0 .. 2]` | Out-of-range index | check `count` before indexing; use `firstObject`/`lastObject` where appropriate |
| `Collection <__NSArrayM: 0x...> was mutated while being enumerated` | Modified a collection inside its own enumeration | enumerate a copy; collect then apply |
| `Terminating app due to uncaught exception 'NSInvalidArgumentException'` | A message with an invalid argument; the `reason:` names which | read `reason:` — it is almost always `nil`, a range, or a bad type |
| `-[UIViewController foo]: unrecognized selector` after adding a category in a static library | The category object file was not linked in | add `-ObjC` (or `-all_load`) to Other Linker Flags |
| `Undefined symbols for architecture arm64: "_OBJC_CLASS_$_Foo"` | The class is used but its `.m` is not in the target | add the file to the target's Compile Sources |
| `duplicate symbol _OBJC_CLASS_$_Foo` | The same class is compiled into two targets or two pods | remove one source, or merge the targets |
| `error: cannot find interface declaration for 'Foo'` | Missing import, or a forward `@class` used where the full type is needed | `#import "Foo.h"` |
| `warning: instance method '-foo' not found (return type defaults to 'id')` | The selector is undeclared at that point | import the header that declares it; the warning hides a real type error |
| `ARC forbids explicit message send of 'release'` | Manual retain/release in an ARC file | delete the call; mark the file `-fno-objc-arc` only for legacy code |
| `linker command failed with exit code 1` | The real cause is one of the lines above it | read the first `Undefined symbols`/`duplicate symbol` block, not the last line |

## Performance

The cost is in three places: doing work on the main thread (any hitch is a dropped frame, not a slow function), allocating and formatting objects in scrolling lists, and unnecessary drawing or image decoding. `objc_msgSend` is fast — a cached selector lookup and an indirect jump — and only matters in loops that run millions of times, so measure before optimising dispatch away.

Measure with Instruments Time Profiler on a Release build (`-Os`), with "Invert Call Tree" and "Hide System Libraries" on, so the first frames are yours. For memory, Allocations plus the memory graph; for hitches, the Animation Hitches template and the main-thread timeline.

1. **Get work off the main thread.** Decoding, parsing, disk and network go to a background queue; only the final UI update returns to the main queue. This is the whole win for most apps.
2. **Cache formatters and regular expressions.** `NSDateFormatter`, `NSNumberFormatter` and `NSRegularExpression` are expensive to create and thread-unsafe — one per format per thread, created once.
3. **Reuse cells and do not configure off-screen.** Correct `prepareForReuse`, no layout in `cellForRow`, and precompute row heights.
4. **Downsample images to the display size** on a background thread instead of decoding a full-resolution image into a small view; this is usually the single largest memory and hitch win.
5. **Use `NSMutableString`/`NSMutableArray` for building, then copy once.** `stringByAppendingString:` in a loop is O(n²).
6. **`@autoreleasepool` in batch loops** to cap peak memory between iterations.
7. **Draw less.** `drawRect:` with Core Graphics for complex content, `shouldRasterize` sparingly, and avoid `cornerRadius` + `masksToBounds` on scrolling views without a rasterised path.
8. **Reduce `objc_msgSend` traffic only in measured hot loops** — hoist a property into a local, or use a C function over a plain struct for a tight numeric inner loop.

The waste of time: micro-optimising `objc_msgSend` or replacing small Foundation calls with C in ordinary code, before Instruments has shown a hot function. Dispatch is a few nanoseconds; a single main-thread image decode is milliseconds, and that is where the frame budget went. Equally wasted: adding `-Ofast` to a build whose profile is dominated by UIKit layout.

## Security

- **Secrets in `NSUserDefaults` or a plist.** Readable from an unencrypted backup and from the container. Fix: Keychain (`kSecClassGenericPassword` with `kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly`), never defaults, never a hardcoded key in the binary.
- **ATS disabled or `NSAllowsArbitraryLoads` set.** Plaintext HTTP in the app, trivially intercepted on a shared network. Fix: keep App Transport Security on; if a legacy host must be reached, add a per-domain exception with a justification string.
- **Insecure deserialisation with `NSKeyedUnarchiver`.** Unarchiving untrusted data can instantiate arbitrary classes and is a known crash/exploit path. Fix: `setRequiringSecureCoding:YES` with an explicit `NSSecureCoding` allow-list, and never unarchive data from the network or a pasteboard.
- **Format-string and log injection through `NSLog(userString)`.** A `%@`-less user string in the format position reads the stack; log contents also leak PII into the device console and crash reports. Fix: `NSLog(@"%@", userString)`, and do not log tokens or personal data in release builds.
- **URL/scheme handling without validation.** Opening an arbitrary `NSURL` from a deep link or web content can invoke another app with attacker-chosen parameters, or read a `file://` path. Fix: allow-list schemes and hosts, and validate every parameter.
- **Sensitive data on the pasteboard.** `UIPasteboard` is shared across apps on the device; a token or card number copied there is readable by anything running alongside you. Fix: `UIPasteboard.general.string` only on explicit user action, with `expireDate` where available.
- **Weak crypto (`CommonCrypto` MD5/SHA-1, ECB mode).** Fix: AES-GCM (`CCCryptorGCM` in CommonCrypto, or CryptoKit through a thin Swift wrapper) with a fresh random nonce per message, and the keychain for key storage; never roll your own.
- **`__unsafe_unretained` in the wrong place.** It is a dangling pointer with no zeroing — the ARC equivalent of a use-after-free. Fix: `weak` for anything that can outlive its owner; `unsafe_unretained` only for a non-owning pointer with a proven shorter lifetime.

## Review checklist

1. Every block that captures `self` uses a `weak` reference, and `dealloc` is observed to run when the screen is dismissed.
2. Every delegate and back-reference property is `weak` (never `assign` for objects, never `strong`).
3. Value-like properties (`NSString`, `NSArray`, `NSDictionary`, blocks) are declared `copy`.
4. No message whose result matters is sent to a possibly-`nil` object without a check.
5. No collection is mutated while being enumerated; `nil` never reaches an `addObject:`/`setObject:`.
6. Every KVO registration and notification observer is removed, and every `dispatch_sync` is proven not to target the current queue.
7. UI is only touched on the main thread, and every background completion hops back explicitly.
8. ARC is on for all new files; no manual `retain`/`release`/`dealloc` calls.
9. Format strings match their argument types; no user data in a format position; no PII in release logs.
10. Public headers carry nullability annotations and lightweight generics; initialisers are marked `NS_DESIGNATED_INITIALIZER`.
11. Category methods are prefixed; no two categories define the same selector.
12. Secrets are in the Keychain, ATS is on, and any unarchiving requires secure coding with an allow-list.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/ProgrammingWithObjectiveC/](https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/ProgrammingWithObjectiveC/)
