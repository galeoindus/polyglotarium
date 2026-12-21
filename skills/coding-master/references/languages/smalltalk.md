# Smalltalk

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Pure OOP: everything is an object, everything happens by sending a message; single inheritance plus traits; dynamically typed, no declared types |
| Runtime or VM | Live image on a bytecode VM (Cog/Spur JIT in Pharo and Squeak); the image keeps program and state across restarts |
| Package and build tool | Monticello packages plus Metacello baselines, stored in git as Tonel; `PharoLauncher` to make an image, Metacello to load into it |
| Test runner | SUnit (`TestCase` subclasses); `./pharo Pharo.image test "MyApp-Tests"` |
| Linter | Renraku rules, surfaced as editor hints and in the Critique Browser |
| Formatter | The Refactoring Browser formatter built into the image (Format in the editor menu) |
| Debugger | The in-image debugger that opens on any unhandled error, plus `self halt` |
| Profiler | `MessageTally spyOn:`, `TimeProfileBrowser`, and `timeToRun` for a single expression |

## Snapshot

Everything is an object and every operation is a message send, including control flow: `ifTrue:`, `whileTrue:` and `to:do:` are ordinary methods taking blocks, so there are no keywords for them and no operator precedence to learn beyond unary, then binary, then keyword. Types are not declared anywhere; an object's class decides what it answers, and an unexpected receiver produces `MessageNotUnderstood` at run time rather than a compile error. Memory is fully automatic (Spur's scavenger plus a global mark-compact collector) — objects are never freed by hand, and there is no `delete`. Concurrency is green threads inside one VM process: `fork`, `Semaphore`, `Monitor`, `SharedQueue`, with no shared-memory parallelism by default, so a busy loop starves everything at the same or lower priority. The program lives in an image: you edit, run and debug inside the same persistent object memory, and a deployment is that image plus the VM shipped together. It is used today for research and teaching, Seaside web applications, Moose data and source analysis, Glamorous Toolkit (moldable development), and long-lived financial systems on VisualWorks and GemStone/S.

## Project structure

```
src/                              all source, Tonel format, committed to git
src/MyApp-Core/                   one folder per package
src/MyApp-Core/MyClass.class.st   one file per class
src/MyApp-Core/package.st         the package definition
src/MyApp-Tests/                  SUnit tests, always their own package
src/BaselineOfMyApp/              the baseline class, in a package of the same name
src/.properties                   { #format : #tonel }
.smalltalk.ston                   smalltalkCI configuration for CI
```

The baseline must live in a package named exactly after its class (`BaselineOfMyApp` in package `BaselineOfMyApp`) — put it inside `MyApp-Core` and Metacello cannot resolve load order.

The other two beginner mistakes: keeping changes only in the image and the `.changes` file, so the work disappears with the image; and committing `.image`/`.changes` into git, which stores a full memory dump instead of source. `.smalltalk.ston` is not optional decoration either — it is what a CI run reads to know which image and which baseline to build.

## Toolchain

```bash
# create an image: download a VM and a starter image pair
curl -L https://get.pharo.org/64/stable | bash    # leaves ./pharo, Pharo.image, Pharo.changes
PharoLauncher                                     # or: create and manage images in a GUI

# dependencies: a Metacello baseline, from git or from the working copy
./pharo Pharo.image eval --save "Metacello new baseline: 'MyApp'; repository: 'github://me/myapp:main/src'; load"
./pharo Pharo.image eval --save "Metacello new baseline: 'MyApp'; repository: 'tonel://./src'; load"

# build: save the loaded image under a name you deploy
./pharo Pharo.image save MyApp --delete-old

# run
./pharo MyApp.image eval --no-quit "MyApp start"
./pharo Pharo.image st --quit script.st
./pharo-ui Pharo.image                    # open the same image with the UI
./pharo Pharo.image --help                # list the command-line handlers this image has
# a script file ends by leaving the image without saving its state:
#   Smalltalk snapshot: false andQuit: true

# test
./pharo Pharo.image test --junit-xml-output "MyApp-Tests"
./pharo Pharo.image test --fail-on-failure "MyApp-Tests"   # non-zero exit for CI

# lint: no batch CLI in the standard image
#   World menu > Tools > Critique Browser   (Renraku rules over the image)

# format: editor menu > Format  (Refactoring Browser formatter)

# profile
./pharo Pharo.image eval "MessageTally spyOn: [ 1 to: 100000 do: [:i | i squared ] ]"
./pharo Pharo.image eval "[ 1 to: 1000000 do: [:i | i ] ] timeToRun"
```

