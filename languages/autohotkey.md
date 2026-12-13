# AutoHotkey

**एक नज़र में (हिंदी):** Windows ऑटोमेशन का सबसे लोकप्रिय टूल — हॉटकी, माउस क्लिक, फ़ॉर्म भरना सब script से।

| | |
|---|---|
| पहला रिलीज़ | 2003 (v2 in 2022) — Chris Mallett |
| Paradigm | Procedural scripting, event-driven hotkeys |
| Typing | Dynamic, weak |
| File extension | `.ahk, .ahk2` |

## 1. What it is

AutoHotkey automates Windows input: keyboard shortcuts, text expansion, window control and GUI automation. Version 2 modernised the syntax into a proper expression-based language.

**Used for:** hotkeys and text expansion, filling repetitive forms, remapping keys, small Windows utilities, RPA-style automation.

## 2. Syntax at a glance

```autohotkey
#Requires AutoHotkey v2.0
gst := 0.18

^j:: {
    Send "Total: " . Format("{:.2f}", 1500 * (1 + gst))
}
```

`^j::` binds Ctrl+J. v2 uses expressions, functions and `:=` assignment; v1 scripts are not compatible.

## 3. Token colours

| Token | Example in AutoHotkey | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `#Requires, if, return` | #569CD6 blue / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `; note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `Format` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `Gui` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `gst` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Instant productivity for repetitive Windows work; tiny footprint.

**Weak at:** Windows-only; scripts are hard to maintain; security software may flag automation.

## 5. Use it when

- **Use it when:** you repeat the same clicks or typing on Windows every day.
- **Avoid when:** cross-platform automation, or anything touching credentials.

## 6. Ecosystem

Tools: AutoHotkey v2, AHK Studio, Pulover's Macro Creator.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
