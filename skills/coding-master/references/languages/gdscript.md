# GDScript (Godot)

## Poster

| Fact | Value |
|---|---|
| Paradigm / type system | Imperative and object-oriented, Python-flavoured syntax; dynamic by default with optional static typing (`var hp: int`, `-> void`, `Array[int]`); single inheritance from `Node`, `RefCounted`, `Resource` or `Object` |
| Runtime or VM | Godot's own script VM inside the engine (not CPython, not a JIT); scripts are attached to engine objects and run on the main thread unless moved to a `Thread` |
| Package and build tool | No package manager — `project.godot`, scenes (`.tscn`) and resources (`.tres`) are the project; export with `godot --headless --export-release "Preset" out/` using `export_presets.cfg` and the export templates |
| Test runner | GUT or GdUnit4 as add-ons; plain `assert()` plus a headless scene run for smoke tests; `--headless --script res://tests/run.gd` for CI |
| Linter | The editor's own parser warnings (`untyped_declaration`, `unsafe_*`, `shadowed_variable`), promoted to errors per project in Project Settings → Debug → GDScript |
| Formatter | No official formatter; the style guide plus `gdformat` (GDScript Toolkit) if the team wants one |
| Debugger | In-editor debugger with breakpoints, stack, watch and remote scene tree; `breakpoint` keyword; `print`/`print_verbose`/`push_error`; remote debug over the network |
| Profiler | Debugger → Profiler (per-frame script time), Monitors tab, `Performance.get_monitor()` and `Time.get_ticks_usec()` |

## Snapshot

GDScript is the built-in scripting language of the Godot engine: an engine-coupled language, not a general-purpose one. Everything you write lives on an engine object — a `Node` in the scene tree, a `Resource` on disk, or a `RefCounted` value — and the engine decides when it runs. `Node` instances are reference-counted only through the tree: a node added to the tree is owned by its parent and is destroyed by `queue_free()` or by freeing the parent, while `RefCounted`/`Resource` objects die when the last reference drops. That single distinction produces the most common GDScript crash: a script holding a node reference after the node was freed, then calling a method on it. Static typing is optional and erased at run time, but it is not cosmetic — typed code is measurably faster because the VM can skip variant dispatch, and typed declarations let the editor catch whole classes of mistakes before the game starts. Signals (`signal hit(damage)`) are the engine's observer mechanism and `await` turns them into straight-line code, which makes GDScript's concurrency story "one main thread plus awaits" — real parallelism requires `Thread` and manual locking, and the scene tree itself is not thread-safe. Today it is the default language for Godot 4 games on desktop, mobile, web and consoles, and the language most Godot users never leave.

## Project structure

```
project/
  project.godot            engine config: autoloads, input map, display, physics layers
  export_presets.cfg       every export target; templates must be installed to match the engine version
  .godot/                  import cache and generated metadata — gitignored, never edited by hand
  addons/                  GUT/GdUnit4, plugins, each with its own plugin.cfg
  assets/                  source art and audio; .import files sit next to them and ARE committed
  scenes/
    main.tscn              one scene per screen or reusable piece
    player/player.tscn
  scripts/
    player/player.gd       script paths mirror the scene paths
    autoload/game_state.gd registered in project.godot as a singleton
  resources/
    enemies/goblin.tres    data as Resource files, not constants in code
  tests/                   GUT suites, run headless in CI
```

Three layout rules that prevent most of the pain: keep one script per scene file and name them alike (`player.tscn` + `player.gd`), put shared state in an autoload rather than in `get_node("/root/...")` string paths, and move tuning numbers into `Resource` files so designers can change them without touching code. The classic mistake is a script reaching across the tree with absolute paths (`get_node("../../UI/HUD")`), which breaks the moment the scene is reused — use signals up and `@export`/`%UniqueName` down.

## Toolchain

```bash
# open the project (editor) or run it
godot --path . --editor
godot --path . 

# headless run: CI smoke test, no window, no audio
godot --headless --path . --quit-after 300        # 300 frames then exit

# run a single script as a program, for tests and tools
godot --headless --path . --script res://tests/run.gd

# export: templates must match the engine version exactly
godot --headless --path . --export-release "Linux/X11" build/game.x86_64
godot --headless --path . --export-debug "Web" build/web/index.html

# import assets and refresh the .godot cache without opening the editor
godot --headless --path . --import

# treat every script warning as an error (per project setting, checked in CI)
#   project.godot: [debug] gdscript/warnings/untyped_declaration=2

# GDScript Toolkit, if the team formats
gdformat scripts/ && gdlint scripts/
```

