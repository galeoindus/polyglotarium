# VBScript — A to Z (complete reference)

**एक नज़र में (हिंदी):** VBScript में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 11 |
| Number / literal forms | 6 |
| Data types | 8 |
| Built-ins listed | 8 |
| Official reference | https://learn.microsoft.com/en-us/previous-versions/t0aew7h6(v=vs.85) |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

VBScript is Microsoft's lightweight scripting language for Windows. It survives as VBA inside Office and as legacy `.vbs` admin scripts.

---

## Part 1 — Keywords, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Case` | Control keyword | Select branch | #C586C0 mauve / #C678DD purple |
| `Const` | Keyword | Declare a constant | #569CD6 blue / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Dim` | Keyword | Declare a variable | #569CD6 blue / #C678DD purple |
| `Do` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `ElseIf` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `Empty` | Literal / constant | Uninitialised variant | #569CD6 blue / #D19A66 orange |
| `End` | Control keyword | Close a block or end the script | #C586C0 mauve / #C678DD purple |
| `Exit` | Control keyword | Leave a loop or procedure | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `False` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `For` | Control keyword | Counted loop | #C586C0 mauve / #C678DD purple |
| `Function` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `If` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Loop` | Control keyword | Close a do loop | #C586C0 mauve / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Next` | Control keyword | Close a for loop | #C586C0 mauve / #C678DD purple |
| `Nothing` | Literal / constant | No object | #569CD6 blue / #D19A66 orange |
| `Null` | Literal / constant | No valid data | #569CD6 blue / #D19A66 orange |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `ReDim` | Keyword | Resize an array | #569CD6 blue / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Select Case` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `Set` | Keyword | Assign an object reference | #569CD6 blue / #C678DD purple |
| `Step` | Control keyword | Loop increment | #C586C0 mauve / #C678DD purple |
| `Sub` | Keyword | Declare a subroutine | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |
| `To` | Control keyword | Loop bound | #C586C0 mauve / #C678DD purple |
| `True` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Until` | Control keyword | Loop until true | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `While` | Control keyword | Loop condition | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `\` | Operator | Integer division | #D4D4D4 grey / #56B6C2 cyan |
| `Mod` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Assignment or equality | #D4D4D4 grey / #56B6C2 cyan |
| `<>` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `And Or Not Xor` | Operator | Logical, word forms | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | String concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `Is` | Operator | Object identity comparison | #D4D4D4 grey / #56B6C2 cyan |
| `+ (string)` | Operator | Concatenation, ambiguous with numbers | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, 16-bit in classic VBScript | #569CD6 blue / #D19A66 orange |
| `2147483647` | Largest 32-bit value, promotes to Long | #569CD6 blue / #D19A66 orange |
| `0.18` | Double, IEEE-754 | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `"text"` | String, double quotes | #569CD6 blue / #D19A66 orange |
| `True/False` | Boolean | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `Variant` | The only type: number, string, date, object or empty | #4EC9B0 teal / #E5C07B yellow |
| `Integer / Long` | 16 and 32-bit integers | #4EC9B0 teal / #E5C07B yellow |
| `Double / Currency` | Floating point and exact currency | #4EC9B0 teal / #E5C07B yellow |
| `String` | Text | #4EC9B0 teal / #E5C07B yellow |
| `Boolean` | True or False | #4EC9B0 teal / #E5C07B yellow |
| `Date` | Date and time | #4EC9B0 teal / #E5C07B yellow |
| `Object` | COM object reference | #4EC9B0 teal / #E5C07B yellow |
| `Array` | Fixed or dynamic collection | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `CInt / CStr` | Built-in function | Convert between types | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `InputBox` | Built-in function | Prompt for text | #DCDCAA yellow / #61AFEF blue |
| `InStr` | Built-in function | Position of a substring | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Len` | Built-in function | Length of a string | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Mid` | Built-in function | Part of a string | #DCDCAA yellow / #61AFEF blue |
| `MsgBox` | Built-in function | Show a message box | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Replace` | Built-in function | Replace text | #DCDCAA yellow / #61AFEF blue |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `UBound` | Built-in function | Largest index of an array | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.vbs`, `.vba` in Office, `.wsf` |
| Encoding | ANSI by default; UTF-8 with care |
| Comment | `'` or `REM` |
| Runtime | Windows Script Host, Office VBA |
| Status | Deprecated by Microsoft |

## Part 7 — What the machine actually runs

VBScript is interpreted by the Windows Script Host, and every variable is a VARIANT — a tagged union that can hold a number, string, date or object. That is why `"1" + 1` gives 2 while `"1" & 1` gives "11", and why money arithmetic in VBScript is unreliable beyond two decimals.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `VBScript functions` | MsgBox, InputBox, Len, Mid, Left, Right, InStr, Replace |
| `Conversion` | CInt, CLng, CDbl, CStr, CDate, CBool |
| `Math` | Abs, Int, Fix, Round, Rnd, Sqr, Sgn |
| `Date and time` | Now, Date, Time, DateAdd, DateDiff, FormatDateTime |
| `String` | Trim, LTrim, RTrim, Split, Join, StrReverse |
| `Array` | Array, UBound, LBound, Filter |
| `File system object` | CreateObject("Scripting.FileSystemObject") |
| `Dictionary` | Scripting.Dictionary with keys and items |
| `Error handling` | On Error Resume Next, Err object |
| `Regular expressions` | VBScript.RegExp object |
