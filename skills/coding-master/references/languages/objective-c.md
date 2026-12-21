# Objective-C

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | OO on top of C: Smalltalk-style message passing, single inheritance, protocols for interfaces; static C types plus `id` for dynamic dispatch |
| Runtime or VM | libobjc at `/usr/lib/libobjc.A.dylib`: a real runtime (`objc_msgSend`, method caches, class metadata) with no VM and no JIT. ARC inserts `retain`/`release` at compile time |
| Memory management | ARC: compile-time retain/release, zeroing `weak`, no cycle collector, so a strong cycle is a permanent leak. Manual retain/release only in `-fno-objc-arc` files |
| Package and build tool | CocoaPods or Swift Package Manager for dependencies; Xcode plus `xcodebuild`, or plain `clang` with `-framework Foundation` |
| Test runner | XCTest via `xcodebuild test`; XCUITest for UI; OCMock or OCHamcrest for doubles and matchers |
| Linter | `clang-tidy` with `clang-analyzer-*`; Xcode's Clang static analyser via `xcodebuild analyze` |
| Formatter | `clang-format` with a committed `.clang-format` (LLVM or Google style is common) |
| Debugger | LLDB, from Xcode or `lldb` on the command line; Zombies and the memory graph for lifetime bugs |
| Profiler | Instruments and `xctrace` (Time Profiler, Allocations, Leaks, Animation Hitches) |
| Compiler | Clang only, in practice. `.m` for Objective-C, `.mm` for Objective-C++; ARC requires `-fobjc-arc` or the Xcode default |
| Release cadence | Tied to Xcode, not the language: Xcode 26 shipped Swift 6.2 with the iOS 26 SDKs, and later 26.x and 27.x releases ship newer Swift. Check the current release |
| Where it is used | Legacy and long-lived iOS/macOS apps, binary SDKs that must expose a stable ABI to Swift clients, Objective-C++ layers where a C++ engine meets Apple's UI, and every crash log you will read from a pre-2015 app |

## Snapshot

Objective-C is C with a dynamic object layer. Types are nominally declared, but a message send is resolved at runtime by looking the selector up in the receiver's class, so the compiler checks the *declared* type and the runtime decides what runs. That is why `-[Foo bar]: unrecognized selector sent to instance 0x...` is a runtime error, and why `respondsToSelector:` is normal defensive code.

Memory is reference-counted, and with ARC the compiler inserts the retain/release calls for `strong`, `weak` (zeroing), `__unsafe_unretained` and `__autoreleasing` locals and properties. There is no cycle collector: a strong reference cycle is a permanent leak, and the only tools are `weak`, breaking the cycle by hand, and the memory graph debugger. `nil` is a valid receiver: a message to `nil` returns `nil` or `0` for pointer and integer returns instead of crashing, which removes a class of null checks and creates a different class of silent-failure bugs.

Concurrency is GCD (`dispatch_queue_t`, `dispatch_async`) and `NSOperationQueue` on top of it, with a main thread that owns all UI and is the only thread allowed to touch it. `@synchronized`, `NSLock` and serial queues cover the rest. It is built by `clang` from `.m` and `.mm` files against Foundation, UIKit or AppKit and linked into an app bundle.

Its current role is the part most references get wrong. Objective-C is not the language for new Apple work: Swift is Apple's primary language, SwiftUI and SwiftData are Swift-only, and Xcode's templates assume Swift. Objective-C survives because it is a runtime and an ABI as much as a syntax: Apple's SDKs still publish Objective-C interfaces for Foundation, UIKit and most low-level frameworks, a framework with an Objective-C surface is callable from both languages across a wide range of toolchains, and millions of lines of shipping code are Objective-C. TIOBE's index for October 2026 puts Objective-C at 25 and Swift at 14: declining, not disappearing. Read it, debug it, extend it deliberately, and write new features in Swift inside the same target.

## Language tour

A complete Foundation program, no Xcode project, that compiles with one clang command:

