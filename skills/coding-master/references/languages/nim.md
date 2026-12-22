# Nim

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Multi-paradigm: procedural, object-oriented, functional, generic, macro. Statically typed with full inference; identifiers are case- and underscore-insensitive |
| Runtime or VM | No VM. Transpiles to C, C++, Objective-C, JavaScript or NIF and calls the system C compiler. Memory is reference counting (ARC/ORC/YRC), not tracing GC by default |
| Memory management | ORC is the default since 2.0; `--mm:arc` drops the cycle collector; `--mm:atomicArc` makes ARC thread-safe; `--mm:yrc` (2.4) collects cycles that span threads; `--mm:refc` restores the old tracing collector |
| Package and build tool | `nim` compiler plus `nimble` (a `*.nimble` manifest written in NimScript); `config.nims` and `nim.cfg` hold build configuration |
| Test runner | `nimble test` over `tests/`, `std/unittest` for in-file suites, `testament` for the standard library itself |
| Linter | No separate linter. Compiler warnings plus `nim check`; `--styleCheck:error` turns naming violations into errors |
| Formatter | `nimpretty` (ships with the compiler; limited line breaking via `--maxLineLen`) |
| Debugger | `gdb` or `lldb` against `--debugger:native` builds; the `nim-gdb` wrapper adds Nim type printers |
| Profiler | `--profiler:on --stackTrace:on` (nimprof) for call counts, then `perf record -g` on the generated C |
| Concurrency model | Threads on by default since 2.0 with a shared heap and `std/isolation` for ownership transfer; `asyncdispatch` is a single-threaded event loop; `std/tasks` and `taskpools` for CPU work |
| Release cadence | Roughly yearly majors: 2.0 (Sept 2023), 2.2 (Oct 2024), 2.4.0 (28 Oct 2026), patches every few weeks (2.4.4 on 14 Dec 2026, 2.2.16 on 14 Dec 2026) |
| Where it is used | CLIs and dev tooling, embedded and systems work, game servers, web services (Jester, Prologue, Karax), anywhere a small static binary with C-level speed is wanted from high-level code |

## Snapshot

Nim is a statically typed, compiled language with Python-like surface syntax and a macro system deep enough to be the language's own extension mechanism. The declaration forms are `proc` (side effects allowed), `func` (none), `template` (hygienic AST substitution), `macro` (AST in, AST out, running at compile time) and `iterator`. Uniform call syntax means `s.len` and `len(s)` are the same call, which is why chained-style code works without special support.

The defining structural decision is that Nim has no backend of its own. `nim c` emits C, `nim cpp` emits C++, `nim objc` emits Objective-C, `nim js` emits JavaScript, and the system compiler turns that into a binary. Three consequences explain most practical behaviour:

1. `--passC` and `--passL` exist because you are ultimately driving gcc or clang.
2. C interop is a pragma on a declaration (`{.importc.}`), not a binding generator, and calling C costs exactly a C call.
3. Errors come in two flavours: Nim errors from semantic analysis, and `execution of an external program failed` when the generated C does not compile. The second is the one beginners misread.

Memory management is deterministic reference counting with destructor and move-semantics hooks, specified in the destructors document. ORC is the default since 2.0: ARC plus a cycle collector that runs inside one thread. `--mm:arc` removes the collector (leaks cycles, cheapest), `--mm:atomicArc` makes the refcount atomic so refs can cross threads, and 2.4 added `--mm:yrc`, which collects cycles spanning threads with atomic refcounting for acyclic data and a write barrier that fires only on pointer assignment for cyclic data. YRC is not free: the 2.4 release notes measure it at roughly 2x slower and 2x the memory of ORC. None of these modes has a stop-the-world phase or a dedicated collector thread. `--mm:refc` remains for the old tracing collector.

Threads are on by default since 2.0 and the heap is shared, so data races are as real as in C. `std/isolation` gives `Isolated[T]` with `isolate` and `extract` to move ownership without locks; `std/tasks` and `taskpools` give structured parallelism. `asyncdispatch` is a separate single-threaded event loop, not a substitute for either.

Errors are exceptions with a checked effect system: `{.raises: [].}` means the proc throws nothing and the compiler proves it. Defects (index, overflow, nil deref, wrong case-object branch) are a separate hierarchy rooted at `Defect`, which a bare `except:` does not catch. Whether a defect is catchable or kills the process depends on `--panics:on|off`: release builds typically use `--panics:on`, tests run with it off so failures stay diagnosable.

## Language tour

A complete program, no framework, showing the pieces used daily:

```nim
import std/[os, strutils, tables, algorithm]

proc wordCounts(text: string): Table[string, int] =
  result = initTable[string, int]()
  for raw in text.splitWhitespace():
    let w = raw.toLowerAscii().strip(chars = {'.', ',', ';', ':', '!', '?', '"', '\''})
    if w.len > 0:
      result.mgetOrPut(w, 0).inc          # mgetOrPut returns var T, so .inc mutates in place

proc byCountDesc(a, b: (string, int)): int =
  result = cmp(b[1], a[1])                # count descending
  if result == 0:
    result = cmp(a[0], b[0])              # ties broken by word ascending

proc main(): int =
  if paramCount() < 1:
    stderr.writeLine "usage: wordcount <file>"
    return 64                             # sysexits.h EX_USAGE
  var rows: seq[(string, int)]
  for word, n in wordCounts(readFile(paramStr(1))):
    rows.add (word, n)
  rows.sort(byCountDesc)
  for i in 0 ..< min(20, rows.len):
    echo rows[i][1], "\t", rows[i][0]
  result = 0

when isMainModule:
  quit main()
```

Where this differs from Python-shaped expectations: `when isMainModule` is compile-time and keeps a module importable without running `main`; `paramCount()`/`paramStr(i)` come from `std/os`; `mgetOrPut` returning `var T` is the idiomatic counter increment, where `counts[w] = counts.getOrDefault(w) + 1` allocates a default and does two lookups; tuples sort with `cmp` over their elements, so `(string, int)` is a fine ad-hoc row type until it crosses a module boundary, where a named `object` belongs.

