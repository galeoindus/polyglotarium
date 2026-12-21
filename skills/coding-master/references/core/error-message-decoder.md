# Error Message Decoder

An error message is a compressed claim about state: some invariant broke, at some point, with some values. The message is almost never where the defect is. This file is the reading method, then a lookup table of the messages that account for most debugging time, then the part most people skip — turning the message into the next command you type.

## Part 1 — How to read an error

```text
1  Read the LAST line of the message:    the symptom
2  Read the FIRST "caused by":           the cause (chains go cause -> symptom)
3  Find the FIRST frame in YOUR code:    the frame above it is the culprit library
4  Note the exact values:                line number, type names, sizes, codes
5  Reproduce the smallest version:       one call, the same input
6  Copy the message verbatim into the search — but check the answer against the
   installed version, because the top result is often for an older release
```

Frames below the first one in your code are usually framework internals — read them only when the first frame's inputs look correct. A Django traceback is 40 frames of `django/core/handlers` wrapped around the two lines you wrote; the two lines are the whole story.

Three rules that carry most of the weight:

- **The first error is the real one.** For compiler errors, the rest are cascade: one missing semicolon produces twelve "expected X" errors. Fix the first, recompile, and count again — do not fix twelve.
- **For linker errors, the first undefined symbol.** `collect2: error: ld returned 1 exit status` is a summary, not a message. The real text is above it, and every `undefined reference` after the first usually disappears when the first is fixed.
- **For template errors (C++/Rust), the *instantiation* line names the real types.** `required from 'void std::sort(_RAIter, _RAIter)'` and then a wall of text: the types in the last "required from here" are the ones you actually passed, and they are usually not the ones you thought.

### Exit codes before you read any text

A process that printed nothing still told you something.

| Code | Signal | Meaning | First move |
|---|---|---|---|
| 0 | — | success (even if it printed errors) | check whether the tool treats the condition as fatal |
| 1 | — | generic failure, tool-specific | read stderr, not stdout |
| 2 | — | shell misuse or argparse/CLI usage error | run with `--help`; check the argument count |
| 126 | — | found, not executable | `chmod +x` or fix the shebang |
| 127 | — | not found | `command -v`, check `PATH` |
| 130 | SIGINT | Ctrl-C | you cancelled it |
| 137 | SIGKILL | OOM killer or `kill -9` | `dmesg -T \| tail`, look at memory |
| 139 | SIGSEGV | segmentation fault | rebuild with `-g -fsanitize=address` |
| 143 | SIGTERM | orchestrator stopped it (timeout, deploy) | check the platform's timeout, not the code |
| 134 | SIGABRT | `abort()`, failed assert, glibc heap check | read the line printed just before |

`137` and `143` are the two that waste the most time, because the code looks innocent: nothing in your program crashed, something outside it decided your program should stop.

### The message is often not the whole message

Modern tooling truncates. Before concluding anything:

```bash
cmd 2>&1 | tail -40            # capture stderr, which is where errors usually are
cmd 2>&1 | rg -i 'error|caused|at ' | head -20
python -X dev script.py        # dev mode: extra warnings become visible
NODE_OPTIONS=--stack-trace-limit=50 node app.js
RUST_BACKTRACE=1 cargo run     # RUST_BACKTRACE=full for every frame, no inlining
GOTRACEBACK=all go test ./...  # panic in any goroutine, not just the current one
```

A swallowed exception is the most common cause of "there is no error message". In Python, `except Exception: pass`; in JS, a `.catch(() => {})`; in Java, `catch (Exception e) {}`. When a path fails silently, search the codebase for the swallow before debugging the path:


### Searching the message without poisoning the search

Copy the message, then strip the parts that are specific to you: file paths, ids, timestamps, hex addresses, byte offsets, port numbers. What remains is the template, and the template is what other people have already hit.

```text
raw     OSError: [Errno 24] Too many open files: '/var/data/report-88213.csv'
query   "OSError Errno 24 Too many open files"
```

