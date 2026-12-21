# Coding Master — an all-in-one coding skill

One skill for every coding turn: write it, read it, break it, fix it, review it, port it, and open a stranger's archive before touching a line of it.

44 language references, 13 cross-cutting playbooks, 127 machine-checkable defect rules, and four helper tools (three in std-only Rust, one in stdlib Python).

## What is in here

```
coding-master/
├── SKILL.md                       the entry point: routing, the loop, the 12-question sweep
├── README.md                      this file
├── manifest.json                  machine-readable inventory (files, languages, checksums)
├── references/
│   ├── core/                      13 cross-language playbooks
│   └── languages/                 44 language references + 00-language-index.md
├── scripts/py/                    cm_scan.py · cm_triage.py · cm_unpack.py (stdlib only)
├── tools/rust/                    cm-scan · cm-triage · cm-map (std only) + rules/defects.tsv
└── evals/evals.json               test prompts used to check the skill works
```

### The 13 cross-cutting playbooks
`debugging-playbook` · `defect-taxonomy` (40 defect classes) · `static-analysis-and-linting` · `testing-strategy` · `performance-profiling` · `concurrency-and-memory` · `security-and-secrets` · `ai-era-code-review` · `zip-and-repo-forensics` · `cloning-and-studying-codebase` · `porting-between-languages` · `build-systems-and-toolchains` · `error-message-decoder`

### The 44 languages
Python, Rust, JavaScript/TypeScript, Java, C, C++, C#/.NET, Go, SQL, Kotlin, Swift, Ruby, PHP, Scala, Bash/Shell, PowerShell, R, MATLAB/Octave, Dart/Flutter, Elixir, Erlang, Haskell, Lua, Perl, Objective-C, Assembly (x86-64), Julia, Zig, Nim, Crystal, F#, Clojure, Groovy/Gradle, Solidity, HTML/CSS, VB.NET, Fortran, COBOL, OCaml, Lisp/Scheme/Racket, Elm, Tcl/AWK/sed, Verilog/VHDL, CUDA/OpenCL.

Every language file has the same six sections, so you can jump straight to what you need: **snapshot · layout and commands · idioms that matter · top defects · debugging · review checklist**.

## How to use it

**As an agent skill.** Put the `coding-master/` folder in the skills directory your agent reads, or upload the folder as a skill. The frontmatter `description` is the trigger — it fires on coding turns, including a pasted compiler error or an unfamiliar ZIP.

**By hand, as documentation.** The reference files stand alone. If you are debugging a Python `AttributeError` at 2 a.m., read `references/languages/python.md` and `references/core/error-message-decoder.md`.

**The tools, standalone.**

```bash
python3 scripts/py/cm_scan.py ./some-repo --top 20
python3 scripts/py/cm_unpack.py drop.zip --dest ./incoming
some-command 2>&1 | python3 scripts/py/cm_triage.py -
cd tools/rust && cargo build --release   # then: target/release/cm-map ./src
```

## Design rules this skill follows

1. **Route before typing.** Every turn starts by naming the kind of turn, the language, and the playbooks that apply. An unrecorded route is how a quick question gets an invented answer.
2. **Reproduce before fixing.** No fix without the exact failing case. No "fixed" without a check that would have failed before.
3. **Explain the why.** The files give reasons, not rules shouted in capitals, because a reason transfers to the next bug and a rule does not.
4. **Literal patterns, not regex.** The rule file is plain substrings so the same file works from Rust and Python with no escaping differences and false positives are cheap to judge.
5. **Honest limits.** Every file says what its method cannot see. The report format ends with "Not checked", and that section is not optional.

## Verification status of this build

Be clear about what was and was not run when this package was assembled:

- **Python tools:** executed against a fixture project (census, smell scan, JSON output), a Python traceback (triage), a normal zip and a zip containing a `../../escaped.txt` traversal entry (refused with exit code 1). Working.
- **Rust tools:** written in std-only Rust and **not compiled** — the build machine had no Rust toolchain and no network path to install one. They are deliberately dependency-free and conservative, but treat the first `cargo build --release` as the real test. If a binary fails to build, the Python twin does the same job.
- **Language references:** written from the languages' documented semantics and common failure modes. Version-specific flags are named only where they are stable; where a version matters, the file tells you to check the installed tool rather than trusting a number in the text.

## Licence

Internal use. No warranty. Read a tool's source before running it on anything you care about — including these.
