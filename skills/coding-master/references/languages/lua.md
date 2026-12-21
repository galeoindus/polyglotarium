# Lua

## Snapshot
Small, fast, embeddable, dynamically typed, tables are the only data structure (array + map), 1-based indexing, `nil` is both "absent" and "no value" (so a `nil` in a table ends the array part), no exceptions (use `error`/`pcall`). Coroutines for cooperative concurrency. Used in games (Roblox Luau, LÖVE), Neovim, Redis, nginx.

## Commands
```bash
lua script.lua
luajit script.lua          # much faster, different number semantics
luarocks install <rock>
luacheck .                 # lint
stylua .
busted                     # tests
lua -e "print(_VERSION)"
```

## Idioms and top defects
| Defect | Shows as | Fix |
|---|---|---|
| `nil` hole in a sequence | `#t` gives an unexpected length, `ipairs` stops early | no nil holes; use `table.remove`, or a sentinel |
| `#` on a table with holes | unreliable length | track the count yourself |
| 1-based vs 0-based confusion | off-by-one | be consistent; comment the index base |
| Global variable typo | a silent `nil` global | `local` everywhere; a linter catches it |
| `pcall` swallowing errors | silent failure | check the returned status and log the message |
| String concatenation in a loop | O(n²) | `table.concat` |
| Modifying a table while iterating with `ipairs` | skipped items | iterate a copy, or collect then remove |
| `0` vs `0.0` vs `"0"` | comparisons fail | be explicit with types |
| Integer/float subtype confusion (5.3+) | `1/2` is `0.5`, `//` is floor | use `//` for integer division |
| Coroutine never resumed / resumed after dead | silent stall or error | track status |
| Metatable `__index` recursion | stack overflow | guard the base case |

## Debugging
`print`/`io.stderr:write` with `debug.traceback()` for context. `debug.getinfo(2, "Sl")` inside a function gives the caller's file and line. `xpcall(f, debug.traceback)` preserves the stack on error. In Roblox: the output window plus `warn()`; in Neovim: `:lua print(vim.inspect(x))`; `:messages` for errors. `luacheck` finds uninitialised globals, which is the most common real bug.

## Error decoder
`attempt to index a nil value (global 'x')` → the variable was never set. `attempt to call a nil value` → a wrong method name or a missing require. `bad argument #1 to 'x'` → wrong type or count. `stack overflow` → infinite recursion or a metatable loop. Full table: `../core/error-message-decoder.md`.

## Performance
LuaJIT is fast; PUC Lua is not. Wins: `local` for hot variables (locals are registers, globals are hash lookups), `table.concat` for strings, avoid creating tables in inner loops, reuse tables, `ipairs` for arrays, avoid `string.format` in hot paths, and keep the GC in mind (`collectgarbage("count")`).

## Review checklist
1. Every variable `local` unless a global is intended.
2. No `nil` holes in sequences; `#` is only used on dense arrays.
3. `pcall`/`xpcall` results checked and logged.
4. Index base consistent and documented.
5. No table mutation during iteration.
6. `luacheck` clean; `stylua` formatted.
7. Tests (busted) cover the error paths.
8. No reliance on `#` for a table used as a set.