Then apply the version check. A Stack Overflow answer from 2016 about `webpack` will be wrong for webpack 5, and an answer about Rust 2018 edition borrow checking will be wrong for edition 2021. Read the dates and the version numbers in the question, and compare them with `pip show`, `npm ls`, `cargo tree -i`, `go list -m all`, `mvn dependency:tree`.

## Part 2 — The lookup table

### Python

| Message | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'x'` | not installed, or installed in a different interpreter/venv | `python -c "import sys; print(sys.executable)"`; install with *that* pip |
| `ImportError: cannot import name 'x' from 'y' (partially initialized)` | a circular import | move the import inside the function, or import the module not the name |
| `ImportError: cannot import name 'x' from 'y'` | wrong version of `y`, or a name that moved | check the installed version's `__all__`; pin the version you wrote against |
| `AttributeError: 'NoneType' object has no attribute 'x'` | a function returned `None` | find the producer, handle absence at the boundary |
| `TypeError: 'NoneType' object is not subscriptable` | same, on `x[0]` | same; the traceback line is the use, not the cause |
| `TypeError: 'NoneType' object is not callable` | calling a name that holds `None` — often a shadowed function | check for a local assignment with the same name as the function |
| `KeyError: 'k'` | missing key | `.get(k, default)`, or fix the producer |
| `IndexError: list index out of range` | empty list or off-by-one | guard, or fix the range |
| `ValueError: invalid literal for int() with base 10: ''` | parsing empty or non-numeric text | validate; `int(x or 0)` only if 0 is meaningful |
| `ValueError: too many values to unpack (expected 2)` | the producer changed its shape | unpack with `*rest`, or fix the caller |
| `UnicodeDecodeError: 'utf-8' codec can't decode byte 0x.. in position ..` | not UTF-8 (often Latin-1 or UTF-16 with a BOM) | `encoding="latin-1"` to inspect, then fix the producer; never `errors="ignore"` in a pipeline |
| `RecursionError: maximum recursion depth exceeded` | unbounded recursion, or a `__repr__` that recurses | convert to a loop, bound the depth, or fix the `__eq__`/`__repr__` cycle |
| `sqlite3.OperationalError: database is locked` | concurrent writer, or an unclosed transaction | WAL mode, short transactions, close cursors |
| `asyncio: Task was destroyed but it is pending` | a task not awaited and not referenced | keep a reference, await or cancel on shutdown |
| `RuntimeError: This event loop is already running` | `asyncio.run` inside a running loop (Jupyter, pytest-asyncio) | `await` instead, or `nest_asyncio` as a last resort |
| `pydantic.ValidationError` | input does not match the model | read `loc` and `type` per error; fix the payload, not the model |
| `pip: Killed` | OOM during install in a small container | `--no-cache-dir`, one package at a time, add swap |
| `error: externally-managed-environment` | PEP 668, Debian/Ubuntu Python 3.12+ | use a venv (`python -m venv .venv`), not `--break-system-packages` |

### Rust

| Message | Cause | Fix |
|---|---|---|
| `cannot borrow x as mutable more than once at a time` | two live mutable borrows | narrow the scopes; split the struct so the fields are separate |
| `value borrowed here after move` | use after move | clone deliberately, or restructure to borrow |
| `the trait bound X: Y is not satisfied` | missing impl or wrong generic | read the `note:` lines; add the bound or the derive |
| `lifetime may not live long enough` | a reference outlives its owner | own the data (`String` instead of `&str`) or add the bound |
| `thread 'main' panicked at ... called Option::unwrap() on a None value` | `unwrap` on absence | `?`, `unwrap_or`, `ok_or`, or an explicit error |
| `error: linker 'cc' not found` | no C toolchain | `apt install build-essential` / `xcode-select --install` |
| `E0463: can't find crate for 'std'` | toolchain target not installed | `rustup target add <target>` |
| `borrowed data escapes outside of closure` | closure captures a reference and outlives it | `move` owned data in |
| `future cannot be sent between threads safely` | `Rc`/non-`Send` held across `.await` | use `Arc`, or drop the value before the await |

### JavaScript / TypeScript