Types in one screen:

```nim
type
  UserId = distinct int64                 # zero-cost nominal type
  Role = enum rAdmin, rEditor, rViewer
  Shape = object
    case kind: Role                       # discriminated union
    of rAdmin:   perms: set[char]
    of rEditor:  drafts: int
    of rViewer:  discard
  Node = ref object                       # identity, sharing, recursion
    value: int
    next: Node

var id = UserId(42)
# id = 42                                 # Error: type mismatch
```

`distinct` costs nothing at runtime and makes `orderId = userId` a compile error. `set[char]` is a bitset. A `case object` is the sum type: read the discriminator first, and checked builds raise `FieldDefect` otherwise. Generics are instantiated at compile time and constrained by type classes, `proc sum[T: SomeNumber](xs: openArray[T]): T`; `when T is string:` inside a generic body branches at compile time, so one proc behaves differently per instantiation with no runtime dispatch, and `openArray[T]` accepts arrays, seqs and slices without copying.

## Project structure

```text
<name>.nimble              manifest: version, requires, and the tasks (test, docs, release)
config.nims                project build config in NimScript: flags, paths, defines
src/<name>.nim             library root: re-exports the public API
src/<name>/<module>.nim    implementation modules, one concern each
tests/t<module>.nim        test files; the `t` prefix is what the default `nimble test` picks up
tests/config.nims          test-only flags: checks on, stack traces on, hints off
examples/                  runnable samples that double as smoke tests
docs/                      output of `nim doc`, not hand-written
bin/                       build output when you pass `--outdir:bin`
nimcache/                  generated C, headers and objects; never commit
```

Three mistakes account for most broken Nim repositories: importing siblings by relative path (`import ./foo`), which works in the root and breaks once the code is imported as a package; tests outside `tests/` with no `test` task, so `nimble test` exits 0 having tested nothing; and committing `nimcache/`, which is machine-specific generated C.

A `config.nims` carrying the project's real build policy:

```nim
# config.nims -- NimScript, evaluated by the compiler before every build
switch("path", "$projectDir/src")
switch("styleCheck", "error")
switch("hints", "off")

when defined(release):
  switch("panics", "on")

task test, "run the suite under both memory models":
  exec "nim c -r --mm:orc --hints:off tests/tall.nim"
  exec "nim c -r --mm:arc --hints:off tests/tall.nim"
```

`nim c` reads `config.nims` and `nim.cfg` from the project directory upward plus the user config, so a flag in the project file beats one in the user config.

## Toolchain

```bash
# versions -- record these in any bug report
nim --version
nimble --version

# create
nimble init mypkg            # .nimble manifest plus a src/ and tests/ skeleton

# dependencies
nimble install jester
nimble install -d            # install exactly what the .nimble requires
nimble develop               # link a local checkout instead of a published version
nimble dump                  # resolved name, version and requires

# build and run
nim c src/myapp.nim                      # debug build, every runtime check on
nim c -r src/myapp.nim -- --flag         # compile and run, passing program arguments
nim c -d:release --opt:speed -o:bin/myapp src/myapp.nim
nim c -d:danger --opt:speed -o:bin/myapp src/myapp.nim    # no runtime checks at all
nim c --mm:arc -d:useMalloc -o:bin/myapp src/myapp.nim
nim c --ic:on -o:bin/myapp src/myapp.nim                  # parallel incremental build, 2.4+
nim c --strings:sso -d:release src/myapp.nim              # SSO strings, 2.4+
nimble build && nimble run

# other backends
nim cpp -d:release src/myapp.nim         # C++ backend, needed for some C++ libs
nim js -d:release src/myapp.nim          # JavaScript for node or the browser
nim e build.nims                         # run a NimScript file

# test
nimble test                              # the package's test task, or tests/t*.nim by default
nim c -r tests/tparse.nim                # a single test file with all checks on
nim c -r --mm:arc tests/tparse.nim       # the same tests under a different memory model

# check, format, lint
nim check src/myapp.nim                  # semantic check only, no C generated
nimpretty --maxLineLen:100 src/myapp.nim  # format in place
nim c --styleCheck:error --hints:off src/myapp.nim
nim genDepend src/myapp.nim              # DOT graph of module dependencies

# package and ship
nimble install                           # install into the local nimble dir
nim c --app:lib -d:release src/mylib.nim                        # shared library
nim c --app:staticlib --noMain --header -d:release src/mylib.nim # static lib plus header
nim c --os:linux --cpu:amd64 -d:release src/myapp.nim           # cross-compile via the C toolchain

# debug and profile
nim c --debugger:native --stackTrace:on --lineTrace:on src/myapp.nim && gdb ./src/myapp
nim c --profiler:on --stackTrace:on -d:release src/myapp.nim
nim c --panics:off src/myapp.nim         # defects become catchable exceptions
nim c --expandMacro:myMacro src/myapp.nim     # print what a macro generated
nim c --verbosity:3 src/myapp.nim        # the exact C compiler command line
nim secret                               # undocumented REPL; useful, unsupported
```

Switches that matter and are easy to miss, all from the compiler user guide:

| Switch | Effect |
|---|---|
| `-x:off` / `--checks:off` | disables every runtime check; `-d:danger` implies it |
| `--boundChecks:on` | index checks alone, when you want them without the rest |
| `--overflowChecks:on` | integer over/underflow checks; off in `-d:release` |
| `--fieldChecks:on` | case-object field access checks, the one that catches a wrong discriminator |
| `--panics:on` | defects become fatal instead of catchable exceptions |
| `--app:console` `gui` `lib` `staticlib` | output kind; `lib` builds a shared object |

## Common tasks, with code

Reading structured input, where most command-line tools live:

```nim
import std/json

proc parsePort(s: string): int =
  try:
    result = parseInt(s)
  except ValueError:
    raise newException(ValueError, "port must be a number, got: " & s)
  if result notin 1 .. 65535:
    raise newException(ValueError, "port out of range: " & $result)

let raw = parseFile("config.json")          # raises JsonParsingError on bad input
let name = raw{"name"}.getStr("unnamed")    # missing key gives nil, not an exception
let port = raw{"port"}.getInt(8080)
```

