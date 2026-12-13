# Go — A to Z (complete reference)

**एक नज़र में (हिंदी):** Go में कोड लिखने के लिए जो कुछ भी चाहिए — A से Z तक हर keyword, operator, संख्या का format, data type, built-in और comment — सब एक जगह, रंग के साथ।

| | |
|---|---|
| Words in the A–Z list | 41 |
| Operators and punctuation | 12 |
| Number / literal forms | 14 |
| Data types | 14 |
| Built-ins listed | 48 |
| Official reference | https://go.dev/ref/spec#Keywords |

## Colour key

Colours are theme choices, not language rules. Pairs below are VS Code Dark+ / One Dark.

| Category | Colour |
|---|---|
| Control keyword | #C586C0 mauve / #C678DD purple |
| Type / class | #4EC9B0 teal / #E5C07B yellow |
| Keyword | #569CD6 blue / #C678DD purple |
| Literal / constant | #569CD6 blue / #D19A66 orange |
| Built-in function | #DCDCAA yellow / #61AFEF blue |

Go has exactly **25 keywords** — one of the smallest sets of any mainstream language. Everything else, including `len` and `append`, is a built-in function or an identifier.

---

## Part 1 — Keywords, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `append` | Built-in function | Add to a slice | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `break` | Control keyword | Exit loop or switch | #C586C0 mauve / #C678DD purple |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `cap` | Built-in function | Capacity of a slice or channel | #DCDCAA yellow / #61AFEF blue |
| `case` | Control keyword | Switch or select branch | #C586C0 mauve / #C678DD purple |
| `chan` | Type / class | Channel type for communication | #4EC9B0 teal / #E5C07B yellow |
| `close` | Built-in function | Close a channel | #DCDCAA yellow / #61AFEF blue |
| `const` | Keyword | Declare constants | #569CD6 blue / #C678DD purple |
| `continue` | Control keyword | Next iteration | #C586C0 mauve / #C678DD purple |
| `copy` | Built-in function | Copy between slices | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `default` | Control keyword | Fallback branch | #C586C0 mauve / #C678DD purple |
| `defer` | Control keyword | Run at function exit | #C586C0 mauve / #C678DD purple |
| `delete` | Built-in function | Remove a map key | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `else` | Control keyword | Alternative branch | #C586C0 mauve / #C678DD purple |
| `error` | Type / class | Built-in error interface | #4EC9B0 teal / #E5C07B yellow |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `fallthrough` | Control keyword | Run the next switch case | #C586C0 mauve / #C678DD purple |
| `false` | Literal / constant | Boolean false | #569CD6 blue / #D19A66 orange |
| `for` | Control keyword | The only loop | #C586C0 mauve / #C678DD purple |
| `func` | Keyword | Declare a function | #569CD6 blue / #C678DD purple |

### G

| Word | Category | What it does | Colour |
|---|---|---|---|
| `go` | Control keyword | Start a goroutine | #C586C0 mauve / #C678DD purple |
| `goto` | Control keyword | Jump to a label | #C586C0 mauve / #C678DD purple |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `if` | Control keyword | Conditional | #C586C0 mauve / #C678DD purple |
| `import` | Keyword | Load packages | #569CD6 blue / #C678DD purple |
| `interface` | Type / class | Method set contract | #4EC9B0 teal / #E5C07B yellow |
| `iota` | Literal / constant | Incrementing constant counter | #569CD6 blue / #D19A66 orange |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `len` | Built-in function | Length of a string, slice or map | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `make` | Built-in function | Create slices, maps and channels | #DCDCAA yellow / #61AFEF blue |
| `map` | Type / class | Hash table type | #4EC9B0 teal / #E5C07B yellow |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `new` | Built-in function | Allocate a zeroed value | #DCDCAA yellow / #61AFEF blue |
| `nil` | Literal / constant | Zero value for pointers and interfaces | #569CD6 blue / #D19A66 orange |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `package` | Keyword | Declare the package | #569CD6 blue / #C678DD purple |
| `panic` | Built-in function | Abort with a value | #DCDCAA yellow / #61AFEF blue |
| `print` | Built-in function | Debug print, no formatting | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `range` | Control keyword | Iterate a collection | #C586C0 mauve / #C678DD purple |
| `recover` | Built-in function | Regain control after panic | #DCDCAA yellow / #61AFEF blue |
| `return` | Control keyword | Leave function | #C586C0 mauve / #C678DD purple |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `select` | Control keyword | Wait on several channels | #C586C0 mauve / #C678DD purple |
| `struct` | Type / class | Aggregate of fields | #4EC9B0 teal / #E5C07B yellow |
| `switch` | Control keyword | Multi-way branch | #C586C0 mauve / #C678DD purple |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `true` | Literal / constant | Boolean true | #569CD6 blue / #D19A66 orange |
| `type` | Keyword | Declare a type | #569CD6 blue / #C678DD purple |

