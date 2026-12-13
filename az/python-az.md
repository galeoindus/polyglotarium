# Python — A to Z (complete reference)

**एक नज़र में (हिंदी):** Python में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 39 |
| Operators and punctuation | 14 |
| Number / literal forms | 13 |
| Data types | 12 |
| Built-ins listed | 70 |
| Official reference | https://docs.python.org/3/reference/lexical_analysis.html#keywords |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Literal / constant | #569CD6 blue / #D19A66 orange |
| Operator | #D4D4D4 grey / #56B6C2 cyan |
| Keyword | #569CD6 blue / #C678DD purple |
| Control keyword | #C586C0 mauve / #C678DD purple |

Python 3.13 has **35 hard keywords** and **4 soft keywords** (`_`, `case`, `match`, `type`), 39 in total. Soft keywords are only special in their own syntax; elsewhere they are legal names.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `and` | Operator | Logical AND, short-circuiting | #D4D4D4 grey / #56B6C2 cyan |
| `as` | Keyword | Alias in import, with, except | #569CD6 blue / #C678DD purple |
| `assert` | Keyword | Raise AssertionError if condition false | #569CD6 blue / #C678DD purple |
| `async` | Keyword | Marks a coroutine or async block | #569CD6 blue / #C678DD purple |
| `await` | Control keyword | Suspend until awaitable completes | #C586C0 mauve / #C678DD purple |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Leave the nearest loop | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `case` | Keyword | Soft keyword: pattern branch of match | #569CD6 blue / #C678DD purple |
| `class` | Keyword | Define a class | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Skip to next loop iteration | #C586C0 mauve / #C678DD purple |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `def` | Keyword | Define a function or method | #569CD6 blue / #C678DD purple |
| `del` | Keyword | Delete a name, item or attribute | #569CD6 blue / #C678DD purple |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `elif` | Control keyword | Else-if branch | #C586C0 mauve / #C678DD purple |
| `else` | Control keyword | Fallback branch | #C586C0 mauve / #C678DD purple |
| `except` | Control keyword | Catch an exception | #C586C0 mauve / #C678DD purple |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `False` | Literal / constant | Boolean false value | #569CD6 blue / #D19A66 orange |
| `finally` | Control keyword | Runs whatever happened in try | #C586C0 mauve / #C678DD purple |
| `for` | Control keyword | Iterate over an iterable | #C586C0 mauve / #C678DD purple |
| `from` | Keyword | Import specific names from a module | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `global` | Keyword | Assign to a module-level name | #569CD6 blue / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional branch | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load a module | #569CD6 blue / #C678DD purple |
| `in` | Operator | Membership test, also part of for | #D4D4D4 grey / #56B6C2 cyan |
| `is` | Operator | Identity test, not equality | #D4D4D4 grey / #56B6C2 cyan |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `lambda` | Keyword | Anonymous single-expression function | #569CD6 blue / #C678DD purple |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `match` | Keyword | Soft keyword: structural pattern matching | #569CD6 blue / #C678DD purple |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `None` | Literal / constant | The single null object | #569CD6 blue / #D19A66 orange |
| `nonlocal` | Keyword | Assign to an enclosing function's name | #569CD6 blue / #C678DD purple |
| `not` | Operator | Logical negation | #D4D4D4 grey / #56B6C2 cyan |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `or` | Operator | Logical OR, short-circuiting | #D4D4D4 grey / #56B6C2 cyan |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `pass` | Keyword | Do nothing, keep the block valid | #569CD6 blue / #C678DD purple |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `raise` | Control keyword | Raise an exception | #C586C0 mauve / #C678DD purple |
| `return` | Control keyword | Leave a function with a value | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `True` | Literal / constant | Boolean true value | #569CD6 blue / #D19A66 orange |
| `try` | Control keyword | Start a protected block | #C586C0 mauve / #C678DD purple |
| `type` | Keyword | Soft keyword: type alias statement | #569CD6 blue / #C678DD purple |

### W

| Word | Category | What it does | Colour |
|---|---|---|---|
| `while` | Control keyword | Loop while condition holds | #C586C0 mauve / #C678DD purple |
| `with` | Keyword | Context manager, closes resources | #569CD6 blue / #C678DD purple |

### Y

| Word | Category | What it does | Colour |
|---|---|---|---|
| `yield` | Control keyword | Produce a value from a generator | #C586C0 mauve / #C678DD purple |

### Symbols and non-letter tokens

