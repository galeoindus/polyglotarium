# Adding a language

Adding a language is a data task, not a code task.

## 1. Create the pack folder

```bash
python3 scripts/create_language_pack.py <code> "<Name>" "<Native name>"   # if the helper fits your case
```

or copy `packs/_template/` to `packs/<code>/`.

## 2. Fill the manifest

In `packs/<code>/pack.json` set `code`, `name`, `native_name`, `script`, `iso_639_1`, `iso_639_3`, `direction` and the external links. Keep `status` honest — `scaffold` until records are reviewed.

## 3. Fill the profile and the ledger

`language-profile.json` takes identity, orthography and variety notes. `coverage.json` lists every module with a status; `modules_total` must match the number of rows.

## 4. Add the research notes

`packs/<code>/sources/wikipedia-grammar.json`: retrieval date, paraphrased summary, grammar features, source URLs and an audit note. Never paste article text.

## 5. Register the language

Add the language to `data/language-registry.json` (and `data/language-packs.index.json` if you keep it in sync), then rebuild:

```bash
python3 tools/build_library_site.py
```

## 6. Check it

```bash
python3 -m unittest discover -s tests
```

The test suite fails if a registered language has no pack, if a coverage ledger disagrees with the module architecture, or if any translation artefact comes back into the tree.