```bash
# deploy: an image is only half the artefact, and the .changes file is the other half
ls MyApp.image MyApp.changes pharo
# the .changes file holds the source of every method the image compiled: ship it,
# or the deployed debugger has no source and no stack trace you can read
zip -r app.zip MyApp.image MyApp.changes pharo
```

## Idioms that matter

- Parenthesise arithmetic. All binary selectors are one precedence level, left to right, so `1 + 2 * 3` is 9, not 7.
- Override `=` and `hash` together. A class that defines `=` alone is invisible in a `Set` or as a `Dictionary` key.
- Collections are 1-based: `at: 1` is the first element and `at: size` the last. `at: 0` raises, it does not wrap.
- `^` inside a block returns from the *enclosing method*, not from the block. That is what makes `detect:` and `ifTrue:` feel like control flow, and it is what makes a stored block raise `BlockCannotReturn`.
- `nil` is a real object (`UndefinedObject`), so use `ifNil:`, `ifNotNil:` and `ifNil:ifNotNil:` rather than a nil test plus a message send.
- `#(1 2 3)` is a literal array and is read-only; `{ 1. 2. 3 }` builds a new `Array` at run time and is mutable.
- `select:` and `collect:` return new collections; `do:` is for side effects. Mutating a collection inside its own `do:` skips elements.
- Build strings with `WriteStream` and `nextPutAll:`, then `contents`; `,` copies both operands every time.
- `ensure:` is the `finally` and runs on every exit; `ifCurtailed:` runs only when the block is unwound by an exception. Put cleanup in `ensure:`.
- Method categories (`accessing`, `private`, `testing`) are naming convention only — there are no private methods. Instance variables are private; use accessors.
- `self halt` is the breakpoint, `Halt once` stops only the first time through a loop. Both must be gone before a commit.
- `yourself` returns the receiver after a cascade: `x := MyClass new name: 'a'; yourself` — without it the assignment takes the last message's answer.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| `MessageNotUnderstood` after a rename | error names the selector and receiver class, and a sender still uses the old selector | browse senders of the old selector; the image keeps stale callers |
| `MessageNotUnderstood` on a class you know exists | the package that defines the method is not loaded in this image | check the loaded baseline, not the source file |
| `=` without `hash` | objects vanish from `Set`/`Dictionary`, `includes:` returns false | override both, and derive `hash` from the same fields |
| Mutating a collection while iterating it | elements skipped silently, or `SubscriptOutOfBounds` | iterate over `self copy`, or collect then remove |
| Missing key read with `at:` | `KeyNotFound` error, or a nil that poisons everything downstream | `at:ifAbsent:`, `at:ifAbsentPut:` |
| Work never exported from the image | source exists only in `.changes`, lost with the image | commit through Iceberg in Tonel format |
| Class variables as shared mutable state | tests pass alone and fail together; state leaks between runs | instance state, or an explicit registry passed in |
| Block holding `self` in a long-lived object | memory never released, one object pins a whole graph | weak references, or clear the block in `ensure:` |
| Literal array mutated | `Attempt to modify a read-only object` | `#(1 2 3) copy`, or use `{ }` |
| Precedence mistake | arithmetic silently wrong, no error | parenthesise every mixed binary expression |
| `fork` plus shared state | interleaved `Transcript` output, lost updates | `Semaphore`/`Mutex`, or a `SharedQueue` between processes |
| `Transcript` used as a log | slow, unbounded memory, output lost on restart | a file or `Stdio stdout` stream, Transcript only in development |
| Deep recursion instead of a loop | VM stack overflow, image dies | `to:do:`, `whileTrue:`, explicit accumulator |
| `String` built with `,` in a loop | quadratic time on large inputs | `WriteStream` |
| `perform:` with an external selector | arbitrary message send from data | whitelist the selectors allowed |
| `printString` relied on for output format | changes when `printOn:` changes | override `printOn:` and `displayString` deliberately |
| Float compared with `=` | equality never holds | compare with an epsilon |
| Test pollution from a class-side cache | order-dependent failures | reset the cache in `setUp` |