### V

| Word | Category | What it does | Colour |
|---|---|---|---|
| `var` | Keyword | Declare variables | #569CD6 blue / #C678DD purple |

## Part 2 — Operators and punctuation

| Token | Category | What it does | Colour |
|---|---|---|---|
| `+ - * / %` | Operator | Arithmetic; integer division truncates | #D4D4D4 grey / #56B6C2 cyan |
| `== !=` | Operator | Equality; structs compare field by field | #D4D4D4 grey / #56B6C2 cyan |
| `< <= > >=` | Operator | Comparison | #D4D4D4 grey / #56B6C2 cyan |
| `&& \|\| !` | Operator | Logical | #D4D4D4 grey / #56B6C2 cyan |
| `& \| ^ &^` | Operator | Bitwise, `&^` is AND NOT | #D4D4D4 grey / #56B6C2 cyan |
| `<< >>` | Operator | Shifts | #D4D4D4 grey / #56B6C2 cyan |
| `&` | Operator | Address-of | #D4D4D4 grey / #56B6C2 cyan |
| `*` | Operator | Dereference | #D4D4D4 grey / #56B6C2 cyan |
| `<-` | Operator | Send or receive on a channel | #D4D4D4 grey / #56B6C2 cyan |
| `:= ` | Operator | Short variable declaration | #D4D4D4 grey / #56B6C2 cyan |
| `.` | Operator | Field or method access | #D4D4D4 grey / #56B6C2 cyan |
| `...` | Operator | Variadic parameter | #D4D4D4 grey / #56B6C2 cyan |

## Part 3 — Numbers, literals and escape sequences

| Form | What it means | Colour |
|---|---|---|
| `42` | int, 64-bit on modern machines | #569CD6 blue / #D19A66 orange |
| `0b1010` | Binary literal | #569CD6 blue / #D19A66 orange |
| `0o755` | Octal literal | #569CD6 blue / #D19A66 orange |
| `0xFF` | Hexadecimal | #569CD6 blue / #D19A66 orange |
| `1_000_000` | Digit separator | #569CD6 blue / #D19A66 orange |
| `3.14` | float64 | #569CD6 blue / #D19A66 orange |
| `1e-9` | Scientific | #569CD6 blue / #D19A66 orange |
| `1+2i` | complex128 | #569CD6 blue / #D19A66 orange |
| `'A'` | rune, a Unicode code point | #569CD6 blue / #D19A66 orange |
| `"text"` | String, UTF-8, immutable | #569CD6 blue / #D19A66 orange |
| ``raw`` | Raw string, no escapes | #569CD6 blue / #D19A66 orange |
| `\n \t \\ \u00e9` | Escapes in interpreted strings | #569CD6 blue / #D19A66 orange |
| `true/false` | Booleans | #569CD6 blue / #D19A66 orange |
| `nil` | Zero value for pointers, maps, slices | #569CD6 blue / #D19A66 orange |

## Part 4 — Data types

| Type | What it holds | Colour |
|---|---|---|
| `bool` | true or false | #4EC9B0 teal / #E5C07B yellow |
| `int / int64 / int32` | Signed integers | #4EC9B0 teal / #E5C07B yellow |
| `uint / uint64` | Unsigned integers | #4EC9B0 teal / #E5C07B yellow |
| `float32 / float64` | IEEE-754 floats | #4EC9B0 teal / #E5C07B yellow |
| `complex64 / complex128` | Complex numbers | #4EC9B0 teal / #E5C07B yellow |
| `string` | Immutable UTF-8 text | #4EC9B0 teal / #E5C07B yellow |
| `byte` | Alias for uint8 | #4EC9B0 teal / #E5C07B yellow |
| `rune` | Alias for int32, a code point | #4EC9B0 teal / #E5C07B yellow |
| `error` | Interface for failure | #4EC9B0 teal / #E5C07B yellow |
| `slice` | Growable view over an array | #4EC9B0 teal / #E5C07B yellow |
| `map` | Hash table | #4EC9B0 teal / #E5C07B yellow |
| `struct` | Aggregate type | #4EC9B0 teal / #E5C07B yellow |
| `chan` | Channel for communication | #4EC9B0 teal / #E5C07B yellow |
| `interface` | Method set | #4EC9B0 teal / #E5C07B yellow |

## Part 5 — Built-ins you will use daily, A to Z

