# ActionScript

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Class-based, single-inheritance OO on an ECMAScript dialect; static types with opt-out (`*`, `dynamic` classes) and no generics except `Vector.<T>` |
| Runtime or VM | AVM2 (ActionScript Virtual Machine 2) inside Flash Player or Adobe AIR; AS1/AS2 ran on AVM1 and is a different language |
| Package and build tool | Apache Flex SDK `mxmlc`/`compc` driven by Ant, Maven Flexmojos, or `asconfigc`; Apache Royale compiles AS3 to JavaScript |
| Test runner | FlexUnit 4, run headless through its Ant task or from Flash Builder |
| Linter | No maintained linter — compiler `-strict` plus `-show-actionscript-warnings`; FlexPMD exists but is abandoned |
| Formatter | Flex Formatter (Eclipse plugin); otherwise convention only |
| Debugger | Flash Builder / FDT / IntelliJ with the debug Flash Player, `fdb` on the command line, `trace()` into `flashlog.txt` |
| Profiler | Flash Builder profiler and Adobe Scout; `flash.sampler` for in-app sampling |

## Snapshot

ActionScript 3 is statically typed and class-based, but the type system has escape hatches that change the failure mode rather than the speed: a `*`-typed variable, a `dynamic` class, or an `as` cast that yields `null` turns a compile error into a runtime `TypeError` on a line far from the cause. Memory is managed by AVM2's deferred reference counting plus mark-and-sweep, which means an object survives while anything strong points at it — a listener registered on a long-lived dispatcher, a running `Timer`, or a spot on the display list all count as roots. Execution is a single-threaded event loop driven by frames: `ENTER_FRAME`, `Timer`, and network callbacks all run on the render thread, so any loop that takes longer than the script timeout freezes the UI; ActionScript Workers (Flash Player 11.4 and AIR) are the only real threads and communicate by message, not shared objects. Code is compiled to a SWF by `mxmlc` and executed by the Flash Player or AIR runtime, or bundled into an AIR application — the compiler is a whole-program optimiser, so a missing class is a link-time error, not a runtime one. Flash Player reached end of life at the end of 2020, so today this is maintenance work: enterprise Flex dashboards, SCORM e-learning packages, kiosk and signage apps, and AIR desktop tools that still ship; new work either ports to HTML/JS or moves to Apache Royale, which keeps the AS3 language and emits JavaScript.

## Project structure

```
app/
  src/                                  " source root; folders must mirror package names
    Main.as                             " document class: entry point, one per SWF
    com/example/app/model/OrderModel.as " package com.example.app.model
    com/example/app/view/OrderView.as
    com/example/app/net/OrderService.as
  libs/                                 " SWC libraries, compiled in with -library-path
  html-template/                        " index.template.html and swfobject; mxmlc copies it
  test/                                 " FlexUnit suites, one *Test.as per class under test
  build/                                " mxmlc/compc output: SWF, SWC, reports
  build.xml                             " Ant: compile, test, package targets
  asconfig.json                         " optional project config for asconfigc / VS Code
  bin-debug/ bin-release/               " Flash Builder output folders; never hand-edit
```

The two misplacements that break builds: a class whose `package` statement does not match its folder path — the compiler rejects it with "A file found in a source-path must have the same package structure", and beginners then move the file instead of fixing the package. Second, application logic written into timeline frames of an `.fla` or into a document class that reaches into `parent.parent`, which cannot be unit-tested and breaks the moment the layout changes.

## Toolchain

```bash
# Flex SDK: mxmlc, compc, asdoc, amxmlc live in the SDK's bin/ and need java on PATH
mxmlc -source-path src -library-path libs -output build/app.swf \
      -static-link-runtime-shared-libraries=true src/Main.as

# Debug build: line numbers in stack traces and trace() output to flashlog.txt
mxmlc -debug=true -verbose-stacktraces=true -source-path src -output build/app-debug.swf src/Main.as

# Release: strip trace statements and compile out debug-only blocks
mxmlc -define=CONFIG::debug,false -omit-trace-statements=true -optimize=true \
      -source-path src -output build/app.swf src/Main.as

# Library (SWC) and API documentation
compc -source-path src -include-sources src/com/example/app -output libs/app.swc
asdoc -source-path src -doc-classes com.example.app.Main -output doc

# Ant wrapper over the same compiler tasks
ant compile
ant test
ant package

# AIR: compile, run in the debug launcher, then package
amxmlc -debug=true -output build/App.swf src/Main.as
adl build/App-app.xml
adt -package -storetype pkcs12 -keystore cert.p12 build/App.air build/App-app.xml build/App.swf

# Apache Royale: same compiler, JavaScript output
mxmlc -targets=JSRoyale -debug=true -source-map=true src/Main.mxml
asconfigc
```

