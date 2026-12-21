# HTML / CSS

## Snapshot
Declarative markup and a cascade. No compiler, no types, no errors — a mistake renders wrong instead of failing. Layout is boxes (normal flow, flex, grid), sizing is content/box-dependent, and the cascade plus specificity decides which rule wins.

## Commands / workflow
```bash
npx serve .                       # local static server
chromium --headless --screenshot=shot.png --window-size=360,800 file.html
npx stylelint "**/*.css"
npx html-validate "**/*.html"
# DevTools: Elements (computed styles), Layout (grid/flex overlay), Lighthouse (a11y)
```

## The layout decision tree
1. One-dimensional arrangement (a row or a column) → **flexbox**.
2. Two-dimensional (rows *and* columns) → **grid**.
3. Overlapping or layered → `position: relative` on a parent with absolutely positioned children, or grid stacking.
4. Content that flows like text → normal flow; do not force flex on prose.
5. Centering one thing → `display: grid; place-items: center` on the parent.

## Top defects
| Defect | Shows as | Fix |
|---|---|---|
| Missing `<meta name="viewport" content="width=device-width, initial-scale=1">` | page tiny/zoomed on mobile | add it |
| Fixed widths and heights | overflow, clipped text on small screens | `max-width`, `min-height`, `clamp()` |
| `height: 100%` without a parent height | collapses | `min-height: 100dvh` on the container |
| Overflow from a flex child | content spills out | `min-width: 0` on the flex child (the classic flexbox bug) |
| Specificity war | rules not applying, `!important` everywhere | flat specificity, BEM or a layer, `@layer` |
| Margin collapse | unexpected gaps | padding, or `display: flow-root` |
| `z-index` not working | element stays behind | a positioned ancestor with a stacking context |
| Absolute positioning on content | overlap at other widths | flex/grid, or `inset` with care |
| Text not wrapping (long URL/word) | horizontal scroll | `overflow-wrap: anywhere`, `word-break` |
| Images with no dimensions | layout shift (CLS) | width/height attributes or `aspect-ratio` |
| Missing `alt` | accessibility failure | descriptive `alt`, or `alt=""` for decorative |
| Unlabelled inputs | screen readers fail, clicks miss | `<label for>`, or `aria-label` |
| Colour-only meaning | inaccessible | add text/icon, check contrast (4.5:1 body text) |
| `outline: none` on focus | keyboard users lost | visible `:focus-visible` style |
| Missing `box-sizing: border-box` | padding changes widths | set globally |
| Fonts loading late | layout shift, flash | `font-display: swap`, preload |

## Debugging
- **Inspect the computed style**, not your stylesheet: the DevTools Elements panel shows what actually won, and the "Inherited from" chain shows the cascade.
- **Grid/flex overlay** in DevTools reveals the tracks and the gaps immediately.
- **Toggle rules off one at a time** — faster than reading 400 lines of CSS.
- **Test at 360 px width first**, then 768, then 1280. Most layout bugs are the smallest width.
- A rule that "does not apply" is 90% of the time: a typo, a specificity loss, a later duplicate, or a media query that does not match.
- Horizontal scroll: `* { outline: 1px solid red }` finds the overflowing element in seconds.

## Performance
Critical CSS inline, defer the rest; `loading="lazy"` on below-the-fold images; explicit dimensions to avoid CLS; avoid deep selectors and `!important` chains; use `content-visibility: auto` for long lists; compress and serve modern formats (WebP/AVIF); minimise layout thrash in JS (batch reads then writes).

## Review checklist
1. Viewport meta present; layout works at 360 px without horizontal scroll.
2. Semantic elements (`header`, `nav`, `main`, `button`) rather than `div` with click handlers.
3. Every image has `alt` and dimensions; every input has a label.
4. Focus visible; keyboard reachable; contrast checked.
5. `box-sizing: border-box` global; no fixed heights on text containers.
6. Specificity flat; no `!important` without a comment explaining it.
7. `prefers-reduced-motion` respected for animations.
8. Validated markup; no duplicate IDs.
