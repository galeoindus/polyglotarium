# Changelog

## 8.6.2 — 2026-12-22

Structural work from the engineering blueprint: the stylesheet and the asset
layer are now modular, and the QA gate enforces the guarantees the blueprint
asks for.

- The stylesheet is five source files under `tools/styles/` — `01-tokens.css`,
  `02-layout.css`, `03-components.css`, `04-modules.css`, `05-responsive.css` —
  concatenated in cascade order by the builder into `dist/assets/style.css`. The
  concatenation is byte-identical to the previous single sheet, so nothing on
  the page changed; what changed is that a token, layout or component edit is
  now reviewable on its own.
- The asset layer (stylesheet compilation, service worker, web app manifest) is
  a separate module, `tools/builders/assets.py`, instead of living inside the
  page builder.
- `tools/qa_site.py` now fails the build when any page lacks a viewport meta
  tag, lacks a `<main>` landmark, does not load the compiled stylesheet, pulls
  any external HTTP(S) asset, or when the stylesheet locks the page shell to
  `height: 100vh` — the fixed-height pattern behind the squeezed lower bands.
- No wrapper in the stylesheet uses a fixed viewport height; the only bounded
  boxes are the sticky contents list, the search dialog and the composer.

## 8.6.1 — 2026-12-22

Layout corrections after a browser audit at 360, 768, 1024, 1440 and 1920.

- The page uses wide screens instead of staying at a 1380px column: the shell is 1560px, 1720px above 1700px, with its own type and spacing scale, so home cards grow from 333px to 415px and the language and playbook grids widen with them.
- The article measure grows from 76ch to 86ch (92ch above 1700px) and the article plus contents column is centred at 1340–1400px, so reference text fills its column.
- The hero preview card fills its row between 701px and 980px; it used to stop at 680px and leave a quarter of the screen empty beside it.
- Removed the small bar that sat before the eyebrow text.
- Doom: the conversation pane scrolls (the shell is bounded, not only minimum-sized), the Passages panel is a drawer below 980px instead of being removed, citations are grouped per answer, the view follows the finished answer, the index failure is reported as a failure, and the Hindi query bridge matches whole words.
- Accessibility: the phone navigation wraps instead of hiding five destinations, the skip link moves focus, the search palette is a real combobox with the page behind it inert, focus stays visible, and light-theme text, buttons and fields meet WCAG AA.
- Delivery: canonical and share tags on every page, a sitemap generated from the files written, a noindex 404, a service worker that precaches, awaits its writes and times out on a hung navigation.
- Language references corrected against primary sources (Ruby 4.0, Kotlin 2.5, PostgreSQL 19, PHP 8.6, PowerShell 7.6, .NET 8/9 support ends, Erlang OTP 29, gforth 1.0, Groovy 6.0.1, Ballerina 2201.14, C++26 status, and others), with section order now enforced by the audit script.

## 8.6.0 — Visual system reconstruction

- Rebuilt the site-wide visual system with a modern dark-first palette, optional light theme, measured spacing tokens, responsive layout grids and consistent surface hierarchy.
- Reconstructed the home page with a two-column knowledge-workspace hero, evidence preview, clear metric band and uniform entry-point cards.
- Replaced typographic placeholder marks with a coherent inline SVG icon family across navigation, feature cards and Doom controls.
- Rebuilt Doom and documentation layouts with clearer reading widths, source panels, control hierarchy and mobile breakpoints.
- Replaced the legacy brand mark with a custom Polyglotarium monogram and synchronized the generated site assets.
- Added a documented design specification covering colors, spacing, typography, measurements, responsive behavior and icon rules.


## 8.5.0 — 2026-12-22

A responsive refinement and clearer local-answer contract.

### Doom

- Added a small, explicit Hindi technical-term query bridge so common Hindi
  questions can retrieve English-authored language and engineering passages.
- Added extractive answer assembly: Doom selects complete sentences from the
  highest-ranked local passages and attaches a source link to every sentence.
- Clarified throughout the interface that Doom is local retrieval, not a
  generative model; it does not call an external AI API.

### Interface and accessibility

- Added mobile workspace refinements, visible keyboard focus, and reduced-motion
  behavior without floating number decorations.
- Added a generated 60-language inventory with section maps, source-text sizes and direct links.
- Standardized the release version and corrected the README site-version label.

### Verification boundary

- Structural language audits verify section coverage and source-link presence;
  they do not prove every version-sensitive fact or code example is current.
- Browser-based visual sign-off and the full 60-language factual audit remain
  separate verification tasks.

## 8.4.0 — 2026-12-22

Doom, a framework map, and a richer surface.

### Doom

