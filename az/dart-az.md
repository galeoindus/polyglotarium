# Dart — A to Z (complete reference)

**एक नज़र में (हिंदी):** Dart में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 63 |
| Operators and punctuation | 14 |
| Number / literal forms | 14 |
| Data types | 13 |
| Built-ins listed | 16 |
| Official reference | https://dart.dev/language/keywords |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Dart has about **63 keywords**, split into reserved, built-in and contextual. Null safety adds `late` and the `?` family of operators.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abstract` | Modifier / annotation | No implementation | #569CD6 blue / #E06C75 red |
| `as` | Operator | Cast or import alias | #D4D4D4 grey / #56B6C2 cyan |
| `assert` | Keyword | Debug-only check | #569CD6 blue / #C678DD purple |
| `async` | Modifier / annotation | Asynchronous function | #569CD6 blue / #E06C75 red |
| `await` | Control keyword | Wait for a future | #C586C0 mauve / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `catch` | Control keyword | Handle exception | #C586C0 mauve / #C678DD purple |
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |
| `const` | Modifier / annotation | Compile-time constant | #569CD6 blue / #E06C75 red |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |
| `covariant` | Modifier / annotation | Narrow an overridden parameter | #569CD6 blue / #E06C75 red |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `default` | Control keyword | Switch fallback | #C586C0 mauve / #C678DD purple |
| `deferred` | Modifier / annotation | Load a library lazily | #569CD6 blue / #E06C75 red |
| `do` | Control keyword | Do-while loop | #C586C0 mauve / #C678DD purple |
| `dynamic` | Type / class | No static checking | #4EC9B0 teal / #E5C07B yellow |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `enum` | Type / class | Enumeration | #4EC9B0 teal / #E5C07B yellow |
| `export` | Keyword | Re-export a library | #569CD6 blue / #C678DD purple |
| `extends` | Keyword | Inherit a class | #569CD6 blue / #C678DD purple |
| `extension` | Keyword | Add members to a type | #569CD6 blue / #C678DD purple |
| `external` | Modifier / annotation | Implemented elsewhere | #569CD6 blue / #E06C75 red |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `factory` | Modifier / annotation | Constructor that need not create | #569CD6 blue / #E06C75 red |
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `final` | Modifier / annotation | Assignable once | #569CD6 blue / #E06C75 red |
| `finally` | Control keyword | Always-run block | #C586C0 mauve / #C678DD purple |
| `for` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `Future` | Type / class | Value available later | #4EC9B0 teal / #E5C07B yellow |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `get` | Keyword | Getter | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `implements` | Keyword | Implement an interface | #569CD6 blue / #C678DD purple |
| `import` | Keyword | Load a library | #569CD6 blue / #C678DD purple |
| `in` | Operator | Part of for syntax | #D4D4D4 grey / #56B6C2 cyan |
| `interface` | Keyword | Class usable as an interface | #569CD6 blue / #C678DD purple |
| `is` | Operator | Type test with promotion | #D4D4D4 grey / #56B6C2 cyan |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `late` | Modifier / annotation | Initialised after declaration | #569CD6 blue / #E06C75 red |
| `library` | Keyword | Declare a library | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `mixin` | Keyword | Reusable member set | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `new` | Operator | Construct an object, optional | #D4D4D4 grey / #56B6C2 cyan |
| `null` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `on` | Keyword | Extension or mixin constraint | #569CD6 blue / #C678DD purple |
| `operator` | Keyword | Overload an operator | #569CD6 blue / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `part` | Keyword | Include another file | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `required` | Modifier / annotation | Named parameter must be given | #569CD6 blue / #E06C75 red |
| `rethrow` | Control keyword | Re-throw the current error | #C586C0 mauve / #C678DD purple |
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set` | Keyword | Setter | #569CD6 blue / #C678DD purple |
| `show` | Keyword | Limit what an import exposes | #569CD6 blue / #C678DD purple |
| `static` | Modifier / annotation | Class-level member | #569CD6 blue / #E06C75 red |
| `Stream` | Type / class | Sequence of asynchronous events | #4EC9B0 teal / #E5C07B yellow |
| `super` | Keyword | Parent class access | #569CD6 blue / #C678DD purple |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `sync` | Modifier / annotation | Generator that yields values | #569CD6 blue / #E06C75 red |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `this` | Keyword | Current instance | #569CD6 blue / #C678DD purple |
| `throw` | Control keyword | Throw an exception | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |
| `typedef` | Keyword | Function type alias | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Mutable local | #569CD6 blue / #C678DD purple |
| `void` | Type / class | No value | #4EC9B0 teal / #E5C07B yellow |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `with` | Keyword | Apply mixins | #569CD6 blue / #C678DD purple |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yield` | Control keyword | Produce from a generator | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic; `/` returns a double | #D4D4D4 grey / #56B6C2 cyan |
| `~/` | Operator | Integer division | #D4D4D4 grey / #56B6C2 cyan |
| `== !=` | Operator | Equality, overloadable | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise | #D4D4D4 grey / #56B6C2 cyan |
| `<< >> >>>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `?? ??=` | Operator | Null-aware fallback and assignment | #D4D4D4 grey / #56B6C2 cyan |
| `?. ?[]` | Operator | Null-aware access | #D4D4D4 grey / #56B6C2 cyan |
| `!` | Operator | Assert non-null, throws if null | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Arrow function or map entry | #D4D4D4 grey / #56B6C2 cyan |
| `..` | Operator | Cascade, chain calls on one object | #D4D4D4 grey / #56B6C2 cyan |
| `is / as` | Operator | Type test and cast | #D4D4D4 grey / #56B6C2 cyan |
| `...` | Operator | Spread into a collection | #D4D4D4 grey / #56B6C2 cyan |
| `=> (map)` | Operator | Key-value separator | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 64-bit | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary literal | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `1_000_000` | Digit separator | #569CD6 blue / #D19A66 orange |
| `3.14` | double, IEEE-754 | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `0.1 + 0.2` | Not exactly 0.3 | #569CD6 blue / #D19A66 orange |
| `'A'` | String of length 1, no char type | #569CD6 blue / #D19A66 orange |
| `"text"` | String, UTF-16 internally | #569CD6 blue / #D19A66 orange |
| `'''text'''` | Multi-line string | #569CD6 blue / #D19A66 orange |
| `r"raw"` | Raw string, no escapes | #569CD6 blue / #D19A66 orange |
| `$x / ${x.y}` | Interpolation | #569CD6 blue / #D19A66 orange |
| `null` | No value | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | 64-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `double` | 64-bit IEEE-754 | #4EC9B0 teal / #E5C07B yellow |
| `num` | int or double | #4EC9B0 teal / #E5C07B yellow |
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `String` | Immutable UTF-16 text | #4EC9B0 teal / #E5C07B yellow |
| `List<T>` | Ordered collection | #4EC9B0 teal / #E5C07B yellow |
| `Set<T>` | Unique values | #4EC9B0 teal / #E5C07B yellow |
| `Map<K,V>` | Key-value map | #4EC9B0 teal / #E5C07B yellow |
| `dynamic` | No static checking | #4EC9B0 teal / #E5C07B yellow |
| `Object` | Root type | #4EC9B0 teal / #E5C07B yellow |
| `Future<T>` | Async result | #4EC9B0 teal / #E5C07B yellow |
| `Stream<T>` | Async sequence | #4EC9B0 teal / #E5C07B yellow |
| `Duration` | Time span | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `contains` | Built-in function | Membership test | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `DateTime.now` | Built-in function | Current time | #DCDCAA yellow / #61AFEF blue |
| `double.parse` | Built-in function | Text to double | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fold` | Built-in function | Fold with an initial value | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `int.parse` | Built-in function | Text to integer | #DCDCAA yellow / #61AFEF blue |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `join` | Built-in function | Join into text | #DCDCAA yellow / #61AFEF blue |
| `jsonDecode` | Built-in function | Parse JSON | #DCDCAA yellow / #61AFEF blue |
| `jsonEncode` | Built-in function | Build JSON | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `length` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Transform an iterable | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Write to stdout | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `reduce` | Built-in function | Fold an iterable | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `sort` | Built-in function | Sort a list | #DCDCAA yellow / #61AFEF blue |
| `split` | Built-in function | Split text | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `toString` | Built-in function | Value to text | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `where` | Built-in function | Filter an iterable | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.dart` |
| Source encoding | UTF-8 |
| Comment | `//`, `/* */`, `///` docs |
| Build | `dart run`, `dart compile exe`, Flutter |
| Entry point | `void main()` |