### A

| Word | Category | What it does | Colour |
|---|---|---|---|
| `append` | Built-in function | Add to a slice | #DCDCAA yellow / #61AFEF blue |

### B

| Word | Category | What it does | Colour |
|---|---|---|---|
| `bufio` | Built-in function | Buffered input and output | #DCDCAA yellow / #61AFEF blue |
| `bytes` | Built-in function | Byte slice operations | #DCDCAA yellow / #61AFEF blue |

### C

| Word | Category | What it does | Colour |
|---|---|---|---|
| `cap` | Built-in function | Capacity of a slice or channel | #DCDCAA yellow / #61AFEF blue |
| `close` | Built-in function | Close a channel | #DCDCAA yellow / #61AFEF blue |
| `cmp` | Built-in function | Generic comparison | #DCDCAA yellow / #61AFEF blue |
| `context` | Built-in function | Cancellation and deadlines | #DCDCAA yellow / #61AFEF blue |
| `copy` | Built-in function | Copy between slices | #DCDCAA yellow / #61AFEF blue |

### D

| Word | Category | What it does | Colour |
|---|---|---|---|
| `database/sql` | Built-in function | Database access | #DCDCAA yellow / #61AFEF blue |
| `delete` | Built-in function | Remove a map key | #DCDCAA yellow / #61AFEF blue |

### E

| Word | Category | What it does | Colour |
|---|---|---|---|
| `embed` | Built-in function | Embed files into the binary | #DCDCAA yellow / #61AFEF blue |
| `encoding/json` | Built-in function | JSON encode and decode | #DCDCAA yellow / #61AFEF blue |
| `errors` | Built-in function | Create and wrap errors | #DCDCAA yellow / #61AFEF blue |
| `errors.New` | Built-in function | Create an error | #DCDCAA yellow / #61AFEF blue |

### F

| Word | Category | What it does | Colour |
|---|---|---|---|
| `flag` | Built-in function | Command-line flags | #DCDCAA yellow / #61AFEF blue |
| `fmt` | Built-in function | Formatted input and output | #DCDCAA yellow / #61AFEF blue |
| `fmt.Println` | Built-in function | Formatted output with a newline | #DCDCAA yellow / #61AFEF blue |
| `fmt.Sprintf` | Built-in function | Format into a string | #DCDCAA yellow / #61AFEF blue |

### I

| Word | Category | What it does | Colour |
|---|---|---|---|
| `io` | Built-in function | Basic input and output interfaces | #DCDCAA yellow / #61AFEF blue |
| `io/fs` | Built-in function | Filesystem interfaces | #DCDCAA yellow / #61AFEF blue |

### L

| Word | Category | What it does | Colour |
|---|---|---|---|
| `len` | Built-in function | Length | #DCDCAA yellow / #61AFEF blue |
| `log/slog` | Built-in function | Structured logging | #DCDCAA yellow / #61AFEF blue |

### M

| Word | Category | What it does | Colour |
|---|---|---|---|
| `make` | Built-in function | Create slices, maps, channels | #DCDCAA yellow / #61AFEF blue |
| `maps` | Built-in function | Generic map helpers | #DCDCAA yellow / #61AFEF blue |
| `math` | Built-in function | Floating-point maths | #DCDCAA yellow / #61AFEF blue |

### N

| Word | Category | What it does | Colour |
|---|---|---|---|
| `net/http` | Built-in function | HTTP client and server | #DCDCAA yellow / #61AFEF blue |
| `net/url` | Built-in function | URL parsing | #DCDCAA yellow / #61AFEF blue |
| `new` | Built-in function | Allocate a zeroed value | #DCDCAA yellow / #61AFEF blue |

### O

| Word | Category | What it does | Colour |
|---|---|---|---|
| `os` | Built-in function | Operating system interface | #DCDCAA yellow / #61AFEF blue |

### P

| Word | Category | What it does | Colour |
|---|---|---|---|
| `panic` | Built-in function | Abort with a value | #DCDCAA yellow / #61AFEF blue |
| `path/filepath` | Built-in function | Filesystem paths | #DCDCAA yellow / #61AFEF blue |
| `print` | Built-in function | Debug output | #DCDCAA yellow / #61AFEF blue |

### R

| Word | Category | What it does | Colour |
|---|---|---|---|
| `recover` | Built-in function | Regain control after panic | #DCDCAA yellow / #61AFEF blue |
| `reflect` | Built-in function | Runtime type inspection | #DCDCAA yellow / #61AFEF blue |
| `regexp` | Built-in function | Regular expressions | #DCDCAA yellow / #61AFEF blue |
| `runtime` | Built-in function | Runtime control and metrics | #DCDCAA yellow / #61AFEF blue |

