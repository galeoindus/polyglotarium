# Sourcing

Every language pack is seeded from public reference material and says so on its own page.

## What is recorded

For each pack, `sources/wikipedia-grammar.json` carries:

- `retrieved` — the date the notes were taken;
- `source_status` — how good the underlying article is;
- `wikipedia_summary` — a **paraphrase**, never a copied passage;
- `grammar_features` — word order, gender, number, case, verbs, adpositions, pronouns;
- `sources` — the article URLs actually used;
- `native_article_audit` — a note when the article in the language itself is missing, redirected, empty or flagged.

## Rules

1. **Paraphrase, cite, link.** No article text is reproduced. The URL travels with the claim.
2. **A summary is not a rule.** Research-seeded records say `review_required: true` until a grammar reference and a reviewer confirm them.
3. **Missing is a finding.** When no dedicated grammar article exists, the pack records that fact and leaves the feature marked unverified rather than filling it from typology.
4. **No silent upgrades.** A record moves to `curated` only with a named reference in `provenance`.

## The gaps are visible

Coverage is uneven by design of the sources, not by accident: some languages have rich grammar articles, others only a stub. `coverage.json` and the per-language page show exactly where each pack stands.
