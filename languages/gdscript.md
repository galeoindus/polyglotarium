# GDScript

**एक नज़र में (हिंदी):** Godot गेम इंजन की भाषा — Python जैसी आसान, गेम्स के लिए बनी। इंडी डेवलपर्स की पहली पसंद।

| | |
|---|---|
| पहला रिलीज़ | 2014 (Godot 1.0); GDScript 2.0 with Godot 4 — Juan Linietsky and Ariel Manzur (Godot Engine) |
| Paradigm | Object-oriented, script-per-node, event-driven |
| Typing | Dynamic with optional static typing (Godot 4 encourages hints) |
| Memory | Reference counted with manual `free()` for some objects |
| File extension | `.gd, .tscn, .tres` |
| Current version | Godot 4.x (2025–26) |
| TIOBE, Dec 2026 | not ranked |

## 1. What it is and where it is used

GDScript is Godot's built-in scripting language: Python-like syntax, signals for events, and a script attached to each node in the scene tree. It is optimised for fast iteration in game development rather than general software.

**Used for:** 2D and 3D indie games, game prototypes, tools inside Godot, educational game projects, mobile and web games.

## 2. Syntax foundations

```gdscript
extends Node

const GST := 0.18

var orders := [
    {"id": "A1", "amount": 1000.0, "status": "paid"},
    {"id": "A2", "amount": 500.0, "status": "cancelled"},
]

func total() -> float:
    var sum := 0.0
    for o in orders:
        if o.status == "cancelled":
            continue
        sum += o.amount
    return sum * (1.0 + GST)

func _ready() -> void:
    print("Total: ", total())
```

`extends` sets the base class (usually a node type). `func` defines functions; `_ready` and `_process` are engine callbacks. Signals connect nodes: `button.pressed.connect(_on_pressed)`. `:=` infers a type.

## 3. Syntax highlighting — this language's tokens

How GDScript source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in GDScript | Colour |
|---|---|---|
| Keyword | `extends, func, var, const` | #569CD6 blue / #C678DD purple |
| Control keyword | `return, if, for, await` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Node` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `:=` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Engine callbacks (`_ready`, `_process`) often get a distinct colour; `@export` and `@onready` annotations take the decorator colour.

## 4. Strengths

- Very easy to learn for anyone who knows Python.
- Tight integration with the Godot editor and scene tree.
- Fast iteration — no compile step.
- Free and open source, with no royalties.
- Good enough performance for most indie games.

## 5. Weaknesses and traps

- Only usable inside Godot.
- Slower than C# or C++ for heavy computation.
- Smaller ecosystem than Unity's C#.
- Dynamic typing can hide errors without hints.
- Fewer learning resources than mainstream languages.

## 6. Common mistakes

- Ignoring static typing hints and shipping type errors.
- Forgetting to `queue_free()` nodes, leaking memory.
- Doing heavy work in `_process` every frame.
- Coupling scripts tightly instead of using signals.
- Using `get_node()` by long paths instead of `@onready` references.

## 7. Best practices in 2026

- Add type hints to every variable and function signature.
- Communicate between nodes with signals, not direct references.
- Keep `_process` light; use timers and physics callbacks.
- Organise scenes into reusable components.
- Profile with Godot's built-in profiler before optimising.
- Use C# or GDExtension only for measured hotspots.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Engine | Godot 4 |
| Editor | Godot editor |
| Language options | GDScript, C#, C++ via GDExtension |
| Assets | Godot Asset Library |
| Export | Windows, Linux, macOS, Android, iOS, web |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the GDScript idiom: the scene tree, signals and node lifecycle callbacks | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you make games in Godot, especially 2D or small-team 3D projects.
- **Avoid when:** large 3D productions needing console support and a big asset store, or non-game software.
- **Compared with:** friendlier than C# for Godot work, much slower for heavy logic; Unity's C# has the larger ecosystem.
