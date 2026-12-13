# Ada — A to Z (complete reference)

**एक नज़र में (हिंदी):** Ada में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 30 |
| Operators and punctuation | 12 |
| Number / literal forms | 8 |
| Data types | 9 |
| Built-ins listed | 7 |
| Official reference | https://www.adaic.org/resources/add_content/standards/22rm/html/RM-TOC.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Preprocessor / macro | #C586C0 mauve / #C678DD purple |

Ada is case-insensitive and deliberately explicit. Types carry ranges, so the compiler and runtime catch out-of-range values.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `access` | Type / class | Pointer type | #4EC9B0 teal / #E5C07B yellow |
| `array` | Type / class | Indexed collection | #4EC9B0 teal / #E5C07B yellow |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `begin` | Control keyword | Start the executable part | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `constant` | Keyword | Immutable object | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `declare` | Keyword | Start a declarative block | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `elsif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close a construct | #C586C0 mauve / #C678DD purple |
| `exception` | Keyword | Declare an exception | #569CD6 blue / #C678DD purple |
| `exit` | Control keyword | Leave a loop | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `for` | Control keyword | Counted loop | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Define a subprogram that returns a value | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `is` | Keyword | Start a body | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `loop` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `package` | Keyword | Group declarations | #569CD6 blue / #C678DD purple |
| `pragma` | Preprocessor / macro | Compiler directive | #C586C0 mauve / #C678DD purple |
| `procedure` | Keyword | Define a subprogram that returns nothing | #569CD6 blue / #C678DD purple |
| `protected` | Keyword | Synchronised shared data | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `raise` | Control keyword | Raise an exception | #C586C0 mauve / #C678DD purple |
| `range` | Keyword | Value range constraint | #569CD6 blue / #C678DD purple |
| `record` | Type / class | Aggregate of named fields | #4EC9B0 teal / #E5C07B yellow |
| `return` | Control keyword | Leave a subprogram | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `subtype` | Keyword | Constrain an existing type | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `task` | Keyword | Concurrent activity | #569CD6 blue / #C678DD purple |
| `then` | Control keyword | Start the true branch | #C586C0 mauve / #C678DD purple |
| `type` | Keyword | Define a type | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `use` | Keyword | Import operators and names | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |
| `with` | Keyword | Make a package visible | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `/=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Ordering | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical, word forms | #D4D4D4 grey / #56B6C2 cyan |
| `mod rem` | Operator | Remainder, two variants | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | Array or string concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `:=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Named parameter association | #D4D4D4 grey / #56B6C2 cyan |
| `..` | Operator | Range in a subtype | #D4D4D4 grey / #56B6C2 cyan |
| `'` | Operator | Attribute, as in T'Size | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer | #569CD6 blue / #D19A66 orange |
| `0.18` | Universal real, exact decimal | #569CD6 blue / #D19A66 orange |
| `16#FF#` | Hexadecimal with base prefix | #569CD6 blue / #D19A66 orange |
| `2#1010#` | Binary with base prefix | #569CD6 blue / #D19A66 orange |
| `1.0E-9` | Floating point | #569CD6 blue / #D19A66 orange |
| `'A'` | Character literal | #569CD6 blue / #D19A66 orange |
| `"text"` | String literal | #569CD6 blue / #D19A66 orange |
| `True/False` | Boolean literals | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Integer` | Whole numbers | #4EC9B0 teal / #E5C07B yellow |
| `Natural` | Non-negative integers | #4EC9B0 teal / #E5C07B yellow |
| `Float` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `Fixed` | Exact fixed point, use for money | #4EC9B0 teal / #E5C07B yellow |
| `Boolean` | True or False | #4EC9B0 teal / #E5C07B yellow |
| `Character` | One character | #4EC9B0 teal / #E5C07B yellow |
| `String` | Fixed-length text | #4EC9B0 teal / #E5C07B yellow |
| `Duration` | Time interval | #4EC9B0 teal / #E5C07B yellow |
| `Decimal` | Exact decimal, Ada 2022 | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Ada.Calendar.Clock` | Built-in function | Current date and time | #DCDCAA yellow / #61AFEF blue |
| `Ada.Text_IO.Open` | Built-in function | Open a file | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Get_Line` | Built-in function | Read a line of input | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Integer'Image` | Built-in function | Convert an integer to text | #DCDCAA yellow / #61AFEF blue |
| `Integer'Value` | Built-in function | Convert text to an integer | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Put_Line` | Built-in function | Write a line of text | #DCDCAA yellow / #61AFEF blue |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Unchecked_Deallocation` | Built-in function | Free allocated memory | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.adb` body, `.ads` spec, `.gpr` project |
| Encoding | ASCII historically, UTF-8 in practice |
| Comment | `--` |
| Entry point | A main procedure |
| Tooling | GNAT, GPRbuild, SPARK, Alire |

## Part 7 — What the machine actually runs

GNAT compiles Ada to machine code through GCC. Range checks are compiled in by default: assigning 300 to a variable of type `Natural range 1 .. 100` raises `Constraint_Error` instead of corrupting memory, and `pragma Suppress` removes the check when you have proven it is unnecessary. `Fixed` and `Decimal` are exact types, which is why avionics and banking code trusts them.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Ada.Text_IO` | Console and file text input and output |
| `Ada.Integer_Text_IO` | Integer input and output |
| `Ada.Float_Text_IO` | Floating-point input and output |
| `Ada.Strings` | Fixed, bounded and unbounded strings |
| `Ada.Strings.Unbounded` | Growable strings |
| `Ada.Containers.Vectors` | Growable arrays |
| `Ada.Containers.Doubly_Linked_Lists` | Linked lists |
| `Ada.Containers.Hashed_Maps` | Hash maps |
| `Ada.Containers.Ordered_Sets` | Sorted sets |
| `Ada.Calendar` | Dates and times |
| `Ada.Real_Time` | Monotonic clocks for real-time work |
| `Ada.Numerics` | Elementary maths functions |
| `Ada.Numerics.Float_Random` | Pseudo-random numbers |
| `Ada.Directories` | Directory and file queries |
| `Ada.Streams` | Binary serialisation |
| `Ada.Task_Identification` | Task identity and control |
| `Ada.Synchronous_Task_Control` | Simple task synchronisation |
| `Ada.Exceptions` | Exception information |
| `Ada.Command_Line` | Arguments and exit status |
| `Ada.Decimal` | Exact decimal arithmetic |