`raw{"key"}` is `{}` from `std/json`: a nil `JsonNode` for a missing key instead of an exception, which is why `.getStr(default)` chains on it. `raw["key"]` raises `KeyError`. Prefer `{}` at a parse boundary and `[]` where the key is a schema invariant. For code that must not throw, `parseInt(s, v)` takes a `var` and returns an int status (0 on success), and `{.push raises: [].}` applies a no-throw effect to every following declaration until `{.pop.}`; the compiler then names the exact call that breaks it.

An HTTP handler, with the two things that go wrong first, JSON output and a database read:

```nim
import std/[asynchttpserver, asyncdispatch, json]
import db_connector/db_sqlite

let db = open("app.db", "", "", "")

proc handle(req: Request) {.async, gcsafe.} =
  let id = parseInt(req.url.query.getOrDefault("id"))
  var body = %*{"error": "not found"}
  var code = Http404
  for row in db.fastRows(sql"SELECT name FROM users WHERE id = ?", id):
    body = %*{"id": id, "name": row[0]}
    code = Http200
  await req.respond(code, $body, newHttpHeaders({"Content-Type": "application/json"}))

when isMainModule:
  waitFor newAsyncHttpServer().serve(Port(8080), handle)
```

The `sql` string literal is checked at compile time and `?` placeholders are bound, never interpolated; building that query with `&` is the classic injection bug in Nim web code.

Compile-time generation, the feature that pulls people into Nim:

```nim
import std/macros

macro assertAllPositive(args: varargs[untyped]): untyped =
  result = newStmtList()
  for a in args:
    result.add quote do:
      doAssert `a` > 0, astToStr(`a`) & " must be positive"

assertAllPositive(1, 2, 3)

const squares = block:
  var t: array[16, int]
  for i in 0 .. 15: t[i] = i * i
  t
static:
  doAssert squares[3] == 9
```

`const` blocks run arbitrary code at compile time; `static:` blocks run at compile time and can fail the build. `astToStr` turns the argument expression back into text, so the assertion message names the expression rather than printing a value.

## Compile-time programming and macros

Nim's compile time is the language, evaluated. Five mechanisms, in increasing order of cost:

| Mechanism | Runs when | Use for |
|---|---|---|
| `const` | compile time, arbitrary statements allowed | tables, regex-free parsers, embedded files |
| `static:` | compile time, can fail the build | invariants you want proven before shipping |
| `when` | compile time, over types, `defined()` and `compiles()` | platform and feature selection with no runtime cost |
| `template` | compile time, hygienic AST substitution | zero-cost abstraction, inlining, `defer`-shaped helpers |
| `macro` | compile time, AST in and AST out | generating declarations, DSLs, serialisers |

Embedding a file and parsing it at build time, which is how a binary ends up with no runtime config:

```nim
import std/strutils

const banner = staticRead("banner.txt").strip()

const routes = block:
  var acc: seq[(string, string)]
  for line in staticRead("routes.txt").splitLines():
    let parts = line.split('=')
    if parts.len == 2:
      acc.add (parts[0].strip(), parts[1].strip())
  acc

static:
  doAssert routes.len > 0, "routes.txt is empty"
  for (path, _) in routes:
    doAssert path.startsWith("/"), "route must be absolute: " & path
```

`staticRead` embeds the file's bytes in the binary; `staticExec` (from `std/os`) runs a command at build time, which is how people stamp a git hash into `--version` output. Anything that touches the network or the clock at compile time makes the build non-reproducible, so keep it to files in the repository.

`when` over capabilities rather than platforms, because it fails loudly at the right place:

```nim
when defined(release):
  const logLevel = 2
else:
  const logLevel = 0

when compiles(parseInt("1")):
  echo "parseInt is available"
```

`compiles()` is the portable feature test: it type-checks an expression and returns a bool instead of erroring, so a library can use a newer stdlib proc when present and fall back otherwise.

A macro that generates declarations, with hygiene handled by `quote`:

```nim
import std/[macros, strutils]

macro defineHandlers(names: varargs[string]): untyped =
  result = newStmtList()
  for n in names:
    let procName = ident("handle" & n.strVal.capitalizeAscii)
    let tag = newLit(n.strVal)
    result.add quote do:
      proc `procName`*(payload: string): string =
        "[" & `tag` & "] " & payload

defineHandlers("ping", "reload")

echo handlePing("x")     # [ping] x
echo handleReload("y")   # [reload] y
```

Three things make that work. `quote do:` is hygienic: symbols it introduces are renamed so they cannot collide with the call site, and the backtick-splice inserts your own nodes into the result. `ident` builds a new identifier from a string; `newLit` wraps a value as a literal node. And the loop appends to `result`, a `NimNode` of kind `nnkStmtList`, which is what a statement-position macro must return.

Diagnostics are the difference between a usable macro and a cursed one:

```nim
macro requireEven(n: static[int]): untyped =
  if n mod 2 != 0:
    error("argument must be even, got " & $n, n)   # points at the call site
  result = newLit(n div 2)
```

`error(msg, node)` attaches the message to the offending node, so the compiler underlines the argument rather than the macro body. `warning` does the same for warnings. When a macro produces nonsense, `--expandMacro:name` prints the generated AST, and `dumpTree` / `treeRepr` from `std/macros` print what a node looks like from inside the macro.

What to avoid: a macro where a template works (templates are hygienic, cheaper, and produce readable errors); `getImpl`/`getTypeImpl` introspection in a library you must keep compiling across Nim versions, because the node shapes are not a stable interface; and compile-time globals (`{.compileTime.}` vars) in a project that wants `--ic:on`, since incremental compilation runs separate processes.

## Idioms that matter

