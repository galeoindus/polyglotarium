# CSS

**एक नज़र में (हिंदी):** वेब पेज का रूप — रंग, लेआउट, एनिमेशन। Flexbox और Grid के बाद लेआउट बहुत आसान हो गया, पर cascade समझना ज़रूरी है।

| | |
|---|---|
| पहला रिलीज़ | 1996 (CSS1); Grid and modern layout from 2017 — Håkon Wium Lie and Bert Bos, W3C |
| Paradigm | Declarative style sheet with a cascade and inheritance model |
| Typing | None; properties accept typed values per spec |
| Memory | Rendering handled by the browser engine (layout, paint, composite) |
| File extension | `.css, .scss, .module.css` |
| Current version | CSS Living Standard; nesting, container queries, `:has()` widely supported |
| TIOBE, Dec 2026 | not ranked |

## 1. What it is and where it is used

CSS describes how markup looks: colour, type, spacing, layout, motion and responsiveness. Its hard part is not syntax but the cascade — specificity, inheritance, and the order in which rules win.

**Used for:** every web interface, design systems, email templates (limited), native app styling (React Native, Flutter analogues), print stylesheets.

## 2. Syntax foundations

```css
:root {
  --gst-rate: 0.18;
  --ink: #1a1a1a;
  --brand: #0b6e4f;
}

.invoice {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 0.5rem 1rem;
  color: var(--ink);
  font: 400 1rem/1.5 system-ui, sans-serif;
}

.invoice__total {
  font-weight: 700;
  color: var(--brand);
}

@media (max-width: 40rem) {
  .invoice { grid-template-columns: 1fr; }
}
```

Rules are selector plus declarations. Specificity decides conflicts: inline > id > class > element. `var()` custom properties make themes. Flexbox for one dimension, Grid for two. `@media` and container queries handle responsiveness.

## 3. Syntax highlighting — this language's tokens

How CSS source is coloured in a typical editor. Colours are theme choices, not language rules; the pairs below are the two most common themes (VS Code Dark+ / One Dark).

| Token | Example in CSS | Colour |
|---|---|---|
| Keyword | `@media, @supports, !important` | #569CD6 blue / #C678DD purple |
| Control keyword | `not applicable` | #C586C0 mauve / #C678DD purple |
| String | `"system-ui"` | #CE9178 orange / #98C379 green |
| Comment | `/* note */` | #6A9955 green / #5C6370 grey |
| Number | `0.5rem` | #B5CEA8 pale green / #D19A66 orange |
| Function name | `var()` | #DCDCAA yellow / #61AFEF blue |
| Class / type | `.invoice` | #4EC9B0 teal / #E5C07B yellow |
| Variable | `--gst-rate` | #9CDCFE light blue / #E06C75 red |
| Operator | `>` | #D4D4D4 grey / #56B6C2 cyan |

Practical reading tips: Selectors, properties and values usually get three colours; custom properties (`--brand`) are often coloured as variables. Units are part of the number token.

## 4. Strengths

- Full control over layout, typography and motion without JavaScript.
- Grid and Flexbox solve layout problems that needed hacks for a decade.
- Custom properties enable real design systems and theming.
- Container queries make components genuinely responsive.
- Animations and transitions run on the compositor — smooth and cheap.

## 5. Weaknesses and traps

- The cascade and specificity are the main source of bugs.
- Global scope by default; naming discipline is essential.
- Large stylesheets rot without a convention.
- Cross-browser differences still exist in new features.
- Accessibility problems (contrast, focus) are easy to introduce.

## 6. Common mistakes

- Fighting specificity with `!important`.
- Using fixed pixel widths instead of fluid layout.
- Setting font sizes in `px` only, breaking user zoom preferences.
- Styling by element position instead of component.
- Ignoring focus states and colour contrast.

## 7. Best practices in 2026

- Use a naming convention (BEM or utility classes) and stick to it.
- Prefer Grid and Flexbox; avoid absolute positioning for layout.
- Define design tokens as custom properties; never hard-code brand colours.
- Use `rem` for type, and test at 200% zoom.
- Keep specificity flat; layer with `@layer` where supported.
- Check contrast (4.5:1) and keyboard focus on every component.

## 8. Ecosystem and tooling

| Purpose | Tool |
|---|---|
| Preprocessors | Sass, Less |
| Frameworks | Tailwind CSS, Bootstrap, Bulma |
| Tooling | PostCSS, Lightning CSS, Stylelint |
| Design systems | Open Props, Radix, Material |
| Inspection | DevTools, Lighthouse |
| Docs | MDN, web.dev |

## 9. 7-day learning path

| Day | Focus | Output |
|---|---|---|
| 1 | Install the toolchain; run hello world; learn the build/run command | a running program |
| 2 | Types, variables, strings, collections, control flow | 10 small exercises |
| 3 | Functions, modules, standard library tour | a 100-line utility |
| 4 | Learn the CSS idiom: the cascade, box model, Flexbox and Grid | the same utility, written idiomatically |
| 5 | Test framework, formatter, linter | tests green, code formatted |
| 6 | Concurrency model plus file, HTTP and database I/O | a small CLI or API that talks to the network |
| 7 | Read 500 lines of a real project in this language | a written summary of its structure |

## 10. Use it when, avoid it when

- **Use it when:** any time you present HTML — which is every web interface.
- **Avoid when:** logic and state (JavaScript), or as a replacement for semantic markup.
- **Compared with:** declarative like SQL but visual; Tailwind trades naming for utility classes; Sass adds programming features on top.
