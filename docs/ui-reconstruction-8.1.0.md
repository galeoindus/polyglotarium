# Interface reconstruction 8.1.0

## Scope

The 8.1.0 interface pass changes the presentation layer and retrieval experience
without replacing the reference corpus or adding a server-side dependency. The
site remains a static build rendered by `tools/build_site.py` and served from
`dist/`.

## Design system

The shared stylesheet defines light and dark theme tokens, an indigo/teal accent
system, semantic surface and text colours, a consistent spacing/radius scale,
responsive containers, keyboard focus states and component-level styles. The
site shell uses a sticky navigation surface, compact utility links and a mobile
navigation row that remains horizontally scrollable rather than disappearing.

The home page has a clear hero, concise value statement, inventory metrics,
entry-point cards and a local problem router. The remaining pages share the same
header, breadcrumbs, page-head, content measure, tables, code blocks, cards and
footer patterns. Decorative artwork is CSS-only; there are no remote image or
font dependencies in the critical path.

## Motion and accessibility

Motion is limited to meaningful transitions: navigation and card hover/focus,
search palette entrance, and scroll-reveal for selected content. The stylesheet
contains a `prefers-reduced-motion` override that removes non-essential movement.
Keyboard focus remains visible, the search palette retains its keyboard controls,
and mobile navigation remains available at narrow widths.

## Search architecture

`tools/search_index.py` builds deterministic section-level records from approved
first-party sources. `tools/build_site.py` writes `dist/data/library.json` with
schema version 2. `tools/site.js` loads that static file once, applies lexical
AND matching and weighted ranking over titles, headings, summaries, tags and
body text, and shows a bounded excerpt. Search results link to rendered pages
and section anchors. No query is sent to an external service.

This is full-text lexical retrieval. It does not perform vector similarity,
semantic reasoning, live web search or generative answer synthesis.

## Validation

The build and static QA validate generated pages, local links, anchors, theme
contrast, reduced-motion support, mobile navigation and search-index schema,
unique IDs and local destinations. Unit tests cover deterministic records,
source scope, full-text fields, Sutra rule separation and technical punctuation.

A manual multi-browser visual pass should still be run before public deployment.
The automated environment used for this reconstruction did not permit browser
navigation to the local preview, so no screenshot-based visual sign-off is
claimed here.