- Default to `let`, use `var` only where reassignment is the point, `const` for compile-time values. Inference makes `let` cheap to write and immutability removes a class of aliasing bugs.
- `func` when there are no side effects, `proc` otherwise. Under `--experimental:strictFuncs` the compiler enforces it, the cheapest way to keep a core testable.
- One canonical spelling per identifier: `fooBar`, `foo_bar` and `foobar` are the same symbol and the compiler rejects two declarations that differ only that way. Pick one and let `--styleCheck:error` police it in CI.
- Choose `object` by default and `ref object` only for identity, sharing or recursion. Value objects are stack-allocated, copied deterministically, and have no nil state to defend against.
- Model absence with `Option[T]` from `std/options`, not a nil `ref` or a sentinel. `get`, `isSome`, `?` and `map` force the empty case to be handled.
- Declare effects: `{.raises: [].}` on anything that must not throw, `{.push raises: [].}` at module top, the real exception set elsewhere. Generic code claiming `raises: []` cannot call anything that throws, and the error names the call.
- `distinct` for ids, units and money. Zero runtime cost, and `orderId = userId` becomes a compile error instead of a production incident.
- Reach for `template` before `macro`. Templates are hygienic and cost nothing at compile time; macros generate declarations and are where build times and error messages go to die.
- Pass `openArray[T]` to read-only parameters instead of `seq[T]`: no copy, and it accepts arrays, seqs and slices. `sink T` for parameters you consume, `lent T` for a return that borrows.
- Iterate with `for x in items(s)`, `for i, x in pairs(s)`, `for x in mitems(s)` when you mutate. `s[i]` in a loop is the main source of `IndexDefect`.
- Reserve capacity: `newSeqOfCap[T](n)` then `add`, or `result.setLen(n)` before a fill loop. Reallocation inside a loop is the most common Nim performance defect.
- `defer:` for cleanup, placed immediately after the acquire. Nim has no `finally` culture and destructors fire only for owned values, so `defer` is what guarantees the handle.

The same function as a newcomer writes it and as it ships:

```nim
# before: copies the caller's seq and bounds-checks every access
proc total(xs: seq[int]): int =
  var sum = 0
  for i in 0 ..< xs.len:
    sum = sum + xs[i]
  sum

# after: no copy, no bounds check, no reallocation
func total(xs: openArray[int]): int =
  for x in xs: result += x
```

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Nil dereference on a `ref object` | `SIGSEGV` or `NilAccessDefect` at the first field access | check at the boundary, or use a value `object` / `Option[T]` |
| Wrong branch of a case object | `FieldDefect` in checked builds, garbage in release | `case` on the discriminator before touching fields |
| Index out of range | `IndexDefect`, or memory corruption with checks off | iterate with `for`, guard with `s.len`, never index with untrusted input |
| Silent integer overflow | wrong totals in `-d:release`, `OverflowDefect` in debug | `--overflowChecks:on` in tests, `int64` for money, `+%` where wrap is intended |
| `result` shadowing | the proc returns the wrong value, or a local hides the result | `result` is implicit; assign deliberately, never declare a local with that name |
| Exception escaping a `raises: []` boundary | compile error, or a crash where callers assumed none | propagate the real effect set, or convert at the boundary |
| Catching a `Defect` | the `except` does not fire, or the process aborts | a bare `except:` does not catch `Defect`; validate the input instead |
| Dangling `cstring` | garbage at the C boundary, or a crash under load | keep the `string` alive for the call; `cstring(s)` only for immediate use |
| `addr s[i]` invalidated by growth | use-after-free after `add`/`setLen` | re-take the pointer after mutation; 2.4's SSO string API deprecates `addr s[i]` |
| Shared `ref` mutated from threads | intermittent corruption under `--threads:on` | `--mm:atomicArc` or `--mm:yrc`, locks, or `std/isolation` |
| Blocking call inside `asyncdispatch` | the whole event loop stalls, timeouts everywhere | `await` an async client, or move blocking work to a thread pool |
| Release build never exercised | checks pass in debug, wrap or corrupt in release | run the suite once with `-d:release` and once with `-d:danger` |
| Custom `=copy` without `=dup` | extra copies, or a double free from a hand-written hook | implement `=destroy`, `=wasMoved`, `=copy`, `=sink`, `=dup` together, or none |
| `lent T` returned from an `if` expression | heap-use-after-free under ARC/ORC (fixed in 2.4.4) | return an owned value, or upgrade and check the release notes |

## Debugging

Build with `nim c --debugger:native --stackTrace:on --lineTrace:on src/myapp.nim`, then `gdb ./src/myapp` or the `nim-gdb` wrapper, which loads `nim-gdb.py` and teaches gdb Nim types and string layout. In gdb, `break myapp.nim:42`, `run`, `bt`, `frame 2`, `p myvar` and `info locals` behave as on C; frame names are mangled unless you use the wrapper.

A traceback reads:

```text
Error: unhandled exception: index 5 not in 0 .. 4 [IndexDefect]
Traceback (most recent call last)
/scratch/work/src/myapp.nim(24) myapp
/scratch/work/src/myapp.nim(31) main
```

The bracketed name is the classification: `IndexDefect`, `OverflowDefect`, `NilAccessDefect`, `FieldDefect`, `RangeDefect`, `DivByZeroDefect`, `AssertionDefect`. The innermost frame is the last line. `SIGSEGV: Illegal storage access. (Attempt to read from nil?)` with no Nim frames means the fault is inside generated C: a bad `cstring`, a stale `ptr`, or a `ref` freed by a cycle collector that judged it unreachable.

- `nim check src/myapp.nim` type-checks without invoking the C compiler, so effect and type errors come back in a second.
- `--nimcache:/tmp/nimcache-mine` plus reading the generated `.c` answers questions about ownership, destructor placement and stack usage.
- `--expandMacro:name` prints the AST a macro produced; `--expandArc:procName` (experimental, ARC/ORC only) shows where copies and destructor calls were inserted.
- Run the failing test under `--mm:arc` and `--mm:orc`: a bug that appears under only one is a lifetime or cycle problem, not a logic problem.

Three tells that identify the usual culprit:

