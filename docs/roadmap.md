# Roadmap

What is built, what is next, and what is deliberately not here yet. This page tracks the v2.0 → v3.0 blueprint: an interactive workspace on top of the static library.

## Shipped in 8.0.0 — the reading pass

The 7.x line added machinery. This release removed most of it from the reader's
way.

| Change | Why | Where |
| --- | --- | --- |
| One stylesheet, hand-written | The old sheet had three generations of rules stacked on each other; the last overrode the first and nobody could tell which was live. | `tools/site.css` |
| No rule above a heading | Every `h2` in an article body carried a border on both sides. A line with equal space above and below belongs to neither block, so it read as debris. | `tools/site.css` |
| Decoration removed | Gradient wash, glow blobs, gradient hover bars, uppercase letter-spaced labels, scroll-in animation on every card, stat cards. | `tools/site.css`, `tools/site.js` |
| Six navigation items, not nine | Playground, Evals and Agent moved under Tools, where a reader looking for them would go. | `tools/build_site.py` |
| Home page is an index | What the library is, what is in it, and a routing table from "what came in" to "where it goes". | `tools/build_site.py` |
| All 60 references rewritten longer | More runnable examples, plainer voice, same required structure and primary sources. | `skills/coding-master/references/languages/` |
| All 14 playbooks rewritten longer | Same. | `skills/coding-master/references/core/` |
| Manifest regeneration is a command | `tools/update_manifest.py` recomputes the inventory and hashes instead of leaving them to drift. | `tools/update_manifest.py` |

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

## Shipped in 7.3.0 — the engine and agent pass

| Feature | What it does | Where |
| --- | --- | --- |
| MCP server | Seven tools over stdio: references, playbooks, scanner, Sutra, repo map. An agent can check its own work. | `scripts/py/cm_mcp.py` |
| Rule test harness | A line each rule must catch and must not catch; 26 cases, run by `sutra.py --test`. | `language/sutra/tests/cases.json` |
| `code` subject | `when code matches /…/` ignores comments and string contents, so a rule can target real code. | the rule language |
| Rule metadata | `category`, `cwe`, `playbook` travel with every finding. | the rule language |
| Project rule packs | `.polyglotarium/rules/*.sutra` merges with the built-in set. | `sutra.py` |
| Differential scan | `--diff origin/main` reports only changed lines. | `cm_scan.py` |
| Before and after | Twelve defects, the code that causes each and the code that fixes it. | `/sutra/diffs.html` |
| Release workflow | Tagged pushes build the Rust binaries for Linux, macOS and Windows. | `.github/workflows/release.yml` |

## Shipped in 7.4.0 — the playground

| Feature | What it does | Where |
| --- | --- | --- |
| Sutra playground | Three panes: code, rule, findings. Pick an example or a rule, edit the rule, watch the findings change. Runs in the page. | `/playground/` |
| `sutra.js` | A port of the rule engine for the browser — same grammar, same subjects, same results. | `tools/sutra.js` |
| Engine cross-check | `node tools/test-sutra.js` parses all 91 rules and runs the 26 cases against the port. CI runs it when Node is present. | `tools/test-sutra.js` |

WebAssembly was the original plan for this. There is no Rust toolchain here, and a build that cannot be produced is not a feature, so the rule language was ported directly — smaller, faster to load, and proved against the Python engine case by case.

## Shipped in 7.5.0 — the agent runtime

| Feature | What it does | Where |
| --- | --- | --- |
| Agent loop | Model call, policy check, hooks, tool, observation, repeat — with a step budget and a transcript | `polyglotarium/runtime.py` |
| Tools | read, list, search, write, replace, run, delegate — every path pinned to the workspace | `polyglotarium/tools.py` |
| Modes and rules | `plan`, `guard`, `edit`, `open`, plus `allow`/`deny` rules per tool | `polyglotarium/policy.py` |
| Hooks | five events that may veto, rewrite arguments or rewrite observations | `polyglotarium/hooks.py` |
| Sessions | append-only JSONL, replayable | `polyglotarium/session.py` |
| Delegation | a child agent with its own transcript and a narrower toolset | `polyglotarium/delegate.py` |
| MCP client | any stdio server, including this pack's own | `polyglotarium/mcp.py` |
| CLI | `poly run · tools · mcp · replay` | `polyglotarium/cli.py` |

## Next

- **A WebAssembly build of the scanner** (not just the rules), for the repository census and triage in the browser. This needs a Rust toolchain with the `wasm32` target.
- **More diff cards.** Twelve ship; the other 79 rules still need a written example each. The playground can load any of them once written.
- **`--diff` on `cm_triage`** as well, so the triage report can be scoped to a pull request.

## Later — Phase 3

- **The rest of the Sutra v2 grammar.** The `code` subject, `cwe` and `playbook` metadata are in. Still missing: block and scope operators, machine-applied `fix:` templates with capture groups.
- **Editor integration.** An LSP wrapper around the scanner, so findings appear as you type.
- **Package-manager distribution.** The release workflow attaches binaries to a tag; `cargo install`, `uvx` and a Homebrew tap still need publishing.

## Deliberately not planned

- **A hosted scanning service.** The tools run on your machine; code is never uploaded. That is the point of the static site and the zero-dependency tools.
- **A dependency on a JavaScript framework.** The site is generated HTML plus about 18 KB of plain JavaScript. It stays that way.
