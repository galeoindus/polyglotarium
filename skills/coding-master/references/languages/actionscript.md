# ActionScript

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Class-based, single-inheritance OO on an ECMAScript dialect; static types with opt-out (`*`, `dynamic` classes) and no generics except `Vector.<T>` |
| Runtime or VM | AVM2 (ActionScript Virtual Machine 2) inside Flash Player or Adobe AIR; AS1/AS2 ran on AVM1 and is a different language |
| Package and build tool | Apache Flex SDK `mxmlc`/`compc` driven by Ant, Maven Flexmojos, or `asconfigc`; Apache Royale compiles AS3 to JavaScript |
| Test runner | FlexUnit 4, run headless through its Ant task, from Flash Builder, or via `org.flexunit.listeners.CIListener` in a `flexunit` runner SWF |
| Linter | No maintained linter — compiler `-strict` plus `-show-actionscript-warnings`; FlexPMD exists but is abandoned |
| Formatter | Flex Formatter (Eclipse plugin); otherwise convention only |
| Debugger | Flash Builder / FDT / IntelliJ with the debug Flash Player, `fdb` on the command line, `trace()` into `flashlog.txt` |
| Profiler | Flash Builder profiler and Adobe Scout; `flash.sampler` for in-app sampling |
| Release cadence | Flash Player is frozen: end of life 31 December 2020, content blocked from 12 January 2021, last build 32.0.0.465. AIR continues under HARMAN, which took it over in 2019 — check the current release |
| Where it is used | Maintenance only: enterprise Flex dashboards, SCORM e-learning packages, kiosk and digital-signage apps, AIR desktop tools, and game UIs that shipped before 2021 |
| Memory model | AVM2 deferred reference counting plus mark-and-sweep; an object survives while anything strong points at it — a listener on a long-lived dispatcher, a running `Timer`, or a spot on the display list all count as roots |
| Concurrency model | Single-threaded frame-driven event loop. `ENTER_FRAME`, `Timer` and network callbacks all run on the render thread; ActionScript Workers (Flash Player 11.4, AIR 3.4) are the only real threads and communicate by message, not shared objects |
| Language versions | AS1 (Flash 5, 2000), AS2 (Flash MX 2004), AS3 (Flash Player 9, 2006, AVM2). Only AS3 is worth maintaining |
| Editor / IDE | Flash Builder, FDT, IntelliJ IDEA Ultimate, and VS Code with an AS3 extension; Apache Royale uses VS Code with `asconfigc` |
| Package registry | No public registry — SWC libraries, ANE native extensions, and vendored source under `libs/` |

## Snapshot

ActionScript 3 is statically typed and class-based, but the type system has escape hatches that change the failure mode rather than the speed: a `*`-typed variable, a `dynamic` class, or an `as` cast that yields `null` turns a compile error into a runtime `TypeError` on a line far from the cause. The compiler is a whole-program optimiser, so a missing class is a link-time error — but a wrong type at a `*` boundary is nobody's error until it runs.

Memory is managed by AVM2's deferred reference counting plus mark-and-sweep, which means an object survives while anything strong points at it. The usual roots in a broken app are not mysterious: a listener registered on a long-lived `EventDispatcher`, a `Timer` still running, a `SoundChannel` still playing, or a spot on the display list. `System.gc( )` in a debug player forces a sweep, which is how you prove a leak rather than infer one.

Execution is a single-threaded event loop driven by frames: `ENTER_FRAME`, `Timer` and network callbacks all run on the render thread, so any synchronous block longer than the script timeout freezes the UI. Workers are the only real threads and they do not share objects. Code is compiled to a SWF by `mxmlc` and executed by Flash Player or AIR, or bundled into an AIR application.

Flash Player reached end of life at the end of 2020 and its content is blocked in every current browser. What is left is maintenance: enterprise Flex dashboards, SCORM packages inside LMS players, kiosk and signage apps on frozen Windows images, and AIR desktop tools that still ship because replacing them costs more than keeping them. New work either ports to HTML/JS or moves to Apache Royale, which keeps the AS3 language and emits JavaScript.

## Language tour

AS3's types are the ECMAScript primitives plus a real class hierarchy. `int` and `uint` are 32-bit and genuinely faster in tight numeric loops; `Number` is a double; `String`, `Boolean`, `Array`, `Object` and `Function` are the dynamic core.

| Type | Notes |
|---|---|
| `int` / `uint` | 32-bit; overflow wraps silently, there is no range check |
| `Number` | IEEE double; `NaN` propagates and `NaN === NaN` is `false` |
| `String` | immutable UTF-16; `==` coerces, `===` does not |
| `Array` | sparse, untyped, `length` is not a capacity |
| `Vector.<T>` | typed, contiguous, throws `RangeError` where `Array` returns `undefined` |
| `Object` / `*` | dynamic bag / "no type"; every access is a reflective lookup |
| `XML` / `XMLList` | E4X, baked into the language and deprecated in practice |

