# Objective-C — A to Z (complete reference)

**एक नज़र में (हिंदी):** Objective-C में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 11 |
| Number / literal forms | 11 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://developer.apple.com/documentation/objectivec |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Objective-C adds Smalltalk-style message passing to C. It powered Apple apps for three decades and remains in legacy codebases.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `@autoreleasepool` | Keyword | Scope for temporary objects | #569CD6 blue / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `@catch` | Control keyword | Handle an exception | #C586C0 mauve / #C678DD purple |
| `copy` | Modifier / annotation | Copy on assignment | #569CD6 blue / #E06C75 red |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `@encode` | Operator | Type encoding for a value | #D4D4D4 grey / #56B6C2 cyan |
| `@end` | Control keyword | Close a class or category | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `@finally` | Control keyword | Always-run block | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `id` | Type / class | Any object reference | #4EC9B0 teal / #E5C07B yellow |
| `@implementation` | Keyword | Provide the implementation | #569CD6 blue / #C678DD purple |
| `instancetype` | Type / class | Instance of the current class | #4EC9B0 teal / #E5C07B yellow |
| `@interface` | Keyword | Declare a class interface | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | No object | #569CD6 blue / #D19A66 orange |
| `Nil` | Literal / constant | No class | #569CD6 blue / #D19A66 orange |
| `NO` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `nonatomic` | Modifier / annotation | No thread-safe accessor | #569CD6 blue / #E06C75 red |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `@optional` | Modifier / annotation | Protocol method that may be absent | #569CD6 blue / #E06C75 red |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `@property` | Keyword | Declare a property | #569CD6 blue / #C678DD purple |
| `@protocol` | Keyword | Declare a protocol | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `@required` | Modifier / annotation | Protocol method that must be present | #569CD6 blue / #E06C75 red |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `@selector` | Operator | Reference a method by name | #D4D4D4 grey / #56B6C2 cyan |
| `self` | Keyword | Current object | #569CD6 blue / #C678DD purple |
| `strong` | Modifier / annotation | Owning reference, the default | #569CD6 blue / #E06C75 red |
| `super` | Keyword | Parent class access | #569CD6 blue / #C678DD purple |
| `@synchronized` | Keyword | Mutual exclusion on an object | #569CD6 blue / #C678DD purple |
| `@synthesize` | Keyword | Generate accessors | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `@try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `weak` | Modifier / annotation | Non-owning reference | #569CD6 blue / #E06C75 red |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `YES` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Pointer or value equality | #D4D4D4 grey / #56B6C2 cyan |
| `isEqual:` | Operator | Object value equality | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Struct member through a pointer | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | Property access, modern syntax | #D4D4D4 grey / #56B6C2 cyan |
| `[ ]` | Operator | Message send | #D4D4D4 grey / #56B6C2 cyan |
| `?:` | Operator | Ternary | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Block literal | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 32-bit | #569CD6 blue / #D19A66 orange |
| `42L` | long | #569CD6 blue / #D19A66 orange |
| `42LL` | long long | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | double | #569CD6 blue / #D19A66 orange |
| `3.14f` | float | #569CD6 blue / #D19A66 orange |
| `0.18` | double | #569CD6 blue / #D19A66 orange |
| `@42` | NSNumber literal | #569CD6 blue / #D19A66 orange |
| `@"text"` | NSString literal | #569CD6 blue / #D19A66 orange |
| `@[1, 2]` | NSArray literal | #569CD6 blue / #D19A66 orange |
| `@YES / @NO` | Boxed booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `id` | Any object | #4EC9B0 teal / #E5C07B yellow |
| `NSInteger` | Pointer-sized signed integer | #4EC9B0 teal / #E5C07B yellow |
| `CGFloat` | Floating point for graphics | #4EC9B0 teal / #E5C07B yellow |
| `BOOL` | YES or NO | #4EC9B0 teal / #E5C07B yellow |
| `NSString` | Immutable text | #4EC9B0 teal / #E5C07B yellow |
| `NSArray` | Ordered collection | #4EC9B0 teal / #E5C07B yellow |
| `NSDictionary` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `NSNumber` | Boxed number | #4EC9B0 teal / #E5C07B yellow |
| `NSObject` | Root class | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `NSArray arrayWithObjects` | Built-in function | Create an array | #DCDCAA yellow / #61AFEF blue |
| `NSDate date` | Built-in function | Current date and time | #DCDCAA yellow / #61AFEF blue |
| `NSDictionary dictionaryWithObjectsAndKeys` | Built-in function | Create a dictionary | #DCDCAA yellow / #61AFEF blue |
| `NSFileManager defaultManager` | Built-in function | Shared file manager | #DCDCAA yellow / #61AFEF blue |
| `NSJSONSerialization` | Built-in function | Parse or build JSON | #DCDCAA yellow / #61AFEF blue |
| `NSLog` | Built-in function | Print a formatted line | #DCDCAA yellow / #61AFEF blue |
| `NSNumber numberWithInt` | Built-in function | Box an integer | #DCDCAA yellow / #61AFEF blue |
| `NSString stringWithFormat` | Built-in function | Build a formatted string | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.m`, `.mm` for Objective-C++, `.h` |
| Encoding | UTF-8 |
| Comment | `//`, `/* */` |
| Build | Xcode, clang, CocoaPods, Swift Package Manager |
| Memory | ARC since 2011 |

## Part 7 — What the machine actually runs

clang compiles Objective-C to machine code with a dynamic runtime: message sends become `objc_msgSend` calls that look up the method at run time, which is why method names are strings in the binary. `NSInteger` is pointer-sized, so 64-bit on modern Macs. Money should be `NSDecimalNumber`, not `double`.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Foundation` | NSObject, NSString, NSArray, NSDictionary, NSNumber, NSDate |
| `Foundation collections` | NSMutableArray, NSMutableDictionary, NSSet |
| `Foundation files` | NSFileManager, NSURL, NSData |
| `Foundation networking` | NSURLSession, NSURLRequest |
| `Foundation concurrency` | NSOperation, NSOperationQueue, dispatch queues |
| `Foundation formatting` | NSNumberFormatter, NSDateFormatter |
| `UIKit` | UIView, UIViewController, UITableView, UIColor |
| `AppKit` | NSView, NSWindow, NSApplication |
| `Core Foundation` | CFString, CFArray, CFDictionary, memory management |
| `Core Graphics` | CGContext, CGPath, CGAffineTransform |
| `Grand Central Dispatch` | dispatch_async, dispatch_group, dispatch_semaphore |
| `objc/runtime` | Class and method introspection, associated objects |
