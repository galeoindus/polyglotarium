# Smalltalk

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Pure OOP: everything is an object and every operation is a message send; single inheritance plus traits; dynamically typed, no declared types anywhere |
| Runtime or VM | A live image running on a bytecode VM (Cog/Spur JIT in Pharo and Squeak); the image carries program *and* state across restarts |
| Image model | Source is compiled into the image; the image is the artefact you deploy, together with the VM and the `.changes` file |
| Package and build tool | Monticello packages plus Metacello baselines, stored in git as Tonel; `PharoLauncher` to create an image, Metacello to load into it |
| Test runner | SUnit (`TestCase` subclasses); `./pharo Pharo.image test "MyApp-Tests"` |
| Linter | Renraku rules, surfaced as editor hints and in the Critique Browser |
| Formatter | The Refactoring Browser formatter, built into the image (editor menu, `Format`) |
| Debugger | The in-image debugger that opens on any unhandled error, plus `self halt` |
| Profiler | `MessageTally spyOn:`, `TimeProfileBrowser`, and `timeToRun` for a single expression |
| Release cadence | Pharo ships roughly one major release a year (Pharo 14 is the current release; check pharo.org/download); Squeak ships on a slower cycle; GNU Smalltalk and VisualWorks are on long, quiet cycles |
| Where it is used | Research and teaching, Seaside web applications, Moose data and source analysis, Glamorous Toolkit (moldable development), long-lived financial systems on VisualWorks and GemStone/S |
| First appeared | Smalltalk-72 at Xerox PARC; the canonical Smalltalk-80 in 1980, ANSI-standardised as INCITS 319-1998 |

## Snapshot

Everything is an object and every operation is a message send, including control flow: `ifTrue:`, `whileTrue:` and `to:do:` are ordinary methods taking blocks, so there are no keywords for them and no operator precedence to learn beyond unary, then binary, then keyword. Types are not declared anywhere; an object's class decides what it answers, and an unexpected receiver produces `MessageNotUnderstood` at run time rather than a compile error.

Memory is fully automatic — Spur's scavenger plus a global mark-compact collector — so objects are never freed by hand and there is no `delete`. Concurrency is green threads inside one VM process: `fork`, `Semaphore`, `Monitor`, `SharedQueue`, with no shared-memory parallelism by default, so a busy loop starves everything at the same or lower priority. Recent VMs add thread support at the edges; assume green threads unless you have measured otherwise.

The program lives in an image. You edit, run and debug inside the same persistent object memory, and a deployment is that image plus the VM shipped together. That single design choice cascades into everything else in this file: there is no build step in the C sense, no separate debugger to attach, no `main`, and no clear line between "compile time" and "run time".

The trade is legibility for outsiders: reading the repository tells you what the classes say, not what the running image is actually executing. Every operational rule below exists to keep those two from drifting apart.

## Language tour

Message sends come in three shapes and precedence is fixed: unary first, then binary (all binary selectors are one level, left to right), then keyword. Parenthesise anything mixed.

```smalltalk
1 + 2 * 3                 "9, not 7 - both + and * are binary, evaluated left to right"
(1 + 2) * 3               "9"
2 raisedTo: 3 + 1         "16: keyword send wins, so it is 2 raisedTo: (3 + 1)"
-3 abs                    "3: unary binds tighter than binary"
```

Literals worth memorising:

| Form | Meaning |
|---|---|
| `#(1 2 3)` | literal array, read-only, elements are literals only |
| `#(1 2 #foo)` | literal array containing the symbol `#foo` |
| `{ 1. 2. 3 }` | run-time `Array`, mutable, elements are arbitrary expressions |
| `$a` | `Character` |
| `'text'` | `String`, immutable, `'` escaped by doubling |
| `#'quoted selector'` | symbol with non-identifier characters |
| `3/4` | exact `Fraction` |
| `3.14s2` | `ScaledDecimal` (exact, 2 decimal places) |

Blocks are closures and are the control-flow vocabulary: `[ :x | x * 2 ]`, `ifTrue:ifFalse:`, `whileTrue:`, `to:do:`, `detect:ifNone:`, `inject:into:`. A block with more than a few statements and no name is a smell; extract a method.

```smalltalk
"iteration vocabulary you should reach for before writing a loop"
1 to: 10 do: [ :i | Transcript showln: i ].
(1 to: 10) inject: 0 into: [ :sum :each | sum + each ].
#(3 1 2) asSortedCollection: [ :a :b | a <= b ].
dict keysAndValuesDo: [ :k :v | ... ].
```

Cascades send several messages to one receiver: `Transcript cr; show: 'x'; flush`. `yourself` returns the receiver after a cascade so an assignment takes the object, not the last message's answer.

`self` and `super` are the same object; `super` only changes where the lookup starts. There is no implicit receiver — every send names its receiver, which is why grep for a selector is a reliable way to find callers.

Class-side methods are ordinary methods on the metaclass. `MyClass new` is a send to `MyClass`; `MyClass class` is the metaclass. Class variables (`classVariableNames:`) are process-wide mutable state and are the single most common cause of test pollution — prefer an explicit registry you pass in.

Exceptions are ordinary objects and the handler is a block argument:

```smalltalk
[ InventoryItem sku: 'X' quantity: -1 price: 2 ] 
    on: Error 
    do: [ :ex | Transcript showln: 'rejected: ', ex messageText. nil ].

[ file readStreamDo: [ :s | s upToEnd ] ]
    on: FileDoesNotExist 
    do: [ :ex | ex return: '' ].
```