Classes live in packages that must match their folder path, and the compiler enforces it. A document class — the entry point named in the SWF's metadata — is one per SWF and extends `Sprite` or `MovieClip`.

```actionscript
package {
    import flash.display.Sprite;
    import flash.events.Event;
    import flash.text.TextField;

    public class Main extends Sprite {
        private var _field:TextField;
        private var _frames:int = 0;

        public function Main() {
            if (stage) {
                init();
            } else {
                addEventListener(Event.ADDED_TO_STAGE, init);
            }
        }

        private function init(e:Event = null):void {
            removeEventListener(Event.ADDED_TO_STAGE, init);
            _field = new TextField();
            _field.text = "starting";
            addChild(_field);
            addEventListener(Event.ENTER_FRAME, onTick);
        }

        private function onTick(e:Event):void {
            _frames++;
            _field.text = "frame " + _frames;
        }
    }
}
```

That constructor pattern is the whole lifecycle lesson: `stage` is `null` until the object joins the display list, so everything that needs it waits for `ADDED_TO_STAGE`.

Custom events and dispatch are how parts of an app talk without walking the display tree:

```actionscript
package com.example.app.model {
    import flash.events.Event;
    import flash.events.EventDispatcher;

    public class OrderModel extends EventDispatcher {
        public static const CHANGED:String = "orderChanged";

        private var _total:Number = 0;

        public function get total():Number { return _total; }

        public function set total(value:Number):void {
            if (value === _total) return;
            _total = value;
            dispatchEvent(new Event(CHANGED));
        }
    }
}
```

`EventDispatcher` is not an interface you can substitute — a class that needs to be observable either extends it or implements `IEventDispatcher` by delegating to an internal dispatcher. Delegation is the right choice when the class already has a superclass, because AS3 has no multiple inheritance.

## Display list and rendering model

Everything visible in a SWF is a node in one tree rooted at the `Stage`. The tree is retained-mode: you add objects, set properties, and the runtime decides when to rasterise. There is no draw call to issue and no explicit repaint to request.

```text
Stage (one per SWF; stageWidth, stageHeight, frameRate, quality)
└── Main (document class, extends Sprite)
    ├── header:HeaderView            (Sprite)
    │   ├── title:TextField
    │   └── closeButton:SimpleButton
    └── body:OrderListView           (Sprite)
        └── rows:Vector.<OrderRow>   (each a Sprite with its own children)
```

The rules that follow from that model, and what happens when you break them:

| Rule | Consequence of breaking it |
|---|---|
| `stage` is `null` until the object is added | `#1009` in a constructor that reads `stage.stageWidth` |
| Children render in child order, back to front | z-order bugs that look like "the wrong panel is on top" |
| `visible = false` skips rendering but keeps the object in the tree — rooted, still ticking | leaks that look like rendering bugs |
| `removeChild` detaches but does not dispose | a detached view with a running `Timer` keeps firing |
| A property write is cheap but invalidates the parent's bounds | setting `width` per frame on 500 rows re-measures the subtree |
| `cacheAsBitmap` reuses the raster **only while nothing changes** | on an animated object it re-rasterises every frame and is slower |

The frame loop has three hooks, and picking the wrong one is a design decision rather than a style preference:

```actionscript
// 1. ENTER_FRAME — every frame, before rendering. The general-purpose tick.
addEventListener(Event.ENTER_FRAME, onTick);

// 2. EXIT_FRAME — after rendering. For work that must not delay the frame.
addEventListener(Event.EXIT_FRAME, onAfterRender);

// 3. RENDER — the last chance to draw; fires when the frame is invalidated.
addEventListener(Event.RENDER, onRender);
```

One ticker with many subscribers keeps update order deterministic and teardown trivial:

```actionscript
package com.example.app.core {
    public class Ticker {
        private static var _subs:Vector.<ITicked> = new Vector.<ITicked>();
        private static var _running:Boolean = false;

        public static function add(t:ITicked):void {
            if (_subs.indexOf(t) >= 0) return;
            _subs.push(t);
            if (!_running) {
                _running = true;
                Main.stageRef.addEventListener(Event.ENTER_FRAME, onFrame);
            }
        }

        public static function remove(t:ITicked):void {
            var i:int = _subs.indexOf(t);
            if (i >= 0) _subs.splice(i, 1);
        }

        private static function onFrame(e:Event):void {
            // iterate a copy: a subscriber may remove itself while ticking
            var snapshot:Vector.<ITicked> = _subs.slice();
            for each (var t:ITicked in snapshot) t.tick();
        }
    }
}
```

Two lines in that snippet are load-bearing. Iterating `_subs.slice( )` instead of `_subs` stops a `remove` inside `tick( )` from skipping the next subscriber — the classic bug in every hand-rolled observer list. And `add` is idempotent, so a view that re-registers on `ADDED_TO_STAGE` after being re-added does not tick twice.

Frame budget arithmetic, because "it feels slow" is not a number: at `frameRate = 24` you have 41.7 ms per frame, at 30 you have 33.3 ms, at 60 you have 16.7 ms. If one handler takes 25 ms, the app cannot hold 30 fps, and AVM2 stretches the frame instead of dropping it — which is why a slow SWF looks like slow motion rather than like stutter.