```objc
#import <Foundation/Foundation.h>

@interface PNWordCounter : NSObject
@property (nonatomic, copy, readonly) NSDictionary<NSString *, NSNumber *> *counts;
- (instancetype)initWithText:(NSString *)text NS_DESIGNATED_INITIALIZER;
- (instancetype)init NS_UNAVAILABLE;
@end

@implementation PNWordCounter {
  NSMutableDictionary<NSString *, NSNumber *> *_mutable;   // private state in a class extension-like ivar block
}

- (instancetype)initWithText:(NSString *)text {
  self = [super init];
  if (self) {
    _mutable = [NSMutableDictionary dictionary];
    NSCharacterSet *seps = [NSCharacterSet whitespaceAndNewlineCharacterSet];
    for (NSString *raw in [text componentsSeparatedByCharactersInSet:seps]) {
      NSString *w = [raw lowercaseString];
      if (w.length == 0) { continue; }
      _mutable[w] = @(_mutable[w].unsignedIntegerValue + 1);
    }
    _counts = [_mutable copy];     // copy, so the published value cannot be mutated later
  }
  return self;
}
@end

int main(int argc, const char *argv[]) {
  @autoreleasepool {
    if (argc < 2) {
      fprintf(stderr, "usage: wordcount <file>\n");
      return 64;
    }
    NSError *error = nil;
    NSString *text = [NSString stringWithContentsOfFile:@(argv[1])
                                               encoding:NSUTF8StringEncoding
                                                  error:&error];
    if (text == nil) {
      fprintf(stderr, "%s\n", error.localizedDescription.UTF8String);
      return 1;
    }
    PNWordCounter *counter = [[PNWordCounter alloc] initWithText:text];
    NSArray<NSString *> *keys = [counter.counts.allKeys
        sortedArrayUsingComparator:^NSComparisonResult(NSString *a, NSString *b) {
      return [counter.counts[b] compare:counter.counts[a]];
    }];
    for (NSString *k in [keys subarrayWithRange:NSMakeRange(0, MIN(20, keys.count))]) {
      printf("%lu\t%s\n", (unsigned long)counter.counts[k].unsignedIntegerValue, k.UTF8String);
    }
  }
  return 0;
}
```

```bash
clang -fobjc-arc -fblocks -Wall -Wextra -Werror -framework Foundation main.m -o wordcount
```

What to notice, because these are the places the language differs from C:

- `@interface` in the header, `@implementation` in the file, and the class extension `@interface PNWordCounter ()` in the `.m` for anything private. A category cannot add ivars; a class extension can.
- `instancetype` for init and factory return types, never `id`: subclass-correct typing, and the compiler checks the assignment.
- `@(...)` boxes a scalar into `NSNumber`, `@[...]` and `@{...}` are collection literals, `array[0]`/`dict[@"k"]` are subscripting, all sugar over `numberWithInt:`, `arrayWithObjects:count:` and `objectForKeyedSubscript:`. `NSError **` with a `nil` return is the whole error convention outside exceptions, and `for ... in` is the readable loop.

Literal details that bite: `nil` cannot appear inside `@[]` or `@{}` (use `NSNull`), a literal's `isa` is the immutable Foundation class (`@[]` is an `NSArray`, not `NSMutableArray`), and comparing two literal pointers with `==` is undefined behaviour, so `@"a" == @"a"` may be true or false. Always `isEqualToString:`.

Dispatch is visible: `NSClassFromString` and `NSSelectorFromString` turn strings into a class and a selector, and `((id (*)(id, SEL, id))objc_msgSend)(obj, sel, arg)` is exactly what the compiler emits for every message send. That cast is how you call a selector you only know at runtime, and the reason the runtime is a real subsystem rather than a formality.

## Project structure

```text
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

Where beginners go wrong: business logic in `UIViewController` subclasses, which then cannot be unit-tested without a host app (the fix is a plain `NSObject` model or service the controller owns); framework imports and `#define`s in a `.pch` every file inherits, so one macro change rebuilds everything; and checking in `Pods/` while treating `Podfile.lock` as optional, when the lock file is the reproducible build.

## Toolchain

