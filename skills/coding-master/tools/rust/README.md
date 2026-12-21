# Helper tools

Deterministic helpers for the coding-master skill. They exist so that the same job — census a repo, triage an error, extract an archive safely, map dependencies — is done the same way every time, instead of being improvised per session.

## Two implementations, on purpose

| Tool | Rust (fast, std-only) | Python (no toolchain needed) |
|---|---|---|
| repo census + smell scan | `src/bin/cm_scan.rs` | `../../scripts/py/cm_scan.py` |
| error triage | `src/bin/cm_triage.rs` | `../../scripts/py/cm_triage.py` |
| safe archive extraction | — (see note) | `../../scripts/py/cm_unpack.py` |
| dependency graph (DOT) | `src/bin/cm_map.rs` | — |
| Sutra rule-file grammar check | `src/bin/sutra_check.rs` | `sutra.py --check` (full engine) |
| APK deep analysis | — | `scripts/py/cm_apk.py` |

**Note on APK analysis.** An APK is a ZIP, so reading it needs inflate, which needs a crate
(`flate2`/`zip`). Rather than add the first dependency to a deliberately dependency-free toolset,
APK analysis lives in Python, where `zipfile` and `struct` are in the standard library. The parsers
themselves — binary AndroidManifest.xml and DEX — are hand-written in both cases, and the Python
ones are tested against a synthetic APK built by `tests/make_fixtures.py`.

**Note on unpacking in Rust.** Zip and gzip decompression need crates (`flate2`, `zip`), and this toolset deliberately has zero dependencies so it builds offline on a machine that has nothing but a Rust toolchain. Archive extraction therefore lives in the Python version, which uses only the standard library (`zipfile`, `tarfile`, `gzip`) and enforces the safety limits itself. That is a considered trade-off, not an omission.

The Python tools need nothing installed — any Python 3.9+ works.

## Build

```bash
cd tools/rust
cargo build --release
# binaries land in target/release/
```

No network, no crates, no build script. `cm-scan` looks for the rule file at `../../rules/defects.tsv` relative to the binary, falling back to `./rules/defects.tsv`; pass `--rules` to be explicit.

## Use

```bash
# census a repo you were just handed
python3 scripts/py/cm_scan.py ./incoming --top 20

# machine-readable, for further processing
python3 scripts/py/cm_scan.py ./incoming --format json > census.json

# only the things worth looking at first
python3 scripts/py/cm_scan.py ./incoming --severity high

# what does this error mean and what do I run next
some-command 2>&1 | python3 scripts/py/cm_triage.py -

# a stranger's archive: list, then extract with limits
python3 scripts/py/cm_unpack.py drop.zip --list
python3 scripts/py/cm_unpack.py drop.zip --dest ./incoming --max-bytes 500000000

# dependency graph
./tools/rust/target/release/cm-map ./src --out graph.dot
dot -Tsvg graph.dot -o graph.svg
```

## The rule file

`rules/defects.tsv` holds the smell patterns: one rule per line, four TAB-separated fields.

```
lang <TAB> severity <TAB> literal pattern <TAB> hint
```

`lang` is `*` for every language or a name from the scan's language list. Patterns are **literal substrings**, not regex: that keeps the same file usable from both implementations with no escaping differences, and keeps false positives cheap to judge. Lines starting with `#` are comments.

Add a rule when you find a defect class worth catching mechanically. Keep the hint actionable ("verify an explicit encoding" beats "bad practice"). A hit is a question, never a verdict — read `../../references/core/defect-taxonomy.md` before acting on one.

## What these tools do not do

They do not judge code, decide a fix, or replace reading the message. `cm_triage` narrows a category; the diagnosis still comes from `references/core/debugging-playbook.md`. `cm_scan` finds candidates; deciding which are real is the review in `references/core/ai-era-code-review.md`.