Clipping is worth knowing about because it is the cheap alternative to the display tree: `scrollRect` clips a subtree without adding a mask object, `mask` costs a render pass, and both are cheaper than removing and re-adding hundreds of children on a scroll.

## Project structure

```text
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

The two misplacements that break builds: a class whose `package` statement does not match its folder path — the compiler rejects it with "A file found in a source-path must have the same package structure", and beginners move the file instead of fixing the package. Second, application logic written into timeline frames of an `.fla`, or into a document class that reaches into `parent.parent`, which cannot be unit-tested and breaks the moment the layout changes.

A third, quieter one: a class named `Order` in a file named `order.as`. On a case-insensitive filesystem the build works and the CI machine on Linux fails with a "definition not found" that names nothing useful. File name and public class name must match byte for byte.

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
ant compile && ant test && ant package

# AIR: compile, run in the debug launcher, then package
amxmlc -debug=true -output build/App.swf src/Main.as
adl build/App-app.xml
adt -package -storetype pkcs12 -keystore cert.p12 build/App.air build/App-app.xml build/App.swf

# Apache Royale: same compiler front end, JavaScript output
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

`-static-link-runtime-shared-libraries=true` deserves a note: without it the SWF expects `playerglobal.swc` classes to come from the runtime as shared libraries, and the first run in a browser fails with `VerifyError #1014` for a class that is obviously present in the SDK. It is the single most common "works in the IDE, fails in the browser" cause on this stack.

## Common tasks, with code

**Load JSON without a library.** `JSON` exists from Flash Player 11, so most live code uses `as3corelib`'s `JSON` or a hand-rolled parser; check which is on the classpath before assuming.

```actionscript
private function loadOrders(url:String):void {
    var loader:URLLoader = new URLLoader();
    loader.addEventListener(Event.COMPLETE, onComplete);
    loader.addEventListener(IOErrorEvent.IO_ERROR, onIoError);
    loader.addEventListener(SecurityErrorEvent.SECURITY_ERROR, onSecurityError);
    loader.load(new URLRequest(url));
}

private function onComplete(e:Event):void {
    var loader:URLLoader = e.target as URLLoader;
    if (!loader) return;
    loader.removeEventListener(Event.COMPLETE, onComplete);
    var parsed:Object = JSON.parse(loader.data as String);
    trace(parsed.length);
}
```

One `URLLoader` per request. Reusing a single loader for concurrent calls lands responses in the wrong handler, and nothing in the runtime warns you.

**Persist a little state.** `SharedObject` is a per-domain `.sol` file on disk, in the clear, readable by any process.

```actionscript
var store:SharedObject = SharedObject.getLocal("app.state");
store.data.version = 2;
store.data.lastView = "orders";
store.flush();
```

Version the key and call `store.clear( )` on logout; a stale `SharedObject` from an older build is a classic source of "it works on my machine".

**Embed versus load an asset.** `[Embed]` is compile-time, typed and unswappable; a runtime `Loader` is swappable and needs error handling. Doing both for one asset puts two copies in memory.

```actionscript
[Embed(source="assets/logo.png", mimeType="image/png")]
private static const Logo:Class;

private function addLogo():void {
    var bmp:Bitmap = new Logo() as Bitmap;
    addChild(bmp);
}
```

**Keep a weak-keyed cache** so entries can be collected when the key dies:

```actionscript
private var _cache:Dictionary = new Dictionary(true);
```

Without the `true`, the dictionary is a strong root and every cached object leaks.

## Before and after: a leaking view

The bug report is always the same shape: "after I open and close the detail panel a few times the app crawls, and the sound keeps playing after I close it."

```actionscript
// BEFORE — every line here is a retained reference
package com.example.app.view {
    import flash.display.Sprite;
    import flash.events.Event;
    import flash.events.TimerEvent;
    import flash.media.SoundChannel;
    import flash.text.TextField;
    import flash.utils.Timer;
    import com.example.app.model.OrderModel;

    public class OrderView extends Sprite {
        private var _model:OrderModel;
        private var _timer:Timer;
        private var _channel:SoundChannel;
        private var _label:TextField;

        public function OrderView(model:OrderModel) {
            _model = model;
            _model.addEventListener(OrderModel.CHANGED, onModelChanged);
            addEventListener(Event.ENTER_FRAME, onTick);
            _timer = new Timer(1000);
            _timer.addEventListener(TimerEvent.TIMER, onTimer);
            _timer.start();
            _channel = new BeepSound().play();
            stage.addEventListener(Event.RESIZE, onResize);   // stage is null here
        }

        private function onModelChanged(e:Event):void { _label.text = String(_model.total); }
        private function onTick(e:Event):void { rotation += 0.5; }
        private function onTimer(e:TimerEvent):void { _label.text = "" + new Date(); }
        private function onResize(e:Event):void { x = (stage.stageWidth - width) / 2; }
    }
}
```