```bash
# build a single file without Xcode
clang -fobjc-arc -fblocks -Wall -Wextra -Werror -framework Foundation main.m -o app

# dependencies
pod init && pod install && open App.xcworkspace   # commit Podfile.lock
pod update SDWebImage                              # update one pod only
# Swift Package Manager: File > Add Package Dependencies, or a Package.swift target

# build
xcodebuild -workspace App.xcworkspace -scheme App -configuration Debug build
xcodebuild -project App.xcodeproj -scheme App \
           -destination 'platform=iOS Simulator,name=iPhone 17' build
xcodebuild -list -workspace App.xcworkspace    # the schemes and targets that exist

# run on a simulator: xcrun simctl boot, install and launch the built .app
# test
xcodebuild test -workspace App.xcworkspace -scheme App \
           -destination 'platform=iOS Simulator,name=iPhone 17'
xcodebuild test -only-testing:AppTests/PNWordCounterTests -scheme App \
           -destination 'platform=iOS Simulator,name=iPhone 17'
xcodebuild test -scheme App -parallel-testing-enabled YES -destination '...'

# lint and format
clang-tidy App/*.m -- -fobjc-arc -isysroot "$(xcrun --sdk iphonesimulator --show-sdk-path)"
xcodebuild analyze -workspace App.xcworkspace -scheme App     # Clang static analyser
clang-format -i App/**/*.m App/**/*.h
clang-format --dry-run --Werror App/Models/*.m                # CI gate

# type-check only, no link
clang -fsyntax-only -fobjc-arc -fblocks -Wall -Wextra \
      -isysroot "$(xcrun --sdk iphonesimulator --show-sdk-path)" App/Models/*.m

# package
xcodebuild archive -workspace App.xcworkspace -scheme App \
           -archivePath build/App.xcarchive -configuration Release
xcodebuild -exportArchive -archivePath build/App.xcarchive \
           -exportOptionsPlist ExportOptions.plist -exportPath build/ipa

# debug and profile
lldb ./build/Debug/app
xctrace record --template 'Time Profiler' --launch -- ./build/Debug/app
xctrace record --template 'Leaks' --attach App --time-limit 30s
xctrace list templates
```

Sanitizers and diagnostics are build settings, not separate tools:

```bash
xcodebuild test -scheme App -destination 'platform=iOS Simulator,name=iPhone 17' \
  -enableAddressSanitizer YES            # over-release and use-after-free
xcodebuild test -scheme App -destination 'platform=iOS Simulator,name=iPhone 17' \
  -enableThreadSanitizer YES             # races between queues and threads
xcodebuild build -scheme App OTHER_CFLAGS='-Wformat=2 -Wnullable-to-nonnull-conversion'
```

Zombies are scheme-only: Edit Scheme, Diagnostics, Zombie Objects, plus Malloc Scribble for the second half of the picture.

## Common tasks, with code

A block that outlives the call, done correctly:

```objc
- (void)reloadWithCompletion:(void (^)(NSArray<NSString *> *rows, NSError *error))completion {
  __weak typeof(self) weakSelf = self;
  [self.client fetchRowsWithCompletion:^(NSArray<NSString *> *rows, NSError *error) {
    __strong typeof(weakSelf) self = weakSelf;    // re-strongify for the body
    if (self == nil) { return; }                  // the screen went away; nothing to update
    dispatch_async(dispatch_get_main_queue(), ^{
      [self.tableView reloadData];
      if (completion) { completion(rows, error); }
    });
  }];
}
```

`__weak` breaks the self-to-block-to-self cycle; the inner `__strong` keeps the object alive for the duration of the body so it cannot vanish between two statements. `dealloc` running when the screen is dismissed is the only proof that the cycle is actually gone.

A singleton, and a lock that is not `@synchronized`:

```objc
+ (instancetype)sharedClient {
  static PNClient *shared;
  static dispatch_once_t once;
  dispatch_once(&once, ^{ shared = [[PNClient alloc] init]; });
  return shared;
}

// hot path: one serial queue per cache, so a reader never sees a half-written table
static dispatch_queue_t cacheQueue(void) {
  static dispatch_queue_t q;
  static dispatch_once_t once;
  dispatch_once(&once, ^{ q = dispatch_queue_create("com.example.cache", DISPATCH_QUEUE_SERIAL); });
  return q;
}

__block NSDictionary *snapshot;
dispatch_sync(cacheQueue(), ^{ snapshot = [gCache copy]; });
```

