# Error Message Decoder

How to read any error fast, then a lookup table of the messages that account for most debugging time. When the message is not here, the reading method still is.

## Part 1 — How to read an error

```
1  Read the LAST line of the message:    the symptom
2  Read the FIRST "caused by":           the cause (chains go cause → symptom)
3  Find the FIRST frame in YOUR code:    the frame above it is the culprit library
4  Note the exact values:                line number, type names, sizes, codes
5  Reproduce the smallest version:       one call, the same input
6  Copy the message verbatim into the search — but check the answer against the
   installed version, because the top result is often for an older release
```

Frames below the first one in your code are usually framework internals — read them only when the first frame's inputs look correct.

For compiler errors: the first error is the real one; the rest are cascade. For linker errors: the first undefined symbol. For template errors (C++/Rust): the *instantiation* line names the real types.

## Part 2 — The lookup table

### Python

| Message | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'x'` | not installed, or installed in a different interpreter/venv | `python -c "import sys;print(sys.executable)"`; install with *that* pip |
| `ImportError: cannot import name 'x' from 'y'` | wrong version of `y`, or a circular import | check the installed version's exports; move the import inside the function |
| `AttributeError: 'NoneType' object has no attribute 'x'` | a function returned `None` | find the source, handle absence at the boundary |
| `TypeError: 'NoneType' object is not subscriptable` | same, on `x[0]` | same |
| `KeyError: 'k'` | missing key | `.get(k, default)`, or fix the producer |
| `IndexError: list index out of range` | empty list or off-by-one | guard, or fix the range |
| `ValueError: invalid literal for int() with base 10: ''` | parsing empty/non-numeric text | validate, `int(x or 0)` only if 0 is meaningful |
| `UnicodeDecodeError: 'utf-8' codec can't decode byte 0x..` | not UTF-8 (often Latin-1 or UTF-16) | `encoding="latin-1"` to inspect, then fix the producer |
| `RuntimeError: dictionary changed size during iteration` | mutation while iterating | iterate over `list(d)` |
| `RecursionError: maximum recursion depth exceeded` | unbounded recursion | convert to a loop, or bound the depth |
| `sqlite3.OperationalError: database is locked` | concurrent writer, or a connection not closed | WAL mode, short transactions, close cursors |
| `asyncio: Task was destroyed but it is pending` | a task not awaited | keep a reference, await or cancel on shutdown |
| `pydantic ValidationError` | input does not match the model | read the `loc` and `type` fields; fix the payload |
| `pip: Killed` | OOM during install (small containers) | install with `--no-cache-dir`, one package at a time |

### Rust

| Message | Cause | Fix |
|---|---|---|
| `cannot borrow x as mutable more than once` | two live mutable borrows | narrow the scopes; split the struct |
| `value borrowed here after move` | use after move | clone deliberately, or restructure to borrow |
| `the trait bound X: Y is not satisfied` | missing impl or wrong generic | read the note; add the bound or the derive |
| `lifetime may not live long enough` | a reference outlives its owner | own the data (`String` instead of `&str`) or add the bound |
| `thread 'main' panicked at 'called Option::unwrap() on a None value'` | `unwrap` on absence | `?`, `unwrap_or`, or an explicit error |
| `error: linker 'cc' not found` | no C toolchain | install build-essential |
| `failed to select a version for the requirement` | version conflict | `cargo tree -d`, then pin |
| `E0463: can't find crate for 'std'` | toolchain target missing | `rustup target add <target>` |
| `borrowed data escapes outside of closure` | closure captures a reference and outlives it | move owned data in (`move`) |
| `future cannot be sent between threads safely` | `Rc`/non-`Send` held across `.await` | use `Arc`, or drop it before the await |

### JavaScript / TypeScript