```bash
# Enable trace() and error logging for the debug player: mm.cfg in the home directory
ErrorReportingEnable=1
TraceOutputFileEnable=1

# Log locations
# Linux    ~/.macromedia/Flash_Player/Logs/flashlog.txt
# macOS    ~/Library/Preferences/Macromedia/Flash Player/Logs/flashlog.txt
# Windows  %APPDATA%\Macromedia\Flash Player\Logs\flashlog.txt

# Command-line debugger, shipped with the SDK
fdb
```

## Idioms that matter

- Type every variable, parameter and return value. `*` is not "flexible", it is "this error will happen at runtime with a line number that does not point at the cause".
- Use `===` and `!==`. `==` coerces (`0 == ""` is true, `null == undefined` is true) and the compiler will not warn.
- Pair every `addEventListener` with `removeEventListener` in a `dispose()`. The dispatcher holds a strong reference by default, so the listener's owner cannot be collected.
- Read `stage` only after `Event.ADDED_TO_STAGE`. In the constructor it is `null`, and the resulting `#1009` looks like a mystery because the property exists.
- Prefer `as` when you are probing a type and want `null` back; use `(Type)` when a wrong type is a bug and you want the `TypeError` at that line. Mixing the two habits is how nulls travel.
- Pass `this.onTick`, not a nested `function():void` — an AS3 method reference is bound to its object, while a nested function has no useful `this` and `Function` has no `bind`.
- Use `Vector.<Number>` for numeric hot loops and `Array` for everything heterogeneous. `Vector` is typed and contiguous; `Array` is a sparse hash-like structure.
- Drive animation from one `ENTER_FRAME` handler that ticks registered objects. One listener per object makes the update order depend on registration order and turns teardown into a hunt.
- `for each (var v in array)` gives values; `for (var k in array)` gives index strings. Use the first, and never mutate the array inside either.
- Handle async failure explicitly: `IOErrorEvent.IO_ERROR` and `SecurityErrorEvent.SECURITY_ERROR` on every `URLLoader`, plus one `UncaughtErrorEvent.UNCAUGHT_ERROR` handler at start-up so nothing disappears silently.
- Communicate with `EventDispatcher` or a small signal hub rather than walking the display list with `parent.parent`. The cast chain breaks the first time someone inserts a container.
- Decide per asset between `[Embed]` (compile-time, typed, cannot be swapped) and a runtime `Loader` (swappable, needs error handling). Doing both for the same asset is how you get two copies in memory.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Listener never removed | memory climbs each time a view opens; handler fires twice after the second open | `removeEventListener` in `dispose()`, called from `REMOVED_FROM_STAGE` or the owner |
| Display object off stage but still rooted | object graph never collected; `System.totalMemory` grows after close | stop timers, remove listeners, `removeChild`, null the reference |
| `Timer` or `setInterval` left running | callbacks fire after the view is gone; `#1009` on a null target | `timer.stop()` and `timer = null` in teardown |
| Touching `stage` in the constructor | `TypeError: Error #1009` at start-up, only sometimes | wait for `ADDED_TO_STAGE` |
| `==` instead of `===` | comparisons pass for `0`/`""`/`null` that should fail | `===`, `!==` everywhere |
| `for (var i in array)` | indices as strings (`"0"`, `"1"`) used as values | `for each`, or an indexed `for` loop |
| Mutating an array inside `for each` | elements silently skipped | iterate a copy, or collect then splice |
| `as` cast returning `null`, then dereferenced | `#1009` far from the cast | check for `null` at the cast, or use `(Type)` to fail loudly |
| One `URLLoader` reused for concurrent requests | responses land in the wrong handler | one loader per request, or a queue |
| Loader error events not handled | empty UI, no error, no log | listen for `IO_ERROR` and `SECURITY_ERROR`; add `UncaughtErrorEvent` |
| Cross-domain load without a policy file | `SecurityError #2048`, works in the IDE only | serve `crossdomain.xml` from the target host, or proxy through your own server |
| Long synchronous loop on the main thread | `#1502` script timeout, or a frozen UI for seconds | chunk with `Timer`, or move to a Worker |
| `ENTER_FRAME` per object | unpredictable update order, hundreds of listeners | single ticker, registered children |
| `SharedObject` grows and never clears | stale state between sessions, quota errors | version the key, `clear()` on logout, store the minimum |
| `[Embed]` with the wrong `mimeType` or base class | `TypeError #1034` when the asset is instantiated | match the base class (`BitmapAsset`, `MovieClipAsset`, `SoundAsset`) and the mime type |
| Class code calling `gotoAndPlay` on its own timeline | logic depends on frame numbers; breaks when art changes | explicit state machine in the class, frames as output only |
| Mutable `static` state shared across loaded modules | two modules disagree about the singleton, order-dependent bugs | pass dependencies in, or scope state to the module's application domain |
| `removeChild` without stopping sound or video | audio keeps playing after the view closes | `SoundChannel.stop()`, `NetStream.close()` in teardown |