| Message | Cause | Fix |
|---|---|---|
| `TypeError: Cannot read properties of undefined (reading 'x')` | missing field or wrong shape | optional chaining plus a real check; validate at the boundary |
| `x is not a function` | wrong import (default vs named), or a stale build | check the export shape and the build output, not the source |
| `Maximum call stack size exceeded` | infinite recursion, or a circular structure in `JSON.stringify` | fix the recursion; use a cycle-aware replacer |
| `Unexpected token '<'` in a script | the server returned HTML (a 404 page) instead of JS | fix the base URL and the asset path |
| `CORS policy: No 'Access-Control-Allow-Origin' header` | the browser blocked a cross-origin call | server-side CORS header; a dev proxy, not `--disable-web-security` |
| `Hydration failed because the initial UI does not match` (React/Next) | server and client rendered differently | no `Date.now()`, `Math.random()`, `window`, or locale formatting in render |
| `EADDRINUSE: address already in use :::3000` | port taken | `lsof -i :3000` then kill, or use another port |
| `ENOENT: no such file or directory, open '...'` | relative path resolved from the wrong cwd | `path.join(__dirname, ...)` or `import.meta.dirname` (Node 20.11+) |
| `TS2345: Argument of type X is not assignable to parameter of type Y` | real type mismatch | read both sides; do not reach for `as any` |
| `TS2307: Cannot find module 'x' or its corresponding type declarations` | missing `@types`, or a path alias not configured | install types; fix `tsconfig.compilerOptions.paths` and `baseUrl` |
| `TS18048: 'x' is possibly 'undefined'` | `strictNullChecks` doing its job | narrow with a guard; this is a bug report, not an inconvenience |
| `UnhandledPromiseRejection` | a rejected promise with no handler | `await` it, or add a handler that logs the stack |

### Java / Kotlin

| Message | Cause | Fix |
|---|---|---|
| `NullPointerException` (no message, older JDKs) | a null deref; the stack is at the use, not the cause | `-XX:+ShowCodeDetailsInExceptionMessages` (Java 14+, on by default in 15+) names the expression |
| `ClassNotFoundException` / `NoClassDefFoundError` | missing jar at runtime, or two versions of one jar | check the runtime classpath; `mvn dependency:tree`, `gradle dependencies` |
| `NoSuchMethodError` / `NoSuchFieldError` | compiled against a different version than runs | align versions; look for duplicate jars on the classpath |
| `ConcurrentModificationException` | mutation during iteration | iterate a copy, or use `Iterator.remove()` |
| `java.lang.OutOfMemoryError: Java heap space` | heap too small, or a leak | heap dump (`-XX:+HeapDumpOnOutOfMemoryError`), MAT dominator tree; raise `-Xmx` only after finding the cause |
| `java.lang.OutOfMemoryError: Metaspace` | classloader leak, typically on redeploy | fix the leak, or restart; `-XX:MaxMetaspaceSize` only hides it |
| `error: package x does not exist` | missing dependency, or the wrong module path | add to the build file; check `module-info.java` |
| `Kotlin: Type mismatch: inferred type is X? but Y was expected` | nullable where non-null is required | handle the null explicitly; `!!` moves the crash, it does not fix it |
| `gradle: Could not resolve all dependencies` | registry, auth, or network | check the `repositories` block, credentials, proxy settings |

### C / C++

| Message | Cause | Fix |
|---|---|---|
| `undefined reference to 'foo'` | declared but not linked, not defined, or mangled differently | add the source or the library; check `extern "C"`; `nm -C libfoo.a \| grep foo` |
| `multiple definition of 'x'` | a definition in a header included twice | `inline`, `static`, or move to one translation unit |
| `segmentation fault (core dumped)` | invalid memory access | build with `-g -O0 -fsanitize=address`, get a backtrace with file and line |
| `free(): invalid pointer` / `double free or corruption` | corrupt heap | ASan; the report points at the free, the bug is the earlier write |
| `stack smashing detected` | stack buffer overflow (SSP caught it) | ASan; audit `strcpy`, `sprintf`, `memcpy` and array writes |
| `warning: implicit declaration of function` | missing header (C89 assumed `int`) | include the header; `-Werror=implicit-function-declaration` |
| `error: 'x' was not declared in this scope` | missing include, typo, or namespace | check the include and the `using` |
| `error: expected ';' before ...` | usually a real missing token one line above | look at the *previous* line and the previous header |
| `terminate called after throwing an instance of ...` | an exception escaped a `noexcept` context or a destructor | catch at the boundary, or fix the throw |
| `collect2: error: ld returned 1 exit status` | link failed; the real error is above | read upward |