Pin the engine version in CI and in `project.godot`'s `config/features`; a project opened by a newer minor version rewrites resource formats and cannot go back. Export templates are versioned separately from the editor and a mismatch fails the export with "No export template found".

## Idioms that matter

- **Type every variable and every signature.** `var hp: int = 10`, `func take_damage(amount: int) -> void:` — typed code runs faster and the editor catches `null` misuse. Use `@warning_ignore("untyped_declaration")` only where a variant is genuinely required.
- **`@onready` resolves node paths once, before `_ready` runs.** `@onready var sprite: Sprite2D = $Sprite2D` is the idiomatic way to cache a child; `$Path` inside `_process` re-resolves the path every frame.
- **`%UniqueName` survives scene restructuring.** Mark the node "Access as Unique Name" in the editor and use `%HUD` instead of `$UI/HUD`; it is the supported way to reach a node from a scene that will be re-parented.
- **Signals up, exports down.** A child emits `signal died`; the parent connects and decides what happens. A parent passes dependencies to the child through `@export`, never through a hard-coded tree path.
- **`queue_free()` is deferred, `free()` is immediate.** After `queue_free()` the object is still alive this frame; anything that touches it in the same frame still works, which hides the bug until the frame after.
- **Connect signals in the editor or in code, not both.** `button.pressed.connect(_on_pressed)` in `_ready` plus an editor connection runs the handler twice.
- **`await` on a signal needs a live emitter.** `await get_tree().create_timer(1.0).timeout` is the standard delay; awaiting a signal on a node that gets freed leaves the coroutine suspended forever and leaks its state.
- **Use `Callable` for callbacks, not strings.** `timer.timeout.connect(_tick.bind(index))` replaces the old `connect("timeout", self, "_tick")` string form and is type-checked.
- **Physics in `_physics_process`, visuals in `_process`.** Movement of `CharacterBody2D`/`RigidBody` goes in `_physics_process(delta)`; frame-rate-dependent input polling in `_process` makes physics jitter at high refresh rates.
- **Layers and masks are bitmasks, not names.** `collision_layer = 1 << 2` is layer 3; document the bit meaning once in a constants file, or two systems will silently pass through each other.
- **Prefer `Resource` data over constants.** `@export var stats: EnemyStats` lets a designer add a new enemy with no code change; a `const` table forces a merge conflict.
- **`class_name` makes a global type, and it is a public API.** Renaming one breaks every scene that references it by name; keep them few and stable.
- **`preload` at parse time, `load` at run time.** `preload("res://x.tscn")` is resolved by the parser and cannot take a variable path; `load()` hits disk and belongs behind a loading screen or `ResourceLoader.load_threaded_request`.
- **Autoloads are global mutable state.** One `GameState` singleton is a design decision; five of them are a testing problem, because none of them can be swapped in a test.
- **`assert()` is stripped in release builds.** Never validate input with it; use an explicit branch plus `push_error` for conditions that must hold in production.

## Top defects

| Defect | How it shows up | Fix |
|---|---|---|
| Using a freed node | `Invalid access to property or key 'x' on a base object of type 'Previously freed instance'` | Check `is_instance_valid(ref)` before use, or `weakref()`; clear cached refs in `_exit_tree` |
| Node path resolved before the node exists | `Invalid get index ... (on base: 'null instance')` at `_ready` | Use `@onready`, `%UniqueName`, or move the lookup after `add_child()` |
| Signal connected twice | Handler fires twice; damage applied double, sounds overlap | Connect once (editor **or** code); guard with `is_connected()`; use `CONNECT_ONE_SHOT` for one-shots |
| `queue_free()` then use in the same frame | Works in the editor, crashes or double-counts in a build | Null the reference and stop; do cleanup in `_exit_tree` |
| Physics moved in `_process` | Jitter, tunnelling through walls, frame-rate-dependent speed | Move to `_physics_process`; scale by `delta`; use `move_and_slide()` |
| `delta` ignored | Speed changes with frame rate; fast machines run the game faster | Multiply every rate by `delta`; never by `Engine.get_frames_per_second()` |
| Awaiting a signal that never fires | Coroutine never resumes; the state it holds leaks; loading screen never hides | Await with a timeout (`create_timer`), or use a state machine with an explicit failure path |
| Heavy work in `_process` | Frame time spikes, GC hitches, mobile thermal throttling | Cache results, throttle to a timer, move to a thread, or use `VisibleOnScreenNotifier` to skip off-screen work |
| `load()` inside a loop or per spawn | Multi-frame stalls and disk churn during gameplay | `preload` constants, cache in a dictionary, or `ResourceLoader.load_threaded_request` |
| Absolute tree paths between scenes | Scene works alone, breaks when instanced elsewhere | Signals up, `@export` down, groups for broadcast |
| Instancing without adding to tree, then awaiting `_ready` | `await` hangs; the node's children are not ready | `add_child()` first, then `await node.ready` |
| Integer division for game maths | `5 / 2 == 2`; damage and lerp values silently floor | Use floats (`5.0 / 2.0`), `lerp`, `remap`; keep integers only for counts and ids |
| Untyped arrays holding mixed values | Runtime "invalid call" deep in a loop | `Array[Enemy]`, `Dictionary[String, int]`; type the loop variable |
| Autoload order assumed | `null` on a singleton that has not been instantiated yet | Order matters in project settings; initialise lazily or in `_ready` of the consumer |
| `class_name` collides with an engine class | "Class 'X' hides a global script class" | Rename; do not shadow `Node`, `Timer`, `Resource` |
| Editor-only code shipped | `@tool` script runs in the exported game and errors | Guard with `if Engine.is_editor_hint(): return` at the top |
| Input handled in `_input` and `_unhandled_input` | Actions fire twice, or UI eats keys silently | Use `_unhandled_input` for gameplay, `_input` for global hotkeys, and `set_input_as_handled()` |
| Freeing a node inside its own signal | "Object was freed while emitting signal" | `queue_free()`, or `call_deferred("queue_free")` |

