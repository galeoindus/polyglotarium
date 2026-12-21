# Contributing

The pack is data, not code: a change is almost always a markdown file. Three
rules matter more than any style preference — be accurate, say where a fact came
from, and never invent a flag or a command.

## Before you open a pull request

```bash
python3 tools/check.py
```

That runs the tests, builds the site, parses the rule grammar and scans this
repository's own code with the rules it ships. A high-severity finding fails the
build.

## Editing a language reference

Every file in `skills/coding-master/references/languages/` carries these eleven
sections, in this order, and may add more of its own after them:

1. `## Poster` — a `| Fact | Value |` table with at least ten rows: paradigm and type
   system, runtime or VM, package and build tool, test runner, linter, formatter,
   debugger, profiler. Values are concrete, never prose.
2. `## Snapshot` — three to six sentences: type system, memory model,
   concurrency, how it is built and run, what it is used for today.
3. `## Project structure` — the canonical layout, plus where beginners put
   things in the wrong place.
4. `## Toolchain` — create, install, build, run, test, lint, format, type-check,
   package, debug. Only commands that work.
5. `## Idioms that matter` — eight to twelve rules, each with its reason.
6. `## Top defects` — `| Defect | How it shows up | Fix |`, twelve to eighteen
   rows, ordered by how often they bite.
7. `## Debugging` — how to attach a debugger, what the trace means, and the
   three tells that identify the usual culprit.
8. `## Error decoder` — `| Message | What it means | What to do |`, eight to
   fourteen messages people actually hit.
9. `## Performance` — where the cost is, what to measure, the wins in order, and
   one optimisation that is a waste of time.
10. `## Security` — the defects in that language that cause real breaches.
11. `## Review checklist` — eight to twelve checks a reviewer can run on a diff
    in two minutes.

Keep the file self-contained: no links to other files in the pack, no HTML, no
emoji, no marketing voice. A file that is shorter than two hundred lines is
usually missing a section.

After editing, regenerate the combined file:

```bash
python3 skills/coding-master/scripts/py/cm_bundle.py
```

## Adding a language

Create `references/languages/<slug>.md` with the sections above, add the slug to
the `languages` array in `skills/coding-master/manifest.json`, and rebuild. The
site picks it up with no other change.

## Adding a defect rule

Rules live in `skills/coding-master/language/sutra/rules/`. A rule needs a
severity, a message, a condition, and a **fix** — a rule without a fix is noise
and will be rejected.

```sutra
rule hardcoded_credential {
  severity high
  message "A credential appears to be hardcoded."
  fix "Move it to an environment variable or a secret manager, and rotate whatever was committed."
  when line matches /(?i)(api[_-]?key|secret|password)\s*[:=]\s*["'][^"']{8,}["']/
  unless line matches /(getenv|process\.env|os\.environ)/
}
```

Check the grammar and try it before opening the pull request:

```bash
python3 skills/coding-master/scripts/py/sutra.py skills/coding-master/language/sutra/rules/*.sutra --check
python3 skills/coding-master/scripts/py/sutra.py skills/coding-master/language/sutra/rules/*.sutra --root <a directory you know the answer for>
```

A rule that fires on harmless code is worse than a missing rule: it teaches
people to ignore the scanner.

## Sourcing

Paraphrase; do not copy documentation text. Cite the tool's own documentation
when a fact is subtle. If you cannot confirm a command, leave it out and say so
in the pull request rather than guessing — a wrong command costs a reader more
than a missing one.