| Token | Category | What it does | Colour |
|---|---|---|---|
| `_` | Keyword | Soft keyword: wildcard in match | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * /` | Operator | Arithmetic; `/` is true division | #D4D4D4 grey / #56B6C2 cyan |
| `//` | Operator | Floor division, drops the remainder | #D4D4D4 grey / #56B6C2 cyan |
| `%` | Operator | Remainder, also string formatting | #D4D4D4 grey / #56B6C2 cyan |
| `**` | Operator | Exponentiation | #D4D4D4 grey / #56B6C2 cyan |
| `==` | Operator | Equality of value | #D4D4D4 grey / #56B6C2 cyan |
| `is` | Operator | Identity, same object in memory | #D4D4D4 grey / #56B6C2 cyan |
| `and or not` | Operator | Boolean operators, short-circuit | #D4D4D4 grey / #56B6C2 cyan |
| `in` | Operator | Membership test | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ ~` | Operator | Bitwise AND, OR, XOR, NOT | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Bit shifts | #D4D4D4 grey / #56B6C2 cyan |
| `:=` | Operator | Walrus: assign inside an expression | #D4D4D4 grey / #56B6C2 cyan |
| `->` | Operator | Return annotation in a def | #D4D4D4 grey / #56B6C2 cyan |
| `@` | Operator | Decorator, or matrix multiply | #D4D4D4 grey / #56B6C2 cyan |
| `...` | Operator | Ellipsis, a real object | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | Integer, arbitrary precision — no overflow, ever | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary literal | #569CD6 blue / #D19A66 orange |
| `0o755` | Octal literal | #569CD6 blue / #D19A66 orange |
| `0xFF` | Hexadecimal literal | #569CD6 blue / #D19A66 orange |
| `1_000_000` | Underscores for readability | #569CD6 blue / #D19A66 orange |
| `3.14, 1e-9` | Float, IEEE-754 double | #569CD6 blue / #D19A66 orange |
| `3j` | Complex number | #569CD6 blue / #D19A66 orange |
| `True/False` | Booleans, subclasses of int | #569CD6 blue / #D19A66 orange |
| `None` | The single null object | #569CD6 blue / #D19A66 orange |
| `"a" 'b' """c"""` | Single, double and triple-quoted strings | #569CD6 blue / #D19A66 orange |
| `f"{x}"` | f-string with embedded expressions | #569CD6 blue / #D19A66 orange |
| `b"bytes"` | Byte string, not text | #569CD6 blue / #D19A66 orange |
| `\n \t \\ \u00e9` | Escapes; r"..." disables them | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `int` | Whole numbers of any size | #4EC9B0 teal / #E5C07B yellow |
| `float` | 64-bit double | #4EC9B0 teal / #E5C07B yellow |
| `complex` | Real and imaginary parts | #4EC9B0 teal / #E5C07B yellow |
| `bool` | True or False | #4EC9B0 teal / #E5C07B yellow |
| `str` | Unicode text, immutable | #4EC9B0 teal / #E5C07B yellow |
| `bytes` | Raw 8-bit data | #4EC9B0 teal / #E5C07B yellow |
| `list` | Ordered mutable sequence | #4EC9B0 teal / #E5C07B yellow |
| `tuple` | Ordered immutable sequence | #4EC9B0 teal / #E5C07B yellow |
| `dict` | Key-value map, insertion ordered | #4EC9B0 teal / #E5C07B yellow |
| `set` | Unique unordered values | #4EC9B0 teal / #E5C07B yellow |
| `frozenset` | Immutable set | #4EC9B0 teal / #E5C07B yellow |
| `NoneType` | Type of None | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `abs` | Built-in function | Absolute value | #DCDCAA yellow / #61AFEF blue |
| `aiter` | Built-in function | Async iterator of an async iterable | #DCDCAA yellow / #61AFEF blue |
| `all` | Built-in function | True if every item is truthy | #DCDCAA yellow / #61AFEF blue |
| `anext` | Built-in function | Next item from an async iterator | #DCDCAA yellow / #61AFEF blue |
| `any` | Built-in function | True if any item is truthy | #DCDCAA yellow / #61AFEF blue |
| `ascii` | Built-in function | Printable representation with escapes | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `bin` | Built-in function | Binary string of an integer | #DCDCAA yellow / #61AFEF blue |
| `bool` | Built-in function | Convert to boolean | #DCDCAA yellow / #61AFEF blue |
| `breakpoint` | Built-in function | Enter the debugger | #DCDCAA yellow / #61AFEF blue |
| `bytearray` | Built-in function | Mutable byte sequence | #DCDCAA yellow / #61AFEF blue |
| `bytes` | Built-in function | Immutable byte sequence | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `callable` | Built-in function | Is the object callable | #DCDCAA yellow / #61AFEF blue |
| `chr` | Built-in function | Character from a code point | #DCDCAA yellow / #61AFEF blue |
| `classmethod` | Built-in function | Method bound to the class | #DCDCAA yellow / #61AFEF blue |
| `compile` | Built-in function | Compile source into a code object | #DCDCAA yellow / #61AFEF blue |
| `complex` | Built-in function | Complex number | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `delattr` | Built-in function | Delete an attribute | #DCDCAA yellow / #61AFEF blue |
| `dict` | Built-in function | Build a dictionary | #DCDCAA yellow / #61AFEF blue |
| `dir` | Built-in function | List attributes of an object | #DCDCAA yellow / #61AFEF blue |
| `divmod` | Built-in function | Quotient and remainder together | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `enumerate` | Built-in function | Index and value pairs | #DCDCAA yellow / #61AFEF blue |
| `eval` | Built-in function | Evaluate an expression string | #DCDCAA yellow / #61AFEF blue |
| `exec` | Built-in function | Execute a statement string | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `filter` | Built-in function | Keep items matching a predicate | #DCDCAA yellow / #61AFEF blue |
| `float` | Built-in function | Convert to float | #DCDCAA yellow / #61AFEF blue |
| `format` | Built-in function | Format a value as text | #DCDCAA yellow / #61AFEF blue |
| `frozenset` | Built-in function | Immutable set | #DCDCAA yellow / #61AFEF blue |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `getattr` | Built-in function | Read an attribute by name | #DCDCAA yellow / #61AFEF blue |
| `globals` | Built-in function | Current global namespace | #DCDCAA yellow / #61AFEF blue |

### H

| Word | Category | What it does | Colour |
|---|---|---|---|
| `hasattr` | Built-in function | Check an attribute exists | #DCDCAA yellow / #61AFEF blue |
| `hash` | Built-in function | Hash value of an object | #DCDCAA yellow / #61AFEF blue |
| `help` | Built-in function | Show documentation | #DCDCAA yellow / #61AFEF blue |
| `hex` | Built-in function | Hexadecimal string of an integer | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `id` | Built-in function | Identity of an object | #DCDCAA yellow / #61AFEF blue |
| `__import__` | Built-in function | Import a module by name | #DCDCAA yellow / #61AFEF blue |
| `input` | Built-in function | Read a line from stdin | #DCDCAA yellow / #61AFEF blue |
| `int` | Built-in function | Convert to integer | #DCDCAA yellow / #61AFEF blue |
| `isinstance` | Built-in function | Type check including subclasses | #DCDCAA yellow / #61AFEF blue |
| `issubclass` | Built-in function | Is one class a subclass of another | #DCDCAA yellow / #61AFEF blue |
| `iter` | Built-in function | Iterator of an iterable | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `len` | Built-in function | Number of items | #DCDCAA yellow / #61AFEF blue |
| `list` | Built-in function | Build a list | #DCDCAA yellow / #61AFEF blue |
| `locals` | Built-in function | Current local namespace | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `map` | Built-in function | Apply a function to each item | #DCDCAA yellow / #61AFEF blue |
| `max` | Built-in function | Largest item | #DCDCAA yellow / #61AFEF blue |
| `memoryview` | Built-in function | Buffer view over binary data | #DCDCAA yellow / #61AFEF blue |
| `min` | Built-in function | Smallest item | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `next` | Built-in function | Next item from an iterator | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `object` | Built-in function | Base of every class | #DCDCAA yellow / #61AFEF blue |
| `oct` | Built-in function | Octal string of an integer | #DCDCAA yellow / #61AFEF blue |
| `open` | Built-in function | Open a file | #DCDCAA yellow / #61AFEF blue |
| `ord` | Built-in function | Unicode code point of a character | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `pow` | Built-in function | Power, with optional modulus | #DCDCAA yellow / #61AFEF blue |
| `print` | Built-in function | Write to stdout | #DCDCAA yellow / #61AFEF blue |
| `property` | Built-in function | Turn a method into an attribute | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `range` | Built-in function | Lazy integer sequence | #DCDCAA yellow / #61AFEF blue |
| `repr` | Built-in function | Developer-facing representation | #DCDCAA yellow / #61AFEF blue |
| `reversed` | Built-in function | Iterate backwards | #DCDCAA yellow / #61AFEF blue |
| `round` | Built-in function | Round a number | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `set` | Built-in function | Build a set | #DCDCAA yellow / #61AFEF blue |
| `setattr` | Built-in function | Set an attribute by name | #DCDCAA yellow / #61AFEF blue |
| `slice` | Built-in function | Slice object for indexing | #DCDCAA yellow / #61AFEF blue |
| `sorted` | Built-in function | Return a sorted list | #DCDCAA yellow / #61AFEF blue |
| `staticmethod` | Built-in function | Method that takes no self | #DCDCAA yellow / #61AFEF blue |
| `str` | Built-in function | Convert to text | #DCDCAA yellow / #61AFEF blue |
| `sum` | Built-in function | Total of items | #DCDCAA yellow / #61AFEF blue |
| `super` | Built-in function | Delegate to the parent class | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `type` | Built-in function | Type of an object | #DCDCAA yellow / #61AFEF blue |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `vars` | Built-in function | Attribute dictionary of an object | #DCDCAA yellow / #61AFEF blue |

### Z

| Word | Category | What it does | Colour |
|---|---|---|---|
| `zip` | Built-in function | Pair up iterables | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.py`, `.pyi` for stubs, `.ipynb` for notebooks |
| Source encoding | UTF-8 by default since Python 3; declared with `# -*- coding: utf-8 -*-` if needed |
| Comment | `#` to end of line; docstrings are strings, not comments |
| Indentation | Four spaces per level; tabs and spaces must not be mixed |
| Entry point | `if __name__ == "__main__":` |
| Package manager | pip, uv, Poetry, conda |
| Line continuation | Backslash, or an open bracket |