## Debugging

The debugger is the workflow, not a last resort: an unhandled error opens one on the live stack, and you can inspect every frame's `self`, arguments and temporaries, change a value, recompile a method and resume. There is no attach step — the program is already in the image.

- `self halt` in the method; `Halt once` inside a loop so it stops on the first iteration only.
- In the debugger, "Where" shows the whole stack including the non-error senders; the top frame of an error is rarely where the mistake is.
- `Transcript showln: value` for a quick trace, `Stdio stdout nextPutAll: ...; lf; flush` for headless runs.
- Browse senders and implementors of a selector from the System Browser — "why is this called" is one command, not a grep.
- Inspect and explore from the debugger: every frame's `self`, arguments and temporaries are live objects you can send messages to, and "Restart" re-runs the frame after you recompile a method, which is how you test a fix without rebuilding state.
- `MessageTally spyOn: [ ... ]` profiles one process, `spyAllOn:` all of them; `TimeProfileBrowser` gives the same data with the source next to it. Run `Smalltalk garbageCollect` first, so the first measurement is not dominated by a collection cycle.
- For a headless image, `./pharo MyApp.image eval "..."` reproduces the failing expression without the UI, and `--no-quit` keeps the image alive after it.
- `obj instVarNamed: 'x'` and `obj class allInstances` answer "what is this object, really" when a print string is misleading; `allInstances` also finds the object that is leaking.

The image is the program and the process at once, which changes the shape of debugging: there is no rebuild, so a fix applied in the debugger is the running code, and the only question is whether it survives into the repository. Anything you learn in a session and do not commit dies with the image, and a stack that looks impossible usually means the image is older than the source you are reading — check the loaded baseline before believing the trace.

A stack trace here is a list of message sends, each with receiver class and selector, so read it bottom-up for the intent and top-down for the mechanism. The three tells: `MessageNotUnderstood` naming a selector you just renamed means a stale sender left in another package; `MessageNotUnderstood` naming a class you are sure exists means the defining package is not loaded in this image (check the baseline, not the file); a wrong value that is always the previous test's value means class-variable or class-side-cache pollution, not a logic error.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `MessageNotUnderstood: Foo>>bar` | `Foo` has no method `bar` | check the spelling, the receiver's actual class, and whether the package is loaded |
| `doesNotUnderstand: #bar` | older dialect spelling of the same error | same |
| `KeyNotFound` / `key not found` | `at:` on a missing key | `at:ifAbsent:`, `at:ifAbsentPut:` |
| `SubscriptOutOfBounds: 0` | 1-based collection indexed from 0 | use `1` for the first element, `size` for the last |
| `Improper store into indexable object` | `at:put:` past the size of a fixed-size `String`/`ByteArray` | build a new one (`copyReplaceAll:`, `,`) instead of storing past `size` |
| `Instances of Foo are not indexable` | `at:` on something that is not a collection | inspect the receiver; often a nil or a single object where a collection was expected |
| `BlockCannotReturn` | `^` in a block whose home method already returned | return a value from the block, not from the method |
| `ZeroDivide` | division by zero | guard the denominator |
| `Attempt to modify a read-only object` | mutating a literal array | `copy` it, or use a dynamic array literal |
| `TestFailure: ...` | SUnit assertion failed (`assert:`, `deny:`, `assert:equals:`) | read the expected/actual pair in the message |
| `FileDoesNotExist` | `FileReference`/`FileStream` on a missing path | check `exists`, and the working directory of the VM |
| `Error: primitive failed` | a VM primitive rejected its arguments (index, type) | the argument is wrong, not the VM; inspect the receiver |
| `Syntax Error: ... expected` | the method or workspace text does not parse; the caret marks the token | fix the fragment shown, often a missing `.` or an unclosed block |
| `Error: Instances of Character are not indexable` | string indexed as if it returned a collection | `aString at: i` gives a `Character`; use `asString` |

