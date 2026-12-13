# XSLT

**एक नज़र में (हिंदी):** XML को दूसरे रूप में बदलने की भाषा — templates से HTML, PDF या दूसरा XML बनाओ।

| | |
|---|---|
| पहला रिलीज़ | 1999 (1.0); XSLT 3.0 in 2017 — W3C XSL Working Group (James Clark and others) |
| Paradigm | Declarative, template-based transformation, functional |
| Typing | XPath data model; XSLT 2.0+ adds schema-aware typing |
| File extension | `.xsl, .xslt` |

## 1. What it is

XSLT transforms XML into XML, HTML or text by matching templates to nodes. It is a declarative, side-effect-free language that is genuinely good at document conversion and still used in publishing and integration.

**Used for:** XML to HTML rendering, document and invoice generation, data integration, publishing pipelines, EPUB and print workflows.

## 2. Syntax at a glance

```xslt
<xsl:stylesheet version="3.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:template match="/">
    <total><xsl:value-of select="sum(//amount) * 1.18"/></total>
  </xsl:template>
</xsl:stylesheet>
```

`xsl:template match` selects nodes; `xsl:value-of` outputs a value. XPath expressions do the real work. There is no assignment.

## 3. Token colours

| Token | Example in XSLT | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `xsl:template, xsl:value-of` | #569CD6 blue / #C678DD purple |
| String | `"text"` | #CE9178 orange / #98C379 green |
| Comment | `<!-- note -->` | #6A9955 green / #5C6370 grey |
| Number | `1.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `sum()` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `xsl:stylesheet` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `amount` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Very precise document transformation; declarative and testable.

**Weak at:** Verbose; steep XPath learning curve; slow for large data.

## 5. Use it when

- **Use it when:** you transform XML documents or generate print/HTML from structured data.
- **Avoid when:** general programming or JSON-first APIs.

## 6. Ecosystem

Tools: Saxon, xsltproc, Altova, Oxygen XML.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
