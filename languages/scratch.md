# Scratch

**एक नज़र में (हिंदी):** बच्चों की ब्लॉक-आधारित भाषा (MIT) — टाइपिंग नहीं, ब्लॉक जोड़ो। दुनिया भर में स्कूलों में कोडिंग की पहली सीढ़ी।

| | |
|---|---|
| पहला रिलीज़ | 2007 (Scratch 3 in 2019) — MIT Media Lab, Mitchel Resnick's Lifelong Kindergarten group |
| Paradigm | Visual, event-driven, block-based; sprite/script model |
| Typing | None — blocks enforce shapes, values are loosely typed |
| Memory | Managed by the runtime; no explicit memory concepts |
| File extension | `.sb3, .sb2 (project files)` |
| Current version | Scratch 3.0 (browser and offline editor) |
| TIOBE, Dec 2026 | 12 (1.45%) |

## 1. What it is and where it is used

Scratch is a visual programming environment where programs are built by snapping coloured blocks together. It teaches sequencing, loops, conditionals, events, variables and message passing without syntax errors, and has over a hundred million registered young users.

**Used for:** primary and middle-school computing education, computational-thinking courses, simple games and animations, teacher training, introductory robotics (with extensions).

## 2. Syntax foundations

```scratch
when green flag clicked
set [total v] to (0)
set [gst v] to (0.18)
repeat (length of [amounts v])
    change [total v] by (item (i) of [amounts v])
    change [i v] by (1)
end
say (join [Total: ] ((total) * ((1) + (gst))))
```

Scripts start with a hat block (`when green flag clicked`) and run top to bottom. Blocks only fit if the types match, so the syntax cannot be wrong — the learning is in the logic. Variables can be local to a sprite or global.

## 3. Syntax highlighting — this language's tokens

How Scratch source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Scratch | Colour |
|---|---|---|
| Keyword | `when, set, repeat` | #569CD6 blue / #C678DD purple |
| Control keyword | `if, else, wait until` | #C586C0 mauve / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `say` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Sprite` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |
| Operator | `*` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Scratch does not use text colours — colour is semantic by category: motion is blue, looks purple, sound pink, events yellow, control orange, sensing light blue, operators green, variables orange-red, my blocks pink.

## 4. Strengths

- Zero syntax barrier — beginners focus on logic and creativity.
- Immediate visual feedback with sprites and sound.
- Free, browser-based, works on low-cost hardware.
- Huge community and teacher resources in many languages, including Hindi.
- Natural bridge to text languages through the same concepts.

## 5. Weaknesses and traps

- Cannot build real software products.
- No functions with return values, no data structures beyond lists.
- Performance and project size are limited.
- Block-only workflow feels slow once concepts are known.
- Not accepted as professional experience.

## 6. Common mistakes

- Forgetting to reset variables when the green flag is clicked.
- Using `forever` loops without a `wait`, freezing the project.
- Confusing sprite-local and global variables.
- Copying scripts between sprites and expecting shared state.
- Building everything in one sprite instead of using clones.

## 7. Best practices in 2026

- Name variables clearly and initialise them in a setup script.
- Use custom blocks (My Blocks) instead of duplicating scripts.
- Keep one script per behaviour; use broadcast messages to coordinate.
- Comment your scripts so a teacher can follow the logic.
- Move to Python or JavaScript once loops and conditions are solid.
- Save and share projects through the Scratch studio for feedback.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Editor | scratch.mit.edu, Scratch Desktop |
| Extensions | micro:bit, LEGO, video sensing |
| Community | Scratch studios, teacher accounts |
| Alternatives | Blockly, Snap!, Code.org |
| Next steps | Python with turtle, JavaScript with p5.js |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Scratch idiom: events, broadcasts and sprite-local state | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you teach programming to children or introduce computational thinking.
- **Avoid when:** anything that must run as real software or be maintained professionally.
- **Compared with:** the gentlest entry point there is; Blockly and Snap! are its closest relatives; Python is the natural next language.