Four independent leaks and one crash. The model holds the view through the listener; the `Timer` holds the view through its own listener and keeps running; the `ENTER_FRAME` listener keeps the view on the render list; the `SoundChannel` keeps playing; and `stage` is `null` in the constructor, so the `RESIZE` line throws `#1009` and everything after it never runs.

```actionscript
// AFTER — one lifecycle, one dispose path
package com.example.app.view {
    import flash.display.Sprite;
    import flash.events.Event;
    import flash.events.TimerEvent;
    import flash.media.SoundChannel;
    import flash.text.TextField;
    import flash.utils.Timer;
    import com.example.app.model.OrderModel;

    public class OrderView extends Sprite {
        private var _model:OrderModel;
        private var _timer:Timer;
        private var _channel:SoundChannel;
        private var _label:TextField;
        private var _disposed:Boolean = false;

        public function OrderView(model:OrderModel) {
            _model = model;
            addEventListener(Event.ADDED_TO_STAGE, onAdded);
            addEventListener(Event.REMOVED_FROM_STAGE, onRemoved);
        }

        private function onAdded(e:Event):void {
            _label = new TextField();
            addChild(_label);

            _model.addEventListener(OrderModel.CHANGED, onModelChanged);
            _channel = new BeepSound().play();

            _timer = new Timer(1000);
            _timer.addEventListener(TimerEvent.TIMER, onTimer);
            _timer.start();

            stage.addEventListener(Event.RESIZE, onResize);
            onModelChanged(null);
        }

        private function onRemoved(e:Event):void {
            dispose();
        }

        public function dispose():void {
            if (_disposed) return;
            _disposed = true;

            removeEventListener(Event.ADDED_TO_STAGE, onAdded);
            removeEventListener(Event.REMOVED_FROM_STAGE, onRemoved);

            if (_model) _model.removeEventListener(OrderModel.CHANGED, onModelChanged);
            if (_timer) { _timer.stop(); _timer.removeEventListener(TimerEvent.TIMER, onTimer); _timer = null; }
            if (_channel) { _channel.stop(); _channel = null; }
            if (stage) stage.removeEventListener(Event.RESIZE, onResize);
            if (_label && _label.parent) removeChild(_label);
            _label = null;
            _model = null;
        }

        private function onModelChanged(e:Event):void { if (_label) _label.text = String(_model.total); }
        private function onTimer(e:TimerEvent):void { if (_label) _label.text = "" + new Date(); }
        private function onResize(e:Event):void { x = (stage.stageWidth - width) / 2; }
    }
}
```

The `_disposed` guard matters because `dispose( )` is reachable twice — once from `REMOVED_FROM_STAGE`, once from the owner's teardown — and the second pass would dereference what the first nulled. Guarding each nullable field matters for the same reason: teardown runs in an order you did not design.

Proving the leak, instead of arguing about it, takes four lines in a debug player:

```actionscript
// open and close the view 50 times, then force a sweep
for (var i:int = 0; i < 50; i++) {
    var v:OrderView = new OrderView(model);
    addChild(v);
    removeChild(v);
    v.dispose();
    v = null;
}
System.gc();
trace("after 50 cycles: " + System.totalMemory);
```

Against the before-code the number climbs by roughly a view's worth per cycle; against the after-code it settles. `System.gc( )` only works in a debug player, which is exactly why this measurement belongs in a test harness and not in production.

Two retained references that are easy to miss because neither is a listener: a `Loader` whose content was added with `addChild(loader)` keeps the loaded SWF alive until `loader.unloadAndStop( )`, and a `BitmapData` referenced from a static cache is never collected at all.

## Idioms that matter