## Debugging

The editor debugger is the fastest path: run the scene with the Debugger panel open, and the stack, the locals, the remote scene tree and the profiler are one click apart. When the game only breaks on a device, start the same project with remote debug enabled and the editor connects over the network. For anything headless, `print` plus `push_error`/`push_warning` is not a poor substitute — it is how CI reports failures, because those go to stderr with the script and line attached.

```bash
# run headless and stop after N frames — the standard CI smoke test
godot --headless --path . --quit-after 600

# run one script, print and exit non-zero on failure
godot --headless --path . --script res://tests/smoke.gd

# verbose engine logging (also settable in project settings)
godot --path . --verbose

# frame timing without the editor
#   print(Performance.get_monitor(Performance.TIME_PROCESS))
#   print(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
#   print(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))
```

Three tells:

1. **`Previously freed instance`** — a cached reference outlived the node. Find the cache, not the call: `is_instance_valid()` at the boundary, and clear it in `_exit_tree`.
2. **`on base: 'null instance'`** — a path or `load()` returned `null`. Print the path and check the scene's node name in the editor; renamed nodes are the usual cause.
3. **Orphan node count climbing in Monitors** — nodes created and never added to the tree (or removed without freeing). Each `Node.new()` needs an `add_child()` or an explicit `free()`.

## Error decoder

| Message | What it means | What to do |
|---|---|---|
| `Invalid get index 'x' (on base: 'null instance')` | The object is `null`: bad `$Path`, `%Name`, or a `load()` that failed | Verify the node name in the scene; use `@onready`; print the path once |
| `Invalid access to property or key 'x' on a base object of type 'Previously freed instance'` | The node was freed and the reference was kept | `is_instance_valid()`, clear refs in `_exit_tree`, prefer `weakref()` for long-lived caches |
| `Node not found: "UI/HUD"` | The path is relative to the script's node and does not match the tree | Use an absolute path from `/root` only for autoloads; otherwise `%UniqueName` or an export |
| `Parser Error: Expected end of statement` | Usually a missing `:` after `if`/`for`/`func`, or mismatched indentation | Check the reported line and the one above; GDScript is indentation-sensitive |
| `Identifier "x" not declared in current scope` | Typo, wrong scope, or a `class_name` that has not been imported | Declare it, or check the global class name in the editor |
| `Cannot infer the type of "x" variable because the value doesn't have a set type` | `:=` on an expression whose type is `Variant` (a `Dictionary` lookup, `get()`) | Annotate explicitly (`var x: int = d["x"]`) or cast |
| `Invalid call. Nonexistent function 'x' in base 'y'` | Wrong object, wrong engine version, or a method renamed in 4.x | Check the class in the docs for the engine version in use |
| `Too many arguments for "x" call` | Signature drift — often 3.x tutorials pasted into a 4.x project | Read the signature in the editor tooltip; 4.x renamed `instance()` → `instantiate()` |
| `Class "X" hides a global script class` | A `class_name` duplicates an engine or project class | Rename the script class |
| `Cannot change this state while flushing queries` | `add_child`/`free` from inside a physics query or signal flush | `call_deferred("add_child", node)` |
| `Signal "x" is already connected` / handler runs twice | Editor connection plus code connection | Connect in one place only |
| `Failed to load resource "res://..."` | Path moved, or the file was deleted but the `.import` file remains | Re-import (`godot --headless --import`) and fix the path |
| `No export template found at ...` | Export templates missing or a version mismatch with the editor | Install matching templates; check `godot --version` in CI |
| `Can't open file from a non-existent path` on export | `export_presets.cfg` points at a missing build directory | Create the output directory in CI before exporting |
| `@export` property not showing in the inspector | Type not exportable, or the script failed to parse | Use an exportable type (`int`, `float`, `String`, `Resource`, `NodePath`, `Array[Resource]`); fix parse errors first |

