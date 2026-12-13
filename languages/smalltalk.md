# Smalltalk

**एक नज़र में (हिंदी):** पहली शुद्ध object-oriented भाषा — सब कुछ object, सब कुछ message। आज Pharo में ज़िंदा।

| | |
|---|---|
| पहला रिलीज़ | 1972 (Smalltalk-80 defined the standard) — Alan Kay, Dan Ingalls, Adele Goldberg, Xerox PARC |
| Paradigm | Pure object-oriented, message passing, live image-based |
| Typing | Dynamic, untyped messages |
| File extension | `.st, .cs (changeset)` |

## 1. What it is

In Smalltalk everything is an object and computation is messages sent to objects. The system is a live image you modify while it runs, with a browser, debugger and inspector in the same environment — the origin of the modern IDE.

**Used for:** teaching OOP, live-programming research, Pharo business apps, legacy financial systems, Seaside web apps.

## 2. Syntax at a glance

```smalltalk
| gst total |
gst := 0.18.
total := (1000 + 500) * (1 + gst).
Transcript showln: 'Total: ', total printString
```

`:=` assigns; `.` ends statements; `| |` declares temporaries. Messages are unary, binary or keyword (`at:put:`). No syntax for control flow — `ifTrue:` is a message.

## 3. Token colours

| Token | Example in Smalltalk | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `self, super, nil` | #569CD6 blue / #C678DD purple |
| String | `'Total: '` | #CE9178 orange / #98C379 green |
| Comment | `"note"` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `showln:` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Object` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** The purest object model; unmatched live debugging; Pharo is actively developed.

**Weak at:** Small industry presence; image-based workflow feels alien; few libraries.

## 5. Use it when

- **Use it when:** you teach OOP properly or want a live programming environment.
- **Avoid when:** mainstream product development.

## 6. Ecosystem

Tools: Pharo, Squeak, VisualWorks, Seaside and Glamorous Toolkit.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
