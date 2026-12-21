# Roadmap

What is built, what is next, and what is deliberately not here yet. This page tracks the v2.0 → v3.0 blueprint: an interactive workspace on top of the static library.

## Shipped in 7.2.0 — the first interaction pass

| Feature | What it does | Where |
| --- | --- | --- |
| Command palette | `⌘K` / `Ctrl+K` / `/` opens one box over the whole site. Scoped prefixes: `lang:rust`, `pb:security`, `rule:credential`, `tool:scan`, `doc:install`. Arrow keys move, Enter opens. | every page |
| Deep anchors | Every section of every language reference is its own entry: typing `go debugging` jumps straight to that section. | every page |
| Copy buttons | Every command block gets a copy button with a confirmation, on hover and always on touch. | reference and playbook pages |
| Problem router | Paste an error, a task or a file name on the home page. It names the playbook to open and the language to read — client-side, no server, nothing uploaded. Two chip rows for symptom and language. | home |
| SARIF output | `cm_scan.py --format sarif` emits SARIF 2.1.0, so findings appear as annotations in GitHub code scanning. | `skills/coding-master/scripts/py/cm_scan.py` |
| One command tree | `cm scan · triage · apk · unpack · bundle · sutra · map` wraps the individual scripts. | `scripts/py/cm.py` |
| Pre-commit hooks | `.pre-commit-hooks.yaml` blocks a commit on a high-severity finding, and runs the full repository check. | repository root |
| Agent rules export | Pick a stack, download an `AGENTS.md` / `CLAUDE.md` built in the browser. | `/agent-rules.html` |
| Installable, offline | Web app manifest, service worker, app icons, and a print stylesheet for a two-page desk reference. | every page |

## Next — Phase 2

- **Browser playground for Sutra.** Compile `cm-scan` and `sutra-check` to WebAssembly and run them in a Web Worker, three panes: source, rule, findings. The Rust crates have no external dependencies, which is what makes this realistic; the work is the `wasm-bindgen` bridge and the editor.
- **Bad-versus-fixed diff cards.** The rules already carry a fix. Rendering a red/green pair per rule needs a sample for each of the 89 rules, which is writing, not code.
- **Differential scanning.** `--diff origin/main` on `cm_scan` and `cm_triage`, so a pull request is judged on changed lines only.

## Later — Phase 3

- **Sutra v2 grammar.** `in_code` / `in_string` filters, block and scope operators, machine-applied `fix:` templates with capture groups, `cwe` and `playbook` metadata per rule. This changes the rule language, so it needs a migration path for the 89 existing rules.
- **Rule test harness.** Inline `@pass` / `@fail` cases per rule file, run by a `sutra-test` subcommand.
- **Project rule packs.** `.polyglotarium/rules/` merged automatically with the built-in set.
- **MCP server.** Expose `cm-map`, `cm-scan`, `cm-triage` and the 60 references to coding agents over the Model Context Protocol.
- **Editor integration.** An LSP wrapper around the scanner, so findings appear as you type.
- **Packaged releases.** Prebuilt binaries for Linux, macOS and Windows, plus `cargo install`, `uvx` and Homebrew.

## Deliberately not planned

- **A hosted scanning service.** The tools run on your machine; code is never uploaded. That is the point of the static site and the zero-dependency tools.
- **A dependency on a JavaScript framework.** The site is generated HTML plus about 18 KB of plain JavaScript. It stays that way.
