# Polyglotarium 8.5.0 — redesign and quality roadmap

## Product direction

Polyglotarium is a self-contained engineering knowledge library. The website must make its own reference corpus easier to discover, understand and verify. The visual system should be editorial, restrained and recognizable: deep botanical green as the accent, warm neutral surfaces, strong typographic hierarchy, stable cards and purposeful micro-interactions. No floating numeric decorations, perpetual motion, external AI branding or remote AI dependency.

## Work included in 8.5.0

- Establish one canonical release version (`VERSION` and `package.json`).
- Correct the language index so it describes the real shared editorial approach without claiming every file has identical sections.
- Add a generated inventory for all 60 language packs, including their actual section maps, source-text sizes and URL occurrence counts.
- Close gaps in explicit testing/CI and hardware-security coverage, and enforce language-appropriate equivalents in the structural audit.
- Add responsive layout overrides for Doom and agent workspaces, including narrow mobile widths.
- Remove floated citation badges and use a normal vertical source-card layout.
- Add visible keyboard focus and reduced-motion behavior to the refinement layer.
- Keep Doom explicitly described as a local retrieval assistant, not a generative model.

## Required next phases

### Language-pack evidence audit

Audit all 60 language files individually. For each pack, record its current stable release, official documentation URLs, installation and compiler/runtime commands, version-sensitive syntax, package-manager commands, security guidance, testing guidance and known limitations. Mark claims as verified, stale, uncertain or not applicable. Do not invent commands or silently replace a project-specific recommendation with generic advice. The current structural audit is not proof of factual correctness.

### Doom retrieval quality

Improve query understanding using local-only normalization, phrase and identifier handling, language/error detection, field-weighted ranking, result diversity and answer templates grounded in retrieved passages. Every factual statement must be traceable to one or more local passages. If evidence is absent or contradictory, say so. Never label retrieval templates as model-generated reasoning.

### Full UX and accessibility validation

Test at 320, 360, 390, 768, 1024 and 1440 CSS-pixel widths. Check keyboard-only navigation, focus visibility, contrast, zoom/reflow, screen-reader labels, reduced motion, source-panel behavior and empty/error states. Capture screenshots on real browsers before visual sign-off.

### Performance and deployment

Measure Core Web Vitals on the deployed site, validate all generated links and assets, check cache headers and static index size, and compare built output with source. A local build does not deploy itself; publish only through the project’s authorized deployment workflow.

## Architecture boundaries

- No external AI API, hosted model endpoint or Indigo integration.
- The browser-side Doom experience may use the site’s own static corpus and local JavaScript search.
- A genuinely generative offline assistant would require bundled model weights and a compatible inference runtime; that is a separate product and hosting decision, not something lexical search can simulate honestly.
- External official documentation may be used by maintainers to verify authored content, but end-user search and answering remain grounded in the local library.