`dispatch_once` is lock-free after the first call and correct under contention; `if (!shared) shared = ...` is a race that surfaces once a year. `@synchronized(self)` is the wrong primitive for a cache: it is slow, it serialises unrelated state, and two call sites using different objects do not protect each other.

For expected failure the signature is `- (nullable PNUser *)userWithID:(NSString *)userID error:(NSError **)error`: return `nil` and write through `*error`. Two rules make it usable — check `error != NULL` before writing through it, and set exactly one of "return value" or "error", because a method that returns `nil` with a `nil` error is a bug the caller cannot diagnose.

Delegation is a protocol plus a `weak, nullable` property: `@property (nonatomic, weak, nullable) id<PNClientDelegate> delegate;`. A `strong` delegate is the second most common leak in Objective-C after the block cycle, and it is invisible in review because the declaration looks ordinary.

## Idioms that matter

- A message to `nil` is a no-op returning `nil` or `0`. That is a feature at the edges (delegate not set yet) and a bug in the middle: a silently missing result looks like an empty array. Check explicitly when "nothing" and "failed" differ.
- `__weak typeof(self) weakSelf = self;` in every block that outlives the call, and `__strong` inside the body when you need it to survive more than one statement.
- `copy` for value-like properties, `strong` for owned objects, `weak` for delegates and back references: `NSString`, `NSArray`, `NSDictionary`, `NSAttributedString` and blocks are one mutable subclass away from being mutated under you, and `copy` is what makes the property actually immutable.
- `instancetype`, not `id`, for factory and init return types; declare the designated initialiser with `NS_DESIGNATED_INITIALIZER` and `NS_UNAVAILABLE` on the inherited ones, and the compiler enforces the single path that sets up invariants.
- Nullability annotations and lightweight generics on every public header: `NS_ASSUME_NONNULL_BEGIN`/`END`, `nullable` where it applies, `NSArray<NSString *> *` instead of a bare `NSArray`. Both are erased at runtime, both are checked by the compiler, and nullability is what makes the API safe to call from Swift.
- `dispatch_once` for singletons, never `@synchronized` for initialisation, and a dedicated serial queue or a lock object for shared mutable state.
- Main thread for UI, always. Mutating a view off the main queue corrupts layout state and crashes somewhere unrelated; hop with `dispatch_async(dispatch_get_main_queue(), ^{ ... })` at the boundary.
- `NSAssert`/`NSParameterAssert` for programmer errors, `NSError **` for expected failures. An assertion is a crash in debug and nothing in release; an `NSError` is a contract the caller must handle.
- Prefix every category method. Categories add methods to a class globally, and two categories defining the same selector resolve to whichever the linker loaded last: no warning, no error, different behaviour per build.
- Class extension (`@interface Foo ()`) for private state, category only for grouping. Implement `isEqual:` and `hash` together on any model used as a dictionary key, or `NSSet` and `NSDictionary` misbehave silently.
- `@autoreleasepool` around loops that create many temporary objects, or the pool drains only at the end of the run-loop iteration and a 100k-iteration loop holds 100k autoreleased objects.

The before/after that matters most in review:

```objc
// before: strong delegate, mutable published value, cycle
@property (nonatomic, strong) id<PNClientDelegate> delegate;
@property (nonatomic, strong) NSMutableArray *rows;

// after
@property (nonatomic, weak, nullable) id<PNClientDelegate> delegate;
@property (nonatomic, copy, readonly) NSArray *rows;
```

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Retain cycle via a block capturing `self` | memory grows monotonically, `dealloc` never called | `__weak` capture; verify with the memory graph debugger |
| Strong delegate property | the delegate is never released; a cycle | `weak` for delegates and back references |
| Message to a `nil` that mattered | empty array, zero, no-op; no crash, wrong result | check for nil where absence is not equivalent to empty |
| Mutating a collection while enumerating | `Collection was mutated while being enumerated` | enumerate a copy, or collect changes and apply after |
| `assign` instead of `weak` on an object property | dangling pointer after dealloc | `weak`; `assign` for scalars only |
| Format string mismatch | garbage values, or a crash reading a pointer as an int | match `%@`/`%d`/`%ld`/`%f` to the argument; build with `-Wformat` |
| Category method collision | one implementation silently wins; behaviour differs by link order | prefix methods; prefer a class extension or a subclass |
| KVO observer not removed, or added twice | crash in `dealloc` or on a later notification; observers multiply | remove in `dealloc`; pair add and remove in one scope; prefer block-based KVO with a token |
| `NSDateFormatter` created per cell | scrolling drops frames | create once, cache per format and thread |
| Concurrent writes to a `nonatomic` property | in Xcode 26 and later, a crash on the sentinel `0x400000000000bad0` (`0xbad0` on 32-bit watchOS) that the synthesized setter briefly stores | the sentinel is a diagnostic: serialise access to the property |
| Missing `[super dealloc]` or ARC mixing | over-release or leak, `EXC_BAD_ACCESS` | ARC everywhere; never call `release`/`dealloc` under ARC |