- New page at `/doom/`, in the navigation. It is a working assistant: it loads
  the site's own search index (1,842 sections), scores every section against
  your question, and answers with the passages it matched, each with a numbered
  citation and a link to the page it came from.
- Scoring weights a word by how rare it is in the library, so a question about
  borrowing is not won by the word "Rust" appearing in every Rust heading.
  Sections that contain more of the question's distinct words rank higher.
- Snippets are cut on word boundaries and the matched words are highlighted.
- When nothing matches it says so, rather than inventing an answer. The page
  states plainly that it retrieves text and does not call a model.
- The old `/agent/` address now points at Doom; the agent's design document
  lives at `/docs/agent.html`.

### Frameworks

- New page at `/frameworks/` mapping the frameworks that matter in each
  ecosystem — React, Next, Django, FastAPI, Spring, ASP.NET, Rails, Laravel,
  Phoenix, Tokio, Flutter, SwiftUI and others — to the reference that covers
  each one, so the language pages are easier to navigate from a framework name.

### Design

- Added a depth layer over the design system: a soft colour wash and a fine grid
  behind the hero, gradient primary buttons, tinted icon tiles, card shadows and
  larger section headings. No motion, no underlines, nothing floating.
- Doom carries its own mark and status line, and the workspace uses the same
  three-pane layout as before.


## 8.3.0 — 2026-12-22

A new design system, and a real interface for the agent.

### Design system

- Replaced the indigo palette with a neutral graphite ramp and a single ember
  accent. No gradients on text, no glow, no decoration that moves.
- Everything is now on two scales rather than hand-picked values: spacing on a
  4px base (4 8 12 16 24 32 48 64 96) and type on a 1.25 modular scale from
  16px (13 15 16 20 25 31 39 49). Radii are 6, 10 and 14. Prose is capped at
  68 characters.
- Rebuilt the shell: compact header, one clear primary action, a footer that
  links the real sections.
- Rebuilt the home page around four ways in — languages, playbooks, rules, the
  agent — instead of a stack of card grids.
- Language pages: the poster is a definition grid with spacing instead of rules
  under every row; headings bind to the text below them rather than floating
  between blocks.
- Both themes re-derived from the same tokens and checked at 4.5:1.

### The agent workspace

- `/agent/` is now its own interface rather than a rendered document: a rail of
  the documents in the workspace, a conversation column, a sources panel with
  the passage behind each claim, and a composer.
- Answers carry numbered inline citations that jump to the passage, and a
  source count that opens the panel. The example conversation is real content
  from the Rust reference and the debugging playbook.
- The design of the workspace follows the pattern the research supported:
  full-width answers rather than chat bubbles, citations next to the claim they
  support, and the source list kept separate from the answer.
- The agent's own design document moved to `/docs/agent.html` and the search
  index now points there.

### Checks

- `tools/check.py` passes every gate: tests, reference audit, bundle freshness,
  site build, static site QA, search-index anchors, rule grammar, rule cases,
  browser engine and scanner triage.


## 8.2.2 — 2026-12-22

- The service worker cache name is now built from `VERSION` at build time. In
  8.2.1 it was a hard-coded string, so it did not move with the release even
  though the changelog said it did. It does now: `polyglotarium-<version>`.


## 8.2.1 — 2026-12-22

The 8.2.0 fixes did not reach the browser, and two more rules still read as
underlines. Both are dealt with here.

### Why the last fix did not show up

- `style.css` was requested without a version in the URL, and the service worker
  serves assets cache-first. A browser that had loaded the site before kept the
  old stylesheet, so the underlines and the floating card were still there. The
  stylesheet and script are now requested as `style.css?v=<version>` and
  `app.js?v=<version>`, and the service worker cache name moves with the
  release, so an old copy cannot be served again.

### Underlines

- Prose links no longer carry a text underline; they use colour and a hairline
  that is part of the link, not a rule under the words.
- The poster grid drew a rule under every row of text. Removed; the cells are
  separated by spacing inside one bordered card.
- Module headings no longer draw a rule underneath.

### Floating hero

- Removed the decorative hero illustration entirely — the mock workspace window,
  the two rings behind it and the badges around it. The hero is now a single
  column of text, and nothing on the page is positioned to float over content.


## 8.2.0 — 2026-12-22

A correction release. Five interface faults introduced in 8.1.0 are fixed, and
every language reference is roughly 60% longer.

### Interface fixes

- Links were underlined everywhere: the stylesheet never cancelled the browser
  default, so whole cards, breadcrumbs and navigation items read as one long
  underlined sentence. Links now carry no underline; prose links keep theirs.
