# Vimscript

**एक नज़र में (हिंदी):** Vim एडिटर की भाषा — अपनी shortcuts, plugins और workflow खुद लिखो।

| | |
|---|---|
| पहला रिलीज़ | 1991 (Vimscript); Vim9 script from 2022 — Bram Moolenaar |
| Paradigm | Imperative scripting for an editor, with legacy and Vim9 syntaxes |
| Typing | Dynamic; Vim9 adds optional types and compilation |
| File extension | `.vim, .vimrc` |

## 1. What it is

Vimscript configures and extends Vim: mappings, autocommands, functions and plugins. Vim9 script modernises it with compilation, types and a saner syntax, while Lua is now common for Neovim plugins.

**Used for:** editor configuration, plugins, custom text transformations, automation inside Vim and Neovim.

## 2. Syntax at a glance

```vimscript
let g:gst = 0.18

function! Total(amounts) abort
  return eval(join(a:amounts, '+')) * (1 + g:gst)
endfunction

echo printf('Total: %.2f', Total([1000, 500]))
```

`let` assigns; `g:` marks globals; `function!` redefines safely. `autocmd` hooks events, `nnoremap` sets keys. Vim9 uses `vim9script` and `def`.

## 3. Token colours

| Token | Example in Vimscript | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `let, function, if` | #569CD6 blue / #C678DD purple |
| String | `'Total: %.2f'` | #CE9178 orange / #98C379 green |
| Comment | `" note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `Total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `function!` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `g:gst` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Complete control over a tool you use all day; huge plugin ecosystem.

**Weak at:** Quirky legacy syntax; hard to debug; Lua is replacing it for plugins.

## 5. Use it when

- **Use it when:** you customise Vim or Neovim seriously.
- **Avoid when:** anything outside the editor.

## 6. Ecosystem

Tools: Vim, Neovim, vim-plug/lazy.nvim, Vim9 script and Lua.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