## Part 7 — What the machine actually runs

Dart compiles to native machine code ahead of time for release (AOT) and runs from a JIT during development with hot reload; on the web it compiles to JavaScript or WebAssembly. `int` is 64-bit two's complement and overflow wraps. `double` is IEEE-754. Strings are UTF-16 code units, so `length` is not the number of visible characters for Indic text — use `characters` for grapheme clusters.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `dart:core` | Object, String, List, Map, Set, int, double, DateTime |
| `dart:async` | Future, Stream, Timer, Completer |
| `dart:math` | sqrt, pow, sin, Random, max, min |
| `dart:convert` | json, utf8, base64, LineSplitter |
| `dart:io` | File, Directory, HttpClient, stdin, Platform |
| `dart:isolate` | Isolates for parallel work |
| `dart:typed_data` | Byte buffers and typed lists |
| `dart:collection` | Queue, LinkedList, SplayTreeMap, HashMap |
| `dart:ffi` | Call native C libraries |
| `dart:html` | Browser DOM, for web targets |
| `dart:js_interop` | Interoperate with JavaScript |
| `dart:mirrors` | Reflection, not on all platforms |
| `package:test` | Test framework |
| `package:meta` | Annotations such as @immutable |

## Reading tip

`?.`, `??` and `!` are the null-safety operators; `=>` marks arrow functions and map entries. Widget class names dominate Flutter code and colour as types.