- A `SIGSEGV` whose backtrace has no Nim frames, or sits inside a `=destroy`/`=copy` hook, is a lifetime bug: a `ref` shared across threads without atomic ARC, a `cstring` outliving its `string`, or a pointer taken before a `seq` grew.
- A `Defect` traceback whose last Nim frame is your line but whose message is about an index or overflow means the value was already wrong before that line: look for the missing `len` check or the arithmetic from an untrusted field, not at the failing expression.
- A hang with no CPU use in an `asyncdispatch` program is a blocking call inside the event loop: every log line stops at the same `await`, while `--threads:on` code runs fine.

A worked session on a nil dereference that only appears in a release build:

```text
$ nim c --debugger:native --stackTrace:on --lineTrace:on -o:bin/app src/app.nim
$ nim-gdb ./bin/app
(gdb) break app.nim:57
Breakpoint 1 at 0x...: file src/app.nim, line 57.
(gdb) run --config prod.json
Breakpoint 1, loadUsers (path=...) at src/app.nim:57
57        for u in parseUsers(raw):
(gdb) p raw
$1 = ""
(gdb) p raw.len
$2 = 0
(gdb) bt
#0  loadUsers (path=...) at src/app.nim:57
#1  main () at src/app.nim:31
```

`raw` is empty at the call, so the fault is upstream: `readFile` returned an empty string because the path was wrong, and `parseUsers` then hit `IndexDefect` on the first character. The release build had `--panics:on`, so the defect aborted with `SIGABRT` and no Nim traceback, which is why it looked like a C crash. Rebuilding with `--panics:off` turns the same failure into a catchable exception with a Nim traceback and the line number.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `type mismatch: got <int, string> but expected one of: ...` | no overload matches the argument types | read the candidate list; usually one argument needs an explicit conversion |
| `Error: expression 'x' has no type` | the symbol is uninitialised, misspelled, or a template produced nothing | check the declaration and the import |
| `Error: undeclared identifier: 'foo'` | missing import, wrong module path, or a name mangled by style insensitivity | `import std/foo`, or check the spelling against the declaration |
| `Error: redefinition of 'foo'` | two symbols differ only by case or underscore | rename one; Nim treats them as identical |
| `Error: 'p' can raise an exception` | a `raises: []` boundary calls something that throws | widen the effect set, or catch and convert |
| `Error: cannot prove that 'x' is not nil` | the compiler needs an explicit nil check before the deref | add `if x != nil:` or restructure with `Option[T]` |
| `Error: undeclared field: 'x'` | field missing on the object, or the case-object branch is wrong | check the type definition and the discriminator |
| `Error: execution of an external program failed: 'gcc ...'` | the C compiler rejected the generated code | read the C error above it; usually `--passC` flags, an `{.emit.}` block, or a header mismatch |
| `Error: unhandled exception: index 5 not in 0 .. 4 [IndexDefect]` | runtime index past the container length | guard with `s.len`, or iterate with `for` |
| `Error: unhandled exception: over- or underflow [OverflowDefect]` | checked arithmetic exceeded the type's range | widen to `int64`, or use `+%` where wrap is intended |
| `Error: unhandled exception: attempt to read from nil [NilAccessDefect]` | a nil `ref` was dereferenced with panics off | find who returned the nil |
| `Error: unhandled exception: invalid field: 'x' [FieldDefect]` | case-object field read from the wrong branch | `case` on the discriminator first |

## Performance

Cost lives in allocation traffic from `seq`/`string` growth, in debug builds never switched to release, and in code still reference-counting values it copies. Measure with `--profiler:on --stackTrace:on` for call counts, then `perf record -g` on a `-d:release --opt:speed` binary for real samples, and compare against `-d:danger` to see what the runtime checks cost. Benchmark the memory model you ship.

1. Build with `-d:release --opt:speed` before believing any number. A debug build with checks on is often several times slower and says nothing about production.
2. Reserve before filling: `newSeqOfCap`, `setLen` then index assignment, `newString(n)` instead of repeated `add`. Growth inside a loop is the number-one cost.
3. Stop copying: `openArray` for reads, `sink` for consumed parameters, `mitems` or index loops for large elements.
4. Cut reference counting where it is measurable: `--mm:arc` removes the cycle collector, `{.cursor.}` or a plain `ptr` in a proven-internal structure removes inc/dec pairs.
5. Fix the layout: `array[N, T]` and packed value objects instead of `seq[ref object]`; `sizeof` the hot types and reorder fields so hot ones share a cache line.
6. Parallelise with the right primitive: `std/tasks` or `taskpools` for CPU work, `asyncdispatch` only for I/O, `std/isolation` to move data without locks. Let the C compiler work: `--passC:"-O3 -march=native"` for a target-specific build, `-d:danger` in code already validated, `--opt:size` when size matters more than throughput.
7. On 2.4, try `--strings:sso` for allocation-heavy string code, and treat `--ic:on` as a build-time feature: the release notes measure the Nim compiler at 31s cold with `--ic:off` and 25s with `--ic:on` on 16 physical cores.

The common waste of time is hand-rolled pools and manual memory tricks to "avoid the GC" while the program is still built without `-d:release`, or while the profile shows the time in `memcpy` from `seq` growth. Under ARC/ORC there is no tracing GC to avoid.

## Memory management in practice

The hooks are the whole model. For a type `T` the compiler calls up to six type-bound operators, statically bound and usually inlined, never virtual.

| Hook | Called when | What it must do |
|---|---|---|
| `=destroy(x: T)` | the value goes out of scope or is overwritten | free owned resources, leave `x` safe for `=wasMoved` |
| `=wasMoved(x: var T)` | after a move, before reuse | set `x` to its default so `=destroy` does not double-free |
| `=copy(a: var T; b: T)` | a copy the compiler cannot elide | destroy `a`, deep-copy `b`, handle self-assignment first |
| `=sink(a: var T; b: T)` | move assignment | steal `b`'s resources; `b` is dead afterwards |
| `=dup(a: T): T` | a copy needed as a value | an optimised `=wasMoved` plus `=copy`; implement it whenever you override `=copy` |
| `=trace(x: var T; env: pointer)` | ORC/YRC cycle collection | trace every `ref`/`seq`/`string` field so cycles are found |