## Debugging

Attach LLDB from Xcode, or `lldb ./build/Debug/app` then `process launch`. Build Debug with `-Onone -g` for stepping: optimised builds inline and reorder, and `po` on an optimised-out variable shows garbage.

A stack trace reads differently from C: the top frames are usually UIKit or Foundation internals and the interesting frame is the first one in your own code, because the raise happened several frames below your call into the framework. For an `NSException`, the exception breakpoint (`breakpoint set -E objc`) stops at the `@throw` site before unwinding, which is the only moment the responsible stack still exists. For a crash, `EXC_BAD_ACCESS` with a plausible-looking address means an over-released or deallocated object: turn on Zombies to get the class name and the address history.

```bash
lldb ./build/Debug/app
(lldb) po self.view.subviews            # print an object description
(lldb) p (NSInteger)[array count]       # cast and evaluate an expression
(lldb) bt                               # backtrace of the current thread
(lldb) breakpoint set -E objc           # break on any Objective-C exception
(lldb) breakpoint set -n objc_exception_throw
(lldb) image lookup -a 0x0000000104a2c000   # which symbol owns a crash address
```

The three tells: `EXC_BAD_ACCESS` on an object you can name is a lifetime bug (ARC mixing or a strong/weak mistake), and Zombies names the deallocated instance; memory that only grows with `dealloc` never firing on a dismissed screen is a retain cycle, almost always a block capturing `self` or a strong delegate; a crash inside UIKit during layout or a table reload is a UI mutation off the main thread, so check every `dispatch_async` block that touches a view.

For anything reproducible only under load, sanitizers beat stepping: ASan reports the over-release as a use-after-free with an allocation stack, TSan reports the queue race, and Debug Memory Graph shows the cycle with the retaining edges labelled.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `-[Foo bar]: unrecognized selector sent to instance 0x...` | the object's class does not implement that selector | wrong type or wrong cast; check `respondsToSelector:` and the receiver's class |
| `EXC_BAD_ACCESS (code=1, address=0x...)` | dereferenced a deallocated object or a bad pointer | Zombies plus ASan; audit strong/weak/assign and ARC mixing |
| `-[Foo bar]: message sent to deallocated instance 0x...` | use after free, named by the Zombie detector | find the over-release or the missing strong reference |
| `*** -[__NSArrayM insertObject:atIndex:]: object cannot be nil` | inserting `nil` into a collection | guard, or use `NSNull` as a placeholder |
| `*** -[__NSArrayM objectAtIndex:]: index 5 beyond bounds [0 .. 2]` | out-of-range index | check `count` first; use `firstObject`/`lastObject` where appropriate |
| `Terminating app due to uncaught exception 'NSInvalidArgumentException'` | a message with an invalid argument; the `reason:` names which | read `reason:`: it is almost always `nil`, a range, or a bad type |
| `-[UIViewController foo]: unrecognized selector` after adding a category in a static library | the category object file was not linked in | add `-ObjC` (or `-all_load`) to Other Linker Flags |
| `Undefined symbols for architecture arm64: "_OBJC_CLASS_$_Foo"` | the class is used but its `.m` is not in the target | add the file to the target's Compile Sources |
| `ARC forbids explicit message send of 'release'` | manual retain/release in an ARC file | delete the call; `-fno-objc-arc` only for legacy files |