- Type every variable, parameter and return value. `*` is not "flexible", it is "this error will happen at runtime with a line number that does not point at the cause".
- Use `===` and `!==`. `==` coerces (`0 == ""` is true, `null == undefined` is true) and the compiler will not warn.
- Pair every `addEventListener` with `removeEventListener` in a `dispose( )`. The dispatcher holds a strong reference by default, so the listener's owner cannot be collected.
- Read `stage` only after `Event.ADDED_TO_STAGE`. In the constructor it is `null`, and the resulting `#1009` looks like a mystery because the property exists.
- Prefer `as` when you are probing a type and want `null` back; use `(Type)` when a wrong type is a bug and you want the `TypeError` at that line. Mixing the two habits is how nulls travel.
- Pass `this.onTick`, not a nested `function():void` — an AS3 method reference is bound to its object, while a nested function has no useful `this` and `Function` has no `bind`.
- Use `Vector.<Number>` for numeric hot loops and `Array` for everything heterogeneous. `Vector` is typed and contiguous; `Array` is a sparse hash-like structure.
- Drive animation from one `ENTER_FRAME` handler that ticks registered objects. One listener per object makes the update order depend on registration order and turns teardown into a hunt.
- `for each (var v in array)` gives values; `for (var k in array)` gives index strings. Use the first, and never mutate the array inside either.
- Handle async failure explicitly: `IOErrorEvent.IO_ERROR` and `SecurityErrorEvent.SECURITY_ERROR` on every `URLLoader`, plus one `UncaughtErrorEvent.UNCAUGHT_ERROR` handler at start-up so nothing disappears silently.
- Communicate with `EventDispatcher` or a small signal hub rather than walking the display list with `parent.parent`. The cast chain breaks the first time someone inserts a container.
- Decide per asset between `[Embed]` and a runtime `Loader`. Doing both is how you get two copies in memory.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Listener never removed | memory climbs each time a view opens; handler fires twice after the second open | `removeEventListener` in `dispose( )`, called from `REMOVED_FROM_STAGE` or the owner |
| Display object off stage but still rooted | object graph never collected; `System.totalMemory` grows after close | stop timers, remove listeners, `removeChild`, null the reference |
| `Timer` or `setInterval` left running | callbacks fire after the view is gone; `#1009` on a null target | `timer.stop( )` and `timer = null` in teardown |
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
| `SharedObject` grows and never clears | stale state between sessions, quota errors | version the key, `clear( )` on logout, store the minimum |
| `[Embed]` with the wrong `mimeType` or base class | `TypeError #1034` when the asset is instantiated | match the base class (`BitmapAsset`, `MovieClipAsset`, `SoundAsset`) and the mime type |
| Class code calling `gotoAndPlay` on its own timeline | logic depends on frame numbers; breaks when art changes | explicit state machine in the class, frames as output only |
| Mutable `static` state shared across loaded modules | two modules disagree about the singleton, order-dependent bugs | pass dependencies in, or scope state to the module's application domain |
| `removeChild` without stopping sound or video | audio keeps playing after the view closes | `SoundChannel.stop( )`, `NetStream.close( )` in teardown |
| `BitmapData` never disposed | CPU/GPU memory held after the view closes; `#1000` after enough cycles | `bitmapData.dispose( )` in teardown, then null the reference |
| A font used but not embedded | text renders as nothing, or as boxes, on a machine without that font | `[Embed(source="f.ttf", fontName="AppFont", mimeType="application/x-font-truetype")]` plus `Font.registerFont( )` |
| `Loader` content left loaded after `removeChild` | the loaded SWF and its classes stay in memory and its handlers keep firing | `loader.unloadAndStop(true)` and null the loader |
| A loaded SWF in the same application domain redefining a class | two versions of a singleton; order-dependent behaviour | load into a child `ApplicationDomain`, or version the class name |
| A module writing `stage.frameRate` | every animation in the host app changes speed | never write `frameRate` from a module; read it and work with the value |
| `width`/`height` assigned per frame on a container | bounds invalidation every frame; the subtree is re-measured | size once, or clip with `scrollRect` instead |

## Debugging

Attach from Flash Builder, FDT or IntelliJ against a SWF compiled with `-debug=true` running in the debug Flash Player; breakpoints, watch expressions and the display-list inspector all require that pair. Without an IDE, `fdb` from the SDK gives a command-line debugger over the same SWF. In production, `mm.cfg` plus a debug player writes `trace( )` and uncaught errors to `flashlog.txt`; `adl` uses the same setting for AIR.

A stack trace reads `at package::Class/method()[file.as:line]`. If the bracket is missing, the SWF was built without `-debug` or `-verbose-stacktraces` and every line number in your reports is a lie — rebuild before investigating anything else. A trace that stops at a framework class usually means the fault is in the callback you passed in, not in the framework.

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

## A debugging session, step by step

Support reports that the order list goes blank after the user opens a detail panel and closes it. No dialog, no log line — the panel simply stops updating.

1. **Rebuild with symbols first.** Without `-debug=true` there are no line numbers, and every later step is guesswork.

```bash
mxmlc -debug=true -verbose-stacktraces=true -source-path src -output build/app-debug.swf src/Main.as
```

2. **Install the catch-all before reproducing.** An uncaught error in an event handler is swallowed by the runtime and reported nowhere unless something listens:

```actionscript
loaderInfo.uncaughtErrorEvents.addEventListener(
    UncaughtErrorEvent.UNCAUGHT_ERROR, onUncaught);

private function onUncaught(e:UncaughtErrorEvent):void {
    trace("UNCAUGHT: " + e.error);
    if (e.error is Error) trace((e.error as Error).getStackTrace());
}
```

3. **Reproduce with the log tailing.** `flashlog.txt` now contains a real stack:

```text
TypeError: Error #1009: Cannot access a property or method of a null object reference.
	at com.example.app.view::OrderView/onTimer()[C:\work\app\src\com\example\app\view\OrderView.as:96]
```

4. **Read the frame, not just the line.** `OrderView/onTimer` at line 96 is the `_label.text` assignment; `_label` is `null` because `dispose( )` nulled it, while the `Timer` that calls it is still running. The listener was never removed, so the timer holds a strong reference to a view that no longer has children.