`on:do:` takes an exception class — or an `ExceptionSet` of several — plus the handler block that receives the signal as its argument; `ensure:` runs on every exit, `ifCurtailed:` only when the block is unwound by a signal, and `ex return: x` answers `x` from the protected block instead of unwinding to the sender. `retry` re-runs the protected block, `resume:` continues from the signal point — that last one is how the debugger's Proceed works, and it is the reason a `resume:` in production code can leave an object half-updated.

Define your own signals as `Error` subclasses and signal them with `signal:` plus an argument; a `MyDomainError new messageText: 'sku blank'; signal` is catchable, loggable and testable, where a bare `self error: 'sku blank'` is not.

## Project structure

```text
src/                              all source, Tonel format, committed to git
src/MyApp-Core/                   one folder per package
src/MyApp-Core/MyClass.class.st   one file per class
src/MyApp-Core/package.st         the package definition
src/MyApp-Tests/                  SUnit tests, always their own package
src/BaselineOfMyApp/              the baseline class, in a package of the same name
src/.properties                   { #format : #tonel }
.smalltalk.ston                   smalltalkCI configuration for CI
.github/workflows/ci.yml          runs smalltalkCI against .smalltalk.ston
```

A Tonel class file is plain text and diffs per class, which is the whole point:

```smalltalk
Class {
	#name : #InventoryItem,
	#superclass : #Object,
	#instVars : [ 'sku', 'quantity', 'unitPrice' ],
	#category : #'Warehouse-Core'
}

{ #category : #accessing }
InventoryItem >> sku [
	^ sku
]
```

The baseline must live in a package named exactly after its class (`BaselineOfMyApp` in package `BaselineOfMyApp`) — put it inside `MyApp-Core` and Metacello cannot resolve load order.

The three beginner mistakes, all of which lose work:

1. Keeping changes only in the image and the `.changes` file, so the work disappears with the image. Commit through Iceberg in Tonel format.
2. Committing `.image`/`.changes` into git, which stores a full memory dump instead of source — and, worse, stores credentials and customer data.
3. Treating `.smalltalk.ston` as decoration. It is what a CI run reads to know which image and which baseline to build; without it CI either does nothing or builds a different image than you tested.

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

Two operational notes that bite in production. `eval --save` writes the image to disk, so a CI step that loads a baseline must use `--save` or the next step sees an empty image. And `--no-quit` is what keeps a headless service alive after evaluating the start expression — without it the VM exits cleanly the moment the expression returns, which looks like an instant crash.

The toolchain is the thinnest part of this ecosystem and it is worth saying plainly: there is no batch linter and no batch formatter in the standard Pharo image, so a CI job cannot enforce style the way `gofmt` or `black` would. What it *can* enforce is the load and the test run — a build that fails on any `onWarningLog` output during the Metacello load, and a suite that fails on any `TestFailure` or `Error`. Style stays a review concern. If you need machine-checked rules, Renraku is loadable and exposes a programmatic API, so a small script can run the rules headless and emit a report; it is not the default path and the rule set is opinionated, which is why most teams run it over changed packages only.

Two more asymmetries worth knowing before you wire up CI. `eval --save` mutates the image file you hand it, so never point two jobs at the same `Pharo.image` — copy it per job or they race to overwrite the same artefact. And the CLI handlers (`test`, `st`, `eval`, `save`) are themselves loaded from packages, so a stripped-down image can be missing them entirely; `./pharo Pharo.image --help` lists what this particular image actually supports, which is faster than debugging a "command not found" in a 400-line CI log.

## The image and the live-debugging model

This is the part that has no analogue in file-based languages, and it is the reason Smalltalk teams are either very fast or very confused.

An image is a byte-for-byte snapshot of the entire object memory: every class, every method's bytecode, every open window, every global, every running process's stack. The VM is a small C program (Cog/Spur) that executes that memory and provides the JIT, the GC and the primitives. Booting is `mmap` plus jump into the interpreter — there is no class-loading phase and no initialisation order to get wrong, because everything was already initialised when the snapshot was taken.

Consequences, stated plainly:

- **There is no build.** "Compiling" is the compiler object turning a method's source into bytecode and installing it in a `MethodDictionary`. A syntax error is a dialog, not a build failure, and it appears in the editor as you type.
- **There is no attach.** An error opens the debugger on the live stack. Frames hold real objects; you can inspect them, send them messages, edit a method's source and press Proceed to re-run the frame with the new code.
- **A fix in the debugger is the running code.** That is a feature and a hazard: the image now differs from the repository, and nothing tells you so. Commit immediately, or you will debug a system whose source you cannot reproduce.
- **The image ages.** A long-lived image accumulates class versions, stale globals, monticello artefacts and memory fragmentation. Production images are rebuilt from a clean CI image plus a load script, never patched in place and re-saved by hand.
- **Startup state is whatever you snapshotted.** Open `Transcript` windows, a running `Delay`, a half-finished transaction — all of it comes back. Save the image from a quiet state.

The deployment artefact is a triple: `MyApp.image` (memory), `MyApp.changes` (sources and the change log), and the `pharo` VM binary. Mismatching a VM with an image produces either a refusal to boot or silent primitive failures; ship them as one unit and pin both.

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
- Return `self` from every setter and initialiser so setters chain and `new` returns the object, not the last assignment's value.
- Prefer `detect:ifNone:` to `detect:` when absence is legal; an exception for a normal case is a control-flow bug wearing a costume.

Before and after, the same intent written badly and then well:

