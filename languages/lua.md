# Lua

**एक नज़र में (हिंदी):** छोटी, तेज़, embed करने लायक भाषा — गेम्स (Roblox, WoW) और Neovim का दिल। पूरी भाषा एक छोटी किताब में आ जाती है।

| | |
|---|---|
| पहला रिलीज़ | 1993 — Roberto Ierusalimschy, Luiz Henrique de Figueiredo, Waldemar Celes (PUC-Rio, Brazil) |
| Paradigm | Multi-paradigm: procedural, prototype-based OOP, functional; embeddable |
| Typing | Dynamic, weak; one number type, tables for everything |
| Memory | Incremental garbage collection |
| File extension | `.lua` |
| Current version | 5.4.x (2025–26) |
| TIOBE, Dec 2026 | 23 (0.68%) |

## 1. What it is and where it is used

Lua is a small, fast scripting language designed to be embedded in a host program. It has one compound data structure — the table — which serves as array, hash map and object. Games, editors and appliances use it as their extension language.

**Used for:** game scripting (Roblox, World of Warcraft, Love2D), editor plugins (Neovim, AwesomeWM), embedded devices, Redis and nginx scripting, OpenResty APIs.

## 2. Syntax foundations

```lua
local GST = 0.18

local orders = {
  { id = "A1", amount = 1000, status = "paid" },
  { id = "A2", amount = 500,  status = "cancelled" },
}

local function total(rows)
  assert(#rows > 0, "no orders")
  local sum = 0
  for _, o in ipairs(rows) do
    if o.status ~= "cancelled" then sum = sum + o.amount end
  end
  return sum * (1 + GST)
end

print(string.format("Total: %.2f", total(orders)))
```

`local` scopes a variable to the block; without it you write a global. Indexing starts at 1. `~=` is 'not equal'. Tables mix array and hash parts. There are no classes — metatables implement inheritance.

## 3. Syntax highlighting — this language's tokens

How Lua source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in Lua | Colour |
|---|---|---|
| Keyword | `local, function, return, end` | #569CD6 blue / #C678DD purple |
| Control keyword | `if, then, for, while` | #C586C0 mauve / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `-- note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `table` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |
| Operator | `~=` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: `end` closes every block, so block keywords dominate the colour rhythm. Strings and long strings (`[[...]]`) usually share the string colour.

## 4. Strengths

- Tiny footprint and very fast for a scripting language.
- Trivial to embed — a few hundred KB, clean C API.
- Simple enough to learn in a day.
- Excellent for configuration and extension of host programs.
- Coroutines give lightweight concurrency.

## 5. Weaknesses and traps

- Minimal standard library; you build a lot yourself.
- No built-in classes, no static types, few safety nets.
- Small ecosystem outside games and editors.
- Indexing from 1 surprises programmers from other languages.
- Error handling is limited (`pcall`).

## 6. Common mistakes

- Forgetting `local`, creating accidental globals.
- Mutating a table while iterating with `ipairs`.
- Using `#table` on tables with holes.
- Confusing `ipairs` (array order) with `pairs` (unordered).
- Ignoring that strings are immutable and concatenation copies.

## 7. Best practices in 2026

- Always use `local`; keep functions small and pure where possible.
- Use LuaRocks for dependencies and `luacheck` for linting.
- Prefer `string.format` over concatenation in loops.
- Test with `busted` or a simple assert harness.
- Use metatables deliberately, not as magic.
- Keep modules returning a table — the standard module pattern.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Packages | LuaRocks |
| Testing | busted, luaunit |
| Lint | luacheck |
| Embedding | LuaJIT, C API |
| Frameworks | Love2D, OpenResty, Neovim |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the Lua idiom: tables, metatables and the module pattern | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** you need an embedded scripting layer, a game mod system, or a fast small config language.
- **Avoid when:** large applications, web backends, or work needing static types and rich libraries.
- **Compared with:** smaller and faster than Python; less featured than JavaScript; the easiest language to embed in C.