### C# / .NET

| Message | Cause | Fix |
|---|---|---|
| `NullReferenceException` | null deref; the stack is at the use | set `Nullable` to `enable` in the project file; treat the warnings as errors |
| `InvalidOperationException: Collection was modified; enumeration operation may not execute` | mutation during `foreach` | iterate a copy, or collect then remove |
| `System.InvalidCastException` | wrong cast | `as` plus a null check, or pattern matching |
| `Could not load file or assembly` | version or architecture mismatch | `dotnet restore`; check the target framework and the RID |
| `A second operation was started on this context instance` (EF Core) | a `DbContext` used concurrently | one context per request; do not share across tasks |

### Go

| Message | Cause | Fix |
|---|---|---|
| `undefined: x` | not imported, typo, or wrong package | fix the import; `goimports -w .` |
| `declared and not used` | unused local (a compile error in Go) | use it or `_` |
| `panic: runtime error: invalid memory address or nil pointer dereference` | nil deref | check every error before using the value |
| `panic: assignment to entry in nil map` | writing to an uninitialised map | `make(map[K]V)` |
| `fatal error: all goroutines are asleep - deadlock!` | every goroutine blocked | find the unbuffered channel with no receiver, or the mutex locked twice |
| `missing go.sum entry for module` | dependency not recorded | `go mod tidy` |
| `connection reset by peer` under load | the server closing idle connections | set `http.Transport` idle timeouts and a pool |
| `context deadline exceeded` | a timeout fired, and it may not be the one you set | find which deadline: trace the call chain for `WithTimeout` |
| `SIGQUIT` goroutine dump on hang | `kill -QUIT <pid>` prints every goroutine's stack | read the goroutines in `chan receive` and `semacquire` |

### Ruby / PHP / Shell / SQL

| Message | Cause | Fix |
|---|---|---|
| Ruby `NoMethodError: undefined method 'x' for nil` | nil receiver | guard, or fix the producer; `&.` only moves the silence |
| Ruby `Bundler could not find compatible versions` | version conflict | loosen one constraint; `bundle update <gem> --conservative` |
| PHP `Fatal error: Uncaught Error: Call to a member function x() on null` | null deref | null check; `declare(strict_types=1)` |
| Shell `command not found` | not on `PATH`, or a typo | `command -v`, `which -a`, use the full path |
| Shell `bad interpreter: No such file or directory` | CRLF line endings, or the shebang target is absent | `dos2unix`, fix the shebang; `file script.sh` shows CRLF |
| Shell `unbound variable` (`set -u`) | an unset variable | `${X:-}` for a default, `${X:?message}` to fail loudly |
| SQL `column "x" does not exist` | wrong alias, or a missing join | check the alias scope; `SELECT *` the join first |
| SQL `deadlock detected` | two transactions, two orders | consistent lock order, shorter transactions, retry with jitter |
| SQL `canceling statement due to statement timeout` | a slow query | `EXPLAIN (ANALYZE, BUFFERS)`, add the index the plan wants |

## Part 3 — When the message is useless

Some messages carry no information at all. These have known extraction procedures.

