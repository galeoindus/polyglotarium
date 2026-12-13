# Module — web: markup, CSS, layout and the browser

**Trigger:** "the page looks wrong", "on my phone it's broken", "the button does nothing", a screenshot, an accessibility audit, a CSS bug, a layout that overflows, a page that freezes, "make it responsive", "it works locally but not deployed" when the difference is visual.

This is the lane the language reference cannot cover. A browser is not a language: most web defects are not syntax errors, they are a rule that never matched, a script that threw once, a layout that only breaks at 390 px, or a control nobody can reach with a keyboard. Treat the browser as the machine you are programming.

## 1. Reproduce in the browser, not in your head

Never fix a visual or interaction bug from the source alone. Before changing a line:

1. Serve the site over `http://localhost` (never `file://` — modules, CORS and service workers need an origin).
2. Open the page in a headless browser you control (`puppeteer-core` + a Chromium binary, or Playwright) and capture:
   - the console, including `pageerror` (an uncaught exception kills every later handler on that page);
   - failed requests, with their URL and status;
   - a screenshot at the width the user reported, and at 390 px.
3. Read the screenshot. Half the "CSS bugs" are a wrong element, not a wrong rule.

A page that "does nothing when you click" is almost always one thrown exception before the handlers were attached, or a `MutationObserver` writing to the node it observes. Find the error before you find the style.

## 2. The cascade is the bug more often than the selector

When a rule "does not apply", check in this order and stop at the first hit:

| Suspect | How to prove it |
|---|---|
| The element does not exist | `document.querySelector(...)` in the console |
| The class is not the one you think | `getComputedStyle(el)` and the element's `outerHTML` |
| A more specific rule wins | the browser's computed value, then search the sheet for the property |
| `!important` from an older layer | `grep -n '!important' *.css` and read the winners |
| The stylesheet is not loaded | the network panel — a 404 on a `<link>` is silent in the console filter |
| A custom property is undefined | `var(--x)` with no fallback resolves to nothing; the declaration is dropped, not reported |

Two rules to keep the cascade honest:

- **One property, one owner.** If a card's border is declared in three sheets, two of them are dead. Delete the losers rather than adding a fourth.
- **`!important` is a debt, not a fix.** Every one you add makes the next override harder. Fix the specificity instead.

## 3. Responsive: the matrix, not one screenshot

Check every page at **320, 390, 768, 1024, 1280 and 1440 px**. At each width assert:

- `document.documentElement.scrollWidth <= innerWidth` — no horizontal scrollbar;
- no element whose `getBoundingClientRect().right` exceeds the viewport;
- the sticky header does not cover the first heading (anchor it with `scroll-margin-top`);
- fixed elements (toasts, floating buttons, mobile nav) do not share a band — two fixed elements at `bottom: 78px` are one element;
- tap targets are at least 44×44 px, and 8 px apart.

A header that fits at 1280 and overflows at 390 is the common case: the row is a flex line whose children do not shrink. Give the least important child `min-width: 0` or less width at the narrow breakpoint — do not hide the whole row.

## 4. Accessibility is a test, not an opinion

Run `axe-core` against every page (inject the bundle, `axe.run(document)`), and treat **serious and critical** as failures:

| Rule | What it really means |
|---|---|
| `color-contrast` | body text under 4.5:1, large text and UI edges under 3:1. Compute the ratio; do not eyeball it |
| `label-content-name-mismatch` | the accessible name must contain the visible text — usually an `aria-label` fighting the content |
| `image-alt` / `image-redundant-alt` | the alt says what the picture is, not what the caption already says |
| `label` | every input has a `<label>` or `aria-label` |
| `heading-order` | one `h1`, no skipped levels |
| `scrollable-region-focusable` | a box that scrolls needs `tabindex="0"` |

Beyond axe, check by hand: `:focus-visible` on every control (an `outline: none` with no replacement is a keyboard trap), `prefers-reduced-motion` for anything that moves for more than ~200 ms, and dark mode — a literal `rgba(255,255,255,.6)` fill under light text is invisible in a dark theme.

**The trap:** passing axe is not accessible. It is the floor. A `div` with `onclick` and no role still fails a screen reader and axe says nothing.

## 5. Performance, in the order it actually matters

1. **The layout does not jump.** Every `<img>` and `<iframe>` has `width` and `height` (or an `aspect-ratio`), so the space is reserved before the bytes arrive.
2. **Nothing blocks the first paint.** Stylesheets in `<head>`, scripts `defer` or `type="module"`, no synchronous third-party tag.
3. **Images are the budget.** `loading="lazy"` below the fold, `decoding="async"`, a `srcset` that matches the box, and a real format (WebP/AVIF) rather than a 2 MB PNG.
4. **Long tasks.** A loop that writes to the DOM from a `MutationObserver` watching that DOM is an infinite loop; a `setInterval` that is never cleared is a leak. Both freeze the page with no error to show for it.

## 6. The check list before you call it done

- [ ] The reported case reproduced, and now passes — in a browser, with a screenshot
- [ ] Console clean: no `pageerror`, no failed subresource for same-origin assets
- [ ] The responsive matrix above, at every width, on every page you touched
- [ ] axe: no serious or critical violations
- [ ] Keyboard only: every control reachable, focus visible, no trap
- [ ] `prefers-reduced-motion` respected
- [ ] Dark theme read, not assumed
- [ ] The page still works with JavaScript disabled, at least as static content

## 7. What goes in the reply

Name the file and line of the cause, not the symptom: "the rule at `assets/css/app.css:412` set `outline:none` with no `:focus-visible` replacement" beats "fixed the focus ring". Then say what you ran: the widths, the audit, the command. A visual fix with no screenshot is a guess.

Reference for the numbers: `references/web-quality.md`.
