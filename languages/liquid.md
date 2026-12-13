# Liquid

**एक नज़र में (हिंदी):** Shopify का template भाषा — दुकान के पेज डिज़ाइनर बिना server code छेड़े बदल सकते हैं।

| | |
|---|---|
| पहला रिलीज़ | 2006 — Tobias Lütke, Shopify |
| Paradigm | Declarative templating with safe, sandboxed filters |
| Typing | Dynamic; values are strings, numbers, arrays, drops |
| File extension | `.liquid` |

## 1. What it is

Liquid is a template language for rendering HTML from data, designed to be safe for untrusted authors: no arbitrary code, only tags and filters. It powers Shopify themes and is embedded in many Ruby and JavaScript apps.

**Used for:** Shopify themes, email templates, static site generators (Jekyll), CMS rendering, customer-editable content.

## 2. Syntax at a glance

```liquid
{% assign gst = 0.18 %}
{% assign total = 0 %}
{% for o in orders %}
  {% unless o.status == "cancelled" %}
    {% assign total = total | plus: o.amount %}
  {% endunless %}
{% endfor %}
Total: {{ total | times: 1.18 | round: 2 }}
```

`{{ }}` outputs, `{% %}` runs logic. Filters (`| plus:`) transform values. `assign` creates variables. There are no functions you can define — deliberately.

## 3. Token colours

| Token | Example in Liquid | Colour (Dark+ / One Dark) |
|---|---|---|
| Keyword | `{% for %}, {% if %}, assign` | #569CD6 blue / #C678DD purple |
| String | `"cancelled"` | #CE9178 orange / #98C379 green |
| Comment | `{% comment %} note {% endcomment %}` | #6A9955 green / #5C6370 grey |
| Number | `0.18` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `plus` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `forloop` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `total` | #9CDCFE light blue / #E06C75 red |

## 4. Strengths and weaknesses

**Good at:** Safe for non-programmers; clean separation of data and presentation.

**Weak at:** No real programming constructs; logic in templates gets ugly fast; slow for complex pages.

## 5. Use it when

- **Use it when:** non-developers must edit presentation of dynamic content.
- **Avoid when:** business logic — keep that in the application.

## 6. Ecosystem

Platforms: Shopify, Jekyll, GitHub Pages, many Ruby/Node integrations.

## 7. Learn it in a day

Read the syntax block above, write hello world, then port one small script you already have. 