### S

| Word | Category | What it does | Colour |
|---|---|---|---|
| `slices` | Built-in function | Generic slice helpers | #DCDCAA yellow / #61AFEF blue |
| `sort` | Built-in function | Sort slices | #DCDCAA yellow / #61AFEF blue |
| `strconv` | Built-in function | Convert between text and numbers | #DCDCAA yellow / #61AFEF blue |
| `strconv.Atoi` | Built-in function | Text to int | #DCDCAA yellow / #61AFEF blue |
| `strings` | Built-in function | Text manipulation | #DCDCAA yellow / #61AFEF blue |
| `strings.Split` | Built-in function | Split text | #DCDCAA yellow / #61AFEF blue |
| `sync` | Built-in function | Mutexes and wait groups | #DCDCAA yellow / #61AFEF blue |
| `sync.WaitGroup` | Built-in function | Wait for goroutines | #DCDCAA yellow / #61AFEF blue |

### T

| Word | Category | What it does | Colour |
|---|---|---|---|
| `testing` | Built-in function | Unit tests and benchmarks | #DCDCAA yellow / #61AFEF blue |
| `time` | Built-in function | Time and duration | #DCDCAA yellow / #61AFEF blue |
| `time.Now` | Built-in function | Current time | #DCDCAA yellow / #61AFEF blue |

### U

| Word | Category | What it does | Colour |
|---|---|---|---|
| `unsafe` | Built-in function | Bypass the type system | #DCDCAA yellow / #61AFEF blue |


## Part 6 — Source, comments and encoding

| Fact | Detail |
|---|---|
| File extension | `.go`; tests in `_test.go` |
| Source encoding | UTF-8, required |
| Comment | `//`, `/* */`; `//go:` directives |
| Formatting | `gofmt` is not optional in practice |
| Entry point | `func main()` in `package main` |
| Build | `go build` produces one static binary |

## Part 7 — What the machine actually runs

`go build` compiles everything, including the runtime and garbage collector, into **one static binary** with no external dependencies. Integers are two's complement; `int` is 64-bit on modern platforms. Overflow wraps silently, so use explicit `int64` maths for money in paise. Strings are immutable byte slices; `len()` counts bytes, not characters — use `utf8.RuneCountInString` for Indic text.

## Part 8 — Standard library

The modules, packages or headers that ship with the language, and what each one gives you. Third-party packages are out of scope.

| Module / package / header | What it gives you |
|---|---|
| `fmt` | Printf, Sprintf, Errorf, Scan |
| `os` | Files, environment, processes, exit |
| `io` | Reader, Writer, Copy, EOF |
| `io/fs` | Filesystem interfaces, WalkDir |
| `strings` | Split, Join, Replace, TrimSpace, Contains |
| `strconv` | Atoi, Itoa, ParseFloat, FormatFloat |
| `bytes` | Buffer and byte slice operations |
| `bufio` | Buffered reader and writer, Scanner |
| `errors` | New, Is, As, wrapping with %w |
| `time` | Now, Duration, Timer, Ticker, formatting |
| `context` | Cancellation, deadlines, values |
| `sync` | Mutex, RWMutex, WaitGroup, Once |
| `sync/atomic` | Atomic counters and pointers |
| `sort` | Sort, SortFunc, Search |
| `slices` | Generic sort, contains, index, clone |
| `maps` | Generic clone, keys, values |
| `cmp` | Compare and Less for ordered types |
| `math` | Float functions, MaxInt, constants |
| `net/http` | Server, Client, handlers, headers |
| `net/url` | URL parsing and query values |
| `encoding/json` | Marshal and Unmarshal |
| `encoding/csv` | Read and write CSV |
| `database/sql` | Connection pool and queries |
| `log/slog` | Structured logging |
| `regexp` | Regular expressions |
| `reflect` | Runtime type inspection |
| `testing` | Tests, benchmarks, fuzzing |
| `flag` | Command-line flags |
| `path/filepath` | Path manipulation and walking |
| `os/exec` | Run external commands |
| `crypto/sha256` | Hashing and HMAC |
| `encoding/base64` | Base64 encoding |
| `hash` | Hash interfaces |
| `text/template` | Text templating |
| `html/template` | Context-aware HTML templating |
| `runtime` | GOMAXPROCS, GC, metrics |
| `embed` | Embed files into the binary |

## Reading tip

`:=` is the short declaration operator and the token to look for when tracing a variable's creation. Unexported names are lowercase; that is a naming rule, not syntax.
