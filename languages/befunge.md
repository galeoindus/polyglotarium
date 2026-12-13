# Befunge

**एक नज़र में (हिंदी):** esoteric भाषा — code 2D ग्रिड में चलता है, pointer चारों दिशाओं में घूम सकता है। मज़े और हैकिंग चैलेंज के लिए।

| | |
|---|---|
| पहला रिलीज़ | 1993 — Chris Pressey |
| Paradigm | Esoteric, stack-based, two-dimensional control flow |
| Typing | Stack of integers only |
| File extension | `.bf, .befunge` |

## 1. What it is

In Befunge the program is a two-dimensional grid and an instruction pointer moves through it, changing direction with `<`, `>`, `^`, `v`. It was designed to be hard to compile and fun to write, and appears in code-golf and security puzzles.

**Used for:** programming puzzles, esolang research, teaching unusual control flow, CTF challenges.

## 2. Syntax at a glance

```befunge
"!dlroW ,olleH">:#,_@
```

Instructions are single characters. Digits push numbers; `+`, `-`, `*` operate on the stack; `@` ends the program; `"` toggles string mode.

## 3. Token colours

| Token | Example in Befunge | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `>, <, ^, v` | #569CD6 blue / #C678DD purple |
| String | `"` | #CE9178 orange / #98C379 green |
| Comment | `(no comments in classic Befunge)` | #6A9955 green / #5C6370 grey |
| Number | `0-9` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `:` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `p` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `$` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Genuinely fun; teaches stack machines and unusual control flow.

**Weak at:** Deliberately impractical; no real use in software.

## 5. Use it when

- **Use it when:** you want a puzzle or a teaching demo about control flow.
- **Avoid when:** any real program.

## 6. Ecosystem

Tools: Befunge-93 interpreters, PyFunge, online playgrounds.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