- **`Segmentation fault` with no stack.** Rebuild with `-g -O0 -fsanitize=address` (or run under `valgrind --leak-check=full`). The first line naming your file is the answer. Without source, `gdb -batch -ex run -ex bt --args ./bin` at least names the library.
- **`Killed` with no message.** The OOM killer. `dmesg -T | tail -20` on the host, or the container's memory limit in `cat /sys/fs/cgroup/memory.max`. Reduce memory or raise the limit — do not retry blindly, because a retry loop turns one OOM into a crash loop.
- **`Command failed with exit code 1` from a wrapper.** Run the inner command yourself. Wrappers (`npm run`, `make`, `docker build`, CI steps) drop the child's stderr or interleave it out of order.
- **An error with a line number in a generated file.** The error is in the source that generated it. Never edit the generated file; find the template or the codegen input. `#line` directives and source maps exist for this.
- **`Unknown error` from a cloud SDK.** Log the request id and the HTTP status. Provider support needs the id, not the message, and the message is often a generic mapping of a 400.
- **A timeout with no other information.** Find out *which* timeout: connect, read, pool acquire, gateway, or the client's own. Set each explicitly and see which one fires; the one that fires is the layer to look at.
- **Logs where every line is `error`.** Health checks, retried 404s, and browser-extension noise. Filter by request id or by the log level of the origin, not by the word.

## Part 4 — Turn an error into the next command

The output of this habit should always be a *command*, not a guess:

```text
error   undefined reference to `png_create_read_struct'
next    grep -rn "png_create_read_struct" . ; check -lpng in the link line
        (the symbol exists, the library is missing from the link step)
```

The mapping from error class to first command:

| Error class | First command |
|---|---|
| Missing module / class / crate | `python -c "import sys;print(sys.path)"`, `mvn dependency:tree`, `cargo tree -i crate` |
| Symbol not found at runtime | `nm -C lib.so \| grep sym`, `objdump -T`, `jar tf app.jar \| grep Cls` |
| Type mismatch | print both types at the call site; do not cast to silence |
| Nil / None deref | grep the producer's `return` statements for a bare `return`/`None` |
| Permission denied | `id`, `ls -l`, `getfacl`, `namei -l path` |
| Not found on disk | `strace -f -e trace=openat,stat cmd 2>&1 \| grep ENOENT` |
| Port in use | `ss -lptn 'sport = :3000'` |
| DNS / connect failure | `getent hosts name`, `curl -v https://host`, `dig +short name` |
| TLS failure | `openssl s_client -connect host:443 -servername host` |
| Disk full | `df -h`, `df -i` (inodes fill first on many small files) |
| Read-only filesystem | `mount \| grep ' ro,'`, check the container's `read_only` flag |
| Slow query | `EXPLAIN (ANALYZE, BUFFERS)` on the exact statement |
| Crash with no message | rebuild with sanitizers, or `gdb -batch -ex run -ex bt` |
| Test fails only in CI | diff the environment: locale, TZ, CPU count, `node --version` |

`strace` answers "what did the process actually ask the system for": `strace -f -e trace=%file,network -o /tmp/t.log cmd`, then `rg -i 'enoent|eacces|econnrefused' /tmp/t.log` resolves most "works on my machine" reports in one pass.

## Reading a stack trace, language by language

The same information is ordered differently in each ecosystem, and reading it in the wrong direction costs time.

**Python.** Most recent call last: the last frame is the failure point. `File "x.py", line 12, in f` gives file, line, function. The `^` markers under a source line (3.11+) point at the exact sub-expression that raised — in `d["a"]["b"]`, the caret shows which subscript was `None`.

**Java.** Most recent call first: the top frame is the failure point, and the rest are callers. `Caused by:` chains go downward to the root cause — read the *last* `Caused by`, which is the origin. `... 23 more` means frames elided as common with the enclosing trace; the information is not lost.

**JavaScript / Node.** Most recent call first, with async frames labelled `at async`. `Promise` rejections lose the stack unless you `await`; `--unhandled-rejections=strict` makes an unhandled rejection fatal, which is what you want in CI.

**Go.** Most recent call first within each goroutine, and every goroutine is printed. The one that panicked says `goroutine 1 [running]`; the rest show what they were blocked on, which is how you find a deadlock.

**Rust.** Most recent call first, but release builds inline heavily. `RUST_BACKTRACE=full` shows all frames; `cargo run` in debug gives usable names. Panics print the message, the location, and then the note `run with RUST_BACKTRACE=1`.