## Performance

GDScript is interpreted, so the wins are in *how much code runs per frame*, not in micro-optimising a line. Measure with the Profiler (per-frame script time, sorted by function) and with Monitors (object count, orphan nodes, draw calls, physics pairs). On mobile, thermal throttling makes a 60 fps desktop build look fine while the phone drops frames after two minutes — profile on the device.

Wins, in order:

1. Type your variables and signatures. Untyped code goes through variant dispatch on every operation; typed code is the cheapest large win available without rewriting logic.
2. Cut work per frame: throttle AI and pathfinding to a timer, skip off-screen nodes with `VisibleOnScreenNotifier2D`, and disable `_process` on nodes that do not need it (`set_process(false)`).
3. Cache node lookups and `load()` results; resolve once in `_ready`, never in a loop.
4. Batch: one `MultiMeshInstance` instead of a thousand nodes, `Tween` instead of per-frame lerp code, `AnimationPlayer` instead of hand-rolled state timing.
5. Object churn is the real cost — spawning and freeing bullets every shot produces hitches. Pool them.
6. Only then consider a `Thread` for heavy pure computation (procedural generation, pathfinding graphs), with `call_deferred` back to the main thread for anything that touches the scene tree.

## Security

A Godot game ships its scripts to the player, readable and modifiable; there is no secrecy on the client. Treat everything in the exported package as public: no API keys, no admin credentials, no "hidden" logic that awards items.

- **Never embed secrets.** An API key in `project.godot` or a `.gd` file is in the PCK. Route privileged calls through your own server with a player token.
- **Validate on the server.** Scores, purchases, unlocks and inventory changes must be confirmed server-side; a client-side check is a suggestion.
- **Sanitise anything you render or execute.** `Expression.parse()` and `str_to_var`/`bytes_to_var` on untrusted save data allow arbitrary behaviour — never parse a save file you did not write, and validate with a schema when you must.
- **Treat save files as hostile input.** A save loaded from a shared folder can be crafted; validate ranges, clamp numbers, and cap sizes before allocating.
- **`load()` on a user-supplied path** is arbitrary resource loading; whitelist paths instead.
- **Lock down the export.** Strip debug symbols and disable remote debug in release presets; an open remote debug port on a shipped build is a remote code path.
- **Check dependency licences** for add-ons and asset packs before shipping commercially, and keep the attribution the licence requires.

## Review checklist

- Every script opens with typed declarations; no unexplained `Variant`.
- No `get_node("../../...")` between scenes — signals up, exports down, `%UniqueName` where needed.
- Every cached node reference has a validity check or a clear lifetime that outlives the node.
- Signals connected in exactly one place; one-shot signals use `CONNECT_ONE_SHOT`.
- Movement in `_physics_process`, visuals in `_process`, everything rate-scaled by `delta`.
- No `load()` or `get_node()` inside `_process` or a per-frame loop.
- Autoloads: each one justified, initialisation order explicit, no autoload used as a scratchpad.
- Collision layers and masks documented in one place and used consistently.
- `@tool` scripts guarded by `Engine.is_editor_hint()`.
- Save/load validates and clamps before use; no `bytes_to_var` on foreign data.
- No secrets in the project; privileged actions go through the server.
- Export presets tested on the target platform, not only on desktop; CI exports at least one target per release.

## Primary sources and version checks

- [GDScript reference](https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_basics.html)
- [GDScript style guide](https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_styleguide.html)
- [Signals](https://docs.godotengine.org/en/stable/getting_started/step_by_step/signals.html)
- [Exporting projects](https://docs.godotengine.org/en/stable/tutorials/export/index.html)
- [Overview of debugging tools](https://docs.godotengine.org/en/stable/tutorials/debug/overview_of_debugging_tools.html)
- [Godot releases and changelogs](https://github.com/godotengine/godot/releases)

Version-sensitive: the 3.x → 4.x break (`instance()` → `instantiate()`, `yield` → `await`, `Spatial` → `Node3D`, typed arrays added in 4.0) means most tutorials online do not apply unchanged. Confirm the engine version from `project.godot`'s `config/features` before trusting any snippet, and re-check export-template availability for the exact version in CI.
