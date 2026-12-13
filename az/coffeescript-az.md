# CoffeeScript — A to Z (complete reference)

**एक नज़र में (हिंदी):** CoffeeScript में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 28 |
| Operators and punctuation | 9 |
| Number / literal forms | 7 |
| Data types | 8 |
| Built-ins listed | 6 |
| Official reference | https://coffeescript.org/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Control keyword | #C586C0 mauve / #C678DD purple |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Keyword | #569CD6 blue / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

CoffeeScript compiles to JavaScript. It popularised features ES6 later adopted; today it is mostly legacy.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `and` | Operator | Compiles to && | #D4D4D4 grey / #56B6C2 cyan |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit the loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `extends` | Keyword | Inherit a class | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `for` | Control keyword | Loop or comprehension | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `in` | Operator | Iterate an array | #D4D4D4 grey / #56B6C2 cyan |
| `is` | Operator | Compiles to === | #D4D4D4 grey / #56B6C2 cyan |
| `isnt` | Operator | Compiles to !== | #D4D4D4 grey / #56B6C2 cyan |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `loop` | Control keyword | Infinite loop | #C586C0 mauve / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `new` | Operator | Create an instance | #D4D4D4 grey / #56B6C2 cyan |
| `not` | Operator | Compiles to ! | #D4D4D4 grey / #56B6C2 cyan |
| `null` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `of` | Operator | Iterate object keys | #D4D4D4 grey / #56B6C2 cyan |
| `or` | Operator | Compiles to \|\| | #D4D4D4 grey / #56B6C2 cyan |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `return` | Control keyword | Leave the function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `super` | Keyword | Parent class access | #569CD6 blue / #C678DD purple |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | Inline branch separator | #C586C0 mauve / #C678DD purple |
| `this` | Keyword | Current instance | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `undefined` | Literal / constant | Never assigned | #569CD6 blue / #D19A66 orange |
| `unless` | Control keyword | Negated conditional | #C586C0 mauve / #C678DD purple |
| `until` | Control keyword | Loop until true | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Switch branch | #C586C0 mauve / #C678DD purple |
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yes / no` | Literal / constant | Compile to true and false | #569CD6 blue / #D19A66 orange |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Function arrow | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Bound function arrow | #D4D4D4 grey / #56B6C2 cyan |
| `?` | Operator | Existence check | #D4D4D4 grey / #56B6C2 cyan |
| `?.` | Operator | Safe access | #D4D4D4 grey / #56B6C2 cyan |
| `@name` | Operator | Shorthand for this.name | #D4D4D4 grey / #56B6C2 cyan |
| `...` | Operator | Splat, rest arguments | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Number, a JavaScript double | #569CD6 blue / #D19A66 orange |
| `0x1F` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `3.14` | Floating point | #569CD6 blue / #D19A66 orange |
| `0.18` | Floating point | #569CD6 blue / #D19A66 orange |
| `"text"` | Interpolated double-quoted string | #569CD6 blue / #D19A66 orange |
| `'text'` | Literal single-quoted string | #569CD6 blue / #D19A66 orange |
| `"#{x}"` | String interpolation | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Number` | IEEE-754 double | #4EC9B0 teal / #E5C07B yellow |
| `String` | Text | #4EC9B0 teal / #E5C07B yellow |
| `Boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Ordered list | #4EC9B0 teal / #E5C07B yellow |
| `Object` | Property bag | #4EC9B0 teal / #E5C07B yellow |
| `Function` | Callable, with arrow syntax | #4EC9B0 teal / #E5C07B yellow |
| `RegExp` | Regular expression | #4EC9B0 teal / #E5C07B yellow |
| `null / undefined` | Absence | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `console.log` | Built-in function | Print a value | #DCDCAA yellow / #61AFEF blue |

### J

| Word | Category | What it does | Colour |
|---|---|---|---|
| `JSON.stringify` | Built-in function | Value to JSON text | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Math.round` | Built-in function | Round a number | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `parseFloat` | Built-in function | Text to number | #DCDCAA yellow / #61AFEF blue |
| `parseInt` | Built-in function | Text to integer | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `setTimeout` | Built-in function | Run a function later | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.coffee` |
| Encoding | UTF-8 |
| Comment | `#`, `### ###` blocks |
| Compiles to | JavaScript |
| Build | coffee compiler, older gulp and grunt chains |

## Part 7 — What the machine actually runs

CoffeeScript compiles to JavaScript, so the machine sees whatever V8 produces: bytecode then JIT machine code. Numbers are IEEE-754 doubles, and `is` becomes `===` — the compiler was designed to remove the loose-equality footgun rather than reproduce it.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Literals` | Numbers, strings, heredocs, regex |
| `Comprehensions` | for ... in, for ... of with filters |
| `Destructuring` | Array and object destructuring |
| `Classes` | class, extends, super |
| `Splats` | ... for rest and spread |
| `Existential operator` | ? and ?. for nil checks |
| `Chained comparisons` | a < b < c |
| `String interpolation` | "#{expression}" |
