# Ladder Logic

**एक नज़र में (हिंदी):** PLC की भाषा — फैक्ट्री की मशीनें इसी से चलती हैं। इलेक्ट्रीशियन का circuit diagram ही program है।

| | |
|---|---|
| पहला रिलीज़ | 1968 (Modicon, request of GM) — Modicon (now Schneider Electric), with General Motors |
| Paradigm | Graphical, relay-logic based, cyclic scan execution |
| Typing | Typed tags per PLC platform |
| File extension | `.lad, .rss, .acd` |

## 1. What it is

Ladder logic draws electrical relay circuits: rungs with contacts (conditions) and coils (outputs), scanned top to bottom thousands of times a second. It is defined in IEC 61131-3 and remains the dominant industrial control language.

**Used for:** factory automation, machine control, conveyor and valve sequencing, safety interlocks, water treatment, packaging lines.

## 2. Syntax at a glance

```ladder-logic
Rung 1:  |--[ Start ]--[ /Stop ]----------------( Motor )--|
Rung 2:  |--[ Motor ]--[ Sensor_High ]--------------( Alarm )--|
Rung 3:  |--[ Reset ]---------------------------------( Alarm )--/
```

`[ ]` is a normally-open contact, `[ / ]` normally-closed, `( )` a coil. Each scan reads inputs, solves rungs left to right, then writes outputs.

## 3. Token colours

| Token | Example in Ladder Logic | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `TON, TOF, CTU` | #569CD6 blue / #C678DD purple |
| String | `STRING tag` | #CE9178 orange / #98C379 green |
| Comment | `Rung comment` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `ADD` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `AOI` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `Motor` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Readable by electricians; extremely reliable; standard across vendors.

**Weak at:** Poor for complex logic and data; vendor lock-in; hard to test and version.

## 5. Use it when

- **Use it when:** you control physical machinery with interlocks and sequences.
- **Avoid when:** data processing or anything non-industrial.

## 6. Ecosystem

Platforms: Allen-Bradley (Studio 5000), Siemens TIA Portal, Codesys, OpenPLC.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