Two rules keep this sane. If you define any of them, define the whole set your type needs: a custom `=copy` without `=dup` produces extra copies or a double free. And do not mix a custom `=destroy` with fields the compiler already manages; let it generate the hooks from the field types unless you own a raw pointer.

`system.move(x)` forces a move and resets the source; `system.ensureMove(x)` is an annotation that fails to compile if the compiler cannot prove the move is safe. Use it where you believe no copy happens, and the belief becomes a checked fact:

```nim
proc take(buffer: sink string) =
  let owned = ensureMove buffer       # compile error if this would copy
  echo owned.len
```

## Concurrency and async, in practice

Two models, and they do not mix by accident. Threads are on by default since 2.0 and the heap is shared, so a `proc` reachable from a thread must be `{.gcsafe.}` or the compiler refuses the call. `asyncdispatch` is a single-threaded event loop over `Future[T]`: it gives concurrency for I/O and no parallelism at all.

A thread, with the type discipline that keeps it honest:

```nim
import std/[isolation, os]

type Job = object
  id: int
  payload: seq[byte]

proc work(n: int) {.thread.} =
  echo "worker ", n, " on thread ", getThreadId()

var thr: Thread[int]
createThread(thr, work, 7)     # copies 7 into the thread's argument slot
joinThread(thr)
```

`createThread` passes its argument by value, which is why `int` and small value objects are the easy case. A `ref` handed to a thread is the race: nothing stops two threads from mutating it, and the cycle collector may free it under one of them. Two supported ways to move ownership across a thread boundary:

```nim
import std/isolation

var job = Job(id: 1, payload: @[1'u8, 2, 3])
var boxed = isolate(job)        # `job` is moved; touching it afterwards is a compile error
let recovered = extract(boxed)  # ownership comes back, no copy, no lock
```

`Isolated[T]` is the marker type the compiler understands: `isolate` proves at compile time that no other reference to the value survives, and `extract` is the only way back. For CPU work, `taskpools` (a nimble package, not stdlib) is the primitive to reach for, because it reuses worker threads instead of spawning one per task:

```nim
import taskpools

proc square(x: int): int = x * x

let tp = Taskpool.new(numThreads = 4)
var futures: seq[FlowVar[int]]
for i in 0 ..< 8:
  futures.add tp.spawn square(i)
var total = 0
for f in futures:
  total += sync f          # blocks until that task finishes
tp.syncAll()
echo total                 # 140
```

`spawn` returns a `FlowVar[T]`; `sync` blocks on it and returns the value; `tp.syncAll()` waits for everything and must run before the pool goes out of scope. `std/threadpool` still ships with `spawn`/`^`, but it is legacy and `^` reads badly in modern code.

The async side is a different shape, and the failure mode is one bug repeated: a blocking call inside the loop.

```nim
import std/[asyncdispatch, httpclient]

proc head(url: string): Future[string] {.async.} =
  let client = newAsyncHttpClient()
  try:
    let body = await client.getContent(url)
    result = body[0 ..< min(64, body.len)]
  finally:
    client.close()

proc main() {.async.} =
  let a = head("https://example.com")
  let b = head("https://example.org")
  let both = await all(a, b)        # Future[array[2, string]], runs concurrently
  echo both[0].len, " ", both[1].len

  let slow = head("https://example.com")
  if not await withTimeout(slow, 500):
    echo "timed out after 500ms"

waitFor main()
```

`all` starts nothing by itself: `head(...)` returns a future that is already scheduled, and `all` waits on both. `withTimeout` takes milliseconds and returns `Future[bool]`. A future nobody awaits is cancelled only when it is garbage collected, so fire-and-forget needs `asyncCheck` (which reports the exception at exit) rather than a bare call. Rules that prevent the usual incident:

| Symptom | Cause | Fix |
|---|---|---|
| every request stalls at once, CPU idle | blocking `readFile`, `sleep`, `execProcess` or a sync DB driver inside an `{.async.}` proc | move it to `taskpools`, or use the async client for that service |
| `Future` never completes | an `await` on a future created but never scheduled, or an exception swallowed by a missing `try` | `asyncCheck` fire-and-forget work; wrap bodies in `try/except` and complete with `fail` |
| data race only under load | shared `ref`/`seq` across threads | `isolate`/`extract`, a lock, or `--mm:atomicArc` |
| `SIGSEGV` in `=destroy` under threads | non-atomic ARC on a shared ref | `--mm:atomicArc` or `--mm:yrc`; check with `--threads:on` tests |
| deadlock at shutdown | `joinThread` on a thread blocked on a channel that will never fill | bounded channels plus a close/quit message |

`chronos` is the alternative async stack (used by Status and the Nim Beacon chain work); it has its own `asyncdispatch`-shaped API and its own `Future`, and mixing the two in one binary is a bug. Pick one per project and keep the boundary at the process edge.

## Testing and CI

`std/unittest` is the in-language option and needs no dependency:

```nim
import std/unittest
import mypkg/wordcount

suite "wordCounts":
  test "counts case-insensitively":
    let c = wordCounts("The the THE")
    check c["the"] == 3

  test "punctuation is stripped at the edges":
    check wordCounts("end. end,")["end"] == 2

  test "empty input yields an empty table":
    check wordCounts("").len == 0
```

Run it as `nim c -r tests/twordcount.nim`. `nimble test` compiles and runs every `tests/t*.nim` when the `.nimble` has no custom `test` task, and exit status is non-zero on failure, which is all CI needs.

A `.nimble` with an explicit task, because the default is too implicit for a release gate:

```nim
version  = "0.3.0"
srcDir   = "src"
bin      = @["wordcount"]
requires = @["cligen >= 1.6.0"]

task test, "run the suite in debug, release and danger":
  for flags in ["", "-d:release", "-d:danger"]:
    exec "nim c -r --mm:orc --hints:off " & flags & " tests/twordcount.nim"
```

