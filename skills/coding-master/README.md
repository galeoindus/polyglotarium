# Coding Master 2.0 — an all-in-one coding skill

One skill for every coding turn: write it, read it, break it, fix it, review it, port it, open a stranger's archive — or a stranger's **APK** — and tell the author exactly what is wrong and what to change.

**66 language references · 14 cross-cutting playbooks · one combined 208 KB languages file · 91 defect rules in a purpose-built rule language · deep APK analysis · 4 Rust binaries.**

## What changed in 2.0

| 1.0 | 2.0 |
|---|---|
| 44 languages | **66**, plus `ALL-LANGUAGES.md` — every language in one file |
| defect rules as a TSV of substrings | **Sutra**, a small declarative language for defects: conditions, negation, thresholds, and a `fix` for every finding |
| repo census + triage | same, plus **deep APK analysis** (manifest, dex, resources, signing, secrets) |
| 3 Rust binaries | 4, plus a grammar checker for the new rule language |
| findings were hints | findings now carry **what is wrong, where, and the exact fix** — so the reader can fix it themselves |

## What is in here

```
coding-master/
├── SKILL.md                     entry point: routing, the fix loop, the 12-question sweep
├── README.md                    this file
├── manifest.json                inventory with checksums
├── references/
│   ├── core/                    14 cross-language playbooks (incl. apk-analysis)
│   └── languages/               66 language files + index + ALL-LANGUAGES.md
├── language/sutra/              the defect-rule language: SPEC.md, README.md, rules/*.sutra
├── scripts/py/                  cm_apk · sutra · cm_scan · cm_triage · cm_unpack · cm_bundle
├── tools/rust/                  cm-scan · cm-triage · cm-map · sutra-check (std only) + rules
├── tests/                       make_fixtures.py (synthetic APK) and its fixtures
└── evals/evals.json             test prompts
```

### The 14 cross-cutting playbooks
`debugging-playbook` · `defect-taxonomy` (40 defect classes) · `static-analysis-and-linting` · `testing-strategy` · `performance-profiling` · `concurrency-and-memory` · `security-and-secrets` · `ai-era-code-review` · `zip-and-repo-forensics` · `cloning-and-studying-codebase` · `porting-between-languages` · `build-systems-and-toolchains` · `error-message-decoder` · **`apk-analysis`**

### The 66 languages
Python, Rust, JavaScript/TypeScript, Java, C, C++, C#/.NET, Go, SQL, Kotlin, Swift, Ruby, PHP, Scala, Bash/Shell, PowerShell, R, MATLAB/Octave, Dart/Flutter, Elixir, Erlang, Haskell, Lua, Perl, Objective-C, Assembly (x86-64), Julia, Zig, Nim, Crystal, F#, Clojure, Groovy/Gradle, Solidity, HTML/CSS, VB.NET, Fortran, COBOL, OCaml, Lisp/Scheme/Racket, Elm, Tcl/AWK/sed, Verilog/VHDL, CUDA/OpenCL, **Ada, Pascal/Delphi, Prolog, ABAP, SAS, D, Vala, Gleam, Mojo, Odin, Smalltalk, Forth, Haxe, CoffeeScript, ActionScript, Ballerina, **GDScript, WebAssembly/WAT, HCL/Terraform, Nix, V, APL/J.****

Every file has the same twelve sections: **poster · snapshot · project structure · toolchain · idioms that matter · top defects · debugging · error decoder · performance · security · review checklist · primary sources and version checks**.

## Using it

```bash
# deep APK analysis — manifest, components, dex, signing, secrets, findings with fixes
python3 scripts/py/cm_apk.py app.apk

# defect report a person can act on: what is wrong, where, and the fix
python3 scripts/py/sutra.py language/sutra/rules/*.sutra --root ./src

# census a repo you were just handed
python3 scripts/py/cm_scan.py ./incoming --top 20

# what does this error mean, and what do I run next
some-command 2>&1 | python3 scripts/py/cm_triage.py -

# a stranger's archive, safely
python3 scripts/py/cm_unpack.py drop.zip --dest ./incoming

# rebuild the combined language file after editing any language reference
python3 scripts/py/cm_bundle.py

# the Rust side
cd tools/rust && cargo build --release
```

As a skill: unzip and put the `coding-master/` folder where your agent reads skills, or upload the
folder as a skill. The frontmatter `description` is the trigger.

## The new language: Sutra

A rule is a condition and a consequence:

```sutra
rule http_without_timeout {
  severity high
  message "An outbound HTTP call with no timeout can block a worker forever."
  fix     "Pass an explicit timeout: requests.get(url, timeout=(3.05, 30))."
  when  line matches /requests\.(get|post|put|patch|delete)\s*\(/
  and   line not matches /timeout\s*=/
}
```

Subjects `line`, `file`, `path`, `text`; tests `contains`, `matches`, `starts with`, `ends with`, `not`;
combine with `and`/`or`/`not`/parentheses; `count matches /re/ > N` for structural rules; `unless` for
exclusions. No loops, no variables, no code execution — a rule file from an untrusted repository is safe
to load. Full grammar in `language/sutra/SPEC.md`; 91 working rules in `language/sutra/rules/`.

## Verification status of this build

What was actually run while assembling this package:

- **`cm_apk.py`** — run against a synthetic APK built by `tests/make_fixtures.py`, which contains a
  hand-encoded binary `AndroidManifest.xml` and a hand-encoded minimal `classes.dex`. It correctly
  read the package name, version, SDK levels, both permissions, all three components and their
  `exported` flags, the intent filter, the dex class/method tables (including the native method),
  the two ABIs, the packer library, the v1-only signing, and four distinct secret patterns.
  Writing an encoder was the only way to test a parser for a format with no sample available here.
- **`sutra.py`** — 91 rules parse; run against a fixture project it found the mutable default
  argument, the `eval`, the swallowed exception, the unencoded `open()` and the Rust `unwrap()`;
  `--fail-on high` returns exit 1; a clean tree returns 0; JSON output verified.
- **`cm_scan.py`, `cm_triage.py`, `cm_unpack.py`** — as in 1.0: census and smell scan, traceback
  triage (found `src/app.py:12`), and a zip containing `../../escaped.txt` refused with exit 1.
- **`cm_bundle.py`** — generates `ALL-LANGUAGES.md` (208 KB, 31,855 words) and `--check` confirms it
  is in sync with the per-language files.
- **Rust binaries (`cm-scan`, `cm-triage`, `cm-map`, `sutra-check`)** — **not compiled**: there is no
  Rust toolchain in this sandbox and no network path to install one. They are dependency-free and
  written conservatively, but treat your first `cargo build --release` as the real test. Where a Rust
  binary fails to build, the Python twin does the same job (`sutra-check`'s twin is `sutra.py --check`).
- **Language references** — written from each language's documented semantics and common failure
  modes. Where a version matters, the file tells you to check the installed tool rather than trust a
  number in the text.

## Licence

Internal use. No warranty. Read a tool's source before running it on anything you care about —
including these.
