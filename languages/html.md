# HTML

**एक नज़र में (हिंदी):** वेब पेज का ढाँचा — भाषा नहीं, मार्कअप। हर वेबसाइट की नींव, और accessibility की असली जगह।

| | |
|---|---|
| पहला रिलीज़ | 1991 (HTML 1.0); HTML5 standardised 2014, living standard today — Tim Berners-Lee, CERN; now maintained by WHATWG |
| Paradigm | Declarative markup (not a programming language) |
| Typing | None; the browser parses and repairs malformed markup |
| Memory | The DOM lives in browser memory, managed by the engine |
| File extension | `.html, .htm` |
| Current version | HTML Living Standard (continuously updated) |
| TIOBE, Dec 2026 | not ranked (markup, not Turing complete) |

## 1. What it is and where it is used

HTML describes the structure and meaning of a web document: headings, paragraphs, lists, links, images, forms and media. Semantics matter — the right element gives screen readers, search engines and browsers the right behaviour for free.

**Used for:** every web page and web app shell, emails, documentation, e-books (EPUB), embedded UI in apps.

## 2. Syntax foundations

```html
<!DOCTYPE html>
<html lang="hi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Billing</title>
</head>
<body>
  <main>
    <h1>Invoice summary</h1>
    <table>
      <caption>Orders this month</caption>
      <thead><tr><th scope="col">Order</th><th scope="col">Amount</th></tr></thead>
      <tbody>
        <tr><td>A1</td><td>₹1,180.00</td></tr>
      </tbody>
    </table>
  </main>
</body>
</html>
```

Elements nest and close. Attributes give meaning (`lang`, `alt`, `scope`). `<div>` and `<span>` are meaningless containers — use semantic elements first: `header`, `nav`, `main`, `section`, `article`, `footer`, `button`.

## 3. Syntax highlighting — this language's tokens

How HTML source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in HTML | Colour |
|---|---|---|
| Keyword | `html, head, body` | #569CD6 blue / #C678DD purple |
| Control keyword | `if (not applicable)` | #C586C0 mauve / #C678DD purple |
| String | `"utf-8"` | #CE9178 orange / #98C379 green |
| Comment | `<!-- note -->` | #6A9955 green / #5C6370 grey |
| Number | `1` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `main` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `table` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `lang` | #9CDCFE light blue / #E06C75 red |
| Operator | `=` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Tag names, attribute names and attribute values usually get three different colours — that separation is what makes HTML readable. Comments are `<!-- -->`.

## 4. Strengths

- Universal — every device renders it.
- Semantic elements give accessibility and SEO for free.
- Forgiving parser: it repairs most mistakes.
- Works without JavaScript; progressive enhancement is possible.
- The foundation every framework ultimately emits.

## 5. Weaknesses and traps

- No logic; needs CSS and JavaScript for behaviour.
- Malformed markup silently produces odd DOM trees.
- Semantics are easy to ignore — and then accessibility fails.
- Cross-browser quirks persist in edge cases.
- Deeply nested div soup is common in generated markup.

## 6. Common mistakes

- Using `<div>` for buttons, links and headings.
- Missing `alt` text on images, or duplicating the caption.
- Skipping heading levels (h1 to h4) for visual reasons.
- Forgetting `lang` and `charset`.
- Placing interactive elements inside other interactive elements.

## 7. Best practices in 2026

- Start with semantic structure, then style.
- One `<h1>` per page, headings in order, landmarks on every page.
- Label every form control; use `<button>` for actions and `<a>` for navigation.
- Validate with the W3C validator and test with a screen reader.
- Declare `lang`, `charset` and viewport meta on every page.
- Let frameworks generate HTML, but check the output semantics.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Validation | W3C Nu validator |
| Templating | JSX, Vue SFC, Jinja, ERB, Razor |
| Accessibility | axe DevTools, Lighthouse, NVDA, VoiceOver |
| Preprocessors | Pug, Handlebars |
| Docs | MDN Web Docs, WHATWG spec |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the HTML idiom: semantic elements, forms and document structure | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** always — it is the document layer of every web product and email.
- **Avoid when:** using it as a layout engine (that is CSS) or for application logic (that is JavaScript).
- **Compared with:** not a programming language; CSS styles it, JavaScript animates it; together they are the web platform.