The CI checklist that catches Nim-specific failures: build with `--styleCheck:error`; run `nim check` on every module; run the suite in debug and in `-d:release`; run at least one test binary under `--mm:arc` as well as ORC; keep `--overflowChecks:on` in the test build; and pin the compiler version in the CI image, because a defect that only appears on one patch release (the `lent` regression fixed in 2.4.4, for example) is otherwise indistinguishable from your own bug.

## Interop and FFI

C is the native interface, and importing a function is a pragma rather than a binding file:

```nim
{.push header: "<math.h>".}
proc sqrt(x: cdouble): cdouble {.importc, cdecl.}
{.pop.}

proc strlen(s: cstring): csize_t {.importc, header: "<string.h>", cdecl.}
let n = strlen("hello")            # 5
```

`{.header.}` avoids declaring the prototype in generated C, which is what you want for a system header. `{.cdecl.}` is the calling convention and is required on Windows (`{.stdcall.}` and `{.thiscall.}` exist for the others), `{.varargs.}` for printf-shaped functions, `{.incompleteStruct.}` for an opaque C struct, `{.bycopy.}`/`{.byref.}` for struct passing rules, `{.nodecl.}` when you provide the implementation yourself.

Declaring a struct C owns (`{.importc: "struct timespec", header: "<time.h>", bycopy.}` on an `object` whose fields mirror the C layout) and exporting Nim back to C:

```nim
proc add*(a, b: cint): cint {.exportc, dynlib.} = a + b

# a callback C will call: keep the Nim closure referenced yourself
var on_event*: proc (code: cint) {.cdecl.}
```

Three rules prevent nearly every FFI crash. A `cstring` borrowed from a Nim `string` is valid only while that `string` is alive and unmoved, so if C stores the pointer, allocate with `alloc0` and free it yourself. Never let a Nim exception unwind into C: catch at the boundary and return an error code. A `{.cdecl.}` callback that captures a closure needs the closure kept referenced from Nim, or it is freed while C holds the pointer.

Objective-C is available through `nim objc`, C++ through `nim cpp` with `{.importcpp.}` and `{.header.}`, and raw glue through emit and linker pragmas:

```nim
{.emit: """/* C or C++ injected verbatim into the generated source */""".}
{.compile: "vendor/fastpath.c".}      # compiled and linked into the build
{.passC: "-Ivendor/include".}
{.passL: "-Lvendor/lib -lfastpath".}
```

`{.emit.}` is the escape hatch and the thing most likely to break when codegen changes: keep emitted blocks small, behind a proc, and test them on the compiler version you ship.

## Ecosystem and libraries

The stdlib is broader than people expect, and it is the part with a stability promise. Reach for it first:

| Need | Stdlib | Notes |
|---|---|---|
| JSON | `std/json` | `%*` macro for literals, `{}` for nil-safe lookup, `parseFile` raises `JsonParsingError` |
| HTTP client | `std/httpclient` | blocking; `std/asynchttpserver` for the server side is deliberately minimal |
| CLI parsing | `std/parseopt` | no help generation; `cligen` and `docopt` add it |
| Time | `std/times` | `Duration`, `DateTime`, `parse`/`format` with a format string |
| Crypto primitives | `std/checksums` (`sha1`, `md5`), `std/base64`, `std/sysrand` | hashing and random bytes only; the `std/sha1` and `std/md5` shims are deprecated in favour of `std/checksums` |
| TLS | `std/net` + `std/openssl` | `SslContext` with `CVerifyPeer`; needs OpenSSL headers at build time |
| SQL | `db_connector` (nimble) | drivers per engine; the `sql` literal is compile-time checked |
| Files and paths | `std/os`, `std/paths`, `std/dirs` | `paths` is the newer, typed API |

Third-party, grouped by what you would actually ship in 2026:

| Domain | Package | Position |
|---|---|---|
| Web framework | `jester` | routing macro, mature, sync handlers; the default choice for small services |
| Web framework | `prologue` | middleware, async handlers, more structure; good for larger APIs |
| Frontend | `karax` | VDOM in Nim, compiles with `nim js`; `nimx` for a native canvas UI |
| ORM | `norm` | models as objects, migrations; thin over `db_connector` |
| Postgres | `asyncpg` | async driver, works with `asyncdispatch` |
| Async runtime | `chronos` | alternative to `asyncdispatch`, used by Status |
| CPU parallelism | `taskpools` | worker pool, `FlowVar`, maintained by the Nim team |
| Python interop | `nimpy` | call Python from Nim and export Nim to Python |
| Numerics | `arraymancer` | tensors and ND arrays on the CPU |
| CLI | `cligen` | generates the parser, help and `--help` from a proc signature |

The maturity question is the real one, because most packages have one or two maintainers. Before adopting: check the last commit date, whether it builds on the compiler version in your `nimble` file, whether it has tests that run in CI, and whether it depends on something with a C library you will have to ship. `nimble search <term>` lists candidates with their descriptions; `nimble dump` shows what your project actually resolved to, which is the file to paste into a bug report.

Pin versions in the `.nimble` (`requires = @["jester >= 0.6.0", "norm >= 2.0.0"]`) and record the compiler version in the CI image, because the language still moves: 2.x changed the default memory model, made threads on by default, and renamed enough stdlib surface that a two-year-old tutorial will not compile.

## Where it hurts at scale

Nim scales down beautifully and out with friction. The specific pains, in the order teams hit them:

- Compile times grow with generic instantiation and macro expansion, not with line count, so a macro-heavy codebase can take minutes. `--ic:on` (2.4) parallelises this across processes, but macros using global `.compileTime` variables need patching first.
- The ecosystem is small. HTTP is Jester or Prologue, ORM is `norm`, async Postgres is `asyncpg`, UI is `nimx` or Karax, each maintained by one or two people, so budget for reading the source.
- Binary size and startup are excellent, which is why embedded, CLI and edge deployments fit best: a `-d:release --opt:size` hello-world is tens of kilobytes.

