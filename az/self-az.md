# Self — A to Z (complete reference)

**एक नज़र में (हिंदी):** Self में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 17 |
| Operators and punctuation | 9 |
| Number / literal forms | 6 |
| Data types | 6 |
| Built-ins listed | 7 |
| Official reference | https://selflanguage.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Built-in function | #DCDCAA yellow / #61AFEF blue |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Self removed classes entirely: objects are cloned and extended, and everything is a message send.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `at:` | Built-in function | Index into a collection | #DCDCAA yellow / #61AFEF blue |
| `at:Put:` | Built-in function | Store into a collection | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `clone` | Built-in function | Copy an object | #DCDCAA yellow / #61AFEF blue |
| `copy` | Built-in function | Shallow copy | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do:` | Built-in function | Apply a block to each element | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ifFalse:` | Built-in function | Run a block if false | #DCDCAA yellow / #61AFEF blue |
| `ifTrue:` | Built-in function | Run a block if true | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `method` | Keyword | Define a method in a slot | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `new` | Built-in function | Clone a prototype | #DCDCAA yellow / #61AFEF blue |
| `nil` | Literal / constant | The empty object | #569CD6 blue / #D19A66 orange |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `parent` | Keyword | The object this one inherits from | #569CD6 blue / #C678DD purple |
| `printLine` | Built-in function | Print a value and a newline | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `self` | Keyword | The current object | #569CD6 blue / #C678DD purple |
| `slot` | Keyword | A named property of an object | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `whileTrue:` | Built-in function | Loop while true | #DCDCAA yellow / #61AFEF blue |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic, message sends | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Identity | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `& \|` | Operator | Logical messages | #D4D4D4 grey / #56B6C2 cyan |
| `\| x \|` | Operator | Local slot declaration | #D4D4D4 grey / #56B6C2 cyan |
| `:` | Operator | Slot assignment | #D4D4D4 grey / #56B6C2 cyan |
| `<-` | Operator | Assignment in older versions | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | Statement separator | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, tagged small integer | #569CD6 blue / #D19A66 orange |
| `3.14` | Float, double | #569CD6 blue / #D19A66 orange |
| `0.18` | Float | #569CD6 blue / #D19A66 orange |
| `'text'` | String | #569CD6 blue / #D19A66 orange |
| `( )` | Block, a closure | #569CD6 blue / #D19A66 orange |
| `\| \|` | Empty object literal | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `smallInteger` | Tagged integer | #4EC9B0 teal / #E5C07B yellow |
| `float` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `block` | Closure | #4EC9B0 teal / #E5C07B yellow |
| `vector` | Indexed collection | #4EC9B0 teal / #E5C07B yellow |
| `morph` | Graphical object | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `clone` | Built-in function | Copy an object | #DCDCAA yellow / #61AFEF blue |
| `copy` | Built-in function | Shallow copy | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do:` | Built-in function | Apply a block to each element | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ifTrue:` | Built-in function | Run a block if true | #DCDCAA yellow / #61AFEF blue |
| `isNil` | Built-in function | Is the object nil | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `printLine` | Built-in function | Print a value and a newline | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `whileTrue:` | Built-in function | Loop while true | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.self` |
| Encoding | ASCII |
| Comment | `"text"` in some positions |
| Runtime | Self VM, preserved but not developed |
| Model | Prototype-based, everything is an object |

## Part 7 — What the machine actually runs

The Self VM was a landmark in virtual machine design: it inlined message sends into direct calls and deoptimised when the receiver changed, which is the technique every modern JavaScript engine uses today. Numbers are tagged so small integers need no allocation. The language is history, but the machinery runs in your browser.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Object` | Root object with clone, copy, isNil |
| `Traits` | clonable, identity, comparable, ordered |
| `Collections` | vector, list, set, dictionary |
| `Block` | Closures with value, whileTrue, loop |
| `Number` | Arithmetic on integers and floats |
| `String` | Text manipulation |
| `Morph` | Morphic UI: graphical objects and layout |
| `Outliner` | Object browser for the live system |
| `Transporter` | Module loading and saving |
| `Lobby` | Global namespace |
