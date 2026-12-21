# Objective-C

## Snapshot
C with Smalltalk-style message passing, manual or ARC reference counting, dynamic dispatch (`objc_msgSend`), header/implementation split. Sending a message to `nil` returns `nil`/zero rather than crashing — which hides bugs instead of preventing them. Mostly legacy iOS/macOS, and interop glue for Swift.

## Commands
```bash
clang -fobjc-arc -Wall -Wextra -Werror file.m -framework Foundation
xcodebuild -scheme App -destination 'platform=iOS Simulator,name=iPhone 15' test
xcrun clang-format -i file.m
instruments -t "Allocations" App
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| Message to `nil` | silently no-ops, wrong defaults | check before sending when the result matters |
| Retain cycle with a block | memory never freed | `__weak typeof(self) weakSelf = self;` |
| Strong delegate | cycle | `weak`/`assign` delegate properties |
| Missing `[super dealloc]`/wrong ARC mix | over-release or leak | ARC everywhere; do not call `dealloc`/`release` under ARC |
| `nil` in an `NSArray`/`NSDictionary` | exception | `NSNull`, or check |
| Mutating a collection while enumerating | exception | enumerate a copy |
| Block capturing a mutable loop variable | wrong value | capture an immutable copy |
| Format string mismatch (`%@` vs `%d`) | garbage or crash | match the specifier to the type |
| `strong` vs `copy` for `NSString` | a mutable string changes under you | `copy` for value-like properties |
| Category method collision | one implementation silently wins | prefix category methods |
| KVO without removing the observer | crash on dealloc | remove in `dealloc` |
| `dispatch_sync` on the main queue | deadlock | `dispatch_async`, or check the queue |

## Debugging
Xcode LLDB: `po object`, `p (int)expr`, `bt`, exception breakpoints (catch the throw site). Zombies (`NSZombieEnabled`) for over-released objects, Address Sanitizer for memory errors, the memory graph for retain cycles. `NSLog(@"%@ %d", obj, n)` is the fastest instrumentation; guard the format string. Read the first frame in your own code — the frames above are usually UIKit.

## Error decoder
`unrecognized selector sent to instance` → a message to the wrong type (often a `nil` that became something else, or a wrong cast). `EXC_BAD_ACCESS` → a deallocated object or a bad pointer. `NSInvalidArgumentException: *** -[__NSArrayM insertObject:atIndex:]: object cannot be nil` → a nil element. Full table: `../core/error-message-decoder.md`.

## Performance
Instruments Time Profiler first. Wins: avoid repeated `NSDateFormatter`/`NSRegularExpression` creation (cache them), reuse cells properly, downsample images off the main thread, avoid `NSString` concatenation in loops (`NSMutableString`), reduce `objc_msgSend` traffic in hot loops where measured, and use `dispatch_async` for I/O.

## Review checklist
1. No message sent to a possibly-`nil` object where the result matters.
2. Blocks capturing `self` use a weak reference.
3. Delegates are `weak`; observers removed in `dealloc`.
4. ARC everywhere; no manual `retain`/`release`.
5. `copy` on value-like properties (`NSString`, `NSArray`, blocks).
6. No collection mutation during enumeration.
7. Format strings match their arguments.
8. Builds clean with `-Wall -Wextra -Werror`; tests cover the nil paths.