| Message | Cause | Fix |
|---|---|---|
| `TypeError: Cannot read properties of undefined (reading 'x')` | a missing field or a wrong shape | optional chaining plus a real check; validate at the boundary |
| `x is not a function` | wrong import (default vs named), or a stale build | check the export shape and the build output |
| `Maximum call stack size exceeded` | infinite recursion, or a circular JSON | fix the recursion; use a cycle-aware stringify |
| `Unexpected token '<'` in a script | the server returned HTML (404 page) instead of JS | fix the path; check the base URL |
| `CORS policy: No 'Access-Control-Allow-Origin'` | the browser blocked a cross-origin call | server-side CORS header, or a proxy |
| `Hydration failed` (React/Next) | server and client rendered differently | no `Date.now()`/`Math.random()`/`window` in render |
| `ERR_OSSL_EVP_UNSUPPORTED` (webpack) | Node 17+ OpenSSL 3 vs old webpack | upgrade webpack, or `--openssl-legacy-provider` as a stopgap |
| `EADDRINUSE` | port taken | kill the process or use another port |
| `ENOENT: no such file or directory, open '...'` | relative path resolved from the wrong cwd | use `path.join(__dirname, ...)` or an absolute path |
| `TS2345: Argument of type X is not assignable to Y` | real type mismatch | read both sides; do not `as any` |
| `TS2307: Cannot find module` | missing `@types`, or a path alias not configured | install types, or fix `tsconfig.paths` |
| `UnhandledPromiseRejection` | a rejected promise with no catch | `await` it, or add a handler that logs |
| `heap out of memory` | a large build or an unbounded structure | `--max-old-space-size`, or fix the algorithm |

### Java / Kotlin

| Message | Cause | Fix |
|---|---|---|
| `NullPointerException` (no message) | a null deref; the stack is at the use, not the cause | enable `-XX:+ShowCodeDetailsInExceptionMessages` (Java 14+) to get the variable name |
| `ClassNotFoundException` / `NoClassDefFoundError` | missing jar at runtime, or two versions | check the runtime classpath, `mvn dependency:tree` |
| `NoSuchMethodError` | compiled against a different version of a library | align versions; look for duplicate jars |
| `ConcurrentModificationException` | mutation during iteration | iterate a copy, or use the iterator's `remove` |
| `java.lang.OutOfMemoryError: Java heap space` | heap too small, or a leak | heap dump, MAT dominator tree; raise `-Xmx` only after finding the cause |
| `Metaspace` OOM | classloader leak (redeploys) | fix the leak, or restart |
| `UnsupportedClassVersionError` | compiled for a newer JDK | run on the matching JDK, or set `--release` |
| `error: package x does not exist` | missing dependency, or wrong module path | add to the build file; check the module layout |
| Kotlin: `Type mismatch: inferred type is X? but Y was expected` | nullable where non-null needed | handle the null explicitly |
| `gradle: Could not resolve all dependencies` | registry/auth/network | check the repository block, credentials, proxy |

### C / C++

| Message | Cause | Fix |
|---|---|---|
| `undefined reference to 'foo'` | declared but not linked / not defined / wrong mangling | add the source or the library; check `extern "C"` |
| `multiple definition of 'x'` | a definition in a header included twice | `inline`, or move to one translation unit |
| `segmentation fault (core dumped)` | invalid memory access | build with `-g -fsanitize=address`, run under gdb, get the backtrace |
| `free(): invalid pointer` / `double free` | corrupt heap | ASan; find the write past the end |
| `stack smashing detected` | buffer overflow on the stack | ASan, check all `strcpy`/`sprintf`/array writes |
| `warning: implicit declaration of function` | missing header (C89 assumed `int`) | include the header; `-Werror=implicit-function-declaration` |
| `error: 'x' was not declared in this scope` | missing include, typo, or namespace | check the include and the namespace |
| `terminate called after throwing an instance of ...` | an exception escaped a `noexcept` context | catch at the boundary, or fix the throw |
| `error: expected ';' before ...` | usually a real missing token one line above | look at the *previous* line |
| `collect2: error: ld returned 1 exit status` | link failed; the real error is above | read upward |
| `CMake Error: could not find ...` | dependency or toolchain missing | `-DCMAKE_PREFIX_PATH=`, install the dev package |

### C# / .NET