```smalltalk
"before: 1-based loop, string concatenation, manual membership test"
| result |
result := ''.
1 to: items size do: [ :i |
    (items at: i) quantity > 0
        ifTrue: [ result := result , (items at: i) sku , ';' ] ].
^ result

"after: collection protocol, one stream, one pass"
| out |
out := WriteStream on: String new.
(items select: [ :each | each quantity > 0 ])
    do: [ :each | out nextPutAll: each sku; nextPut: $; ]
    separatedBy: [ ].
^ out contents
```

## Common tasks, with code

A complete, runnable slice: a value object and an aggregate. Load it into a fresh image and run the last line.

```smalltalk
Object subclass: #InventoryItem
    instanceVariableNames: 'sku quantity unitPrice'
    classVariableNames: ''
    package: 'Warehouse-Core'.

InventoryItem >> initialize
    super initialize.
    quantity := 0.
    unitPrice := 0.
    ^ self

InventoryItem class >> sku: aString quantity: anInteger price: aNumber
    ^ self new
        sku: aString;
        quantity: anInteger;
        unitPrice: aNumber;
        yourself

InventoryItem >> sku [ ^ sku ]
InventoryItem >> quantity [ ^ quantity ]
InventoryItem >> unitPrice [ ^ unitPrice ]

InventoryItem >> sku: aString [ sku := aString ]
InventoryItem >> quantity: anInteger [ quantity := anInteger ]
InventoryItem >> unitPrice: aNumber [ unitPrice := aNumber ]

InventoryItem >> increaseBy: anInteger
    quantity := quantity + anInteger.
    ^ self

InventoryItem >> value
    ^ unitPrice * quantity

InventoryItem >> = other
    ^ self class = other class and: [ self sku = other sku ]

InventoryItem >> hash
    ^ self sku hash

InventoryItem >> printOn: aStream
    super printOn: aStream.
    aStream
        nextPut: $(;
        nextPutAll: sku;
        nextPutAll: ' x';
        print: quantity;
        nextPut: $)
```

```smalltalk
Object subclass: #Warehouse
    instanceVariableNames: 'items'
    classVariableNames: ''
    package: 'Warehouse-Core'.

Warehouse >> initialize
    super initialize.
    items := Dictionary new.
    ^ self

Warehouse >> items [ ^ items ]

Warehouse >> add: anItem
    items at: anItem sku put: anItem.
    ^ anItem

Warehouse >> addSku: aString quantity: anInteger at: aNumber
    | item |
    item := items at: aString ifAbsent: [ nil ].
    item isNil
        ifTrue: [ item := InventoryItem sku: aString quantity: anInteger price: aNumber ]
        ifFalse: [ item increaseBy: anInteger ].
    ^ self add: item

Warehouse >> totalValue
    ^ items inject: 0 into: [ :sum :each | sum + each value ]
```

Run it headless: put the lines below in `warehouse.st`, then `./pharo Pharo.image st --quit warehouse.st`.

```smalltalk
| w |
w := Warehouse new.
w addSku: 'A-1' quantity: 2 at: 3.
w addSku: 'A-1' quantity: 5 at: 3.
w addSku: 'B-2' quantity: 1 at: 10.
Transcript showln: w totalValue.                        "16"
Transcript showln: (w items at: 'A-1') quantity.        "7"
Transcript showln: (w items at: 'B-2').                 "an InventoryItem(B-2 x1)"
Smalltalk snapshot: false andQuit: true
```

Three notes on the code above. The class-creation expression (`Object subclass: #InventoryItem instanceVariableNames: ...`) is the *programmatic* form used in a script or a file-in; in the browser you use the class template and the same information ends up in the Tonel file. Do not mix both in one package — a class defined twice gives `MCMergeOrLoadWarning` on the next load, and the resolution dialog is where beginners lose an afternoon. Second, `printOn:` is what `Transcript show:`, the inspector and every log line call, so keep it short, total, and unable to raise on a partially initialised object. Third, `=` and `hash` above use `sku` alone: that is the identity of a line item in this domain, and if you later allow the same sku at two prices you must change both methods in the same commit, because a `Set` built before the change will not rehash itself.

The four you will write most often: `(NeoJSONReader on: s readStream) next` to parse JSON, `String streamContents: [ :s | (NeoJSONWriter on: s) nextPut: dict ]` to emit it, `'a/b.txt' asFileReference readStreamDo: [ :s | s upToEnd ]` to read a file, and `Smalltalk os environment at: 'DB_URL' ifAbsent: [ 'sqlite://local' ]` to read configuration.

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
| Test pollution from a class-side cache | order-dependent failures | reset the cache in `setUp` |
| Image saved with a dirty Transcript or a live `Delay` | a deployed service starts with a stray process or stale window | save from a clean image built by CI |

## Debugging

The debugger is the workflow, not a last resort: an unhandled error opens one on the live stack, and you can inspect every frame's `self`, arguments and temporaries, change a value, recompile a method and resume. There is no attach step — the program is already in the image.

- `self halt` in the method; `Halt once` inside a loop so it stops on the first iteration only.
- In the debugger, "Where" shows the whole stack including the non-error senders; the top frame of an error is rarely where the mistake is.
- `Transcript showln: value` for a quick trace, `Stdio stdout nextPutAll: ...; lf; flush` for headless runs.
- Inspect and explore from the debugger: every frame's `self`, arguments and temporaries are live objects you can send messages to, and "Restart" re-runs the frame after you recompile a method, which is how you test a fix without rebuilding state.
- `MessageTally spyOn: [ ... ]` profiles one process, `spyAllOn:` all of them; `TimeProfileBrowser` gives the same data with the source next to it. Run `Smalltalk garbageCollect` first, so the first measurement is not dominated by a collection cycle.
- `obj instVarNamed: 'x'` and `obj class allInstances` answer "what is this object, really" when a print string is misleading; `allInstances` also finds the object that is leaking.

