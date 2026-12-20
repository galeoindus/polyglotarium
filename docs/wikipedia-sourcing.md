# Wikipedia sourcing and language-pack research policy

## Purpose

Wikipedia articles in multiple languages are used to discover terminology, language-specific grammatical categories, historical descriptions, writing systems, dialect names and further bibliography. They are reference material for improving Polyglotarium's own language packs; they are not a translation engine and must not be treated as the sole authority for a language.

## What the v5 seed contains

For each of the 29 languages, `packs/<code>/sources/wikipedia-grammar.json` stores a concise paraphrase of the retrieved source, source URLs, retrieval date, language code and source-quality notes. `data/wikipedia-grammar-notes.json` gives the consolidated view. `data/language-registry.json` exposes the reviewed high-level notes to the interface.

## Source caveats recorded during the 2026-12-20 inspection

- Hindi and Urdu English-language grammar titles redirect to a shared Hindustani grammar page; Hindi has a native-language Hindi grammar article, while Urdu-specific orthography/register requires separate treatment.
- Gujarati and Malayalam native Wikipedia grammar titles returned pages without article text during this capture.
- Hausa's English Wikipedia grammar title had no article text; a grammar source cannot be inferred from the language page alone.
- Bhojpuri had a language overview but no dedicated grammar page at the queried title.
- Indonesian grammar redirected to Malay grammar; shared data must not silently stand in for Indonesian-specific review.
- Bengali and Tamil pages showed source-quality/verification warnings; French, German and Portuguese pages also showed citation/maintenance notices in the retrieved material.
- Some articles cover one standard variety only. Dialects, scripts and regional standards need individual coverage.

These observations describe the retrieved pages at capture time and can change as Wikipedia is edited.

## Workflow for using article material

1. Fetch the article in the language most likely to provide reliable coverage; inspect other-language versions when they add useful detail.
2. Record the canonical URL, title, Wikipedia language, retrieval date and any visible maintenance notices.
3. Paraphrase factual leads; do not paste article prose wholesale into the pack.
4. Separate descriptive grammar from prescriptive school grammar and identify the variety/register being described.
5. Verify proposed rules against reputable grammars, academic sources, corpora and native-speaker review.
6. Add minimal constructed examples and contrastive test cases, each with provenance and review state.
7. Mark incomplete or disputed details as `research_seeded`, `needs_review` or `not_curated`; never mark a whole pack complete because an article exists.

## Licensing and attribution

Wikipedia text is generally available under Creative Commons Attribution-ShareAlike 4.0 International and, in many cases, the GNU Free Documentation License; check the footer of each source page for the applicable terms. When adapting article text beyond short factual notes, preserve attribution, identify the source and license, indicate changes, and comply with ShareAlike requirements. This repository intentionally keeps paraphrased summaries and URL provenance rather than redistributing whole Wikipedia articles. Wikipedia logos, images and other media may have different licenses and are not imported by this workflow.

## Runtime guarantee

The public static website does not fetch Wikipedia or call an external translation API at runtime. Research snapshots are bundled at build time. The only enabled translator remains the bounded local English ⇄ Hindi rule-based engine until other language modules have been independently completed and tested.
