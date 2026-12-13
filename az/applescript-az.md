# AppleScript — A to Z (complete reference)

**एक नज़र में (हिंदी):** AppleScript में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 9 |
| Number / literal forms | 7 |
| Data types | 9 |
| Built-ins listed | 8 |
| Official reference | https://developer.apple.com/library/archive/documentation/AppleScript/Conceptual/AppleScriptLangGuide/ |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |

AppleScript reads like English but is strict about phrasing. Apple is de-emphasising it in favour of Shortcuts and JavaScript for Automation.

---

## Part 1 — Keywords, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `considering` | Control keyword | Ignore or respect attributes | #C586C0 mauve / #C678DD purple |
| `copy` | Keyword | Copy a value | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close a tell or repeat block | #C586C0 mauve / #C678DD purple |
| `exit` | Control keyword | Leave the loop | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `global` | Keyword | Script-wide variable | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `ignoring` | Control keyword | Ignore attributes like case | #C586C0 mauve / #C678DD purple |
| `it` | Keyword | The current target | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `me` | Keyword | The script itself | #569CD6 blue / #C678DD purple |
| `missing value` | Literal / constant | No value | #569CD6 blue / #D19A66 orange |
| `my` | Keyword | Refer to the script's own object | #569CD6 blue / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `on error` | Control keyword | Handle an error | #C586C0 mauve / #C678DD purple |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `property` | Keyword | Persistent script property | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `repeat` | Control keyword | Loop | #C586C0 mauve / #C678DD purple |
| `return` | Control keyword | Return a value | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set` | Keyword | Assign a value | #569CD6 blue / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `tell` | Keyword | Direct commands at an application or object | #569CD6 blue / #C678DD purple |
| `then` | Control keyword | Start the true branch | #C586C0 mauve / #C678DD purple |
| `times` | Control keyword | Repeat count | #C586C0 mauve / #C678DD purple |
| `to` | Keyword | Target of a set or tell | #569CD6 blue / #C678DD purple |
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Protected block | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `until` | Control keyword | Loop until true | #C586C0 mauve / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Conditional loop | #C586C0 mauve / #C678DD purple |
| `with timeout` | Control keyword | Extend the command timeout | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `is` | Operator | Equality, word form | #D4D4D4 grey / #56B6C2 cyan |
| `\u2260 / is not` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< > \u2264 \u2265` | Operator | Ordering | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical, word forms | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | String concatenation | #D4D4D4 grey / #56B6C2 cyan |
| `as` | Operator | Coerce to a type | #D4D4D4 grey / #56B6C2 cyan |
| `of` | Operator | Property of an object | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer | #569CD6 blue / #D19A66 orange |
| `0.18` | Real, IEEE-754 double | #569CD6 blue / #D19A66 orange |
| `1.0E-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `"text"` | String, double quotes | #569CD6 blue / #D19A66 orange |
| `{"a", "b"}` | List | #569CD6 blue / #D19A66 orange |
| `{key:value}` | Record | #569CD6 blue / #D19A66 orange |
| `missing value` | No value | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `integer` | Whole numbers | #4EC9B0 teal / #E5C07B yellow |
| `real` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `string` | Text | #4EC9B0 teal / #E5C07B yellow |
| `boolean` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `list` | Ordered collection | #4EC9B0 teal / #E5C07B yellow |
| `record` | Named properties | #4EC9B0 teal / #E5C07B yellow |
| `alias` | Reference to a file | #4EC9B0 teal / #E5C07B yellow |
| `date` | Date and time | #4EC9B0 teal / #E5C07B yellow |
| `missing value` | No value | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `beep` | Built-in function | Play the system alert | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `choose file` | Built-in function | Prompt for a file | #DCDCAA yellow / #61AFEF blue |
| `current date` | Built-in function | Current date and time | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `display dialog` | Built-in function | Show a dialog box | #DCDCAA yellow / #61AFEF blue |
| `display notification` | Built-in function | Show a notification | #DCDCAA yellow / #61AFEF blue |
| `do shell script` | Built-in function | Run a shell command | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `round` | Built-in function | Round a number | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `text item delimiters` | Built-in function | Join or split text | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.scpt`, `.applescript` |
| Encoding | UTF-8 in modern files, MacRoman historically |
| Comment | `--` line, `(* *)` block |
| Runtime | osascript, Script Editor, Automator |

## Part 7 — What the machine actually runs

AppleScript compiles to a small bytecode that Script Editor can save, and executes by sending Apple events to applications. Numbers are IEEE-754 doubles or integers depending on the operation, which is why currency arithmetic in AppleScript can drift — a real problem in old invoicing scripts.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `Standard Additions` | display dialog, beep, do shell script, file read and write |
| `Finder` | File and folder operations |
| `System Events` | UI scripting, keystrokes, process control |
| `Safari / Chrome` | Browser automation through Apple events |
| `Mail` | Compose and search mail |
| `Calendar / Reminders` | Events and tasks |
| `TextEdit` | Document editing |
| `Script Editor` | Script development and debugging |
| `Automator / Shortcuts` | Visual automation and quick actions |
| `Foundation` | Bridged Cocoa classes through AppleScript-ObjC |