## Security

- SQL built by interpolation is the classic Nim web breach. Use the `sql` literal with bound parameters (`db.exec(sql"SELECT ... WHERE id = ?", id)`) and whitelist any table or column name.
- `osproc` with a shell string, or `poEvalCommand`, is command injection. Use `startProcess` with an explicit argument sequence and `poUsePath`, and never pass user input through a shell.
- Path traversal: `readFile(base / userPath)` lets `../` escape. Normalise with `std/paths`, reject absolute paths and `..`, and check the resolved prefix before opening.
- `std/random` after `randomize()` is a PRNG, not a CSPRNG. Tokens and nonces come from `std/sysrand`. Rendering user data into HTML with `%` or concatenation is XSS: use a template engine that escapes by context.
- `-d:danger` or `{.push checks:off.}` in production removes bounds and overflow checks on data that may be hostile. Keep checks on at the parse boundary and scope any disabling to proven-internal loops.
- TLS verification off (`CVerifyNone` in an `SslContext`, or an unverified `HttpClient`) accepts any certificate. Use `CVerifyPeer` and pin a CA bundle instead of disabling verification to make a test pass.
- A `cstring` from a temporary `string` handed to C that stores the pointer is a use-after-free that reads as a data leak or a crash. Keep the owner alive as long as C holds the pointer, or copy into a buffer you own.

## Style and conventions

The compiler can enforce most of this, which is why it is worth deciding once:

- Types and enums are `PascalCase` (`UserId`, `Role`); procs, fields, locals and modules are `camelCase` (`wordCounts`, `paramStr`); constants are `camelCase` (`defaultPort`), following the naming rules in the style guide even though parts of the stdlib predate them.
- Nim's identifier rules are case-insensitive after the first character and ignore underscores: `fooBar`, `foobar` and `foo_bar` are one symbol, but `FooBar` is a different one. That is why `--styleCheck:error` exists, and why it belongs in CI rather than in a document.
- Export deliberately: `*` on the public surface, nothing else. A module with everything exported has no interface.
- Document with `##` doc comments on exported symbols; `nim doc --project` then produces real HTML, and `runnableExamples:` blocks are compiled and run as tests.
- One module, one concern, named after the concern. `src/mypkg/parse.nim` is `mypkg/parse`; do not add a `utils.nim`.
- Imports are explicit and grouped: `std/` first, then third-party, then project modules. `import std/[os, strutils]` is the house style; `include` is for splitting one module's body and nothing else.

A module that states its error policy at the top, which is the cheapest review aid in the language. The module's own `##` header sits above the imports and is what `nim doc` renders as the front page; the per-proc `##` below is what a caller sees on hover:

```nim
import std/[strutils, tables]

{.push raises: [ValueError].}

proc parseConfig*(path: string): Table[string, string] =
  ## Read `path` and return its `key = value` pairs.
  ##
  ## Raises `ValueError` naming the offending line, never a `Defect`.
  result = initTable[string, string]()
  for line in readFile(path).splitLines():
    let s = line.strip()
    if s.len == 0 or s[0] == '#': continue
    let kv = s.split('=', maxsplit = 1)
    if kv.len != 2:
      raise newException(ValueError, "malformed line: " & s)
    result[kv[0].strip()] = kv[1].strip()

{.pop.}
```

`{.push raises: [ValueError].}` applies to everything until `{.pop.}`, so the effect is checked once at the module boundary instead of argued about per proc. Error-handling policy worth writing down: exceptions for I/O and programmer errors, `Option[T]` for absence, and `Result[T, E]` (the `results` package) only where callers compose many fallible steps and the exceptions would be noise. Pick one for the whole codebase.

The formatting side is `nimpretty --maxLineLen:100` in place, plus a `config.nims` that carries the same flags CI uses, so a local build and a CI build cannot disagree. `nimpretty` does not reflow expressions the way `gofmt` does; it normalises spacing and indentation and leaves your line breaks alone, which is why teams settle the layout question by hand once.

## Review checklist

1. Every `ref object` dereference is guarded, or the type was changed to a value `object` / `Option[T]`.
2. `raises` sets are honest; no `except CatchableError: discard` without logging and a comment.
3. Arithmetic on external input cannot overflow silently; tests run with `--overflowChecks:on`, and `--styleCheck:error` is clean.
4. `nim check` and `nimpretty` are clean, and no `--gc:` flags remain in the build config.
5. Containers are reserved before fill loops; no `seq` copy inside a hot loop.
6. `string` values converted to `cstring` outlive the C call, and no `addr s[i]` survives a mutation of `s`.
7. Threads share nothing mutable without locks, `std/isolation`, or `--mm:atomicArc`/`--mm:yrc`.
8. `asyncdispatch` code contains no blocking calls; CPU work is on a task pool.
9. Tests exist under `tests/`, are wired into the `.nimble` `test` task, and pass in `-d:release` as well as debug.
10. No SQL, shell or HTML string built from user input; parameters and escaping are used instead.
11. Exported procs have doc comments, and `nim doc --project` builds without warnings.
12. Any custom lifetime hook set is complete (`=destroy`, `=wasMoved`, `=copy`, `=sink`, `=dup`) and covered by a test that copies, moves and drops the value. The compiler version is pinned in CI and the memory model the release build uses is the one the benchmarks used.

## Primary sources and version checks

- [Nim Manual](https://nim-lang.org/docs/manual.html)
- [Nim Compiler User Guide](https://nim-lang.org/docs/nimc.html)
- [Nim Destructors and Move Semantics](https://nim-lang.org/docs/destructors.html)
- [Nim Experimental Features](https://nim-lang.org/docs/manual_experimental.html)
- [NimScript Reference](https://nim-lang.org/docs/nimscript.html)
- [Nim Blog and Release Announcements](https://nim-lang.org/blog.html)
- [Nim Releases on GitHub](https://github.com/nim-lang/Nim/releases)
- [Nim Install and Version Archive](https://nim-lang.org/install.html)
