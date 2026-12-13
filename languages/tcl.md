# Tcl

**एक नज़र में (हिंदी):** tool command language — सब कुछ string, embed करना आसान। EDA tools और networking में आज भी।

| | |
|---|---|
| पहला रिलीज़ | 1988 — John Ousterhout |
| Paradigm | Everything-is-a-string, command-based, embeddable |
| Typing | Dynamic; strings with optional numeric interpretation |
| File extension | `.tcl, .tk` |

## 1. What it is

Tcl is a small scripting language where every command is a string and every value is a string. It embeds easily in C applications, and Tk gives it a GUI toolkit; chip design tools and network equipment still script with it.

**Used for:** EDA tool scripting (Synopsys, Cadence), network device configuration, test automation, Expect for interactive programs, legacy web (AOLserver).

## 2. Syntax at a glance

```tcl
set gst 0.18
set total [expr {(1000 + 500) * (1 + $gst)}]
puts "Total: [format %.2f $total]"
```

`set` assigns; `[ ]` runs a command substitution; `$var` expands. `expr` evaluates arithmetic. Braces delay substitution.

## 3. Token colours

| Token | Example in Tcl | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `set, proc, if` | #569CD6 blue / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `expr` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `namespace` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `$total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Trivially embeddable; superb for gluing tools; Expect is uniquely good at automating interactive programs.

**Weak at:** String-everything makes large programs fragile; dated syntax and tooling.

## 5. Use it when

- **Use it when:** you script EDA tools, network gear or interactive CLIs.
- **Avoid when:** new application development.

## 6. Ecosystem

Tools: tclsh, wish (Tk), Expect, Tcllib.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