## Performance

Cost sits in three places: work on the main thread (any hitch is a dropped frame, not a slow function), allocating and formatting objects in scrolling lists, and unnecessary drawing or image decoding. `objc_msgSend` is fast, a cached selector lookup plus an indirect jump, and only matters in loops that run millions of times.

Measure with Instruments Time Profiler on a Release build (`-Os`), with Invert Call Tree and Hide System Libraries on so the first frames are yours. For memory use Allocations plus the memory graph; for hitches, the Animation Hitches template and the main-thread timeline.

1. Get work off the main thread. Decoding, parsing, disk and network go to a background queue; only the final UI update returns to the main queue. This is the whole win for most apps.
2. Cache formatters and regular expressions. `NSDateFormatter`, `NSNumberFormatter` and `NSRegularExpression` are expensive to create and not thread-safe: one per format per thread, created once.
3. Reuse cells and do not configure off-screen: correct `prepareForReuse`, no layout in `cellForRow`, precomputed row heights.
4. Downsample images to the display size on a background thread instead of decoding a full-resolution image into a small view. This is usually the largest memory and hitch win available.
5. Build with `NSMutableString` or `NSMutableArray`, then copy once. `stringByAppendingString:` in a loop is quadratic.

`@autoreleasepool` in batch loops caps peak memory between iterations. Draw less: `drawRect:` with Core Graphics for complex content, `shouldRasterize` sparingly, and no `cornerRadius` plus `masksToBounds` on scrolling views without a rasterised path. Reducing `objc_msgSend` traffic is worth it only in measured hot loops. The waste of time is micro-optimising dispatch or replacing small Foundation calls with C before Instruments has shown a hot function. Dispatch costs a few nanoseconds; a single main-thread image decode costs milliseconds, and that is where the frame budget went. Equally wasted: adding `-Ofast` to a build whose profile is dominated by UIKit layout.

## ARC in practice

ARC is a compiler transformation with a precise specification, and the edge cases are where leaks and crashes live.

| Declaration | Meaning |
|---|---|
| `strong` | owning reference; the default for object properties and locals |
| `weak` | non-owning, zeroed when the object dies; requires a runtime that supports weak references (all current Apple platforms) |
| `__unsafe_unretained` | non-owning, not zeroed: a dangling pointer waiting to happen |
| `__autoreleasing` | the convention for `NSError **` out-parameters; the compiler inserts the autorelease |
| `__block` | a block-captured variable that can be assigned inside the block; for objects under ARC it is retained |

The casts at the Core Foundation boundary are explicit because ARC does not manage CF types: `CFStringRef cf = CFStringCreateWithCString(NULL, "hi", kCFStringEncodingUTF8); NSString *s = (__bridge_transfer NSString *)cf;` hands ownership to ARC, so the string must not be `CFRelease`d. `__bridge` transfers nothing, `__bridge_transfer` gives ownership to ARC, `__bridge_retained` gives ownership to you, and getting one wrong is a leak or a double free that the compiler cannot detect.

Practical rules: ARC is a per-file setting (`-fobjc-arc` or `-fno-objc-arc`, and the last flag on the command line wins, which is why a stray flag in Other C Flags can silently disable ARC for one file); `dealloc` under ARC must not call `[super dealloc]`; and `dealloc` is still the right place to remove observers and invalidate timers, because ARC will not do that for you.

Blocks are objects: a block assigned to a property needs `copy` (not `strong`), and a block passed to a C API that stores it must be `Block_copy`ed and later `Block_release`d. Under ARC, `Block_copy` is spelled `[block copy]` and the ownership rule is the same.

## Life next to Swift

The bridge is asymmetric and it is worth knowing exactly which direction loses information.

- Objective-C to Swift: list the headers in a bridging header (app target) or expose them through a module (framework). Everything Objective-C is visible to Swift.
- Swift to Objective-C: Xcode generates `App-Swift.h`; Objective-C imports it and sees only classes that inherit `NSObject` and are marked `@objc` or `@objcMembers`.
- What does not cross: Swift structs, enums with associated values, generic types and functions, tuples, top-level functions, protocol extensions, protocols with associated types, SwiftUI views. `@objc` enums with integer raw values do cross.
- Nullability is the contract: an unannotated Objective-C pointer imports into Swift as an implicitly unwrapped optional, which is exactly where Swift crashes come from. `NS_SWIFT_NAME` renames an API for Swift without changing the selector, so both callers stay idiomatic.

