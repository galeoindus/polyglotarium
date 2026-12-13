# Brainfuck

**एक नज़र में (हिंदी):** सबसे छोटी Turing-complete भाषा — आठ कमांड, एक tape। सीखने के लिए नहीं, समझने के लिए।

| | |
|---|---|
| पहला रिलीज़ | 1993 — Urban Müller |
| Paradigm | Esoteric, imperative, tape-and-pointer machine |
| Typing | None; one byte per cell |
| File extension | `.bf, .b` |

## 1. What it is

Brainfuck has eight commands operating on a tape of byte cells and a data pointer. It is Turing complete, minimal, and useful mainly for understanding what a machine model really needs.

**Used for:** teaching computability, esolang collections, code golf, obfuscation puzzles.

## 2. Syntax at a glance

```brainfuck
++++++++++[>++++++++++<-]>+.
```

`+`/`-` change the current cell, `>`/`<` move the pointer, `.` outputs, `,` inputs, `[`/`]` loop while the cell is non-zero.

## 3. Token colours

| Token | Example in Brainfuck | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `[ ]` | #569CD6 blue / #C678DD purple |
| String | `none` | #CE9178 orange / #98C379 green |
| Comment | `any other character is ignored` | #6A9955 green / #5C6370 grey |
| Number | `+ -` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `.` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `>` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `<` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** The smallest possible illustration of a Turing machine.

**Weak at:** Unusable for any real task; painful to read or write.

## 5. Use it when

- **Use it when:** you explain computability or minimal instruction sets.
- **Avoid when:** literally everything else.

## 6. Ecosystem

Tools: interpreters in a dozen languages, online visualisers.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