## Debugging

Attach the debugger from Flash Builder, FDT or IntelliJ against a SWF compiled with `-debug=true`, running in the debug Flash Player; breakpoints, watch expressions and the display list inspector all require that pair. Without an IDE, `fdb` from the SDK gives a command-line debugger over the same SWF. In production, `mm.cfg` plus a debug player writes `trace()` and uncaught errors to `flashlog.txt`; on AIR, `adl` uses the same setting.

A stack trace in AS3 reads `at package::Class/method()[file.as:line]`. If the bracket is missing, the SWF was built without `-debug` or `-verbose-stacktraces` and every line number in your reports is a lie — rebuild before you investigate anything else. A trace that stops at a framework class usually means the fault is in the callback you passed in, not in the framework.

```bash
# 1. Rebuild with symbols, then reproduce
mxmlc -debug=true -verbose-stacktraces=true -source-path src -output build/app-debug.swf src/Main.as

# 2. Watch the log while the debug player runs
tail -f ~/.macromedia/Flash_Player/Logs/flashlog.txt

# 3. Catch everything that would otherwise vanish
#    loaderInfo.uncaughtErrorEvents.addEventListener(UncaughtErrorEvent.UNCAUGHT_ERROR, onUncaught)

# 4. Force a collection and read the heap, in a debug player
#    System.gc(); trace(System.totalMemory);

# 5. Sample the running app from inside it
#    import flash.sampler; startSampling(); ... getSamples(); getMemberNames();

# 6. Ask the runtime what a class actually is
#    import flash.utils.describeType; trace(describeType(obj).@base);
```

The three tells: `#1009` during construction or first render is a lifecycle problem (stage, children, or an asset not yet loaded); memory that climbs after closing a view is a listener, timer or display-list reference holding the object; a build that works in the IDE and fails in the browser is a sandbox or policy problem (`#2048`, `#2148`), not a code problem.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `TypeError: Error #1009: Cannot access a property or method of a null object reference.` | something is `null` — often `stage`, a child, or a loader result | find the first null in the chain; check lifecycle order |
| `TypeError: Error #1010: A term is undefined and has no properties.` | an `undefined` value was dereferenced (missing property, not a null object) | check the object's shape; often a typo or an untyped `*` |
| `TypeError: Error #1034: Type Coercion failed: cannot convert X to Y.` | wrong cast, or an asset embedded with the wrong base class | cast to the declared type, or fix the `[Embed]` base/mime type |
| `TypeError: Error #1006: value is not a function.` | calling something that is not callable — typo, or a wrong callback signature | check the member name and the function's arity |
| `ReferenceError: Error #1065: Variable X is not defined.` | class or variable missing at runtime — usually a missing import or an unlinked library | add the import, or link the SWC/RSL into the build |
| `ArgumentError: Error #1063: Argument count mismatch on X(). Expected N, got M.` | a listener's signature does not match the event | `function onEvent(e:Event):void` exactly |
| `VerifyError: Error #1014: Class X could not be found.` | a dependency was not compiled in or not loaded before use | `-static-link-runtime-shared-libraries=true`, or load the RSL first |
| `Error #2044: Unhandled IOErrorEvent:. text=Error #2032: Stream Error.` | the URL failed: 404, DNS, CORS, or a blocked request | log the URL and status; handle `IO_ERROR` instead of letting it escape |
| `SecurityError: Error #2048: Security sandbox violation` | the target host has no policy allowing your SWF | serve `crossdomain.xml`, or proxy the request |
| `Error #2148: SWF file ... cannot access local resource` | local-with-filesystem SWF trying to touch the network, or vice versa | fix the sandbox with `-use-network`, or run from a server |
| `Error #1502: A script has executed for longer than the default timeout period of 15 seconds.` | one synchronous block ran too long | chunk the work, or use a Worker |
| `RangeError: Error #1125: The index N is out of range M.` | index past the end of an array or string | check `length`; `Vector` throws where `Array` returns `undefined` |
| `Error #1000: The system is out of memory.` | a real leak, or one enormous allocation (bitmap, string) | profile `System.totalMemory`; look for retained views and huge `BitmapData` |
| `Error #2036: Load Never Completed.` | the connection dropped mid-load | retry with backoff; treat partial loads as failures |

## Performance

Cost lives in three places: per-frame rendering work (draw calls, display-list changes, filters), allocation churn that triggers GC pauses, and synchronous code on the main thread that stalls the frame. Measure first with the Flash Builder profiler or Scout for frame time and allocation, and with `getTimer()` around the suspect block plus `System.totalMemory` across a repeated scenario; without a frame-time number you cannot tell a rendering problem from a logic problem.