The image is the program and the process at once, which changes the shape of debugging: there is no rebuild, so a fix applied in the debugger is the running code, and the only question is whether it survives into the repository. Anything you learn in a session and do not commit dies with the image, and a stack that looks impossible usually means the image is older than the source you are reading — check the loaded baseline before believing the trace.

A stack trace here is a list of message sends, each with receiver class and selector, so read it bottom-up for the intent and top-down for the mechanism. The three tells: `MessageNotUnderstood` naming a selector you just renamed means a stale sender left in another package; `MessageNotUnderstood` naming a class you are sure exists means the defining package is not loaded in this image (check the baseline, not the file); a wrong value that is always the previous test's value means class-variable or class-side-cache pollution, not a logic error.

Reproducing a production failure is the awkward part: the failing image is gone, and what you have is a stack dump in a log. Capture `e signalerContext printString` plus `Smalltalk version` and the loaded baseline list from the handler, then reproduce against that exact commit and that exact VM — a trace replayed on a newer image points at the wrong line.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `MessageNotUnderstood: Foo>>bar` | `Foo` has no method `bar` | check the spelling, the receiver's actual class, and whether the package is loaded |
| `doesNotUnderstand: #bar` | older dialect spelling of the same error | same |
| `KeyNotFound` / `key not found` | `at:` on a missing key | `at:ifAbsent:`, `at:ifAbsentPut:` |
| `SubscriptOutOfBounds: 0` | 1-based collection indexed from 0 | use `1` for the first element, `size` for the last |
| `Improper store into indexable object` | a value of the wrong width is being stored into a fixed-width indexable (`ByteArray`, `WordArray`, `Float64Array`) — e.g. a `Character` or a `String` into a `ByteArray` | convert first (`asByteArray`, `asString`); note that `at:put:` *past* `size` raises `SubscriptOutOfBounds`, not this |
| `Instances of Foo are not indexable` | `at:` on something that is not a collection | inspect the receiver; often a nil or a single object where a collection was expected |
| `BlockCannotReturn` | `^` in a block whose home method already returned | return a value from the block, not from the method |
| `ZeroDivide` | division by zero | guard the denominator |
| `Attempt to modify a read-only object` | mutating a literal array | `copy` it, or use a dynamic array literal |
| `TestFailure: ...` | SUnit assertion failed (`assert:`, `deny:`, `assert:equals:`) | read the expected/actual pair in the message |
| `FileDoesNotExist` | `FileReference`/`FileStream` on a missing path | check `exists`, and the working directory of the VM |
| `Error: primitive failed` | a VM primitive rejected its arguments (index, type) | the argument is wrong, not the VM; inspect the receiver |
| `Syntax Error: ... expected` | the method or workspace text does not parse; the caret marks the token | fix the fragment shown, often a missing `.` or an unclosed block |
| `Error: Instances of Character are not indexable` | string indexed as if it returned a collection | `aString at: i` gives a `Character`; use `asString` |
| `MCMergeOrLoadWarning` / `MetacelloMergeConflict` | two packages claim the same class or method definition | resolve in the Monticello browser, never "load anyway" |

## Performance

The cost is allocation and message sends. Every temporary object (`Point`, `Array`, an intermediate `String`) is heap memory the scavenger must clear, and a `do:` loop with three sends per element spends more time in dispatch and GC than in the work. A send to a polymorphic receiver costs a lookup that cannot be inlined, so a loop over `Collection` pays for the abstraction at every element. In the Cog JIT, a monomorphic send site is inlined into a machine-code stub, so megamorphic call sites — the same selector over five different classes — are where the dispatch cost actually appears.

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

The waste of time: hand-optimising `ifTrue:`/`ifFalse:` and manually inlining blocks. The compiler already inlines literal blocks, and the profile lands on allocation — the send that builds a collection you immediately throw away — not on the branch.

Two measured facts worth internalising, because they reverse the intuition from C: a `Dictionary` lookup is usually cheaper than an `Array` scan past ~8 elements because it avoids the linear `=`, and `String` concatenation in a loop is quadratic in a way that shows up as GC pressure long before it shows up as time — the profile says "scavenge", the cause is `,`.

## Testing and CI

SUnit is small and sufficient: `TestCase` subclasses, `setUp`/`tearDown`, `assert:`, `deny:`, `assert:equals:`, `assert:raises:`. Method names must start with `test` to be collected. Group tests in their own package so a baseline can load tests separately from production code.

```smalltalk
TestCase subclass: #InventoryItemTest
    instanceVariableNames: ''
    classVariableNames: ''
    package: 'Warehouse-Tests'.

InventoryItemTest >> testValueMultipliesPriceByQuantity
    self assert: (InventoryItem sku: 'X' quantity: 3 price: 2) value equals: 6

```

```bash
# local, with a JUnit file CI can read
./pharo Pharo.image test --junit-xml-output --fail-on-failure "Warehouse-Tests"

# a specific class
./pharo Pharo.image test --fail-on-failure "Warehouse-Tests.InventoryItemTest"
```

`.smalltalk.ston` is the CI contract — image, baseline, packages, and the test target:

