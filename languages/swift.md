# Swift

**एक नज़र में (हिंदी):** Apple की आधुनिक भाषा — iPhone, iPad, Mac ऐप्स के लिए। सुरक्षित, तेज़ और पढ़ने में साफ़।

| | |
|---|---|
| पहला रिलीज़ | 2014 — Chris Lattner, Apple |
| Paradigm | Multi-paradigm: protocol-oriented, object-oriented, functional |
| Typing | Static, strong, with optionals and type inference |
| Memory | Automatic reference counting (ARC), no tracing GC |
| File extension | `.swift` |
| Current version | Swift 6.x (2025–26), open source with Linux and server support |
| TIOBE, Dec 2026 | 16 (0.97%) |

## 1. What it is and where it is used

Swift is Apple's replacement for Objective-C: modern syntax, value types, optionals that force you to handle absence, protocol-oriented design, and memory managed by ARC. It is the only practical language for native iOS, macOS, watchOS and visionOS apps.

**Used for:** iOS/macOS/watchOS apps, SwiftUI interfaces, server-side Swift (Vapor), command-line tools, some ML on Apple platforms (Core ML).

## 2. Syntax foundations

```swift
import Foundation

struct Order {
    let id: String
    let amount: Double
    var status: String
}

enum BillingError: Error { case empty }

let gst = 0.18

func total(_ orders: [Order]) throws -> Double {
    guard !orders.isEmpty else { throw BillingError.empty }
    let sum = orders
        .filter { $0.status != "cancelled" }
        .reduce(0) { $0 + $1.amount }
    return (sum * (1 + gst) * 100).rounded() / 100
}

let orders = [Order(id: "A1", amount: 1000, status: "paid"),
              Order(id: "A2", amount: 500, status: "cancelled")]

do { print("Total: \(try total(orders))") }
catch { print("error: \(error)") }
```

`let` is constant, `var` is mutable. Optionals (`String?`) must be unwrapped with `if let`, `guard let` or `??`. Protocols with default implementations replace much inheritance. `async`/`await` and actors are built in.

## 3. Syntax highlighting — this language's tokens

How Swift source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Swift | Colour |
|---|---|---|
| Keyword | `struct, let, func, guard` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, throw, try` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Order` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `->` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: `@State`, `@Published` and other property wrappers get the decorator colour. String interpolation `\( )` is parsed as code inside a string in Xcode's theme.

## 4. Strengths

- Safe by default: optionals, value semantics, no null pointer crashes.
- Fast — compiled to native code with ARC rather than a tracing GC.
- SwiftUI makes declarative UI genuinely pleasant.
- Readable, modern syntax that is easy to review.
- Open source, with Linux and server-side support.

## 5. Weaknesses and traps

- Effectively Apple-only for real products; Linux support is niche.
- Xcode is required for iOS builds, and it is macOS-only.
- Language and SDK churn between major versions.
- Smaller job market outside Apple-platform companies.
- ARC cycles need manual `weak`/`unowned` handling.

## 6. Common mistakes

- Force-unwrapping (`!`) values that can be nil.
- Retain cycles from closures capturing `self` strongly.
- Doing heavy work on the main thread.
- Mutating arrays inside a `forEach` while iterating.
- Ignoring `Sendable` and actor isolation warnings under Swift 6 concurrency.

## 7. Best practices in 2026

- Prefer `let` and value types (`struct`) over classes unless identity matters.
- Use `guard let` for early exit; avoid nested `if let` pyramids.
- Adopt SwiftUI plus Observation for new UI; keep view bodies small.
- Use `async`/`await` and actors instead of callback pyramids.
- Enable strict concurrency checking; test with XCTest or Swift Testing.
- Format with swift-format; lint with SwiftLint.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| IDE | Xcode, VS Code (limited) |
| UI | SwiftUI, UIKit, AppKit |
| Server | Vapor, Hummingbird |
| Package manager | Swift Package Manager |
| Testing | XCTest, Swift Testing |
| Format / lint | swift-format, SwiftLint |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Swift idiom: optionals, protocols, value types and async/await | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you ship anything for iPhone, iPad, Mac, Watch or Vision Pro, or want a safe modern language on Apple platforms.
- **Avoid when:** cross-platform backends, Windows or Android-first products, or teams without macOS machines.
- **Compared with:** safer and friendlier than Objective-C; less portable than Kotlin; comparable to Kotlin in feel, with ARC instead of GC.