## Part 7 — What the machine actually runs

Source `.py` → compiled to **bytecode** (`.pyc`) → executed by the CPython virtual machine. Bytecode is a stack machine's instruction list: `LOAD_FAST`, `BINARY_OP`, `CALL`, `RETURN_VALUE`. Numbers are objects with a type tag; an `int` is stored as a sign plus an array of 30-bit digits, which is why Python integers never overflow and why they are slower than C `int`. Floats are C doubles, so `0.1 + 0.2 != 0.3` — the same IEEE-754 behaviour as every other mainstream language.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `os` | Files, environment, processes |
| `sys` | Interpreter state, argv, exit |
| `pathlib` | Object-oriented filesystem paths |
| `json` | Encode and decode JSON |
| `csv` | Read and write CSV files |
| `sqlite3` | Embedded SQL database |
| `datetime` | Dates, times, time zones, durations |
| `math` | Scalar maths functions and constants |
| `random` | Pseudo-random numbers and choices |
| `statistics` | Mean, median, variance |
| `decimal` | Exact decimal arithmetic, use for money |
| `fractions` | Exact rational numbers |
| `re` | Regular expressions |
| `collections` | Counter, defaultdict, deque, OrderedDict |
| `itertools` | Iterators for combinatorics and chaining |
| `functools` | lru_cache, partial, reduce, wraps |
| `typing` | Type hints: Optional, Protocol, Generic |
| `dataclasses` | Boilerplate-free data classes |
| `enum` | Named constant sets |
| `abc` | Abstract base classes |
| `contextlib` | Context managers and suppress |
| `copy` | Shallow and deep copy |
| `heapq` | Priority queue on a list |
| `bisect` | Binary search in a sorted list |
| `array` | Compact numeric arrays |
| `queue` | Thread-safe queues |
| `io` | Streams and in-memory buffers |
| `struct` | Pack and unpack binary data |
| `logging` | Structured application logging |
| `unittest` | Built-in test framework |
| `argparse` | Command-line argument parsing |
| `subprocess` | Run external programs |
| `threading` | Threads and locks |
| `multiprocessing` | Process-based parallelism |
| `asyncio` | Async I/O and event loop |
| `concurrent.futures` | Thread and process pools |
| `socket` | Raw network sockets |
| `ssl` | TLS wrappers for sockets |
| `http.client` | Low-level HTTP client |
| `urllib` | URL handling and requests |
| `hashlib` | SHA, MD5 and other digests |
| `hmac` | Keyed message authentication |
| `secrets` | Cryptographically strong random values |
| `base64` | Base64 encoding |
| `gzip` | Gzip compression |
| `zipfile` | Read and write zip archives |
| `tarfile` | Read and write tar archives |
| `tempfile` | Temporary files and directories |
| `shutil` | High-level file operations |
| `glob` | Filename pattern matching |
| `time` | Clock, sleep, timestamps |
| `uuid` | Universally unique identifiers |
| `pickle` | Serialise Python objects |
| `configparser` | INI-style configuration files |
| `email` | Build and parse email messages |
| `smtplib` | Send mail over SMTP |
| `importlib` | Dynamic import and reload |
| `traceback` | Formatted stack traces |
| `warnings` | Issue and filter warnings |
| `platform` | Operating system and interpreter facts |
| `xml.etree.ElementTree` | XML parsing and building |
| `html` | Escape and unescape HTML |
| `unicodedata` | Unicode character properties |
| `venv` | Virtual environments |

## Reading tip

Built-ins such as `print`, `len`, `range`, `dict` are functions, not keywords — they colour as function calls. Decorators (`@property`) get their own token. Comments (`#`), strings (including f-strings) and numbers each have a distinct colour.