A framework that must serve both languages keeps a small Objective-C surface: `NSObject` subclasses, `NSString`/`NSArray`/`NSDictionary` in signatures, `NSError **` rather than Swift `throws`-only APIs, and nullability annotations everywhere. Everything internal can be Swift.

For migration the cheap order is new features in Swift, then leaf screens and services, then the shared model layer last. Keep each migrated piece's Objective-C surface stable so both callers compile during the transition, and delete the bridging-header entry only when the last Objective-C caller is gone.

## Testing and CI

XCTest is the framework; there is no serious alternative on Apple platforms.

```objc
#import <XCTest/XCTest.h>
#import "PNWordCounter.h"

@interface PNWordCounterTests : XCTestCase
@end

@implementation PNWordCounterTests

- (void)testCountsCaseInsensitively {
  PNWordCounter *c = [[PNWordCounter alloc] initWithText:@"The the THE"];
  XCTAssertEqualObjects(c.counts[@"the"], @3);
}

- (void)testEmptyTextYieldsEmptyCounts {
  PNWordCounter *c = [[PNWordCounter alloc] initWithText:@""];
  XCTAssertEqual(c.counts.count, 0u);
}

@end
```

For asynchronous code, `XCTestExpectation` plus `waitForExpectationsWithTimeout:` is the mechanism: create the expectation, `fulfill` it in the completion block, and assert inside the block that the callback arrived on the main thread. `-only-testing:AppTests/PNWordCounterTests` runs one class, which is what you want in the inner loop, and `-parallel-testing-enabled YES` cuts a suite's wall time on CI. UI tests are ten to a hundred times slower, so keep them to the flows that break silently (login, purchase, first launch) and cover the rest with unit tests against a plain `NSObject` service.

CI checklist: `xcodebuild analyze` clean (the Clang analyser finds retain cycles and nil-derefs a reviewer misses); `clang-format --dry-run --Werror` clean; one test run with `-enableAddressSanitizer YES`; one with TSan on the concurrency code; the deployment target pinned so `@available` checks match reality; and the Xcode version pinned, because a compiler upgrade changes warnings and occasionally ARC codegen.

## Interop and FFI

C is the base layer, so C interop is free: include the header and call the function. The parts that need care are ownership and exceptions.

```objc
// C callback into Objective-C
static void on_bytes(void *ctx, const uint8_t *buf, size_t len) {
  PNReader *reader = (__bridge PNReader *)ctx;   // borrowed: the reader owns itself
  [reader consumeBytes:buf length:len];
}

- (void)start {
  reader_start(&_handle, (__bridge void *)self, on_bytes);   // do not let self die while C runs
}
```

Objective-C++ (`.mm`) is where a C++ engine meets Apple's UI, and it is a real language boundary: C++ exceptions and `NSException` do not interoperate, so a `throw` inside a `.mm` file must not cross into a frame that expects `NSException` and vice versa. Build with `-fobjc-arc -std=c++20`, and keep the C++ types out of headers that pure Objective-C files include:

```objc
// PNGraphicsBridge.h  -- pure Objective-C, no C++ types visible
@interface PNGraphicsBridge : NSObject
- (void)renderScene:(NSString *)path intoLayer:(CALayer *)layer;
@end

// PNGraphicsBridge.mm -- the C++ is private
#import "PNGraphicsBridge.h"
#include <memory>
#include "scene.hpp"

@implementation PNGraphicsBridge {
  std::unique_ptr<Scene> _scene;
}
- (void)renderScene:(NSString *)path intoLayer:(CALayer *)layer { /* ... */ }
@end
```

That split, an Objective-C header with an Objective-C++ implementation and C++ types only in ivars, is the only pattern that keeps a mixed codebase compilable in both languages.

## Where it hurts at scale

