# Architecture

Polyglotarium is data, a builder and a static site. Nothing else runs.

```text
data/            registry, pack index, module architecture, concepts, relations
packs/<code>/    one folder per language: profile, manifest, coverage, modules, sources
docs/            documentation rendered into the site
skills/          reusable agent skills rendered into the site
tools/           build_library_site.py
dist/            generated output, served as-is
```

## The three layers

**1. The registry.** `data/language-registry.json` is the machine-readable index of every language: code, name, native name, script, family, direction, word order, status, a summary and grammar features. `data/language-packs.index.json` mirrors it for the site and tooling.

**2. The packs.** Each `packs/<code>/` folder is self-contained. `pack.json` describes the language and its file layout. `language-profile.json` holds the deeper identity, orthography and variety notes. `coverage.json` is the ledger: one row per module with a status. Each module folder holds an `index.json` with `purpose`, `records`, `review_required` and `provenance`.

**3. The site.** `tools/build_library_site.py` reads the registry, the architecture and every pack, then writes `dist/`. There is no database, no API and no client-side engine: pages are HTML files, and the only JavaScript is a theme toggle, a language filter and a search box over a generated index.

## Why static

A static site cannot fail at request time. If a pack is edited badly, the worst case is that one page shows an empty state — the rest of the library still serves. That property is the point: the data changes often, the delivery does not.

## The build contract

The builder tolerates:

- a missing `coverage.json`, `language-profile.json` or `sources/wikipedia-grammar.json`;
- a missing module `index.json`;
- records of any shape, rendered as key/value rows;
- a language present in the registry but absent from `packs/`, or the reverse.

None of these stop the build. Each becomes a visible gap on the page instead.
