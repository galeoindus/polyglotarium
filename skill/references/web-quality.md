# Web quality — the numbers behind the checks

The web module says what to check. This file holds the values, so nothing is eyeballed.

## Contrast

WCAG 2.2 AA: **4.5:1** for body text, **3:1** for large text (≥ 24 px, or ≥ 18.66 px bold) and for UI edges, icons and focus indicators.

```
L = 0.2126 R + 0.7152 G + 0.0722 B      (each channel linearised: c/12.92 if c ≤ 0.03928, else ((c+0.055)/1.055)^2.4)
ratio = (Lmax + 0.05) / (Lmin + 0.05)
```

Reference values that catch most real failures:

| Foreground | Background | Ratio | Verdict |
|---|---|---|---|
| `#8590a6` | `#ffffff` | 3.21 | fails body text — a very common "muted" grey |
| `#667085` | `#f4f6fc` | 4.60 | passes |
| `#5c6880` | `#f4f6fc` | 5.19 | passes |
| `#8ba7ff` | `#1b263a` | 5.4 | passes (dark theme accent on a dark card) |
| `#8ba7ff` | a 64% white fill over `#1b263a` | 1.08 | unreadable — the pill bug |

Two rules that prevent the class of failure:

- **A colour that comes from a token must sit on a background that also comes from a token.** A literal `rgba(255,255,255,.6)` fill is light in both themes; the text on it is not.
- **Test both themes.** A component that passes in light mode fails in dark whenever either side of the pair is hard-coded.

## Focus

- Every interactive element shows a `:focus-visible` ring of at least 3:1 against its surroundings, 2 px or more thick.
- `outline: none` with no replacement is a defect, not a style.
- A ring drawn at 60% opacity over white is usually under 3:1 — use the ink colour, not the accent at low opacity.

## Targets and spacing

- Minimum 44 × 44 CSS px for a tap target (24 × 24 is the WCAG 2.2 floor, 44 is the platform guidance and the safer number).
- At least 8 px between adjacent targets.
- A control smaller than 24 px is a failure even if it is inside a larger label.

## Layout

- No horizontal scroll: `documentElement.scrollWidth <= innerWidth` at 320, 390, 768, 1024, 1280, 1440.
- Fixed elements: two at the same `bottom` overlap. Budget their bands explicitly (nav 0–64, launcher 78–134, toast above 140).
- Sticky headers: `scroll-margin-top: var(--header-height)` on every anchor target, or in-page links land under the bar.
- Reserve space for media: `width`/`height` attributes or `aspect-ratio`, so nothing shifts after paint.

## Motion

- Anything that moves for more than ~200 ms needs a `prefers-reduced-motion: reduce` branch that stops it — not a shorter version of it.
- Parallax, autoplay video and background drift are the three that trigger vestibular symptoms most often.

## Text

- Body copy 16 px minimum, line-height 1.5 or more, measure 45–75 characters.
- Truncation is grapheme-aware: slicing a Devanagari or emoji string by code unit splits a cluster. Truncate on a grapheme boundary, or clip in CSS.
- `lang` on `<html>`, and on any inline passage in another language.

## Performance budget that a static site can hold

| Metric | Target | What usually breaks it |
|---|---|---|
| LCP | < 2.5 s on 4G | a hero image with no `srcset`, no `width`/`height` |
| CLS | < 0.1 | images without dimensions, a font swap with no `size-adjust` |
| INP | < 200 ms | a long task in a scroll or input handler |
| JS shipped | < 200 KB compressed for a content page | a framework for a page that renders text |

## The audit command set

```bash
# accessibility, every page
node -e "…axe.run(document)…"        # or: npx @axe-core/cli http://localhost:4173
# contrast and layout at every width
# (puppeteer/playwright: setViewport + screenshot + scrollWidth check)
# images and alt text
# (axe covers the missing ones; check the redundant ones by reading)
```
