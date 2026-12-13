# XQuery

**एक नज़र में (हिंदी):** XML डेटा query करने की भाषा — FLWOR expressions, documents और databases पर।

| | |
|---|---|
| पहला रिलीज़ | 2001 (1.0); 3.1 current — W3C XML Query Working Group |
| Paradigm | Declarative, functional, FLWOR expressions |
| Typing | Static typing in XQuery 1.0+ (optional but common) |
| File extension | `.xq, .xqy, .xquery` |

## 1. What it is

XQuery queries XML and JSON: `for`, `let`, `where`, `order by`, `return` (FLWOR) build new documents from existing ones. It is used in XML databases, publishing pipelines and document transformation.

**Used for:** XML and JSON transformation, MarkLogic and BaseX databases, publishing and metadata pipelines, SOAP-era integration.

## 2. Syntax at a glance

```xquery
let $gst := 0.18
let $amounts := (1000, 500)
return <total>{sum($amounts) * (1 + $gst)}</total>
```

`let` binds, `for` iterates, `return` constructs output. XML literals are part of the syntax, so output and query look alike.

## 3. Token colours

| Token | Example in XQuery | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `for, let, return` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `(: note :)` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `sum` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `element` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `$amounts` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Extremely good at document transformation; strong typing available.

**Weak at:** Verbose; XML-centric in a JSON world; niche tooling.

## 5. Use it when

- **Use it when:** you transform XML or query an XML/JSON document store.
- **Avoid when:** application logic or relational data.

## 6. Ecosystem

Tools: BaseX, MarkLogic, Saxon, eXist-db.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
