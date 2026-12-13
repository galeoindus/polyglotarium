# Eiffel — A to Z (complete reference)

**एक नज़र में (हिंदी):** Eiffel में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 27 |
| Operators and punctuation | 11 |
| Number / literal forms | 6 |
| Data types | 9 |
| Built-ins listed | 7 |
| Official reference | https://www.eiffel.org/doc |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |
| Modifier / annotation | #569CD6 blue / #E06C75 red |
| Literal / constant | #569CD6 blue / #D19A66 orange |

Eiffel introduced Design by Contract: `require` preconditions, `ensure` postconditions and class invariants, checked at run time.

---

## Part 1 — Keywords, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `class` | Keyword | Declare a class | #569CD6 blue / #C678DD purple |
| `create` | Keyword | Constructor declaration | #569CD6 blue / #C678DD purple |
| `Current` | Literal / constant | The current object | #569CD6 blue / #D19A66 orange |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `deferred` | Modifier / annotation | Abstract feature | #569CD6 blue / #E06C75 red |
| `do` | Control keyword | Start the implementation | #C586C0 mauve / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `effective` | Modifier / annotation | Implemented feature | #569CD6 blue / #E06C75 red |
| `else` | Control keyword | False branch | #C586C0 mauve / #C678DD purple |
| `elseif` | Control keyword | Chained condition | #C586C0 mauve / #C678DD purple |
| `end` | Control keyword | Close a construct | #C586C0 mauve / #C678DD purple |
| `ensure` | Keyword | Postcondition of a feature | #569CD6 blue / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `feature` | Keyword | Declare members of a class | #569CD6 blue / #C678DD purple |
| `from` | Control keyword | Start of a loop | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `inherit` | Keyword | Inherit from another class | #569CD6 blue / #C678DD purple |
| `inspect` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |
| `invariant` | Keyword | Class invariant | #569CD6 blue / #C678DD purple |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `local` | Keyword | Local variables | #569CD6 blue / #C678DD purple |
| `loop` | Control keyword | Loop body | #C586C0 mauve / #C678DD purple |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `once` | Modifier / annotation | Run at most once | #569CD6 blue / #E06C75 red |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `redefine` | Modifier / annotation | Override an inherited feature | #569CD6 blue / #E06C75 red |
| `rename` | Modifier / annotation | Rename an inherited feature | #569CD6 blue / #E06C75 red |
| `require` | Keyword | Precondition of a feature | #569CD6 blue / #C678DD purple |
| `Result` | Literal / constant | The return value of a function | #569CD6 blue / #D19A66 orange |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `then` | Control keyword | True branch | #C586C0 mauve / #C678DD purple |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `until` | Control keyword | Loop end condition | #C586C0 mauve / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `Void` | Literal / constant | No reference | #569CD6 blue / #D19A66 orange |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `when` | Control keyword | Inspect branch | #C586C0 mauve / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic | #D4D4D4 grey / #56B6C2 cyan |
| `//` | Operator | Integer division | #D4D4D4 grey / #56B6C2 cyan |
| `\\` | Operator | Remainder | #D4D4D4 grey / #56B6C2 cyan |
| `^` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `=` | Operator | Equality | #D4D4D4 grey / #56B6C2 cyan |
| `/=` | Operator | Inequality | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Logical, word forms | #D4D4D4 grey / #56B6C2 cyan |
| `and then / or else` | Operator | Short-circuit logical | #D4D4D4 grey / #56B6C2 cyan |
| `:=` | Operator | Assignment | #D4D4D4 grey / #56B6C2 cyan |
| `=>` | Operator | Agent, a closure | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | INTEGER | #569CD6 blue / #D19A66 orange |
| `0.18` | REAL, floating point | #569CD6 blue / #D19A66 orange |
| `1.0E-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `"text"` | STRING | #569CD6 blue / #D19A66 orange |
| `'A'` | CHARACTER | #569CD6 blue / #D19A66 orange |
| `True/False` | BOOLEAN | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `INTEGER` | Whole numbers, 32 or 64-bit | #4EC9B0 teal / #E5C07B yellow |
| `NATURAL` | Non-negative integers | #4EC9B0 teal / #E5C07B yellow |
| `REAL / DOUBLE` | Floating point | #4EC9B0 teal / #E5C07B yellow |
| `BOOLEAN` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `CHARACTER` | One character | #4EC9B0 teal / #E5C07B yellow |
| `STRING` | Growable text | #4EC9B0 teal / #E5C07B yellow |
| `ARRAY` | Indexed collection | #4EC9B0 teal / #E5C07B yellow |
| `LINKED_LIST` | Linked sequence | #4EC9B0 teal / #E5C07B yellow |
| `HASH_TABLE` | Key-value map | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `clone` | Built-in function | Copy an object | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `deep_clone` | Built-in function | Copy an object and its contents | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `io.put_string` | Built-in function | Write a string | #DCDCAA yellow / #61AFEF blue |
| `io.read_line` | Built-in function | Read a line of input | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `out` | Built-in function | Text representation of an object | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `print` | Built-in function | Write to standard output | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `to_integer` | Built-in function | Text to integer | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.e` |
| Encoding | UTF-8 in EiffelStudio |
| Comment | `--` |
| Tooling | EiffelStudio, ec |
| Contracts | Checked at run time in debug, removed in final builds |

## Part 7 — What the machine actually runs

EiffelStudio compiles to C and then to machine code, or runs on a bytecode VM. Contracts compile into the program as assertions: a violated `require` raises an exception with the exact clause named. `REAL` is IEEE-754, so money should be `DECIMAL` or integer cents — the same discipline as everywhere else.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `KERNEL` | ANY, BOOLEAN, INTEGER, REAL, DOUBLE, CHARACTER, STRING |
| `STRUCTURES` | ARRAY, HASH_TABLE, LINKED_LIST, ARRAYED_LIST, STACK, QUEUE |
| `ITERATION` | ITERABLE, ITERATION_CURSOR, ITERABLE_ONCE |
| `IO` | FILE, PLAIN_TEXT_FILE, STD_FILES, FORMAT_INTEGER |
| `TIME` | DATE, TIME, DATE_TIME, DURATION |
| `MATH` | DOUBLE_MATH, INTEGER_MATH |
| `EXCEPTIONS` | EXCEPTIONS, PRECONDITION, POSTCONDITION |
| `MEMORY` | MEMORY, DISPOSABLE, COLLECTION |
| `EVENTS` | ACTION_SEQUENCE, EVENT_LIST |
| `UNICODE` | UTF_CONVERTER, UNICODE_CHARACTERS |
| `PROCESS` | PROCESS, EXECUTION_ENVIRONMENT |
| `NETWORK` | NETWORK_STREAM_SOCKET, HTTP_CLIENT_SESSION |
