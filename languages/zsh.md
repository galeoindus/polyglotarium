# Zsh

**एक नज़र में (हिंदी):** macOS का डिफ़ॉल्ट शेल — bash से ज़्यादा features, थीम और plugins (oh-my-zsh)।

| | |
|---|---|
| पहला रिलीज़ | 1990 — Paul Falstad |
| Paradigm | Imperative shell scripting, interactive-first with powerful globbing |
| Typing | None; strings and arrays |
| File extension | `.zsh, .zshrc` |

## 1. What it is

Zsh is a POSIX-compatible shell with extras: better globbing, spelling correction, themes and plugin frameworks. It became macOS's default shell in 2019 and is the base of oh-my-zsh.

**Used for:** interactive command line, scripting on macOS and Linux, prompt customisation, plugin-based workflows.

## 2. Syntax at a glance

```zsh
#!/usr/bin/env zsh
set -euo pipefail

gst=0.18
amounts=(1000 500)
total=$(( amounts[1] + amounts[2] ))
print "Total: $total"
```

Arrays are 1-indexed. `$(( ))` does arithmetic. Globs support qualifiers (`*(.x)` for executable files) that bash lacks.

## 3. Token colours

| Token | Example in Zsh | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `if, then, fi, function` | #569CD6 blue / #C678DD purple |
| String | `"Total: $total"` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `print` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `typeset` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `$total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Best interactive shell features with bash compatibility; huge plugin ecosystem.

**Weak at:** Not installed everywhere; plugin frameworks slow start-up; scripting quirks differ from bash.

## 5. Use it when

- **Use it when:** you want a powerful daily shell on macOS or Linux.
- **Avoid when:** scripts that must run on minimal systems where only sh exists.

## 6. Ecosystem

Tools: zsh, oh-my-zsh, zinit, starship prompt, zsh-syntax-highlighting.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
