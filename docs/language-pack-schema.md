# Language pack authoring guide

A language pack is a versioned, reviewed data module that describes a language ecosystem and connects it to real tools. The starter JSON schema is at `schemas/language-pack.schema.json`; current sample packs are in `language-packs/packs/*.json (compiled by language-packs/build_catalog.py)` and `public/knowledge/language-pack-details.json`.

## Required coverage

Each pack should map the language to file extensions, package manifests, build system, compiler/runtime, formatter, linter, type checker, test framework, SAST scanner, dependency scanner, documentation and official specification. Add framework-specific packs separately (for example: React, Next.js, Django, FastAPI, Spring, ASP.NET, Rails, Laravel, Flutter, Kubernetes and Terraform providers).

## Rule record (recommended next schema)

```json
{
  "id": "PY.SEC.UNTRUSTED_PICKLE",
  "language": "python",
  "severity": "high",
  "confidence": "high",
  "title": "Untrusted pickle deserialization",
  "description": "Unpickling attacker-controlled data can execute code.",
  "pattern_engine": "semgrep",
  "pattern": "pickle.loads(...) ",
  "references": ["https://docs.python.org/3/library/pickle.html"],
  "remediation": "Use a data-only serialization format for untrusted input.",
  "tests": {"positive": ["..."], "negative": ["..."]}
}
```

## Quality rules

- Cite official docs or primary project documentation.
- Include the tool and tool version that verifies the rule.
- Explain the threat model; a pattern match is not automatically exploitable.
- Add positive and negative examples to measure false positives.
- Test Unicode, comments, multiline syntax, generated code, file paths with spaces and monorepos.
- Record unsupported syntax and language versions.
- Never claim complete language coverage from a short list of lint rules.
