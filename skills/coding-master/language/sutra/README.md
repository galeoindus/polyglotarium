# Sutra — the defect-rule language

A small declarative language for writing down **what a defect looks like**, so a checker can find it and tell the author what to change.

```sutra
severity high
language python

rule http_without_timeout {
  message "An outbound HTTP call with no timeout can block a worker forever."
  fix     "Pass an explicit timeout: requests.get(url, timeout=(3.05, 30))."
  when  line matches /requests\.(get|post|put|patch|delete)\s*\(/
  and   line not matches /timeout\s*=/
}
```

That rule finds every such call, names the file and line, explains the defect and gives the fix. That is the whole point of the language: a finding is not a warning, it is an instruction.

## Files here

| File | What it is |
|---|---|
| `SPEC.md` | the language specification — grammar, semantics, output format |
| `rules/00-universal.sutra` | rules that apply to every language |
| `rules/10-python.sutra` … `rules/70-sql-shell-android.sutra` | per-language rule libraries |
| `../../scripts/py/sutra.py` | the reference implementation (runs the rules) |
| `../../tools/rust/src/bin/sutra_check.rs` | grammar checker (validates rule files, does not run them) |

## Run it

```bash
# does my rule file parse?
python3 scripts/py/sutra.py language/sutra/rules/*.sutra --check

# what do these rules find in a tree?
python3 scripts/py/sutra.py language/sutra/rules/*.sutra --root ./src

# machine-readable, for a CI job or a dashboard
python3 scripts/py/sutra.py language/sutra/rules/*.sutra --root ./src --json

# fail the build on anything high
python3 scripts/py/sutra.py language/sutra/rules/*.sutra --root ./src --fail-on high
```

The report groups by file, puts the worst files first, shows the offending line, and ends each finding with **What** and **Fix**. A person reading it knows exactly what to change without opening the rule file.

## Why a language and not a YAML file

A config file can say "this line contains `except:`". It cannot say "this line calls `requests.get` **and** does not pass `timeout`", or "this file has more than 1,500 lines", or "apply this to Python and Ruby but not to C". Those compound conditions are where the real defects are, and expressing them needs boolean operators, negation and a numeric threshold — which is a language, even a small one.

Sutra has no loops, no variables, no functions and no code execution. A rule file can only look at text and report. That is a security property: a rule file from an untrusted repository is safe to load, which is not true of a config that evaluates code.

## Tuning a rule (this matters)

A rule that fires 90 times on your own codebase is not finding 90 defects; it is finding one badly written rule. The universal `debug_output_left` rule originally flagged every `print(` in this repository's own command-line tools, where printing *is* the output. It now requires indentation, which distinguishes a debug statement inside a function from a CLI writing its result. That is the normal life of a rule: write it, run it on real code, narrow it, write the reason in a comment.

## Limits

- Static text matching only. A rule cannot see types, data flow or runtime behaviour.
- Every finding is a question. Read the code before changing it — the rule cannot know intent.
- The Rust binary checks syntax; running rules needs the Python implementation.