```yaml
SmalltalkCISpec {
  #loading : [ SCIMetacelloLoadSpec { #baseline : 'Warehouse', #directory : 'src', #platforms : [ #pharo ] } ],
  #testing : { #packages : [ 'Warehouse-Tests' ] }
}
```

Two CI habits that pay for themselves: build the image from a pinned Pharo release URL rather than `stable`, so a green build is reproducible a year later; and fail the build on any `onWarningLog` output during the load, because a deprecation that logs today is an error after the next image upgrade. Run the suite twice in one job when you have class-side caches — the second run catches the pollution the first one created.

## Ecosystem and dialects

Dialects are not interchangeable, and picking the wrong one is the most expensive decision in a Smalltalk project.

| Dialect | Status | Use it when |
|---|---|---|
| Pharo | Actively developed, roughly annual major releases | new development, tooling-heavy work, Seaside, Glamorous Toolkit, research |
| Squeak | Actively maintained, slower cycle | education, Etoys, research where the Squeak community's libraries matter |
| Cuis Smalltalk | Small, actively developed, minimal image | you want a readable, small system to learn from or to build on |
| GNU Smalltalk | Dormant (last release 3.2.5, 2011) | a scripted, file-based Smalltalk with no image — legacy only |
| VisualWorks | Commercial (Cincom), long-lived | existing enterprise systems; expect commercial support contracts |
| GemStone/S 64 | Commercial (GemTalk) | multi-hundred-GB shared object memory, transactional persistence, Seaside at scale |
| VA Smalltalk | Commercial (Instantiations) | Windows-centric enterprise systems with a strong GUI heritage |
| Dolphin Smalltalk | Commercial, Windows | native Windows desktop applications |

Library ecosystems differ accordingly. Pharo has Seaside (web), NeoJSON/STON (serialisation), Zinc/`ZnClient` (HTTP), SQLite3 and P3/PG (databases), Roassal (visualisation), Moose (source and data analysis), TaskIt (concurrency), and Iceberg (git). Squeak shares a lot of that history but diverges. GemStone adds `GsTransaction`, `GsQuery`, and a persistent `SymbolDictionary` — code that assumes Pharo's `FileReference` will not port.

Portability rule: the language core (messages, blocks, collections, exceptions, `TestCase`) is near-identical across dialects; everything above it — file APIs, HTTP clients, package loading, UI — is dialect-specific. Keep it behind your own facade class so a port is one file.

## Security

- `perform:` or `Smalltalk compiler evaluate:` on text that came from outside the program is arbitrary code execution, because the image *is* a compiler. Whitelist selectors explicitly, and never evaluate user input.
- Deserialising untrusted data with `Object readFrom:`, `ReferenceStream` or `Fuel` reconstructs arbitrary classes and can run their `readFrom:` methods. Use JSON or STON against a fixed schema, or a class whitelist.
- In Seaside, `html html: userInput` emits raw markup — stored XSS. Use `html text:` so the framework escapes it.
- Building SQL by concatenation (with Glorp or a raw driver) gives injection. Use bound parameters and never interpolate identifiers.
- The `.image` and `.changes` files are a full memory dump: credentials, session tokens and customer data live in them. Never commit an image, and read secrets from the environment at startup.
- Exposing a debug-capable image (remote debugger, TelePharo, an interactive CLI) on a network interface is remote code execution by design. Run headless, on localhost only, with no remote tooling.
- `Random` is a plain PRNG. Use the platform CSPRNG (read `/dev/urandom`, or `BCryptGenRandom` on Windows) for tokens, session ids and password resets.
- Paths built from user input through `FileReference`/`File named:` allow traversal. Resolve the path and confirm its parent is the directory you intended.
- `ZnClient` accepts any certificate unless configured otherwise. Set the verify mode and a CA store explicitly on outbound calls, or a MITM proxy sees every request.

## Where it hurts at scale

Smalltalk's scaling story is different from the one you expect from a threaded server, and the failures are structural rather than tunable.

- **One image is one OS process.** Pharo's processes are green threads; there is no shared-memory parallelism in the default VM, so a CPU-bound workload uses one core per image. Scale out with N images behind a load balancer and make them stateless — or move the state to a database. Do not plan on "just adding threads".
- **Startup is fast, warm-up is not.** A cold image serves the first requests slowly while the JIT compiles hot methods; keep a warm-up script in the deploy and a readiness check that runs a real query.
- **Refactoring across packages needs the image.** A rename across a repository that is only half loaded compiles in CI and breaks in the IDE, because the IDE's refactoring saw senders CI never loaded. Load the full baseline first.
- **Source control is per-class, not per-module.** Tonel gives readable diffs but no cross-file check: a class rename is a directory rename, a `#name` change and every sender, and git will not tell you what you missed. The compiler will, at run time, as `MessageNotUnderstood`.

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
13. Every new package has a category and every new method has a category; the baseline loads it in the right order.
14. The `.changes` file and VM version are pinned alongside the image in the deploy artefact.
15. FFI signatures match the C header exactly, and external buffers are sized and kept referenced.

## History and versions

Smalltalk-72 and Smalltalk-76 were Xerox PARC research systems; Smalltalk-80 (1980, documented in the "blue book", *Smalltalk-80: The Language and its Implementation*, 1983) is the design everything since inherits — message sends, blocks, the image, the browser. ANSI standardised it as INCITS 319-1998, which is why `TestCase`, `Dictionary` and `Stream` protocol look the same across dialects forty years later.

