# Accessibility and internationalisation

Both are cheapest when built in, and expensive when retrofitted. Both are also where Indian-language products most often break.

## Accessibility, the short list

- Semantic HTML first; ARIA only to fill gaps.
- Every input has a label; every image has `alt` (empty if decorative).
- Keyboard reachable, focus visible, focus order sane.
- Contrast at least 4.5:1 for body text, 3:1 for large text.
- No information by colour alone.
- Headings in order; landmarks on every page.
- Test at 200% zoom and with a screen reader once.

## Internationalisation

| Concern | Rule |
|---|---|
| Encoding | UTF-8 everywhere: source, database, HTTP headers, HTML `<meta>` |
| Text direction | `dir="auto"` or explicit; test RTL if you support Urdu |
| Length | Text expands 30% in translation; do not fix widths |
| Numbers | Format with `Intl` / ICU: ₹1,180.00, 1,18,000 in Indian grouping |
| Dates | `dd/mm/yyyy` for India; never assume month-first |
| Plurals | Use the platform's plural rules, not `count > 1` |
| Sorting | Locale-aware collation, not byte order |
| Fonts | Test the actual script: Devanagari conjuncts, Tamil, Bengali |

## The Indic-script traps

1. **Length**: `"नमस्ते"` is 3 graphemes, 6 code points, 18 bytes. Any `length` that is not grapheme-aware will truncate it.
2. **Slicing**: cutting at a byte or code-unit boundary splits a matra and produces a broken glyph.
3. **Case**: Indic scripts have no case; `toUpperCase` is a no-op but `toLowerCase` can corrupt some scripts.
4. **Search**: normalise Unicode before comparing; do not compare raw bytes.
5. **Input**: test with a real keyboard, not transliteration.

## Before you ship

- [ ] Labels, alt text, and focus states on every control
- [ ] Contrast checked
- [ ] Numbers and dates formatted per locale, not hard-coded
- [ ] A real Hindi/Tamil/Bengali string tested end to end, not "Hello"
- [ ] Truncation, padding and counting are grapheme-aware
