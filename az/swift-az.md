# Swift — A to Z (complete reference)

**एक नज़र में (हिंदी):** Swift में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 68 |
| Operators and punctuation | 14 |
| Number / literal forms | 14 |
| Data types | 14 |
| Built-ins listed | 16 |
| Official reference | https://docs.swift.org/swift-book/documentation/the-swift-programming-language/lexicalstructure/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Swift has about **50 keywords**, split into declarations, statements and expressions. Many modifiers (`weak`, `lazy`, `mutating`) are contextual.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `actor` | Type / class | Reference type with isolated state | #4EC9B0 teal / #E5C07B yellow |
| `any` | Type / class | Existential type | #4EC9B0 teal / #E5C07B yellow |
| `as` | Operator | Cast or type test | #D4D4D4 grey / #56B6C2 cyan |
| `associatedtype` | Keyword | Placeholder type in a protocol | #569CD6 blue / #C678DD purple |
| `async` | Modifier / annotation | Asynchronous function | #569CD6 blue / #E06C75 red |
| `await` | Control keyword | Await an async call | #C586C0 mauve / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Switch branch or enum case | #C586C0 mauve / #C678DD purple |
| `catch` | Control keyword | Handle thrown error | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Reference type | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |
| `convenience` | Modifier / annotation | Secondary initialiser | #569CD6 blue / #E06C75 red |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `default` | Control keyword | Switch fallback | #C586C0 mauve / #C678DD purple |
| `defer` | Control keyword | Run at scope exit | #C586C0 mauve / #C678DD purple |
| `deinit` | Keyword | Destructor | #569CD6 blue / #C678DD purple |
| `do` | Control keyword | Scope or try block | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Type / class | Value type with cases | #4EC9B0 teal / #E5C07B yellow |
| `extension` | Keyword | Add members to an existing type | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fallthrough` | Control keyword | Continue into the next case | #C586C0 mauve / #C678DD purple |
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `fileprivate` | Modifier / annotation | Visible in this file | #569CD6 blue / #E06C75 red |
| `final` | Modifier / annotation | Cannot be overridden | #569CD6 blue / #E06C75 red |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `func` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `guard` | Control keyword | Early exit unless condition holds | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load a module | #569CD6 blue / #C678DD purple |
| `in` | Operator | Part of for syntax | #D4D4D4 grey / #56B6C2 cyan |
| `indirect` | Modifier / annotation | Enum case holds a recursive value | #569CD6 blue / #E06C75 red |
| `init` | Keyword | Initialiser | #569CD6 blue / #C678DD purple |
| `inout` | Modifier / annotation | Pass by reference | #569CD6 blue / #E06C75 red |
| `internal` | Modifier / annotation | Default visibility, whole module | #569CD6 blue / #E06C75 red |
| `is` | Operator | Type check | #D4D4D4 grey / #56B6C2 cyan |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lazy` | Modifier / annotation | Created on first use | #569CD6 blue / #E06C75 red |
| `let` | Keyword | Immutable binding | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `mutating` | Modifier / annotation | Method can change the value | #569CD6 blue / #E06C75 red |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | No value, for optionals | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `open` | Modifier / annotation | Subclassable outside the module | #569CD6 blue / #E06C75 red |
| `operator` | Keyword | Declare an operator | #569CD6 blue / #C678DD purple |
| `Optional` | Type / class | Wrapper that may hold nil | #4EC9B0 teal / #E5C07B yellow |
| `override` | Modifier / annotation | Replace an inherited member | #569CD6 blue / #E06C75 red |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `private` | Modifier / annotation | Visible in the enclosing scope | #569CD6 blue / #E06C75 red |
| `protocol` | Keyword | Behaviour contract | #569CD6 blue / #C678DD purple |
| `public` | Modifier / annotation | Visible to other modules | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `repeat` | Control keyword | Do-while loop | #C586C0 mauve / #C678DD purple |
| `required` | Modifier / annotation | Subclasses must implement | #569CD6 blue / #E06C75 red |
| `Result` | Type / class | Success or failure value | #4EC9B0 teal / #E5C07B yellow |
| `rethrows` | Modifier / annotation | Rethrows from a closure | #569CD6 blue / #E06C75 red |
| `return` | Control keyword | Leave function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `self` | Keyword | Current instance | #569CD6 blue / #C678DD purple |
| `Self` | Type / class | The conforming type | #4EC9B0 teal / #E5C07B yellow |
| `some` | Type / class | Opaque result type | #4EC9B0 teal / #E5C07B yellow |
| `static` | Modifier / annotation | Type-level member | #569CD6 blue / #E06C75 red |
| `struct` | Type / class | Value type | #4EC9B0 teal / #E5C07B yellow |
| `subscript` | Keyword | Indexing accessor | #569CD6 blue / #C678DD purple |
| `super` | Keyword | Parent class access | #569CD6 blue / #C678DD purple |
| `switch` | Control keyword | Pattern-based branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `throw` | Control keyword | Throw an error | #C586C0 mauve / #C678DD purple |
| `throws` | Modifier / annotation | Function can throw | #569CD6 blue / #E06C75 red |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Call something that throws | #C586C0 mauve / #C678DD purple |
| `typealias` | Keyword | Name for an existing type | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unowned` | Modifier / annotation | Non-owning, assumed non-nil | #569CD6 blue / #E06C75 red |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Mutable binding | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `weak` | Modifier / annotation | Non-owning reference | #569CD6 blue / #E06C75 red |
| `where` | Keyword | Constraint clause | #569CD6 blue / #C678DD purple |
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `== !=` | Operator | Equatable comparison | #D4D4D4 grey / #56B6C2 cyan |
| `=== !==` | Operator | Reference identity for classes | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `??` | Operator | Nil-coalescing | #D4D4D4 grey / #56B6C2 cyan |
| `?.` | Operator | Optional chaining | #D4D4D4 grey / #56B6C2 cyan |
| `!` | Operator | Force unwrap, avoid | #D4D4D4 grey / #56B6C2 cyan |
| `... / ..<` | Operator | Closed and half-open ranges | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Return type | #D4D4D4 grey / #56B6C2 cyan |
| `as? / as!` | Operator | Conditional and forced cast | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `=> (no)` | Operator | Not used; Swift uses in for closures | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Int, 64-bit on modern platforms | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary literal | #569CD6 blue / #D19A66 orange |
| `0o755` | Octal literal | #569CD6 blue / #D19A66 orange |
| `0xFF` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `1_000_000` | Underscore separator | #569CD6 blue / #D19A66 orange |
| `3.14` | Double | #569CD6 blue / #D19A66 orange |
| `3.14 as Float` | Float, 32-bit | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `0.1 + 0.2` | IEEE-754, not exactly 0.3 | #569CD6 blue / #D19A66 orange |
| `"text"` | String, Unicode grapheme clusters | #569CD6 blue / #D19A66 orange |
| `"""text"""` | Multi-line string | #569CD6 blue / #D19A66 orange |
| `\n \t \\ \(expr)` | Escapes and interpolation | #569CD6 blue / #D19A66 orange |
| `nil` | No value for an optional | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Int` | Signed 64-bit on 64-bit platforms | #4EC9B0 teal / #E5C07B yellow |
| `UInt` | Unsigned | #4EC9B0 teal / #E5C07B yellow |
| `Int8 / Int16 / Int32 / Int64` | Fixed-width integers | #4EC9B0 teal / #E5C07B yellow |
| `Double` | 64-bit float | #4EC9B0 teal / #E5C07B yellow |
| `Float` | 32-bit float | #4EC9B0 teal / #E5C07B yellow |
| `Bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `String` | Unicode text, value type | #4EC9B0 teal / #E5C07B yellow |
| `Character` | Single grapheme cluster | #4EC9B0 teal / #E5C07B yellow |
| `Array<T>` | Ordered collection | #4EC9B0 teal / #E5C07B yellow |
| `Dictionary<K,V>` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `Set<T>` | Unique values | #4EC9B0 teal / #E5C07B yellow |
| `Optional<T>` | Value or nil | #4EC9B0 teal / #E5C07B yellow |
| `Result<T,E>` | Success or failure | #4EC9B0 teal / #E5C07B yellow |
| `struct / class` | Value type / reference type | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abs` | Built-in function | Absolute value | #DCDCAA yellow / #61AFEF blue |
| `Array(repeating:count:)` | Built-in function | Repeated array | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Date.now` | Built-in function | Current date and time | #DCDCAA yellow / #61AFEF blue |
| `Dictionary(uniqueKeysWithValues:)` | Built-in function | Build a dictionary | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `filter` | Built-in function | Keep matching elements | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Int("42")` | Built-in function | Text to optional Int | #DCDCAA yellow / #61AFEF blue |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `JSONEncoder` | Built-in function | Encode to JSON | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Transform a collection | #DCDCAA yellow / #61AFEF blue |
| `max` | Built-in function | Larger of two values | #DCDCAA yellow / #61AFEF blue |
| `min` | Built-in function | Smaller of two values | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Write to stdout | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `reduce` | Built-in function | Fold a collection | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sorted` | Built-in function | Return a sorted array | #DCDCAA yellow / #61AFEF blue |
| `String(describing:)` | Built-in function | Convert to text | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Task` | Built-in function | Start concurrent work | #DCDCAA yellow / #61AFEF blue |