5. **Confirm with the heap rather than by inspection.** Run the 50-cycle loop from the previous section, call `System.gc( )`, and print `System.totalMemory` each cycle. If the number does not return to its baseline, something is rooted. `flash.sampler.startSampling( )` followed by `getMemberNames( )` lists live instances by class, which is the fastest way to see that 50 `OrderView` objects still exist while zero are on the display list.

6. **Fix the owner, not the callback.** Null-checking inside `onTimer` hides the bug and leaves the timer running forever. The fix is `_timer.stop( )` plus `removeEventListener` on the dispose path.

7. **Add the regression.** A FlexUnit test that constructs the view, dispatches `REMOVED_FROM_STAGE` and asserts the flag is not enough; assert the collaborator was actually unsubscribed, by exposing a listener count on the model or by counting dispatches after disposal.

The three tells, restated as a decision procedure:

- The trace names a class you wrote and a line you can read — a logic or lifecycle bug; fix it there.
- The trace names a framework class and stops — the fault is in your callback, and the framework frame is where it surfaced.
- There is no trace at all — nothing is listening; install `UncaughtErrorEvent` and rebuild with `-debug`.

For a memory question specifically, Scout gives a timeline of `System.totalMemory` and GC runs against a live SWF, which separates "leaks steadily" from "allocates in spikes and collects" — two problems with completely different fixes. For a rendering question, the Flash Builder profiler's frame-time view separates time in ActionScript from time in the renderer, and that split decides whether you are optimising code or the scene graph.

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

Cost lives in three places: per-frame rendering work (draw calls, display-list changes, filters), allocation churn that triggers GC pauses, and synchronous code on the main thread that stalls the frame. Measure with the Flash Builder profiler or Scout for frame time and allocation, and with `getTimer( )` around the suspect block plus `System.totalMemory` across a repeated scenario. Without a frame-time number you cannot tell a rendering problem from a logic problem.

Wins, in order:

1. Cut the number of display objects and per-frame changes. Group static art, remove invisible children, stop setting properties that do not change.
2. One `ENTER_FRAME` ticker with an explicit update list — it removes listener overhead and makes update order deterministic, which also removes a class of bugs.
3. Pool and reuse objects (particles, list item renderers, event objects) instead of allocating per frame; GC pauses are what users perceive as stutter.
4. Use `Vector.<Number>`/`Vector.<int>` and typed locals in numeric loops; untyped `*` forces boxed, dynamic dispatch on every access.
5. Drop `for...in`, `describeType`, and `getChildAt` scans out of hot paths; each is a reflective lookup.
6. Turn off hit-testing you do not need: `mouseEnabled = false` and `mouseChildren = false` on decorative containers.
7. For hundreds of sprites, move rendering to Stage3D (Starling) or bitmap the sprites; the classic display list will not hold the frame budget.
8. Move CPU-heavy work to a Worker and hand results back by message, so the render thread keeps its frame time.

A measurement harness worth keeping in the repo, because it turns "slow" into a number:

```actionscript
import flash.utils.getTimer;

private function measure(label:String, fn:Function, iterations:int = 100):void {
    var t0:int = getTimer();
    for (var i:int = 0; i < iterations; i++) fn();
    var ms:Number = (getTimer() - t0) / iterations;
    trace(label + ": " + ms.toFixed(3) + " ms/iter, heap " + System.totalMemory);
}
```

Run it in the player you ship. A number from a release build and a number from a debug build differ by enough to reverse a decision, because `-debug=true` disables inlining and adds scope-chain bookkeeping to every call.

The optimisation that is usually a waste of time: `cacheAsBitmap = true` on anything that scales, rotates or changes every frame — the cache is re-rasterised each frame, ends up slower than direct rendering, and silently blurs the art. Micro-tuning declarations (`const` instead of `var`, `int` instead of `Number`) is the other one: measurable only in a tight numeric loop, and it makes the code worse.

## Testing and CI

FlexUnit 4 is the framework that exists, and it is metadata-driven: `[Test]`, `[Before]`, `[After]`, `[Test(async)]`. Async tests need `Async.proceedOnEvent` or `Async.asyncHandler`, because an event that never fires otherwise just hangs the run instead of failing it.

```actionscript
package tests {
    import org.flexunit.asserts.assertEquals;
    import org.flexunit.async.Async;
    import com.example.app.model.OrderModel;

    public class OrderModelTest {
        private var model:OrderModel;

        [Before]
        public function setUp():void { model = new OrderModel(); }

        [After]
        public function tearDown():void { model = null; }

        [Test]
        public function totalDefaultsToZero():void {
            assertEquals(0, model.total);
        }

        [Test(async)]
        public function changeEventFires():void {
            Async.proceedOnEvent(this, model, OrderModel.CHANGED, 1000);
            model.total = 10;
        }
    }
}
```

Headless runs need a player. The Ant task `flexunit` starts a `flexunit` runner SWF in the standalone debug player, drives the suite, and writes JUnit XML. On CI that means a Linux agent with a 32-bit Flash Player standalone binary — increasingly unavailable, which is why most of these builds now pin an old container image or run the suite only on a developer machine.

