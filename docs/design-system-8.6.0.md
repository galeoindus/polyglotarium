# Polyglotarium 8.6.0 — Visual design system

This document defines the visual and interaction system used by the 8.6.0 website reconstruction. It is the implementation reference for future interface changes.

## Direction

The site is an engineering knowledge workspace, not a scanned manual or a generic marketing landing page. The visual language is dark-first, high-contrast and information-dense without becoming cramped. A restrained aqua/lime signal palette distinguishes navigation, actions and evidence. The optional light theme uses the same component geometry and color roles.

## Layout grid and measurements

| Element | Measurement | Rule |
|---|---:|---|
| Maximum content shell | 1,380 px | Centered, fluid below maximum |
| Desktop page gutter | 32 px | 21 px on tablet, 13 px on narrow mobile |
| Header | 76 px minimum | Sticky, blurred surface, 1 px divider |
| Spacing base | 4 px | Main sequence: 4, 8, 12, 16, 24, 32, 48, 64, 88 px |
| Component radii | 8 / 14 / 20 / 28 px | Small controls / cards / panels / feature frame |
| Homepage columns | 1.08 : 0.92 | Hero copy and knowledge-preview frame |
| Feature cards | 4 columns | 2 columns under 1,180 px; 1 column under 420 px |
| Language cards | 4 columns | 3 columns under 980 px; 2 columns under 700 px; 1 under 420 px |
| Doom workspace | 258 / flexible / 320 px | Document rail / conversation / evidence sources |
| Doom tablet layout | 205 / flexible px | Evidence panel collapses |
| Doom mobile layout | Single column | Rail and source panel collapse; composer remains visible |
| Article measure | 76 ch | Reading width stays bounded independently of shell width |
| Table minimum width | 720 px | Horizontal scroll contained inside table wrapper |

## Color tokens

| Token | Dark value | Role |
|---|---|---|
| Background | `#070B14` | Global page canvas |
| Elevated background | `#0A1120` | Header and raised page regions |
| Surface | `#0E1728` | Cards and side panels |
| Surface 2 | `#132039` | Secondary controls and selected states |
| Surface 3 | `#1A2A45` | Deeper structural contrast |
| Primary text | `#EDF4FF` | Main text and headings |
| Secondary text | `#C4D1E5` | Long-form content |
| Muted text | `#8FA2BD` | Metadata and helper copy |
| Divider | `#243650` | Panel and component boundaries |
| Accent | `#69E3D0` | Primary action, active state, links |
| Highlight | `#C5F16D` | Focus outline and secondary emphasis |
| Secondary accent | `#86A4FF` | Secondary data and navigation accents |
| Code canvas | `#080D17` | Code blocks and code-first content |

Light mode maps these roles to a cool near-white canvas, white surfaces, dark navy text, teal primary actions and a soft blue divider scale. Components must use semantic CSS variables rather than hard-coded colors.

## Typography

- Primary type stack: Inter when installed, then the platform system UI stack. The build does not require a remote font service.
- Main display title: `clamp(2.5rem, 5.8vw, 5.2rem)`, 1.02 line-height, tight tracking.
- Page title: `clamp(2.35rem, 4vw, 3.5rem)`.
- Section title: fluid 1.55–2.35 rem.
- Body copy: 15 px base, 1.65 line-height; long-form article content 14 px, 1.8 line-height.
- Metadata: 9–11 px, semibold or monospaced according to role.
- Code: system monospace, 11–12 px, 1.7 line-height.

## Icon and brand rules

- Navigation and action icons are custom inline SVGs, 24 × 24 viewBox, no filled glyph font and no emoji fallback.
- Standard stroke: 1.8 px, round caps and joins. Rendered navigation size: 13–15 px; content icon size: 16–22 px.
- Icons are always paired with text where the action might otherwise be ambiguous. Decorative-only icons are hidden from assistive technology.
- The brand mark is a custom paired-bracket monogram with a central bridge node. Its dark teal/navy field and aqua/lime strokes are shared by the favicon and header mark.
- Avoid mixed icon families, ornamental floating symbols, arbitrary numeric decoration and icons used as substitutes for labels.

## Component behavior

- Navigation: sticky translucent surface; active item gets a quiet filled state and border. Hover is color/surface feedback, not a large movement.
- Buttons: 46 px minimum primary height on the homepage; a single filled primary action, outlined/secondary alternative, visible focus ring.
- Cards: 1 px semantic divider, 14–20 px radius, consistent padding, small hover lift limited to 4 px.
- Search: one global keyboard-accessible command palette and a consistent search affordance on the home page.
- Doom: conversation occupies the central reading column; sources are visibly separated in a dedicated evidence panel on wide screens. At narrower widths, sources are hidden as a separate column without forcing horizontal overflow.
- Tables: semantic header contrast and an internal horizontal-scroll wrapper.
- Motion: 160–200 ms transitions; all motion can be disabled with `prefers-reduced-motion`.

## Responsive breakpoints

- 1,180 px: reduce header density and feature grid columns; narrow Doom source/rail columns.
- 980 px: navigation moves to its own scrollable row; homepage hero stacks; Doom evidence column collapses.
- 700 px: mobile card grids, page gutters and conversation layout; Doom becomes a single-column workspace.
- 420 px: single-column feature/language grids, full-width primary actions and compact poster cells.

## Accessibility and implementation checks

The site retains semantic landmarks, explicit accessible labels for icon-only controls, visible keyboard focus, text-based active states, contained table scrolling and reduced-motion handling. Color tokens should maintain text contrast when used in their assigned roles. The dark-first default does not prevent a user-selected light theme. User content must not depend on hover-only disclosure.

## Scope of this design release

This release reconstructs the global navigation, homepage, feature cards, language index and detail-page shell, documentation presentation, Doom workspace, source panel, controls, brand mark and favicon assets. It does not claim that the underlying programming-language content has been fact-checked as part of a visual design change.
