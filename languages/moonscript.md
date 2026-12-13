# MoonScript

**एक नज़र में (हिंदी):** Lua के लिए CoffeeScript जैसी सुंदर syntax — छोटे game scripts में आसान।

| | |
|---|---|
| पहला रिलीज़ | 2011 — Leaf Corcoran |
| Paradigm | Functional, prototype-based, compiles to Lua |
| Typing | Dynamic |
| File extension | `.moon` |

## 1. What it is

MoonScript compiles to Lua with indentation-based syntax, implicit returns and classes. It makes Lua scripts shorter and more readable, and is used in some Love2D and OpenResty projects.

**Used for:** game scripting with Love2D, OpenResty web services, small Lua-based tools.

## 2. Syntax at a glance

```moonscript
gst = 0.18

total = (amounts) ->
  sum = 0
  sum += a for a in *amounts
  sum * (1 + gst)

print "Total: #{total {1000, 500}}"
```

Indentation defines blocks; `->` is a function; the last expression returns. It compiles to plain Lua, so any Lua runtime works.

## 3. Token colours

| Token | Example in MoonScript | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `class, import, unless` | #569CD6 blue / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `-- note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `class` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Much more readable than raw Lua; zero runtime overhead.

**Weak at:** Small community; extra build step; superseded in most places by plain Lua.

## 5. Use it when

- **Use it when:** you write Lua and want terser syntax.
- **Avoid when:** new projects where plain Lua is fine.

## 6. Ecosystem

Tools: moonc compiler, MoonRocks, Love2D.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