What a CI pipeline for this stack can realistically check, in order of value:

1. `mxmlc` compiles clean with `-strict=true -show-actionscript-warnings=true`. On a legacy codebase this already catches a real class of bugs and needs no player.
2. `asdoc` generates without missing-doc errors, which doubles as a dead-code and visibility audit.
3. FlexUnit via the Ant task, on whatever player the agent can still run. If it cannot run, say so in the pipeline rather than deleting the target.
4. A `compc` library build, so a change that breaks the SWC for another team fails here instead of in their build.
5. For Royale targets, `asconfigc` plus the JS output run under Node with a DOM shim — the only part of this stack with a modern test story.

## Interop and FFI

- **JavaScript via `ExternalInterface`.** `ExternalInterface.addCallback("name", fn)` exposes a method to the embedding page, and `ExternalInterface.call("jsFn", arg)` calls out. Requires `allowScriptAccess` in the HTML embed. Every argument crosses as a string, number, boolean, array or plain object — typed objects are flattened, and `null` arrives as `null` or `undefined` depending on the browser.
- **AMF3 over HTTP or a socket** to BlazeDS, GraniteDS, FluorineFX or a custom endpoint. Efficient and typed, and the reason remote-object code feels like plain method calls. It is also the reason an untrusted endpoint is dangerous (see Security).
- **AIR Native Extensions (ANE)** for platform APIs: a C or Java library plus an ActionScript wrapper, packaged into the AIR file. The bridge is `FREObject` marshalling, and a mistake there is a native crash with no AS3 stack.
- **AIR's file and SQLite APIs** (`flash.filesystem.File`, `flash.data.SQLConnection`) are the closest thing to a system interface inside the runtime; they only exist under AIR, not in a browser SWF.
- **Royale's `org.apache.royale.reflection` and `goog.bind`-style shims** are how AS3-shaped code reaches browser APIs when compiled to JavaScript.
- **`navigateToURL` and `FileReference`** for outbound navigation and uploads, both subject to the security sandbox rules below.

The practical FFI warning: everything above except `ExternalInterface` is a one-way door on a dead platform. A new ANE cannot be built against a Flash Player that no longer exists; the AIR path is the only one still maintained, and it is maintained by a third party.

## Security

- A wildcard cross-domain policy (`<allow-access-from domain="*"/>`) lets any origin read your data through a user's browser. Name the domains, set `secure="true"` so HTTPS content cannot be read by HTTP pages, and keep policy files minimal.
- `Security.allowDomain("*")` inside your own SWF grants every domain scripting access to it. Use an explicit list, and treat any addition as a security change.
- `ExternalInterface.addCallback` exposes methods to whatever page embeds the SWF, and `allowScriptAccess=always` makes that any page. Use `sameDomain`, validate every argument, and never expose anything that touches the filesystem, credentials or `navigateToURL`.
- `navigateToURL(new URLRequest(userValue))` with unvalidated input allows `javascript:` and arbitrary redirects. Whitelist scheme and host before constructing the request.
- Deserialising untrusted AMF or loading untrusted SWF bytes: a BlazeDS/LCDS endpoint or `Loader.loadBytes` on attacker-supplied data can instantiate classes you never intended — a remote-code-execution class of bug. Never deserialise untrusted AMF, validate at the boundary, and load third-party SWFs into a separate application domain.
- AIR: remote HTML in an `HTMLLoader` or `StageWebView` that keeps application-sandbox privileges gets a `window.runtime` bridge into the filesystem. Load untrusted content with no application domain and no runtime bridge.
- Local storage in the clear: `.sol` files are readable by any process on the machine. Keep tokens out of them, and in AIR use `flash.data.EncryptedLocalStore` for anything secret.
- `trace( )` of personal data lands in `flashlog.txt` on any debug player and stays there. Set `-omit-trace-statements=true` in release builds and route logging through a wrapper that redacts.

## Migrating off Flash

Four exits exist, and the choice is decided by what the app actually uses, not by how much of it there is.

| Route | Keeps | Costs | Use when |
|---|---|---|---|
| Ruffle (WASM emulator) | the SWF, unmodified | AVM2 coverage is incomplete; no ANE, limited Stage3D, restricted socket APIs | a kiosk or training module that must run in a browser with no code change |
| Apache Royale | the AS3 language and much of the MXML | the Flex component set is re-implemented (Jewel, Express); slow release cadence | a Flex app with a live team and no appetite for a rewrite |
| HARMAN AIR | the code, the runtime, the packaging | desktop and mobile only; the SDK is licensed and commercial use needs an agreement — check the current terms | an AIR desktop tool, or anything needing the filesystem or SQLite |
| Rewrite to HTML/JS | nothing but the requirements | the whole budget, plus the requirement archaeology nobody scheduled | a customer-facing app, or anything that must run on a phone |

The work itself is inventory, in this order:

