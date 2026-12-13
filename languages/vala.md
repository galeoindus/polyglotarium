# Vala

**एक नज़र में (हिंदी):** GNOME के लिए बनी भाषा — C# जैसी syntax, C जैसी गति, GObject के साथ।

| | |
|---|---|
| पहला रिलीज़ | 2006 — Jürg Billeter and Raffaele Sandrini |
| Paradigm | Object-oriented, with signals and properties, compiles to C |
| Typing | Static, strong, with inference |
| File extension | `.vala, .vapi` |

## 1. What it is

Vala gives GNOME developers a modern object-oriented language that compiles to plain C using GObject: signals, properties, async methods and closures, with no runtime dependency beyond GLib.

**Used for:** GNOME and elementary OS applications, GTK apps, Linux desktop utilities, embedded GLib software.

## 2. Syntax at a glance

```vala
void main() {
    double gst = 0.18;
    double total = (1000 + 500) * (1 + gst);
    print("Total: %.2f\n", total);
}
```

Compiles to C, so you get C performance and ABI compatibility. `signal` and `async` are language features tied to GObject.

## 3. Token colours

| Token | Example in Vala | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `void, class, signal` | #569CD6 blue / #C678DD purple |
| String | `"Total: %.2f\n"` | #CE9178 orange / #98C379 green |
| Comment | `// note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `main` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `GLib` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Modern ergonomics for GTK without a runtime; C output is portable.

**Weak at:** Tied to GLib/GObject; small community; niche outside Linux desktop.

## 5. Use it when

- **Use it when:** you build Linux desktop apps with GTK.
- **Avoid when:** web, mobile or non-GNOME projects.

## 6. Ecosystem

Tools: valac, Meson, GTK, Builder IDE.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