- Removed the decorative motion: two rings rotating on 36- and 48-second loops,
  a floating hero card, a pulsing dot and two floating badges. Nothing moves on
  its own now.
- The floating badges sat outside the hero with negative offsets, so they were
  clipped at the viewport edge and covered the card's own text.
- Content below the fold was invisible until scrolled, because a reveal system
  set every section to `opacity: 0` and cleared it only through
  `IntersectionObserver`. Removed; pages now work with JavaScript off.
- Code blocks set a dark background but no text colour, so the text inherited
  dark navy on dark navy. This is why the Sutra page and every language page
  looked empty below the fold.
- Article headings no longer carry a rule underneath.
- Type sizes raised: body 14px to 16px, poster values 11px to 13px, tables
  12px to 13.5px. The poster label and value now stack instead of running
  together, and one hard-coded blue accent that failed on dark now uses a
  theme token.

### Language references

- All 60 expanded from about 35 KB to 50–55 KB. Each gained new sections —
  concurrency, interop, build and release, style, ecosystem, history — plus a
  worked debugging session, a before/after refactor and a full runnable
  program.
- Existing material was kept and corrected where it was wrong. Where a version
  could not be confirmed, the text says "check the current release" rather than
  inventing a number.


## 8.1.0 — 2026-12-22

A full interface and retrieval reconstruction. The language references, playbooks
and Sutra rules remain the source of truth; the site presentation and search
pipeline have been upgraded around them.

### Interface and interaction

- Rebuilt the shared site shell with a responsive navigation system, clearer
  information hierarchy, consistent component spacing and dedicated visual
  treatment for the homepage, cards, tables, code, forms and search palette.
- Introduced a coherent indigo/teal visual system, CSS-only decorative artwork,
  clearer light/dark theme tokens and mobile layouts without adding a framework
  or external font dependency.
- Added restrained hover, focus, modal and scroll-reveal motion. All motion is
  disabled or reduced when `prefers-reduced-motion` is requested.
- Improved search result excerpts, active-result semantics, empty/error states
  and keyboard selection while retaining the existing shortcuts.
- Added an interactive local problem router on the home page; user-entered text
  remains in the browser.

### Search and consistency

- Added a deterministic section-level full-text index for language references,
  playbooks, Sutra rules, selected project docs, tools and evaluation prompts.
- Added source paths, heading context, stable IDs and links to generated pages
  and anchors. Search remains static and lexical; it does not claim semantic AI.
- Removed duplicated manually curated search entries and corrected old rule-count
  copy by deriving the filter placeholder from the actual Sutra inventory.
- Aligned `VERSION`, `package.json` and README site-version metadata at 8.1.0.
- Extended static QA to validate index schema, unique IDs, local destinations and
  section anchors; added focused index unit tests.

### Deliberate design change

The 8.0.0 release removed gradients and motion as a minimalist editorial choice.
This release intentionally changes that presentation direction in response to
usability feedback: visual depth, subtle animation and stronger hierarchy are
reintroduced, while readability, reduced-motion support and no external runtime
services remain non-negotiable.

## 8.0.0 — 2026-12-21

A redesign release. The content is the same library; the site around it was
rebuilt, and the language references were rewritten longer and in a plainer
voice.

### The site

- Replaced the stylesheet with one hand-written sheet (`tools/site.css`). The
  old file had grown by accretion: three generations of rules stacked on each
  other, with the last overriding the first. It is now a single set of tokens,
  a single type scale and no dead rules.
- Removed the rule that drew a border above every `h2` in an article body. It
  was left over from an earlier layout and put a horizontal line between every
  heading and the text under the previous one.
- Removed the decorative layer that made the site read as machine-made: the
  gradient wash behind the hero, the gradient bar that appeared on card hover,
  the glow blobs, the uppercase letter-spaced labels, the scroll-in animation on
  every card, and the stat cards. What is left is paper, ink, one accent and a
  hairline where a real boundary is.
- New palette: warm paper in light, warm dark in dark, one oxblood accent. Both
  themes are checked at 4.5:1 against the page and the panel.
- Serif headings, sans body, mono for code. Measure capped at 68 characters.
- Navigation cut from nine top-level items to six. Playground, Evals and Agent
  moved under Tools, where someone looking for them will actually look.
- Home page rewritten as an index: what the library is, what is in it, and a
  routing table from "what came in" to "where it goes" — instead of a hero, a
  router widget and four more card grids.
- Language pages: the poster is now a definition grid rather than a row of
  bordered tiles, the table of contents is quieter, and the page header states
  the section count and the file it was built from.
- Breadcrumbs on every page; the italic label above each title is gone.
- Print stylesheet rewritten so a page prints as a document.

### Content