1. **Count what the SWF uses.** `swfdump -a build/app.swf` lists the ABC blocks and the classes each references. Anything under `flash.data.*` or `flash.filesystem.*` pins you to AIR. Anything using `Stage3D`, `NetStream` or `Camera` rules out Ruffle.
2. **Separate logic from view.** The classes that touch `flash.display` are the ones that cannot be reused; a model layer built on `EventDispatcher` with no display imports ports to TypeScript close to mechanically. If that layer does not exist, extracting it is the first deliverable of the migration, not a nice-to-have.
3. **Move data out of `.sol` files before the new client ships.** `SharedObject` has no equivalent and no migration path; a one-time export to JSON through a debug build is the only way to keep users' local state.
4. **Rewrite the embed boundary.** `ExternalInterface` becomes `window.postMessage` or a direct call, and every value that crossed as an untyped object must be validated on the JavaScript side, because the browser will not type-check it for you.
5. **Keep the old build reproducible while the new one is built.** Pin the Flex SDK and the player in a container image, tag the release, and keep the ability to build the SWF until the last user is off it. An estate that cannot rebuild its own binary cannot fix a security issue in it either.

The trap in all four routes is the same: a half-migrated app runs two runtimes and two event models, and state that used to live in one place now lives in two. Sequence by feature, ship each behind a flag, and delete the old path in the same release that turns the flag on.

## Where it hurts at scale

The honest position: this is a platform in long-term maintenance, and the maintainer's problems are not the ones the language was designed around.

- **The runtime is frozen and the browser is not.** Flash Player content is blocked in current browsers, so a browser app now depends on an enterprise-controlled browser build, a Ruffle-style emulator, or a desktop wrapper. Every OS update is an unplanned project.
- **Toolchain supply is the risk, not the code.** The Flex SDK needs a Java that is old enough, the debug player needs a 32-bit runtime, and the compiler does not run on ARM CI agents. Pinning a container image is the only way to keep a build reproducible.
- **Dependencies are dead projects.** Starling, Feathers, Robotlegs, Swiz, as3-signals and as3corelib all have unmaintained forks; a security fix in a dependency is something you write yourself.
- **No static analysis.** Without a linter, a 200-file Flex app's only automated quality gate is the compiler. Review discipline and the defect table above are the substitute.
- **Memory leaks are the default failure.** The listener/root model means an app that "works" for an hour leaks for a day. `System.totalMemory` trending upward after open/close cycles is the only reliable signal, and it needs a debug player.
- **Hiring is the binding constraint.** The people who know AVM2 internals are the people who wrote it in 2010; a replacement project is usually cheaper than a rewrite by the current team.

What still works well: the display list is a genuinely good immediate-mode-ish scene graph for UI, `EventDispatcher` is a sane observer model, `Vector.<T>` is fast, and a SWF is a single file you can hand to someone. That combination is why kiosks and signage still run it.

## History and versions

- **1998–2000**: Flash 4's timeline actions; Flash 5 introduces ActionScript 1, a prototype-based ES3 dialect with `on(release)` handlers on clips.
- **2003**: Flash MX 2004 ships ActionScript 2 — classes and packages as compiler sugar over the prototype model, still on AVM1. `#initclip`, `[Event]` metadata, and `Object.registerClass`.
- **2006**: Flash Player 9 ships AVM2 and ActionScript 3, a genuine static class-based language with E4X, `EventDispatcher`, and a new bytecode (ABC). AS2 and AS3 SWFs coexist but cannot share objects.
- **2008**: Flash Player 10 adds 3D transforms, `Vector.<T>`, `drawTriangles`, and dynamic sound. AIR 1.0 launches the same year.
- **2011**: Flash Player 11 introduces Stage3D (Molehill), which is what Starling and Away3D build on.
- **2013**: Flash Player 11.4 adds ActionScript Workers and the concurrency model that survives today.
- **2017**: Apache Flex ships 4.16.1, the last release; Apache Royale begins emitting JavaScript from AS3/MXML.
- **2019**: HARMAN takes over AIR development from Adobe.
- **2020**: Flash Player 32.0.0.465 is the final build; Adobe ends support on 31 December and blocks content from 12 January 2021. AIR, Royale, and Ruffle carry on.
- **Since 2021**: maintenance, emulation, and migration. Check the current AIR SDK and Royale release rather than trusting any date in this file.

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
13. `Dictionary` caches use weak keys where the cache is meant to be collectable.

## Primary sources and version checks

Check the AIR SDK release notes and the Royale release page before relying on any feature above; both projects move without a public roadmap, so every date in this file is a snapshot rather than a promise. The Flash Player end-of-life notice is the authority on what no longer runs in a browser, and it is the page to quote when someone proposes "just put it back in the browser". For anything already in production, the version that matters is the one baked into your build container, not the newest one published.

- [AIR SDK documentation](https://airsdk.dev/docs/)
- [AIR SDK from HARMAN](https://airsdk.harman.com/)
- [Apache Royale](https://royale.apache.org/)
- [Apache Flex](https://flex.apache.org/)
- [Flash Player end-of-life notice from Adobe](https://www.adobe.com/products/flashplayer/end-of-life.html)
