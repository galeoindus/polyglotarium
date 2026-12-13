# Smalltalk — A to Z (complete reference)

**एक नज़र में (हिंदी):** Smalltalk में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 21 |
| Operators and punctuation | 13 |
| Number / literal forms | 8 |
| Data types | 10 |
| Built-ins listed | 8 |
| Official reference | https://pharo.org/documentation |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Keyword | #569CD6 blue / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Variable / register | #9CDCFE light blue / #E06C75 red |

In Smalltalk everything is an object and computation is messages sent to objects. The system is a live image you modify while it runs.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `at:put:` | Built-in function | Store into an indexed collection | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Class` | Type / class | An object that describes instances | #4EC9B0 teal / #E5C07B yellow |
| `collect:` | Built-in function | Transform a collection | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `displayNl` | Built-in function | Print with a newline | #DCDCAA yellow / #61AFEF blue |
| `do:` | Built-in function | Iterate a collection | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ifFalse:` | Built-in function | Run a block if false | #DCDCAA yellow / #61AFEF blue |
| `ifTrue:` | Built-in function | Run a block if the receiver is true | #DCDCAA yellow / #61AFEF blue |
| `inject:into:` | Built-in function | Fold a collection | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `new` | Built-in function | Create an instance | #DCDCAA yellow / #61AFEF blue |
| `nil` | Literal / constant | The undefined object | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Object` | Type / class | Root of the class hierarchy | #4EC9B0 teal / #E5C07B yellow |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `printString` | Built-in function | Text representation | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `select:` | Built-in function | Filter a collection | #DCDCAA yellow / #61AFEF blue |
| `self` | Keyword | The receiver of the current message | #569CD6 blue / #C678DD purple |
| `subclass` | Keyword | Create a subclass | #569CD6 blue / #C678DD purple |
| `super` | Keyword | Send to the parent implementation | #569CD6 blue / #C678DD purple |
| `superclass` | Keyword | The class this one inherits from | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Transcript` | Variable / register | The standard output stream | #9CDCFE light blue / #E06C75 red |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `whileTrue:` | Built-in function | Loop while true | #DCDCAA yellow / #61AFEF blue |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic messages, no precedence beyond left to right | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Identity | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `~=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `& \|` | Operator | Boolean messages | #D4D4D4 grey / #56B6C2 cyan |
| `:=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Return from a method | #D4D4D4 grey / #56B6C2 cyan |
| `\| x \|` | Operator | Declare temporaries | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | Statement separator | #D4D4D4 grey / #56B6C2 cyan |
| `'` | Operator | String delimiter | #D4D4D4 grey / #56B6C2 cyan |
| `#` | Operator | Symbol literal | #D4D4D4 grey / #56B6C2 cyan |
| `$` | Operator | Character literal | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | SmallInteger, tagged | #569CD6 blue / #D19A66 orange |
| `42 factorial` | LargeInteger, arbitrary precision | #569CD6 blue / #D19A66 orange |
| `3.14` | Float, double | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `1/3` | Fraction, exact | #569CD6 blue / #D19A66 orange |
| `$A` | Character | #569CD6 blue / #D19A66 orange |
| `'text'` | String | #569CD6 blue / #D19A66 orange |
| `#symbol` | Symbol | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Integer` | SmallInteger and LargeInteger, arbitrary precision | #4EC9B0 teal / #E5C07B yellow |
| `Fraction` | Exact rational | #4EC9B0 teal / #E5C07B yellow |
| `Float` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `ScaledDecimal` | Exact decimal | #4EC9B0 teal / #E5C07B yellow |
| `Character / String` | Text | #4EC9B0 teal / #E5C07B yellow |
| `Symbol` | Interned name | #4EC9B0 teal / #E5C07B yellow |
| `Array / OrderedCollection` | Fixed and growable sequences | #4EC9B0 teal / #E5C07B yellow |
| `Dictionary / Set` | Keyed and unique collections | #4EC9B0 teal / #E5C07B yellow |
| `BlockClosure` | Closure | #4EC9B0 teal / #E5C07B yellow |
| `Boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `collect:` | Built-in function | Transform a collection | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do:` | Built-in function | Iterate a collection | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `inject:into:` | Built-in function | Fold a collection | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `printNl` | Built-in function | Print with a newline | #DCDCAA yellow / #61AFEF blue |
| `printString` | Built-in function | Text representation | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `select:` | Built-in function | Filter a collection | #DCDCAA yellow / #61AFEF blue |
| `size` | Built-in function | Number of elements | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Transcript show:` | Built-in function | Print to the transcript | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.st`, `.cs` changeset, `.image` snapshot |
| Encoding | UTF-8 in Pharo |
| Comment | `"text"` |
| Tooling | Pharo, Squeak, VisualWorks |
| Model | Live image, browser and debugger in one |

## Part 7 — What the machine actually runs

Smalltalk compiles each method to bytecode and runs it on a virtual machine, with a JIT for hot methods; the whole program state lives in a saved image. Integers are tagged and promote to arbitrary precision on overflow, so they never wrap. Money arithmetic can use `Fraction` or `ScaledDecimal`, both exact — a real advantage over float-based languages.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Object` | Root of the class hierarchy |
| `Magnitude` | Numbers, characters, dates with comparison |
| `Collection` | Array, OrderedCollection, Set, Dictionary, Bag |
| `Stream` | Read and write streams over collections |
| `BlockClosure` | Blocks with value, whileTrue, collect |
| `Number` | Integer, Fraction, Float, ScaledDecimal |
| `String / Symbol` | Text and interned names |
| `Date / Time` | Date, Time, DateAndTime, Duration |
| `File` | File and directory streams |
| `Transcript` | Standard output stream |
| `Morphic` | Direct-manipulation UI framework in Pharo |
| `Seaside` | Web framework, from Pharo contribs |
| `Announcements` | Event notification framework |
| `Task / Semaphore` | Processes and synchronisation |