### Z

| Word | Category | What it does | Colour |
|---|---|---|---|
| `zip` | Built-in function | Pair two sequences | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.swift` |
| Source encoding | UTF-8 |
| Comment | `//`, `/* */`, `///` docs |
| Build | Xcode, `swift build`, Swift Package Manager |
| Entry point | `@main` or top-level code in a script |
| Platforms | Apple platforms; Linux and Windows officially supported |

## Part 7 — What the machine actually runs

Swift compiles with LLVM to native machine code; memory is managed by ARC (reference counting inserted at compile time), not a tracing garbage collector. Integers are fixed-width two's complement and **trap on overflow** rather than wrapping. `String` counts characters as extended grapheme clusters, so `"नमस्ते".count` is 3, not the byte length — the right behaviour for Indian-language text.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Swift` | Array, Dictionary, Set, String, Optional, Result, Range |
| `Foundation` | Date, URL, Data, FileManager, JSONEncoder, NumberFormatter |
| `FoundationNetworking` | URLSession on Linux |
| `SwiftUI` | Declarative user interface |
| `UIKit / AppKit` | Imperative user interface on iOS and macOS |
| `Combine` | Publishers and reactive streams |
| `Dispatch` | GCD queues, timers, groups |
| `Concurrency` | async/await, Task, actor, TaskGroup |
| `CoreGraphics` | Geometry, drawing, transforms |
| `CoreFoundation` | Low-level C-based types |
| `os` | Logger and signposts |
| `Codable` | Encoding and decoding protocols |
| `CryptoKit` | Hashes, signatures, symmetric encryption |
| `AVFoundation` | Audio and video playback and capture |
| `CoreData` | Object graph and persistence |
| `MapKit / CoreLocation` | Maps and location services |
| `UserDefaults` | Small persisted preferences |
| `SwiftData` | Modern persistence layer |
| `Testing / XCTest` | Unit and UI tests |

## Reading tip

Property wrappers (`@State`, `@Published`) get the decorator colour. String interpolation `\( )` is parsed as code inside the string. `?.` and `??` are the operators that mark optional handling.
