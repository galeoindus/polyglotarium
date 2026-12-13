# CoffeeScript

**एक नज़र में (हिंदी):** JavaScript को छोटा और साफ़ लिखने की भाषा — 2010 में लोकप्रिय, अब TypeScript ने जगह ले ली।

| | |
|---|---|
| पहला रिलीज़ | 2009 (1.0 in 2010) — Jeremy Ashkenas |
| Paradigm | Functional, prototype-based, compiles to JavaScript |
| Typing | Dynamic |
| File extension | `.coffee` |

## 1. What it is

CoffeeScript made 2010-era JavaScript bearable: no semicolons, no braces, `->` for functions, implicit returns. It popularised ideas that ES6 later adopted, and is now mostly legacy.

**Used for:** legacy Node projects, some Rails asset pipelines, build tooling of that era.

## 2. Syntax at a glance

```coffeescript
gst = 0.18

total = (amounts) ->
  sum = amounts.reduce ((a, b) -> a + b), 0
  sum * (1 + gst)

console.log "Total: #{total [1000, 500]}"
```

Indentation defines blocks; `->` is a function; the last expression is returned. It compiles to readable JavaScript.

## 3. Token colours

| Token | Example in CoffeeScript | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `class, then, is` | #569CD6 blue / #C678DD purple |
| String | `"Total: "` | #CE9178 orange / #98C379 green |
| Comment | `# note` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `total` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `class` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `sum` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Very terse and readable for its era; taught ES6 what developers wanted.

**Weak at:** Superseded by ES6+ and TypeScript; debugging needs source maps; tiny community now.

## 5. Use it when

- **Use it when:** you inherit an old CoffeeScript codebase.
- **Avoid when:** new projects.

## 6. Ecosystem

Tools: coffeescript compiler, gulp/grunt era build chains.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