**C / C++.** No runtime stack unless you build one. `gdb -batch -ex 'thread apply all bt full' -ex run --args ./bin` or `ASAN_OPTIONS=symbolize=1` with `llvm-symbolizer` on `PATH` for addresses to become file:line.

**C#.** Most recent call first. `--- End of stack trace from previous location ---` marks an `await` boundary; the frames below it are not the caller's synchronous stack. `InnerException` is the root cause.

## Errors that are not errors

Half of what scrolls past is not a defect, and treating it as one wastes the same hour twice.

- **Deprecation warnings.** They are dated promises. Note the removal version and schedule the work; do not suppress them, because the suppression is what makes the removal a surprise.
- **`npm WARN deprecated`.** Transitive and unfixable from your side. Only act when it names a package you depend on directly.
- **`ResourceWarning: unclosed file`.** Real, but usually a test-harness artefact; fix it if it appears in production logs.

The test for "is this an error": does it change behaviour for a user, or will it? If neither, it is a log line, not a bug.

## A worked example

Three real shapes, end to end.

```text
1) Django, in production, every request 500s after a deploy

  symptom   psycopg2.errors.UndefinedColumn: column "status" does not exist
  cause     a migration was written but not applied; the model has the field
  first cmd python manage.py showmigrations app | grep -c '\[ \]'
  then      apply it, and add a startup check that fails the deploy when
            unapplied migrations exist, so the next deploy fails before traffic
  record    "deploy order: migrate then restart" — the CI step ordering was the
            actual defect, not the code
```

```text
2) Rust service, intermittent 502s under load, no panic in the logs

  symptom   future cannot be sent between threads safely  (only in debug builds
            with a stricter feature set)
  cause     an Rc<Client> captured in an async block, held across .await
  first cmd cargo build 2>&1 | rg -A5 'cannot be sent'
  then      Arc<Client>, and a clippy run in CI so the next one fails the build
  record    "no Rc in async fns" as a lint note, because the compiler already
            says it and only the build configuration hid it
```

```text
3) A shell script in a container exits 1 with no output

  cause     set -e plus a grep that found no match, with stderr sent to /dev/null
  first cmd bash -x script.sh 2>&1 | tail -20
  then      make the absence explicit: if ! grep -q ...; then ...
```

The pattern in all three: the message named a symptom in one layer, and the defect was in another — the deploy order, the build configuration, the shell flags.

## What to record

A bug note that someone else can act on has six fields, and the last two are the ones people omit.

```text
Symptom      the exact message, verbatim, one line
Trigger      the smallest input or sequence that reproduces it
Environment  version, platform, data volume — the things that make it reproducible
Cause        the mechanism, once known (or "unknown, hypothesis: ...")
Next command what you would type next, if you had another hour
Ruled out    what you eliminated, and how — so nobody repeats it
```

"Ruled out" is the field that saves the most time across a team. Without it, three people each spend twenty minutes confirming that the database is up.

When the bug goes into a tracker, add the commit or the version where it appeared. `git bisect` turns "it used to work" into a commit hash, and a commit hash into an author who knows the intent:

```bash
git bisect start
git bisect bad HEAD
git bisect good v1.4.0
# then, at each step:
git bisect run ./scripts/repro.sh     # automate it: 0 = good, 1 = bad
```

## When to stop

Debugging has a budget, and the budget is set by the consequence, not by curiosity.

Stop and ask when:

- **Two hypotheses have been falsified and you have no third.** You are now guessing, and guesses cost more than a question. State what you know and what you need.
- **The fix requires a decision you cannot make** — a schema change, a data backfill, a contract change with another team, a rollback that loses writes.
- **The reproduction needs an environment you do not have.** Say so plainly. "Cannot reproduce locally; needs the staging DB" is a complete, useful report.
- **The error is in a dependency or a platform.** A workaround plus an upstream issue link is the right deliverable; patching a vendored copy is a decision for the owner.
- **You are about to change a test to make it pass.** That is not debugging, that is hiding. Stop and say what the test asserts.

Do not stop at the first green run either. A fix you cannot explain is a coincidence that returns under load, on another machine, or after the next dependency bump. Write the mechanism down and add the test that fails without the fix.