Squeak began at Apple in 1996, moved through Disney and into the open-source community, and is the ancestor of Pharo. Pharo forked from Squeak in 2008 with a stated goal of a clean, tooling-first image; Pharo 1.0 shipped in 2010 and the project has shipped roughly one major release a year since, with Pharo 12 in 2024 — check the current release before pinning a download URL.

Version-sensitive things to check per project rather than assume: the image/VM pairing (Pharo 11 and later need a matching Cog/Spur VM, and a newer image on an older VM fails at boot with a version mismatch); `Zinc` and `NeoJSON` now in the core image, so a load script that works on 12 fails on 9; `FileReference` replacing the older `FileDirectory` API that Squeak tutorials still use; `assert:equals:` being Pharo/Squeak SUnit where older SUnit has only `assert:description:`; and Tonel versus `.mcz`, where Monticello still loads but only Tonel diffs in git.

## Style and conventions

Smalltalk has no keywords to hide behind, so the selector *is* the documentation and the style guide is mostly about selector grammar. A keyword selector reads as a sentence with its arguments in place: `addSku:quantity:at:` says what it does at the call site, `setSkuQtyPrice:` does not. Argument names go inside the selector, never abbreviated to single letters beyond the conventional `aString`, `anInteger`, `aCollection`, `aBlock`.

| Selector shape | Convention | Example |
|---|---|---|
| Getter | same name as the instance variable, no `get` prefix | `quantity` |
| Setter | `name:` answering `self` | `quantity: anInteger` |
| Predicate | `is`/`has`/`can`/`should` prefix, answer a `Boolean` | `isExpired`, `hasStock` |
| Conversion | `as` prefix, answers a new object | `asByteArray`, `asSortedCollection` |
| Enumeration | `do:`, `collect:`, `select:` and friends, never a hand-rolled loop | `items inject: 0 into: aBlock` |
| Construction | class-side `key:value:` answering a configured instance | `InventoryItem sku:quantity:price:` |
| Testing | `test` prefix, one behaviour per method | `testTotalValueSumsLineItems` |

Method categories are the table of contents of a class in the browser, and in Tonel they become `{ #category : #accessing }` lines in the file, so they are also what a reviewer sees in the diff. Four categories cover most classes: `accessing`, `operations`, `printing`, `private`. Put genuinely internal methods in `private` — it is a naming convention with no enforcement, which is exactly why a reviewer can trust it to mean "do not call this from another package".

Packages carry a prefix and a layer: `Warehouse-Core`, `Warehouse-Persistence`, `Warehouse-Tests`. The suffix `-Tests` is not decoration: a Metacello baseline loads `Core` into production images and `Tests` only into CI images, and that split is what keeps SUnit out of the deployed memory.

