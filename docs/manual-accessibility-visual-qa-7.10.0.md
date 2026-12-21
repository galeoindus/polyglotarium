# Manual accessibility and visual-browser QA — 7.10.0

**Review date:** 2026-12-21  
**Status:** static checks completed; manual real-device/browser/assistive-technology sessions **NOT RUN**.

## Environment limitation

The available session did not have an attached interactive browser context or physical iOS/Android/desktop devices. The connected browser interface returned an explicit “originating browser context” access error. A previous local headless Chromium screenshot attempt timed out. No real keyboard session, screen reader, touch device, browser rendering engine, zoom/reflow session or physical display was available. Therefore this report does not represent a completed manual visual or assistive-technology audit and must not be used as WCAG conformance certification.

## Static checks completed

The repository's static site QA (`python3 tools/build_site.py` followed by `python3 tools/qa_site.py`) inspects generated HTML pages for document title/lang/viewport metadata, main and labelled navigation landmarks, skip-link targets, duplicate IDs, image alternative text, accessible names on links and controls, heading order, and local links/assets/fragments. It also checks CSS for visible focus rules, reduced-motion handling, mobile navigation availability, and selected theme text-token contrast against the configured backgrounds.

The latest static run inspected 102 HTML pages and passed. Source corrections in this release include explicit labels for the problem-router/playground/filter controls, recognition of the existing wrapping labels for Agent Rules checkboxes, sequential heading levels for generated panels, a mobile navigation layout that no longer hides the primary links, and more legible light-theme accent tokens.

Static limits: the checker does not calculate rendered bounding boxes, hit areas or overflow at each viewport; it cannot verify focus order or focus obscuration in a live browser, text resizing/reflow, zoom at 200%/400%, forced-colour rendering, actual animation behaviour, browser accessibility trees, or screen-reader announcements.

## Required manual test matrix — outstanding

| ID | Device / browser / assistive technology | Required manual checks | Result |
|---|---|---|---|
| M01 | Windows 11, current Chrome, keyboard only | Complete navigation with Tab/Shift+Tab; activate controls with Enter/Space; Escape closes palette; focus returns to opener; no keyboard trap. | NOT RUN — no interactive browser session |
| M02 | Windows 11, current Firefox, keyboard only | Same as M01; inspect focus order, focus visibility, fixed/sticky header interference and skip link. | NOT RUN — no interactive browser session |
| M03 | Windows 11, NVDA + Firefox | Read landmarks, headings, links, form labels, live status/search results; verify meaningful control names and status changes. | NOT RUN — no screen reader session |
| M04 | Windows 11, NVDA + Chrome | Repeat key flows; compare announcements, heading navigation, table/list semantics and dialog focus. | NOT RUN — no screen reader session |
| M05 | macOS, Safari + VoiceOver | Rotor landmarks/headings/links; command palette dialog; form controls and dynamic search/status announcements. | NOT RUN — no macOS/VoiceOver session |
| M06 | iPhone (current iOS), Safari + VoiceOver | Touch exploration, rotor, orientation change, zoom, navigation scroll, button labels, focus and no clipped content. | NOT RUN — no iPhone/iOS session |
| M07 | Android phone, current Chrome + TalkBack | Explore by touch and swipe; labels/roles/states; filter and playground control announcements; orientation change. | NOT RUN — no Android/TalkBack session |
| M08 | Android phone, touch only | Verify all tap targets, spacing, horizontal navigation scroll, sticky elements, viewport-fit and no accidental adjacent activation. | NOT RUN — no physical device |
| M09 | Desktop Chrome, 1440×900 and 1280×800 | Visual inspection of home, languages, language detail, playbooks, Sutra, playground, Agent Rules, docs; compare alignment, clipping, wrapping and hierarchy. | NOT RUN — no live browser rendering |
| M10 | Mobile Chrome/Safari, 320, 360, 390 and 430 CSS px widths | Check horizontal page overflow, nav reachability, code blocks, tables, cards, dialogs, forms and footer. | NOT RUN — no live browser rendering |
| M11 | Desktop + mobile browser zoom | 200% text zoom and 400% browser zoom/reflow; verify no loss of content/functionality or two-dimensional page scroll except intrinsically two-dimensional content. | NOT RUN — no live browser session |
| M12 | Desktop + mobile dark/light preferences | Compare default, explicit light/dark, system preference and persistence; inspect text, links, badges, borders and code samples. | NOT RUN — no rendered browser session |
| M13 | Windows forced-colors / high contrast | Verify focus indicators, controls, selected states and content remain discernible. | NOT RUN — no Windows session |
| M14 | Reduced-motion OS preference | Verify reveal animations and scrolling effects are suppressed or reduced without hiding content. | NOT RUN — no device/browser session |
| M15 | Touch + pointer visual inspection | Measure target boxes and separation; verify WCAG 2.2 AA 24×24 CSS px minimum criterion or an applicable exception. | NOT RUN — rendered bounds unavailable |
| M16 | Keyboard + screen reader, palette/dialog | Check labelled dialog, initial focus, modal containment, Escape, focus restoration and background inertness/announcement. | NOT RUN — no interactive/AT session |
| M17 | Playground and Sutra filters | Type, clear, empty-results and error states; ensure results are exposed in logical reading order and announced when needed. | NOT RUN — no interactive/AT session |
| M18 | Language cards, generated Agent Rules | Check label click target, checkbox states, selected counts and downloaded result feedback; verify no nested/ambiguous interactive controls. | NOT RUN — no interactive browser |

## Acceptance criteria for a real-device sign-off

1. Run every row above on supported, current browser/OS versions and record exact versions, viewport size, device, assistive technology version, tester and date.
2. Capture screenshots for each page/viewport and a short defect log with reproducible steps. Record computed contrast and target dimensions from rendered pixels, not source CSS alone.
3. Resolve every blocker and critical/serious accessibility issue; rerun affected flows and update each row to PASS/FAIL with evidence.
4. Have a human screen-reader user validate the key tasks; static markup checks alone are not a substitute.

## Standards references

- [WCAG 2.2](https://www.w3.org/TR/WCAG22/)
- [Contrast Minimum (4.5:1 for normal text)](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)
- [Target Size Minimum (24×24 CSS px, with exceptions)](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)
- [Focus Visible](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html)
- [Focus Not Obscured (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html)
