# Objective-C

**एक नज़र में (हिंदी):** Apple की पुरानी भाषा — 1984 से Mac और iPhone का आधार। आज नए काम के लिए Swift, पर पुराना कोड अभी ज़िंदा है।

| | |
|---|---|
| पहला रिलीज़ | 1984 (Brad Cox), Apple's main language 1988–2014 — Brad Cox and Tom Love |
| Paradigm | Object-oriented (Smalltalk-style messaging) on top of C |
| Typing | Static for primitives, dynamic for objects (id, dynamic dispatch) |
| Memory | Manual retain/release historically; ARC since 2011 |
| File extension | `.m, .mm, .h` |
| Current version | Maintained by Apple; no new language features planned |
| TIOBE, Dec 2026 | 29 (0.55%) |

## 1. What it is and where it is used

Objective-C adds Smalltalk-style message passing to C: `[object message]` instead of `object.method()`. It powered every Apple app for three decades and remains common in large iOS codebases, SDKs and older macOS software.

**Used for:** legacy iOS and macOS apps, Apple SDK bridges, audio and graphics libraries, apps that mix C++ (Objective-C++).

## 2. Syntax foundations

```objective-c
#import <Foundation/Foundation.h>

@interface Order : NSObject
@property (nonatomic, copy) NSString *orderId;
@property (nonatomic) double amount;
@property (nonatomic, copy) NSString *status;
@end

@implementation Order
@end

int main(void) {
    @autoreleasepool {
        Order *o = [Order new];
        o.orderId = @"A1";
        o.amount = 1000;
        o.status = @"paid";
        NSLog(@"Order %@ total: %.2f", o.orderId, o.amount * 1.18);
    }
    return 0;
}
```

Square brackets send messages: `[obj method:arg]`. `@property` generates getters and setters. `@autoreleasepool` manages temporary objects. ARC handles retain/release unless you opt out.

## 3. Syntax highlighting — this language's tokens

How Objective-C source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Objective-C | Colour |
|---|---|---|
| Keyword | `@interface, @property, @implementation` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, for, @try` | #C586C0 mauve / #C678DD purple |
| String | `@"paid"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `1.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `NSLog` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `o.amount` | #9CDCFE light blue / #E06C75 red |
| Operator | `->` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: At-sign tokens (`@interface`, `@"string"`) are Objective-C's signature and get their own colour. Message sends in brackets make the bracket-matching feature essential.

## 4. Strengths

- Full C and C++ interoperability in one file (`.mm`).
- Mature runtime with dynamic dispatch and introspection.
- Still the substrate under much of Apple's SDK.
- ARC removes most manual memory work in new code.
- Stable — the language has not changed in years.

## 5. Weaknesses and traps

- Verbose, unfamiliar syntax for newcomers.
- Apple recommends Swift for new development.
- Weaker type safety and modern features than Swift.
- Shrinking talent pool and fewer new tutorials.
- String-heavy dynamic APIs are error-prone.

## 6. Common mistakes

- Retain cycles from strong `delegate` properties (use `weak`).
- Calling methods on a deallocated object.
- Mixing ARC and manual retain/release in one target.
- Ignoring nullability annotations and crashing on nil.
- Doing UI work off the main thread.

## 7. Best practices in 2026

- Use ARC, `weak` delegates and nullability annotations (`nullable`/`nonnull`).
- Prefer properties to manual ivars; mark them `copy` for strings.
- Keep C++ in `.mm` files and isolate it behind a clean interface.
- Write tests with XCTest; use Instruments for leaks and performance.
- Migrate file by file to Swift where practical.
- Document the threading contract of every class.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| IDE | Xcode |
| Frameworks | Foundation, UIKit, AppKit, Core Audio |
| Package manager | CocoaPods, Swift Package Manager, Carthage |
| Testing | XCTest, OCMock |
| Analysis | Instruments, clang static analyzer |
| Bridging | Swift interop, Objective-C++ |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Objective-C idiom: message sends, properties and ARC memory rules | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you maintain Apple apps or SDKs written before Swift, or need C/C++ interop on Apple platforms.
- **Avoid when:** any new Apple app — write Swift; or cross-platform work.
- **Compared with:** older and more verbose than Swift; the same runtime underneath; still the only way into some legacy Apple code.