## Performance

The cost is allocation and message sends. Every temporary object (`Point`, `Array`, an intermediate `String`) is heap memory the scavenger must clear, and a `do:` loop with three sends per element spends more time in dispatch and GC than in the work. A send to a polymorphic receiver costs a lookup that cannot be inlined, so a loop over `Collection` pays for the abstraction at every element.

Measure first:

- `MessageTally spyOn: [ ... ]` or `TimeProfileBrowser` for the call tree and the leaf methods, which is where the time actually is.
- `timeToRun` for a single expression, and `Smalltalk garbageCollect` before it so a collection cycle does not dominate.
- `Smalltalk vm statisticsReport` for GC counts and memory, to tell a dispatch problem from an allocation problem.
- Profile a release-like run, not a session with the debugger attached and the UI redrawing.

Wins, in order:

1. A better algorithm — the fastest loop is the one not run.
2. Remove allocation from the inner loop: reuse a buffer, hoist constant objects, stop building a collection you immediately throw away.
3. Replace `OrderedCollection add:` growth with `Array new: n` and an explicit index.
4. `to:do:` instead of `do:` plus a manual counter, so the iteration has no collection protocol in the path.
5. Build strings with `WriteStream`, never `,` in a loop.
6. Keep `hash` cheap and stable for anything used as a `Dictionary` key, and prefer `Set` over `Array includes:` for membership.
7. `ByteArray` for binary buffers instead of an `Array` of `Integer`, which allocates and boxes per byte.

The waste of time: hand-optimising `ifTrue:`/`ifFalse:` and manually inlining blocks. The compiler already inlines literal blocks, and the profile almost never lands on the branch — it lands on the allocation or the send that builds a collection you immediately throw away.

## Security

- `perform:` or `Smalltalk compiler evaluate:` on text that came from outside the program is arbitrary code execution, because the image *is* a compiler. Whitelist selectors explicitly, and never evaluate user input.
- Deserialising untrusted data with `Object readFrom:`, `ReferenceStream` or `Fuel` reconstructs arbitrary classes and can run their `readFrom:` methods. Use JSON or STON against a fixed schema, or a class whitelist.
- In Seaside, `html html: userInput` emits raw markup — stored XSS. Use `html text:` so the framework escapes it.
- Building SQL by concatenation (with Glorp or a raw driver) gives injection. Use bound parameters and never interpolate identifiers.
- The `.image` and `.changes` files are a full memory dump: credentials, session tokens and customer data live in them. Never commit an image, and read secrets from the environment at startup.
- Exposing a debug-capable image (remote debugger, TelePharo, an interactive CLI) on a network interface is remote code execution by design. Run headless, on localhost only, with no remote tooling.
- `Random` is a plain PRNG. Use the platform CSPRNG (read `/dev/urandom`, or `BCryptGenRandom` on Windows) for tokens, session ids and password resets.
- Paths built from user input through `FileReference`/`File named:` allow traversal. Resolve the path and confirm its parent is the directory you intended.

## Review checklist

1. Every override of `=` also overrides `hash`, and both use the same fields.
2. Every `at:` on external or computed keys has an `ifAbsent:` branch.
3. No mutation of a collection inside its own `do:`, `select:` or `collect:`.
4. Every block that is stored on an object is cleared or weak, so it cannot pin `self`.
5. Every cleanup path uses `ensure:`, not a trailing statement.
6. No `self halt`/`Halt once` left in the diff.
7. The change is committed to a repository in Tonel format, not only in the image.
8. Class variables and class-side caches are justified, resettable, and reset in `setUp`.
9. Collection indexes are 1-based and bounds are derived from `size`.
10. Mixed binary expressions are parenthesised.
11. No `perform:` or `evaluate:` on external input.
12. No `Transcript` logging in code that runs in production.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://www.gnu.org/software/smalltalk/manual/](https://www.gnu.org/software/smalltalk/manual/)