Wins, in order:

1. Cut the number of display objects and per-frame changes. Group static art, remove invisible children, and stop setting properties that do not change.
2. One `ENTER_FRAME` ticker with an explicit update list — it removes listener overhead and makes the update order deterministic, which also removes a class of bugs.
3. Pool and reuse objects (particles, list item renderers, event objects) instead of allocating per frame; GC pauses are what users perceive as stutter.
4. Use `Vector.<Number>`/`Vector.<int>` and typed local variables in numeric loops; untyped `*` forces boxed, dynamic dispatch on every access.
5. Drop `for...in`, `describeType`, and `getChildAt` scans out of hot paths; each is a reflective lookup.
6. Turn off hit-testing you do not need: `mouseEnabled = false` and `mouseChildren = false` on decorative containers.
7. For hundreds of sprites, move rendering to Stage3D (Starling) or bitmap the sprites; the classic display list will not hold the frame budget.
8. Move CPU-heavy work to a Worker and hand results back by message, so the render thread keeps its frame time.

The optimisation that is usually a waste of time: `cacheAsBitmap = true` on anything that scales, rotates or changes every frame — the cache is re-rasterised each frame and ends up slower than direct rendering, and it silently blurs the art. Micro-tuning declarations (`const` instead of `var`, `int` instead of `Number`) is the other one: measurable only in a tight numeric loop, and it makes the code worse.

## Security

- A wildcard cross-domain policy (`<allow-access-from domain="*"/>`) lets any origin read your data through a user's browser. Fix: name the domains, set `secure="true"` so HTTPS content cannot be read by HTTP pages, and keep policy files minimal.
- `Security.allowDomain("*")` inside your own SWF grants every domain scripting access to it. Fix: an explicit list, and treat any addition as a security change.
- `ExternalInterface.addCallback` exposes methods to whatever page embeds the SWF, and `allowScriptAccess=always` in the HTML makes that any page. Fix: `allowScriptAccess=sameDomain`, validate every argument, and never expose anything that touches the filesystem, credentials or `navigateToURL`.
- `navigateToURL(new URLRequest(userValue))` with unvalidated input allows `javascript:` and arbitrary redirects. Fix: whitelist scheme and host before constructing the request.
- Deserialising untrusted AMF or loading untrusted SWF bytes: a BlazeDS/LCDS endpoint or `Loader.loadBytes` on attacker-supplied data can instantiate classes you never intended, which is a remote-code-execution class of bug. Fix: never deserialise untrusted AMF, validate at the boundary, and load third-party SWFs into a separate application domain.
- AIR: remote HTML in an `HTMLLoader` or `StageWebView` that keeps application-sandbox privileges gets a `window.runtime` bridge into the filesystem. Fix: load untrusted content with no application domain and no runtime bridge.
- Local storage in the clear: `SharedObject` files (`.sol`) are readable by any process on the machine. Fix: keep tokens out of them, and in AIR use `flash.data.EncryptedLocalStore` for anything secret.
- `trace()` of personal data lands in `flashlog.txt` on any debug player and stays there. Fix: `-omit-trace-statements=true` in release builds and a logging wrapper that redacts.

## Review checklist

1. Every `addEventListener` in the diff has a matching `removeEventListener` on a path that actually runs.
2. Every `Timer`, `setInterval`, `SoundChannel` and `NetStream` is stopped and released in teardown.
3. Nothing touches `stage` or a child before `ADDED_TO_STAGE`; no work in constructors beyond field initialisation.
4. `===`/`!==` throughout; no `==` survives the diff.
5. Every cast is deliberate: `as` followed by a null check, or `(Type)` where failure should throw.
6. Every `URLLoader` handles `IO_ERROR` and `SECURITY_ERROR`; there is a top-level `UncaughtErrorEvent` handler.
7. No unbounded loop or synchronous parse on the main thread; long work is chunked or in a Worker.
8. `for each` is not iterating a collection that the body mutates.
9. Embedded assets use the right base class and mime type; no asset is both embedded and loaded at runtime.
10. No mutable `static` state added, and no new `parent.parent` traversal.
11. External content is loaded under an explicit policy: named domains, no wildcard, no `allowScriptAccess=always`.
12. Release build sets `-debug=false`, `-omit-trace-statements=true`, and does not ship a SWF that logs personal data.

## Primary sources and version checks

These are primary documentation entry points, not a claim that every statement above is current for every release. Before relying on a version-sensitive command, API, compiler flag, runtime guarantee, or security behaviour, check the exact version used by the target project and record the version/date in the review. If an official source moves, locate its current canonical replacement rather than silently substituting a third-party summary.

- [https://airsdk.dev/docs/](https://airsdk.dev/docs/)
