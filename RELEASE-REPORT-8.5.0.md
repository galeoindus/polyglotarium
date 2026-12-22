# Polyglotarium 8.5.0 — Implementation and Verification Report

**Release date:** 22 December 2026  
**Project:** Polyglotarium static coding knowledge library  
**Build target:** Cloudflare Pages-compatible static output in `dist/`  
**PDF report:** [release-report-8.5.0.pdf](release-report-8.5.0.pdf)

## 1. Release summary

This release improves the existing Polyglotarium project rather than replacing its content or changing its static-site architecture. The source corpus remains the authority for the website. The browser-side Doom assistant continues to use the generated local search index and does not call a hosted AI model or external AI API.

## 2. Changes implemented

### Doom local assistant

- Added a small, explicit Hindi-to-English technical query dictionary for common terms such as language, code, error, compiler, install, function, memory, security, test, library, framework, package, Python, Rust and JavaScript.
- Kept the browser search corpus local at `dist/data/library.json`; no remote model endpoint was added to Doom.
- Added extractive answer assembly. Doom selects complete sentences from the best matching local passages and links each selected sentence to its source page.
- Preserved a clear fallback when the retrieved material does not contain a sentence that directly answers the query.
- Updated interface copy to identify Doom as local retrieval with extractive wording, not generative AI.

### Language-pack navigation

- Added a generated inventory page covering all 60 language packs.
- The inventory lists actual section headings, section counts, source-text character counts, URL occurrence counts and direct links to each language page.
- Added links to the inventory from the language index and documentation index.
- Added dedicated testing/CI sections to eight packs where that topic was previously covered only indirectly or not called out as a section.
- Added a hardware-security section to Verilog/VHDL covering trust boundaries, debug/test interfaces, secret propagation, implementation limits and security verification.

### Interface and accessibility

- Added a responsive refinement layer for the agent and Doom workspaces, including narrow phone widths.
- Added visible keyboard focus treatment and reduced-motion behavior.
- Replaced floated citation markers in the source list with a normal vertical layout.
- Kept the visual direction restrained: botanical-green accent, neutral surfaces, no floating numeric decoration and no external AI branding.

### Release consistency and maintenance

- Synchronized `VERSION`, `package.json` and the README site-version label to `8.5.0`.
- Updated the changelog and redesign roadmap.
- Refreshed the scanner-triage ledger after reviewing the new scanner findings created by the changes.

## 3. Existing corpus inventory

The generated build reports:

- 60 language references.
- 14 engineering playbooks.
- 91 Sutra defect rules.
- 1,857 indexed local records in the generated Doom/search index.
- 111 generated HTML pages.

The language references are substantial source documents. A structural inventory reports an average of approximately 22 level-two sections and approximately 53,000 source characters per language pack (with current packs ranging from approximately 48,800 to 56,200 characters). The release also adds explicit testing/CI coverage to the packs that previously used only partial or implicit testing guidance. The expanded structural audit now confirms language-tour, testing/CI, performance and security coverage across all 60 packs, allowing documented language-specific heading equivalents. The new inventory page gives the exact per-pack counts and section maps.

## 4. Verification results

| Check | Result |
|---|---|
| Python unit-test suite | 71 tests passed |
| Language reference structural audit | 60 of 60 passed |
| Combined language bundle freshness | Passed |
| Scanner finding ledger | 354 findings accounted for; no new or stale IDs |
| Generated-site static QA | 111 HTML pages inspected; passed |
| Search-index validation | Schema, IDs, local destinations and section anchors passed |
| CSS smoke checks | Focus visibility, reduced motion, mobile navigation and theme contrast passed |
| JavaScript syntax check | `node --check tools/doom.js` passed |
| Doom runtime smoke test | Node VM tested Hindi Python, Rust and JavaScript queries; extractive answer rendered with language-source links in all three cases |
| Local HTTP smoke check | `/doom/` served successfully from the generated static build |

## 5. Important verification boundaries

A structural pass is not the same as a factual audit. The language audit checks required sections, manifest coverage and primary-source link presence. It does not prove that every version-sensitive statement, command, code example, package flag or security recommendation is current.

The repository's existing claim-level evidence record covers seven language references: Python, Rust, JavaScript/TypeScript, Java, C, C++ and C#/.NET. The remaining 53 references still need their own version-dated, official-source claim review. Do not treat the inventory's URL count as proof that every link is reachable or authoritative.

A full browser/device visual sign-off was not completed in this environment. Static accessibility QA passed, but it does not replace real-device checks, keyboard-only review, screen-reader testing or screenshots at the full viewport matrix. The attempted headless browser capture did not complete reliably.

The live URL `https://polyglotarium.pages.dev/` could not be fetched by the available inspection environment. This release therefore validates the supplied source archive and its generated build; it does not claim that the currently deployed website has already changed.

## 6. Deployment

The release output is the repository's `dist/` directory. For Cloudflare Pages, use the repository's normal authorized deployment workflow with the project build command `python3 tools/build_site.py` and output directory `dist` (or upload the generated static output using the hosting workflow already configured for the project).

No live deployment was performed. Publishing requires access to the Cloudflare Pages project or the user's deployment action.

## 7. Architecture note: what Doom can and cannot do

Doom can retrieve, rank, extract and cite material already present in the local Polyglotarium corpus. It can improve discovery of English-authored pages from common Hindi technical terms. It cannot truthfully claim open-ended generative reasoning, current web knowledge or answers unsupported by the local corpus. A fully generative offline assistant would require bundled model weights and a compatible inference runtime, which is a separate engineering and hosting decision.
