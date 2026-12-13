# AppleScript

**एक नज़र में (हिंदी):** Mac ऑटोमेशन की भाषा — Finder, Mail, Safari को अंग्रेज़ी जैसे वाक्यों से चलाओ।

| | |
|---|---|
| पहला रिलीज़ | 1993 — Apple |
| Paradigm | Procedural, natural-language-like, event-driven automation |
| Typing | Dynamic, weak; Apple events carry typed data |
| File extension | `.scpt, .applescript, .scptd` |

## 1. What it is

AppleScript drives macOS applications through Apple events, using sentences like `tell application "Finder" to ...`. It is the historical glue for Mac automation, now often replaced by Shortcuts, JavaScript for Automation or shell scripts.

**Used for:** macOS automation, batch file operations, app integration, legacy publishing workflows.

## 2. Syntax at a glance

```applescript
tell application "Finder"
    set theFiles to every file of folder "Invoices" of desktop
    return (count of theFiles)
end tell
```

`tell ... end tell` targets an application. Commands read like English but are strict. `osascript` runs scripts from the terminal.

## 3. Token colours

| Token | Example in AppleScript | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `tell, set, end` | #569CD6 blue / #C678DD purple |
| String | `"Invoices"` | #CE9178 orange / #98C379 green |
| Comment | `-- note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `count` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `application` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `theFiles` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Simple automation of Mac apps without a compiler.

**Weak at:** Slow, brittle across app updates, and rarely maintained; Apple is de-emphasising it.

## 5. Use it when

- **Use it when:** you automate a Mac-only workflow with apps that expose Apple events.
- **Avoid when:** cross-platform work, or anything needing reliability at scale.

## 6. Ecosystem

Tools: Script Editor, osascript, Shortcuts, JavaScript for Automation.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