- Every message send is dynamic: no whole-program devirtualisation, no inlining across a selector unless the compiler sees the receiver's class.
- No module system worth the name: `#import`, a prefix header and naming conventions. Collisions are handled with prefixes (`PN`), and a missing prefix is a bug you find at link time.
- Runtime dynamism is a maintenance liability: swizzling, KVC on private keys and `respondsToSelector:` chains work until an OS update changes behaviour, and none of it is compiler-checked.
- The talent pool is shrinking and new Apple APIs (SwiftUI, SwiftData, most of the modern concurrency story) are Swift-only, so a purely Objective-C codebase stops receiving platform improvements.

## Security

- Secrets in `NSUserDefaults` or a plist are readable from an unencrypted backup and from the container. Use the Keychain (`kSecClassGenericPassword` with `kSecAttrAccessibleWhenPasscodeSetThisDeviceOnly`), never defaults, never a hardcoded key.
- ATS disabled or `NSAllowsArbitraryLoads` set: plaintext HTTP, trivially intercepted on a shared network. Keep App Transport Security on; a legacy host gets a per-domain exception with a justification.
- Insecure deserialisation with `NSKeyedUnarchiver`: untrusted archives can instantiate arbitrary classes. Use `setRequiringSecureCoding:YES` with an explicit `NSSecureCoding` allow-list, and never unarchive data from the network or the pasteboard.
- Format-string and log injection through `NSLog(userString)`: a user string in the format position reads the stack, and logs leak PII into crash reports. Use `NSLog(@"%@", userString)` and keep tokens out of release logs.
- Weak crypto (`CommonCrypto` MD5/SHA-1, ECB mode): use AES-GCM with a fresh random nonce per message and keys in the Keychain, never a hand-rolled construction. `__unsafe_unretained` in the wrong place is a dangling pointer with no zeroing; use `weak` for anything that can outlive its owner.
- URL and scheme handling without validation: opening an arbitrary `NSURL` from a deep link can invoke another app with attacker-chosen parameters or read a `file://` path. Allow-list schemes and hosts and validate every parameter.

## Review checklist

1. Every block that captures `self` uses a `weak` reference, and `dealloc` is observed to run when the screen is dismissed.
2. Every delegate and back-reference property is `weak`; never `assign` for objects, never `strong`.
3. Value-like properties (`NSString`, `NSArray`, `NSDictionary`, blocks) are declared `copy`.
4. No message whose result matters is sent to a possibly-`nil` object without a check.
5. No collection is mutated while being enumerated; `nil` never reaches `addObject:` or `setObject:`.
6. Every KVO registration and notification observer is removed, and every `dispatch_sync` is proven not to target the current queue.
7. UI is touched only on the main thread, and every background completion hops back explicitly.
8. ARC is on for all new files; no manual `retain`/`release`/`dealloc` calls, and no stray `-fno-objc-arc`.
9. Format strings match their argument types; no user data in a format position; no PII in release logs.
10. Public headers carry nullability annotations and lightweight generics; initialisers are marked `NS_DESIGNATED_INITIALIZER`.
11. Category methods are prefixed, and no two categories define the same selector.
12. Secrets are in the Keychain, ATS is on, any unarchiving requires secure coding with an allow-list, and every CF or C boundary uses the right bridge cast with anything C stores outliving the call.

## Primary sources and version checks

- [Programming with Objective-C (Apple archive)](https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/ProgrammingWithObjectiveC/Introduction/Introduction.html)
- [Objective-C Runtime (Apple Developer Documentation)](https://developer.apple.com/documentation/objectivec/objective-c-runtime)
- [Objective-C Automatic Reference Counting (Clang)](https://clang.llvm.org/docs/AutomaticReferenceCounting.html)
- [Objective-C Literals (Clang)](https://clang.llvm.org/docs/ObjectiveCLiterals.html)
- [Xcode Release Notes](https://developer.apple.com/documentation/xcode-release-notes)
- [Foundation (Apple Developer Documentation)](https://developer.apple.com/documentation/foundation)
- [Clang Release Notes](https://clang.llvm.org/docs/ReleaseNotes.html)
- [Objective-C Runtime Reference (Apple Developer Documentation)](https://developer.apple.com/documentation/objectivec)