Formatting is mechanical — run the Refactoring Browser formatter (editor menu, `Format`, or `Cmd-Shift-F` depending on your keymap) and commit the result. House settings that survive contact with a team: tabs for indentation (the browser's default), 100 columns, one blank line between methods, no trailing whitespace. Comments are double-quoted and explain *why*; a comment that restates the selector is noise in a language where the selector already reads as a sentence.

```smalltalk
"before: abbreviations, a boolean flag parameter, no category discipline"
InventoryItem >> upd: q p: pr f: b
    quantity := q.
    unitPrice := pr.
    b ifTrue: [ quantity := 0 ].
    ^ self

"after: intent in the selector, one operation per method, early return"
InventoryItem >> quantity: anInteger
    quantity := anInteger.
    ^ self

InventoryItem >> unitPrice: aNumber
    unitPrice := aNumber.
    ^ self

InventoryItem >> clearStock
    ^ self quantity: 0
```

Two habits that keep the image honest. First, use `ifTrue:`/`ifFalse:` blocks for conditions and never `&`/`|` on booleans — `&` evaluates both sides and does not short-circuit, so `index <= size & (self at: index) isEmpty` raises on the boundary. Second, prefer an early return over nesting: `self items ifEmpty: [ ^ 0 ]` then the body flat, rather than four levels of `ifFalse:`.

Tests get the same treatment: `testValueMultipliesPriceByQuantity` rather than `testValue`, `setUp` creating only what the test needs, and no shared mutable fixture across tests — a class variable in a test class is how a suite becomes order-dependent.

## Interop and FFI

Smalltalk talks to the outside world over four boundaries, and they cost very differently. In order of preference: a serialisation boundary (JSON, STON, protobuf) over a socket or HTTP; a database driver (`P3`, `SQLite3`, `PG`); a subprocess with a text protocol; and native FFI, which is last because a bug there is a VM crash rather than an exception.

The serialisation boundary is the one you should reach for. `NeoJSON` and `STON` both round-trip through `Stream`, so a service call is a few lines and no FFI:

```smalltalk
| client response |
client := ZnClient new
    url: 'https://api.example.com/items';
    accept: ZnMimeType applicationJson;
    yourself.
response := NeoJSONReader fromString: client get.
^ response at: 'items' ifAbsent: [ #() ]
```

FFI is for a library that has no HTTP face: a crypto primitive, a hardware SDK, a legacy C++ core. In Pharo the shape is a `FFILibrary` subclass per shared object, with the module name per platform and one method per C function:

```smalltalk
FFILibrary subclass: #LibC
    instanceVariableNames: ''
    classVariableNames: ''
    package: 'Warehouse-FFI'.

LibC class >> uniqueInstance
    ^ self new

LibC >> unixModuleName [ ^ 'libc.so.6' ]
LibC >> macModuleName  [ ^ '/usr/lib/libc.dylib' ]
LibC >> win32ModuleName [ ^ 'msvcrt.dll' ]

LibC >> strlen: aString
    ^ self ffiCall: #( size_t strlen(String aString) )

LibC >> getpid
    ^ self ffiCall: #( int getpid() )
```

Types in the signature are C types written as selectors of `ExternalType`: `char`, `int`, `long`, `size_t`, `float`, `double`, `void *`. A `String` argument marshals to `char *`; a `ByteArray` marshals to `void *`; an `ExternalAddress` is a raw pointer you own the lifetime of. Structs need a class:

```smalltalk
ExternalStructure subclass: #TimeVal
    instanceVariableNames: ''
    classVariableNames: ''
    package: 'Warehouse-FFI'.

TimeVal class >> fields
    ^ #( (tv_sec 'long') (tv_usec 'long') )

TimeVal class >> externalType
    ^ ExternalType struct: self
```

Four rules, each learned from a crash dump:

- **Keep a reference to every buffer you pass.** The GC does not know the C library holds a pointer into your `ByteArray`; a scavenge moves or frees it and the next C write corrupts memory. Assign the buffer to a temporary that is still live at the call.
- **`size_t` is 64-bit, `int` is not.** Declaring a length as `int` on a 64-bit VM truncates above 2 GB and, more often, misaligns the stack frame so the following argument is garbage.
- **Never free memory you did not allocate.** A pointer returned by `malloc` inside the library is freed by that library, or leaks; there is no `free` you should call on a `String` you passed in.
- **A segfault is not an exception.** The VM dies, writes a crash dump next to the image (`Pharo.crash.dmp` on Linux), and you read it with `gdb pharo Pharo.crash.dmp`. Reproduce with a minimal `eval` before touching the calling code.

For a subprocess, `LibC uniqueInstance` exposes the C `system`/`popen` family; check the actual methods in your image rather than trusting a tutorial, because the wrapper names have moved between releases. Whatever you use, capture stdout through a stream and set a timeout — a child that waits on stdin hangs the whole green-thread scheduler.

## Concurrency and processes

Pharo's concurrency is green threads inside one OS process: `Process` objects scheduled by `Processor` at fixed priorities, preempted only at message sends and loop back-edges. There is no shared-memory parallelism in the default VM, so a CPU-bound loop occupies one core and starves everything at or below its priority.

| Priority accessor | Rough value | Use for |
|---|---|---|
| `Processor lowestPriority` | 10 | idle housekeeping |
| `Processor userBackgroundPriority` | 20 | background work that must not disturb the UI |
| `Processor userSchedulingPriority` | 40 | default for `fork` |
| `Processor userInterruptPriority` | 60 | short interrupt handlers, never long work |
| `Processor timingPriority` | 80 | `Delay` and timers |

Exact numbers are an implementation detail of the image; read `Processor class` comments before depending on them. What matters is that a `[ ... ] forkAt: Processor userInterruptPriority` running a long loop stops the UI, the network and the `Delay` scheduler — the classic "the image froze" bug.

```smalltalk
"a worker process that survives an exception and cleans up"
[ [ true ] whileTrue: [
      | job |
      job := queue next.                 "blocks until an item arrives"
      [ self handle: job ] on: Error do: [ :ex | self log: ex ].
      Processor yield ] ]
    forkAt: Processor userBackgroundPriority
    named: 'warehouse-worker'.
```

Synchronisation primitives, in the order you should consider them:

- `Semaphore` — `wait`/`signal`, `critical:` for a mutual-exclusion block. Cheap and sufficient for most shared state.
- `Monitor` — reentrant mutual exclusion with `critical:`; use it when a guarded method calls another guarded method, because a plain `Semaphore` deadlocks on re-entry.
- `SharedQueue` — the right hand-off between a producer and a consumer; it blocks on `next` and never loses an item.
- `Mutex` and `Promise`/`TaskIt` — the higher-level layer; `[ ... ] future` gives you a value you can `await`, with the exception captured and re-signalled on the waiting side.

Two things bite in production. First, `Delay` only fires if some process yields to the scheduler, so `(Delay forSeconds: 5) wait` inside a tight loop with no sends can overshoot badly; put a `Processor yield` in hot loops. Second, an exception inside a forked block dies silently with the process unless you handle it — `fork` gives you no supervisor, so every long-lived process needs a top-level `on: Error do:` that logs and continues, plus an `ensure:` for cleanup.

For a timeout around a blocking call, `valueWithin:onTimeout:` is the standard tool and it terminates the forked process for you:

```smalltalk
[ self fetchRemote ] valueWithin: 5 seconds onTimeout: [ nil ]
```

Do not build your own timeout with a `Delay` and a shared flag; you will leak the process and the flag will race.

## A debugging session, step by step

A worked example, because the debugger workflow is the part that no other language teaches you.

The symptom: `Warehouse totalValue` returns 16 after three `addSku:` calls that should total 21.

1. Put a breakpoint where the wrong number is produced. In `Warehouse>>totalValue`, insert `self halt` before the `^`.
2. Run the snippet from a workspace. The debugger opens on the `halt`, with the receiver, `self` (the `Warehouse`), shown in the inspector pane.
3. Inspect `items` from the debugger's variable pane (right-click, `Inspect`). It is a `Dictionary` with **two** entries: `'A-1'` and `'B-2'`. Expected three.
4. Open the `'A-1'` entry and read `quantity`. It is 2, not 7 — so the second `addSku:` did not increase the existing item.
5. In the stack pane, click the `addSku:quantity:at:` frame. Its temporaries show `item` as `nil` on the second call, which means `items at: 'A-1' ifAbsent: [ nil ]` answered `nil` even though the key was present.
6. The tell: `at:ifAbsent:` on a `Dictionary` with a **nil value stored** answers `nil`, and the code cannot distinguish "absent" from "present with a nil value". Here the first call stored `nil` because `add:` answers `anItem` but `addSku:` was assigning `item := self add: item` in an earlier revision — the object went in, the answer was lost.
7. Fix the real cause, not the symptom: use `includesKey:` to test presence, and keep the value non-nil.

```smalltalk
Warehouse >> addSku: aString quantity: anInteger at: aNumber
    | item |
    item := (items includesKey: aString)
        ifTrue: [ items at: aString ]
        ifFalse: [ InventoryItem sku: aString quantity: 0 price: aNumber ].
    item increaseBy: anInteger.
    items at: aString put: item.
    ^ item
```

8. Press `Restart` on the `totalValue` frame after recompiling `addSku:`. The frame re-runs against the same live objects and now answers 21 — no need to rebuild the fixture.
9. `Proceed` out, then immediately commit through Iceberg. The image now differs from the repository, and that difference is the only thing standing between you and a reproducible build.
10. Add the regression test before you move on:

```smalltalk
WarehouseTest >> testAddingSameSkuAccumulatesQuantity
    | w |
    w := Warehouse new.
    w addSku: 'A-1' quantity: 2 at: 3.
    w addSku: 'A-1' quantity: 5 at: 3.
    self assert: (w items at: 'A-1') quantity equals: 7.
    self assert: w totalValue equals: 21
```

For a performance question rather than a correctness one, the same session starts with `MessageTally spyOn: [ ... ]` instead of `self halt`. The report is a tree of percentage, time, and message tally per method — read the **leaf** percentages, because the top of the tree is only your entry point. A 60% leaf in `Dictionary>>at:` with a slow `hash` means the fix is in your key object, not in the collection.

## Packaging and dependency management

Metacello is the dependency manager and a *baseline* is the manifest. The baseline is a class named `BaselineOf<Project>`, living in a package of exactly that name, with a `baseline:` method that declares packages, external dependencies and load groups.

```smalltalk
BaselineOf subclass: #BaselineOfWarehouse
    instanceVariableNames: ''
    classVariableNames: ''
    package: 'BaselineOfWarehouse'.

BaselineOfWarehouse >> baseline: spec
    <baseline>
    spec for: #common do: [
        spec
            configuration: 'NeoJSON';
            repository: 'github://svenvc/NeoJSON:master/repository'.

        spec
            package: 'Warehouse-Core';
            package: 'Warehouse-Persistence' with: [ spec requires: #('Warehouse-Core' 'NeoJSON') ];
            package: 'Warehouse-Tests' with: [ spec requires: #('Warehouse-Core') ].

        spec
            group: 'default' with: #('Warehouse-Core' 'Warehouse-Persistence');
            group: 'tests' with: #('Warehouse-Tests');
            group: 'deploy' with: #('default') ]
```

Load it with a group name, never with "everything":

```bash
# production image: no tests, no mocks
./pharo Pharo.image eval --save "Metacello new baseline: 'Warehouse'; repository: 'github://acme/warehouse:v1.4.2/src'; load: 'deploy'"

# CI image: production plus tests
./pharo Pharo.image eval --save "Metacello new baseline: 'Warehouse'; repository: 'tonel://./src'; load: 'tests'"
```

The tag in the repository URL (`:v1.4.2`) is the lockfile. Without a tag you get `master` at whatever commit it happened to be, and the bytecode you audited is not the bytecode you deploy. Tag every release, and record the tag in the deploy artefact next to the image.

Four rules that keep the graph sane:

- **The baseline package name must match the class name.** `BaselineOfWarehouse` in `Warehouse-Core` cannot be resolved for load order; Metacello loads the baseline package first and will not find it.
- **No cycles between packages.** `Core` must not require `Persistence`. If it does, the dependency is a class you have not extracted yet.
- **`requires:` is per package, `group:` is per audience.** Declaring the audience in groups (`deploy`, `tests`, `dev`) is what makes a CI image different from a production image without a second baseline.
- **A version method, not a moving target, for your own dependents.** If other projects load your baseline, add `BaselineOfWarehouse class >> version ^ '1.4.2'` so `Metacello new baseline: 'Warehouse'; repository: ...; version: '1.4.2'` resolves deterministically.

Iceberg is the git front end, and the one setting that matters is the format: **Tonel**, not `.mcz`. Tonel gives one file per class, per-method diffs, and a merge story; `.mcz` is a zip of a binary snapshot that git can only store, not merge. Set it once per repository (Iceberg repository settings, `src/.properties` with `{ #format : #tonel }`) and check it in, or a new contributor will produce a hundred binary blobs on their first commit.

The `.project` file and `.properties` are what make the checkout self-describing: keep both in `src/`, and a fresh clone can be loaded by a single `Metacello new baseline: ...; repository: 'tonel://./src'; load` with no manual package selection.

## Primary sources and version checks

- [GNU Smalltalk User's Guide](https://www.gnu.org/software/smalltalk/manual/)
- [Pharo documentation](https://pharo.org/documentation)
- [Pharo release notes and downloads](https://github.com/pharo-project/pharo/releases)
- [Squeak documentation](https://squeak.org/documentation/)
- [OpenSmalltalk virtual machine (Cog/Spur)](https://github.com/OpenSmalltalk/opensmalltalk-vm)
