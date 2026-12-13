# Fish

**एक नज़र में (हिंदी):** user-friendly shell — bash की तरह, पर smart autosuggestions और साफ़ syntax के साथ।

| | |
|---|---|
| पहला रिलीज़ | 2005 (friendly interactive shell) — Axel Liljencrantz |
| Paradigm | Imperative shell scripting, interactive-first |
| Typing | None; strings and lists |
| File extension | `.fish` |

## 1. What it is

Fish is a shell designed for interactive use: syntax highlighting as you type, autosuggestions from history, and sane defaults. Its scripting syntax is deliberately not POSIX-compatible, which makes it cleaner and less portable.

**Used for:** interactive command line, personal automation, prompts and completions, simple scripts on machines where fish is installed.

## 2. Syntax at a glance

```fish
set gst 0.18
set amounts 1000 500
set total (math "$amounts[1] + $amounts[2]")
echo "Total: "(math "$total * (1 + $gst)")
```

`set` assigns; command substitution uses `( )`; variables expand as `$var` and lists are first-class. No `$(( ))` arithmetic — use `math`.

## 3. Token colours

| Token | Example in Fish | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `set, function, if` | #569CD6 blue / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `math` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `function` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `$total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Best interactive experience of any shell; great completions and help.

**Weak at:** Not POSIX — scripts do not run in bash/sh; less common on servers.

## 5. Use it when

- **Use it when:** you want a pleasant daily shell and personal scripts.
- **Avoid when:** portable scripts or CI where only bash/sh exists.

## 6. Ecosystem

Tools: fish shell, fisher (plugin manager), oh-my-fish.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