| Message | Cause | Fix |
|---|---|---|
| `NullReferenceException` | null deref; the stack is at the use | nullable reference types on (`<Nullable>enable</Nullable>`) |
| `InvalidOperationException: Collection was modified` | mutation during `foreach` | iterate a copy, or use a `for` with care |
| `System.InvalidCastException` | wrong cast | `as` + null check, or pattern matching |
| `Could not load file or assembly` | version/arch mismatch | `dotnet restore`, check the target framework |
| `NU1101: Unable to find package` | feed/auth/network | check `nuget.config`, credentials, proxy |
| `The type or namespace name 'X' could not be found` | missing `using` or package | add it; check the project reference |
| `MSB3021: Unable to copy file ... being used by another process` | a running app holds the DLL | stop the process (`dotnet build-server shutdown`) |

### Go

| Message | Cause | Fix |
|---|---|---|
| `undefined: x` | not imported / typo / wrong package | fix the import |
| `declared and not used` | unused local | use it or `_` |
| `panic: runtime error: invalid memory address or nil pointer dereference` | nil deref | check every error before using the value |
| `panic: assignment to entry in nil map` | writing to an uninitialised map | `make(map[...]...)` |
| `fatal error: concurrent map writes` | unsynchronised map | `sync.Mutex` or `sync.Map` |
| `all goroutines are asleep - deadlock!` | every goroutine blocked | find the unbuffered channel with no receiver |
| `go: module x found, but does not contain package y` | wrong module path | `go get` the right path |
| `missing go.sum entry` | dependency not recorded | `go mod tidy` |
| `build constraints exclude all Go files` | wrong GOOS/GOARCH or a build tag | check `GOOS`/`GOARCH` and tags |
| `connection reset by peer` under load | server closing idle connections | set timeouts and a connection pool |

### Ruby / PHP / Shell / SQL

| Message | Cause | Fix |
|---|---|---|
| Ruby `NoMethodError: undefined method 'x' for nil` | nil receiver | guard, or fix the producer |
| Ruby `ActiveRecord::PendingMigrationError` | schema not migrated | run the migration |
| Ruby `Bundler could not find compatible versions` | version conflict | loosen one constraint, `bundle update <gem>` |
| PHP `Fatal error: Uncaught Error: Call to a member function on null` | null deref | null check; enable strict types |
| PHP `Allowed memory size exhausted` | memory limit or a leak | raise `memory_limit` only after finding the loop |
| PHP `Class "X" not found` | autoloader/composer | `composer dump-autoload` |
| Shell `command not found` | not on PATH, or a typo | `which -a`, use the full path |
| Shell `bad interpreter: No such file or directory` | CRLF line endings, or a missing shebang target | `dos2unix`, fix the shebang |
| Shell `Permission denied` | not executable | `chmod +x` |
| Shell `unbound variable` (`set -u`) | an unset variable | provide a default `${X:-}` |
| SQL `column "x" does not exist` | wrong table alias or a missing join | check the alias scope |
| SQL `duplicate key value violates unique constraint` | inserting an existing row | upsert, or dedupe first |
| SQL `deadlock detected` | two transactions, two orders | consistent lock order, shorter transactions |
| SQL `too many connections` | pool/leak | connection pool, close cursors, check for leaked connections |
| SQL `canceling statement due to statement timeout` | a slow query | `EXPLAIN ANALYZE`, add the index |

## Part 3 — When the message is useless

- `Segmentation fault` with no stack: rebuild with `-g -fsanitize=address` (or run under valgrind). The first line with your file name is the answer.
- `Killed` with no message: the OOM killer. `dmesg | tail`, then reduce memory or raise the limit — do not retry blindly.
- `exit code 1` from a script: `bash -x script.sh` to see the last command before the exit.
- `Command failed with exit code 1` from a wrapper: run the inner command yourself to get the real message.
- An error with a line number in a generated file: the error is in the source that generated it. Do not edit the generated file.
- `Unknown error` from a cloud SDK: log the request id and the HTTP status; the provider's docs need that id, not the message.
- A timeout with no other information: find out *which* timeout (connect, read, pool, gateway) by setting each explicitly and seeing which fires.

## Part 4 — Turn an error into the next command

The output of this table should always be a *command*, not a guess:

```
error   undefined reference to `png_create_read_struct'
next    grep -rn "png_create_read_struct" . ; check -lpng in the link line
        (the symbol exists, the library is missing from the link step)
```

That habit — every error mapped to one concrete next command — is most of what separates a fast debugger from a slow one.