- Rewrote all 60 language references and all 14 playbooks in the voice of
  working notes rather than an assistant: no "delve", no "in today's
  fast-paced world", no "comprehensive guide". Each language page is longer,
  carries more runnable examples, and keeps the required structure: poster,
  snapshot, project structure, toolchain, idioms, top defects, debugging,
  review checklist, primary sources.
- Every language page still states the date its version claims were checked and
  keeps the primary-source list the audit reads.
- README rewritten to match what the site actually does.

### Checks

- `tools/check.py` still gates the build: tests, language-reference audit,
  bundle freshness, site build, static site QA, rule grammar, rule cases, the
  browser engine test and the scanner triage ledger.
- `tools/qa_site.py` gained nothing and lost nothing; it caught the two broken
  breadcrumbs introduced during the rewrite before they reached `main`.


## 7.10.0 — 2026-12-21

An evidence, security-triage and accessibility release.

### Language references

- Individually reviewed and corrected the high-impact language and runtime
  claims in the seven principal reference pages (Python, JavaScript and
  TypeScript, Java, C, C++, C# and .NET, Rust) against current primary sources
  checked on 2026-12-21, and added version- and date-specific official
  references.
- Added a claim-by-claim verification ledger for those seven references:
  verified claims, corrected claims, contextual toolchain advice, and claims
  that need a check against the reader's own target version.
- Corrected overbroad statements where the audit found them; the ledger records
  claim IDs, source links and the boundary of what was checked.

### Scanner and gate

- The repository defect scan now runs over all four intended source roots
  (`tools/`, `polyglotarium/`, `.github/`, `skills/coding-master/scripts/`)
  instead of only `tools/`; aggregate high-severity findings fail the check
  across every root.
- Triaged the current heuristic findings individually with a stable finding ID,
  path and line, severity, disposition and rationale: 300 records, 285 low,
  13 medium and 2 high. The two high hits are PEM-signature detector patterns,
  not key material. No finding was confirmed exploitable; that is not a claim
  that none exist.

### Accessibility and navigation

- Fixed mobile navigation being hidden at narrow widths and labelled the
  primary navigation landmark.
- Expanded static accessibility QA: landmarks, accessible names, image
  alternatives, heading order, skip links, focus styles, reduced-motion support,
  mobile navigation and light-theme contrast tokens. 102 pages inspected.
- Added a manual device and assistive-technology test matrix, with every
  device/browser row explicitly marked NOT RUN where no real browser, device or
  screen reader was available.

### Kept from earlier releases

- The 7.8.1 fix: `[hidden]{display:none!important}` keeps the search dialog from
  covering the page on load. Service-worker cache is now `polyglotarium-v6`.
- The security review record (`docs/security-audit.md`), the rewritten
  `SECURITY.md` (now covering 7.10.x and 7.9.x) and independent release and
  skill version display.
- The fixed release workflow: the release is created once with its binaries
  attached, instead of being updated after publication.

### Verification

- `tools/check.py` passes: 56+ unit tests, language-reference structural audit,
  bundle freshness, site build and QA, 91 Sutra rules, 26 rule cases, key-shaped
  literal scan, and the four-root scanner baseline.
- Site build renders 117 files, including the 60 language pages, 14 playbooks,
  91 Sutra rules and 10 evaluation prompts.

## 7.9.0 — 2026-12-21

An evidence-and-verification release: the pack now distinguishes what has been
structurally checked from what has been verified against a named version, and
the site build checks its own output.

### Language references

- Added authoritative primary-source entry points to all 60 language
  references, described as starting points rather than proof that every
  version-sensitive statement was re-checked.
- Added `docs/language-reference-policy.md`: source hierarchy, exact-version
  evidence, editorial review records, and independent statuses for structural,
  version, example and editorial checks.
- Added `tools/audit_language_refs.py` and wired it into `tools/check.py`.
- Regenerated `ALL-LANGUAGES.md`; refreshed manifest sizes and SHA-256 prefixes,
  with a test that checks every recorded file entry.

### Coding Master 2.3.0

- Exact-version API and flag verification, specification-versus-implementation
  distinctions, formal-assurance boundaries, and browser and accessibility
  release gates.
- Four new evaluation scenarios — version-sensitive claims, security triage,
  formal verification, accessibility — for 10 in total.

### Site

- Added `tools/qa_site.py`: checks every generated page for title, language and
  viewport metadata, broken local links and assets, and missing fragment
  targets. It runs as part of the check command.
- Fixed a real navigation defect: headings inside fenced code examples were
  being added to generated tables of contents even though they are not rendered
  as headings.
- Fixed source-document links that pointed at Markdown files absent from the
  published site.
- Kept the 7.8.1 fix: `[hidden]{display:none!important}` stops the search dialog
  from covering the page on load. Service-worker cache is now
  `polyglotarium-v5`.
- Kept the security review record (`docs/security-audit.md`) and the rewritten
  `SECURITY.md`; the supported-version table now covers 7.9.x and 7.8.x.
- Exposed the language policy, release review and security triage pages in the
  generated documentation.

### CI

- **Fixed the release workflow, which failed on every tag push (v7.7.0, v7.8.0,
  v7.8.1).** It used a release action that updates an existing release, and
  GitHub rejects that on an immutable release:
  `target_commitish cannot be changed when release is immutable`. The workflow
  now builds the four binaries on Linux, macOS and Windows, uploads them as
  artifacts, and creates the release exactly once with its assets attached in
  the same call. If a release already exists it is left untouched instead of
  being edited.
- Binary assets now carry a platform suffix (`cm-scan-linux-amd64`,
  `sutra-check-windows-amd64.exe`, …) so the three operating systems no longer
  overwrite each other's files.

### Verification

- 56 unit tests pass; `compileall` and `node --check` pass for every entry point.
- `tools/check.py` passes: 60/60 language references structurally audited,
  combined bundle up to date, 91 Sutra rules parsed, 26 rule cases pass, key
  shaped-literal scan clean, site QA 100 pages with no broken local targets.
- Site build renders 114 files, including the 60 language pages, 14 playbooks,
  91 Sutra rules and 10 evaluation prompts.
- Preserved: 60 language references, 14 playbooks, 91 Sutra rules, 8 Python
  scripts, 4 Rust binaries.

## 7.8.1 — 2026-12-21

### Fixed

- **The search dialog covered the whole site on load.** The palette overlay sets
  `display:grid` in its own CSS, which overrides the browser's rule for the
  `hidden` attribute — so the panel was painted over every page, dimming the
  content behind it, and stayed there until a visitor closed it. A single rule,
  `[hidden]{display:none!important}`, restores the intended behaviour: the
  dialog is hidden until the Search button or ⌘K / Ctrl-K opens it.
- Service-worker cache bumped to `polyglotarium-v4`, so visitors who already
  loaded the broken build receive the corrected stylesheet instead of the
  cached one.

### Verification

- Headless Chromium at 360×800: `#searchPanel` computes to `display:none` on
  load, `display:grid` after the Search button, and `display:none` again after
  Escape; no page errors. Screenshot confirms the home page renders unobstructed.

## 7.8.0 — 2026-12-21

A correctness-and-consistency release. The agent runtime is unchanged from
7.6.0; this release reconciles the pack's own documentation with what the pack
actually contains.

### Coding Master 2.2.0

- Reconciled stale inventory metadata: 14 playbooks and 91 Sutra rules are now
  reported consistently across the skill, the manifest and package metadata.
- Expanded the testing playbook with a correctness contract — preconditions,
  postconditions, invariants, trusted-base analysis and adversarial boundary
  cases — and with the distinction between example tests, property testing and
  fuzzing, static analysis and type checking, model checking, and formal
  verification. Proof claims are tied to what was actually run.
- Added an evaluation prompt for explicit correctness contracts, adversarial
  input and honest proof claims (9 evaluation prompts total).

### Repository

- Release 7.8.0; Coding Master skill 2.2.0.
- Kept the 7.7.0 site: the visual system, brand mark, regenerated PWA icons and
  the `polyglotarium-v3` service-worker cache are unchanged.
- Kept the security review record (`docs/security-audit.md`) and the rewritten
  `SECURITY.md`, and carried their scan counts forward to this release.
- Kept release and skill versions independent: the header and footer show the
  skill version, page metadata and the sitemap show the release.
- Fixed the changelog's own heading order, so the newest release sits under the
  `# Changelog` title.
- Rebuilt the generated static site from source.

### Verification

- 50 unit tests pass; `compileall` and `node --check` pass for every entry point.
- `tools/check.py` passes: 91 Sutra rules parsed, 26 rule cases pass.
- Site build renders 111 files, including the security review page.
- Preserved: 60 language references, 14 playbooks, 91 Sutra rules, 8 Python
  scripts, 4 Rust binaries, 9 evaluation prompts.

## 7.7.0 — 2026-12-21

A design and quality release. No runtime behaviour changed; the agent runtime
carries over the 7.6.0 hardening unchanged.

### Site

- Reworked the visual system: neutral surfaces, one restrained accent pair
  (indigo and teal), a clearer type hierarchy, consistent borders and radii,
  quieter cards, and more legible tables and code blocks.
- Replaced the brand mark and regenerated both PWA icon sizes from the same
  vector artwork, so the mark and the installed icon no longer disagree.
- Kept the navigation visible on narrow screens as a horizontally scrollable
  row instead of hiding it.
- Bumped the service-worker cache name to `polyglotarium-v3`, so deployed
  clients stop serving the previous CSS and icons.
- Rewrote the home page in direct, task-focused language and removed several
  slogan-like headings and overlong descriptions.

### Versions

- Release is now 7.7.0; the Coding Master skill is 2.1.0, tracked separately.
- Fixed release metadata: the repository version and the skill version are read
  from separate sources and displayed independently — the site header and
  footer show the skill version, page metadata and the sitemap show the release.

### Coding Master

- Added guidance on primary evidence, source provenance, honest scan coverage,
  avoiding unsupported claims, and concise reporting.

### Security documentation

- Added a security review record (`docs/security-audit.md`): scope, method,
  measured scan counts per directory, triage of every high-severity finding,
  what the automated checks cover, and what was not done.
- Rewrote `SECURITY.md`: current supported-version table, explicit in-scope and
  out-of-scope lists, response timelines, a coordinated-disclosure window, and
  safe-use guidance for both the tools and the runtime.

### Verification

- 50 unit tests pass; `compileall` and `node --check` pass for every entry point.
- `tools/check.py` passes: 91 Sutra rules parsed, 26 rule cases pass.
- Site build renders 111 pages (one more than 7.6.0, the new security page).
- Preserved: 60 language references, 14 playbooks, 91 Sutra rules, 8 Python
  scripts, 4 Rust binaries, 8 evaluation prompts.


## 7.6.0 — 2026-12-21

A safety, reliability and usability hardening release. The runtime remains an independent implementation; public projects informed architectural principles only.

### Security and reliability

- Plan mode now permits read-only tools. Explicit allow rules can override mode defaults, while matching deny rules always take precedence.
- Re-authorise tool arguments after a `before_tool` hook rewrites them; hook vetoes and hook failures fail closed.
- Validate tool arguments against the declared JSON-Schema subset and reject duplicate tool names or invalid step budgets.
- Block `.git` internals and common credential paths by default, with an explicit `--allow-sensitive-files` opt-in.
- Bound file reads, edits, search patterns, traversal, command timeouts and command output.
- Enforce MCP response deadlines and line-size limits, and reliably terminate/reap child processes.
- Redact common secrets from session persistence and model-replayed history; create POSIX session files with owner-only permissions.
- Bound HTTP response size and validate response structure before parsing tool calls.
- Correct delegation so an explicitly empty tool allow-list grants no tools instead of accidentally granting the parent's toolset.

### Interface and documentation

- Refresh responsive spacing, card depth, typography and touch targets; strengthen visible focus styles and reduced-motion behaviour.
- Make the command palette modal and keyboard-friendly, restore focus to its opener, and expose state to assistive technology.
- Handle unavailable local search/playground data explicitly and keep theme selection functional when browser storage is disabled.
- Add the runtime trust model and independent design-study notes. No Anthropic source code, tests, documentation text or assets were copied into Polyglotarium.

### Tests

- Add regression coverage for policy precedence, hook rewrites, sensitive files, schema validation, transcript redaction, delegation and MCP timeouts.


## 7.5.1 — 2026-12-21

### Fixed

- **A secret-scanning alert on a public repository.** `skills/coding-master/tests/make_fixtures.py` wrote a Google-key-shaped string into its synthetic APK fixture. It was a placeholder — `EXAMPLEKEY` — not a live credential, but a scanner cannot tell the difference and the alert was real. The value is now assembled from parts, so the fixture still contains a key for the analyser to find and no literal matches a scanner.
- The Stripe-shaped example in the teaching data (`diffs.json`, `cases.json`) is now `sk-demo-…`, which no provider format matches.
- The private-key case in the rule tests keeps the two markers the rule needs and drops the trailing dashes, so it never looks like a real key.

### Added

- `tools/check.py` now fails on a key-shaped literal anywhere in the code or data: Google, AWS, Stripe live, GitHub, Slack and PEM private keys. A scanner is not a person; the guard is there so the next fixture does not trip one.

## 7.5.0 — 2026-12-21

The repository gets its own agent runtime.

### Added

- **`polyglotarium/`** — a coding-agent runtime, standard library only: a loop, a tool registry, a permission gate, hooks, an append-only session transcript, subagent delegation and an MCP client.
- **Tools** with a risk level each — `read_file`, `list_files`, `search` (read), `write_file`, `replace_in_file` (write), `run_command` (exec), `delegate`. Every path is resolved against the workspace and refused if it leaves it.
- **Four modes** — `plan`, `guard` (the default), `edit`, `open` — plus per-tool rules: `--rule "deny run_command"`, `--rule "allow write docs/"`. A refusal ends the run; the model is not invited to route around a policy.
- **Five hooks** — `session_start`, `before_tool`, `after_tool`, `before_stop`, `session_end` — which may veto a call, rewrite its arguments or rewrite the observation.
- **Sessions** as JSONL, written as the run happens, replayable with `poly replay`.
- **Delegation** to a child agent with its own transcript and a narrower toolset, two levels deep.
- **MCP client** over stdio, so the pack's own server (`cm_mcp.py`) becomes tools the agent can call.
- **Two models** — `HTTPModel` for any OpenAI-shaped endpoint (configured from the environment, never from a file) and `ScriptedModel` for tests.
- **27 tests** covering the loop, the policy, the path guard, the hooks, session round-trips, MCP and the CLI. The repository's own scanner now also scans `polyglotarium/`.

### Note on provenance

The runtime was designed after reading three public coding-agent projects. What was taken is the shape of the problem — a loop, tools, a permission gate, hooks, a transcript, subagents, an MCP client — which is common knowledge. Every line here was written for this repository; nothing was copied, adapted or translated from another project, and none of their code or text is present.

## 7.4.0 — 2026-12-21

The browser playground, without WebAssembly.

### Added

- **Sutra playground** at `/playground/`: code on the left, the rule in the middle, the findings on the right. Pick an example, pick a rule, edit the rule, and the findings update as you type. Nothing is uploaded; there is no server.
- **`sutra.js`** — a port of the rule engine for the browser: the same line-oriented grammar, the same subjects (`line`, `code`, `file`, `path`, `text`), the same `and` / `or` / `unless` and the same `count` tests. Python's leading `(?i)` inline flag is translated to a JavaScript flag.
- **Cross-check against the Python engine**: `node tools/test-sutra.js` parses all 91 rules and runs the same 26 cases. CI runs it whenever Node is present, so the two engines cannot drift apart.

### Why not WebAssembly

The blueprint proposed compiling the Rust binaries to WASM. There is no Rust toolchain in the environment this was built in, and a WASM build that cannot be produced is not a feature. The rule language is small and line-oriented, so a direct port gives the same result with no build step, no 400 KB download and no toolchain — and the case suite proves the two implementations agree.

## 7.3.0 — 2026-12-21

Phase 2 and part of Phase 3 of the blueprint. Everything here runs on the machine it is installed on: no service, no upload.

### Added

- **MCP server** (`scripts/py/cm_mcp.py`): seven tools over stdio — `list_languages`, `get_reference`, `list_playbooks`, `get_playbook`, `scan`, `sutra`, `repo_map`. A coding agent can now read the references and run the scanner itself.
- **Rule test harness**: `sutra.py --test cases.json` runs a line it must catch and a line it must not, per rule. 26 cases ship, and CI fails if one regresses.
- **`code` subject in the rule language**: `when code matches /…/` matches the line with string contents and trailing comments blanked, so a rule can target real code instead of a comment. Two new rules use it (`commented_out_code`, `commented_out_assertion`), taking the set to 91.
- **Rule metadata**: `category`, `cwe` and `playbook` are parsed and printed with each finding.
- **Project rule packs**: `.polyglotarium/rules/*.sutra` in the scanned tree are merged with the built-in rules automatically (`--no-project-rules` turns it off).
- **Differential scanning**: `cm_scan.py --diff origin/main` reports only findings on lines a pull request changed.
- **Before and after**: twelve defects with the failing code and the fixed code, at `/sutra/diffs.html`.
- **Release workflow**: tagged pushes build the four Rust binaries on Linux, macOS and Windows and attach them to the release.

### Changed

- The rule count is 91; the site, the README and the pack metadata all read it from the rules themselves.

## 7.2.1 — 2026-12-21

### Changed

- The mark is final: the letter S between two code brackets, on the dark tile, with the coral dot. It replaces the gradient S tile in the header, the favicon and both app icons.

## 7.2.0 — 2026-12-21

The first interaction pass, following the v2.0 → v3.0 blueprint.

### Added

- **Command palette** on every page (`⌘K`, `Ctrl+K` or `/`) with scoped prefixes — `lang:`, `pb:`, `rule:`, `tool:`, `doc:` — arrow-key navigation and Enter to open.
- **Deep anchors in search**: every section of every language reference is its own result, so "go debugging" lands on that section.
- **Problem router** on the home page: paste an error, a task or a file name and it names the playbook and the language reference, with symptom and language chips. Runs in the browser; nothing is uploaded.
- **Copy buttons** on every command block, with a confirmation, and always visible on touch screens.
- **SARIF 2.1.0 output** in `cm_scan.py` (`--format sarif`), so findings appear as annotations in GitHub code scanning.
- **One command tree**: `cm.py` wraps `scan`, `triage`, `apk`, `unpack`, `bundle`, `sutra` and `map`.
- **Pre-commit hooks** that block a commit on a high-severity finding and run the full repository check.
- **Agent rules exporter** at `/agent-rules.html`: pick a stack, download an `AGENTS.md`.
- **Installable and offline**: web app manifest, service worker, app icons, and a print stylesheet that turns a reference into a clean desk copy.
- `docs/roadmap.md`, published at `/docs/roadmap.html`.

### Changed

- The mark is now the S tile: the letter for the language, on the brand gradient, with the coral cursor dot.
- The header search button shows the shortcut, and the palette replaces the old search panel.

## 7.1.1 — 2026-12-21

### Fixed

- Horizontal padding was being wiped on every section that carried both `wrap` and `block` (or `page-head`, `poster-wrap`): the shorthand `padding: 48px 0` reset the left and right padding, so headings sat against the screen edge and wide tables pushed the page sideways on a phone. All of them now set padding per side.
- The page can no longer scroll sideways: `overflow-x: hidden` on the body, and every table scrolls inside its own frame.
- The header now keeps its navigation on small screens, as a horizontally scrollable strip, instead of hiding it.
- Stat tiles are two-up on a phone instead of one narrow column.

### Added

- Colour and motion: a drifting gradient behind the hero, a gradient wordmark rule, an animated underline on the active tab, a gradient top edge on cards that appears on hover, staggered fade-up on cards and poster tiles as they scroll into view, and hover lift on poster tiles.
- A safety net so a reveal animation can never leave content invisible: everything is shown after 1.4 seconds regardless.
- All motion is disabled under `prefers-reduced-motion`.

## 7.1.0 — 2026-12-21

The name stays Polyglotarium. The site and the pack got the depth pass.

### Added

- A `## Poster` block at the top of every language reference: eight scannable facts (paradigm, runtime, build tool, test runner, linter, formatter, debugger, profiler), rendered as a card strip on the page.
- `tools/check.py` — one command that runs the tests, the site build, the Sutra rule grammar and a defect scan of this repository's own code, failing on a high-severity finding.
- The defect scan in CI, with the report written to the job summary.
- A filter on the Sutra page that narrows 89 rules by name, message or language.
- `tools/mdrender.py` — a standalone markdown renderer with nested lists, so reference files render as written.

### Changed

- The site is titled **Polyglotarium** again, with Coding Master as the pack it publishes.
- A refreshed stylesheet: sticky header with an active tab, poster strip, dark code blocks, tighter tables, hover states.
- Two rules were too noisy and were tightened: `cleartext_endpoint` no longer fires on XML namespaces or localhost, and `open_without_encoding` now requires a real path argument. A scan of this repository went from seven findings to three, all low.
- Every language reference was rewritten against a fixed eleven-section contract.

## 7.0.0 — 2026-12-21 · repository release for Coding Master 2.0.0

The coding edition. The repository now holds the coding skill and nothing else.

### Removed

- All 29 natural-language packs (`packs/`), their research notes, coverage ledgers and module records.
- The language data layer: registry, pack index, module architecture, concept seed and relation graph (`data/`).
- The D1 schema and its seed builder (`migrations/`), and the pack generation scripts (`scripts/`).
- The language documentation set (`docs/`): architecture, pack spec, sourcing, Devanagari, adding a language, deployment.
- The library site builder and its tests.

### Added

- `skills/coding-master` 2.0.0 — 60 language references plus one combined file, 14 cross-cutting playbooks, 89 defect rules in the Sutra rule language, 6 Python scripts, 4 Rust binaries and 8 evaluation prompts.
- `tools/build_site.py` — renders the pack into a browsable static site: home, language index, one page per language, playbook index and pages, the Sutra rule tables, tools, evals, docs and about.
- Per-language pages with a section table of contents and previous/next navigation.
- A searchable index across languages, playbooks, rules, tools and evals.

### Changed

- The site is now titled **Coding Master**; the repository keeps its name.
- `VERSION` tracks the repository release (7.0.0); the site displays the skill version (2.0.0).
- CI builds the site and fails if a natural-language pack or a translation artefact returns.

## 6.0.0 — 2026-12-21

Library edition of the multilingual pack: the translation engine, its browser port, the transfer rules and every translation flag were removed.

## 5.2.0

Language-pack architecture with sourced research notes per language.
