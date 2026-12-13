# Pascal / Delphi — A to Z (complete reference)

**एक नज़र में (हिंदी):** Pascal / Delphi में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 31 |
| Operators and punctuation | 12 |
| Number / literal forms | 8 |
| Data types | 12 |
| Built-ins listed | 9 |
| Official reference | https://www.freepascal.org/docs.html |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Pascal is a small, structured teaching language; Delphi extended it into a fast native Windows application builder.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `array` | Type / class | Indexed collection | #4EC9B0 teal / #E5C07B yellow |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `begin` | Control keyword | Start the executable part | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `class` | Type / class | Reference type in Object Pascal | #4EC9B0 teal / #E5C07B yellow |
| `const` | Keyword | Declare constants | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `do` | Control keyword | Start the loop body | #C586C0 mauve / #C678DD purple |
| `downto` | Control keyword | Descending loop bound | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close a block | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | Counted loop | #C586C0 mauve / #C678DD purple |
| `function` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `implementation` | Keyword | Private part of a unit | #569CD6 blue / #C678DD purple |
| `interface` | Keyword | Public part of a unit | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `nil` | Literal / constant | No reference | #569CD6 blue / #D19A66 orange |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `of` | Control keyword | Case branches | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `procedure` | Keyword | Declare a procedure | #569CD6 blue / #C678DD purple |
| `program` | Keyword | Start the main program | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `record` | Type / class | Aggregate of fields | #4EC9B0 teal / #E5C07B yellow |
| `repeat` | Control keyword | Repeat-until loop | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set of` | Type / class | Bit set | #4EC9B0 teal / #E5C07B yellow |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `to` | Control keyword | Loop bound | #C586C0 mauve / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `type` | Keyword | Declare a type | #569CD6 blue / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unit` | Keyword | Declare a module | #569CD6 blue / #C678DD purple |
| `until` | Control keyword | Loop end condition | #C586C0 mauve / #C678DD purple |
| `uses` | Keyword | Import units | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Declare variables | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic; `/` always returns a real | #D4D4D4 grey / #56B6C2 cyan |
| `div mod` | Operator | Integer division and remainder | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not xor` | Operator | Logical, word forms | #D4D4D4 grey / #56B6C2 cyan |
| `& \| !` | Operator | Bitwise on integers | #D4D4D4 grey / #56B6C2 cyan |
| `shl shr` | Operator | Bit shifts | #D4D4D4 grey / #56B6C2 cyan |
| `:=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Operator | Address-of | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Pointer dereference | #D4D4D4 grey / #56B6C2 cyan |
| `in` | Operator | Set membership | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, 16 or 32-bit | #569CD6 blue / #D19A66 orange |
| `42.0` | Real, 32-bit float | #569CD6 blue / #D19A66 orange |
| `0.18` | Real | #569CD6 blue / #D19A66 orange |
| `$1F` | Hexadecimal with a dollar prefix | #569CD6 blue / #D19A66 orange |
| `%1010` | Binary with a percent prefix | #569CD6 blue / #D19A66 orange |
| `'A'` | Char | #569CD6 blue / #D19A66 orange |
| `'text'` | String, single quotes | #569CD6 blue / #D19A66 orange |
| `1.0E-9` | Scientific | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Integer` | 16 or 32-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `Int64` | 64-bit signed integer | #4EC9B0 teal / #E5C07B yellow |
| `Byte / Word` | 8 and 16-bit unsigned integers | #4EC9B0 teal / #E5C07B yellow |
| `Real / Double` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `Currency` | Exact fixed-point, use for money | #4EC9B0 teal / #E5C07B yellow |
| `Boolean` | True or False | #4EC9B0 teal / #E5C07B yellow |
| `Char` | One character | #4EC9B0 teal / #E5C07B yellow |
| `String / AnsiString` | Text | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Indexed collection | #4EC9B0 teal / #E5C07B yellow |
| `Record` | Named fields | #4EC9B0 teal / #E5C07B yellow |
| `Set` | Bit set | #4EC9B0 teal / #E5C07B yellow |
| `Pointer` | Reference to memory | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Copy` | Built-in function | Part of a string | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Format` | Built-in function | Formatted string | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `IntToStr` | Built-in function | Integer to text | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Length` | Built-in function | Length of a string or array | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Pos` | Built-in function | Position of a substring | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ReadLn` | Built-in function | Read a line of input | #DCDCAA yellow / #61AFEF blue |
| `Round` | Built-in function | Round to the nearest integer | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `StrToInt` | Built-in function | Text to integer | #DCDCAA yellow / #61AFEF blue |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `WriteLn` | Built-in function | Write a line | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.pas`, `.dpr` program, `.lpr` Lazarus program |
| Encoding | UTF-8 in modern compilers |
| Comment | `//`, `{ }`, `(* *)` |
| Build | Delphi, Free Pascal, Lazarus |
| Entry point | `begin ... end.` of the program |

## Part 7 — What the machine actually runs

Free Pascal and Delphi compile to native machine code, so a Pascal program runs at C-like speed. `Integer` is 16-bit in classic Pascal and 32-bit in Delphi and Free Pascal, which is a real portability trap. `Real` is a 32-bit float in classic Pascal; use `Currency` or `Decimal` in Delphi for money, or integer paise.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `System` | Core types, Write/WriteLn, ReadLn, Format, Length |
| `SysUtils` | File and string helpers, exceptions, Format |
| `Classes` | TObject, TList, TStream, TStrings |
| `Generics.Collections` | TList<T>, TDictionary<K,V>, TQueue<T> |
| `Math` | Power, Sqrt, Round, Int, Frac, trigonometric functions |
| `DateUtils` | Date arithmetic: IncDay, DaysBetween |
| `StrUtils` | AnsiLeftStr, PosEx, ReplaceStr |
| `FileUtil` | Copy, move and search files |
| `Contnrs` | Stacks, queues, object lists |
| `IniFiles / Registry` | Configuration and registry access |
| `Graphics` | Canvas, bitmap and drawing (VCL) |
| `Forms / Controls` | Visual components (VCL or LCL) |
| `DB / SQLDB` | Database access layers |
| `Rtti` | Runtime type information |
| `SyncObjs` | Critical sections, mutexes, events |
