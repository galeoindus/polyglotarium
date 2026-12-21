# Security review record

This page records what has actually been checked in this repository, how, and
what remains unchecked. It is a working record, not a certificate. Nothing here
claims that the code is free of vulnerabilities.

## Scope

| Area | Reviewed |
| --- | --- |
| Agent runtime (`polyglotarium/`) | Yes — every module read line by line |
| Bundled scripts (`skills/coding-master/scripts/py/`) | Yes — for input handling, path use and process spawning |
| Rust binaries (`skills/coding-master/tools/rust/`) | Read for panic and I/O handling; not fuzzed |
| Site builder and front-end (`tools/`, `dist/assets/`) | Yes — for generated-content escaping and DOM handling |
| Language references and playbooks | Sampled, not read line by line (60 files) |
| Dependency supply chain | Not audited — the project uses the Python and Node standard libraries only |
| Deployed hosting configuration | Not audited from this repository |

## Method

1. Read the runtime modules and note every place untrusted input crosses a
   boundary: tool arguments, file contents, command output, MCP responses,
   hook rewrites, session replay.
2. Run the project's own scanner over the source tree and triage what it reports.
3. Run the unit tests and the build with warnings promoted to errors.
4. Record the limits of each of the above in [the trust model](https://github.com/galeoindus/polyglotarium/blob/main/docs/trust-model.md).

## Scan results

Measured on the 7.8.0 tree with the bundled scanner
(`skills/coding-master/scripts/py/cm_scan.py <dir> --format json`). The scanner
matches heuristic patterns; a finding is a prompt to look, not a defect.

| Directory | Findings | high | medium | low |
| --- | --- | --- | --- | --- |
| `polyglotarium/` | 28 | 1 | 8 | 19 |
| `tools/` | 194 | 5 | 174 | 15 |
| `tests/` | 4 | 0 | 3 | 1 |
| `skills/` | 278 | 24 | 77 | 177 |

A whole-tree scan that includes the generated `dist/` output reports more,
because minified and inlined JavaScript in built pages matches the same
patterns. Generated files are not hand-maintained and are excluded from
triage.

### Triaged high-severity findings

Every `high` finding in the table above was opened and read. All of them are
pattern collisions rather than defects. Representative examples:

- `models.py:75` — `self.api_key = api_key or os.environ.get("POLY_API_KEY", "")`
  matches a "hardcoded credential" pattern. It reads the value from the
  environment; no key is stored in the file.
- `site.js` and `sutra.js` — comparisons such as `current === null` match a
  loose-equality rule. They are strict comparisons.
- `sutra.py:12` and `sutra.py:477` — the matched text is inside a rule's
  message string and a comment explaining the rule. The rule documents a
  defect; it does not contain one.
- `sutra_check.rs` — `self.expect(Kind::Ident, "a rule name")` matches a
  `.expect(` panic pattern. Here `expect` is the parser's own method that
  consumes an expected token; it is not `Result::expect`.
- `SKILL.md`, `defect-taxonomy.md`, `elm.md` — the word `TODO` inside prose
  that tells the reader to look for TODOs.

Medium and low findings were spot-checked rather than all opened. Most come
from the same causes: documentation quoting a defect, embedded JavaScript
inside Markdown, and deliberately broad patterns.

## What the automated checks cover

- Unit tests: 50, covering permission precedence, hook rewrites, sensitive
  path handling, argument schema validation, transcript redaction, delegation
  allow-lists, MCP deadlines and bounded I/O.
- `tools/check.py`: inventory, build, Sutra grammar, rule cases and a defect
  scan of the tree.
- `compileall` and `node --check` for every script and binary entry point.
- The site build, which renders every page from the pack; a malformed file
  renders an empty state rather than failing.

## Not done

- No fuzzing of the archive, APK or MCP parsers.
- No third-party dependency audit (there are no third-party runtime
  dependencies, but the build and CI actions are not audited here).
- No external penetration test or bug-bounty programme.
- No formal verification, and no claim that the test suite proves correctness.
- No line-by-line editorial security review of all 60 language references.
- No review of the deployed Cloudflare configuration from this repository.

## Known limitations

These are properties of the design, not bugs waiting to be found:

- `run_command` and MCP servers run as child processes with the current
  user's permissions. They are not an OS sandbox.
- Secret redaction is heuristic. It can miss an unfamiliar token format and it
  can redact a harmless string.
- Path checks and later file operations are separate steps; a concurrent
  change on disk can still win a race (TOCTOU).
- The site is static, but the playground and rule engine run in the browser
  and execute the patterns they are given.

## Re-running the checks

```bash
python3 -W error::ResourceWarning -m unittest discover -s tests -v
python3 -m compileall -q polyglotarium tests tools
node --check tools/site.js && node --check tools/playground.js && node --check tools/sutra.js
python3 tools/check.py
python3 skills/coding-master/scripts/py/cm_scan.py polyglotarium --format json
```

A finding you think is real belongs in a private report — see
[SECURITY.md](https://github.com/galeoindus/polyglotarium/blob/main/SECURITY.md) — not in a public issue.
