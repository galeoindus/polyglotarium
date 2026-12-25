# Language packs v2

`language-packs/packs/*.json` is the single source of truth: one file per language.
Each pack validates against `schemas/language-pack.schema.json` (v2).

Compile the catalog after editing a pack:

```bash
python3 language-packs/build_catalog.py
```

It writes the two browser artifacts:

- `public/knowledge/language-pack-details.json` - full packs (modules, pitfalls, tooling)
- `public/knowledge/language-packs-index.json` - small index for listings

CI runs the same command and `git diff --exit-code public/knowledge/...`, so a pack
edit that was not compiled fails the build. `runner/test_catalog.py` also checks the
compiled files are in sync.

## Detail levels

- `deep` - 4+ modules with best practices and a vulnerable/secure code example, plus
  security pitfalls with CWE IDs. Currently: python, rust, javascript, typescript, go,
  cpp, java, sql, bash.
- `catalog` - profile-level entry: overview, tooling, defect families and study topics.
  The remaining 51 languages are catalog level.

## Field map (v2)

| Field | Meaning |
| --- | --- |
| `id`, `name`, `version`, `family`, `extensions` | identity and file extensions |
| `iconSvgId` | key into `public/js/icons.js` (`PACK_ICONS`) |
| `paradigms` | programming paradigms |
| `overview` | summary, executionModel, memoryManagement, primaryUseCases |
| `modules[]` | topicId, title, difficulty, explanation, bestPractices, codeExample |
| `securityPitfalls[]` | ruleId, cwe, severity, title, vulnerablePattern, secureFix |
| `tooling` | linters, securityScanners, packageManagers |
| `detailLevel`, `coverage` | depth marker and coverage claim |

## Brand lock

`public/assets/owl-logo.png` and `public/assets/favicon.png` are immutable.
`brand/brand-lock.json` stores their SHA-256; `runner/test_catalog.py::test_brand_assets_are_locked`
fails CI if either file is removed or changed.
